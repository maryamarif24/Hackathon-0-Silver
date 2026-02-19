# MCP Server Tool Contracts

**Feature**: 002-silver-tier-upgrade
**Date**: 2026-02-13
**MCP Server**: Local Python MCP server

## Overview

This document defines the tool contracts for the MCP server that provides external integration capabilities for the Silver Tier AI Employee. All external actions (email sending, Facebook posting) must go through these MCP tools.

---

## Tool: send_email

**Purpose**: Send email to external recipients via SMTP

**Requires Approval**: Yes (always)

### Input Schema

```json
{
  "type": "object",
  "properties": {
    "to": {
      "type": "string",
      "format": "email",
      "description": "Recipient email address"
    },
    "subject": {
      "type": "string",
      "minLength": 1,
      "maxLength": 200,
      "description": "Email subject line"
    },
    "body": {
      "type": "string",
      "minLength": 1,
      "description": "Email body content (plain text or HTML)"
    },
    "cc": {
      "type": "array",
      "items": {
        "type": "string",
        "format": "email"
      },
      "description": "Optional CC recipients"
    },
    "bcc": {
      "type": "array",
      "items": {
        "type": "string",
        "format": "email"
      },
      "description": "Optional BCC recipients"
    }
  },
  "required": ["to", "subject", "body"]
}
```

### Output Schema

```json
{
  "type": "object",
  "properties": {
    "message_id": {
      "type": "string",
      "description": "Unique message identifier from SMTP server"
    },
    "status": {
      "type": "string",
      "enum": ["sent", "failed"],
      "description": "Delivery status"
    },
    "timestamp": {
      "type": "string",
      "format": "date-time",
      "description": "ISO 8601 timestamp of send attempt"
    },
    "error": {
      "type": "string",
      "description": "Error message if status is 'failed'"
    }
  },
  "required": ["message_id", "status", "timestamp"]
}
```

### Example Request

```json
{
  "to": "client@example.com",
  "subject": "Project Update - Week of Feb 10-14",
  "body": "Dear Client,\n\nHere is your weekly project update...",
  "cc": []
}
```

### Example Response (Success)

```json
{
  "message_id": "<abc123@mail.example.com>",
  "status": "sent",
  "timestamp": "2026-02-13T10:45:00Z"
}
```

### Example Response (Failure)

```json
{
  "message_id": "local-001",
  "status": "failed",
  "timestamp": "2026-02-13T10:45:00Z",
  "error": "SMTP connection timeout"
}
```

### Error Codes

| Code | Description | Mitigation |
|------|-------------|------------|
| SMTP_CONNECTION_FAILED | Cannot connect to SMTP server | Check network, verify SMTP settings |
| SMTP_AUTH_FAILED | Authentication failed | Verify credentials in config.md |
| INVALID_RECIPIENT | Recipient email address invalid | Validate email format |
| RATE_LIMIT_EXCEEDED | SMTP rate limit reached | Implement exponential backoff |
| MESSAGE_TOO_LARGE | Email exceeds size limit | Reduce body size or remove attachments |

### Security Requirements

- SMTP credentials stored in `mcp_server/config.md` (not in vault)
- Use TLS/SSL for SMTP connection
- Validate recipient email addresses before sending
- Log all send attempts to audit trail
- Never expose credentials in error messages

### Rate Limits

- Maximum 100 emails per hour (configurable)
- Exponential backoff on rate limit errors
- Queue emails for retry if rate limit exceeded

---

## Tool: post_facebook_page

**Purpose**: Post content to Facebook Page via Graph API

**Requires Approval**: Yes (always)

### Input Schema

```json
{
  "type": "object",
  "properties": {
    "message": {
      "type": "string",
      "minLength": 1,
      "maxLength": 63206,
      "description": "Post content (text)"
    },
    "page_id": {
      "type": "string",
      "description": "Facebook Page ID (optional, uses default from config)"
    },
    "link": {
      "type": "string",
      "format": "uri",
      "description": "Optional URL to include in post"
    },
    "published": {
      "type": "boolean",
      "default": true,
      "description": "Whether to publish immediately or save as draft"
    }
  },
  "required": ["message"]
}
```

### Output Schema

```json
{
  "type": "object",
  "properties": {
    "post_id": {
      "type": "string",
      "description": "Facebook post ID"
    },
    "status": {
      "type": "string",
      "enum": ["published", "failed"],
      "description": "Posting status"
    },
    "timestamp": {
      "type": "string",
      "format": "date-time",
      "description": "ISO 8601 timestamp of post attempt"
    },
    "url": {
      "type": "string",
      "format": "uri",
      "description": "URL to view the post on Facebook"
    },
    "error": {
      "type": "string",
      "description": "Error message if status is 'failed'"
    }
  },
  "required": ["post_id", "status", "timestamp"]
}
```

### Example Request

```json
{
  "message": "Excited to announce our new product launch! Check it out at our website.",
  "link": "https://example.com/product",
  "published": true
}
```

### Example Response (Success)

```json
{
  "post_id": "123456789_987654321",
  "status": "published",
  "timestamp": "2026-02-13T10:50:00Z",
  "url": "https://www.facebook.com/123456789/posts/987654321"
}
```

### Example Response (Failure)

```json
{
  "post_id": "local-001",
  "status": "failed",
  "timestamp": "2026-02-13T10:50:00Z",
  "error": "Invalid OAuth access token"
}
```

### Error Codes

| Code | Description | Mitigation |
|------|-------------|------------|
| INVALID_TOKEN | Page Access Token expired or invalid | Refresh token, update config.md |
| RATE_LIMIT_EXCEEDED | Graph API rate limit reached | Implement exponential backoff |
| PERMISSION_DENIED | Token lacks required permissions | Verify token has `pages_manage_posts` permission |
| INVALID_PAGE_ID | Page ID not found or inaccessible | Verify Page ID in config.md |
| MESSAGE_TOO_LONG | Message exceeds 63,206 character limit | Truncate message |
| SPAM_DETECTED | Facebook flagged content as spam | Review content, avoid spammy patterns |

### Security Requirements

- Page Access Token stored in `mcp_server/config.md` (not in vault)
- Use long-lived tokens (60-day expiration)
- Validate token before posting
- Log all post attempts to audit trail
- Never expose token in error messages
- Reject any requests for personal profile posting

### Rate Limits

- Maximum 50 posts per hour (configurable)
- Exponential backoff on rate limit errors
- Queue posts for retry if rate limit exceeded

### Personal Profile Protection

**CRITICAL**: This tool MUST reject any attempts to post to personal Facebook profiles.

**Detection**:
- Check if `page_id` is provided and valid
- Verify token is Page Access Token (not User Access Token)
- Validate token has `pages_manage_posts` permission

**Rejection**:
- Return error: "Personal profile automation is prohibited"
- Log rejection attempt to audit trail
- Do not make any API calls

---

## Tool: get_gmail_emails (Internal - Gmail Watcher)

**Purpose**: Fetch new emails from Gmail via IMAP

**Requires Approval**: No (read-only operation)

**Note**: This is an internal tool used by the Gmail watcher, not exposed via MCP server.

### Input Schema

```json
{
  "type": "object",
  "properties": {
    "since": {
      "type": "string",
      "format": "date-time",
      "description": "Fetch emails received after this timestamp"
    },
    "limit": {
      "type": "integer",
      "minimum": 1,
      "maximum": 100,
      "default": 50,
      "description": "Maximum number of emails to fetch"
    },
    "filter_spam": {
      "type": "boolean",
      "default": true,
      "description": "Exclude spam and trash folders"
    }
  }
}
```

### Output Schema

```json
{
  "type": "object",
  "properties": {
    "emails": {
      "type": "array",
      "items": {
        "type": "object",
        "properties": {
          "email_id": {
            "type": "string",
            "description": "Gmail message ID"
          },
          "from": {
            "type": "string",
            "description": "Sender email address"
          },
          "subject": {
            "type": "string",
            "description": "Email subject"
          },
          "body": {
            "type": "string",
            "description": "Email body (plain text)"
          },
          "received_at": {
            "type": "string",
            "format": "date-time",
            "description": "ISO 8601 timestamp"
          },
          "labels": {
            "type": "array",
            "items": {
              "type": "string"
            },
            "description": "Gmail labels"
          }
        }
      }
    },
    "count": {
      "type": "integer",
      "description": "Number of emails fetched"
    },
    "has_more": {
      "type": "boolean",
      "description": "Whether more emails are available"
    }
  }
}
```

### Error Codes

| Code | Description | Mitigation |
|------|-------------|------------|
| IMAP_CONNECTION_FAILED | Cannot connect to Gmail IMAP | Check network, verify IMAP enabled |
| IMAP_AUTH_FAILED | Authentication failed | Verify app-specific password |
| RATE_LIMIT_EXCEEDED | Gmail rate limit reached | Exponential backoff |
| FOLDER_NOT_FOUND | IMAP folder not accessible | Verify folder exists |

---

## MCP Server Configuration

**Location**: `mcp_server/config.md`

### Configuration Schema

```yaml
---
mcp_version: 1.0.0
server_port: 3000
log_level: info
---

# MCP Server Configuration

## SMTP Settings

```yaml
smtp:
  host: smtp.gmail.com
  port: 587
  use_tls: true
  username: ${SMTP_USERNAME}
  password: ${SMTP_PASSWORD}
  from_address: ${SMTP_FROM_ADDRESS}
  rate_limit: 100  # emails per hour
```

## Facebook Settings

```yaml
facebook:
  api_version: v19.0
  page_id: ${FACEBOOK_PAGE_ID}
  page_access_token: ${FACEBOOK_PAGE_ACCESS_TOKEN}
  rate_limit: 50  # posts per hour
```

## Gmail Settings

```yaml
gmail:
  imap_host: imap.gmail.com
  imap_port: 993
  use_ssl: true
  username: ${GMAIL_USERNAME}
  password: ${GMAIL_APP_PASSWORD}
  check_interval: 600  # seconds (10 minutes)
```

## Security

- All `${VARIABLE}` values should be set as environment variables
- Never commit credentials to version control
- Rotate tokens every 60 days
- Use app-specific passwords for Gmail
```

---

## Audit Trail Format

All MCP tool invocations are logged to `mcp_server/logs/audit.log` in JSON Lines format:

```json
{"timestamp": "2026-02-13T10:45:00Z", "tool": "send_email", "request_id": "mcp-req-001", "user": "HP", "status": "success", "duration_ms": 1250, "params": {"to": "client@example.com", "subject": "Project Update"}}
{"timestamp": "2026-02-13T10:50:00Z", "tool": "post_facebook_page", "request_id": "mcp-req-002", "user": "HP", "status": "success", "duration_ms": 890, "params": {"message": "Product launch announcement"}}
```

---

## Testing

### Manual Testing

**Email Tool**:
```bash
# Test send_email tool
curl -X POST http://localhost:3000/tools/send_email \
  -H "Content-Type: application/json" \
  -d '{"to": "test@example.com", "subject": "Test", "body": "Test email"}'
```

**Facebook Tool**:
```bash
# Test post_facebook_page tool
curl -X POST http://localhost:3000/tools/post_facebook_page \
  -H "Content-Type: application/json" \
  -d '{"message": "Test post", "published": false}'
```

### Integration Testing

- Verify approval workflow prevents direct tool invocation
- Test error handling for each error code
- Verify audit trail logging
- Test rate limiting behavior
- Verify personal profile protection
