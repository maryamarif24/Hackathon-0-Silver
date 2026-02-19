"""Facebook skill for Silver Tier AI Employee.

Posts to Facebook Page via MCP server based on task requirements.
"""
import logging
import re
from typing import Dict, Any, Optional

from src.skills.base_skill import BaseSkill, SkillMetadata, SkillCategory
from src.models.task import Task


class FacebookSkill(BaseSkill):
    """Skill for posting to Facebook Page through MCP server.

    Parses task content to extract post parameters and publishes
    to Facebook Page via the MCP server's Facebook tool.
    """

    def get_metadata(self) -> SkillMetadata:
        """Get skill metadata.

        Returns:
            SkillMetadata for Facebook skill
        """
        return SkillMetadata(
            name="facebook_skill",
            description="Post to Facebook Page via MCP server based on task requirements",
            category=SkillCategory.COMMUNICATION,
            version="1.0.0",
            requires_approval=True,  # Facebook posting requires approval
            required_tools=["post_facebook_page"],  # Requires MCP Facebook tool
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
            logging.error("Facebook skill requires 'task' in context")
            return False

        return True

    def execute(self, context: Dict[str, Any]) -> Dict[str, Any]:
        """Execute Facebook posting.

        Args:
            context: Execution context containing:
                - task: Task object with post details
                - mcp_client: MCP client for posting
                - audit_logger: Audit logger

        Returns:
            Execution result
        """
        task = context['task']
        mcp_client = context['mcp_client']
        audit_logger = context['audit_logger']

        logging.info(f"Executing Facebook skill for task: {task.id}")

        try:
            # Parse post parameters from task
            post_params = self._parse_post_params(task)

            if not post_params:
                raise ValueError("Failed to parse Facebook post parameters from task")

            # Validate post parameters
            validation_result = self._validate_post_params(post_params)

            if not validation_result['valid']:
                raise ValueError(f"Invalid post parameters: {validation_result['errors']}")

            # Post to Facebook via MCP client
            logging.info(f"Posting to Facebook Page: {post_params['message'][:50]}...")

            result = mcp_client.post_facebook_page(
                message=post_params['message'],
                link=post_params.get('link'),
                published=post_params.get('published', True)
            )

            # Log external action
            audit_logger.log_external_action(
                action_type='facebook_post',
                details={
                    'post_id': result.get('post_id'),
                    'message_preview': post_params['message'][:100],
                    'status': result.get('status', 'unknown')
                },
                plan_id=context.get('plan', {}).get('id')
            )

            logging.info(f"Facebook post created successfully: {result.get('post_id')}")

            return {
                'success': True,
                'result': result,
                'actions_taken': [
                    f"Posted to Facebook Page",
                    f"Post ID: {result.get('post_id', 'unknown')}"
                ],
                'requires_approval': False  # Already approved if executing
            }

        except Exception as e:
            error_msg = f"Failed to post to Facebook: {e}"
            logging.error(error_msg)

            return {
                'success': False,
                'error': error_msg,
                'actions_taken': []
            }

    def _parse_post_params(self, task: Task) -> Optional[Dict[str, Any]]:
        """Parse Facebook post parameters from task content.

        Expected format in task body:
        Message: Post content here...
        Link: https://example.com (optional)
        Published: true (optional, default: true)

        Or structured format:
        ---
        message: Post content here...
        link: https://example.com
        published: true
        ---

        Or simple format (entire body is the message):
        Just the post content...

        Args:
            task: Task containing post details

        Returns:
            Dictionary with post parameters or None if parsing fails
        """
        content = task.body

        # Try structured format first (YAML-like)
        structured_params = self._parse_structured_format(content)
        if structured_params:
            return structured_params

        # Try simple key: value format
        simple_params = self._parse_simple_format(content)
        if simple_params:
            return simple_params

        # Fallback: use entire body as message
        logging.info("Using fallback Facebook post parsing (entire body as message)")

        return {
            'message': content.strip(),
            'published': True
        }

    def _parse_structured_format(self, content: str) -> Optional[Dict[str, Any]]:
        """Parse structured YAML-like format.

        Args:
            content: Task body content

        Returns:
            Post parameters or None
        """
        # Look for --- delimited header
        if not content.startswith('---'):
            return None

        parts = content.split('---', 2)
        if len(parts) < 2:
            return None

        header = parts[1].strip()

        # If there's content after the second ---, use it as message
        message_from_body = parts[2].strip() if len(parts) > 2 else None

        params = {'published': True}

        # Parse header lines
        for line in header.split('\n'):
            if ':' not in line:
                continue

            key, value = line.split(':', 1)
            key = key.strip().lower()
            value = value.strip()

            if key == 'message':
                params['message'] = value
            elif key == 'link':
                params['link'] = value
            elif key == 'published':
                params['published'] = value.lower() in ['true', 'yes', '1']

        # Use body content as message if not specified in header
        if 'message' not in params and message_from_body:
            params['message'] = message_from_body

        # Validate required fields
        if 'message' in params and params['message']:
            return params

        return None

    def _parse_simple_format(self, content: str) -> Optional[Dict[str, Any]]:
        """Parse simple key: value format.

        Args:
            content: Task body content

        Returns:
            Post parameters or None
        """
        params = {'published': True}

        lines = content.split('\n')
        message_start = 0

        for i, line in enumerate(lines):
            if ':' not in line:
                message_start = i
                break

            key, value = line.split(':', 1)
            key = key.strip().lower()
            value = value.strip()

            if key == 'message':
                message_start = i + 1
                break
            elif key == 'link':
                params['link'] = value
            elif key == 'published':
                params['published'] = value.lower() in ['true', 'yes', '1']

        # Extract message
        if 'message' not in params:
            if message_start < len(lines):
                params['message'] = '\n'.join(lines[message_start:]).strip()

        # Validate required fields
        if 'message' in params and params['message']:
            return params

        return None

    def _validate_post_params(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Validate Facebook post parameters.

        Args:
            params: Post parameters to validate

        Returns:
            Validation result with valid flag and errors list
        """
        errors = []

        # Check required fields
        if 'message' not in params or not params['message']:
            errors.append("Missing 'message' content")

        # Validate message length (Facebook has limits)
        if 'message' in params:
            message_length = len(params['message'])

            if message_length > 63206:  # Facebook's character limit
                errors.append(f"Message too long: {message_length} characters (max: 63206)")

            if message_length == 0:
                errors.append("Message cannot be empty")

        # Validate link format if provided
        if 'link' in params and params['link']:
            if not self._is_valid_url(params['link']):
                errors.append(f"Invalid link URL format: {params['link']}")

        return {
            'valid': len(errors) == 0,
            'errors': errors
        }

    def _is_valid_url(self, url: str) -> bool:
        """Validate URL format.

        Args:
            url: URL to validate

        Returns:
            True if valid, False otherwise
        """
        # Basic URL validation
        pattern = r'^https?://[^\s/$.?#].[^\s]*$'
        return re.match(pattern, url, re.IGNORECASE) is not None


# Export skill class for dynamic loading
__all__ = ['FacebookSkill']
