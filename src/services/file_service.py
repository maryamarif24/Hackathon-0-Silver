"""File service for Silver Tier AI Employee.

Provides high-level file operations for tasks, plans, and approvals.
"""
from pathlib import Path
from typing import Optional, List
from src.models.task import Task
from src.models.plan import Plan
from src.models.approval import Approval
from src.lib.folder_manager import (
    atomic_move, atomic_write, list_folder_files,
    validate_vault_boundary, get_vault_root
)
from src.lib.markdown_parser import validate_markdown_structure


class FileService:
    """Service for file operations within vault boundaries."""

    def __init__(self):
        self.vault_root = get_vault_root()

    def read_task(self, file_path: Path) -> Optional[Task]:
        """Read task from file.

        Args:
            file_path: Path to task file

        Returns:
            Task object or None if error
        """
        try:
            if not validate_vault_boundary(file_path):
                print(f"Error: File outside vault boundaries: {file_path}")
                return None

            if not file_path.exists():
                print(f"Error: File not found: {file_path}")
                return None

            return Task.from_file(file_path)
        except Exception as e:
            print(f"Error reading task: {e}")
            return None

    def write_task(self, task: Task, file_path: Path) -> bool:
        """Write task to file.

        Args:
            task: Task object
            file_path: Path to write to

        Returns:
            True if successful, False otherwise
        """
        try:
            if not validate_vault_boundary(file_path):
                print(f"Error: File outside vault boundaries: {file_path}")
                return False

            if not task.validate():
                print(f"Error: Invalid task: {task.id}")
                return False

            task.to_file(file_path)
            return True
        except Exception as e:
            print(f"Error writing task: {e}")
            return False

    def move_task(self, source: Path, destination: Path) -> bool:
        """Move task file atomically.

        Args:
            source: Source file path
            destination: Destination file path

        Returns:
            True if successful, False otherwise
        """
        if not validate_vault_boundary(source) or not validate_vault_boundary(destination):
            print(f"Error: File outside vault boundaries")
            return False

        return atomic_move(source, destination)

    def read_plan(self, file_path: Path) -> Optional[Plan]:
        """Read plan from file.

        Args:
            file_path: Path to plan file

        Returns:
            Plan object or None if error
        """
        try:
            if not validate_vault_boundary(file_path):
                print(f"Error: File outside vault boundaries: {file_path}")
                return None

            if not file_path.exists():
                print(f"Error: File not found: {file_path}")
                return None

            return Plan.from_file(file_path)
        except Exception as e:
            print(f"Error reading plan: {e}")
            return None

    def write_plan(self, plan: Plan, file_path: Path) -> bool:
        """Write plan to file.

        Args:
            plan: Plan object
            file_path: Path to write to

        Returns:
            True if successful, False otherwise
        """
        try:
            if not validate_vault_boundary(file_path):
                print(f"Error: File outside vault boundaries: {file_path}")
                return False

            if not plan.validate():
                print(f"Error: Invalid plan: {plan.id}")
                return False

            plan.to_file(file_path)
            return True
        except Exception as e:
            print(f"Error writing plan: {e}")
            return False

    def read_approval(self, file_path: Path) -> Optional[Approval]:
        """Read approval request from file.

        Args:
            file_path: Path to approval file

        Returns:
            Approval object or None if error
        """
        try:
            if not validate_vault_boundary(file_path):
                print(f"Error: File outside vault boundaries: {file_path}")
                return None

            if not file_path.exists():
                print(f"Error: File not found: {file_path}")
                return None

            return Approval.from_file(file_path)
        except Exception as e:
            print(f"Error reading approval: {e}")
            return None

    def write_approval(self, approval: Approval, file_path: Path) -> bool:
        """Write approval request to file.

        Args:
            approval: Approval object
            file_path: Path to write to

        Returns:
            True if successful, False otherwise
        """
        try:
            if not validate_vault_boundary(file_path):
                print(f"Error: File outside vault boundaries: {file_path}")
                return False

            if not approval.validate():
                print(f"Error: Invalid approval: {approval.id}")
                return False

            approval.to_file(file_path)
            return True
        except Exception as e:
            print(f"Error writing approval: {e}")
            return False

    def list_tasks_in_folder(self, folder_name: str) -> List[Path]:
        """List all task files in a folder.

        Args:
            folder_name: Folder name (e.g., "Inbox", "Needs_Action")

        Returns:
            List of task file paths
        """
        folder_path = self.vault_root / folder_name
        return list_folder_files(folder_path, "*.md")

    def validate_file(self, file_path: Path) -> bool:
        """Validate markdown file structure.

        Args:
            file_path: Path to file

        Returns:
            True if valid, False otherwise
        """
        if not validate_vault_boundary(file_path):
            return False

        return validate_markdown_structure(file_path)

    def check_plan_requires_approval(self, plan: Plan) -> bool:
        """Check if plan requires human approval.

        Args:
            plan: Plan object

        Returns:
            True if approval required, False otherwise
        """
        # Plan requires approval if it has skills that require approval
        # This will be determined by the skill loader
        return plan.requires_approval

    def generate_approval_request(self, plan: Plan, task: Task) -> Approval:
        """Generate approval request from plan and task.

        Args:
            plan: Plan object
            task: Task object

        Returns:
            Approval object
        """
        from datetime import datetime

        # Determine action type from plan skills
        action_type = "other"
        if "email_skill" in plan.skills_required:
            action_type = "email"
        elif "facebook_skill" in plan.skills_required:
            action_type = "facebook_post"

        # Determine risk level (default to medium)
        risk_level = "medium"
        if task.priority == "high":
            risk_level = "high"
        elif task.priority == "low":
            risk_level = "low"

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

        return approval
