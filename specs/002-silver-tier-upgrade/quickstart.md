# Quickstart Guide: Silver Tier AI Employee

**Feature**: 002-silver-tier-upgrade
**Date**: 2026-02-13
**Estimated Setup Time**: 30-45 minutes

## Overview

This guide walks you through setting up the Silver Tier AI Employee with external automation capabilities. By the end, you'll have:

- MCP server running locally with email and Facebook tools
- Gmail IMAP monitoring for inbound emails
- Scheduled Claude reasoning loop (10-minute intervals)
- Approval workflow for sensitive actions
- Agent Skills for email and Facebook automation

---

## Prerequisites

Before starting, ensure you have:

- ✅ Windows 10/11 with administrator access
- ✅ Python 3.11 or higher installed
- ✅ Obsidian vault configured and accessible
- ✅ Gmail account with IMAP enabled
- ✅ Facebook Page with Admin access
- ✅ Network connectivity for external services
- ✅ Bronze Tier AI Employee already set up (folder structure exists)

---

## Step 1: Install Python Dependencies

### 1.1 Create Virtual Environment

```bash
cd D:\Spec-driven-dev\Hackathon_0\AI_Employee_Vault
python -m venv .venv
.venv\Scripts\activate
```

### 1.2 Install Required Packages

```bash
pip install watchdog pyyaml python-frontmatter requests anthropic-mcp
```

### 1.3 Create requirements.txt

```bash
pip freeze > requirements.txt
```

**Expected Output**:
```
watchdog==4.0.0
pyyaml==6.0.1
python-frontmatter==1.1.0
requests==2.31.0
anthropic-mcp==0.1.0
```

---

## Step 2: Configure Gmail Access

### 2.1 Enable IMAP in Gmail

1. Go to Gmail Settings → See all settings
2. Click "Forwarding and POP/IMAP" tab
3. Enable IMAP access
4. Save changes

### 2.2 Generate App-Specific Password

1. Go to Google Account → Security
2. Enable 2-Step Verification (if not already enabled)
3. Go to "App passwords"
4. Select "Mail" and "Windows Computer"
5. Click "Generate"
6. Copy the 16-character password (e.g., `abcd efgh ijkl mnop`)

### 2.3 Test IMAP Connection

```python
import imaplib

# Test connection
mail = imaplib.IMAP4_SSL('imap.gmail.com')
mail.login('your-email@gmail.com', 'your-app-password')
mail.select('inbox')
print("IMAP connection successful!")
mail.logout()
```

---

## Step 3: Configure Facebook Page Access

### 3.1 Get Facebook Page ID

1. Go to your Facebook Page
2. Click "About" in left sidebar
3. Scroll to "Page ID" (e.g., `123456789012345`)
4. Copy the Page ID

### 3.2 Generate Page Access Token

1. Go to [Facebook Developers](https://developers.facebook.com/)
2. Create an app (if you don't have one)
3. Add "Facebook Login" product
4. Go to Tools → Graph API Explorer
5. Select your app from dropdown
6. Select your Page from "User or Page" dropdown
7. Add permissions: `pages_manage_posts`, `pages_read_engagement`
8. Click "Generate Access Token"
9. Copy the token (starts with `EAA...`)

### 3.3 Convert to Long-Lived Token

```bash
curl -X GET "https://graph.facebook.com/v19.0/oauth/access_token?grant_type=fb_exchange_token&client_id=YOUR_APP_ID&client_secret=YOUR_APP_SECRET&fb_exchange_token=YOUR_SHORT_LIVED_TOKEN"
```

**Response**:
```json
{
  "access_token": "EAA...",
  "token_type": "bearer",
  "expires_in": 5183944
}
```

Copy the long-lived token (valid for 60 days).

### 3.4 Test Page Access

```bash
curl -X GET "https://graph.facebook.com/v19.0/me?access_token=YOUR_PAGE_ACCESS_TOKEN"
```

**Expected Response**:
```json
{
  "name": "Your Page Name",
  "id": "123456789012345"
}
```

---

## Step 4: Configure MCP Server

### 4.1 Create MCP Server Configuration

Create `mcp_server/config.md`:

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
  username: your-email@gmail.com
  password: your-gmail-app-password
  from_address: your-email@gmail.com
  rate_limit: 100
```

## Facebook Settings

```yaml
facebook:
  api_version: v19.0
  page_id: YOUR_PAGE_ID
  page_access_token: YOUR_PAGE_ACCESS_TOKEN
  rate_limit: 50
```

## Gmail Settings

```yaml
gmail:
  imap_host: imap.gmail.com
  imap_port: 993
  use_ssl: true
  username: your-email@gmail.com
  password: your-gmail-app-password
  check_interval: 600
```
```

**IMPORTANT**: Replace placeholders with your actual credentials.

### 4.2 Set Environment Variables (Optional but Recommended)

For better security, use environment variables:

```bash
# Create .env file (add to .gitignore!)
echo "SMTP_USERNAME=your-email@gmail.com" > .env
echo "SMTP_PASSWORD=your-gmail-app-password" >> .env
echo "FACEBOOK_PAGE_ID=YOUR_PAGE_ID" >> .env
echo "FACEBOOK_PAGE_ACCESS_TOKEN=YOUR_PAGE_ACCESS_TOKEN" >> .env
echo "GMAIL_USERNAME=your-email@gmail.com" >> .env
echo "GMAIL_APP_PASSWORD=your-gmail-app-password" >> .env
```

Update `config.md` to use environment variables:
```yaml
smtp:
  username: ${SMTP_USERNAME}
  password: ${SMTP_PASSWORD}
```

---

## Step 5: Start MCP Server

### 5.1 Create MCP Server Script

Create `mcp_server/server.py`:

```python
from anthropic_mcp import MCPServer
import yaml
import os

# Load configuration
with open('mcp_server/config.md', 'r') as f:
    config = yaml.safe_load(f)

# Initialize MCP server
server = MCPServer(port=config['server_port'])

# Register tools
from mcp_server.tools.email_tool import send_email
from mcp_server.tools.facebook_tool import post_facebook_page

server.register_tool('send_email', send_email)
server.register_tool('post_facebook_page', post_facebook_page)

# Start server
if __name__ == '__main__':
    print(f"Starting MCP server on port {config['server_port']}...")
    server.start()
```

### 5.2 Start the Server

```bash
python mcp_server/server.py
```

**Expected Output**:
```
Starting MCP server on port 3000...
MCP server listening on http://localhost:3000
Registered tools: send_email, post_facebook_page
```

### 5.3 Test MCP Tools

**Test Email Tool**:
```bash
curl -X POST http://localhost:3000/tools/send_email \
  -H "Content-Type: application/json" \
  -d '{"to": "test@example.com", "subject": "Test", "body": "Test email"}'
```

**Test Facebook Tool**:
```bash
curl -X POST http://localhost:3000/tools/post_facebook_page \
  -H "Content-Type: application/json" \
  -d '{"message": "Test post", "published": false}'
```

---

## Step 6: Configure Windows Task Scheduler

### 6.1 Create Reasoning Loop Script

Create `scheduler/reasoning_loop.py`:

```python
import subprocess
import sys
from pathlib import Path

# Vault path
VAULT_PATH = Path(__file__).parent.parent

# Run Claude CLI to process tasks
def run_reasoning_loop():
    print("Starting reasoning loop...")

    # Process Needs_Action folder
    result = subprocess.run(
        ['claude', 'code', 'process', str(VAULT_PATH / 'Needs_Action')],
        capture_output=True,
        text=True
    )

    print(f"Exit code: {result.returncode}")
    print(f"Output: {result.stdout}")

    if result.returncode != 0:
        print(f"Error: {result.stderr}")
        sys.exit(1)

if __name__ == '__main__':
    run_reasoning_loop()
```

### 6.2 Create Task Scheduler XML

Create `scheduler/task_scheduler.xml`:

```xml
<?xml version="1.0" encoding="UTF-16"?>
<Task version="1.2" xmlns="http://schemas.microsoft.com/windows/2004/02/mit/task">
  <RegistrationInfo>
    <Description>Silver Tier AI Employee - Scheduled Reasoning Loop</Description>
  </RegistrationInfo>
  <Triggers>
    <CalendarTrigger>
      <Repetition>
        <Interval>PT10M</Interval>
        <StopAtDurationEnd>false</StopAtDurationEnd>
      </Repetition>
      <StartBoundary>2026-02-13T00:00:00</StartBoundary>
      <Enabled>true</Enabled>
      <ScheduleByDay>
        <DaysInterval>1</DaysInterval>
      </ScheduleByDay>
    </CalendarTrigger>
  </Triggers>
  <Principals>
    <Principal id="Author">
      <LogonType>InteractiveToken</LogonType>
      <RunLevel>LeastPrivilege</RunLevel>
    </Principal>
  </Principals>
  <Settings>
    <MultipleInstancesPolicy>IgnoreNew</MultipleInstancesPolicy>
    <DisallowStartIfOnBatteries>false</DisallowStartIfOnBatteries>
    <StopIfGoingOnBatteries>false</StopIfGoingOnBatteries>
    <AllowHardTerminate>true</AllowHardTerminate>
    <StartWhenAvailable>true</StartWhenAvailable>
    <RunOnlyIfNetworkAvailable>false</RunOnlyIfNetworkAvailable>
    <IdleSettings>
      <StopOnIdleEnd>false</StopOnIdleEnd>
      <RestartOnIdle>false</RestartOnIdle>
    </IdleSettings>
    <AllowStartOnDemand>true</AllowStartOnDemand>
    <Enabled>true</Enabled>
    <Hidden>false</Hidden>
    <RunOnlyIfIdle>false</RunOnlyIfIdle>
    <WakeToRun>false</WakeToRun>
    <ExecutionTimeLimit>PT5M</ExecutionTimeLimit>
    <Priority>7</Priority>
  </Settings>
  <Actions Context="Author">
    <Exec>
      <Command>python</Command>
      <Arguments>D:\Spec-driven-dev\Hackathon_0\AI_Employee_Vault\scheduler\reasoning_loop.py</Arguments>
      <WorkingDirectory>D:\Spec-driven-dev\Hackathon_0\AI_Employee_Vault</WorkingDirectory>
    </Exec>
  </Actions>
</Task>
```

### 6.3 Import Task to Task Scheduler

```bash
# Open Task Scheduler as Administrator
schtasks /create /tn "AI_Employee_Silver_Loop" /xml scheduler\task_scheduler.xml
```

**Expected Output**:
```
SUCCESS: The scheduled task "AI_Employee_Silver_Loop" has successfully been created.
```

### 6.4 Verify Task

```bash
schtasks /query /tn "AI_Employee_Silver_Loop"
```

---

## Step 7: Test Approval Workflow

### 7.1 Create Test Task

Create `Inbox/test-email.md`:

```yaml
---
id: test-001
title: Test email sending
created: 2026-02-13T12:00:00Z
priority: high
source: manual
status: pending
tags: [test, email]
---

# Task Description

Send a test email to yourself to verify the approval workflow.

Send email to: your-email@gmail.com
Subject: Silver Tier Test
Body: This is a test email from the Silver Tier AI Employee.
```

### 7.2 Manually Trigger Processing

```bash
python scheduler/reasoning_loop.py
```

### 7.3 Verify Approval Request

Check `/Pending_Approval` folder for approval request file.

**Expected File**: `approval-test-001.md`

### 7.4 Approve the Action

Move the approval file to `/Approved`:

```bash
move Pending_Approval\approval-test-001.md Approved\
```

### 7.5 Execute Approved Action

```bash
python scheduler/reasoning_loop.py
```

### 7.6 Verify Completion

- Check `/Done` folder for completed task
- Check your email inbox for test email
- Check `mcp_server/logs/audit.log` for execution log

---

## Step 8: Enable Scheduled Processing

### 8.1 Start the Scheduled Task

```bash
schtasks /run /tn "AI_Employee_Silver_Loop"
```

### 8.2 Monitor Execution

Check Task Scheduler History:
1. Open Task Scheduler
2. Find "AI_Employee_Silver_Loop"
3. Click "History" tab
4. Verify task runs every 10 minutes

### 8.3 Check Logs

```bash
# View MCP server logs
type mcp_server\logs\audit.log

# View Task Scheduler logs
type C:\Windows\Tasks\AI_Employee_Silver_Loop.log
```

---

## Step 9: Test Gmail Monitoring

### 9.1 Send Test Email

Send an email to your monitored Gmail account with:
- Subject: "Test Gmail Monitoring"
- Body: "This is a test email to verify Gmail monitoring works."

### 9.2 Wait for Processing

Wait up to 10 minutes for the scheduled loop to run.

### 9.3 Verify Task Creation

Check `/Inbox` folder for new task file created from the email.

**Expected File**: `task-gmail-{timestamp}.md`

---

## Step 10: Test Facebook Posting

### 10.1 Create Facebook Post Task

Create `Inbox/test-facebook.md`:

```yaml
---
id: test-fb-001
title: Test Facebook Page posting
created: 2026-02-13T12:30:00Z
priority: medium
source: manual
status: pending
tags: [test, facebook]
---

# Task Description

Post a test message to Facebook Page.

Message: "Testing the Silver Tier AI Employee! 🚀"
```

### 10.2 Process and Approve

1. Run reasoning loop
2. Check `/Pending_Approval` for approval request
3. Move to `/Approved`
4. Run reasoning loop again

### 10.3 Verify Post

Check your Facebook Page for the test post.

---

## Troubleshooting

### MCP Server Won't Start

**Issue**: Port 3000 already in use

**Solution**:
```bash
# Find process using port 3000
netstat -ano | findstr :3000

# Kill the process
taskkill /PID <process_id> /F
```

### Gmail IMAP Connection Failed

**Issue**: Authentication error

**Solutions**:
- Verify IMAP is enabled in Gmail settings
- Check app-specific password is correct
- Ensure 2-Step Verification is enabled
- Try generating a new app-specific password

### Facebook Token Invalid

**Issue**: "Invalid OAuth access token"

**Solutions**:
- Verify token hasn't expired (60-day limit)
- Check token has `pages_manage_posts` permission
- Regenerate long-lived token
- Verify Page ID is correct

### Task Scheduler Not Running

**Issue**: Task shows as "Ready" but never runs

**Solutions**:
- Check "Run whether user is logged on or not" is selected
- Verify Python path is correct in task definition
- Check task history for error messages
- Run task manually to test: `schtasks /run /tn "AI_Employee_Silver_Loop"`

### Approval Workflow Not Working

**Issue**: Actions execute without approval

**Solutions**:
- Verify skills have `requires_approval() = True`
- Check approval detection logic in planner_skill
- Review audit logs for approval bypass
- Test approval workflow manually

---

## Security Checklist

Before going live, verify:

- [ ] Credentials stored in `config.md` (not in vault files)
- [ ] `.env` file added to `.gitignore`
- [ ] MCP server only accessible on localhost
- [ ] Gmail app-specific password used (not account password)
- [ ] Facebook Page Access Token (not User Access Token)
- [ ] Audit logging enabled
- [ ] Personal Facebook profile automation blocked
- [ ] Approval workflow enforced for all external actions

---

## Next Steps

1. Monitor system for 24 hours to ensure stability
2. Review audit logs daily
3. Set up token refresh reminders (Facebook: 60 days)
4. Create additional Agent Skills as needed
5. Document any custom workflows
6. Run `/sp.tasks` to generate implementation tasks for remaining features

---

## Support

For issues or questions:
- Check audit logs: `mcp_server/logs/audit.log`
- Review Task Scheduler history
- Verify MCP server is running: `curl http://localhost:3000/health`
- Test individual components in isolation

---

## Rollback

To revert to Bronze Tier:

1. Stop Task Scheduler task: `schtasks /end /tn "AI_Employee_Silver_Loop"`
2. Delete scheduled task: `schtasks /delete /tn "AI_Employee_Silver_Loop" /f`
3. Stop MCP server
4. Remove Silver Tier folders (keep for audit trail)
5. Resume manual processing only

No data loss occurs during rollback (all state in vault files).
