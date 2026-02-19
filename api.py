from fastapi import FastAPI
from mcp_server.server import MCPServer

app = FastAPI(title="Silver Tier AI Employee MCP Server")

# Initialize your custom MCP server
mcp_server = MCPServer()


@app.get("/")
def root():
    return mcp_server.get_server_info()


@app.get("/tools")
def list_tools():
    return mcp_server.list_tools()


@app.post("/tools/{tool_name}")
def call_tool(tool_name: str, arguments: dict):
    return mcp_server.call_tool(tool_name, arguments)
