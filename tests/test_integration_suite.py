"""Integration test suite for Silver Tier AI Employee.

Runs all workflow tests to validate the complete system end-to-end.
"""
import sys
from pathlib import Path
from datetime import datetime

# Add project root to path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

# Import individual test modules
from tests.test_email_workflow import EmailWorkflowTest
from tests.test_facebook_workflow import FacebookWorkflowTest
from tests.test_gmail_workflow import GmailWorkflowTest
from tests.test_scheduler_integration import SchedulerIntegrationTest


class IntegrationTestSuite:
    """Complete integration test suite for Silver Tier AI Employee."""

    def __init__(self):
        """Initialize test suite."""
        self.test_results = []
        self.start_time = None
        self.end_time = None

    def run_all_tests(self, skip_scheduler: bool = False) -> bool:
        """Run all integration tests.

        Args:
            skip_scheduler: Skip scheduler tests (for non-Windows systems)

        Returns:
            True if all tests pass, False otherwise
        """
        self.start_time = datetime.now()

        print("=" * 70)
        print("Silver Tier AI Employee - Complete Integration Test Suite")
        print("=" * 70)
        print(f"Started: {self.start_time.isoformat()}")
        print()

        # Define test suites
        test_suites = [
            ("Email Workflow Tests", EmailWorkflowTest, False),
            ("Facebook Workflow Tests", FacebookWorkflowTest, False),
            ("Gmail Workflow Tests", GmailWorkflowTest, False),
            ("Scheduler Integration Tests", SchedulerIntegrationTest, skip_scheduler),
        ]

        all_passed = True

        for suite_name, test_class, should_skip in test_suites:
            if should_skip:
                print(f"\n{'=' * 70}")
                print(f"{suite_name} - SKIPPED")
                print(f"{'=' * 70}")
                self.test_results.append((suite_name, "SKIPPED", None))
                continue

            print(f"\n{'=' * 70}")
            print(f"{suite_name}")
            print(f"{'=' * 70}")
            print()

            try:
                # Create test instance
                test_instance = test_class()

                # Run tests
                suite_passed = test_instance.run_all_tests()

                if suite_passed:
                    self.test_results.append((suite_name, "PASS", None))
                else:
                    self.test_results.append((suite_name, "FAIL", "Some tests failed"))
                    all_passed = False

                # Cleanup if method exists
                if hasattr(test_instance, 'cleanup'):
                    print("\nCleaning up test artifacts...")
                    test_instance.cleanup()

            except Exception as e:
                error_msg = f"Test suite failed: {e}"
                print(f"\n✗ {error_msg}")
                self.test_results.append((suite_name, "FAIL", error_msg))
                all_passed = False

            print()

        self.end_time = datetime.now()

        # Print final summary
        self.print_final_summary()

        return all_passed

    def print_final_summary(self) -> None:
        """Print final test summary."""
        duration = (self.end_time - self.start_time).total_seconds()

        print("\n" + "=" * 70)
        print("Final Test Summary")
        print("=" * 70)
        print()

        passed = sum(1 for _, status, _ in self.test_results if status == "PASS")
        failed = sum(1 for _, status, _ in self.test_results if status == "FAIL")
        skipped = sum(1 for _, status, _ in self.test_results if status == "SKIPPED")

        print(f"Total Test Suites: {len(self.test_results)}")
        print(f"Passed: {passed}")
        print(f"Failed: {failed}")
        print(f"Skipped: {skipped}")
        print(f"Duration: {duration:.2f} seconds")
        print()

        # Show results by suite
        print("Results by Suite:")
        for suite_name, status, error in self.test_results:
            status_symbol = {
                "PASS": "✓",
                "FAIL": "✗",
                "SKIPPED": "⊘"
            }.get(status, "?")

            print(f"  {status_symbol} {suite_name}: {status}")
            if error:
                print(f"      Error: {error}")

        print()

        # Overall result
        if failed == 0:
            print("=" * 70)
            print("✓ ALL TESTS PASSED")
            print("=" * 70)
            print()
            print("Silver Tier AI Employee is ready for use!")
            print()
            print("Next steps:")
            print("  1. Configure credentials in mcp_server/config.md")
            print("  2. Validate configurations:")
            print("     - python tests/validate_email_config.py")
            print("     - python tests/validate_facebook_config.py")
            print("     - python tests/validate_gmail_config.py")
            print("  3. Setup scheduled tasks:")
            print("     - .\\scripts\\setup_scheduler.ps1 -All")
            print("  4. Create your first task in Inbox/")
            print("  5. Monitor logs/ directory for activity")
        else:
            print("=" * 70)
            print("✗ SOME TESTS FAILED")
            print("=" * 70)
            print()
            print("Please review the failed tests above and fix issues before deployment.")
            print()
            print("Common issues:")
            print("  - Missing dependencies (run: uv pip install -r requirements.txt)")
            print("  - Configuration not set up (check mcp_server/config.md)")
            print("  - Folder structure incomplete (check required folders exist)")
            print("  - Python version mismatch (requires Python 3.11+)")

        print()


def main() -> int:
    """Main entry point.

    Returns:
        Exit code (0 = success, 1 = failure)
    """
    import argparse

    parser = argparse.ArgumentParser(
        description="Silver Tier AI Employee - Integration Test Suite",
        formatter_class=argparse.RawDescriptionHelpFormatter
    )

    parser.add_argument(
        '--skip-scheduler',
        action='store_true',
        help='Skip scheduler integration tests (for non-Windows systems)'
    )

    parser.add_argument(
        '--no-cleanup',
        action='store_true',
        help='Skip cleanup of test artifacts'
    )

    args = parser.parse_args()

    suite = IntegrationTestSuite()

    try:
        all_passed = suite.run_all_tests(skip_scheduler=args.skip_scheduler)

        return 0 if all_passed else 1

    except KeyboardInterrupt:
        print("\n\nTest suite interrupted by user")
        return 1

    except Exception as e:
        print(f"\nFatal error in test suite: {e}")
        import traceback
        traceback.print_exc()
        return 1


if __name__ == '__main__':
    sys.exit(main())
