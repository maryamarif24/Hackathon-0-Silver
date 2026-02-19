# MCP Server Folder

**Purpose**: MCP server configuration, credentials, and audit logs for external integrations.

## Silver Tier MCP Server Boundary

All external integrations must go through a single MCP server. This folder contains configuration and logs.

### Structure

```
mcp_server/
├── README.md           # This file
├── config.md           # MCP server configuration (create manually)
└── logs/               # Audit logs for all external actions
```

### Configuration File (config.md)

Create `config.md` with your MCP server settings:

```markdown
---
mcp_version: 1.0.0
server_url: [MCP server endpoint]
enabled_tools:
  - email_send
  - facebook_page_post
rate_limits:
  email: 100/hour
  facebook: 50/hour
---

# MCP Server Configuration

## Credentials
[Store API keys and tokens here - NOT in vault markdown files]

## Tool Endpoints
- Email: [endpoint]
- Facebook Pages: [endpoint]

## Authentication
[Auth method and configuration]
```

### Audit Logs

All external actions are logged to `logs/` with:
- Timestamp
- Tool used
- Request parameters
- Response status
- Execution outcome

### Security

- Credentials stored here, NOT in vault markdown files
- MCP server handles authentication and rate limiting
- All API calls go through MCP server (no direct calls from Claude)
- Single server boundary enforced
