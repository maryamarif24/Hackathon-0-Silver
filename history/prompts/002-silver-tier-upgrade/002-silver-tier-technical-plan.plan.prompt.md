---
id: 002
title: Silver Tier Technical Plan
stage: plan
date: 2026-02-13
surface: agent
model: claude-sonnet-4-5
feature: 002-silver-tier-upgrade
branch: 002-silver-tier-upgrade
user: HP
command: /sp.plan
labels: ["silver-tier", "technical-plan", "mcp-server", "agent-skills", "architecture"]
links:
  spec: specs/002-silver-tier-upgrade/spec.md
  ticket: null
  adr: null
  pr: null
files:
  - specs/002-silver-tier-upgrade/plan.md
  - specs/002-silver-tier-upgrade/research.md
  - specs/002-silver-tier-upgrade/data-model.md
  - specs/002-silver-tier-upgrade/contracts/mcp-server.md
  - specs/002-silver-tier-upgrade/contracts/agent-skills.md
  - specs/002-silver-tier-upgrade/quickstart.md
tests:
  - Constitutional compliance validation
  - Technology decision research
---

## Prompt

```text
Create the Silver Tier technical plan.

WATCHERS:
1. Inbox watcher (existing)
2. Gmail IMAP watcher (new)

REASONING LOOP:
1. Scheduled Claude execution
2. Scan Needs_Action
3. Generate Plan.md files
4. Detect sensitive actions
5. Route to Pending_Approval if required

MCP SERVER:
1. Build MCP server exposing:
   - send_email()
   - post_facebook_page()
2. Facebook integration via Meta Graph API

APPROVAL FLOW:
1. Plan created
2. If external → Pending_Approval
3. Human moves to Approved
4. Claude executes via MCP
5. Move to Done

AGENT SKILLS:
1. planner_skill.py
2. email_skill.py
3. facebook_skill.py

SCHEDULER:
- Windows Task Scheduler
- Run every 10 minutes

CONSTRAINTS:
- No direct API usage by Claude
- No personal Facebook automation
- All external actions must pass through MCP
```

## Response snapshot

Created comprehensive technical plan for Silver Tier upgrade with complete Phase 0 (Research) and Phase 1 (Design) artifacts:

**Technical Plan (plan.md)**:
- Python 3.11+ with standard libraries (imaplib, smtplib) and minimal dependencies
- Single project structure with modular organization (watchers, skills, MCP server, scheduler)
- Constitutional compliance verified across all 9 Silver Tier principles
- 5 implementation phases: Foundation, Gmail Monitoring, Email Automation (MVP), Facebook Automation, Scheduled Processing
- Risk analysis with mitigation strategies for 5 key risks
- Testing strategy covering manual, integration, and constitutional compliance testing

**Research Document (research.md)**:
- 6 technology decisions documented with rationale and alternatives
- MCP Server: Official Anthropic MCP Python SDK
- Gmail: Built-in imaplib with app-specific passwords
- Facebook: Graph API v19.0 with Page Access Tokens
- Scheduler: Windows Task Scheduler with XML definition
- Skills: Python modules with standard interface
- Approval: Skill-level requires_approval() method

**Data Model (data-model.md)**:
- 8 entity schemas with YAML frontmatter + Markdown body
- Task, Plan, Approval Request, Agent Skill, Execution Log, Gmail Email entities
- State transition diagrams for folder-based workflow
- Validation rules and file naming conventions
- Storage location mapping

**MCP Server Contracts (contracts/mcp-server.md)**:
- send_email() tool with input/output schemas, error codes, rate limits
- post_facebook_page() tool with personal profile protection
- get_gmail_emails() internal tool for IMAP monitoring
- Configuration schema with environment variable support
- Audit trail format (JSON Lines)
- Security requirements and testing procedures

**Agent Skills Contracts (contracts/agent-skills.md)**:
- Standard AgentSkill interface with execute(), validate(), requires_approval(), get_metadata()
- planner_skill: Generate execution plans (no approval required)
- email_skill: Send emails via MCP (approval required)
- facebook_skill: Post to Pages via MCP (approval required, personal profile blocked)
- SkillLoader for dynamic skill loading
- Error handling patterns and testing guidelines

**Quickstart Guide (quickstart.md)**:
- 10-step setup process (30-45 minutes)
- Python dependencies installation
- Gmail IMAP configuration with app-specific password
- Facebook Page Access Token generation (long-lived)
- MCP server configuration and startup
- Windows Task Scheduler setup
- Approval workflow testing
- Gmail monitoring and Facebook posting tests
- Troubleshooting guide and security checklist

**Key Architecture Decisions**:
1. Scheduled loop (10 min) vs continuous process → Scheduled for simplicity and reliability
2. Local MCP server as Windows service → Single boundary, local credentials
3. File-based approval workflow → Aligns with file-system-as-interface principle
4. Python modules for skills → Simplest for 3 fixed skills

**Constitutional Compliance**:
- ✅ All 10 Silver Tier compliance checks passed
- ✅ All 9 constitutional principles aligned
- ✅ No violations requiring justification
- ✅ Approval workflow enforced for all external actions
- ✅ Personal Facebook profile automation explicitly blocked

## Outcome

- ✅ Impact: Complete technical plan ready for implementation. All Phase 0 (Research) and Phase 1 (Design) artifacts created. Technology stack decided, architecture designed, contracts defined, setup documented.
- 🧪 Tests: Constitutional compliance validation passed, technology decisions researched and documented
- 📁 Files: 6 files created (plan.md, research.md, data-model.md, 2 contract files, quickstart.md)
- 🔁 Next prompts: `/sp.tasks` to generate implementation tasks, begin Phase 2A (Foundation) implementation
- 🧠 Reflection: Planning phase comprehensive and thorough. All unknowns resolved through research. Architecture balances simplicity (Python modules, standard libraries) with capability (MCP server, scheduled processing). Approval workflow ensures human control. Ready for task generation and implementation.

## Evaluation notes (flywheel)

- Failure modes observed: None. Planning proceeded systematically through research, design, and documentation phases.
- Graders run and results (PASS/FAIL): Constitutional compliance PASS - all Silver Tier constraints satisfied, no violations
- Prompt variant (if applicable): N/A
- Next experiment (smallest change to try): Generate tasks with `/sp.tasks` and validate task breakdown aligns with implementation phases defined in plan
