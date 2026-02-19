# Personal AI Employee Constitution

<!--
Sync Impact Report:
Version: 1.0.0 → 2.0.0
Change Type: MAJOR - Silver Tier authorization (relaxes Bronze restrictions)
Modified Principles:
  - Principle III: Manual Trigger Model → Supervised Automation Model (allows scheduled loops)
  - Principle V: Zero External Integration → Controlled External Integration (allows MCP, email, Facebook Pages)
  - Principle IV: Folder-Based State Machine → Extended to include approval workflow folders
Added Sections:
  - Principle VII: Human-in-the-Loop Approval (NEW)
  - Principle VIII: Agent Skills Architecture (NEW)
  - Principle IX: MCP Server Boundary (NEW)
  - Silver Tier Architecture Constraints (scheduled processing, approval workflows)
  - Silver Tier Prohibited Actions (explicit boundaries)
Removed Sections: None (Bronze principles preserved as foundation)
Templates Status:
  - .specify/templates/plan-template.md: ✅ COMPLIANT (Silver Tier compliance checks present)
  - .specify/templates/spec-template.md: ✅ COMPLIANT (Silver Tier marker and constraints present)
  - .specify/templates/tasks-template.md: ✅ COMPLIANT (Silver foundational tasks present)
  - .specify/templates/commands/*.md: N/A (no command files found)
Folder Structure:
  - ✅ /Pending_Approval created (approval workflow)
  - ✅ /Approved created (approved actions)
  - ✅ /Rejected created (rejected actions audit trail)
  - ✅ /Skills created (agent skill definitions)
  - ✅ /mcp_server created (MCP configuration and logs)
Follow-up TODOs:
  - Create ADR for tier progression decision (recommended)
  - Document MCP server setup and configuration
  - Define initial Agent Skills for common operations
-->

## Core Principles

### I. Local-First Architecture (PRESERVED)

All AI operations MUST occur within the designated Obsidian vault boundaries. The system SHALL NOT:
- Access files outside the vault directory
- Make external API calls except through authorized MCP server (Silver Tier only)
- Connect to cloud services except via MCP server (Silver Tier only)
- Use network resources beyond local file system and authorized MCP integrations

**Rationale**: Local-first remains the foundation. Silver Tier extends capabilities through a controlled MCP boundary while preserving vault-centric architecture and user data sovereignty.

### II. File System as Interface (PRESERVED)

All system interactions MUST use file system operations as the primary interface:
- State is represented by file location and content
- Input arrives as new/modified files in designated folders
- Output is written as new/modified files
- No database, no message queues, no external protocols (except MCP server)

**Rationale**: File system operations remain universal, debuggable, and human-readable. This constraint ensures transparency and allows users to inspect/modify any system state directly.

### III. Supervised Automation Model (AMENDED - Silver Tier)

**Bronze Tier**: AI MUST NOT operate autonomously. Processing occurs ONLY when user explicitly invokes Claude CLI.

**Silver Tier**: AI MAY operate on scheduled intervals with the following constraints:
- Scheduled Claude reasoning loop MUST be explicitly configured by user
- Loop frequency MUST be user-defined (e.g., every 15 minutes, hourly, daily)
- Loop MUST process files from designated folders only
- Loop MUST respect approval workflows for sensitive actions
- User MUST be able to disable scheduled processing at any time
- No "Ralph Wiggum loops" - all processing must originate from Plan.md files

**Rationale**: Silver Tier enables productivity through scheduled processing while maintaining user control via approval workflows and explicit configuration. All autonomous actions must be pre-authorized in Plan.md files.

### IV. Folder-Based State Machine (EXTENDED - Silver Tier)

**Bronze Tier Folders**:
- `/Inbox` → New tasks awaiting classification
- `/Needs_Action` → Tasks requiring AI processing
- `/Plans` → Generated plans awaiting execution
- `/Done` → Completed tasks (archive)

**Silver Tier Additional Folders**:
- `/Pending_Approval` → Actions requiring human approval before execution
- `/Approved` → Actions approved by user, ready for execution
- `/Rejected` → Actions rejected by user (audit trail)
- `/Skills` → Agent skill definitions and implementations
- `/mcp_server` → MCP server configuration and logs

State transitions occur via file movement. No state exists outside this folder structure.

**Rationale**: Approval workflow folders enable human-in-the-loop control for sensitive actions. Skills folder supports modular AI capabilities. MCP folder isolates external integration configuration.

### V. Controlled External Integration (AMENDED - Silver Tier)

**Bronze Tier**: NO external integrations of any kind.

**Silver Tier Authorizations**:
- ONE MCP server allowed for external integrations
- Email sending allowed via MCP server only
- Facebook Page posting allowed via official Meta Graph API through MCP server
- All external actions MUST go through MCP server (no direct API calls from Claude)
- Sensitive actions MUST require human approval via `/Pending_Approval` workflow

**Silver Tier Prohibitions** (NON-NEGOTIABLE):
- NO automation of personal Facebook profiles
- NO browser automation or web scraping
- NO direct API calls from Claude (must use MCP server)
- NO autonomous destructive actions without approval
- NO WhatsApp automation (reserved for Gold Tier)
- NO multiple MCP servers (single server boundary enforced)

**Rationale**: Silver Tier enables practical productivity (email, social media management) through a controlled MCP boundary. Single MCP server constraint maintains architectural simplicity. Approval workflows prevent unauthorized actions.

### VI. Markdown as Protocol (PRESERVED)

All data storage and communication MUST use Markdown format:
- Task definitions in Markdown
- Plans and specifications in Markdown
- Logs and history in Markdown
- Approval requests in Markdown
- Skill definitions in Markdown
- Structured data embedded as YAML frontmatter or code blocks

**Rationale**: Markdown remains human-readable, version-control friendly, and Obsidian-native. This ensures all system artifacts are accessible without special tools.

### VII. Human-in-the-Loop Approval (NEW - Silver Tier)

Sensitive actions MUST require explicit human approval before execution:

**Actions Requiring Approval**:
- Sending emails to external recipients
- Posting to Facebook Pages
- Executing actions with financial implications
- Modifying critical system files
- Any action marked as "sensitive" in Plan.md

**Approval Workflow**:
1. AI generates action proposal in `/Pending_Approval` with:
   - Clear description of action
   - Rationale and context
   - Expected outcome
   - Risk assessment
2. User reviews proposal and moves to `/Approved` or `/Rejected`
3. AI executes only approved actions
4. All approvals/rejections logged for audit trail

**Rationale**: Human-in-the-loop prevents unauthorized or harmful actions while enabling productivity. Approval workflow provides transparency and user control over sensitive operations.

### VIII. Agent Skills Architecture (NEW - Silver Tier)

All AI functionality MUST be implemented as modular Agent Skills:

**Skill Requirements**:
- Each skill defined in `/Skills` folder as Markdown file
- Skill definition includes: name, description, inputs, outputs, permissions required
- Skills are composable and reusable across tasks
- Skills declare their external dependencies (MCP tools, APIs)
- Skills include test cases and validation criteria

**Skill Execution**:
- Skills invoked from Plan.md files only
- Skill execution logged to audit trail
- Failed skills generate error reports in `/Needs_Action`
- Skills cannot self-modify or create new skills without approval

**Rationale**: Skills architecture enables modular, testable, and auditable AI capabilities. Declarative skill definitions make system behavior transparent and maintainable.

### IX. MCP Server Boundary (NEW - Silver Tier)

All external integrations MUST go through a single MCP server:

**MCP Server Constraints**:
- ONE MCP server instance allowed
- MCP server configuration stored in `/mcp_server/config.md`
- MCP server provides tools for: email sending, Facebook Page API, file operations
- Claude MUST NOT make direct API calls (must use MCP tools)
- MCP server logs all external actions to `/mcp_server/logs/`

**MCP Server Responsibilities**:
- Authentication and credential management
- Rate limiting and error handling
- API request/response logging
- Security boundary enforcement

**Rationale**: MCP server provides a controlled boundary for external integrations. Single server constraint maintains architectural simplicity and security auditability.

## Architecture Constraints

### Bronze Tier Architecture (Preserved)

**Perception Layer**:
- Single file system watcher monitoring vault directories
- Detects new/modified files in designated folders
- No polling loops, no continuous monitoring beyond OS-level file watching
- Watcher triggers notifications but does NOT auto-process

**Action Layer**:
- File system operations only: read, write, move, delete
- Operations scoped to vault directory tree
- No shell command execution beyond Claude CLI invocation
- No process spawning or system-level operations

**Memory Layer**:
- Obsidian vault serves as persistent memory
- All context stored in Markdown files
- No external databases or caching layers
- History maintained via file versioning (git recommended)

**AI Logic Layer**:
- Claude Code CLI as the reasoning engine
- Invoked manually by user
- Processes files from designated folders
- Outputs results as new/modified files

### Silver Tier Architecture Extensions

**Perception Layer (Extended)**:
- Multiple file system watchers allowed (one per folder category)
- Scheduled Claude reasoning loop monitors folders at user-defined intervals
- Loop processes files from `/Needs_Action`, `/Approved`, and `/Plans`
- Loop respects approval workflows and does not auto-execute sensitive actions

**Action Layer (Extended)**:
- File system operations (preserved from Bronze)
- MCP server tool invocations for external actions
- Approval workflow file movements
- Skill execution and composition
- All external actions logged to audit trail

**Memory Layer (Extended)**:
- Vault-based memory (preserved from Bronze)
- Approval history in `/Approved` and `/Rejected` folders
- Skill definitions in `/Skills` folder
- MCP server logs in `/mcp_server/logs/`
- Execution history with timestamps and outcomes

**AI Logic Layer (Extended)**:
- Claude Code CLI as reasoning engine (preserved)
- Scheduled reasoning loop for autonomous processing
- Skill-based execution model
- Approval workflow integration
- MCP tool invocation for external actions

## Development Workflow

### Bronze Tier Workflow (Preserved)

1. User creates task file in `/Inbox`
2. User runs Claude CLI command to process inbox
3. Claude reads task, generates plan, writes to `/Plans`
4. User reviews plan, moves to `/Needs_Action` if approved
5. User runs Claude CLI to execute action
6. Claude performs work, moves completed task to `/Done`

### Silver Tier Workflow (Extended)

**Manual Workflow** (same as Bronze):
1. User creates task file in `/Inbox`
2. User runs Claude CLI or waits for scheduled loop
3. Claude reads task, generates plan, writes to `/Plans`
4. User reviews plan, moves to `/Needs_Action` if approved
5. Claude executes action (or requests approval if sensitive)
6. Claude moves completed task to `/Done`

**Scheduled Workflow** (new):
1. Scheduled loop checks `/Needs_Action` folder
2. For each task, Claude reads associated Plan.md
3. If action is sensitive, Claude creates approval request in `/Pending_Approval`
4. User reviews and moves to `/Approved` or `/Rejected`
5. On next loop, Claude executes approved actions via Skills
6. Claude logs execution and moves completed task to `/Done`

**Approval Workflow** (new):
1. Claude identifies sensitive action during processing
2. Claude generates approval request with context and risk assessment
3. Request written to `/Pending_Approval/[task-id]-approval.md`
4. User reviews request and moves to `/Approved` or `/Rejected`
5. Claude executes only approved actions
6. All decisions logged for audit trail

### Quality Gates

**Bronze Tier Gates** (preserved):
- All file operations MUST be atomic (write to temp, then move)
- All outputs MUST include timestamp and processing metadata
- All errors MUST be logged to dedicated error files
- No silent failures; all operations produce audit trail

**Silver Tier Additional Gates**:
- All external actions MUST go through MCP server
- All sensitive actions MUST have approval record
- All skill executions MUST be logged with inputs/outputs
- All MCP tool calls MUST be logged with request/response
- Scheduled loop MUST respect user-defined frequency limits
- No autonomous action without corresponding Plan.md file

### Testing Requirements

**Bronze Tier Testing** (preserved):
- Manual testing via file inspection
- Verify folder transitions occur correctly
- Validate output file format and content
- Ensure no files created outside vault boundaries

**Silver Tier Additional Testing**:
- Verify approval workflow prevents unauthorized actions
- Test scheduled loop respects frequency configuration
- Validate MCP server boundary (no direct API calls)
- Test skill execution and error handling
- Verify audit trail completeness
- Test approval request generation and processing

## Silver Tier Prohibited Actions

The following actions are EXPLICITLY PROHIBITED in Silver Tier:

1. **Personal Facebook Profile Automation**: Only Facebook Page posting via official Graph API is allowed. No automation of personal profiles, friend requests, personal posts, or profile modifications.

2. **Browser Automation**: No Selenium, Puppeteer, or any browser automation tools. All web interactions must use official APIs through MCP server.

3. **Web Scraping**: No HTML parsing, screen scraping, or unofficial data extraction. Use official APIs only.

4. **Direct API Calls**: Claude MUST NOT make direct HTTP requests or API calls. All external communication goes through MCP server.

5. **Autonomous Destructive Actions**: No file deletion, data modification, or system changes without approval workflow.

6. **Multiple MCP Servers**: Only ONE MCP server instance allowed. No additional external integration points.

7. **Credential Storage in Vault**: API keys, passwords, and tokens MUST be stored in MCP server configuration, NOT in vault markdown files.

8. **Self-Modification**: AI cannot modify its own skills, constitution, or core system files without approval.

9. **Unapproved Sensitive Actions**: Email sending, social media posting, and financial actions require approval workflow.

10. **WhatsApp Automation**: Reserved for Gold Tier. Not authorized in Silver Tier.

## Governance

This constitution defines the constraints for Bronze and Silver Tier operation. Any deviation from these principles requires explicit amendment via this governance process.

### Amendment Process

1. Proposed changes documented with rationale
2. Impact analysis on existing functionality
3. Version bump according to semantic versioning:
   - MAJOR: Principle removal or incompatible changes (e.g., Bronze → Silver)
   - MINOR: New principle or section added within tier
   - PATCH: Clarifications or non-semantic fixes
4. Update all dependent templates and documentation
5. Create Architecture Decision Record (ADR) for significant changes

### Compliance Verification

- All code changes MUST reference applicable principles
- PRs MUST include compliance checklist (Bronze or Silver)
- Violations MUST be justified or rejected
- Regular audits to verify adherence
- Approval workflow audit trail MUST be maintained

### Tier Progression

**Bronze → Silver** (CURRENT AMENDMENT):
- Documented success with Bronze constraints ✓
- Explicit user request for expanded capabilities ✓
- Constitutional amendment authorizing Silver features ✓
- Migration plan: Add approval folders, configure MCP server, define skills

**Silver → Gold** (FUTURE):
- Requires documented success with Silver Tier
- Explicit user request for Gold capabilities
- New constitutional amendment
- Additional features may include: WhatsApp automation, multiple MCP servers, advanced AI reasoning

**Version**: 2.0.0 | **Ratified**: 2026-02-12 | **Last Amended**: 2026-02-13
