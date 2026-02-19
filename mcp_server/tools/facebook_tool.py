"""Facebook tool for MCP server.

Provides Facebook Page posting capability via Graph API.
"""
import requests
import logging
from typing import Dict, Any
from datetime import datetime, timedelta


class FacebookTool:
    """Facebook Page posting tool using Graph API."""

    def __init__(self, config: Dict[str, Any]):
        """Initialize Facebook tool with Graph API configuration.

        Args:
            config: Facebook configuration dictionary
        """
        self.config = config
        self.rate_limit = config.get('rate_limit', 50)  # posts per hour
        self.post_timestamps = []

        # Validate configuration
        required_fields = ['api_version', 'page_id', 'page_access_token']
        for field in required_fields:
            if field not in config:
                raise ValueError(f"Missing required Facebook config field: {field}")

        # Build API base URL
        self.api_base = f"https://graph.facebook.com/{config['api_version']}"

    def get_description(self) -> str:
        """Get tool description.

        Returns:
            Tool description string
        """
        return "Post message to Facebook Page via Graph API. Supports text, links, and media."

    def get_input_schema(self) -> Dict[str, Any]:
        """Get JSON schema for tool inputs.

        Returns:
            JSON schema dictionary
        """
        return {
            "type": "object",
            "properties": {
                "message": {
                    "type": "string",
                    "description": "Post message content"
                },
                "link": {
                    "type": "string",
                    "description": "Optional URL to include in post"
                },
                "published": {
                    "type": "boolean",
                    "description": "Whether to publish immediately (default: true)",
                    "default": True
                }
            },
            "required": ["message"]
        }

    def execute(self, arguments: Dict[str, Any]) -> Dict[str, Any]:
        """Execute Facebook Page posting.

        Args:
            arguments: Tool arguments (message, link, published)

        Returns:
            Execution result dictionary
        """
        # Validate required arguments
        if 'message' not in arguments:
            raise ValueError("Missing required argument: message")

        # Check rate limit
        if not self._check_rate_limit():
            raise RuntimeError(
                f"Rate limit exceeded: {self.rate_limit} posts per hour"
            )

        # Extract arguments
        message = arguments['message']
        link = arguments.get('link')
        published = arguments.get('published', True)

        # Validate message
        if not message or not message.strip():
            raise ValueError("Message cannot be empty")

        # Build API request
        endpoint = f"{self.api_base}/{self.config['page_id']}/feed"

        payload = {
            'message': message,
            'access_token': self.config['page_access_token'],
            'published': published
        }

        if link:
            payload['link'] = link

        # Make API request
        try:
            response = requests.post(endpoint, data=payload, timeout=30)

            # Check response status
            if response.status_code != 200:
                error_data = response.json()
                error_msg = error_data.get('error', {}).get('message', 'Unknown error')
                raise RuntimeError(f"Facebook API error: {error_msg}")

            result = response.json()

            # Record timestamp for rate limiting
            self.post_timestamps.append(datetime.now())

            logging.info(f"Facebook post created successfully: {result.get('id')}")

            return {
                'status': 'posted',
                'post_id': result.get('id'),
                'message': message,
                'published': published,
                'timestamp': datetime.now().isoformat()
            }

        except requests.exceptions.Timeout:
            error_msg = "Facebook API request timed out"
            logging.error(error_msg)
            raise RuntimeError(error_msg)
        except requests.exceptions.RequestException as e:
            error_msg = f"Facebook API request failed: {str(e)}"
            logging.error(error_msg)
            raise RuntimeError(error_msg)
        except Exception as e:
            error_msg = f"Failed to post to Facebook: {str(e)}"
            logging.error(error_msg)
            raise RuntimeError(error_msg)

    def _check_rate_limit(self) -> bool:
        """Check if rate limit allows posting.

        Returns:
            True if within rate limit, False otherwise
        """
        # Remove timestamps older than 1 hour
        one_hour_ago = datetime.now() - timedelta(hours=1)
        self.post_timestamps = [
            ts for ts in self.post_timestamps
            if ts > one_hour_ago
        ]

        # Check if under limit
        return len(self.post_timestamps) < self.rate_limit

    def verify_token(self) -> Dict[str, Any]:
        """Verify Page Access Token is valid.

        Returns:
            Token verification result
        """
        endpoint = f"{self.api_base}/me"
        params = {
            'access_token': self.config['page_access_token']
        }

        try:
            response = requests.get(endpoint, params=params, timeout=10)

            if response.status_code != 200:
                return {
                    'valid': False,
                    'error': 'Invalid token'
                }

            data = response.json()

            return {
                'valid': True,
                'page_id': data.get('id'),
                'page_name': data.get('name')
            }

        except Exception as e:
            return {
                'valid': False,
                'error': str(e)
            }

    def get_page_info(self) -> Dict[str, Any]:
        """Get Facebook Page information.

        Returns:
            Page information dictionary
        """
        endpoint = f"{self.api_base}/{self.config['page_id']}"
        params = {
            'fields': 'id,name,category,fan_count',
            'access_token': self.config['page_access_token']
        }

        try:
            response = requests.get(endpoint, params=params, timeout=10)

            if response.status_code != 200:
                error_data = response.json()
                error_msg = error_data.get('error', {}).get('message', 'Unknown error')
                raise RuntimeError(f"Failed to get page info: {error_msg}")

            return response.json()

        except Exception as e:
            error_msg = f"Failed to get page info: {str(e)}"
            logging.error(error_msg)
            raise RuntimeError(error_msg)
