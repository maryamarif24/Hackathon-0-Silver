# Skills Folder

**Purpose**: Agent skill definitions and implementations for modular AI capabilities.

## Silver Tier Agent Skills Architecture

All AI functionality must be implemented as modular, reusable Agent Skills defined in this folder.

### Skill Definition Format

Each skill is a Markdown file with YAML frontmatter:

```markdown
---
skill_name: send_email
description: Send email via MCP server
version: 1.0.0
permissions:
  - mcp_email_tool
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
requires_approval: true
---

# Skill: Send Email

## Description
Sends an email to external recipients using the MCP server email tool.

## Implementation
[Detailed steps for skill execution]

## Test Cases
1. Valid email with all fields
2. Invalid email address handling
3. MCP server unavailable handling

## Validation Criteria
- Email sent successfully
- Message ID returned
- Audit log created
```

### Skill Execution

- Skills invoked from Plan.md files only
- Execution logged to audit trail
- Failed skills generate error reports
- Skills cannot self-modify without approval

### Skill Categories

- **Communication**: Email, Facebook posting
- **File Operations**: Read, write, move, archive
- **Analysis**: Data processing, report generation
- **Workflow**: Task routing, approval requests
