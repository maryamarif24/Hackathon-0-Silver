# Implementation Plan: [FEATURE]

**Branch**: `[###-feature-name]` | **Date**: [DATE] | **Spec**: [link]
**Input**: Feature specification from `/specs/[###-feature-name]/spec.md`

**Note**: This template is filled in by the `/sp.plan` command. See `.specify/templates/commands/plan.md` for the execution workflow.

## Summary

[Extract from feature spec: primary requirement + technical approach from research]

## Technical Context

<!--
  ACTION REQUIRED: Replace the content in this section with the technical details
  for the project. The structure here is presented in advisory capacity to guide
  the iteration process.
-->

**Language/Version**: [e.g., Python 3.11, Node.js 20, or NEEDS CLARIFICATION]
**Primary Dependencies**: [e.g., file system watchers, markdown parsers, or NEEDS CLARIFICATION]
**Storage**: Markdown files in Obsidian vault (Bronze Tier: local file system only)
**Testing**: Manual file inspection and folder transition validation
**Target Platform**: Local Windows/macOS/Linux with Obsidian vault
**Project Type**: Local file-based automation (Bronze Tier)
**Performance Goals**: [e.g., process task file in <5s, or NEEDS CLARIFICATION]
**Constraints**: No external APIs, no network calls, vault-only operations, manual triggers only
**Scale/Scope**: [e.g., 100 tasks/day, 1000 files in vault, or NEEDS CLARIFICATION]

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

**Tier Selection**: [Bronze | Silver | Gold]

**Bronze Tier Compliance** (if Bronze selected):
- [ ] All operations confined to Obsidian vault directory
- [ ] No external API calls or network operations
- [ ] No autonomous background processes
- [ ] State transitions via folder movement only (/Inbox → /Needs_Action → /Plans → /Done)
- [ ] All data stored as Markdown files
- [ ] Manual trigger model enforced (no auto-processing)

**Silver Tier Compliance** (if Silver selected):
- [ ] All operations confined to Obsidian vault directory
- [ ] External integrations ONLY through single MCP server
- [ ] Scheduled processing allowed with user-defined frequency
- [ ] Approval workflow implemented for sensitive actions
- [ ] State transitions include approval folders (/Pending_Approval → /Approved | /Rejected)
- [ ] All AI functionality implemented as Agent Skills
- [ ] All data stored as Markdown files
- [ ] No direct API calls from Claude (must use MCP tools)
- [ ] No personal Facebook profile automation
- [ ] No browser automation or web scraping

[Additional gates determined based on constitution file]

## Project Structure

### Documentation (this feature)

```text
specs/[###-feature]/
├── plan.md              # This file (/sp.plan command output)
├── research.md          # Phase 0 output (/sp.plan command)
├── data-model.md        # Phase 1 output (/sp.plan command)
├── quickstart.md        # Phase 1 output (/sp.plan command)
├── contracts/           # Phase 1 output (/sp.plan command)
└── tasks.md             # Phase 2 output (/sp.tasks command - NOT created by /sp.plan)
```

### Source Code (repository root)
<!--
  ACTION REQUIRED: Replace the placeholder tree below with the concrete layout
  for this feature. Delete unused options and expand the chosen structure with
  real paths (e.g., apps/admin, packages/something). The delivered plan must
  not include Option labels.
-->

```text
# [REMOVE IF UNUSED] Option 1: Single project (DEFAULT)
src/
├── models/
├── services/
├── cli/
└── lib/

tests/
├── contract/
├── integration/
└── unit/

# [REMOVE IF UNUSED] Option 2: Web application (when "frontend" + "backend" detected)
backend/
├── src/
│   ├── models/
│   ├── services/
│   └── api/
└── tests/

frontend/
├── src/
│   ├── components/
│   ├── pages/
│   └── services/
└── tests/

# [REMOVE IF UNUSED] Option 3: Mobile + API (when "iOS/Android" detected)
api/
└── [same as backend above]

ios/ or android/
└── [platform-specific structure: feature modules, UI flows, platform tests]
```

**Structure Decision**: [Document the selected structure and reference the real
directories captured above]

## Complexity Tracking

> **Fill ONLY if Constitution Check has violations that must be justified**

| Violation | Why Needed | Simpler Alternative Rejected Because |
|-----------|------------|-------------------------------------|
| [e.g., 4th project] | [current need] | [why 3 projects insufficient] |
| [e.g., Repository pattern] | [specific problem] | [why direct DB access insufficient] |
