"""Validate Facebook configuration for Silver Tier AI Employee.

Tests Facebook Page Access Token and configuration before attempting to post.
"""
import sys
from pathlib import Path

# Add project root to path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from mcp_server.tools.facebook_tool import FacebookTool
import yaml


def load_facebook_config() -> dict:
    """Load Facebook configuration from config.md.

    Returns:
        Facebook configuration dictionary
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
            if data and 'facebook' in data:
                return data['facebook']
        except yaml.YAMLError:
            continue

    return {}


def validate_config_fields(config: dict) -> tuple[bool, list]:
    """Validate required configuration fields.

    Args:
        config: Facebook configuration

    Returns:
        Tuple of (is_valid, errors)
    """
    errors = []

    required_fields = ['api_version', 'page_id', 'page_access_token']

    for field in required_fields:
        if field not in config:
            errors.append(f"Missing required field: {field}")
        elif not config[field]:
            errors.append(f"Empty value for field: {field}")
        elif config[field].startswith('YOUR_'):
            errors.append(f"Placeholder value not replaced: {field}")

    return len(errors) == 0, errors


def validate_token(config: dict) -> tuple[bool, str]:
    """Validate Facebook Page Access Token.

    Args:
        config: Facebook configuration

    Returns:
        Tuple of (is_valid, message)
    """
    try:
        facebook_tool = FacebookTool(config)
        result = facebook_tool.verify_token()

        if result.get('valid'):
            page_id = result.get('page_id', 'unknown')
            page_name = result.get('page_name', 'unknown')
            return True, f"Token valid for Page: {page_name} (ID: {page_id})"
        else:
            error = result.get('error', 'Unknown error')
            return False, f"Token invalid: {error}"

    except Exception as e:
        return False, f"Token validation failed: {e}"


def get_page_info(config: dict) -> tuple[bool, dict]:
    """Get Facebook Page information.

    Args:
        config: Facebook configuration

    Returns:
        Tuple of (success, page_info)
    """
    try:
        facebook_tool = FacebookTool(config)
        page_info = facebook_tool.get_page_info()
        return True, page_info

    except Exception as e:
        return False, {'error': str(e)}


def main() -> int:
    """Main entry point.

    Returns:
        Exit code (0 = success, 1 = failure)
    """
    print("=" * 60)
    print("Facebook Configuration Validation")
    print("=" * 60)
    print()

    # Step 1: Load configuration
    print("Step 1: Loading configuration...")
    config = load_facebook_config()

    if not config:
        print("❌ Failed to load Facebook configuration")
        print("\nPlease ensure mcp_server/config.md contains:")
        print("```yaml")
        print("facebook:")
        print("  api_version: v19.0")
        print("  page_id: YOUR_FACEBOOK_PAGE_ID")
        print("  page_access_token: YOUR_PAGE_ACCESS_TOKEN")
        print("  rate_limit: 50")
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
        return 1

    print("✓ All required fields present")
    print(f"  - API Version: {config['api_version']}")
    print(f"  - Page ID: {config['page_id']}")
    print(f"  - Token: {'*' * 20}... (hidden)")
    print(f"  - Rate Limit: {config.get('rate_limit', 50)} posts/hour")
    print()

    # Step 3: Validate token
    print("Step 3: Validating Page Access Token...")
    token_valid, message = validate_token(config)

    if not token_valid:
        print(f"❌ {message}")
        print("\nToken validation failed. Please check:")
        print("  1. Token is not expired (check expiration date)")
        print("  2. Token has 'pages_manage_posts' permission")
        print("  3. Token is for the correct Page")
        print("  4. Page ID matches the token's Page")
        print("\nTo generate a new token:")
        print("  1. Go to Facebook Developers → Graph API Explorer")
        print("  2. Select your Page")
        print("  3. Request 'pages_manage_posts' permission")
        print("  4. Generate long-lived token")
        return 1

    print(f"✓ {message}")
    print()

    # Step 4: Get Page information
    print("Step 4: Retrieving Page information...")
    success, page_info = get_page_info(config)

    if not success:
        print(f"❌ Failed to get Page info: {page_info.get('error')}")
        return 1

    print("✓ Page information retrieved:")
    print(f"  - Page ID: {page_info.get('id', 'unknown')}")
    print(f"  - Page Name: {page_info.get('name', 'unknown')}")
    print(f"  - Category: {page_info.get('category', 'unknown')}")
    print(f"  - Followers: {page_info.get('fan_count', 'unknown')}")
    print()

    # Summary
    print("=" * 60)
    print("Validation Summary")
    print("=" * 60)
    print()
    print("✓ Configuration is valid and ready to use")
    print("✓ Page Access Token is valid")
    print("✓ Facebook Page is accessible")
    print()
    print("You can now:")
    print("  1. Create Facebook post tasks in Inbox/")
    print("  2. Run reasoning loop to process tasks")
    print("  3. Approve posts in Pending_Approval/")
    print("  4. Posts will be published to your Page")
    print()
    print("⚠️  Remember:")
    print("  - All posts require human approval")
    print("  - Posts are publicly visible on your Page")
    print("  - Token expires in 60 days (rotate regularly)")
    print("  - Rate limit: {} posts per hour".format(config.get('rate_limit', 50)))
    print()

    return 0


if __name__ == '__main__':
    sys.exit(main())
