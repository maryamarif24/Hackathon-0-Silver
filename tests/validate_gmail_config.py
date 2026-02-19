"""Validate Gmail configuration for Silver Tier AI Employee.

Tests Gmail IMAP credentials and configuration before attempting to monitor emails.
"""
import sys
from pathlib import Path

# Add project root to path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from src.watchers.gmail_watcher import GmailWatcher
import yaml


def load_gmail_config() -> dict:
    """Load Gmail configuration from config.md.

    Returns:
        Gmail configuration dictionary
    """
    config_path = project_root / "mcp_server" / "config.md"

    if not config_path.exists():
        print(f"❌ Configuration file not found: {config_path}")
        return {}

    with open(config_path, 'r', encoding='utf-8') as f:
        content = f.read()

    # Extract YAML blocks
    import re
    yaml_blocks = re.findall(r'```yaml\n(.*?)\n```', content, re.DOTALL)

    for block in yaml_blocks:
        try:
            data = yaml.safe_load(block)
            if data and 'gmail' in data:
                return data['gmail']
        except yaml.YAMLError:
            continue

    return {}


def validate_config_fields(config: dict) -> tuple[bool, list]:
    """Validate required configuration fields.

    Args:
        config: Gmail configuration

    Returns:
        Tuple of (is_valid, errors)
    """
    errors = []

    required_fields = ['imap_host', 'imap_port', 'username', 'password']

    for field in required_fields:
        if field not in config:
            errors.append(f"Missing required field: {field}")
        elif not config[field]:
            errors.append(f"Empty value for field: {field}")
        elif isinstance(config[field], str) and config[field].startswith('YOUR_'):
            errors.append(f"Placeholder value not replaced: {field}")

    return len(errors) == 0, errors


def test_imap_connection(config: dict) -> tuple[bool, str]:
    """Test IMAP connection to Gmail.

    Args:
        config: Gmail configuration

    Returns:
        Tuple of (success, message)
    """
    try:
        watcher = GmailWatcher(config)
        mail = watcher.connect()

        if mail is None:
            return False, "Connection failed (check credentials)"

        # Try to select inbox
        try:
            mail.select('INBOX')
            inbox_selected = True
        except Exception as e:
            inbox_selected = False
            error_msg = str(e)

        # Close connection
        try:
            mail.close()
            mail.logout()
        except:
            pass

        if inbox_selected:
            return True, "Connection successful and inbox accessible"
        else:
            return False, f"Connected but failed to access inbox: {error_msg}"

    except Exception as e:
        return False, f"Connection failed: {e}"


def check_imap_enabled() -> tuple[bool, str]:
    """Check if IMAP is enabled in Gmail settings.

    Returns:
        Tuple of (instructions_shown, message)
    """
    print("\n⚠️  IMAP must be enabled in Gmail settings")
    print("\nTo enable IMAP:")
    print("  1. Go to Gmail → Settings (gear icon) → See all settings")
    print("  2. Click 'Forwarding and POP/IMAP' tab")
    print("  3. In 'IMAP access' section, select 'Enable IMAP'")
    print("  4. Click 'Save Changes'")
    print()

    return True, "IMAP instructions displayed"


def main() -> int:
    """Main entry point.

    Returns:
        Exit code (0 = success, 1 = failure)
    """
    print("=" * 60)
    print("Gmail Configuration Validation")
    print("=" * 60)
    print()

    # Step 1: Load configuration
    print("Step 1: Loading configuration...")
    config = load_gmail_config()

    if not config:
        print("❌ Failed to load Gmail configuration")
        print("\nPlease ensure mcp_server/config.md contains:")
        print("```yaml")
        print("gmail:")
        print("  imap_host: imap.gmail.com")
        print("  imap_port: 993")
        print("  use_ssl: true")
        print("  username: your-email@gmail.com")
        print("  password: YOUR_GMAIL_APP_PASSWORD")
        print("  check_interval: 600")
        print("```")
        return 1

    print("✓ Configuration loaded")
    print()

    # Step 2: Validate configuration fields
    print("Step 2: Validating configuration fields...")
    is_valid, errors = validate_config_fields(config)

    if not is_valid:
        print("❌ Configuration validation failed:")
        for error in errors:
            print(f"  - {error}")
        print("\nPlease update mcp_server/config.md with your credentials")
        print("\nFor Gmail app-specific password:")
        print("  1. Go to Google Account → Security → 2-Step Verification")
        print("  2. Scroll to 'App passwords'")
        print("  3. Generate password for 'Mail' on 'Windows Computer'")
        print("  4. Use generated password (not your regular password)")
        return 1

    print("✓ All required fields present")
    print(f"  - Host: {config['imap_host']}")
    print(f"  - Port: {config['imap_port']}")
    print(f"  - SSL: {config.get('use_ssl', True)}")
    print(f"  - Username: {config['username']}")
    print(f"  - Password: {'*' * 20}... (hidden)")
    print(f"  - Check interval: {config.get('check_interval', 600)}s")
    print()

    # Step 3: Check IMAP enabled
    print("Step 3: IMAP Access Requirements...")
    check_imap_enabled()

    # Step 4: Test IMAP connection
    print("Step 4: Testing IMAP connection...")
    success, message = test_imap_connection(config)

    if not success:
        print(f"❌ {message}")
        print("\nConnection test failed. Please check:")
        print("  1. IMAP is enabled in Gmail settings (see above)")
        print("  2. Username is your full email address")
        print("  3. Password is app-specific password (not regular password)")
        print("  4. 2-Step Verification is enabled")
        print("  5. Network allows IMAP connections (port 993)")
        print("  6. No firewall blocking IMAP")
        print("\nCommon issues:")
        print("  - Using regular password instead of app-specific password")
        print("  - IMAP not enabled in Gmail settings")
        print("  - 2-Step Verification not enabled")
        print("  - Corporate network blocking IMAP")
        return 1

    print(f"✓ {message}")
    print()

    # Step 5: Test email fetching
    print("Step 5: Testing email fetching...")
    print("  Attempting to fetch unread emails...")

    try:
        watcher = GmailWatcher(config)
        mail = watcher.connect()

        if mail:
            mail.select('INBOX')
            status, messages = mail.search(None, 'UNSEEN')

            if status == 'OK':
                email_count = len(messages[0].split()) if messages[0] else 0
                print(f"✓ Successfully queried inbox")
                print(f"  Unread emails: {email_count}")
            else:
                print(f"⚠️  Failed to search inbox")

            mail.close()
            mail.logout()
        else:
            print("⚠️  Could not connect to test email fetching")

    except Exception as e:
        print(f"⚠️  Email fetch test error: {e}")

    print()

    # Summary
    print("=" * 60)
    print("Validation Summary")
    print("=" * 60)
    print()
    print("✓ Configuration is valid and ready to use")
    print("✓ IMAP connection successful")
    print("✓ Inbox accessible")
    print()
    print("You can now:")
    print("  1. Run Gmail watcher to monitor emails")
    print("  2. Check once: python -m src.cli.gmail_watcher_cli check")
    print("  3. Watch continuously: python -m src.cli.gmail_watcher_cli watch")
    print("  4. Schedule with Task Scheduler for automatic monitoring")
    print()
    print("⚠️  Remember:")
    print("  - Only UNREAD emails are processed")
    print("  - Emails are converted to tasks in Inbox/")
    print("  - Processed email IDs tracked in .gmail_processed_ids.txt")
    print("  - Default check interval: {} seconds ({} minutes)".format(
        config.get('check_interval', 600),
        config.get('check_interval', 600) // 60
    ))
    print("  - Rotate app password every 60 days")
    print()

    return 0


if __name__ == '__main__':
    sys.exit(main())
