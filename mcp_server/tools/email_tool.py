"""Email tool for MCP server.

Provides email sending capability via SMTP.
"""
import smtplib
import logging
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from typing import Dict, Any
from datetime import datetime, timedelta


class EmailTool:
    """Email sending tool using SMTP."""

    def __init__(self, config: Dict[str, Any]):
        """Initialize email tool with SMTP configuration.

        Args:
            config: SMTP configuration dictionary
        """
        self.config = config
        self.rate_limit = config.get('rate_limit', 100)  # emails per hour
        self.sent_timestamps = []

        # Validate configuration
        required_fields = ['host', 'port', 'username', 'password', 'from_address']
        for field in required_fields:
            if field not in config:
                raise ValueError(f"Missing required SMTP config field: {field}")

    def get_description(self) -> str:
        """Get tool description.

        Returns:
            Tool description string
        """
        return "Send email via SMTP. Supports plain text and HTML content."

    def get_input_schema(self) -> Dict[str, Any]:
        """Get JSON schema for tool inputs.

        Returns:
            JSON schema dictionary
        """
        return {
            "type": "object",
            "properties": {
                "to": {
                    "type": "string",
                    "description": "Recipient email address"
                },
                "subject": {
                    "type": "string",
                    "description": "Email subject line"
                },
                "body": {
                    "type": "string",
                    "description": "Email body content (plain text or HTML)"
                },
                "html": {
                    "type": "boolean",
                    "description": "Whether body is HTML (default: false)",
                    "default": False
                },
                "cc": {
                    "type": "string",
                    "description": "CC email address (optional)"
                },
                "bcc": {
                    "type": "string",
                    "description": "BCC email address (optional)"
                }
            },
            "required": ["to", "subject", "body"]
        }

    def execute(self, arguments: Dict[str, Any]) -> Dict[str, Any]:
        """Execute email sending.

        Args:
            arguments: Tool arguments (to, subject, body, html, cc, bcc)

        Returns:
            Execution result dictionary
        """
        # Validate required arguments
        required = ['to', 'subject', 'body']
        for field in required:
            if field not in arguments:
                raise ValueError(f"Missing required argument: {field}")

        # Check rate limit
        if not self._check_rate_limit():
            raise RuntimeError(
                f"Rate limit exceeded: {self.rate_limit} emails per hour"
            )

        # Extract arguments
        to_address = arguments['to']
        subject = arguments['subject']
        body = arguments['body']
        is_html = arguments.get('html', False)
        cc_address = arguments.get('cc')
        bcc_address = arguments.get('bcc')

        # Validate email addresses
        self._validate_email(to_address)
        if cc_address:
            self._validate_email(cc_address)
        if bcc_address:
            self._validate_email(bcc_address)

        # Create message
        msg = MIMEMultipart('alternative') if is_html else MIMEText(body)

        if is_html:
            # Add plain text and HTML parts
            text_part = MIMEText(body, 'plain')
            html_part = MIMEText(body, 'html')
            msg.attach(text_part)
            msg.attach(html_part)

        msg['From'] = self.config['from_address']
        msg['To'] = to_address
        msg['Subject'] = subject

        if cc_address:
            msg['Cc'] = cc_address
        if bcc_address:
            msg['Bcc'] = bcc_address

        # Send email
        try:
            with smtplib.SMTP(self.config['host'], self.config['port']) as server:
                if self.config.get('use_tls', True):
                    server.starttls()

                server.login(self.config['username'], self.config['password'])

                # Build recipient list
                recipients = [to_address]
                if cc_address:
                    recipients.append(cc_address)
                if bcc_address:
                    recipients.append(bcc_address)

                server.sendmail(
                    self.config['from_address'],
                    recipients,
                    msg.as_string()
                )

            # Record timestamp for rate limiting
            self.sent_timestamps.append(datetime.now())

            logging.info(f"Email sent successfully to {to_address}")

            return {
                'status': 'sent',
                'to': to_address,
                'subject': subject,
                'timestamp': datetime.now().isoformat()
            }

        except smtplib.SMTPException as e:
            error_msg = f"SMTP error: {str(e)}"
            logging.error(error_msg)
            raise RuntimeError(error_msg)
        except Exception as e:
            error_msg = f"Failed to send email: {str(e)}"
            logging.error(error_msg)
            raise RuntimeError(error_msg)

    def _check_rate_limit(self) -> bool:
        """Check if rate limit allows sending another email.

        Returns:
            True if within rate limit, False otherwise
        """
        # Remove timestamps older than 1 hour
        one_hour_ago = datetime.now() - timedelta(hours=1)
        self.sent_timestamps = [
            ts for ts in self.sent_timestamps
            if ts > one_hour_ago
        ]

        # Check if under limit
        return len(self.sent_timestamps) < self.rate_limit

    def _validate_email(self, email: str) -> None:
        """Validate email address format.

        Args:
            email: Email address to validate

        Raises:
            ValueError: If email format is invalid
        """
        import re

        # Basic email validation regex
        pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'

        if not re.match(pattern, email):
            raise ValueError(f"Invalid email address: {email}")
