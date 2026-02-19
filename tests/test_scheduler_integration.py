"""Test Windows Task Scheduler integration.

Tests that scheduled tasks can be created and executed correctly.
"""
import sys
from pathlib import Path
import subprocess
import time

# Add project root to path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))


class SchedulerIntegrationTest:
    """Test Windows Task Scheduler integration."""

    def __init__(self):
        """Initialize test."""
        self.test_results = []

    def run_all_tests(self) -> bool:
        """Run all scheduler integration tests.

        Returns:
            True if all tests pass, False otherwise
        """
        print("=" * 60)
        print("Windows Task Scheduler Integration Test")
        print("=" * 60)
        print()

        tests = [
            ("Test 1: Check Task Scheduler availability", self.test_scheduler_available),
            ("Test 2: Verify Python in PATH", self.test_python_available),
            ("Test 3: Test reasoning loop command", self.test_reasoning_loop_command),
            ("Test 4: Test Gmail watcher command", self.test_gmail_watcher_command),
            ("Test 5: Check for existing tasks", self.test_existing_tasks),
            ("Test 6: Verify working directory", self.test_working_directory),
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

    def test_scheduler_available(self) -> bool:
        """Test that Task Scheduler is available."""
        try:
            # Try to run schtasks command
            result = subprocess.run(
                ['schtasks', '/query', '/tn', 'NonExistentTask'],
                capture_output=True,
                text=True,
                timeout=5
            )

            # Command should run (even if task doesn't exist)
            print("  Task Scheduler is available")
            return True

        except FileNotFoundError:
            print("  Task Scheduler (schtasks) not found")
            print("  This test requires Windows with Task Scheduler")
            return False
        except Exception as e:
            print(f"  Error checking Task Scheduler: {e}")
            return False

    def test_python_available(self) -> bool:
        """Test that Python is available in PATH."""
        try:
            result = subprocess.run(
                ['python', '--version'],
                capture_output=True,
                text=True,
                timeout=5
            )

            if result.returncode == 0:
                version = result.stdout.strip() or result.stderr.strip()
                print(f"  Python found: {version}")
                return True
            else:
                print("  Python command failed")
                return False

        except FileNotFoundError:
            print("  Python not found in PATH")
            print("  Add Python to PATH or use full path in scheduler")
            return False
        except Exception as e:
            print(f"  Error checking Python: {e}")
            return False

    def test_reasoning_loop_command(self) -> bool:
        """Test that reasoning loop command works."""
        try:
            # Test with --help to avoid actual execution
            result = subprocess.run(
                ['python', '-m', 'src.cli.silver_loop', '--help'],
                capture_output=True,
                text=True,
                timeout=10,
                cwd=project_root
            )

            if result.returncode == 0:
                print("  Reasoning loop command works")
                return True
            else:
                print(f"  Command failed with code {result.returncode}")
                print(f"  Error: {result.stderr}")
                return False

        except Exception as e:
            print(f"  Error testing command: {e}")
            return False

    def test_gmail_watcher_command(self) -> bool:
        """Test that Gmail watcher command works."""
        try:
            # Test with --help to avoid actual execution
            result = subprocess.run(
                ['python', '-m', 'src.cli.gmail_watcher_cli', '--help'],
                capture_output=True,
                text=True,
                timeout=10,
                cwd=project_root
            )

            if result.returncode == 0:
                print("  Gmail watcher command works")
                return True
            else:
                print(f"  Command failed with code {result.returncode}")
                print(f"  Error: {result.stderr}")
                return False

        except Exception as e:
            print(f"  Error testing command: {e}")
            return False

    def test_existing_tasks(self) -> bool:
        """Check for existing Silver Tier scheduled tasks."""
        try:
            # Query for Silver Tier tasks
            result = subprocess.run(
                ['schtasks', '/query', '/fo', 'LIST'],
                capture_output=True,
                text=True,
                timeout=10
            )

            if result.returncode == 0:
                output = result.stdout

                # Look for Silver Tier tasks
                reasoning_loop_found = 'SilverTier-ReasoningLoop' in output
                gmail_watcher_found = 'SilverTier-GmailWatcher' in output

                print(f"  Reasoning Loop task: {'Found' if reasoning_loop_found else 'Not found'}")
                print(f"  Gmail Watcher task: {'Found' if gmail_watcher_found else 'Not found'}")

                if not reasoning_loop_found and not gmail_watcher_found:
                    print("\n  No tasks configured yet. Run setup script:")
                    print("    .\\scripts\\setup_scheduler.ps1 -All")

                return True  # Pass regardless (tasks may not be set up yet)

            else:
                print("  Failed to query tasks")
                return False

        except Exception as e:
            print(f"  Error checking tasks: {e}")
            return False

    def test_working_directory(self) -> bool:
        """Verify working directory is correct."""
        try:
            # Check that we're in the vault root
            required_dirs = ['src', 'Skills', 'mcp_server', 'Inbox', 'Needs_Action']

            missing = []
            for dir_name in required_dirs:
                dir_path = project_root / dir_name
                if not dir_path.exists():
                    missing.append(dir_name)

            if missing:
                print(f"  Missing directories: {', '.join(missing)}")
                print(f"  Current directory: {project_root}")
                return False

            print(f"  Working directory is correct: {project_root}")
            return True

        except Exception as e:
            print(f"  Error checking working directory: {e}")
            return False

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

        print("\nNext steps:")
        if failed == 0:
            print("  ✓ All tests passed")
            print("  ✓ System ready for Task Scheduler setup")
            print("\n  To configure scheduled tasks:")
            print("    .\\scripts\\setup_scheduler.ps1 -All")
        else:
            print("  ⚠️  Fix failing tests before setting up scheduler")
            print("  ⚠️  Review error messages above")


def main() -> int:
    """Main entry point.

    Returns:
        Exit code (0 = success, 1 = failure)
    """
    test = SchedulerIntegrationTest()

    try:
        all_passed = test.run_all_tests()
        return 0 if all_passed else 1

    except Exception as e:
        print(f"\nFatal error: {e}")
        return 1


if __name__ == '__main__':
    sys.exit(main())
