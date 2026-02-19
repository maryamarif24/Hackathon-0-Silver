"""CLI command for Silver Tier reasoning loop.

Provides command-line interface for running the scheduled reasoning loop.
Designed to be invoked by Windows Task Scheduler.
"""
import sys
import logging
import argparse
from pathlib import Path
from datetime import datetime

# Add project root to path
project_root = Path(__file__).parent.parent.parent
sys.path.insert(0, str(project_root))

from src.services.reasoning_loop import get_reasoning_loop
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

    log_file = log_dir / "silver_loop.log"

    logging.basicConfig(
        level=getattr(logging, log_level.upper()),
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        handlers=[
            logging.FileHandler(log_file),
            logging.StreamHandler()
        ]
    )


def run_once(verbose: bool = False) -> int:
    """Run reasoning loop once.

    Args:
        verbose: Enable verbose output

    Returns:
        Exit code (0 = success, 1 = failure)
    """
    try:
        if verbose:
            print(f"[{datetime.now().isoformat()}] Starting reasoning loop...")

        reasoning_loop = get_reasoning_loop()
        result = reasoning_loop.run_once()

        if result.get('success'):
            if verbose:
                print(f"[{datetime.now().isoformat()}] Reasoning loop completed successfully")
                print(f"  Tasks processed: {result.get('tasks_processed', 0)}")
                print(f"  Approvals processed: {result.get('approvals_processed', 0)}")

            return 0
        else:
            reason = result.get('reason', 'unknown')
            message = result.get('message', result.get('error', 'Unknown error'))

            if verbose:
                print(f"[{datetime.now().isoformat()}] Reasoning loop failed: {reason}")
                print(f"  Message: {message}")

            # Lock held is not an error - just means another instance is running
            if reason == 'lock_held':
                return 0

            return 1

    except Exception as e:
        error_msg = f"Fatal error in reasoning loop: {e}"
        logging.error(error_msg, exc_info=True)

        if verbose:
            print(f"[{datetime.now().isoformat()}] ERROR: {error_msg}")

        return 1


def run_continuous(interval: int = 600, verbose: bool = False) -> int:
    """Run reasoning loop continuously.

    Args:
        interval: Seconds between iterations (default: 600 = 10 minutes)
        verbose: Enable verbose output

    Returns:
        Exit code (0 = success, 1 = failure)
    """
    try:
        if verbose:
            print(f"[{datetime.now().isoformat()}] Starting continuous reasoning loop")
            print(f"  Interval: {interval} seconds ({interval // 60} minutes)")

        reasoning_loop = get_reasoning_loop()
        reasoning_loop.run_continuous(interval_seconds=interval)

        return 0

    except KeyboardInterrupt:
        if verbose:
            print(f"\n[{datetime.now().isoformat()}] Reasoning loop stopped by user")

        return 0

    except Exception as e:
        error_msg = f"Fatal error in continuous reasoning loop: {e}"
        logging.error(error_msg, exc_info=True)

        if verbose:
            print(f"[{datetime.now().isoformat()}] ERROR: {error_msg}")

        return 1


def show_status(verbose: bool = False) -> int:
    """Show reasoning loop status.

    Args:
        verbose: Enable verbose output

    Returns:
        Exit code (0 = success)
    """
    try:
        from src.services.approval_handler import get_approval_handler
        from src.lib.folder_manager import get_vault_root

        vault_root = get_vault_root()
        approval_handler = get_approval_handler()

        # Get processing summary
        summary = approval_handler.get_processing_summary()

        # Check for lock file
        lock_file = vault_root / ".reasoning_loop.lock"
        is_running = lock_file.exists()

        print(f"Silver Tier Reasoning Loop Status")
        print(f"=" * 50)
        print(f"Status: {'RUNNING' if is_running else 'IDLE'}")
        print(f"Lock file: {lock_file}")
        print()
        print(f"Approval Queue:")
        print(f"  Pending: {summary['pending_count']}")
        print(f"  Approved (ready): {summary['approved_ready_for_execution']}")
        print(f"  Rejected: {summary['rejected_count']}")
        print()

        # Count tasks in Needs_Action
        needs_action_dir = vault_root / "Needs_Action"
        if needs_action_dir.exists():
            task_count = len(list(needs_action_dir.glob("*.md")))
            print(f"Tasks in Needs_Action: {task_count}")
        else:
            print(f"Tasks in Needs_Action: 0")

        return 0

    except Exception as e:
        error_msg = f"Failed to get status: {e}"
        logging.error(error_msg)
        print(f"ERROR: {error_msg}")
        return 1


def main() -> int:
    """Main entry point for silver_loop CLI.

    Returns:
        Exit code
    """
    parser = argparse.ArgumentParser(
        description="Silver Tier AI Employee - Reasoning Loop",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Run once (for scheduled execution)
  python -m src.cli.silver_loop run

  # Run continuously with 10-minute interval
  python -m src.cli.silver_loop continuous

  # Run continuously with custom interval (5 minutes)
  python -m src.cli.silver_loop continuous --interval 300

  # Show status
  python -m src.cli.silver_loop status

  # Run with verbose output
  python -m src.cli.silver_loop run --verbose
        """
    )

    parser.add_argument(
        'command',
        choices=['run', 'continuous', 'status'],
        help='Command to execute'
    )

    parser.add_argument(
        '--interval',
        type=int,
        default=600,
        help='Interval in seconds for continuous mode (default: 600 = 10 minutes)'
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
    if args.command == 'run':
        return run_once(verbose=args.verbose)

    elif args.command == 'continuous':
        return run_continuous(interval=args.interval, verbose=args.verbose)

    elif args.command == 'status':
        return show_status(verbose=args.verbose)

    else:
        parser.print_help()
        return 1


if __name__ == '__main__':
    sys.exit(main())
