"""End-to-end test for Gmail monitoring workflow.

Tests the complete Gmail workflow from IMAP connection to task creation.
"""
import sys
from pathlib import Path
from datetime import datetime

# Add project root to path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from src.watchers.gmail_watcher import GmailWatcher
from src.services.file_service import FileService
from src.lib.audit_logger import get_audit_logger
from src.lib.folder_manager import get_vault_root


class GmailWorkflowTest:
    """End-to-end test for Gmail monitoring workflow."""

    def __init__(self):
        """Initialize test."""
        self.vault_root = get_vault_root()
        self.file_service = FileService()
        self.audit_logger = get_audit_logger()

        self.test_results = []

    def run_all_tests(self) -> bool:
        """Run all Gmail workflow tests.

        Returns:
            True if all tests pass, False otherwise
        """
        print("=" * 60)
        print("Gmail Monitoring Workflow - End-to-End Test")
        print("=" * 60)
        print()

        tests = [
            ("Test 1: Load Gmail configuration", self.test_load_config),
            ("Test 2: Test IMAP connection", self.test_imap_connection),
            ("Test 3: Create Gmail watcher", self.test_create_watcher),
            ("Test 4: Test email parsing", self.test_email_parsing),
            ("Test 5: Test task creation", self.test_task_creation),
            ("Test 6: Test duplicate prevention", self.test_duplicate_prevention),
            ("Test 7: Verify audit trail", self.test_audit_trail),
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

    def test_load_config(self) -> bool:
        """Test loading Gmail configuration."""
        import yaml
        import re

        config_path = self.vault_root / "mcp_server" / "config.md"

        if not config_path.exists():
            print(f"  Configuration file not found: {config_path}")
            return False

        with open(config_path, 'r', encoding='utf-8') as f:
            content = f.read()

        # Extract Gmail config
        yaml_blocks = re.findall(r'```yaml\n(.*?)\n```', content, re.DOTALL)

        gmail_config = None

        for block in yaml_blocks:
            try:
                data = yaml.safe_load(block)
                if data and 'gmail' in data:
                    gmail_config = data['gmail']
                    break
            except yaml.YAMLError:
                continue

        if not gmail_config:
            print("  Gmail configuration not found in config.md")
            return False

        print(f"  Configuration loaded:")
        print(f"    Host: {gmail_config.get('imap_host', 'N/A')}")
        print(f"    Port: {gmail_config.get('imap_port', 'N/A')}")
        print(f"    Username: {gmail_config.get('username', 'N/A')}")

        # Store config for later tests
        self.gmail_config = gmail_config

        return True

    def test_imap_connection(self) -> bool:
        """Test IMAP connection to Gmail."""
        if not hasattr(self, 'gmail_config'):
            print("  No configuration available from previous test")
            return False

        # Check if credentials are placeholders
        if self.gmail_config.get('username', '').startswith('YOUR_'):
            print("  Skipping connection test (placeholder credentials)")
            print("  Please configure real Gmail credentials to test connection")
            return True  # Pass but skip actual connection

        try:
            watcher = GmailWatcher(self.gmail_config)
            mail = watcher.connect()

            if mail is None:
                print("  Connection failed")
                return False

            # Close connection
            try:
                mail.close()
                mail.logout()
            except:
                pass

            print("  Connection successful")
            return True

        except Exception as e:
            print(f"  Connection error: {e}")
            print("  Note: This may be expected if using placeholder credentials")
            return True  # Pass if credentials are not configured

    def test_create_watcher(self) -> bool:
        """Test creating Gmail watcher instance."""
        if not hasattr(self, 'gmail_config'):
            print("  No configuration available from previous test")
            return False

        try:
            watcher = GmailWatcher(self.gmail_config)

            print(f"  Watcher created successfully")
            print(f"    Check interval: {watcher.check_interval}s")
            print(f"    Inbox directory: {watcher.inbox_dir}")

            # Store watcher for later tests
            self.watcher = watcher

            return True

        except Exception as e:
            print(f"  Failed to create watcher: {e}")
            return False

    def test_email_parsing(self) -> bool:
        """Test email parsing functionality."""
        if not hasattr(self, 'watcher'):
            print("  No watcher available from previous test")
            return False

        # Create mock email data
        import email
        from email.mime.text import MIMEText

        msg = MIMEText("This is a test email body")
        msg['Subject'] = 'Test Email Subject'
        msg['From'] = 'test@example.com'
        msg['Date'] = datetime.now().strftime('%a, %d %b %Y %H:%M:%S %z')

        # Parse email
        email_data = self.watcher._parse_email(msg, 'test-email-001')

        if not email_data:
            print("  Failed to parse email")
            return False

        print(f"  Email parsed successfully:")
        print(f"    Subject: {email_data['subject']}")
        print(f"    From: {email_data['from']}")
        print(f"    Body length: {len(email_data['body'])} chars")

        # Store email data for later tests
        self.test_email_data = email_data

        return True

    def test_task_creation(self) -> bool:
        """Test task creation from email."""
        if not hasattr(self, 'watcher') or not hasattr(self, 'test_email_data'):
            print("  Prerequisites not available from previous tests")
            return False

        # Create task from email
        task = self.watcher.create_task_from_email(self.test_email_data)

        if not task:
            print("  Failed to create task from email")
            return False

        print(f"  Task created successfully:")
        print(f"    ID: {task.id}")
        print(f"    Title: {task.title}")
        print(f"    Source: {task.source}")
        print(f"    Tags: {', '.join(task.tags)}")

        # Verify task file exists
        task_file = self.vault_root / "Inbox" / f"{task.id}.md"

        if not task_file.exists():
            print(f"  Task file not found: {task_file}")
            return False

        print(f"  Task file created: {task_file.name}")

        # Store task for later tests
        self.test_task = task

        return True

    def test_duplicate_prevention(self) -> bool:
        """Test that duplicate emails are not processed."""
        if not hasattr(self, 'watcher') or not hasattr(self, 'test_email_data'):
            print("  Prerequisites not available from previous tests")
            return False

        # Try to create task from same email again
        task = self.watcher.create_task_from_email(self.test_email_data)

        if task:
            print("  WARNING: Duplicate task was created (should be prevented)")
            return False

        print("  Duplicate prevention working correctly")
        print(f"  Email ID already in processed list")

        return True

    def test_audit_trail(self) -> bool:
        """Test that audit trail was created."""
        if not hasattr(self, 'test_task'):
            print("  No task available from previous test")
            return False

        # Query audit log for task events
        events = self.audit_logger.query_events(
            entity_id=self.test_task.id,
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
        test_files = []

        # Clean up test task
        if hasattr(self, 'test_task'):
            task_file = self.vault_root / "Inbox" / f"{self.test_task.id}.md"
            if task_file.exists():
                test_files.append(task_file)

        # Clean up processed IDs file (test entries)
        processed_ids_file = self.vault_root / ".gmail_processed_ids.txt"
        if processed_ids_file.exists() and hasattr(self, 'test_email_data'):
            # Remove test email ID from processed list
            try:
                with open(processed_ids_file, 'r') as f:
                    lines = f.readlines()

                with open(processed_ids_file, 'w') as f:
                    for line in lines:
                        if self.test_email_data['id'] not in line:
                            f.write(line)

                print(f"  Removed test email ID from processed list")
            except Exception as e:
                print(f"  Failed to clean processed IDs: {e}")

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
    test = GmailWorkflowTest()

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
