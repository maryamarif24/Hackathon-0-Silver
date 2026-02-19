# Implementation Plan: Silver Tier AI Employee Upgrade

**Branch**: `002-silver-tier-upgrade` | **Date**: 2026-02-13 | **Spec**: [spec.md](./spec.md)
**Input**: Feature specification from `/specs/002-silver-tier-upgrade/spec.md`

## Summary

Upgrade the Bronze AI Employee to Silver Tier by adding external automation capabilities through a controlled MCP server boundary. The system will support scheduled Claude reasoning loops (10-minute intervals), Gmail IMAP monitoring, email sending, and Facebook Page posting, all protected by a human-in-the-loop approval workflow. Core architecture remains file-based within the Obsidian vault, with all external actions routed through a single MCP server and implemented as modular Agent Skills.

## Technical Context

**Language/Version**: Python 3.11+
**Primary Dependencies**:
- watchdog (file system monitoring)
- imaplib (Gmail IMAP client, built-in)
- smtplib (email sending via MCP, built-in)
- requests (Facebook Graph API via MCP)
- pyyaml (YAML frontmatter parsing)
- python-frontmatter (Markdown with YAML)
- MCP SDK (Model Context Protocol server implementation)

**Storage**: Markdown files in Obsidian vault (local file system only)
**Testing**: Manual file inspection, folder transition validation, MCP tool invocation testing
**Target Platform**: Windows 10/11 with Obsidian vault, Python 3.11+ runtime
**Project Type**: Local file-based automation with controlled external integrations (Silver Tier)
**Performance Goals**:
- Process task files in <5 minutes per cycle
- Complete 10-minute scheduled loop in <5 minutes
- Gmail IMAP connection in <10 seconds
- Email/Facebook operations in <5 seconds each

**Constraints**:
- All operations within vault boundaries
- Single MCP server for external integrations
- No direct API calls from Claude (must use MCP tools)
- Approval workflow required for all external actions
- No personal Facebook profile automation
- No browser automation or web scraping

**Scale/Scope**:
- 10-20 tasks per processing cycle
- 100+ tasks per day
- 1000+ files in vault
- Single user operation

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

**Tier Selection**: Silver

**Silver Tier Compliance**:
- [x] All operations confined to Obsidian vault directory
- [x] External integrations ONLY through single MCP server
- [x] Scheduled processing allowed with user-defined frequency (10 minutes)
- [x] Approval workflow implemented for sensitive actions
- [x] State transitions include approval folders (/Pending_Approval → /Approved | /Rejected)
- [x] All AI functionality implemented as Agent Skills
- [x] All data stored as Markdown files
- [x] No direct API calls from Claude (must use MCP tools)
- [x] No personal Facebook profile automation
- [x] No browser automation or web scraping

**Constitutional Alignment**:
- ✅ Principle I (Local-First): Vault-centric with controlled MCP boundary
- ✅ Principle II (File System as Interface): All state via file location/content
- ✅ Principle III (Supervised Automation): Scheduled loop with approval workflow
- ✅ Principle IV (Folder-Based State Machine): Extended with approval folders
- ✅ Principle V (Controlled External Integration): Single MCP server boundary
- ✅ Principle VI (Markdown as Protocol): All artifacts in Markdown
- ✅ Principle VII (Human-in-the-Loop): Approval workflow for sensitive actions
- ✅ Principle VIII (Agent Skills Architecture): Modular skill-based implementation
- ✅ Principle IX (MCP Server Boundary): All external actions via MCP

## Project Structure

### Documentation (this feature)

```text
specs/002-silver-tier-upgrade/
├── plan.md              # This file
├── research.md          # Phase 0 output (technology decisions)
├── data-model.md        # Phase 1 output (entity schemas)
├── quickstart.md        # Phase 1 output (setup guide)
├── contracts/           # Phase 1 output (MCP tool contracts)
│   ├── mcp-server.md    # MCP server tool definitions
│   └── agent-skills.md  # Agent Skill interfaces
└── tasks.md             # Phase 2 output (/sp.tasks command)
```

### Source Code (repository root)

```text
# Single project structure (Python-based automation)
watcher/
├── inbox_watcher.py     # Existing Bronze Tier watcher
└── gmail_watcher.py     # New Gmail IMAP watcher

Skills/
├── planner_skill.py     # Plan generation skill
├── email_skill.py       # Email sending skill
└── facebook_skill.py    # Facebook posting skill

mcp_server/
├── server.py            # MCP server implementation
├── tools/
│   ├── email_tool.py    # send_email() tool
│   └── facebook_tool.py # post_facebook_page() tool
├── config.md            # Server configuration (credentials)
└── logs/                # Audit logs

scheduler/
├── reasoning_loop.py    # Main scheduled Claude invocation
└── task_scheduler.xml   # Windows Task Scheduler definition

src/
├── models/
│   ├── task.py          # Task entity
│   ├── plan.py          # Plan entity
│   └── approval.py      # Approval request entity
├── services/
│   ├── file_service.py  # File operations
│   ├── mcp_client.py    # MCP server client
│   └── skill_loader.py  # Agent Skill loader
└── lib/
    ├── markdown_parser.py
    └── folder_manager.py

tests/
├── integration/
│   ├── test_approval_workflow.py
│   ├── test_email_flow.py
│   └── test_facebook_flow.py
└── unit/
    ├── test_skills.py
    └── test_mcp_tools.py
```

**Structure Decision**: Single Python project structure chosen because:
- All components are Python-based automation scripts
- No frontend/backend separation needed (file-based interface)
- Modular organization by function (watchers, skills, MCP server, scheduler)
- Clear separation between Bronze components (watcher/) and Silver additions
- MCP server isolated in its own directory for security boundary

## Complexity Tracking

No constitutional violations. All requirements align with Silver Tier constraints.

---

## Phase 0: Research & Technology Decisions

### Research Questions

1. **MCP Server Implementation**: Which MCP SDK/framework to use for Python?
2. **Gmail IMAP Best Practices**: How to handle authentication, rate limiting, and connection management?
3. **Facebook Graph API Integration**: Which API version and endpoints for Page posting?
4. **Windows Task Scheduler**: How to configure reliable 10-minute scheduled tasks?
5. **Agent Skills Architecture**: How to implement modular, testable skill system?
6. **Approval Workflow**: How to detect sensitive actions and generate approval requests?

### Technology Decisions

**Decision 1: MCP Server Framework**
- **Chosen**: Official MCP Python SDK (anthropic/mcp-python)
- **Rationale**: Official SDK ensures compatibility with Claude, provides standard tool definition patterns, includes built-in server lifecycle management
- **Alternatives Considered**:
  - Custom HTTP server: More control but requires reimplementing MCP protocol
  - FastAPI-based: Good for REST but MCP SDK is purpose-built

**Decision 2: Gmail IMAP Library**
- **Chosen**: Built-in `imaplib` with `email` package
- **Rationale**: Standard library, no external dependencies, sufficient for basic IMAP operations
- **Alternatives Considered**:
  - `imapclient`: Higher-level API but adds dependency
  - Gmail API: Requires OAuth2 complexity, IMAP simpler for read-only monitoring

**Decision 3: Facebook Graph API**
- **Chosen**: Graph API v19.0 with `/me/feed` endpoint for Page posting
- **Rationale**: Latest stable version, Page Access Token provides secure Page-only access
- **Alternatives Considered**:
  - Older API versions: Less secure, deprecated features
  - Third-party SDKs: Adds dependencies, direct requests API is simple enough

**Decision 4: Task Scheduling**
- **Chosen**: Windows Task Scheduler with XML task definition
- **Rationale**: Native Windows solution, reliable, no additional services needed
- **Alternatives Considered**:
  - Python `schedule` library: Requires always-running process
  - Cron (WSL): Adds WSL dependency, Task Scheduler is native

**Decision 5: Agent Skills Pattern**
- **Chosen**: Python modules with standard interface (execute(), validate(), requires_approval())
- **Rationale**: Simple, testable, follows Python conventions, easy to extend
- **Alternatives Considered**:
  - Plugin system: Over-engineered for 3 skills
  - Class-based inheritance: Modules are simpler and more Pythonic

**Decision 6: Approval Detection**
- **Chosen**: Skill-level `requires_approval()` method returns boolean
- **Rationale**: Each skill knows if it needs approval, centralized in skill definition
- **Alternatives Considered**:
  - Regex pattern matching: Brittle, hard to maintain
  - LLM-based detection: Adds latency and complexity

### Best Practices

**Gmail IMAP**:
- Use app-specific password (not account password)
- Implement exponential backoff for rate limiting
- Mark emails as "seen" after processing to avoid duplicates
- Filter spam/trash folders
- Close connections properly to avoid quota issues

**Facebook Graph API**:
- Store Page Access Token securely in MCP config (not vault)
- Use long-lived tokens (60 days) with refresh mechanism
- Validate token before posting
- Handle API errors gracefully (rate limits, expired tokens)
- Log all API requests for audit trail

**MCP Server Security**:
- Store all credentials in mcp_server/config.md (not in vault files)
- Use environment variables for sensitive values
- Implement request logging for audit trail
- Validate all tool inputs before execution
- Return structured error responses

**Windows Task Scheduler**:
- Use "Run whether user is logged on or not" for reliability
- Set "Start the task only if the computer is on AC power" to false
- Configure retry on failure (3 attempts, 1-minute intervals)
- Log all executions to file for monitoring

---

## Phase 1: Design & Contracts

### Data Model

See [data-model.md](./data-model.md) for complete entity schemas.

**Key Entities**:
- Task (YAML frontmatter + Markdown body)
- Plan (structured execution plan with skill invocations)
- Approval Request (action description + risk assessment)
- Agent Skill (Python module with standard interface)
- Execution Log (audit trail entry)

### API Contracts

See [contracts/](./contracts/) for complete tool and skill definitions.

**MCP Server Tools**:
- `send_email(to: str, subject: str, body: str) -> {message_id: str, status: str}`
- `post_facebook_page(message: str, page_id: str) -> {post_id: str, status: str}`

**Agent Skills**:
- `planner_skill.execute(task: Task) -> Plan`
- `email_skill.execute(plan: Plan) -> ExecutionLog`
- `facebook_skill.execute(plan: Plan) -> ExecutionLog`

### Quickstart Guide

See [quickstart.md](./quickstart.md) for complete setup instructions.

**Setup Steps**:
1. Install Python 3.11+ and dependencies
2. Configure MCP server with credentials
3. Set up Gmail app-specific password
4. Obtain Facebook Page Access Token
5. Configure Windows Task Scheduler
6. Test approval workflow manually
7. Enable scheduled processing

---

## Architecture Decisions

### Decision 1: Scheduled Loop vs. Continuous Process

**Chosen**: Scheduled loop (Windows Task Scheduler every 10 minutes)

**Rationale**:
- Simpler than long-running process (no process management)
- Easier to debug (each execution is isolated)
- More reliable (Task Scheduler handles restarts)
- Aligns with constitutional "no Ralph Wiggum loops" principle

**Trade-offs**:
- 10-minute latency vs. real-time processing
- Acceptable for business automation use case

### Decision 2: MCP Server Deployment

**Chosen**: Local MCP server running as Windows service

**Rationale**:
- Single MCP server boundary (constitutional requirement)
- Local deployment keeps credentials on user's machine
- No cloud dependencies or external services
- Simple to configure and monitor

**Trade-offs**:
- Requires Windows service setup
- User must manage server lifecycle
- Acceptable for single-user local deployment

### Decision 3: Approval Workflow Implementation

**Chosen**: File-based approval with folder transitions

**Rationale**:
- Aligns with file-system-as-interface principle
- Human-readable approval requests (Markdown)
- Simple to implement and test
- User can batch-approve by moving multiple files

**Trade-offs**:
- No notification system (user must check folder)
- Acceptable given daily review assumption

### Decision 4: Agent Skills as Python Modules

**Chosen**: Python modules with standard interface (not classes or plugins)

**Rationale**:
- Simplest implementation for 3 skills
- Easy to test and extend
- Follows Python conventions
- No over-engineering

**Trade-offs**:
- Less flexible than plugin system
- Acceptable for fixed set of skills

---

## Risk Analysis

### Risk 1: MCP Server Unavailability

**Impact**: External actions fail, tasks queue in /Approved
**Mitigation**:
- Graceful degradation (log error, continue processing)
- Retry mechanism (move to /Needs_Action with retry instructions)
- Monitoring logs show MCP failures

### Risk 2: Gmail Rate Limiting

**Impact**: Email monitoring stops temporarily
**Mitigation**:
- Exponential backoff on rate limit errors
- Log rate limit events for monitoring
- System continues operating without Gmail monitoring

### Risk 3: Facebook Token Expiration

**Impact**: Facebook posting fails
**Mitigation**:
- Use long-lived tokens (60 days)
- Validate token before posting
- Alert user in /Needs_Action when token expires
- Document token refresh process in quickstart

### Risk 4: Approval Workflow Bypass

**Impact**: Unauthorized external actions
**Mitigation**:
- Skills enforce approval check before execution
- Audit trail logs all actions
- Constitutional compliance tests verify approval requirement

### Risk 5: Task Scheduler Failure

**Impact**: Scheduled loop doesn't run
**Mitigation**:
- Configure Task Scheduler retry on failure
- Log all executions for monitoring
- User can manually trigger processing as fallback

---

## Implementation Phases

### Phase 2A: Foundation (Bronze → Silver Transition)

**Goal**: Extend Bronze infrastructure for Silver capabilities

**Tasks**:
1. Create Silver Tier folder structure (/Pending_Approval, /Approved, /Rejected, /Skills)
2. Implement MCP server with email and Facebook tools
3. Create Agent Skills framework and loader
4. Implement approval detection and routing logic

**Deliverables**:
- MCP server running locally
- Agent Skills framework
- Approval workflow logic

### Phase 2B: Gmail Monitoring (User Story 3)

**Goal**: Implement Gmail IMAP watcher

**Tasks**:
1. Create gmail_watcher.py with IMAP connection
2. Implement email filtering (spam, trash exclusion)
3. Create task files from emails
4. Add error handling and logging

**Deliverables**:
- Gmail watcher creating task files in /Inbox
- Error logging to /mcp_server/logs/

### Phase 2C: Email Automation (User Story 1 - MVP)

**Goal**: Implement email sending with approval workflow

**Tasks**:
1. Implement planner_skill for email tasks
2. Implement email_skill with MCP integration
3. Create approval request generation
4. Test end-to-end email flow

**Deliverables**:
- Email sending via approval workflow
- Audit trail in /mcp_server/logs/

### Phase 2D: Facebook Automation (User Story 2)

**Goal**: Implement Facebook Page posting

**Tasks**:
1. Implement facebook_skill with Graph API integration
2. Add personal profile detection and rejection
3. Test end-to-end Facebook flow

**Deliverables**:
- Facebook Page posting via approval workflow
- Personal profile automation blocked

### Phase 2E: Scheduled Processing

**Goal**: Enable autonomous scheduled execution

**Tasks**:
1. Create reasoning_loop.py script
2. Configure Windows Task Scheduler
3. Implement mutex/lock for concurrent execution prevention
4. Test scheduled execution

**Deliverables**:
- Scheduled loop running every 10 minutes
- Execution logs for monitoring

---

## Testing Strategy

### Manual Testing

**Approval Workflow**:
1. Create task requiring email sending
2. Verify approval request in /Pending_Approval
3. Move to /Approved
4. Verify email sent and task in /Done

**Gmail Monitoring**:
1. Send test email to monitored account
2. Verify task file created in /Inbox
3. Verify email metadata captured correctly

**Error Handling**:
1. Stop MCP server
2. Approve email action
3. Verify error report in /Needs_Action

### Integration Testing

- End-to-end email flow (Inbox → Approval → Execution → Done)
- End-to-end Facebook flow (Inbox → Approval → Execution → Done)
- Gmail monitoring → Task creation → Processing
- MCP server failure → Graceful degradation
- Concurrent execution prevention

### Constitutional Compliance Testing

- Verify no direct API calls from Claude
- Verify all external actions require approval
- Verify personal Facebook automation blocked
- Verify audit trail completeness

---

## Deployment Plan

### Prerequisites

- Windows 10/11 with Python 3.11+
- Obsidian vault configured
- Gmail account with IMAP enabled
- Facebook Page with Admin access
- Network connectivity

### Setup Steps

1. Install Python dependencies: `pip install -r requirements.txt`
2. Configure MCP server credentials in `mcp_server/config.md`
3. Start MCP server: `python mcp_server/server.py`
4. Test MCP tools manually
5. Configure Windows Task Scheduler with `scheduler/task_scheduler.xml`
6. Test scheduled execution manually
7. Enable scheduled processing

### Rollback Plan

- Stop Windows Task Scheduler task
- Stop MCP server
- Revert to Bronze Tier (manual processing only)
- No data loss (all state in vault files)

---

## Success Metrics

Aligned with spec.md Success Criteria:

- SC-001: 95% of tasks processed within 10 minutes ✓
- SC-002: 100% approval requirement for external actions ✓
- SC-003: 95%+ email sending success rate ✓
- SC-004: 95%+ Facebook posting success rate ✓
- SC-005: Zero unauthorized external actions ✓
- SC-006: 95% Gmail monitoring within 10 minutes ✓
- SC-007: 100% audit trail completeness ✓
- SC-008: Error reports within 10 minutes ✓
- SC-009: Graceful degradation on MCP failure ✓
- SC-010: <2 minute approval review time ✓

---

## Next Steps

1. Run `/sp.tasks` to generate implementation tasks
2. Implement Phase 2A (Foundation)
3. Implement Phase 2C (Email - MVP)
4. Test and validate MVP
5. Implement remaining phases (Gmail, Facebook, Scheduler)
6. Deploy and monitor
