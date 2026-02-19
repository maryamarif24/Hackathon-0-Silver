"""CLI command for Gmail watcher.

Provides command-line interface for running the Gmail IMAP watcher.
Can be run manually or scheduled via Windows Task Scheduler.
"""
import sys
import logging
import argparse
from pathlib import Path
from datetime import datetime

# Add project root to path
project_root = Path(__file__).parent.parent.parent
sys.path.insert(0, str(project_root))

from src.watchers.gmail_watcher import GmailWatcher
from src.lib.audit_logger import get_audit_logger


def setup_logging(log_level: str = "INFO") -> None:
    """Setup logging configuration.

    Args:
        log_level: Logging level (DEBUG, INFO, WARNING, ERROR)
    """
    from src.lib.folder_manager import get_vault_root

    vault_root = get_vault_root()
    log_dir = vault_root / "logs"
    log_dir.mkdir(parents=True, exist_ok=True)

    log_file = log_dir / "gmail_watcher.log"

    logging.basicConfig(
        level=getattr(logging, log_level.upper()),
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        handlers=[
            logging.FileHandler(log_file),
            logging.StreamHandler()
        ]
    )


def load_gmail_config() -> dict:
    """Load Gmail configuration from config.md.

    Returns:
        Gmail configuration dictionary
    """
    import yaml
    import re

    config_path = project_root / "mcp_server" / "config.md"

    if not config_path.exists():
        raise FileNotFoundError(f"Configuration file not found: {config_path}")

    with open(config_path, 'r', encoding='utf-8') as f:
        content = f.read()

    # Extract Gmail config from YAML blocks
    yaml_blocks = re.findall(r'```yaml\n(.*?)\n```', content, re.DOTALL)

    for block in yaml_blocks:
        try:
            data = yaml.safe_load(block)
            if data and 'gmail' in data:
                return data['gmail']
        except yaml.YAMLError:
            continue

    raise ValueError("Gmail configuration not found in config.md")


def check_once(verbose: bool = False) -> int:
    """Check Gmail once for new emails.

    Args:
        verbose: Enable verbose output

    Returns:
        Exit code (0 = success, 1 = failure)
    """
    try:
        if verbose:
            print(f"[{datetime.now().isoformat()}] Checking Gmail for new emails...")

        # Load configuration
        config = load_gmail_config()

        # Create watcher
        watcher = GmailWatcher(config)

        # Check once
        tasks_created = watcher.check_once()

        if verbose:
            print(f"[{datetime.now().isoformat()}] Created {tasks_created} tasks from emails")

        return 0

    except Exception as e:
        error_msg = f"Failed to check Gmail: {e}"
        logging.error(error_msg, exc_info=True)

        if verbose:
            print(f"[{datetime.now().isoformat()}] ERROR: {error_msg}")

        return 1


def watch_continuous(interval: int = 600, verbose: bool = False) -> int:
    """Watch Gmail continuously.

    Args:
        interval: Seconds between checks (default: 600 = 10 minutes)
        verbose: Enable verbose output

    Returns:
        Exit code (0 = success, 1 = failure)
    """
    try:
        if verbose:
            print(f"[{datetime.now().isoformat()}] Starting continuous Gmail watching")
            print(f"  Interval: {interval} seconds ({interval // 60} minutes)")

        # Load configuration
        config = load_gmail_config()

        # Override check interval
        config['check_interval'] = interval

        # Create watcher
        watcher = GmailWatcher(config)

        # Watch continuously
        watcher.watch_continuous()

        return 0

    except KeyboardInterrupt:
        if verbose:
            print(f"\n[{datetime.now().isoformat()}] Gmail watcher stopped by user")

        return 0

    except Exception as e:
        error_msg = f"Fatal error in Gmail watcher: {e}"
        logging.error(error_msg, exc_info=True)

        if verbose:
            print(f"[{datetime.now().isoformat()}] ERROR: {error_msg}")

        return 1


def test_connection(verbose: bool = False) -> int:
    """Test Gmail IMAP connection.

    Args:
        verbose: Enable verbose output

    Returns:
        Exit code (0 = success, 1 = failure)
    """
    try:
        if verbose:
            print(f"[{datetime.now().isoformat()}] Testing Gmail IMAP connection...")

        # Load configuration
        config = load_gmail_config()

        # Create watcher
        watcher = GmailWatcher(config)

        # Test connection
        mail = watcher.connect()

        if mail is None:
            if verbose:
                print(f"[{datetime.now().isoformat()}] Connection failed")
            return 1

        # Close connection
        try:
            mail.close()
            mail.logout()
        except:
            pass

        if verbose:
            print(f"[{datetime.now().isoformat()}] Connection successful")
            print(f"  Host: {config['imap_host']}")
            print(f"  Port: {config['imap_port']}")
            print(f"  Username: {config['username']}")

        return 0

    except Exception as e:
        error_msg = f"Connection test failed: {e}"
        logging.error(error_msg)

        if verbose:
            print(f"[{datetime.now().isoformat()}] ERROR: {error_msg}")

        return 1


def show_status(verbose: bool = False) -> int:
    """Show Gmail watcher status.

    Args:
        verbose: Enable verbose output

    Returns:
        Exit code (0 = success)
    """
    try:
        from src.lib.folder_manager import get_vault_root

        vault_root = get_vault_root()

        # Check for processed IDs file
        processed_ids_file = vault_root / ".gmail_processed_ids.txt"

        if processed_ids_file.exists():
            with open(processed_ids_file, 'r') as f:
                processed_count = len([line for line in f if line.strip()])
        else:
            processed_count = 0

        # Count tasks from Gmail in Inbox
        inbox_dir = vault_root / "Inbox"
        gmail_tasks = 0

        if inbox_dir.exists():
            for task_file in inbox_dir.glob("gmail-*.md"):
                gmail_tasks += 1

        print(f"Gmail Watcher Status")
        print(f"=" * 50)
        print(f"Processed emails: {processed_count}")
        print(f"Gmail tasks in Inbox: {gmail_tasks}")
        print()

        # Show configuration
        try:
            config = load_gmail_config()
            print(f"Configuration:")
            print(f"  Host: {config['imap_host']}")
            print(f"  Port: {config['imap_port']}")
            print(f"  Username: {config['username']}")
            print(f"  Check interval: {config.get('check_interval', 600)}s")
        except Exception as e:
            print(f"Configuration: Error loading - {e}")

        return 0

    except Exception as e:
        error_msg = f"Failed to get status: {e}"
        logging.error(error_msg)
        print(f"ERROR: {error_msg}")
        return 1


def main() -> int:
    """Main entry point for gmail_watcher CLI.

    Returns:
        Exit code
    """
    parser = argparse.ArgumentParser(
        description="Silver Tier AI Employee - Gmail Watcher",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Check Gmail once (for scheduled execution)
  python -m src.cli.gmail_watcher_cli check

  # Watch continuously with 10-minute interval
  python -m src.cli.gmail_watcher_cli watch

  # Watch continuously with custom interval (5 minutes)
  python -m src.cli.gmail_watcher_cli watch --interval 300

  # Test IMAP connection
  python -m src.cli.gmail_watcher_cli test

  # Show status
  python -m src.cli.gmail_watcher_cli status

  # Run with verbose output
  python -m src.cli.gmail_watcher_cli check --verbose
        """
    )

    parser.add_argument(
        'command',
        choices=['check', 'watch', 'test', 'status'],
        help='Command to execute'
    )

    parser.add_argument(
        '--interval',
        type=int,
        default=600,
        help='Interval in seconds for watch mode (default: 600 = 10 minutes)'
    )

    parser.add_argument(
        '--verbose', '-v',
        action='store_true',
        help='Enable verbose output'
    )

    parser.add_argument(
        '--log-level',
        choices=['DEBUG', 'INFO', 'WARNING', 'ERROR'],
        default='INFO',
        help='Logging level (default: INFO)'
    )

    args = parser.parse_args()

    # Setup logging
    setup_logging(args.log_level)

    # Execute command
    if args.command == 'check':
        return check_once(verbose=args.verbose)

    elif args.command == 'watch':
        return watch_continuous(interval=args.interval, verbose=args.verbose)

    elif args.command == 'test':
        return test_connection(verbose=args.verbose)

    elif args.command == 'status':
        return show_status(verbose=args.verbose)

    else:
        parser.print_help()
        return 1


if __name__ == '__main__':
    sys.exit(main())
