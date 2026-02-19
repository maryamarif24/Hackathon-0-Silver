"""Validate email configuration for Silver Tier AI Employee.

Tests SMTP credentials and configuration before attempting to send emails.
"""
import sys
from pathlib import Path

# Add project root to path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from mcp_server.tools.email_tool import EmailTool
import yaml


def load_email_config() -> dict:
    """Load email configuration from config.md.

    Returns:
        Email configuration dictionary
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
            if data and 'smtp' in data:
                return data['smtp']
        except yaml.YAMLError:
            continue

    return {}


def validate_config_fields(config: dict) -> tuple[bool, list]:
    """Validate required configuration fields.

    Args:
        config: Email configuration

    Returns:
        Tuple of (is_valid, errors)
    """
    errors = []

    required_fields = ['host', 'port', 'username', 'password', 'from_address']

    for field in required_fields:
        if field not in config:
            errors.append(f"Missing required field: {field}")
        elif not config[field]:
            errors.append(f"Empty value for field: {field}")
        elif isinstance(config[field], str) and config[field].startswith('YOUR_'):
            errors.append(f"Placeholder value not replaced: {field}")

    return len(errors) == 0, errors


def test_smtp_connection(config: dict) -> tuple[bool, str]:
    """Test SMTP connection.

    Args:
        config: Email configuration

    Returns:
        Tuple of (success, message)
    """
    import smtplib

    try:
        # Connect to SMTP server
        with smtplib.SMTP(config['host'], config['port'], timeout=10) as server:
            # Start TLS if configured
            if config.get('use_tls', True):
                server.starttls()

            # Attempt login
            server.login(config['username'], config['password'])

        return True, "SMTP connection and authentication successful"

    except smtplib.SMTPAuthenticationError as e:
        return False, f"Authentication failed: {e}"
    except smtplib.SMTPException as e:
        return False, f"SMTP error: {e}"
    except Exception as e:
        return False, f"Connection failed: {e}"


def send_test_email(config: dict, test_recipient: str) -> tuple[bool, str]:
    """Send a test email.

    Args:
        config: Email configuration
        test_recipient: Email address to send test to

    Returns:
        Tuple of (success, message)
    """
    try:
        email_tool = EmailTool(config)

        result = email_tool.execute({
            'to': test_recipient,
            'subject': 'Silver Tier AI Employee - Test Email',
            'body': 'This is a test email from Silver Tier AI Employee.\n\nIf you received this, your email configuration is working correctly!'
        })

        return True, f"Test email sent to {test_recipient}"

    except Exception as e:
        return False, f"Failed to send test email: {e}"


def main() -> int:
    """Main entry point.

    Returns:
        Exit code (0 = success, 1 = failure)
    """
    print("=" * 60)
    print("Email Configuration Validation")
    print("=" * 60)
    print()

    # Step 1: Load configuration
    print("Step 1: Loading configuration...")
    config = load_email_config()

    if not config:
        print("❌ Failed to load email configuration")
        print("\nPlease ensure mcp_server/config.md contains:")
        print("```yaml")
        print("smtp:")
        print("  host: smtp.gmail.com")
        print("  port: 587")
        print("  use_tls: true")
        print("  username: your-email@gmail.com")
        print("  password: YOUR_GMAIL_APP_PASSWORD")
        print("  from_address: your-email@gmail.com")
        print("  rate_limit: 100")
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
        print("\nFor Gmail:")
        print("  1. Go to Google Account → Security → 2-Step Verification")
        print("  2. Generate app-specific password")
        print("  3. Use app password (not your regular password)")
        return 1

    print("✓ All required fields present")
    print(f"  - Host: {config['host']}")
    print(f"  - Port: {config['port']}")
    print(f"  - TLS: {config.get('use_tls', True)}")
    print(f"  - Username: {config['username']}")
    print(f"  - Password: {'*' * 20}... (hidden)")
    print(f"  - From: {config['from_address']}")
    print(f"  - Rate Limit: {config.get('rate_limit', 100)} emails/hour")
    print()

    # Step 3: Test SMTP connection
    print("Step 3: Testing SMTP connection...")
    success, message = test_smtp_connection(config)

    if not success:
        print(f"❌ {message}")
        print("\nConnection test failed. Please check:")
        print("  1. SMTP host and port are correct")
        print("  2. Username is your full email address")
        print("  3. Password is app-specific password (for Gmail)")
        print("  4. 2-Step Verification is enabled (for Gmail)")
        print("  5. Network allows SMTP connections")
        print("\nFor Gmail app-specific password:")
        print("  1. Go to https://myaccount.google.com/security")
        print("  2. Enable 2-Step Verification")
        print("  3. Go to App passwords")
        print("  4. Generate password for 'Mail' on 'Windows Computer'")
        print("  5. Use generated password in config")
        return 1

    print(f"✓ {message}")
    print()

    # Step 4: Optional test email
    print("Step 4: Send test email (optional)")
    print()
    response = input("Send a test email? (y/n): ").strip().lower()

    if response == 'y':
        recipient = input("Enter recipient email address: ").strip()

        if recipient:
            print(f"\nSending test email to {recipient}...")
            success, message = send_test_email(config, recipient)

            if success:
                print(f"✓ {message}")
                print("\nPlease check the recipient's inbox to confirm delivery")
            else:
                print(f"❌ {message}")
                return 1
        else:
            print("No recipient provided, skipping test email")
    else:
        print("Skipping test email")

    print()

    # Summary
    print("=" * 60)
    print("Validation Summary")
    print("=" * 60)
    print()
    print("✓ Configuration is valid and ready to use")
    print("✓ SMTP connection successful")
    print("✓ Authentication successful")
    print()
    print("You can now:")
    print("  1. Create email tasks in Inbox/")
    print("  2. Run reasoning loop to process tasks")
    print("  3. Approve emails in Pending_Approval/")
    print("  4. Emails will be sent via SMTP")
    print()
    print("⚠️  Remember:")
    print("  - All emails require human approval")
    print("  - Review recipients carefully before approval")
    print("  - Rate limit: {} emails per hour".format(config.get('rate_limit', 100)))
    print("  - Rotate app password every 60 days")
    print()

    return 0


if __name__ == '__main__':
    sys.exit(main())
