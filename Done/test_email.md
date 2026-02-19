---
id: test-email-001
title: Send test email to verify email automation
created: 2024-01-15T10:00:00
priority: medium
source: manual
status: pending
tags:
  - test
  - email
  - automation
---

# Test Email Task

This is a test task to verify the email automation workflow in Silver Tier.

## Email Details

---
to: maryamarif1313@gmail.com
subject: Test Email from Silver Tier AI Employee
---

Hello,

This is a test email sent by the Silver Tier AI Employee system to verify that:

1. The reasoning loop correctly identifies email tasks
2. The planner_skill generates appropriate plans
3. The email_skill parses email parameters correctly
4. The approval workflow is triggered for email actions
5. The MCP server successfully sends emails via SMTP

This email should only be sent after human approval.

Best regards,
Silver Tier AI Employee

## Expected Workflow

1. Task moves from Inbox → Needs_Action
2. Reasoning loop scans and generates Plan
3. Plan requires approval (email_skill)
4. Approval request created in Pending_Approval
5. Human moves approval to Approved
6. Reasoning loop executes approved plan
7. Email sent via MCP server
8. Task moves to Done

## Test Validation

- [ ] Task correctly identified as email task
- [ ] Plan generated with email_skill
- [ ] Approval request created
- [ ] Email sent successfully after approval
- [ ] Audit log contains all events
