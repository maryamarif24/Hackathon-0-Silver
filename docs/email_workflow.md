# Email Automation Workflow

This document describes the complete email automation workflow in Silver Tier AI Employee.

## Overview

The email automation workflow enables the AI Employee to send emails on behalf of the user through a human-approved process. All email actions require explicit human approval before execution.

## Architecture

```
Task Creation → Plan Generation → Approval Request → Human Approval → Email Sending
     ↓               ↓                  ↓                  ↓              ↓
   Inbox      Needs_Action      Pending_Approval      Approved         Done
```

## Components

### 1. Email Skill (`Skills/email_skill.py`)

**Purpose**: Parses email parameters from tasks and sends emails via MCP server.

**Capabilities**:
- Parse structured email format (YAML-like)
- Parse simple key:value format
- Validate email addresses
- Send emails via MCP client
- Log all email actions to audit trail

**Required Tools**: `send_email` (MCP)

**Approval Required**: Yes

### 2. MCP Email Tool (`mcp_server/tools/email_tool.py`)

**Purpose**: Provides SMTP email sending capability.

**Features**:
- SMTP with TLS support
- Rate limiting (configurable emails per hour)
- HTML and plain text support
- CC/BCC support
- Email validation

**Configuration**: `mcp_server/config.md`

### 3. Planner Skill (`Skills/planner_skill.py`)

**Purpose**: Analyzes tasks and generates execution plans.

**Email Detection**: Identifies email tasks by keywords:
- email, send, mail, message, notify, contact

**Plan Generation**: Creates plans with `email_skill` when email detected.

## Workflow Steps

### Step 1: Task Creation

Create a task in the `Inbox` folder with email details:

```markdown
---
id: email-task-001
title: Send project update email
created: 2024-01-15T10:00:00
priority: medium
source: manual
status: pending
tags:
  - email
---

# Email Task

---
to: recipient@example.com
subject: Project Update
---

Hello,

This is the project update email content.

Best regards
```

**Supported Formats**:

1. **Structured Format** (Recommended):
```
---
to: recipient@example.com
subject: Email Subject
cc: optional@example.com
---
Email body content here...
```

2. **Simple Format**:
```
To: recipient@example.com
Subject: Email Subject
Body:
Email body content here...
```

3. **Fallback**: Entire body as email content (requires email address in text)

### Step 2: Task Processing

1. Move task from `Inbox` to `Needs_Action`
2. Reasoning loop scans `Needs_Action` folder
3. Planner skill analyzes task and detects email requirement
4. Plan generated with `email_skill` in `skills_required`

### Step 3: Approval Request

1. System detects plan requires approval (email_skill)
2. Approval request created with:
   - Action type: "email"
   - Risk level: Based on task priority
   - Action description: Email details
   - Rationale: Why approval needed
3. Approval file created in `Pending_Approval` folder

### Step 4: Human Approval

**Human Action Required**:
1. Review approval request in `Pending_Approval` folder
2. Verify email recipient, subject, and content
3. Make decision:
   - **Approve**: Move file to `Approved` folder
   - **Reject**: Move file to `Rejected` folder

### Step 5: Email Sending

1. Reasoning loop detects approved request
2. Approval handler executes plan
3. Email skill parses email parameters
4. MCP client sends email via SMTP
5. Audit log records email action
6. Task moved to `Done` folder

## Configuration

### SMTP Settings (`mcp_server/config.md`)

```yaml
smtp:
  host: smtp.gmail.com
  port: 587
  use_tls: true
  username: YOUR_EMAIL@gmail.com
  password: YOUR_GMAIL_APP_PASSWORD
  from_address: YOUR_EMAIL@gmail.com
  rate_limit: 100  # emails per hour
```

### Gmail App-Specific Password

1. Go to Google Account → Security → 2-Step Verification
2. Generate app-specific password
3. Replace `YOUR_GMAIL_APP_PASSWORD` in config

## Security

### Approval Enforcement

- **All email actions require human approval**
- Approval middleware blocks execution without approval
- Approval status tracked in folder structure
- Audit trail logs all approval decisions

### Credential Security

- SMTP credentials stored in `mcp_server/config.md`
- Config file in `.gitignore` (never committed)
- Passwords redacted in audit logs
- Use environment variables for production

### Rate Limiting

- Configurable rate limit (default: 100 emails/hour)
- Prevents accidental email flooding
- Rate limit enforced by MCP email tool

## Audit Trail

All email actions are logged to `logs/audit.jsonl`:

```json
{
  "timestamp": "2024-01-15T10:30:00",
  "event_type": "email_sent",
  "entity_id": "plan-001",
  "entity_type": "plan",
  "details": {
    "to": "recipient@example.com",
    "subject": "Project Update",
    "status": "sent"
  }
}
```

## Testing

### Manual Test

1. Create test task in `Inbox/test_email.md`
2. Move to `Needs_Action`
3. Run reasoning loop: `python -m src.cli.silver_loop run`
4. Check `Pending_Approval` for approval request
5. Move approval to `Approved`
6. Run reasoning loop again
7. Verify email sent and task in `Done`

### Automated Test

```bash
python tests/test_email_workflow.py
```

This runs end-to-end tests covering:
- Task creation
- Skill loading
- Plan generation
- Approval workflow
- Audit trail verification

## Troubleshooting

### Email Not Sending

**Check**:
1. SMTP credentials configured correctly
2. Gmail app-specific password valid
3. MCP server initialized successfully
4. Approval granted (file in `Approved` folder)
5. Rate limit not exceeded

**Logs**:
- `logs/silver_loop.log` - Reasoning loop execution
- `logs/audit.jsonl` - Audit trail events
- `logs/errors.log` - Error messages

### Approval Not Detected

**Check**:
1. Approval file moved to `Approved` folder (not copied)
2. Filename matches approval ID exactly
3. Reasoning loop running (check lock file)

### Email Parsing Failed

**Check**:
1. Email format matches supported formats
2. Valid email address in `to` field
3. Subject and body not empty
4. Task body contains email details

## Best Practices

1. **Always test with safe recipients first**
2. **Review approval requests carefully**
3. **Use descriptive task titles**
4. **Include context in email body**
5. **Monitor audit logs regularly**
6. **Rotate credentials every 60 days**
7. **Keep rate limits reasonable**
8. **Back up important emails separately**

## Example Tasks

### Simple Email

```markdown
---
id: simple-email-001
title: Send meeting reminder
priority: low
---

---
to: team@example.com
subject: Team Meeting Tomorrow
---

Reminder: Team meeting tomorrow at 10 AM.
```

### Email with CC

```markdown
---
id: email-with-cc-001
title: Send project report
priority: high
---

---
to: manager@example.com
subject: Q1 Project Report
cc: team@example.com
---

Please find the Q1 project report attached.
```

### HTML Email

```markdown
---
id: html-email-001
title: Send newsletter
priority: medium
---

---
to: subscribers@example.com
subject: Monthly Newsletter
html: true
---

<h1>Monthly Newsletter</h1>
<p>Welcome to our monthly newsletter!</p>
```

## Integration with Other Workflows

### Gmail Watcher Integration

When Gmail watcher is implemented (Phase 5), incoming emails can trigger:
1. Automatic task creation
2. Email response generation
3. Approval workflow for replies

### Scheduled Email

Tasks can be created programmatically for scheduled emails:
1. Create task with future timestamp
2. Reasoning loop processes when ready
3. Approval workflow ensures human oversight

## Limitations

1. **No direct API access**: All emails go through MCP server
2. **Human approval required**: Cannot send emails autonomously
3. **Rate limited**: Configurable limit prevents flooding
4. **SMTP only**: No support for other email protocols
5. **Single sender**: All emails from configured account

## Future Enhancements

- Email templates
- Attachment support
- Email threading/replies
- Scheduled sending
- Bulk email support
- Email analytics
