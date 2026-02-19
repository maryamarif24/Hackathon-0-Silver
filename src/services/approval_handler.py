"""Approval decision handler for Silver Tier AI Employee.

Handles processing of approval decisions and execution of approved plans.
"""
import logging
from pathlib import Path
from typing import Dict, Any, Optional, List

from src.models.plan import Plan
from src.models.task import Task
from src.models.approval import Approval
from src.services.file_service import FileService
from src.services.approval_service import get_approval_service
from src.services.mcp_client import get_mcp_client
from src.skills.skill_loader import get_skill_loader
from src.lib.audit_logger import get_audit_logger


class ApprovalHandler:
    """Handles processing of approval decisions and plan execution.

    Monitors approved requests and executes corresponding plans.
    """

    def __init__(self):
        """Initialize approval handler."""
        from src.lib.folder_manager import get_vault_root

        self.vault_root = get_vault_root()
        self.file_service = FileService()
        self.approval_service = get_approval_service()
        self.mcp_client = get_mcp_client()
        self.skill_loader = get_skill_loader()
        self.audit_logger = get_audit_logger()

        # Folder paths
        self.approved_dir = self.vault_root / "Approved"
        self.plans_dir = self.vault_root / "Plans"
        self.needs_action_dir = self.vault_root / "Needs_Action"
        self.done_dir = self.vault_root / "Done"

        logging.info("Approval handler initialized")

    def process_approved_requests(self) -> List[Dict[str, Any]]:
        """Process all approved requests.

        Scans Approved folder and executes corresponding plans.

        Returns:
            List of execution results
        """
        approved_files = self.approval_service.get_approved_requests()

        if not approved_files:
            logging.debug("No approved requests to process")
            return []

        results = []

        for approval_file in approved_files:
            try:
                result = self.process_single_approval(approval_file)
                results.append(result)

            except Exception as e:
                error_msg = f"Failed to process approval {approval_file}: {e}"
                logging.error(error_msg)

                self.audit_logger.log_error(
                    error_type='approval_processing',
                    error_message=error_msg,
                    context={'approval_file': str(approval_file)}
                )

                results.append({
                    'success': False,
                    'approval_file': str(approval_file),
                    'error': error_msg
                })

        return results

    def process_single_approval(self, approval_file: Path) -> Dict[str, Any]:
        """Process a single approved request.

        Args:
            approval_file: Path to approval file

        Returns:
            Execution result
        """
        # Read approval
        approval = self.file_service.read_approval(approval_file)

        if approval is None:
            raise ValueError(f"Failed to read approval: {approval_file}")

        logging.info(f"Processing approved request: {approval.id}")

        # Find corresponding plan
        plan_file = self.plans_dir / f"{approval.plan_id}.md"

        if not plan_file.exists():
            raise FileNotFoundError(f"Plan not found: {plan_file}")

        plan = self.file_service.read_plan(plan_file)

        if plan is None:
            raise ValueError(f"Failed to read plan: {plan_file}")

        # Find corresponding task
        task = self._find_task(approval.task_id)

        if task is None:
            raise FileNotFoundError(f"Task not found: {approval.task_id}")

        # Execute the plan
        execution_result = self.execute_approved_plan(plan, task, approval)

        # Move approval to Done if execution succeeded
        if execution_result.get('success', False):
            done_file = self.done_dir / approval_file.name
            self.file_service.move_task(approval_file, done_file)
            logging.info(f"Moved approval to Done: {approval.id}")

        return execution_result

    def execute_approved_plan(self, plan: Plan, task: Task,
                             approval: Approval) -> Dict[str, Any]:
        """Execute an approved plan.

        Args:
            plan: Plan to execute
            task: Associated task
            approval: Approval that authorized execution

        Returns:
            Execution result
        """
        logging.info(f"Executing approved plan: {plan.id}")

        # Log plan execution start
        self.audit_logger.log_plan_executed(
            plan.id,
            task.id,
            success=True  # Starting execution
        )

        try:
            # Get required skills
            skills = self.skill_loader.get_skills_for_plan(plan)

            if not skills:
                raise ValueError(f"No skills found for plan: {plan.id}")

            # Build execution context
            context = {
                'task': task,
                'plan': plan,
                'approval': approval,
                'mcp_client': self.mcp_client,
                'audit_logger': self.audit_logger
            }

            # Execute each skill in sequence
            skill_results = []

            for skill in skills:
                logging.info(f"Executing skill: {skill.get_name()}")

                skill_result = skill.run(context)
                skill_results.append({
                    'skill': skill.get_name(),
                    'result': skill_result
                })

                if not skill_result.get('success', False):
                    error_msg = skill_result.get('error', 'Unknown error')
                    logging.error(f"Skill execution failed: {error_msg}")

                    # Log failure
                    self.audit_logger.log_plan_executed(
                        plan.id,
                        task.id,
                        success=False,
                        error=error_msg
                    )

                    return {
                        'success': False,
                        'plan_id': plan.id,
                        'task_id': task.id,
                        'error': error_msg,
                        'skill_results': skill_results
                    }

            # All skills executed successfully
            logging.info(f"Plan executed successfully: {plan.id}")

            # Log success
            self.audit_logger.log_plan_executed(
                plan.id,
                task.id,
                success=True
            )

            # Move task to Done
            self._move_task_to_done(task)

            return {
                'success': True,
                'plan_id': plan.id,
                'task_id': task.id,
                'skill_results': skill_results
            }

        except Exception as e:
            error_msg = f"Plan execution failed: {e}"
            logging.error(error_msg)

            # Log failure
            self.audit_logger.log_plan_executed(
                plan.id,
                task.id,
                success=False,
                error=error_msg
            )

            return {
                'success': False,
                'plan_id': plan.id,
                'task_id': task.id,
                'error': error_msg
            }

    def _find_task(self, task_id: str) -> Optional[Task]:
        """Find task by ID across all folders.

        Args:
            task_id: Task ID to find

        Returns:
            Task object or None if not found
        """
        # Search in common folders
        folders = [
            self.needs_action_dir,
            self.vault_root / "Inbox",
            self.vault_root / "Processing",
            self.done_dir
        ]

        for folder in folders:
            if not folder.exists():
                continue

            task_file = folder / f"{task_id}.md"

            if task_file.exists():
                return self.file_service.read_task(task_file)

        return None

    def _move_task_to_done(self, task: Task) -> bool:
        """Move task to Done folder.

        Args:
            task: Task to move

        Returns:
            True if successful, False otherwise
        """
        # Find current task location
        task_file = None

        for folder in [self.needs_action_dir, self.vault_root / "Processing"]:
            candidate = folder / f"{task.id}.md"

            if candidate.exists():
                task_file = candidate
                break

        if task_file is None:
            logging.warning(f"Could not find task file: {task.id}")
            return False

        # Move to Done
        done_file = self.done_dir / f"{task.id}.md"

        if self.file_service.move_task(task_file, done_file):
            self.audit_logger.log_task_moved(
                task.id,
                task_file.parent.name,
                "Done"
            )
            logging.info(f"Moved task to Done: {task.id}")
            return True

        return False

    def handle_rejected_request(self, approval_file: Path) -> Dict[str, Any]:
        """Handle a rejected approval request.

        Args:
            approval_file: Path to rejected approval file

        Returns:
            Handling result
        """
        # Read approval
        approval = self.file_service.read_approval(approval_file)

        if approval is None:
            return {
                'success': False,
                'error': 'Failed to read approval'
            }

        logging.info(f"Handling rejected request: {approval.id}")

        # Log rejection
        self.audit_logger.log_approval_decision(
            approval.id,
            'rejected',
            decided_by='human'
        )

        # Find and update task status
        task = self._find_task(approval.task_id)

        if task:
            task.status = 'failed'
            task_file = self._find_task_file(task.id)

            if task_file:
                self.file_service.write_task(task, task_file)
                logging.info(f"Updated task status to failed: {task.id}")

        return {
            'success': True,
            'approval_id': approval.id,
            'task_id': approval.task_id,
            'action': 'rejected'
        }

    def _find_task_file(self, task_id: str) -> Optional[Path]:
        """Find task file path by ID.

        Args:
            task_id: Task ID

        Returns:
            Path to task file or None if not found
        """
        folders = [
            self.needs_action_dir,
            self.vault_root / "Inbox",
            self.vault_root / "Processing",
            self.done_dir
        ]

        for folder in folders:
            if not folder.exists():
                continue

            task_file = folder / f"{task_id}.md"

            if task_file.exists():
                return task_file

        return None

    def get_processing_summary(self) -> Dict[str, Any]:
        """Get summary of approval processing status.

        Returns:
            Processing summary
        """
        approved = self.approval_service.get_approved_requests()
        rejected = self.approval_service.get_rejected_requests()
        pending = self.approval_service.get_pending_approvals()

        return {
            'approved_count': len(approved),
            'rejected_count': len(rejected),
            'pending_count': len(pending),
            'approved_ready_for_execution': len(approved)
        }


# Singleton instance for global access
_approval_handler_instance: Optional[ApprovalHandler] = None


def get_approval_handler() -> ApprovalHandler:
    """Get singleton approval handler instance.

    Returns:
        ApprovalHandler instance
    """
    global _approval_handler_instance

    if _approval_handler_instance is None:
        _approval_handler_instance = ApprovalHandler()

    return _approval_handler_instance


def reset_approval_handler() -> None:
    """Reset singleton approval handler instance.

    Useful for testing.
    """
    global _approval_handler_instance
    _approval_handler_instance = None
