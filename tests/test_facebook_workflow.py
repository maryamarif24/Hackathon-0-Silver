"""End-to-end test for Facebook posting workflow.

Tests the complete Facebook workflow from task creation to Page posting.
"""
import sys
from pathlib import Path
from datetime import datetime

# Add project root to path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from src.models.task import Task
from src.services.file_service import FileService
from src.services.reasoning_loop import get_reasoning_loop
from src.services.approval_service import get_approval_service
from src.services.approval_handler import get_approval_handler
from src.skills.skill_loader import get_skill_loader
from src.lib.audit_logger import get_audit_logger
from src.lib.folder_manager import get_vault_root


class FacebookWorkflowTest:
    """End-to-end test for Facebook posting workflow."""

    def __init__(self):
        """Initialize test."""
        self.vault_root = get_vault_root()
        self.file_service = FileService()
        self.reasoning_loop = get_reasoning_loop()
        self.approval_service = get_approval_service()
        self.approval_handler = get_approval_handler()
        self.skill_loader = get_skill_loader()
        self.audit_logger = get_audit_logger()

        self.test_results = []

    def run_all_tests(self) -> bool:
        """Run all Facebook workflow tests.

        Returns:
            True if all tests pass, False otherwise
        """
        print("=" * 60)
        print("Facebook Posting Workflow - End-to-End Test")
        print("=" * 60)
        print()

        tests = [
            ("Test 1: Create test Facebook post task", self.test_create_facebook_task),
            ("Test 2: Load Facebook skill", self.test_load_facebook_skill),
            ("Test 3: Move task to Needs_Action", self.test_move_to_needs_action),
            ("Test 4: Generate plan for Facebook task", self.test_generate_plan),
            ("Test 5: Verify approval requirement", self.test_approval_requirement),
            ("Test 6: Create approval request", self.test_create_approval),
            ("Test 7: Simulate approval decision", self.test_approval_decision),
            ("Test 8: Verify audit trail", self.test_audit_trail),
        ]

        all_passed = True

        for test_name, test_func in tests:
            print(f"\n{test_name}")
            print("-" * 60)

            try:
                result = test_func()

                if result:
                    print("✓ PASS")
                    self.test_results.append((test_name, "PASS", None))
                else:
                    print("✗ FAIL")
                    self.test_results.append((test_name, "FAIL", "Test returned False"))
                    all_passed = False

            except Exception as e:
                print(f"✗ FAIL: {e}")
                self.test_results.append((test_name, "FAIL", str(e)))
                all_passed = False

        # Print summary
        self.print_summary()

        return all_passed

    def test_create_facebook_task(self) -> bool:
        """Test creating a Facebook post task."""
        task = Task(
            id="test-facebook-workflow-001",
            title="Test Facebook posting workflow",
            created=datetime.now(),
            priority="medium",
            source="manual",
            status="pending",
            tags=["test", "facebook"],
            body="""---
message: Test post from Silver Tier AI Employee - Testing Facebook automation workflow
link: https://example.com
published: true
---
"""
        )

        # Write task to Inbox
        inbox_dir = self.vault_root / "Inbox"
        task_file = inbox_dir / f"{task.id}.md"

        success = self.file_service.write_task(task, task_file)

        if success:
            print(f"  Created task: {task.id}")
            print(f"  Location: {task_file}")
            return True

        return False

    def test_load_facebook_skill(self) -> bool:
        """Test loading Facebook skill."""
        # Reload skills to ensure facebook_skill is loaded
        self.skill_loader.reload_all_skills()

        skills = self.skill_loader.list_skills()
        print(f"  Loaded skills: {', '.join(skills)}")

        facebook_skill = self.skill_loader.get_skill('facebook_skill')

        if facebook_skill:
            print(f"  Facebook skill loaded: {facebook_skill.get_name()}")
            print(f"  Requires approval: {facebook_skill.requires_approval()}")
            print(f"  Required tools: {facebook_skill.get_required_tools()}")
            return True

        return False

    def test_move_to_needs_action(self) -> bool:
        """Test moving task to Needs_Action."""
        inbox_file = self.vault_root / "Inbox" / "test-facebook-workflow-001.md"
        needs_action_file = self.vault_root / "Needs_Action" / "test-facebook-workflow-001.md"

        if not inbox_file.exists():
            print(f"  Task not found in Inbox: {inbox_file}")
            return False

        success = self.file_service.move_task(inbox_file, needs_action_file)

        if success:
            print(f"  Moved task to Needs_Action")
            print(f"  Location: {needs_action_file}")
            return True

        return False

    def test_generate_plan(self) -> bool:
        """Test generating plan for Facebook task."""
        # Read task from Needs_Action
        task_file = self.vault_root / "Needs_Action" / "test-facebook-workflow-001.md"
        task = self.file_service.read_task(task_file)

        if not task:
            print(f"  Failed to read task from {task_file}")
            return False

        # Get planner skill
        planner_skill = self.skill_loader.get_skill('planner_skill')

        if not planner_skill:
            print("  Planner skill not loaded")
            return False

        # Generate plan
        from src.services.mcp_client import get_mcp_client

        context = {
            'task': task,
            'mcp_client': get_mcp_client(),
            'audit_logger': self.audit_logger
        }

        result = planner_skill.run(context)

        if result.get('success'):
            plan = result['result']['plan']
            print(f"  Generated plan: {plan.id}")
            print(f"  Skills required: {', '.join(plan.skills_required)}")
            print(f"  Requires approval: {plan.requires_approval}")

            # Save plan
            plan_file = self.vault_root / "Plans" / f"{plan.id}.md"
            self.file_service.write_plan(plan, plan_file)

            # Store plan for later tests
            self.test_plan = plan

            return True

        return False

    def test_approval_requirement(self) -> bool:
        """Test that Facebook plan requires approval."""
        if not hasattr(self, 'test_plan'):
            print("  No plan available from previous test")
            return False

        requires_approval = self.approval_service.check_plan_requires_approval(self.test_plan)

        print(f"  Plan requires approval: {requires_approval}")

        return requires_approval

    def test_create_approval(self) -> bool:
        """Test creating approval request."""
        if not hasattr(self, 'test_plan'):
            print("  No plan available from previous test")
            return False

        # Read task
        task_file = self.vault_root / "Needs_Action" / "test-facebook-workflow-001.md"
        task = self.file_service.read_task(task_file)

        if not task:
            print("  Failed to read task")
            return False

        # Create approval request
        approval = self.approval_service.create_approval_request(self.test_plan, task)

        print(f"  Created approval: {approval.id}")
        print(f"  Action type: {approval.action_type}")
        print(f"  Risk level: {approval.risk_level}")

        # Submit for approval
        approval_file = self.approval_service.submit_for_approval(approval)

        print(f"  Submitted to: {approval_file}")

        # Store approval for later tests
        self.test_approval = approval

        return True

    def test_approval_decision(self) -> bool:
        """Test simulating approval decision."""
        if not hasattr(self, 'test_approval'):
            print("  No approval available from previous test")
            return False

        # Check current status
        status = self.approval_service.check_approval_status(self.test_approval.id)
        print(f"  Current status: {status}")

        # Simulate human approval by moving file
        pending_file = self.vault_root / "Pending_Approval" / f"{self.test_approval.id}.md"
        approved_file = self.vault_root / "Approved" / f"{self.test_approval.id}.md"

        if not pending_file.exists():
            print(f"  Approval file not found: {pending_file}")
            return False

        success = self.file_service.move_task(pending_file, approved_file)

        if success:
            print(f"  Simulated approval: moved to Approved")

            # Verify new status
            new_status = self.approval_service.check_approval_status(self.test_approval.id)
            print(f"  New status: {new_status}")

            return new_status == "approved"

        return False

    def test_audit_trail(self) -> bool:
        """Test that audit trail was created."""
        if not hasattr(self, 'test_plan'):
            print("  No plan available from previous test")
            return False

        # Query audit log for task events
        events = self.audit_logger.query_events(
            entity_id=self.test_plan.task_id,
            limit=50
        )

        print(f"  Found {len(events)} audit events")

        for event in events:
            print(f"    - {event['event_type']}: {event['timestamp']}")

        return len(events) > 0

    def print_summary(self) -> None:
        """Print test summary."""
        print("\n" + "=" * 60)
        print("Test Summary")
        print("=" * 60)

        passed = sum(1 for _, status, _ in self.test_results if status == "PASS")
        failed = sum(1 for _, status, _ in self.test_results if status == "FAIL")

        print(f"\nTotal: {len(self.test_results)} tests")
        print(f"Passed: {passed}")
        print(f"Failed: {failed}")

        if failed > 0:
            print("\nFailed tests:")
            for name, status, error in self.test_results:
                if status == "FAIL":
                    print(f"  - {name}")
                    if error:
                        print(f"    Error: {error}")

    def cleanup(self) -> None:
        """Clean up test artifacts."""
        print("\n" + "=" * 60)
        print("Cleanup")
        print("=" * 60)

        # List of test files to clean up
        test_files = [
            self.vault_root / "Inbox" / "test-facebook-workflow-001.md",
            self.vault_root / "Needs_Action" / "test-facebook-workflow-001.md",
            self.vault_root / "Processing" / "test-facebook-workflow-001.md",
            self.vault_root / "Done" / "test-facebook-workflow-001.md",
        ]

        # Clean up plans
        plans_dir = self.vault_root / "Plans"
        if plans_dir.exists():
            for plan_file in plans_dir.glob("plan-test-facebook-workflow-001-*.md"):
                test_files.append(plan_file)

        # Clean up approvals
        for folder in ["Pending_Approval", "Approved", "Rejected"]:
            approval_dir = self.vault_root / folder
            if approval_dir.exists():
                for approval_file in approval_dir.glob("approval-plan-test-facebook-workflow-001-*.md"):
                    test_files.append(approval_file)

        cleaned = 0
        for file_path in test_files:
            if file_path.exists():
                file_path.unlink()
                print(f"  Removed: {file_path.name}")
                cleaned += 1

        print(f"\nCleaned up {cleaned} test files")


def main() -> int:
    """Main entry point.

    Returns:
        Exit code (0 = success, 1 = failure)
    """
    test = FacebookWorkflowTest()

    try:
        all_passed = test.run_all_tests()

        # Ask user if they want to clean up
        print("\n" + "=" * 60)
        response = input("Clean up test artifacts? (y/n): ").strip().lower()

        if response == 'y':
            test.cleanup()

        return 0 if all_passed else 1

    except Exception as e:
        print(f"\nFatal error: {e}")
        return 1


if __name__ == '__main__':
    sys.exit(main())
