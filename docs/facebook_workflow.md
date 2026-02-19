# Facebook Page Posting Workflow

This document describes the complete Facebook Page posting workflow in Silver Tier AI Employee.

## Overview

The Facebook posting workflow enables the AI Employee to publish posts to a Facebook Page through a human-approved process. All Facebook actions require explicit human approval before execution.

**IMPORTANT**: This system only supports Facebook Page posting via the official Meta Graph API. Personal Facebook profile automation is strictly prohibited.

## Architecture

```
Task Creation → Plan Generation → Approval Request → Human Approval → Page Posting
     ↓               ↓                  ↓                  ↓              ↓
   Inbox      Needs_Action      Pending_Approval      Approved         Done
```

## Components

### 1. Facebook Skill (`Skills/facebook_skill.py`)

**Purpose**: Parses post parameters from tasks and publishes to Facebook Page via MCP server.

**Capabilities**:
- Parse structured post format (YAML-like)
- Parse simple key:value format
- Validate post content and URLs
- Post to Facebook Page via MCP client
- Log all posting actions to audit trail

**Required Tools**: `post_facebook_page` (MCP)

**Approval Required**: Yes

### 2. MCP Facebook Tool (`mcp_server/tools/facebook_tool.py`)

**Purpose**: Provides Facebook Page posting capability via Graph API.

**Features**:
- Graph API v19.0 integration
- Rate limiting (configurable posts per hour)
- Link attachment support
- Published/unpublished post control
- Page information retrieval
- Token verification

**Configuration**: `mcp_server/config.md`

### 3. Planner Skill (`Skills/planner_skill.py`)

**Purpose**: Analyzes tasks and generates execution plans.

**Facebook Detection**: Identifies Facebook tasks by keywords:
- facebook, post, social, share, publish

**Plan Generation**: Creates plans with `facebook_skill` when Facebook detected.

## Workflow Steps

### Step 1: Task Creation

Create a task in the `Inbox` folder with post details:

```markdown
---
id: facebook-post-001
title: Announce new product launch
created: 2024-01-15T10:00:00
priority: high
source: manual
status: pending
tags:
  - facebook
  - announcement
---

# Facebook Post Task

---
message: Excited to announce our new product launch! 🚀 Check it out at our website.
link: https://example.com/product
published: true
---
```

**Supported Formats**:

1. **Structured Format** (Recommended):
```
---
message: Post content here...
link: https://example.com
published: true
---
```

2. **Simple Format**:
```
Message: Post content here...
Link: https://example.com
Published: true
```

3. **Fallback**: Entire body as post message

### Step 2: Task Processing

1. Move task from `Inbox` to `Needs_Action`
2. Reasoning loop scans `Needs_Action` folder
3. Planner skill analyzes task and detects Facebook requirement
4. Plan generated with `facebook_skill` in `skills_required`

### Step 3: Approval Request

1. System detects plan requires approval (facebook_skill)
2. Approval request created with:
   - Action type: "facebook_post"
   - Risk level: Based on task priority
   - Action description: Post preview
   - Rationale: Why approval needed
3. Approval file created in `Pending_Approval` folder

### Step 4: Human Approval

**Human Action Required**:
1. Review approval request in `Pending_Approval` folder
2. Verify post message and link
3. Consider public visibility implications
4. Make decision:
   - **Approve**: Move file to `Approved` folder
   - **Reject**: Move file to `Rejected` folder

### Step 5: Page Posting

1. Reasoning loop detects approved request
2. Approval handler executes plan
3. Facebook skill parses post parameters
4. MCP client posts to Facebook Page via Graph API
5. Audit log records posting action with post ID
6. Task moved to `Done` folder

## Configuration

### Facebook Settings (`mcp_server/config.md`)

```yaml
facebook:
  api_version: v19.0
  page_id: YOUR_FACEBOOK_PAGE_ID
  page_access_token: YOUR_PAGE_ACCESS_TOKEN
  rate_limit: 50  # posts per hour
```

### Getting Facebook Page Access Token

1. **Go to Facebook Developers**:
   - Visit https://developers.facebook.com/
   - Create or select your app

2. **Generate Page Access Token**:
   - Go to Graph API Explorer
   - Select your Facebook Page
   - Request `pages_manage_posts` permission
   - Generate token

3. **Convert to Long-Lived Token**:
   - Use Token Debugger to extend token lifetime
   - Long-lived tokens last 60 days
   - Set reminder to rotate before expiration

4. **Update Configuration**:
   - Replace `YOUR_PAGE_ACCESS_TOKEN` in config
   - Replace `YOUR_FACEBOOK_PAGE_ID` with your Page ID

### Finding Your Page ID

1. Go to your Facebook Page
2. Click "About" section
3. Scroll to "Page ID" or use Graph API Explorer
4. Or extract from Page URL

## Security

### Approval Enforcement

- **All Facebook posts require human approval**
- Approval middleware blocks execution without approval
- Approval status tracked in folder structure
- Audit trail logs all approval decisions

### Token Security

- Page Access Token stored in `mcp_server/config.md`
- Config file in `.gitignore` (never committed)
- Tokens redacted in audit logs
- Use environment variables for production
- Rotate tokens every 60 days

### Rate Limiting

- Configurable rate limit (default: 50 posts/hour)
- Prevents accidental post flooding
- Rate limit enforced by MCP Facebook tool
- Facebook also has platform-level rate limits

### Page-Only Posting

- **Only Facebook Pages supported**
- Personal profile posting is prohibited
- Uses official Graph API (no scraping/automation)
- Complies with Facebook Platform Policy

## Audit Trail

All Facebook actions are logged to `logs/audit.jsonl`:

```json
{
  "timestamp": "2024-01-15T10:30:00",
  "event_type": "facebook_posted",
  "entity_id": "plan-001",
  "entity_type": "plan",
  "details": {
    "post_id": "123456789_987654321",
    "message_preview": "Excited to announce our new product...",
    "status": "posted"
  }
}
```

## Testing

### Manual Test

1. Create test task in `Inbox/test_facebook.md`
2. Move to `Needs_Action`
3. Run reasoning loop: `python -m src.cli.silver_loop run`
4. Check `Pending_Approval` for approval request
5. Review post content carefully
6. Move approval to `Approved`
7. Run reasoning loop again
8. Verify post on Facebook Page
9. Check task in `Done`

### Automated Test

```bash
python tests/test_facebook_workflow.py
```

This runs end-to-end tests covering:
- Task creation
- Skill loading
- Plan generation
- Approval workflow
- Audit trail verification

**Note**: Automated test does NOT actually post to Facebook (requires valid token and approval).

## Troubleshooting

### Post Not Publishing

**Check**:
1. Facebook Page Access Token configured correctly
2. Token has `pages_manage_posts` permission
3. Token not expired (check expiration date)
4. Page ID matches your Facebook Page
5. MCP server initialized successfully
6. Approval granted (file in `Approved` folder)
7. Rate limit not exceeded

**Logs**:
- `logs/silver_loop.log` - Reasoning loop execution
- `logs/audit.jsonl` - Audit trail events
- `logs/errors.log` - Error messages
- `mcp_server/logs/audit.log` - MCP server logs

### Token Expired

**Symptoms**:
- Error: "Invalid OAuth access token"
- Posts fail with authentication error

**Solution**:
1. Generate new Page Access Token
2. Update `mcp_server/config.md`
3. Restart reasoning loop

### Post Parsing Failed

**Check**:
1. Post format matches supported formats
2. Message not empty
3. Link is valid URL (if provided)
4. Message within character limit (63,206 characters)

### Rate Limit Exceeded

**Symptoms**:
- Error: "Rate limit exceeded"
- Posts queued but not publishing

**Solution**:
1. Wait for rate limit window to reset (1 hour)
2. Reduce posting frequency
3. Increase rate limit in config (if appropriate)

## Best Practices

1. **Always test with a test Page first**
2. **Review posts carefully before approval**
3. **Keep messages professional and on-brand**
4. **Include relevant links when appropriate**
5. **Monitor Page engagement after posting**
6. **Rotate tokens every 60 days**
7. **Keep rate limits reasonable**
8. **Back up important posts separately**
9. **Never share Page Access Tokens**
10. **Use unpublished posts for drafts**

## Example Tasks

### Simple Post

```markdown
---
id: simple-post-001
title: Share company update
priority: medium
---

We're excited to share our latest company update! Check out what we've been working on.
```

### Post with Link

```markdown
---
id: post-with-link-001
title: Share blog article
priority: high
---

---
message: New blog post: "10 Tips for Productivity" - Read more at our blog!
link: https://example.com/blog/productivity-tips
---
```

### Unpublished Draft

```markdown
---
id: draft-post-001
title: Draft announcement
priority: low
---

---
message: Coming soon: Exciting announcement!
published: false
---
```

## Facebook Platform Limits

### Character Limits
- **Message**: 63,206 characters maximum
- **Link**: Standard URL length limits

### Rate Limits
- **Platform**: Facebook enforces rate limits per app/page
- **System**: Configurable limit (default: 50/hour)
- **Recommendation**: Stay well below platform limits

### Content Policies
- Follow Facebook Community Standards
- Comply with Page category guidelines
- Avoid spam or misleading content
- Respect intellectual property

## Integration with Other Workflows

### Scheduled Posts

Tasks can be created programmatically for scheduled posts:
1. Create task with future timestamp
2. Reasoning loop processes when ready
3. Approval workflow ensures human oversight

### Content Calendar

Organize posts by:
1. Creating tasks in advance
2. Using priority for scheduling
3. Tags for content categories
4. Approval workflow for review

## Limitations

1. **Page-only**: Cannot post to personal profiles
2. **Human approval required**: Cannot post autonomously
3. **Rate limited**: Configurable limit prevents flooding
4. **No media upload**: Text and links only (no images/videos)
5. **Single Page**: All posts to configured Page
6. **No post editing**: Cannot edit after publishing
7. **No scheduling**: Posts immediately when approved

## Future Enhancements

- Image/video upload support
- Multiple Page support
- Post scheduling
- Post editing/deletion
- Analytics integration
- Comment monitoring
- Engagement tracking
- Content templates

## Compliance

### Facebook Platform Policy

This system complies with Facebook Platform Policy:
- Uses official Graph API
- No automation of personal profiles
- Requires human approval for all posts
- Respects rate limits
- Follows content guidelines

### Terms of Service

By using this system, you agree to:
- Facebook Platform Terms
- Page Terms and Policies
- Community Standards
- Applicable laws and regulations

## Support

For Facebook-specific issues:
- Facebook Developer Documentation: https://developers.facebook.com/docs/
- Graph API Reference: https://developers.facebook.com/docs/graph-api/
- Platform Policy: https://developers.facebook.com/docs/development/release/policies/

For system issues:
- Check logs in `logs/` directory
- Review audit trail in `logs/audit.jsonl`
- Verify configuration in `mcp_server/config.md`
