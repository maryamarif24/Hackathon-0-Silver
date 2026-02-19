# Pending_Approval Folder

**Purpose**: Holds action proposals requiring human approval before execution.

## Silver Tier Approval Workflow

This folder is part of the Silver Tier human-in-the-loop approval system. Actions that are sensitive or potentially impactful must be reviewed by a human before execution.

### Actions Requiring Approval

- Sending emails to external recipients
- Posting to Facebook Pages
- Executing actions with financial implications
- Modifying critical system files
- Any action marked as "sensitive" in Plan.md

### File Format

Each approval request should be a Markdown file with:

```markdown
---
action_type: [email | facebook_post | file_modification | other]
created: [ISO timestamp]
task_id: [reference to originating task]
risk_level: [low | medium | high]
---

# Approval Request: [Brief Title]

## Action Description
[Clear description of what will be done]

## Rationale
[Why this action is needed]

## Expected Outcome
[What will happen if approved]

## Risk Assessment
[Potential risks and mitigation]

## Approval Decision
- [ ] Move to /Approved to execute
- [ ] Move to /Rejected to decline
```

### Workflow

1. AI generates approval request here
2. User reviews the proposal
3. User moves file to `/Approved` (execute) or `/Rejected` (decline)
4. AI processes approved actions on next scheduled loop or manual trigger
