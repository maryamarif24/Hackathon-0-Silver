# Silver Tier AI Employee - Quick Start Guide

Get started with Silver Tier AI Employee in 5 minutes.

## Prerequisites

- Windows 10/11
- Python 3.11 or higher
- Gmail account (for email automation)
- Facebook Page (optional, for social media posting)

## Installation

### 1. Install Python Dependencies

```bash
# Using uv (recommended)
uv pip install -r requirements.txt

# Or using pip
pip install -r requirements.txt
```

### 2. Validate System

```bash
python tests/validate_system.py
```

This checks:
- Python version
- Dependencies installed
- Folder structure
- File permissions

## Configuration

### 3. Configure Email (SMTP)

Edit `mcp_server/config.md`:

```yaml
smtp:
  host: smtp.gmail.com
  port: 587
  use_tls: true
  username: your-email@gmail.com
  password: YOUR_APP_PASSWORD_HERE
  from_address: your-email@gmail.com
  rate_limit: 100
```

**Get Gmail App Password**:
1. Google Account → Security → 2-Step Verification
2. Generate app-specific password
3. Use this password (not your regular password)

**Validate**:
```bash
python tests/validate_email_config.py
```

### 4. Configure Facebook (Optional)

Edit `mcp_server/config.md`:

```yaml
facebook:
  api_version: v19.0
  page_id: YOUR_PAGE_ID_HERE
  page_access_token: YOUR_TOKEN_HERE
  rate_limit: 50
```

**Get Page Access Token**:
1. Facebook Developers → Graph API Explorer
2. Select your Page
3. Request `pages_manage_posts` permission
4. Generate long-lived token

**Validate**:
```bash
python tests/validate_facebook_config.py
```

### 5. Configure Gmail Monitoring (Optional)

Edit `mcp_server/config.md`:

```yaml
gmail:
  imap_host: imap.gmail.com
  imap_port: 993
  use_ssl: true
  username: your-email@gmail.com
  password: YOUR_APP_PASSWORD_HERE
  check_interval: 600
```

**Enable IMAP**:
1. Gmail → Settings → Forwarding and POP/IMAP
2. Enable IMAP
3. Save Changes

**Validate**:
```bash
python tests/validate_gmail_config.py
```

## First Run

### 6. Create Your First Task

Create `Inbox/my-first-task.md`:

```markdown
---
id: task-001
title: Send test email
created: 2024-01-15T10:00:00
priority: medium
source: manual
status: pending
tags:
  - test
  - email
---

# My First Task

---
to: your-email@example.com
subject: Test from Silver Tier
---

Hello! This is a test email from Silver Tier AI Employee.
```

### 7. Move Task to Needs_Action

```bash
# Windows
move Inbox\my-first-task.md Needs_Action\

# Or manually drag and drop in File Explorer
```

### 8. Run Reasoning Loop

```bash
python -m src.cli.silver_loop run --verbose
```

**What happens**:
1. Scans Needs_Action folder
2. Generates plan for task
3. Detects email action required
4. Creates approval request in Pending_Approval/

### 9. Approve the Action

1. Open `Pending_Approval/` folder
2. Review the approval request file
3. Move file to `Approved/` folder

### 10. Execute Approved Action

```bash
python -m src.cli.silver_loop run --verbose
```

**What happens**:
1. Detects approved request
2. Executes email sending via MCP server
3. Moves task to Done/
4. Logs action to audit trail

## Verify Success

### Check Logs

```bash
# View reasoning loop log
type logs\silver_loop.log

# View audit trail
type logs\audit.jsonl
```

### Check Email

- Check recipient inbox for test email
- Verify email sent successfully

### Check Task Status

- Task should be in `Done/` folder
- Approval should be in `Approved/` folder

## Automated Execution

### 11. Setup Scheduled Tasks

```powershell
# Run as Administrator
.\scripts\setup_scheduler.ps1 -All
```

**What this does**:
- Creates scheduled task for reasoning loop (every 10 minutes)
- Creates scheduled task for Gmail watcher (every 10 minutes)
- Tasks run automatically in background

### 12. Verify Scheduled Tasks

```powershell
.\scripts\setup_scheduler.ps1 -Status
```

Or open Task Scheduler and look for tasks starting with "SilverTier-".

## Daily Usage

### Creating Tasks

**Email Task**:
```markdown
---
to: recipient@example.com
subject: Email subject
---
Email body here...
```

**Facebook Post**:
```markdown
---
message: Post content here...
link: https://example.com
---
```

**Generic Task**:
```markdown
# Task Title

Task description and details...
```

### Workflow

1. **Create** task in `Inbox/`
2. **Move** to `Needs_Action/`
3. **Wait** for reasoning loop (or run manually)
4. **Review** approval in `Pending_Approval/`
5. **Approve** by moving to `Approved/`
6. **Wait** for execution (or run manually)
7. **Verify** task in `Done/`

### Monitoring

**Check Status**:
```bash
python -m src.cli.silver_loop status
```

**View Logs**:
- `logs/silver_loop.log` - Reasoning loop activity
- `logs/gmail_watcher.log` - Email monitoring
- `logs/audit.jsonl` - Complete audit trail
- `logs/errors.log` - Error messages

## Troubleshooting

### Email Not Sending

1. Check SMTP credentials in `mcp_server/config.md`
2. Verify using app-specific password (not regular password)
3. Check approval granted (file in `Approved/` folder)
4. Review `logs/errors.log`

### Facebook Not Posting

1. Check Page Access Token not expired
2. Verify token has `pages_manage_posts` permission
3. Check approval granted
4. Review `mcp_server/logs/audit.log`

### Reasoning Loop Not Running

1. Check lock file: `.reasoning_loop.lock` (delete if stale)
2. Verify Python version: `python --version` (need 3.11+)
3. Check scheduled tasks in Task Scheduler
4. Review `logs/silver_loop.log`

### Gmail Not Monitoring

1. Verify IMAP enabled in Gmail settings
2. Check using app-specific password
3. Verify network allows IMAP (port 993)
4. Review `logs/gmail_watcher.log`

## Next Steps

### Learn More

- **Email Workflow**: `docs/email_workflow.md`
- **Facebook Workflow**: `docs/facebook_workflow.md`
- **Gmail Workflow**: `docs/gmail_workflow.md`
- **Scheduler Setup**: `docs/scheduler_setup.md`
- **Complete README**: `README.md`

### Run Tests

```bash
# System validation
python tests/validate_system.py

# Integration tests
python tests/test_integration_suite.py

# Individual workflow tests
python tests/test_email_workflow.py
python tests/test_facebook_workflow.py
python tests/test_gmail_workflow.py
```

### Advanced Configuration

- Adjust check intervals in scheduler
- Configure rate limits in `mcp_server/config.md`
- Create custom Agent Skills in `Skills/`
- Set up multiple Gmail accounts
- Configure email filters

## Getting Help

### Documentation

- `docs/` directory - Complete documentation
- `README.md` - System overview
- `mcp_server/config.md` - Configuration reference

### Logs

- `logs/` directory - All system logs
- `logs/audit.jsonl` - Audit trail (JSON format)

### Validation Scripts

- `tests/validate_system.py` - Complete system check
- `tests/validate_email_config.py` - Email configuration
- `tests/validate_facebook_config.py` - Facebook configuration
- `tests/validate_gmail_config.py` - Gmail configuration

## Security Reminders

1. **Never commit credentials** - `mcp_server/config.md` is in `.gitignore`
2. **Use app-specific passwords** - Not your regular Gmail password
3. **Rotate tokens regularly** - Every 60 days for Facebook
4. **Review approvals carefully** - All external actions require approval
5. **Monitor audit logs** - Check `logs/audit.jsonl` regularly

## Success!

You're now running Silver Tier AI Employee! The system will:

- ✓ Monitor your Gmail inbox for new emails
- ✓ Process tasks automatically every 10 minutes
- ✓ Generate plans for task execution
- ✓ Request approval for sensitive actions
- ✓ Execute approved actions via MCP server
- ✓ Maintain complete audit trail
- ✓ Move completed tasks to Done folder

**Enjoy your AI Employee!** 🚀
