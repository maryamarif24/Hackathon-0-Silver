"""MCP Server for Silver Tier AI Employee.

Provides external integration capabilities via Model Context Protocol.
Exposes tools for email sending and Facebook Page posting.
"""
import json
import logging
from pathlib import Path
from typing import Dict, Any, List, Optional
from datetime import datetime
import yaml
from mcp_server.tools.imap_tool import IMAPTool


class MCPServer:
    """MCP Server implementing Model Context Protocol for external integrations."""

    def __init__(self, config_path: Optional[Path] = None):
        """Initialize MCP server with configuration.

        Args:
            config_path: Path to config.md file (default: mcp_server/config.md)
        """
        self.config_path = config_path or Path(__file__).parent / "config.md"
        self.config = self._load_config()
        self.tools: Dict[str, Any] = {}
        self.audit_log_path = Path(__file__).parent / "logs" / "audit.log"

        # Setup logging
        self._setup_logging()

        # Register tools
        self._register_tools()

        logging.info("MCP Server initialized")

    def _load_config(self) -> Dict[str, Any]:
        """Load configuration from config.md file.

        Returns:
            Dictionary with configuration sections
        """
        if not self.config_path.exists():
            raise FileNotFoundError(f"Configuration file not found: {self.config_path}")

        with open(self.config_path, 'r', encoding='utf-8') as f:
            content = f.read()

        # Extract YAML blocks from markdown
        config = {
            'smtp': {},
            'facebook': {},
            'gmail': {}
        }

        # Parse YAML code blocks
        import re
        yaml_blocks = re.findall(r'```yaml\n(.*?)\n```', content, re.DOTALL)

        for block in yaml_blocks:
            try:
                data = yaml.safe_load(block)
                if data:
                    # Merge into config based on keys
                    if 'smtp' in data:
                        config['smtp'].update(data['smtp'])
                    if 'facebook' in data:
                        config['facebook'].update(data['facebook'])
                    if 'gmail' in data:
                        config['gmail'].update(data['gmail'])
            except yaml.YAMLError as e:
                logging.warning(f"Failed to parse YAML block: {e}")

        return config

    def _setup_logging(self) -> None:
        """Setup audit logging for MCP server operations."""
        # Ensure logs directory exists
        self.audit_log_path.parent.mkdir(parents=True, exist_ok=True)

        # Configure logging
        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
            handlers=[
                logging.FileHandler(self.audit_log_path),
                logging.StreamHandler()
            ]
        )

    def _register_tools(self) -> None:
        """Register available MCP tools."""
        # Import tool implementations
        from mcp_server.tools.email_tool import EmailTool
        from mcp_server.tools.facebook_tool import FacebookTool
        from mcp_server.tools.imap_tool import IMAPTool
        
        self.tools['read_unread_emails'] = IMAPTool(self.config['gmail'])
        logging.info("Registered tool: read_unread_emails")


        # Register email tool
        self.tools['send_email'] = EmailTool(self.config['smtp'])
        logging.info("Registered tool: send_email")

        # Register Facebook tool
        self.tools['post_facebook_page'] = FacebookTool(self.config['facebook'])
        logging.info("Registered tool: post_facebook_page")

    def list_tools(self) -> List[Dict[str, Any]]:
        """List all available tools with their schemas.

        Returns:
            List of tool definitions following MCP protocol
        """
        tool_definitions = []

        for tool_name, tool_instance in self.tools.items():
            tool_definitions.append({
                'name': tool_name,
                'description': tool_instance.get_description(),
                'inputSchema': tool_instance.get_input_schema()
            })

        return tool_definitions

    def call_tool(self, tool_name: str, arguments: Dict[str, Any]) -> Dict[str, Any]:
        """Execute a tool with given arguments.

        Args:
            tool_name: Name of the tool to execute
            arguments: Tool arguments

        Returns:
            Tool execution result
        """
        if tool_name not in self.tools:
            error_msg = f"Tool not found: {tool_name}"
            logging.error(error_msg)
            return {
                'success': False,
                'error': error_msg
            }

        # Audit log the tool call
        self._audit_log(tool_name, arguments)

        try:
            tool = self.tools[tool_name]
            result = tool.execute(arguments)

            # Log result
            logging.info(f"Tool {tool_name} executed successfully")

            return {
                'success': True,
                'result': result
            }
        except Exception as e:
            error_msg = f"Tool execution failed: {str(e)}"
            logging.error(error_msg, exc_info=True)
            return {
                'success': False,
                'error': error_msg
            }

    def _audit_log(self, tool_name: str, arguments: Dict[str, Any]) -> None:
        """Log tool execution for audit trail.

        Args:
            tool_name: Name of the tool
            arguments: Tool arguments (sensitive data redacted)
        """
        # Redact sensitive fields
        safe_args = arguments.copy()
        sensitive_fields = ['password', 'token', 'access_token', 'api_key']

        for field in sensitive_fields:
            if field in safe_args:
                safe_args[field] = '***REDACTED***'

        audit_entry = {
            'timestamp': datetime.now().isoformat(),
            'tool': tool_name,
            'arguments': safe_args
        }

        logging.info(f"AUDIT: {json.dumps(audit_entry)}")

    def get_server_info(self) -> Dict[str, Any]:
        """Get MCP server information.

        Returns:
            Server metadata
        """
        return {
            'name': 'Silver Tier MCP Server',
            'version': '1.0.0',
            'protocol_version': '1.0.0',
            'capabilities': {
                'tools': True,
                'resources': False,
                'prompts': False
            },
            'tools': [tool['name'] for tool in self.list_tools()]
        }


def main():
    """Main entry point for MCP server."""
    server = MCPServer()

    # Print server info
    info = server.get_server_info()
    print(json.dumps(info, indent=2))

    # List available tools
    tools = server.list_tools()
    print("\nAvailable tools:")
    for tool in tools:
        print(f"  - {tool['name']}: {tool['description']}")


if __name__ == '__main__':
    main()
