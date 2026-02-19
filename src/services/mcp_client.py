"""MCP client for Silver Tier AI Employee.

Provides interface for Agent Skills to communicate with MCP server.
"""
import logging
from typing import Dict, Any, List, Optional
from pathlib import Path
import sys

# Add mcp_server to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent.parent / "mcp_server"))

from mcp_server.server import MCPServer


class MCPClient:
    """Client for communicating with MCP server.

    Provides a clean interface for Agent Skills to execute external actions
    through the MCP server without direct API access.
    """

    def __init__(self, config_path: Optional[Path] = None):
        """Initialize MCP client.

        Args:
            config_path: Path to MCP server config file
        """
        self.config_path = config_path
        self.server: Optional[MCPServer] = None
        self._initialize_server()

    def _initialize_server(self) -> None:
        """Initialize connection to MCP server."""
        try:
            self.server = MCPServer(self.config_path)
            logging.info("MCP client connected to server")
        except Exception as e:
            logging.error(f"Failed to initialize MCP server: {e}")
            raise RuntimeError(f"MCP client initialization failed: {e}")

    def list_tools(self) -> List[Dict[str, Any]]:
        """List all available tools from MCP server.

        Returns:
            List of tool definitions with schemas
        """
        if not self.server:
            raise RuntimeError("MCP server not initialized")

        try:
            tools = self.server.list_tools()
            logging.debug(f"Listed {len(tools)} available tools")
            return tools
        except Exception as e:
            logging.error(f"Failed to list tools: {e}")
            raise RuntimeError(f"Failed to list tools: {e}")

    def call_tool(self, tool_name: str, arguments: Dict[str, Any]) -> Dict[str, Any]:
        """Execute a tool via MCP server.

        Args:
            tool_name: Name of the tool to execute
            arguments: Tool arguments

        Returns:
            Tool execution result

        Raises:
            RuntimeError: If tool execution fails
        """
        if not self.server:
            raise RuntimeError("MCP server not initialized")

        try:
            logging.info(f"Calling tool: {tool_name}")
            result = self.server.call_tool(tool_name, arguments)

            if not result.get('success', False):
                error = result.get('error', 'Unknown error')
                logging.error(f"Tool execution failed: {error}")
                raise RuntimeError(f"Tool execution failed: {error}")

            logging.info(f"Tool {tool_name} executed successfully")
            return result.get('result', {})

        except Exception as e:
            logging.error(f"Failed to call tool {tool_name}: {e}")
            raise RuntimeError(f"Failed to call tool {tool_name}: {e}")

    def send_email(self, to: str, subject: str, body: str,
                   html: bool = False, cc: Optional[str] = None,
                   bcc: Optional[str] = None) -> Dict[str, Any]:
        """Send email via MCP server.

        Args:
            to: Recipient email address
            subject: Email subject
            body: Email body content
            html: Whether body is HTML (default: False)
            cc: CC email address (optional)
            bcc: BCC email address (optional)

        Returns:
            Email sending result
        """
        arguments = {
            'to': to,
            'subject': subject,
            'body': body,
            'html': html
        }

        if cc:
            arguments['cc'] = cc
        if bcc:
            arguments['bcc'] = bcc

        return self.call_tool('send_email', arguments)

    def post_facebook_page(self, message: str, link: Optional[str] = None,
                          published: bool = True) -> Dict[str, Any]:
        """Post to Facebook Page via MCP server.

        Args:
            message: Post message content
            link: Optional URL to include in post
            published: Whether to publish immediately (default: True)

        Returns:
            Facebook posting result
        """
        arguments = {
            'message': message,
            'published': published
        }

        if link:
            arguments['link'] = link

        return self.call_tool('post_facebook_page', arguments)

    def get_server_info(self) -> Dict[str, Any]:
        """Get MCP server information.

        Returns:
            Server metadata and capabilities
        """
        if not self.server:
            raise RuntimeError("MCP server not initialized")

        try:
            info = self.server.get_server_info()
            return info
        except Exception as e:
            logging.error(f"Failed to get server info: {e}")
            raise RuntimeError(f"Failed to get server info: {e}")

    def verify_connection(self) -> bool:
        """Verify connection to MCP server is working.

        Returns:
            True if connection is healthy, False otherwise
        """
        try:
            info = self.get_server_info()
            tools = self.list_tools()

            # Check that we have the required tools
            required_tools = ['send_email', 'post_facebook_page']
            available_tools = [tool['name'] for tool in tools]

            for required in required_tools:
                if required not in available_tools:
                    logging.error(f"Required tool not available: {required}")
                    return False

            logging.info("MCP connection verified successfully")
            return True

        except Exception as e:
            logging.error(f"Connection verification failed: {e}")
            return False

    def close(self) -> None:
        """Close connection to MCP server."""
        if self.server:
            logging.info("MCP client connection closed")
            self.server = None


# Singleton instance for global access
_mcp_client_instance: Optional[MCPClient] = None


def get_mcp_client(config_path: Optional[Path] = None) -> MCPClient:
    """Get singleton MCP client instance.

    Args:
        config_path: Path to MCP server config file (only used on first call)

    Returns:
        MCPClient instance
    """
    global _mcp_client_instance

    if _mcp_client_instance is None:
        _mcp_client_instance = MCPClient(config_path)

    return _mcp_client_instance


def reset_mcp_client() -> None:
    """Reset singleton MCP client instance.

    Useful for testing or reconfiguration.
    """
    global _mcp_client_instance

    if _mcp_client_instance:
        _mcp_client_instance.close()
        _mcp_client_instance = None
