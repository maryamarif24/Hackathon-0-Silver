"""Approval workflow service for Silver Tier AI Employee.

Manages the human-in-the-loop approval process for sensitive actions.
"""
import logging
from pathlib import Path
from typing import Optional, List
from datetime import datetime

from src.models.task import Task
from src.models.plan import Plan
from src.models.approval import Approval
from src.services.file_service import FileService
from src.lib.audit_logger import get_audit_logger


class ApprovalService:
    """Service for managing approval workflow.

    Handles creation, routing, and enforcement of approval requests
    for plans that require human authorization.
    """

    def __init__(self):
        """Initialize approval service."""
        from src.lib.folder_manager import get_vault_root

        self.vault_root = get_vault_root()
        self.file_service = FileService()
        self.audit_logger = get_audit_logger()

        # Folder paths
        self.pending_approval_dir = self.vault_root / "Pending_Approval"
        self.approved_dir = self.vault_root / "Approved"
        self.rejected_dir = self.vault_root / "Rejected"

        # Ensure folders exist
        self.pending_approval_dir.mkdir(parents=True, exist_ok=True)
        self.approved_dir.mkdir(parents=True, exist_ok=True)
        self.rejected_dir.mkdir(parents=True, exist_ok=True)

        logging.info("Approval service initialized")

    def check_plan_requires_approval(self, plan: Plan) -> bool:
        """Check if a plan requires human approval.

        Args:
            plan: Plan to check

        Returns:
            True if approval required, False otherwise
        """
        # Plans with external actions require approval
        if plan.requires_approval:
            return True

        # Check if any required skills need approval
        from src.skills.skill_loader import get_skill_loader

        skill_loader = get_skill_loader()

        for skill_name in plan.skills_required:
            skill = skill_loader.get_skill(skill_name)

            if skill and skill.requires_approval():
                return True

        return False

    def create_approval_request(self, plan: Plan, task: Task) -> Approval:
        """Create approval request for a plan.

        Args:
            plan: Plan requiring approval
            task: Associated task

        Returns:
            Approval request object
        """
        # Determine action type from plan skills
        action_type = "other"
        if "email_skill" in plan.skills_required:
            action_type = "email"
        elif "facebook_skill" in plan.skills_required:
            action_type = "facebook_post"

        # Determine risk level based on task priority
        risk_level = "medium"
        if task.priority == "high":
            risk_level = "high"
        elif task.priority == "low":
            risk_level = "low"

        # Create approval request
        approval = Approval(
            id=f"approval-{plan.id}",
            plan_id=plan.id,
            task_id=task.id,
            created=datetime.now(),
            action_type=action_type,
            risk_level=risk_level,
            action_description=f"Execute plan for task: {task.title}",
            rationale=f"Task requires external action via {', '.join(plan.skills_required)}",
            expected_outcome="Action will be executed via MCP server with audit logging"
        )

        # Validate approval
        if not approval.validate():
            raise ValueError(f"Invalid approval request: {approval.id}")

        # Log approval request
        self.audit_logger.log_approval_requested(
            approval.id,
            plan.id,
            action_type,
            risk_level
        )

        logging.info(f"Created approval request: {approval.id}")

        return approval

    def submit_for_approval(self, approval: Approval) -> Path:
        """Submit approval request to Pending_Approval folder.

        Args:
            approval: Approval request to submit

        Returns:
            Path to created approval file
        """
        # Create approval file in Pending_Approval
        approval_file = self.pending_approval_dir / f"{approval.id}.md"

        if not self.file_service.write_approval(approval, approval_file):
            raise RuntimeError(f"Failed to write approval request: {approval.id}")

        logging.info(f"Submitted approval request to: {approval_file}")

        return approval_file

    def check_approval_status(self, approval_id: str) -> Optional[str]:
        """Check status of an approval request.

        Args:
            approval_id: Approval request ID

        Returns:
            Status: "pending", "approved", "rejected", or None if not found
        """
        approval_file = f"{approval_id}.md"

        # Check Pending_Approval
        if (self.pending_approval_dir / approval_file).exists():
            return "pending"

        # Check Approved
        if (self.approved_dir / approval_file).exists():
            return "approved"

        # Check Rejected
        if (self.rejected_dir / approval_file).exists():
            return "rejected"

        return None

    def get_pending_approvals(self) -> List[Path]:
        """Get all pending approval requests.

        Returns:
            List of paths to pending approval files
        """
        return self.file_service.list_tasks_in_folder("Pending_Approval")

    def get_approved_requests(self) -> List[Path]:
        """Get all approved requests.

        Returns:
            List of paths to approved request files
        """
        return self.file_service.list_tasks_in_folder("Approved")

    def get_rejected_requests(self) -> List[Path]:
        """Get all rejected requests.

        Returns:
            List of paths to rejected request files
        """
        return self.file_service.list_tasks_in_folder("Rejected")

    def process_approval_decision(self, approval_id: str) -> Optional[str]:
        """Process approval decision by checking folder location.

        Human moves approval file to Approved or Rejected folder to decide.

        Args:
            approval_id: Approval request ID

        Returns:
            Decision: "approved", "rejected", or None if still pending
        """
        status = self.check_approval_status(approval_id)

        if status == "pending":
            return None

        if status in ["approved", "rejected"]:
            # Log the decision
            self.audit_logger.log_approval_decision(
                approval_id,
                status,
                decided_by="human"
            )

            logging.info(f"Approval {approval_id} was {status}")

            return status

        return None

    def wait_for_approval(self, approval_id: str, timeout_seconds: int = 0) -> Optional[str]:
        """Wait for approval decision.

        Args:
            approval_id: Approval request ID
            timeout_seconds: Maximum seconds to wait (0 = don't wait, just check)

        Returns:
            Decision: "approved", "rejected", or None if timeout/still pending
        """
        import time

        start_time = time.time()

        while True:
            decision = self.process_approval_decision(approval_id)

            if decision is not None:
                return decision

            if timeout_seconds == 0:
                return None

            elapsed = time.time() - start_time
            if elapsed >= timeout_seconds:
                logging.info(f"Approval wait timeout for {approval_id}")
                return None

            # Wait before checking again
            time.sleep(5)

    def enforce_approval(self, plan: Plan) -> bool:
        """Enforce approval requirement for a plan.

        Checks if plan has been approved before allowing execution.

        Args:
            plan: Plan to check

        Returns:
            True if approved or no approval needed, False if not approved
        """
        # Check if plan requires approval
        if not self.check_plan_requires_approval(plan):
            logging.debug(f"Plan {plan.id} does not require approval")
            return True

        # Check approval status
        approval_id = f"approval-{plan.id}"
        status = self.check_approval_status(approval_id)

        if status == "approved":
            logging.info(f"Plan {plan.id} is approved for execution")
            return True

        if status == "rejected":
            logging.warning(f"Plan {plan.id} was rejected")
            return False

        if status == "pending":
            logging.warning(f"Plan {plan.id} is pending approval")
            return False

        # No approval request found
        logging.warning(f"Plan {plan.id} requires approval but no request found")
        return False

    def get_approval_for_plan(self, plan_id: str) -> Optional[Approval]:
        """Get approval request for a plan.

        Args:
            plan_id: Plan ID

        Returns:
            Approval object or None if not found
        """
        approval_id = f"approval-{plan_id}"

        # Check all approval folders
        for folder in [self.pending_approval_dir, self.approved_dir, self.rejected_dir]:
            approval_file = folder / f"{approval_id}.md"

            if approval_file.exists():
                return self.file_service.read_approval(approval_file)

        return None

    def cleanup_processed_approvals(self, days_old: int = 30) -> int:
        """Clean up old processed approval requests.

        Args:
            days_old: Remove approvals older than this many days

        Returns:
            Number of approvals cleaned up
        """
        from datetime import timedelta

        cutoff_date = datetime.now() - timedelta(days=days_old)
        cleaned = 0

        # Clean up approved and rejected folders
        for folder in [self.approved_dir, self.rejected_dir]:
            for approval_file in folder.glob("*.md"):
                try:
                    approval = self.file_service.read_approval(approval_file)

                    if approval and approval.created < cutoff_date:
                        approval_file.unlink()
                        cleaned += 1
                        logging.info(f"Cleaned up old approval: {approval_file.name}")

                except Exception as e:
                    logging.error(f"Failed to clean up {approval_file}: {e}")

        return cleaned


# Singleton instance for global access
_approval_service_instance: Optional[ApprovalService] = None


def get_approval_service() -> ApprovalService:
    """Get singleton approval service instance.

    Returns:
        ApprovalService instance
    """
    global _approval_service_instance

    if _approval_service_instance is None:
        _approval_service_instance = ApprovalService()

    return _approval_service_instance


def reset_approval_service() -> None:
    """Reset singleton approval service instance.

    Useful for testing.
    """
    global _approval_service_instance
    _approval_service_instance = None
