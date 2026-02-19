# Gmail Monitoring Workflow

This document describes the complete Gmail IMAP monitoring workflow in Silver Tier AI Employee.

## Overview

The Gmail monitoring workflow enables the AI Employee to automatically create tasks from incoming emails. The system monitors a Gmail inbox via IMAP and converts unread emails into tasks for processing by the reasoning loop.

**Key Features**:
- Automatic email monitoring via IMAP
- Converts emails to structured tasks
- Duplicate prevention
- Configurable check interval
- Complete audit trail

## Architecture

```
Gmail Inbox → IMAP Connection → Email Parsing → Task Creation → Inbox Folder
     ↓              ↓                  ↓              ↓              ↓
  Unread      Gmail Watcher      Extract Data    Task File    Reasoning Loop
  Emails      (IMAP Client)      (Headers/Body)  (Markdown)   (Processing)
```

## Components

### 1. Gmail Watcher (`src/watchers/gmail_watcher.py`)

**Purpose**: Monitors Gmail inbox via IMAP and creates tasks from emails.

**Capabilities**:
- Connect to Gmail via IMAP/SSL
- Fetch unread emails
- Parse email headers (from, subject, date)
- Extract email body (plain text preferred)
- Create tasks in Inbox folder
- Track processed email IDs
- Prevent duplicate processing

**Configuration**: `mcp_server/config.md`

### 2. Gmail Watcher CLI (`src/cli/gmail_watcher_cli.py`)

**Purpose**: Command-line interface for running the Gmail watcher.

**Commands**:
- `check`: Check Gmail once
- `watch`: Watch continuously
- `test`: Test IMAP connection
- `status`: Show watcher status

### 3. Processed IDs Tracking

**File**: `.gmail_processed_ids.txt` (in vault root)

**Purpose**: Tracks processed email IDs to prevent duplicates.

**Format**: One email ID per line

## Workflow Steps

### Step 1: Configuration

Configure Gmail IMAP settings in `mcp_server/config.md`:

```yaml
gmail:
  imap_host: imap.gmail.com
  imap_port: 993
  use_ssl: true
  username: your-email@gmail.com
  password: YOUR_GMAIL_APP_PASSWORD
  check_interval: 600  # seconds (10 minutes)
```

### Step 2: Enable IMAP in Gmail

1. Go to Gmail → Settings (gear icon) → See all settings
2. Click "Forwarding and POP/IMAP" tab
3. In "IMAP access" section, select "Enable IMAP"
4. Click "Save Changes"

### Step 3: Generate App-Specific Password

1. Go to Google Account → Security → 2-Step Verification
2. Scroll to "App passwords"
3. Generate password for "Mail" on "Windows Computer"
4. Use generated password in config (not your regular password)

### Step 4: Run Gmail Watcher

**Check once** (for scheduled execution):
```bash
python -m src.cli.gmail_watcher_cli check --verbose
```

**Watch continuously**:
```bash
python -m src.cli.gmail_watcher_cli watch --verbose
```

**Test connection**:
```bash
python -m src.cli.gmail_watcher_cli test
```

### Step 5: Email Processing

1. Gmail watcher connects to IMAP server
2. Searches for unread emails in inbox
3. For each unread email:
   - Checks if already processed (ID in `.gmail_processed_ids.txt`)
   - Parses email headers and body
   - Creates task file in `Inbox/`
   - Saves email ID to processed list
4. Tasks ready for reasoning loop processing

### Step 6: Task Format

Tasks created from emails follow this format:

```markdown
---
id: gmail-[email-id]
title: Email: [subject]
created: [date]
priority: medium
source: gmail
status: pending
tags:
  - email
  - gmail
  - inbox
---

# Email from Gmail

**From**: sender@example.com
**Subject**: Email subject
**Date**: 2024-01-15T10:00:00

## Message

Email body content here...
```

## Configuration

### Gmail Settings (`mcp_server/config.md`)

```yaml
gmail:
  imap_host: imap.gmail.com
  imap_port: 993
  use_ssl: true
  username: your-email@gmail.com
  password: YOUR_GMAIL_APP_PASSWORD
  check_interval: 600  # seconds (10 minutes)
```

### Configuration Fields

- **imap_host**: IMAP server hostname (imap.gmail.com for Gmail)
- **imap_port**: IMAP port (993 for SSL)
- **use_ssl**: Use SSL/TLS encryption (true for Gmail)
- **username**: Full Gmail address
- **password**: App-specific password (NOT regular password)
- **check_interval**: Seconds between checks (default: 600 = 10 minutes)

## Security

### App-Specific Password

- **Required**: Gmail requires app-specific passwords for IMAP access
- **Not regular password**: Never use your regular Gmail password
- **2-Step Verification**: Must be enabled to generate app passwords
- **Rotation**: Rotate passwords every 60 days

### Credential Security

- Password stored in `mcp_server/config.md`
- Config file in `.gitignore` (never committed)
- Use environment variables for production
- Passwords redacted in audit logs

### IMAP Security

- SSL/TLS encryption for all connections
- Secure authentication via OAuth2 (app passwords)
- Read-only access to inbox (no deletion)
- No modification of emails

## Duplicate Prevention

### How It Works

1. Each email has unique ID from IMAP server
2. After processing, ID saved to `.gmail_processed_ids.txt`
3. Before processing, watcher checks if ID already in file
4. Duplicate emails skipped automatically

### Processed IDs File

**Location**: `.gmail_processed_ids.txt` (vault root)

**Format**:
```
email-id-1
email-id-2
email-id-3
```

**Management**:
- Automatically created on first run
- Appended with each processed email
- Can grow large over time (consider periodic cleanup)

## Audit Trail

All Gmail watcher actions logged to `logs/audit.jsonl`:

```json
{
  "timestamp": "2024-01-15T10:30:00",
  "event_type": "task_created",
  "entity_id": "gmail-12345",
  "entity_type": "task",
  "details": {
    "title": "Email: Project Update",
    "source": "gmail"
  }
}
```

## Testing

### Validate Configuration

```bash
python tests/validate_gmail_config.py
```

This validates:
- Configuration file exists
- All required fields present
- IMAP connection successful
- Inbox accessible

### Automated Test

```bash
python tests/test_gmail_workflow.py
```

This tests:
- Configuration loading
- IMAP connection
- Email parsing
- Task creation
- Duplicate prevention
- Audit trail

### Manual Test

1. **Send test email** to configured Gmail account
2. **Run watcher once**:
   ```bash
   python -m src.cli.gmail_watcher_cli check --verbose
   ```
3. **Verify task created** in `Inbox/` folder
4. **Check logs**:
   - `logs/gmail_watcher.log`
   - `logs/audit.jsonl`
   - `.gmail_processed_ids.txt`

## Troubleshooting

### Connection Failed

**Symptoms**:
- "Connection failed" error
- "Authentication failed" error

**Check**:
1. IMAP enabled in Gmail settings
2. Using app-specific password (not regular password)
3. 2-Step Verification enabled
4. Username is full email address
5. Network allows IMAP connections (port 993)
6. No firewall blocking IMAP

**Solution**:
1. Verify IMAP enabled: Gmail → Settings → Forwarding and POP/IMAP
2. Generate new app password: Google Account → Security → App passwords
3. Update password in `mcp_server/config.md`

### No Emails Fetched

**Symptoms**:
- Watcher runs but no tasks created
- "No new emails" in logs

**Check**:
1. Emails are unread in inbox
2. Not in spam or other folders
3. Email IDs not in `.gmail_processed_ids.txt`
4. IMAP search working correctly

**Solution**:
1. Mark emails as unread in Gmail
2. Move emails to inbox (not labels/folders)
3. Check `.gmail_processed_ids.txt` for duplicates

### Duplicate Tasks Created

**Symptoms**:
- Same email creates multiple tasks
- Duplicate task files in Inbox

**Check**:
1. `.gmail_processed_ids.txt` exists and writable
2. Email IDs being saved correctly
3. No concurrent watcher instances running

**Solution**:
1. Ensure `.gmail_processed_ids.txt` has write permissions
2. Stop all watcher instances before running
3. Check for lock files or multiple processes

### Email Parsing Failed

**Symptoms**:
- Tasks created but missing content
- Garbled text in task body

**Check**:
1. Email encoding (UTF-8 preferred)
2. Email format (plain text vs HTML)
3. Special characters in subject/body

**Solution**:
- Watcher prefers plain text over HTML
- Falls back to HTML if no plain text
- Handles encoding errors gracefully

## Best Practices

1. **Use app-specific passwords** (never regular password)
2. **Enable 2-Step Verification** (required for app passwords)
3. **Monitor logs regularly** (check for errors)
4. **Rotate passwords every 60 days**
5. **Keep check interval reasonable** (10 minutes default)
6. **Clean up processed IDs periodically** (file can grow large)
7. **Test configuration before scheduling**
8. **Use dedicated Gmail account** (optional but recommended)

## Scheduling

### Windows Task Scheduler

1. Open Task Scheduler
2. Create Basic Task
3. Set trigger: Every 10 minutes
4. Set action: Run program
   - Program: `python`
   - Arguments: `-m src.cli.gmail_watcher_cli check`
   - Start in: `D:\path\to\AI_Employee_Vault`
5. Save and enable

### Alternative: Continuous Mode

Run watcher continuously in background:

```bash
# Run in separate terminal/process
python -m src.cli.gmail_watcher_cli watch
```

**Note**: Continuous mode keeps connection open, may be more efficient for frequent checks.

## Integration with Other Workflows

### Email Response Automation

When Gmail watcher creates task from email:
1. Task moves to Needs_Action
2. Reasoning loop generates response plan
3. Plan may include email reply via email_skill
4. Approval workflow ensures human oversight
5. Reply sent via SMTP

### Email-Triggered Actions

Emails can trigger various actions:
1. Email with "post to facebook" → Facebook posting task
2. Email with "send reminder" → Scheduled email task
3. Email with "create task" → Custom task creation

### Filtering and Routing

Future enhancement: Filter emails by:
- Sender
- Subject keywords
- Labels/folders
- Priority

## Limitations

1. **IMAP only**: No support for other protocols
2. **Unread emails only**: Read emails not processed
3. **Inbox only**: Other folders not monitored
4. **No attachments**: Attachments not extracted
5. **Plain text preferred**: HTML parsing basic
6. **No email deletion**: Emails remain in Gmail
7. **No email modification**: Cannot mark as read/archive

## Future Enhancements

- Attachment extraction and storage
- HTML email rendering
- Email threading support
- Multiple folder monitoring
- Advanced filtering rules
- Email archiving after processing
- OAuth2 direct authentication
- Multiple Gmail account support

## Performance

### Resource Usage

- **Memory**: Minimal (processes one email at a time)
- **Network**: Low (only fetches unread emails)
- **Disk**: Grows with processed IDs file
- **CPU**: Minimal (mostly I/O bound)

### Scalability

- **Email volume**: Handles hundreds of emails per check
- **Check frequency**: Can run every minute if needed
- **Concurrent instances**: Not recommended (use lock file)

### Optimization Tips

1. Increase check interval for low email volume
2. Decrease check interval for high email volume
3. Clean up old processed IDs periodically
4. Use continuous mode for frequent checks
5. Monitor log file size

## Support

For Gmail-specific issues:
- Gmail Help: https://support.google.com/mail/
- IMAP Settings: https://support.google.com/mail/answer/7126229
- App Passwords: https://support.google.com/accounts/answer/185833

For system issues:
- Check logs in `logs/` directory
- Review audit trail in `logs/audit.jsonl`
- Verify configuration in `mcp_server/config.md`
- Test connection with validation script

## Compliance

### Gmail Terms of Service

This system complies with Gmail Terms of Service:
- Uses official IMAP protocol
- No scraping or automation violations
- Respects rate limits
- Read-only access to emails

### Privacy

- Emails processed locally only
- No cloud storage of email content
- Credentials stored locally
- Audit trail for transparency
