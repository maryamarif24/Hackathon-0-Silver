# Data Model: Silver Tier AI Employee Upgrade

**Feature**: 002-silver-tier-upgrade
**Date**: 2026-02-13

## Overview

This document defines the data entities for the Silver Tier AI Employee system. All entities are stored as Markdown files with YAML frontmatter, following the file-system-as-interface principle.

---

## Entity: Task

**Location**: `/Inbox`, `/Needs_Action`, `/Done`
**Format**: Markdown with YAML frontmatter

### Schema

```yaml
---
id: string                    # Unique identifier (UUID or timestamp-based)
title: string                 # Brief task description
created: datetime             # ISO 8601 timestamp
priority: string              # "high" | "medium" | "low"
source: string                # "manual" | "gmail" | "scheduled"
status: string                # "pending" | "processing" | "completed" | "failed"
tags: list[string]            # Optional categorization tags
---

# Task Description

[Markdown body with detailed task description]

## Context

[Optional additional context, background information]

## Expected Outcome

[What success looks like for this task]
```

### Example

```yaml
---
id: task-2026-02-13-001
title: Send project update email to client
created: 2026-02-13T10:30:00Z
priority: high
source: manual
status: pending
tags: [email, client-communication]
---

# Task Description

Send an email to client@example.com with the latest project status update.

## Context

Client requested weekly updates on project progress. This is the weekly update for week of Feb 10-14.

## Expected Outcome

Email sent successfully with project milestones, blockers, and next steps.
```

### Validation Rules

- `id` must be unique across all tasks
- `created` must be valid ISO 8601 datetime
- `priority` must be one of: "high", "medium", "low"
- `source` must be one of: "manual", "gmail", "scheduled"
- `status` must be one of: "pending", "processing", "completed", "failed"
- Title must be non-empty and under 200 characters

### State Transitions

- `/Inbox` → `/Needs_Action` (after classification)
- `/Needs_Action` → `/Plans` (after plan generation)
- `/Plans` → `/Pending_Approval` (if requires approval)
- `/Plans` → `/Done` (if no approval needed and executed)
- `/Pending_Approval` → `/Approved` (user approval)
- `/Pending_Approval` → `/Rejected` (user rejection)
- `/Approved` → `/Done` (after execution)
- `/Approved` → `/Needs_Action` (on execution failure)

---

## Entity: Plan

**Location**: `/Plans`
**Format**: Markdown with YAML frontmatter

### Schema

```yaml
---
id: string                    # Unique identifier
task_id: string               # Reference to originating task
created: datetime             # ISO 8601 timestamp
requires_approval: boolean    # Whether plan needs human approval
skills_required: list[string] # Agent Skills to invoke
estimated_duration: string    # Human-readable duration estimate
---

# Plan: [Task Title]

## Objective

[Clear statement of what this plan will accomplish]

## Steps

1. [Step 1 description]
   - Skill: `skill_name`
   - Input: [required inputs]
   - Output: [expected outputs]

2. [Step 2 description]
   - Skill: `skill_name`
   - Input: [required inputs]
   - Output: [expected outputs]

## Success Criteria

- [Criterion 1]
- [Criterion 2]

## Risks

- [Risk 1 and mitigation]
- [Risk 2 and mitigation]
```

### Example

```yaml
---
id: plan-2026-02-13-001
task_id: task-2026-02-13-001
created: 2026-02-13T10:35:00Z
requires_approval: true
skills_required: [email_skill]
estimated_duration: 5 minutes
---

# Plan: Send project update email to client

## Objective

Send a professional email to client@example.com with project status update for week of Feb 10-14.

## Steps

1. Compose email with project milestones, blockers, and next steps
   - Skill: `email_skill`
   - Input: recipient, subject, body
   - Output: message_id, status

## Success Criteria

- Email delivered successfully
- Client receives update within 10 minutes
- Audit trail logged

## Risks

- MCP server unavailable: Retry mechanism will queue for next cycle
- SMTP failure: Error report generated in /Needs_Action
```

### Validation Rules

- `id` must be unique
- `task_id` must reference existing task
- `requires_approval` must be boolean
- `skills_required` must be non-empty list
- All referenced skills must exist in `/Skills`

---

## Entity: Approval Request

**Location**: `/Pending_Approval`
**Format**: Markdown with YAML frontmatter

### Schema

```yaml
---
id: string                    # Unique identifier
plan_id: string               # Reference to plan requiring approval
task_id: string               # Reference to originating task
created: datetime             # ISO 8601 timestamp
action_type: string           # "email" | "facebook_post" | "other"
risk_level: string            # "low" | "medium" | "high"
---

# Approval Request: [Brief Title]

## Action Description

[Clear description of what will be done]

## Rationale

[Why this action is needed]

## Expected Outcome

[What will happen if approved]

## Risk Assessment

**Risk Level**: [low | medium | high]

**Potential Risks**:
- [Risk 1]
- [Risk 2]

**Mitigation**:
- [Mitigation 1]
- [Mitigation 2]

## Approval Decision

**Instructions**: Move this file to one of:
- `/Approved` - Execute this action
- `/Rejected` - Decline this action

**Deadline**: [Optional deadline for decision]
```

### Example

```yaml
---
id: approval-2026-02-13-001
plan_id: plan-2026-02-13-001
task_id: task-2026-02-13-001
created: 2026-02-13T10:35:00Z
action_type: email
risk_level: low
---

# Approval Request: Send project update email

## Action Description

Send email to client@example.com with subject "Project Update - Week of Feb 10-14" containing project milestones, current blockers, and next steps.

## Rationale

Client requested weekly project updates. This maintains communication and transparency.

## Expected Outcome

Client receives professional email with project status. Email logged to audit trail.

## Risk Assessment

**Risk Level**: low

**Potential Risks**:
- Email could contain sensitive project information
- Recipient address could be incorrect

**Mitigation**:
- Email content reviewed in this approval request
- Recipient address verified: client@example.com

## Approval Decision

**Instructions**: Move this file to one of:
- `/Approved` - Send the email
- `/Rejected` - Do not send the email

**Deadline**: Within 24 hours for timely communication
```

### Validation Rules

- `id` must be unique
- `plan_id` must reference existing plan
- `task_id` must reference existing task
- `action_type` must be one of: "email", "facebook_post", "other"
- `risk_level` must be one of: "low", "medium", "high"

---

## Entity: Agent Skill

**Location**: `/Skills`
**Format**: Markdown with YAML frontmatter (definition) + Python module (implementation)

### Schema (Definition)

```yaml
---
skill_name: string            # Unique skill identifier
version: string               # Semantic version
description: string           # Brief description
permissions: list[string]     # Required MCP tools or capabilities
requires_approval: boolean    # Whether skill needs approval
inputs: list[object]          # Input parameters
outputs: list[object]         # Output parameters
---

# Skill: [Skill Name]

## Description

[Detailed description of what this skill does]

## Implementation

**Module**: `Skills/[skill_name].py`

**Interface**:
```python
def execute(task: Task, plan: Plan) -> ExecutionLog:
    """Execute the skill logic"""
    pass

def validate(task: Task) -> bool:
    """Validate inputs before execution"""
    pass

def requires_approval() -> bool:
    """Check if this skill needs approval"""
    pass
```

## Test Cases

1. [Test case 1]
2. [Test case 2]

## Validation Criteria

- [Criterion 1]
- [Criterion 2]
```

### Example

```yaml
---
skill_name: email_skill
version: 1.0.0
description: Send emails via MCP server
permissions: [mcp_email_tool]
requires_approval: true
inputs:
  - name: recipient
    type: email
    required: true
  - name: subject
    type: string
    required: true
  - name: body
    type: string
    required: true
outputs:
  - name: message_id
    type: string
  - name: status
    type: string
---

# Skill: Email Sending

## Description

Sends emails to external recipients using the MCP server email tool. All email operations require human approval via the approval workflow.

## Implementation

**Module**: `Skills/email_skill.py`

**Interface**:
```python
def execute(task: Task, plan: Plan) -> ExecutionLog:
    """Send email via MCP server"""
    # Extract email parameters from plan
    # Call MCP send_email() tool
    # Return execution log
    pass

def validate(task: Task) -> bool:
    """Validate email parameters"""
    # Check recipient is valid email
    # Check subject and body are non-empty
    pass

def requires_approval() -> bool:
    """Email sending always requires approval"""
    return True
```

## Test Cases

1. Valid email with all fields → Email sent successfully
2. Invalid email address → Validation error
3. MCP server unavailable → Error report generated

## Validation Criteria

- Recipient is valid email address
- Subject is non-empty
- Body is non-empty
- MCP server is reachable
```

### Validation Rules

- `skill_name` must be unique and match Python module name
- `version` must follow semantic versioning
- `requires_approval` must be boolean
- All `inputs` must have name, type, and required fields
- All `outputs` must have name and type fields

---

## Entity: Execution Log

**Location**: `/Done` (embedded in completed task), `/mcp_server/logs/`
**Format**: Markdown with YAML frontmatter

### Schema

```yaml
---
id: string                    # Unique identifier
task_id: string               # Reference to task
plan_id: string               # Reference to plan
skill_name: string            # Skill that was executed
executed_at: datetime         # ISO 8601 timestamp
status: string                # "success" | "failure"
duration_ms: integer          # Execution duration in milliseconds
---

# Execution Log: [Skill Name]

## Parameters

**Input**:
```yaml
[Input parameters as YAML]
```

**Output**:
```yaml
[Output results as YAML]
```

## Outcome

[Description of what happened]

## Errors

[Any errors encountered, or "None"]

## Audit Trail

- Timestamp: [ISO 8601]
- User: [User who approved, if applicable]
- MCP Tool: [Tool invoked, if applicable]
- Request ID: [MCP request ID, if applicable]
```

### Example

```yaml
---
id: log-2026-02-13-001
task_id: task-2026-02-13-001
plan_id: plan-2026-02-13-001
skill_name: email_skill
executed_at: 2026-02-13T10:45:00Z
status: success
duration_ms: 1250
---

# Execution Log: Email Sending

## Parameters

**Input**:
```yaml
recipient: client@example.com
subject: Project Update - Week of Feb 10-14
body: |
  Dear Client,

  Here is your weekly project update...
```

**Output**:
```yaml
message_id: <abc123@mail.example.com>
status: sent
```

## Outcome

Email sent successfully to client@example.com. Message ID: <abc123@mail.example.com>

## Errors

None

## Audit Trail

- Timestamp: 2026-02-13T10:45:00Z
- User: HP (approved)
- MCP Tool: send_email
- Request ID: mcp-req-001
```

### Validation Rules

- `id` must be unique
- `task_id` and `plan_id` must reference existing entities
- `skill_name` must reference existing skill
- `executed_at` must be valid ISO 8601 datetime
- `status` must be one of: "success", "failure"
- `duration_ms` must be non-negative integer

---

## Entity: Gmail Email

**Location**: `/Inbox` (converted to Task)
**Format**: Markdown with YAML frontmatter

### Schema (Intermediate representation before Task conversion)

```yaml
---
email_id: string              # Gmail message ID
from: string                  # Sender email address
subject: string               # Email subject
received_at: datetime         # ISO 8601 timestamp
labels: list[string]          # Gmail labels
---

# Email: [Subject]

## From

[Sender name and email]

## Body

[Email body content]

## Attachments

[List of attachments, if any]
```

### Conversion to Task

Gmail emails are converted to Task entities with:
- `source: "gmail"`
- `title: "[Email] {subject}"`
- Body includes sender, subject, and email content

---

## Relationships

```
Task (1) ──> (1) Plan
Plan (1) ──> (0..1) Approval Request
Plan (1) ──> (1..*) Agent Skill
Agent Skill (1) ──> (0..*) Execution Log
Task (1) ──> (0..*) Execution Log
```

---

## File Naming Conventions

- Tasks: `{id}.md` (e.g., `task-2026-02-13-001.md`)
- Plans: `{id}.md` (e.g., `plan-2026-02-13-001.md`)
- Approval Requests: `{id}-approval.md` (e.g., `approval-2026-02-13-001-approval.md`)
- Skills: `{skill_name}.md` (definition) + `{skill_name}.py` (implementation)
- Execution Logs: `{id}.md` (e.g., `log-2026-02-13-001.md`)

---

## Storage Locations Summary

| Entity | Primary Location | Secondary Locations |
|--------|-----------------|---------------------|
| Task | /Inbox, /Needs_Action | /Done |
| Plan | /Plans | - |
| Approval Request | /Pending_Approval | /Approved, /Rejected |
| Agent Skill | /Skills | - |
| Execution Log | /Done (embedded) | /mcp_server/logs/ |
| Gmail Email | /Inbox (as Task) | - |
