"""System validation script for Silver Tier AI Employee.

Validates complete system setup before running in production.
"""
import sys
from pathlib import Path
from datetime import datetime

# Add project root to path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))


class SystemValidator:
    """Validates complete Silver Tier AI Employee system setup."""

    def __init__(self):
        """Initialize validator."""
        self.vault_root = project_root
        self.validation_results = []

    def validate_all(self) -> bool:
        """Run all validation checks.

        Returns:
            True if all validations pass, False otherwise
        """
        print("=" * 70)
        print("Silver Tier AI Employee - System Validation")
        print("=" * 70)
        print(f"Validation started: {datetime.now().isoformat()}")
        print()

        validations = [
            ("Python Version", self.validate_python_version),
            ("Dependencies", self.validate_dependencies),
            ("Folder Structure", self.validate_folder_structure),
            ("Configuration Files", self.validate_configuration),
            ("MCP Server", self.validate_mcp_server),
            ("Agent Skills", self.validate_skills),
            ("CLI Commands", self.validate_cli_commands),
            ("Permissions", self.validate_permissions),
        ]

        all_passed = True

        for validation_name, validation_func in validations:
            print(f"\n{validation_name}")
            print("-" * 70)

            try:
                result = validation_func()

                if result:
                    print("✓ PASS")
                    self.validation_results.append((validation_name, "PASS", None))
                else:
                    print("✗ FAIL")
                    self.validation_results.append((validation_name, "FAIL", "Validation failed"))
                    all_passed = False

            except Exception as e:
                print(f"✗ FAIL: {e}")
                self.validation_results.append((validation_name, "FAIL", str(e)))
                all_passed = False

        # Print summary
        self.print_summary()

        return all_passed

    def validate_python_version(self) -> bool:
        """Validate Python version is 3.11 or higher."""
        import sys

        version = sys.version_info
        print(f"  Python version: {version.major}.{version.minor}.{version.micro}")

        if version.major >= 3 and version.minor >= 11:
            print("  ✓ Python 3.11+ detected")
            return True
        else:
            print("  ✗ Python 3.11+ required")
            print(f"  Current version: {version.major}.{version.minor}.{version.micro}")
            return False

    def validate_dependencies(self) -> bool:
        """Validate required Python packages are installed."""
        required_packages = [
            'frontmatter',
            'yaml',
            'requests',
            'watchdog',
        ]

        all_installed = True

        for package in required_packages:
            try:
                __import__(package)
                print(f"  ✓ {package}")
            except ImportError:
                print(f"  ✗ {package} - NOT INSTALLED")
                all_installed = False

        if not all_installed:
            print("\n  Install missing packages:")
            print("    uv pip install -r requirements.txt")

        return all_installed

    def validate_folder_structure(self) -> bool:
        """Validate required folders exist."""
        required_folders = [
            'Inbox',
            'Needs_Action',
            'Processing',
            'Plans',
            'Pending_Approval',
            'Approved',
            'Rejected',
            'Done',
            'Skills',
            'mcp_server',
            'mcp_server/tools',
            'mcp_server/logs',
            'src',
            'src/cli',
            'src/lib',
            'src/models',
            'src/services',
            'src/skills',
            'src/watchers',
            'tests',
            'docs',
            'logs',
        ]

        all_exist = True

        for folder in required_folders:
            folder_path = self.vault_root / folder
            if folder_path.exists():
                print(f"  ✓ {folder}/")
            else:
                print(f"  ✗ {folder}/ - MISSING")
                all_exist = False

        if not all_exist:
            print("\n  Create missing folders manually or run setup script")

        return all_exist

    def validate_configuration(self) -> bool:
        """Validate configuration files exist and are valid."""
        config_file = self.vault_root / "mcp_server" / "config.md"

        if not config_file.exists():
            print(f"  ✗ Configuration file not found: {config_file}")
            return False

        print(f"  ✓ Configuration file exists")

        # Check for placeholder values
        with open(config_file, 'r', encoding='utf-8') as f:
            content = f.read()

        placeholders_found = []

        if 'YOUR_EMAIL@gmail.com' in content:
            placeholders_found.append('SMTP username')
        if 'YOUR_GMAIL_APP_PASSWORD' in content:
            placeholders_found.append('SMTP password')
        if 'YOUR_FACEBOOK_PAGE_ID' in content:
            placeholders_found.append('Facebook Page ID')
        if 'YOUR_PAGE_ACCESS_TOKEN' in content:
            placeholders_found.append('Facebook Page Access Token')

        if placeholders_found:
            print(f"  ⚠️  Placeholder values found:")
            for placeholder in placeholders_found:
                print(f"      - {placeholder}")
            print("\n  Update mcp_server/config.md with real credentials")
            return False

        print("  ✓ No placeholder values detected")
        return True

    def validate_mcp_server(self) -> bool:
        """Validate MCP server files exist."""
        required_files = [
            'mcp_server/server.py',
            'mcp_server/tools/email_tool.py',
            'mcp_server/tools/facebook_tool.py',
        ]

        all_exist = True

        for file_path in required_files:
            full_path = self.vault_root / file_path
            if full_path.exists():
                print(f"  ✓ {file_path}")
            else:
                print(f"  ✗ {file_path} - MISSING")
                all_exist = False

        return all_exist

    def validate_skills(self) -> bool:
        """Validate Agent Skills exist."""
        required_skills = [
            'Skills/planner_skill.py',
            'Skills/email_skill.py',
            'Skills/facebook_skill.py',
        ]

        all_exist = True

        for skill_path in required_skills:
            full_path = self.vault_root / skill_path
            if full_path.exists():
                print(f"  ✓ {skill_path}")
            else:
                print(f"  ✗ {skill_path} - MISSING")
                all_exist = False

        return all_exist

    def validate_cli_commands(self) -> bool:
        """Validate CLI commands are executable."""
        import subprocess

        commands = [
            (['python', '-m', 'src.cli.silver_loop', '--help'], 'silver_loop'),
            (['python', '-m', 'src.cli.gmail_watcher_cli', '--help'], 'gmail_watcher_cli'),
        ]

        all_work = True

        for cmd, name in commands:
            try:
                result = subprocess.run(
                    cmd,
                    capture_output=True,
                    text=True,
                    timeout=10,
                    cwd=self.vault_root
                )

                if result.returncode == 0:
                    print(f"  ✓ {name}")
                else:
                    print(f"  ✗ {name} - FAILED")
                    all_work = False

            except Exception as e:
                print(f"  ✗ {name} - ERROR: {e}")
                all_work = False

        return all_work

    def validate_permissions(self) -> bool:
        """Validate file permissions."""
        # Check write permissions on key directories
        test_dirs = [
            'Inbox',
            'Needs_Action',
            'logs',
        ]

        all_writable = True

        for dir_name in test_dirs:
            dir_path = self.vault_root / dir_name
            if not dir_path.exists():
                continue

            # Try to create a test file
            test_file = dir_path / '.permission_test'
            try:
                test_file.touch()
                test_file.unlink()
                print(f"  ✓ {dir_name}/ - writable")
            except Exception as e:
                print(f"  ✗ {dir_name}/ - NOT WRITABLE: {e}")
                all_writable = False

        return all_writable

    def print_summary(self) -> None:
        """Print validation summary."""
        print("\n" + "=" * 70)
        print("Validation Summary")
        print("=" * 70)
        print()

        passed = sum(1 for _, status, _ in self.validation_results if status == "PASS")
        failed = sum(1 for _, status, _ in self.validation_results if status == "FAIL")

        print(f"Total Validations: {len(self.validation_results)}")
        print(f"Passed: {passed}")
        print(f"Failed: {failed}")
        print()

        if failed > 0:
            print("Failed Validations:")
            for name, status, error in self.validation_results:
                if status == "FAIL":
                    print(f"  ✗ {name}")
                    if error and error != "Validation failed":
                        print(f"      {error}")

            print()
            print("=" * 70)
            print("✗ SYSTEM NOT READY")
            print("=" * 70)
            print()
            print("Please fix the issues above before running the system.")
            print()
            print("Common fixes:")
            print("  1. Install dependencies: uv pip install -r requirements.txt")
            print("  2. Update configuration: mcp_server/config.md")
            print("  3. Create missing folders")
            print("  4. Check file permissions")

        else:
            print("=" * 70)
            print("✓ SYSTEM READY")
            print("=" * 70)
            print()
            print("All validations passed! Your system is ready to use.")
            print()
            print("Next steps:")
            print("  1. Validate specific configurations:")
            print("     - python tests/validate_email_config.py")
            print("     - python tests/validate_facebook_config.py")
            print("     - python tests/validate_gmail_config.py")
            print()
            print("  2. Run integration tests:")
            print("     - python tests/test_integration_suite.py")
            print()
            print("  3. Setup scheduled tasks:")
            print("     - .\\scripts\\setup_scheduler.ps1 -All")
            print()
            print("  4. Start using the system:")
            print("     - Create tasks in Inbox/")
            print("     - Run: python -m src.cli.silver_loop run")
            print("     - Monitor logs/ directory")

        print()


def main() -> int:
    """Main entry point.

    Returns:
        Exit code (0 = success, 1 = failure)
    """
    validator = SystemValidator()

    try:
        all_passed = validator.validate_all()
        return 0 if all_passed else 1

    except Exception as e:
        print(f"\nFatal error: {e}")
        import traceback
        traceback.print_exc()
        return 1


if __name__ == '__main__':
    sys.exit(main())
