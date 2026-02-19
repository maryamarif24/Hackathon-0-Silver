"""Gmail IMAP watcher for Silver Tier AI Employee.

Monitors Gmail inbox via IMAP and creates tasks from incoming emails.
"""
import imaplib
import email
from email.message import Message
from email.header import decode_header
import logging
import time
from pathlib import Path
from typing import Optional, List, Dict, Any
from datetime import datetime

from src.models.task import Task
from src.services.file_service import FileService
from src.lib.audit_logger import get_audit_logger
from src.lib.folder_manager import get_vault_root


class GmailWatcher:
    """Watches Gmail inbox via IMAP and creates tasks from emails.

    Monitors Gmail inbox for new emails and converts them to tasks
    in the Inbox folder for processing by the reasoning loop.
    """

    def __init__(self, config: Dict[str, Any]):
        """Initialize Gmail watcher.

        Args:
            config: Gmail configuration dictionary with:
                - imap_host: IMAP server host
                - imap_port: IMAP server port
                - use_ssl: Whether to use SSL
                - username: Gmail username
                - password: Gmail app password
                - check_interval: Seconds between checks
        """
        self.config = config
        self.vault_root = get_vault_root()
        self.file_service = FileService()
        self.audit_logger = get_audit_logger()

        # Validate configuration
        required_fields = ['imap_host', 'imap_port', 'username', 'password']
        for field in required_fields:
            if field not in config:
                raise ValueError(f"Missing required config field: {field}")

        self.imap_host = config['imap_host']
        self.imap_port = config['imap_port']
        self.use_ssl = config.get('use_ssl', True)
        self.username = config['username']
        self.password = config['password']
        self.check_interval = config.get('check_interval', 600)  # 10 minutes default

        self.inbox_dir = self.vault_root / "Inbox"
        self.inbox_dir.mkdir(parents=True, exist_ok=True)

        # Track processed email IDs to avoid duplicates
        self.processed_ids_file = self.vault_root / ".gmail_processed_ids.txt"
        self.processed_ids = self._load_processed_ids()

        logging.info("Gmail watcher initialized")

    def _load_processed_ids(self) -> set:
        """Load set of processed email IDs.

        Returns:
            Set of processed email IDs
        """
        if not self.processed_ids_file.exists():
            return set()

        try:
            with open(self.processed_ids_file, 'r') as f:
                return set(line.strip() for line in f if line.strip())
        except Exception as e:
            logging.error(f"Failed to load processed IDs: {e}")
            return set()

    def _save_processed_id(self, email_id: str) -> None:
        """Save processed email ID.

        Args:
            email_id: Email ID to save
        """
        try:
            with open(self.processed_ids_file, 'a') as f:
                f.write(f"{email_id}\n")

            self.processed_ids.add(email_id)

        except Exception as e:
            logging.error(f"Failed to save processed ID: {e}")

    def connect(self) -> Optional[imaplib.IMAP4_SSL]:
        """Connect to Gmail IMAP server.

        Returns:
            IMAP connection or None if failed
        """
        try:
            if self.use_ssl:
                mail = imaplib.IMAP4_SSL(self.imap_host, self.imap_port)
            else:
                mail = imaplib.IMAP4(self.imap_host, self.imap_port)

            mail.login(self.username, self.password)

            logging.info("Connected to Gmail IMAP")

            return mail

        except imaplib.IMAP4.error as e:
            logging.error(f"IMAP authentication failed: {e}")
            return None
        except Exception as e:
            logging.error(f"Failed to connect to Gmail: {e}")
            return None

    def fetch_new_emails(self, mail: imaplib.IMAP4_SSL) -> List[Dict[str, Any]]:
        """Fetch new unread emails from inbox.

        Args:
            mail: IMAP connection

        Returns:
            List of email data dictionaries
        """
        try:
            # Select inbox
            mail.select('INBOX')

            # Search for unread emails
            status, messages = mail.search(None, 'UNSEEN')

            if status != 'OK':
                logging.error("Failed to search for emails")
                return []

            email_ids = messages[0].split()

            if not email_ids:
                logging.debug("No new emails")
                return []

            emails = []

            for email_id in email_ids:
                email_id_str = email_id.decode()

                # Skip if already processed
                if email_id_str in self.processed_ids:
                    continue

                # Fetch email
                status, msg_data = mail.fetch(email_id, '(RFC822)')

                if status != 'OK':
                    logging.error(f"Failed to fetch email {email_id_str}")
                    continue

                # Parse email
                email_body = msg_data[0][1]
                email_message = email.message_from_bytes(email_body)

                email_data = self._parse_email(email_message, email_id_str)

                if email_data:
                    emails.append(email_data)

            logging.info(f"Fetched {len(emails)} new emails")

            return emails

        except Exception as e:
            logging.error(f"Failed to fetch emails: {e}")
            return []

    def _parse_email(self, email_message: Message,
                    email_id: str) -> Optional[Dict[str, Any]]:
        """Parse email message into structured data.

        Args:
            email_message: Email message object
            email_id: Email ID

        Returns:
            Email data dictionary or None if parsing failed
        """
        try:
            # Extract subject
            subject = email_message.get('Subject', 'No Subject')
            subject = self._decode_header(subject)

            # Extract from
            from_header = email_message.get('From', 'Unknown')
            from_address = self._decode_header(from_header)

            # Extract date
            date_str = email_message.get('Date', '')
            received_date = datetime.now()  # Fallback to now

            # Extract body
            body = self._extract_body(email_message)

            return {
                'id': email_id,
                'subject': subject,
                'from': from_address,
                'date': received_date,
                'body': body
            }

        except Exception as e:
            logging.error(f"Failed to parse email {email_id}: {e}")
            return None

    def _decode_header(self, header: str) -> str:
        """Decode email header.

        Args:
            header: Header string

        Returns:
            Decoded header string
        """
        try:
            decoded_parts = decode_header(header)
            decoded_str = ''

            for part, encoding in decoded_parts:
                if isinstance(part, bytes):
                    decoded_str += part.decode(encoding or 'utf-8', errors='ignore')
                else:
                    decoded_str += part

            return decoded_str

        except Exception as e:
            logging.error(f"Failed to decode header: {e}")
            return header

    def _extract_body(self, email_message: Message) -> str:
        """Extract email body text.

        Args:
            email_message: Email message object

        Returns:
            Email body text
        """
        body = ''

        try:
            if email_message.is_multipart():
                for part in email_message.walk():
                    content_type = part.get_content_type()

                    if content_type == 'text/plain':
                        payload = part.get_payload(decode=True)
                        if payload:
                            body += payload.decode('utf-8', errors='ignore')
                    elif content_type == 'text/html' and not body:
                        # Use HTML as fallback if no plain text
                        payload = part.get_payload(decode=True)
                        if payload:
                            body += payload.decode('utf-8', errors='ignore')
            else:
                payload = email_message.get_payload(decode=True)
                if payload:
                    body = payload.decode('utf-8', errors='ignore')

        except Exception as e:
            logging.error(f"Failed to extract body: {e}")

        return body.strip()

    def create_task_from_email(self, email_data: Dict[str, Any]) -> Optional[Task]:
        """Create task from email data.

        Args:
            email_data: Email data dictionary

        Returns:
            Created task or None if failed
        """
        try:
            task_id = f"gmail-{email_data['id']}"

            task = Task(
                id=task_id,
                title=f"Email: {email_data['subject']}",
                created=email_data['date'],
                priority='medium',
                source='gmail',
                status='pending',
                tags=['email', 'gmail', 'inbox'],
                body=f"""# Email from Gmail

**From**: {email_data['from']}
**Subject**: {email_data['subject']}
**Date**: {email_data['date'].isoformat()}

## Message

{email_data['body']}
"""
            )

            # Save task to Inbox
            task_file = self.inbox_dir / f"{task_id}.md"

            if self.file_service.write_task(task, task_file):
                logging.info(f"Created task from email: {task_id}")

                # Log task creation
                self.audit_logger.log_task_created(
                    task_id,
                    task.title,
                    'gmail'
                )

                # Mark email as processed
                self._save_processed_id(email_data['id'])

                return task

            return None

        except Exception as e:
            logging.error(f"Failed to create task from email: {e}")
            return None

    def check_once(self) -> int:
        """Check for new emails once.

        Returns:
            Number of tasks created
        """
        logging.info("Checking Gmail for new emails...")

        # Connect to Gmail
        mail = self.connect()

        if mail is None:
            logging.error("Failed to connect to Gmail")
            return 0

        try:
            # Fetch new emails
            emails = self.fetch_new_emails(mail)

            # Create tasks from emails
            tasks_created = 0

            for email_data in emails:
                task = self.create_task_from_email(email_data)

                if task:
                    tasks_created += 1

            logging.info(f"Created {tasks_created} tasks from emails")

            return tasks_created

        finally:
            # Close connection
            try:
                mail.close()
                mail.logout()
            except Exception as e:
                logging.error(f"Failed to close IMAP connection: {e}")

    def watch_continuous(self) -> None:
        """Watch Gmail continuously at configured interval.

        Runs indefinitely, checking for new emails at regular intervals.
        """
        logging.info(f"Starting continuous Gmail watching (interval: {self.check_interval}s)")

        while True:
            try:
                self.check_once()

            except Exception as e:
                logging.error(f"Error in Gmail watcher: {e}")

            # Wait for next check
            time.sleep(self.check_interval)


def main():
    """Main entry point for Gmail watcher."""
    import yaml

    # Load configuration
    config_path = Path(__file__).parent.parent.parent / "mcp_server" / "config.md"

    if not config_path.exists():
        print(f"Configuration file not found: {config_path}")
        return 1

    with open(config_path, 'r', encoding='utf-8') as f:
        content = f.read()

    # Extract Gmail config
    import re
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
        print("Gmail configuration not found in config.md")
        return 1

    # Create and run watcher
    watcher = GmailWatcher(gmail_config)

    print("Gmail watcher started. Press Ctrl+C to stop.")

    try:
        watcher.watch_continuous()
    except KeyboardInterrupt:
        print("\nGmail watcher stopped")

    return 0


if __name__ == '__main__':
    import sys
    sys.exit(main())
