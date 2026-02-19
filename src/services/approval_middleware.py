"""Approval enforcement middleware for Silver Tier AI Employee.

Provides middleware layer to enforce approval requirements before plan execution.
"""
import logging
from typing import Dict, Any, Optional, Callable
from functools import wraps

from src.models.plan import Plan
from src.models.task import Task
from src.services.approval_service import get_approval_service
from src.lib.audit_logger import get_audit_logger


class ApprovalMiddleware:
    """Middleware for enforcing approval requirements.

    Intercepts plan execution requests and ensures approval workflow
    is followed for sensitive actions.
    """

    def __init__(self):
        """Initialize approval middleware."""
        self.approval_service = get_approval_service()
        self.audit_logger = get_audit_logger()

        logging.info("Approval middleware initialized")

    def check_approval_required(self, plan: Plan) -> bool:
        """Check if plan requires approval.

        Args:
            plan: Plan to check

        Returns:
            True if approval required, False otherwise
        """
        return self.approval_service.check_plan_requires_approval(plan)

    def enforce_approval(self, plan: Plan, task: Optional[Task] = None) -> Dict[str, Any]:
        """Enforce approval requirement for plan execution.

        Args:
            plan: Plan to execute
            task: Associated task (optional)

        Returns:
            Enforcement result with status and actions
        """
        # Check if approval is required
        if not self.check_approval_required(plan):
            logging.debug(f"Plan {plan.id} does not require approval")
            return {
                'approved': True,
                'requires_approval': False,
                'message': 'No approval required'
            }

        # Check if approval exists and is granted
        approval_granted = self.approval_service.enforce_approval(plan)

        if approval_granted:
            logging.info(f"Plan {plan.id} has been approved")
            return {
                'approved': True,
                'requires_approval': True,
                'message': 'Plan approved for execution'
            }

        # Approval not granted - check if request exists
        approval_id = f"approval-{plan.id}"
        status = self.approval_service.check_approval_status(approval_id)

        if status == "pending":
            logging.info(f"Plan {plan.id} is pending approval")
            return {
                'approved': False,
                'requires_approval': True,
                'status': 'pending',
                'message': 'Plan is pending human approval'
            }

        if status == "rejected":
            logging.warning(f"Plan {plan.id} was rejected")
            return {
                'approved': False,
                'requires_approval': True,
                'status': 'rejected',
                'message': 'Plan was rejected by human reviewer'
            }

        # No approval request exists - create one
        if task is None:
            logging.error(f"Cannot create approval request without task")
            return {
                'approved': False,
                'requires_approval': True,
                'status': 'error',
                'message': 'Task required to create approval request'
            }

        try:
            approval = self.approval_service.create_approval_request(plan, task)
            approval_file = self.approval_service.submit_for_approval(approval)

            logging.info(f"Created approval request: {approval.id}")

            return {
                'approved': False,
                'requires_approval': True,
                'status': 'approval_requested',
                'approval_id': approval.id,
                'approval_file': str(approval_file),
                'message': 'Approval request created and submitted'
            }

        except Exception as e:
            error_msg = f"Failed to create approval request: {e}"
            logging.error(error_msg)

            self.audit_logger.log_error(
                error_type='approval_middleware',
                error_message=error_msg,
                context={'plan_id': plan.id}
            )

            return {
                'approved': False,
                'requires_approval': True,
                'status': 'error',
                'message': error_msg
            }

    def wrap_execution(self, execution_func: Callable) -> Callable:
        """Wrap an execution function with approval enforcement.

        Args:
            execution_func: Function to wrap (should accept plan and task)

        Returns:
            Wrapped function with approval enforcement
        """
        @wraps(execution_func)
        def wrapper(plan: Plan, task: Optional[Task] = None, **kwargs) -> Dict[str, Any]:
            """Wrapped execution with approval check."""
            # Enforce approval
            enforcement_result = self.enforce_approval(plan, task)

            if not enforcement_result['approved']:
                logging.warning(f"Execution blocked: {enforcement_result['message']}")
                return {
                    'success': False,
                    'blocked': True,
                    'reason': enforcement_result['message'],
                    'enforcement_result': enforcement_result
                }

            # Approval granted - proceed with execution
            logging.info(f"Approval granted, executing plan {plan.id}")

            try:
                result = execution_func(plan, task, **kwargs)
                return result

            except Exception as e:
                error_msg = f"Execution failed: {e}"
                logging.error(error_msg)

                self.audit_logger.log_error(
                    error_type='execution',
                    error_message=error_msg,
                    context={'plan_id': plan.id}
                )

                return {
                    'success': False,
                    'error': error_msg
                }

        return wrapper

    def validate_approval_chain(self, plan: Plan) -> Dict[str, Any]:
        """Validate complete approval chain for a plan.

        Checks that all required approvals are in place and valid.

        Args:
            plan: Plan to validate

        Returns:
            Validation result
        """
        validation_result = {
            'valid': True,
            'checks': [],
            'warnings': []
        }

        # Check 1: Does plan require approval?
        requires_approval = self.check_approval_required(plan)
        validation_result['checks'].append({
            'check': 'requires_approval',
            'result': requires_approval
        })

        if not requires_approval:
            validation_result['checks'].append({
                'check': 'approval_not_needed',
                'result': True
            })
            return validation_result

        # Check 2: Does approval request exist?
        approval = self.approval_service.get_approval_for_plan(plan.id)

        if approval is None:
            validation_result['valid'] = False
            validation_result['checks'].append({
                'check': 'approval_exists',
                'result': False
            })
            validation_result['warnings'].append('No approval request found')
            return validation_result

        validation_result['checks'].append({
            'check': 'approval_exists',
            'result': True
        })

        # Check 3: Is approval granted?
        approval_id = f"approval-{plan.id}"
        status = self.approval_service.check_approval_status(approval_id)

        if status != "approved":
            validation_result['valid'] = False
            validation_result['checks'].append({
                'check': 'approval_granted',
                'result': False,
                'status': status
            })
            validation_result['warnings'].append(f'Approval status: {status}')
            return validation_result

        validation_result['checks'].append({
            'check': 'approval_granted',
            'result': True
        })

        # Check 4: Validate approval metadata matches plan
        if approval.plan_id != plan.id:
            validation_result['valid'] = False
            validation_result['warnings'].append('Approval plan_id mismatch')

        return validation_result

    def get_approval_status_summary(self) -> Dict[str, Any]:
        """Get summary of approval system status.

        Returns:
            Status summary with counts and lists
        """
        pending = self.approval_service.get_pending_approvals()
        approved = self.approval_service.get_approved_requests()
        rejected = self.approval_service.get_rejected_requests()

        return {
            'pending_count': len(pending),
            'approved_count': len(approved),
            'rejected_count': len(rejected),
            'pending_files': [str(f) for f in pending],
            'approved_files': [str(f) for f in approved],
            'rejected_files': [str(f) for f in rejected]
        }


# Singleton instance for global access
_approval_middleware_instance: Optional[ApprovalMiddleware] = None


def get_approval_middleware() -> ApprovalMiddleware:
    """Get singleton approval middleware instance.

    Returns:
        ApprovalMiddleware instance
    """
    global _approval_middleware_instance

    if _approval_middleware_instance is None:
        _approval_middleware_instance = ApprovalMiddleware()

    return _approval_middleware_instance


def reset_approval_middleware() -> None:
    """Reset singleton approval middleware instance.

    Useful for testing.
    """
    global _approval_middleware_instance
    _approval_middleware_instance = None


def require_approval(func: Callable) -> Callable:
    """Decorator to enforce approval on plan execution functions.

    Usage:
        @require_approval
        def execute_plan(plan: Plan, task: Task) -> Dict[str, Any]:
            # execution logic
            pass

    Args:
        func: Function to decorate

    Returns:
        Decorated function with approval enforcement
    """
    middleware = get_approval_middleware()
    return middleware.wrap_execution(func)
