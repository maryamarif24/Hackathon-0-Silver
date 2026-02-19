"""Email skill for Silver Tier AI Employee.

Sends emails via MCP server based on task requirements.
"""
import logging
import re
from typing import Dict, Any, Optional

from src.skills.base_skill import BaseSkill, SkillMetadata, SkillCategory
from src.models.task import Task


class EmailSkill(BaseSkill):
    """Skill for sending emails through MCP server.

    Parses task content to extract email parameters and sends
    emails via the MCP server's email tool.
    """

    def get_metadata(self) -> SkillMetadata:
        """Get skill metadata.

        Returns:
            SkillMetadata for email skill
        """
        return SkillMetadata(
            name="email_skill",
            description="Send emails via MCP server based on task requirements",
            category=SkillCategory.COMMUNICATION,
            version="1.0.0",
            requires_approval=True,  # Email sending requires approval
            required_tools=["send_email"],  # Requires MCP email tool
            author="system"
        )

    def validate_context(self, context: Dict[str, Any]) -> bool:
        """Validate execution context.

        Args:
            context: Execution context

        Returns:
            True if valid, False otherwise
        """
        # Check base requirements
        if not super().validate_context(context):
            return False

        # Check for task
        if 'task' not in context:
            logging.error("Email skill requires 'task' in context")
            return False

        return True

    def execute(self, context: Dict[str, Any]) -> Dict[str, Any]:
        """Execute email sending.

        Args:
            context: Execution context containing:
                - task: Task object with email details
                - mcp_client: MCP client for sending email
                - audit_logger: Audit logger

        Returns:
            Execution result
        """
        task = context['task']
        mcp_client = context['mcp_client']
        audit_logger = context['audit_logger']

        logging.info(f"Executing email skill for task: {task.id}")

        try:
            # Parse email parameters from task
            email_params = self._parse_email_params(task)

            if not email_params:
                raise ValueError("Failed to parse email parameters from task")

            # Validate email parameters
            validation_result = self._validate_email_params(email_params)

            if not validation_result['valid']:
                raise ValueError(f"Invalid email parameters: {validation_result['errors']}")

            # Send email via MCP client
            logging.info(f"Sending email to: {email_params['to']}")

            result = mcp_client.send_email(
                to=email_params['to'],
                subject=email_params['subject'],
                body=email_params['body'],
                html=email_params.get('html', False),
                cc=email_params.get('cc'),
                bcc=email_params.get('bcc')
            )

            # Log external action
            audit_logger.log_external_action(
                action_type='email',
                details={
                    'to': email_params['to'],
                    'subject': email_params['subject'],
                    'status': result.get('status', 'unknown')
                },
                plan_id=context.get('plan', {}).get('id')
            )

            logging.info(f"Email sent successfully: {result.get('status')}")

            return {
                'success': True,
                'result': result,
                'actions_taken': [
                    f"Sent email to {email_params['to']}",
                    f"Subject: {email_params['subject']}"
                ],
                'requires_approval': False  # Already approved if executing
            }

        except Exception as e:
            error_msg = f"Failed to send email: {e}"
            logging.error(error_msg)

            return {
                'success': False,
                'error': error_msg,
                'actions_taken': []
            }

    def _parse_email_params(self, task: Task) -> Optional[Dict[str, Any]]:
        """Parse email parameters from task content.

        Expected format in task body:
        To: recipient@example.com
        Subject: Email subject
        Body:
        Email body content here...

        Or structured format:
        ---
        to: recipient@example.com
        subject: Email subject
        cc: optional@example.com
        ---
        Body content here...

        Args:
            task: Task containing email details

        Returns:
            Dictionary with email parameters or None if parsing fails
        """
        content = task.body

        # Try structured format first (YAML-like)
        structured_params = self._parse_structured_format(content)
        if structured_params:
            return structured_params

        # Try simple format
        simple_params = self._parse_simple_format(content)
        if simple_params:
            return simple_params

        # Fallback: use task title as subject and body as content
        logging.warning("Using fallback email parsing")

        # Try to extract email from task body
        email_match = re.search(r'[\w\.-]+@[\w\.-]+\.\w+', content)

        if email_match:
            return {
                'to': email_match.group(0),
                'subject': task.title,
                'body': content,
                'html': False
            }

        return None

    def _parse_structured_format(self, content: str) -> Optional[Dict[str, Any]]:
        """Parse structured YAML-like format.

        Args:
            content: Task body content

        Returns:
            Email parameters or None
        """
        # Look for --- delimited header
        if not content.startswith('---'):
            return None

        parts = content.split('---', 2)
        if len(parts) < 3:
            return None

        header = parts[1].strip()
        body = parts[2].strip()

        params = {'body': body, 'html': False}

        # Parse header lines
        for line in header.split('\n'):
            if ':' not in line:
                continue

            key, value = line.split(':', 1)
            key = key.strip().lower()
            value = value.strip()

            if key in ['to', 'subject', 'cc', 'bcc']:
                params[key] = value
            elif key == 'html':
                params['html'] = value.lower() in ['true', 'yes', '1']

        # Validate required fields
        if 'to' in params and 'subject' in params:
            return params

        return None

    def _parse_simple_format(self, content: str) -> Optional[Dict[str, Any]]:
        """Parse simple key: value format.

        Args:
            content: Task body content

        Returns:
            Email parameters or None
        """
        params = {'html': False}

        lines = content.split('\n')
        body_start = 0

        for i, line in enumerate(lines):
            if ':' not in line:
                body_start = i
                break

            key, value = line.split(':', 1)
            key = key.strip().lower()
            value = value.strip()

            if key == 'to':
                params['to'] = value
            elif key == 'subject':
                params['subject'] = value
            elif key == 'cc':
                params['cc'] = value
            elif key == 'bcc':
                params['bcc'] = value
            elif key == 'body':
                body_start = i + 1
                break

        # Extract body
        if body_start < len(lines):
            params['body'] = '\n'.join(lines[body_start:]).strip()

        # Validate required fields
        if 'to' in params and 'subject' in params and 'body' in params:
            return params

        return None

    def _validate_email_params(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Validate email parameters.

        Args:
            params: Email parameters to validate

        Returns:
            Validation result with valid flag and errors list
        """
        errors = []

        # Check required fields
        if 'to' not in params or not params['to']:
            errors.append("Missing 'to' address")

        if 'subject' not in params or not params['subject']:
            errors.append("Missing 'subject'")

        if 'body' not in params or not params['body']:
            errors.append("Missing 'body'")

        # Validate email format
        if 'to' in params:
            if not self._is_valid_email(params['to']):
                errors.append(f"Invalid 'to' email format: {params['to']}")

        if 'cc' in params and params['cc']:
            if not self._is_valid_email(params['cc']):
                errors.append(f"Invalid 'cc' email format: {params['cc']}")

        if 'bcc' in params and params['bcc']:
            if not self._is_valid_email(params['bcc']):
                errors.append(f"Invalid 'bcc' email format: {params['bcc']}")

        return {
            'valid': len(errors) == 0,
            'errors': errors
        }

    def _is_valid_email(self, email: str) -> bool:
        """Validate email address format.

        Args:
            email: Email address to validate

        Returns:
            True if valid, False otherwise
        """
        pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
        return re.match(pattern, email) is not None


# Export skill class for dynamic loading
__all__ = ['EmailSkill']
