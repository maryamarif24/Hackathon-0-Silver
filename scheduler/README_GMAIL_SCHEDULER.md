# Gmail Watcher Scheduler

Automated Gmail monitoring for the Silver Tier AI Employee system.

## Overview

The Gmail Watcher runs every 10 minutes to:
- Check Gmail inbox for new unread emails
- Create tasks in the Inbox folder from new emails
- Track processed emails to avoid duplicates
- Log all activity to `logs/gmail_watcher.log`

## Setup Instructions

### Step 1: Verify Gmail Configuration

Ensure `mcp_server/config.md` has valid Gmail credentials:

```yaml
gmail:
  imap_host: imap.gmail.com
  imap_port: 993
  use_ssl: true
  username: your-email@gmail.com
  password: your-gmail-app-password
  check_interval: 600
```

### Step 2: Test Gmail Connection

```bash
python -m src.cli.gmail_watcher_cli test --verbose
```

Expected output:
```
Connection successful
  Host: imap.gmail.com
  Port: 993
  Username: your-email@gmail.com
```

### Step 3: Test Email Fetching

```bash
python -m src.cli.gmail_watcher_cli check --verbose
```

This will check for new emails once and create tasks in the Inbox folder.

### Step 4: Install Scheduled Task

**Run as Administrator:**

```bash
cd scheduler
setup_gmail_scheduler.bat
```

This creates a Windows Task Scheduler task named `AI_Employee_Gmail_Watcher` that runs every 10 minutes.

## Manual Task Scheduler Setup

If the batch file doesn't work, create the task manually:

1. Open Task Scheduler (taskschd.msc)
2. Click "Import Task..."
3. Select `scheduler/gmail_watcher_task.xml`
4. Verify settings and click OK

## Task Management

### Check Task Status

```bash
schtasks /query /tn "AI_Employee_Gmail_Watcher"
```

### Run Task Manually

```bash
schtasks /run /tn "AI_Employee_Gmail_Watcher"
```

### Disable Task

```bash
schtasks /change /tn "AI_Employee_Gmail_Watcher" /disable
```

### Enable Task

```bash
schtasks /change /tn "AI_Employee_Gmail_Watcher" /enable
```

### Delete Task

```bash
schtasks /delete /tn "AI_Employee_Gmail_Watcher" /f
```

## Monitoring

### View Logs

```bash
# View Gmail watcher logs
type logs\gmail_watcher.log

# View last 20 lines
powershell Get-Content logs\gmail_watcher.log -Tail 20
```

### Check Processed Emails

```bash
type .gmail_processed_ids.txt
```

### View Task History

1. Open Task Scheduler
2. Find "AI_Employee_Gmail_Watcher"
3. Click "History" tab
4. Review execution history

## Workflow

```
┌─────────────────────────────────────────────────┐
│  Windows Task Scheduler (Every 10 minutes)      │
└────────────────┬────────────────────────────────┘
                 │
                 ▼
┌─────────────────────────────────────────────────┐
│  Gmail Watcher CLI                              │
│  python -m src.cli.gmail_watcher_cli check      │
└────────────────┬────────────────────────────────┘
                 │
                 ▼
┌─────────────────────────────────────────────────┐
│  Connect to Gmail IMAP                          │
│  - imap.gmail.com:993                           │
│  - SSL enabled                                  │
└────────────────┬────────────────────────────────┘
                 │
                 ▼
┌─────────────────────────────────────────────────┐
│  Fetch Unread Emails                            │
│  - Search: UNSEEN                               │
│  - Skip processed IDs                           │
└────────────────┬────────────────────────────────┘
                 │
                 ▼
┌─────────────────────────────────────────────────┐
│  Create Tasks in Inbox/                         │
│  - Task ID: gmail-{email_id}                    │
│  - Title: Email: {subject}                      │
│  - Body: From, Subject, Message                 │
└────────────────┬────────────────────────────────┘
                 │
                 ▼
┌─────────────────────────────────────────────────┐
│  Mark as Processed                              │
│  - Save email ID to .gmail_processed_ids.txt    │
│  - Log to audit trail                           │
└─────────────────────────────────────────────────┘
```

## Troubleshooting

### Task Not Running

**Check if task exists:**
```bash
schtasks /query /tn "AI_Employee_Gmail_Watcher"
```

**Check task is enabled:**
- Open Task Scheduler
- Find the task
- Verify "Status" is "Ready"
- Check "Triggers" tab shows enabled trigger

**Check Python path:**
- Task uses `python` command
- Verify Python is in system PATH
- Test: `python --version`

### Connection Errors

**IMAP authentication failed:**
- Verify app-specific password (not regular password)
- Check 2-Step Verification is enabled
- Regenerate app-specific password
- Test: `python -m src.cli.gmail_watcher_cli test`

**SSL/TLS errors:**
- Verify `use_ssl: true` in config
- Check port is 993 (not 143)
- Ensure firewall allows IMAP

### No Emails Fetched

**Check for unread emails:**
- Emails must be UNREAD in inbox
- Not in spam or other folders
- Not already processed

**Check processed IDs:**
```bash
type .gmail_processed_ids.txt
```

If an email ID is listed, it won't be fetched again.

### Duplicate Tasks

**Check processed IDs file:**
- File: `.gmail_processed_ids.txt`
- Must be writable
- One email ID per line

**Avoid concurrent runs:**
- Task set to "IgnoreNew" if already running
- Check Task Scheduler history for overlaps

## Security Notes

- Gmail app-specific password stored in `mcp_server/config.md`
- Config file in `.gitignore` (never commit)
- Processed email IDs stored locally
- No email content stored permanently (only in task files)
- IMAP connection uses SSL/TLS encryption

## Performance

- Check interval: 10 minutes (600 seconds)
- Execution time: ~2-5 seconds per check
- Network required: Yes
- CPU usage: Minimal
- Memory usage: ~50MB during execution

## Integration with Reasoning Loop

Gmail tasks flow through the standard workflow:

1. **Inbox/** - Gmail watcher creates tasks here
2. **Needs_Action/** - Move manually or via inbox watcher
3. **Plans/** - Reasoning loop generates plans
4. **Pending_Approval/** - Approval requests created
5. **Approved/** - Human approves actions
6. **Done/** - Completed after execution

## Advanced Configuration

### Change Check Interval

Edit `gmail_watcher_task.xml`:

```xml
<Interval>PT5M</Interval>  <!-- 5 minutes -->
<Interval>PT15M</Interval> <!-- 15 minutes -->
<Interval>PT1H</Interval>  <!-- 1 hour -->
```

Then reimport the task.

### Run Continuously (Alternative)

Instead of Task Scheduler, run continuously:

```bash
python -m src.cli.gmail_watcher_cli watch --interval 600
```

This runs in foreground and checks every 10 minutes.

### Custom Logging

Edit `src/cli/gmail_watcher_cli.py` to change log level:

```python
setup_logging('DEBUG')  # More verbose
setup_logging('WARNING')  # Less verbose
```

## Uninstall

To remove Gmail monitoring:

1. Delete scheduled task:
   ```bash
   schtasks /delete /tn "AI_Employee_Gmail_Watcher" /f
   ```

2. Remove processed IDs (optional):
   ```bash
   del .gmail_processed_ids.txt
   ```

3. Keep logs for audit trail (recommended)

## Support

For issues:
- Check logs: `logs/gmail_watcher.log`
- Test connection: `python -m src.cli.gmail_watcher_cli test`
- Check status: `python -m src.cli.gmail_watcher_cli status`
- Review Task Scheduler history
