---
id: test-facebook-001
title: Post test message to Facebook Page
created: 2024-01-15T11:00:00
priority: medium
source: manual
status: pending
tags:
  - test
  - facebook
  - automation
---

# Test Facebook Post Task

This is a test task to verify the Facebook Page posting workflow in Silver Tier.

## Post Details

---
message: Test post from Silver Tier AI Employee - Automated posting system is now operational! 🚀
link: https://github.com/anthropics/claude-code
published: true
---

## Expected Workflow

1. Task moves from Inbox → Needs_Action
2. Reasoning loop scans and generates Plan
3. Plan requires approval (facebook_skill)
4. Approval request created in Pending_Approval
5. Human moves approval to Approved
6. Reasoning loop executes approved plan
7. Post published to Facebook Page via MCP server
8. Task moves to Done

## Test Validation

- [ ] Task correctly identified as Facebook task
- [ ] Plan generated with facebook_skill
- [ ] Approval request created
- [ ] Post published successfully after approval
- [ ] Post visible on Facebook Page
- [ ] Audit log contains all events

## Configuration Required

Before running this test, ensure:
1. Facebook Page ID configured in mcp_server/config.md
2. Page Access Token with `pages_manage_posts` permission
3. Token is long-lived (60 days)
4. Page Access Token is valid and not expired

## Safety Notes

- This will post to a REAL Facebook Page
- Only approve if you want this message publicly visible
- Test with a test/development Page first
- Post can be deleted manually from Facebook if needed
