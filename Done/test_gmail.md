---
id: test-gmail-001
title: Test Gmail monitoring workflow
created: 2024-01-15T12:00:00
priority: medium
source: manual
status: pending
tags:
  - test
  - gmail
  - monitoring
---

# Test Gmail Monitoring Task

This is a test task to verify the Gmail IMAP monitoring workflow in Silver Tier.

## Purpose

This task simulates what a task created from an incoming Gmail email would look like. It helps validate that:

1. Gmail watcher can connect to IMAP server
2. Emails are correctly parsed and converted to tasks
3. Tasks are created in Inbox folder
4. Task format matches expected structure
5. Reasoning loop can process Gmail-sourced tasks

## Simulated Email Content

**From**: test-sender@example.com
**Subject**: Test Email for Gmail Monitoring
**Date**: 2024-01-15T12:00:00

## Message

Hello,

This is a test email to verify the Gmail monitoring system.

The Gmail watcher should:
- Connect to Gmail via IMAP
- Fetch unread emails
- Parse email headers and body
- Create tasks in Inbox folder
- Mark emails as processed
- Avoid duplicate processing

Please respond to this email to confirm receipt.

Best regards,
Test Sender

## Expected Workflow

1. Gmail watcher connects to IMAP server
2. Fetches unread emails from inbox
3. Parses email content (from, subject, body)
4. Creates task file in Inbox/
5. Marks email ID as processed
6. Task moves to Needs_Action (manually or via inbox watcher)
7. Reasoning loop processes task
8. Plan generated (may include email reply)
9. Approval workflow if needed
10. Task completed and moved to Done

## Test Validation

- [ ] Gmail watcher connects successfully
- [ ] Email parsed correctly
- [ ] Task created with proper format
- [ ] Email ID tracked to prevent duplicates
- [ ] Task processable by reasoning loop
- [ ] Audit log contains all events

## Configuration Required

Before running this test, ensure:
1. Gmail IMAP settings configured in mcp_server/config.md
2. Gmail app-specific password generated
3. IMAP access enabled in Gmail settings
4. 2-Step Verification enabled

## Manual Testing Steps

1. **Setup**:
   ```bash
   # Validate Gmail configuration
   python tests/validate_gmail_config.py
   ```

2. **Send test email**:
   - Send email to configured Gmail account
   - Subject: "Test Gmail Monitoring"
   - Body: Simple test message

3. **Run Gmail watcher**:
   ```bash
   # Check once
   python -m src.cli.gmail_watcher_cli check --verbose

   # Or watch continuously
   python -m src.cli.gmail_watcher_cli watch --verbose
   ```

4. **Verify task creation**:
   - Check Inbox/ folder for new task
   - Task ID should be: gmail-[email-id]
   - Task should contain email content

5. **Process task**:
   - Move task to Needs_Action/
   - Run reasoning loop
   - Verify plan generation

6. **Check logs**:
   - logs/gmail_watcher.log
   - logs/audit.jsonl
   - .gmail_processed_ids.txt

## Troubleshooting

### Gmail watcher not connecting

**Check**:
- IMAP host: imap.gmail.com
- IMAP port: 993
- SSL enabled: true
- Username: full email address
- Password: app-specific password (not regular password)
- IMAP enabled in Gmail settings

### No emails fetched

**Check**:
- Emails are unread in inbox
- Not in spam or other folders
- Email IDs not in .gmail_processed_ids.txt
- IMAP search working correctly

### Duplicate tasks created

**Check**:
- .gmail_processed_ids.txt exists and is writable
- Email IDs being saved correctly
- No concurrent watcher instances running

## Notes

- Gmail watcher only processes UNREAD emails
- Emails are marked as processed after task creation
- Processed email IDs stored in .gmail_processed_ids.txt
- Watcher can run continuously or on schedule
- Default check interval: 10 minutes (600 seconds)
