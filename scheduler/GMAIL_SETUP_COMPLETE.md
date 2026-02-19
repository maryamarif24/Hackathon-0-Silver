# Gmail Monitoring - Quick Setup Guide

## ✅ Completed Steps

1. **Gmail IMAP Connection** - Tested and working
   - Connected to: imap.gmail.com:993
   - Username: maryamaiemployee@gmail.com
   - Status: ✅ SUCCESS

2. **Email Fetching** - Tested and working
   - Fetched 1 test email
   - Created task: `Inbox/gmail-12.md`
   - Status: ✅ SUCCESS

3. **Scheduler Files Created**
   - `scheduler/gmail_watcher_task.xml` - Task definition
   - `scheduler/setup_gmail_scheduler.bat` - Installation script
   - `scheduler/README_GMAIL_SCHEDULER.md` - Full documentation

## 🔧 Next Steps (Manual)

### Step 1: Install Scheduled Task

**Option A: Using Batch Script (Recommended)**

1. Open File Explorer
2. Navigate to: `D:\Spec-driven-dev\Hackathon_0\AI_Employee_Vault\scheduler`
3. Right-click `setup_gmail_scheduler.bat`
4. Select **"Run as administrator"**
5. Follow prompts

**Option B: Using Command Line**

```bash
# Open Command Prompt as Administrator
cd D:\Spec-driven-dev\Hackathon_0\AI_Employee_Vault\scheduler
setup_gmail_scheduler.bat
```

**Option C: Manual Import**

1. Press `Win + R`, type `taskschd.msc`, press Enter
2. Click "Action" → "Import Task..."
3. Browse to: `D:\Spec-driven-dev\Hackathon_0\AI_Employee_Vault\scheduler\gmail_watcher_task.xml`
4. Click "Open"
5. Review settings and click "OK"

### Step 2: Verify Task Installation

```bash
schtasks /query /tn "AI_Employee_Gmail_Watcher"
```

Expected output:
```
Folder: \
TaskName                                 Next Run Time          Status
======================================== ====================== ===============
AI_Employee_Gmail_Watcher                2/19/2026 12:20:00 AM  Ready
```

### Step 3: Test Manual Run

```bash
schtasks /run /tn "AI_Employee_Gmail_Watcher"
```

Then check:
```bash
# Check if new tasks were created
dir Inbox\gmail-*.md

# View logs
type logs\gmail_watcher.log
```

### Step 4: Monitor First Automatic Run

Wait 10 minutes and check:

```bash
# View task history
schtasks /query /tn "AI_Employee_Gmail_Watcher" /v

# Check logs
type logs\gmail_watcher.log
```

## 📊 Task Configuration

- **Name**: AI_Employee_Gmail_Watcher
- **Trigger**: Every 10 minutes
- **Command**: `python -m src.cli.gmail_watcher_cli check --verbose`
- **Working Directory**: `D:\Spec-driven-dev\Hackathon_0\AI_Employee_Vault`
- **Run Level**: Normal user (no admin required)
- **Network**: Required
- **Multiple Instances**: Ignore new (prevents overlap)

## 🔍 Verification Checklist

- [ ] Task appears in Task Scheduler
- [ ] Task status shows "Ready"
- [ ] Manual run succeeds
- [ ] New emails create tasks in Inbox/
- [ ] Processed IDs saved to `.gmail_processed_ids.txt`
- [ ] Logs written to `logs/gmail_watcher.log`
- [ ] Task runs automatically every 10 minutes

## 🎯 Expected Behavior

**When new email arrives:**
1. Gmail Watcher checks inbox (every 10 min)
2. Finds unread email
3. Creates task: `Inbox/gmail-{id}.md`
4. Marks email ID as processed
5. Logs activity

**Task file format:**
```yaml
---
id: gmail-12
title: 'Email: Test Subject'
source: gmail
status: pending
tags: [email, gmail, inbox]
---

# Email from Gmail

**From**: sender@example.com
**Subject**: Test Subject
**Date**: 2026-02-19T00:11:06

## Message

Email body content here...
```

## 🚨 Troubleshooting

### Task not in Task Scheduler
- Run batch script as Administrator
- Check for error messages
- Try manual import (Option C)

### Task exists but doesn't run
- Check task is enabled
- Verify Python is in PATH: `python --version`
- Check working directory is correct
- Review Task Scheduler history tab

### No emails fetched
- Send test email to: maryamaiemployee@gmail.com
- Ensure email is UNREAD
- Check not in spam folder
- Wait for next 10-minute cycle

### Connection errors
- Test connection: `python -m src.cli.gmail_watcher_cli test`
- Verify app password in `mcp_server/config.md`
- Check internet connection

## 📝 Management Commands

```bash
# Check status
python -m src.cli.gmail_watcher_cli status

# Test connection
python -m src.cli.gmail_watcher_cli test --verbose

# Check once manually
python -m src.cli.gmail_watcher_cli check --verbose

# View processed emails
type .gmail_processed_ids.txt

# View logs
type logs\gmail_watcher.log

# Task Scheduler commands
schtasks /query /tn "AI_Employee_Gmail_Watcher"           # View task
schtasks /run /tn "AI_Employee_Gmail_Watcher"             # Run now
schtasks /change /tn "AI_Employee_Gmail_Watcher" /disable # Disable
schtasks /change /tn "AI_Employee_Gmail_Watcher" /enable  # Enable
schtasks /delete /tn "AI_Employee_Gmail_Watcher" /f       # Delete
```

## ✨ Success Indicators

You'll know it's working when:
- Task Scheduler shows successful runs every 10 minutes
- New emails appear as tasks in Inbox/
- `logs/gmail_watcher.log` shows regular checks
- `.gmail_processed_ids.txt` grows with each email
- No error messages in logs

## 🔗 Integration

Gmail tasks integrate with the full workflow:

```
Gmail Inbox (unread)
    ↓
Gmail Watcher (every 10 min)
    ↓
Inbox/gmail-*.md
    ↓
[Manual move or inbox watcher]
    ↓
Needs_Action/
    ↓
Reasoning Loop
    ↓
Plans/ → Pending_Approval/ → Approved/ → Done/
```

## 📚 Documentation

- Full docs: `scheduler/README_GMAIL_SCHEDULER.md`
- Quickstart: `specs/002-silver-tier-upgrade/quickstart.md` (Step 9)
- Main README: `README.md`
