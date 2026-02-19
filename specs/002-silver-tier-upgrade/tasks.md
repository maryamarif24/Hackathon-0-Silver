# Tasks: Silver Tier AI Employee Upgrade

**Input**: Design documents from `/specs/002-silver-tier-upgrade/`
**Prerequisites**: plan.md, spec.md, research.md, data-model.md, contracts/

**Tests**: No tests requested in specification - manual testing only

**Organization**: Tasks are grouped by user story to enable independent implementation and testing of each story.

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel (different files, no dependencies)
- **[Story]**: Which user story this task belongs to (e.g., US1, US2, US3)
- Include exact file paths in descriptions

## Path Conventions

Single Python project structure:
- `watcher/` - File system and Gmail watchers
- `Skills/` - Agent Skills implementations
- `mcp_server/` - MCP server and tools
- `scheduler/` - Reasoning loop and Task Scheduler
- `src/` - Models, services, libraries

---

## Phase 1: Setup (Shared Infrastructure)

**Purpose**: Project initialization and Python environment setup

- [x] T001 Create Python virtual environment and install dependencies (watchdog, pyyaml, python-frontmatter, requests, anthropic-mcp)
- [x] T002 Create requirements.txt with pinned versions
- [x] T003 [P] Create .gitignore for Python project (.venv, __pycache__, *.pyc, .env, mcp_server/config.md)

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: Core infrastructure that MUST be complete before ANY user story can be implemented

**⚠️ CRITICAL**: No user story work can begin until this phase is complete

### Silver Tier Folder Structure

- [ ] T004 Verify Silver Tier folder structure exists (/Pending_Approval, /Approved, /Rejected, /Skills, /mcp_server already created)

### Core Models and Utilities

- [ ] T005 [P] Create Task entity model in src/models/task.py with YAML frontmatter parsing
- [ ] T006 [P] Create Plan entity model in src/models/plan.py with YAML frontmatter parsing
- [ ] T007 [P] Create Approval entity model in src/models/approval.py with YAML frontmatter parsing
- [ ] T008 [P] Implement markdown parser utility in src/lib/markdown_parser.py
- [ ] T009 [P] Implement folder manager utility in src/lib/folder_manager.py for atomic file moves

### File Service Layer

- [ ] T010 Implement file service in src/services/file_service.py (read, write, move, validate markdown files)

### MCP Server Foundation

- [ ] T011 Create MCP server directory structure (mcp_server/tools/, mcp_server/logs/)
- [ ] T012 Create MCP server configuration template in mcp_server/config.md with placeholders for credentials
- [ ] T013 Implement MCP server initialization in mcp_server/server.py with tool registration
- [ ] T014 [P] Implement email tool in mcp_server/tools/email_tool.py (send_email function with SMTP)
- [ ] T015 [P] Implement Facebook tool in mcp_server/tools/facebook_tool.py (post_facebook_page function with Graph API)
- [ ] T016 Implement MCP client in src/services/mcp_client.py for tool invocation
- [ ] T017 Implement audit trail logging in mcp_server/server.py (JSON Lines format to logs/audit.log)

### Agent Skills Framework

- [ ] T018 Create Agent Skill base interface in Skills/__init__.py (execute, validate, requires_approval, get_metadata methods)
- [ ] T019 Implement skill loader in src/services/skill_loader.py (load_skill, list_skills, validate_skill)

### Approval Workflow System

- [ ] T020 Implement approval detection logic in src/services/file_service.py (check if plan requires approval)
- [ ] T021 Implement approval request generator in src/services/file_service.py (create approval markdown files)
- [ ] T022 Implement approval enforcement in src/services/skill_loader.py (verify approval before execution)

### Reasoning Loop Foundation

- [ ] T023 Create reasoning loop script in scheduler/reasoning_loop.py (scan folders, invoke Claude CLI)
- [ ] T024 Implement mutex/lock mechanism in scheduler/reasoning_loop.py to prevent concurrent executions

**Checkpoint**: Foundation ready - user story implementation can now begin in parallel

---

## Phase 3: User Story 1 - Automated Email Response (Priority: P1) 🎯 MVP

**Goal**: Enable email sending via approval workflow with MCP server integration

**Independent Test**: Place task file in /Inbox requesting email, verify approval workflow triggers, approve action, confirm email sent via MCP server

### Implementation for User Story 1

- [ ] T025 [P] [US1] Implement planner_skill in Skills/planner_skill.py (generate plans from tasks, detect email actions)
- [ ] T026 [P] [US1] Implement email_skill in Skills/email_skill.py (send emails via MCP, requires_approval=True)
- [ ] T027 [US1] Integrate planner_skill with reasoning loop in scheduler/reasoning_loop.py (process /Needs_Action tasks)
- [ ] T028 [US1] Integrate email_skill with approval workflow (check /Approved folder, execute via MCP)
- [ ] T029 [US1] Implement error handling for email failures in email_skill (create error reports in /Needs_Action)
- [ ] T030 [US1] Add execution logging to email_skill (write to /Done with execution log)

**Checkpoint**: At this point, User Story 1 (Email Automation) should be fully functional and testable independently

---

## Phase 4: User Story 2 - Scheduled Facebook Page Posting (Priority: P2)

**Goal**: Enable Facebook Page posting via approval workflow with personal profile protection

**Independent Test**: Create task requesting Facebook post, verify approval workflow, approve post, confirm it appears on Facebook Page

### Implementation for User Story 2

- [ ] T031 [P] [US2] Implement facebook_skill in Skills/facebook_skill.py (post to Pages via MCP, requires_approval=True)
- [ ] T032 [US2] Add personal profile detection in facebook_skill (reject personal profile posting attempts)
- [ ] T033 [US2] Integrate facebook_skill with planner_skill (detect Facebook posting actions)
- [ ] T034 [US2] Integrate facebook_skill with approval workflow (check /Approved folder, execute via MCP)
- [ ] T035 [US2] Implement error handling for Facebook failures in facebook_skill (token expiration, API errors)
- [ ] T036 [US2] Add execution logging to facebook_skill (write to /Done with execution log)

**Checkpoint**: At this point, User Stories 1 AND 2 should both work independently

---

## Phase 5: User Story 3 - Gmail Monitoring and Task Creation (Priority: P3)

**Goal**: Monitor Gmail inbox via IMAP and automatically create task files from emails

**Independent Test**: Send test email to monitored Gmail account, verify task file created in /Inbox with email details

### Implementation for User Story 3

- [ ] T037 [P] [US3] Implement Gmail IMAP connection in watcher/gmail_watcher.py (connect, authenticate, fetch emails)
- [ ] T038 [P] [US3] Implement email filtering in gmail_watcher.py (exclude spam, trash folders)
- [ ] T039 [US3] Implement email to task conversion in gmail_watcher.py (create markdown task files in /Inbox)
- [ ] T040 [US3] Add duplicate prevention in gmail_watcher.py (mark emails as seen after processing)
- [ ] T041 [US3] Implement error handling in gmail_watcher.py (IMAP failures, rate limiting with exponential backoff)
- [ ] T042 [US3] Add Gmail watcher to reasoning loop in scheduler/reasoning_loop.py (run before task processing)

**Checkpoint**: All user stories should now be independently functional

---

## Phase 6: Scheduled Processing

**Goal**: Enable autonomous scheduled execution via Windows Task Scheduler

**Purpose**: Automate the reasoning loop to run every 10 minutes

- [ ] T043 Create Windows Task Scheduler XML definition in scheduler/task_scheduler.xml (10-minute interval, retry on failure)
- [ ] T044 Document Task Scheduler setup in specs/002-silver-tier-upgrade/quickstart.md (schtasks command)
- [ ] T045 Test scheduled execution manually (run reasoning_loop.py, verify all components work)
- [ ] T046 Import task to Windows Task Scheduler (schtasks /create command)
- [ ] T047 Verify scheduled task runs every 10 minutes (check Task Scheduler history)

---

## Phase 7: Integration Testing & Validation

**Purpose**: End-to-end testing and constitutional compliance validation

### Manual Integration Tests

- [ ] T048 Test email sending end-to-end (create task → approval → execution → Done)
- [ ] T049 Test Facebook posting end-to-end (create task → approval → execution → Done)
- [ ] T050 Test Gmail monitoring end-to-end (send email → task created → processed)
- [ ] T051 Test approval workflow enforcement (verify no external actions without approval)
- [ ] T052 Test MCP server unavailability handling (stop server, verify graceful degradation)
- [ ] T053 Test error reporting (trigger failures, verify error reports in /Needs_Action)
- [ ] T054 Test concurrent execution prevention (trigger loop twice, verify mutex works)

### Constitutional Compliance Validation

- [ ] T055 Verify no direct API calls from Claude (all external actions via MCP server)
- [ ] T056 Verify all external actions require approval (check email_skill and facebook_skill)
- [ ] T057 Verify personal Facebook profile automation blocked (test facebook_skill rejection)
- [ ] T058 Verify audit trail completeness (check mcp_server/logs/audit.log)
- [ ] T059 Verify vault boundary enforcement (all operations within vault directory)

---

## Phase 8: Polish & Cross-Cutting Concerns

**Purpose**: Documentation, cleanup, and final improvements

- [ ] T060 [P] Update quickstart.md with complete setup instructions (Gmail, Facebook, MCP server)
- [ ] T061 [P] Create troubleshooting guide in quickstart.md (common errors and solutions)
- [ ] T062 [P] Document security checklist in quickstart.md (credential storage, token management)
- [ ] T063 Add logging improvements across all components (consistent log format, log levels)
- [ ] T064 Code cleanup and refactoring (remove debug code, improve error messages)
- [ ] T065 Create rollback procedure in quickstart.md (how to revert to Bronze Tier)

---

## Dependencies & Execution Order

### Phase Dependencies

- **Setup (Phase 1)**: No dependencies - can start immediately
- **Foundational (Phase 2)**: Depends on Setup completion - BLOCKS all user stories
- **User Stories (Phase 3-5)**: All depend on Foundational phase completion
  - User stories can then proceed in parallel (if staffed)
  - Or sequentially in priority order (P1 → P2 → P3)
- **Scheduled Processing (Phase 6)**: Depends on at least US1 (Email) being complete
- **Integration Testing (Phase 7)**: Depends on all desired user stories being complete
- **Polish (Phase 8)**: Depends on integration testing completion

### User Story Dependencies

- **User Story 1 (P1 - Email)**: Can start after Foundational (Phase 2) - No dependencies on other stories
- **User Story 2 (P2 - Facebook)**: Can start after Foundational (Phase 2) - No dependencies on other stories
- **User Story 3 (P3 - Gmail)**: Can start after Foundational (Phase 2) - No dependencies on other stories

### Within Each User Story

- Foundational tasks (T004-T024) must complete before any user story tasks
- Within US1: planner_skill and email_skill can be developed in parallel (T025, T026)
- Within US2: facebook_skill can be developed independently (T031)
- Within US3: Gmail watcher components can be developed in parallel (T037, T038)

### Parallel Opportunities

- **Setup Phase**: All tasks can run in parallel (T001-T003)
- **Foundational Phase**:
  - Models (T005-T007) can run in parallel
  - Utilities (T008-T009) can run in parallel
  - MCP tools (T014-T015) can run in parallel after T013
- **User Story 1**: planner_skill (T025) and email_skill (T026) can run in parallel
- **User Story 2**: facebook_skill (T031) and personal profile detection (T032) can run in parallel
- **User Story 3**: IMAP connection (T037) and email filtering (T038) can run in parallel
- **Polish Phase**: Documentation tasks (T060-T062) can run in parallel

---

## Parallel Example: User Story 1 (Email Automation)

```bash
# Launch planner_skill and email_skill development together:
Task T025: "Implement planner_skill in Skills/planner_skill.py"
Task T026: "Implement email_skill in Skills/email_skill.py"

# Both can be developed independently since they work on different files
# Once both complete, proceed with integration tasks (T027-T030)
```

---

## Implementation Strategy

### MVP First (User Story 1 Only)

1. Complete Phase 1: Setup (T001-T003)
2. Complete Phase 2: Foundational (T004-T024) - CRITICAL
3. Complete Phase 3: User Story 1 - Email Automation (T025-T030)
4. **STOP and VALIDATE**: Test email workflow end-to-end
5. Complete Phase 6: Scheduled Processing (T043-T047)
6. Deploy and monitor

**MVP Deliverable**: Email automation with approval workflow, scheduled processing

### Incremental Delivery

1. Complete Setup + Foundational → Foundation ready
2. Add User Story 1 (Email) → Test independently → Deploy/Demo (MVP!)
3. Add User Story 2 (Facebook) → Test independently → Deploy/Demo
4. Add User Story 3 (Gmail) → Test independently → Deploy/Demo
5. Each story adds value without breaking previous stories

### Parallel Team Strategy

With multiple developers:

1. Team completes Setup + Foundational together (T001-T024)
2. Once Foundational is done:
   - Developer A: User Story 1 (Email) - T025-T030
   - Developer B: User Story 2 (Facebook) - T031-T036
   - Developer C: User Story 3 (Gmail) - T037-T042
3. Stories complete and integrate independently
4. Team completes Scheduled Processing together (T043-T047)
5. Team completes Integration Testing together (T048-T059)

---

## Notes

- [P] tasks = different files, no dependencies
- [Story] label maps task to specific user story for traceability
- Each user story should be independently completable and testable
- Foundational phase (T004-T024) is CRITICAL - blocks all user stories
- Commit after each task or logical group
- Stop at any checkpoint to validate story independently
- Avoid: vague tasks, same file conflicts, cross-story dependencies that break independence
- All external actions MUST go through MCP server (constitutional requirement)
- All sensitive actions MUST use approval workflow (constitutional requirement)
- Personal Facebook profile automation MUST be blocked (constitutional requirement)

---

## Task Count Summary

- **Total Tasks**: 65
- **Setup Phase**: 3 tasks
- **Foundational Phase**: 21 tasks (BLOCKING)
- **User Story 1 (Email - P1)**: 6 tasks
- **User Story 2 (Facebook - P2)**: 6 tasks
- **User Story 3 (Gmail - P3)**: 6 tasks
- **Scheduled Processing**: 5 tasks
- **Integration Testing**: 12 tasks
- **Polish**: 6 tasks

**Parallel Opportunities**: 15 tasks marked [P] can run in parallel within their phases

**MVP Scope**: Phases 1-3 + Phase 6 = 35 tasks for email automation with scheduled processing
