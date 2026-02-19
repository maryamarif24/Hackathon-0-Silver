---
id: 002
title: Silver Tier Constitutional Amendment
stage: constitution
date: 2026-02-13
surface: agent
model: claude-sonnet-4-5
feature: none
branch: 001-bronze-ai-employee
user: maryamarif24
command: /sp.constitution
labels: ["constitution", "silver-tier", "tier-progression", "mcp-server", "approval-workflow", "agent-skills"]
links:
  spec: null
  ticket: null
  adr: null
  pr: null
files:
  - .specify/memory/constitution.md
  - .specify/templates/plan-template.md
  - .specify/templates/spec-template.md
  - .specify/templates/tasks-template.md
tests:
  - Manual validation of constitutional compliance
---

## Prompt

Amend the constitution to enable Silver Tier for the Personal AI Employee.

SILVER AUTHORIZATIONS:
- Multiple watchers allowed
- Scheduled Claude reasoning loop allowed
- One MCP server allowed
- Email sending allowed via MCP
- Facebook Page posting allowed via official Meta Graph API
- Human-in-the-loop approval required for sensitive actions
- All AI functionality implemented as Agent Skills

SILVER RULES:
- No automation of personal Facebook profiles
- Only Facebook Page posting allowed via official Graph API
- No browser automation or scraping
- All external actions must go through MCP server
- No direct API calls from Claude
- Sensitive actions require approval workflow
- All actions must originate from a Plan.md file
- No autonomous destructive behavior
- Local-first architecture preserved

NEW REQUIRED FOLDERS:
- Pending_Approval
- Approved
- Rejected
- Skills
- mcp_server

This amendment authorizes Silver Tier functionality only

## Response snapshot

Successfully amended constitution from v1.0.0 to v2.0.0 (MAJOR version bump) to authorize Silver Tier capabilities.

**Key Changes**:
- Modified Principle III: Manual Trigger → Supervised Automation (allows scheduled loops)
- Modified Principle V: Zero External Integration → Controlled External Integration (MCP server, email, Facebook Pages)
- Extended Principle IV: Added approval workflow folders (/Pending_Approval, /Approved, /Rejected, /Skills, /mcp_server)
- Added Principle VII: Human-in-the-Loop Approval (mandatory for sensitive actions)
- Added Principle VIII: Agent Skills Architecture (modular AI capabilities)
- Added Principle IX: MCP Server Boundary (single server constraint)
- Added Silver Tier Architecture Extensions (scheduled processing, approval workflows)
- Added Silver Tier Prohibited Actions (explicit boundaries: no personal Facebook automation, no browser automation, no web scraping)

**Template Updates**:
- Updated plan-template.md with Silver Tier compliance checklist
- Updated spec-template.md with Silver Tier constraints and tier selection
- Updated tasks-template.md with Silver Tier foundational tasks

**Preserved Bronze Principles**:
- Local-first architecture (with MCP extension)
- File system as interface
- Folder-based state machine (extended)
- Markdown as protocol

**Version**: 2.0.0 | **Ratified**: 2026-02-12 | **Last Amended**: 2026-02-13

## Outcome

- ✅ Impact: MAJOR constitutional amendment enabling Silver Tier with controlled external integrations, scheduled processing, and approval workflows
- 🧪 Tests: Manual validation required for approval workflow, MCP server boundary, and scheduled loop behavior
- 📁 Files: Constitution and all three templates updated (plan, spec, tasks)
- 🔁 Next prompts: Create ADR for tier progression decision, implement Silver Tier infrastructure (folders, MCP server, approval workflow), define initial Agent Skills
- 🧠 Reflection: Silver Tier maintains local-first foundation while enabling practical productivity features through controlled boundaries (single MCP server, approval workflows, Plan.md-driven actions)

## Evaluation notes (flywheel)

- Failure modes observed: None during amendment process
- Graders run and results (PASS/FAIL): Manual review PASS - all principles coherent, templates aligned, version bump justified
- Prompt variant (if applicable): N/A
- Next experiment (smallest change to try): Implement approval workflow prototype to validate human-in-the-loop design
