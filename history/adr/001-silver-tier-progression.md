# ADR-001: Silver Tier Progression for Personal AI Employee

**Status**: Accepted
**Date**: 2026-02-13
**Deciders**: User (maryamarif24), Claude Sonnet 4.5
**Constitutional Reference**: Constitution v2.0.0, Amendment Process Section

## Context

The Personal AI Employee system was initially implemented as Bronze Tier with strict constraints:
- Manual trigger model only (no autonomous processing)
- Zero external integrations
- Local file system operations only
- No email, social media, or external API capabilities

After successful Bronze Tier implementation, the user requested expanded capabilities to enable practical productivity features while maintaining security and user control.

## Decision

We will progress to **Silver Tier** by amending the constitution (v1.0.0 → v2.0.0) to authorize:

### Authorized Capabilities
1. **Scheduled Processing**: Claude reasoning loop with user-defined frequency
2. **External Integrations**: Single MCP server for controlled external access
3. **Email Sending**: Via MCP server only
4. **Facebook Page Posting**: Via official Meta Graph API through MCP server
5. **Agent Skills Architecture**: Modular, declarative AI capabilities
6. **Approval Workflows**: Human-in-the-loop for sensitive actions

### Preserved Constraints
1. **Local-First Architecture**: Vault remains primary data store
2. **File System Interface**: State represented by file location
3. **Markdown Protocol**: All data in human-readable format
4. **Single MCP Server**: No multiple integration points
5. **No Personal Facebook Automation**: Only Pages via official API
6. **No Browser Automation**: No Selenium, Puppeteer, or scraping
7. **Plan.md-Driven Actions**: All autonomous actions pre-authorized

### New Folder Structure
- `/Pending_Approval` → Actions awaiting human approval
- `/Approved` → Approved actions ready for execution
- `/Rejected` → Rejected actions (audit trail)
- `/Skills` → Agent skill definitions
- `/mcp_server` → MCP configuration and logs

## Alternatives Considered

### Alternative 1: Stay Bronze Tier
**Pros**:
- Maximum simplicity and security
- No external dependencies
- Zero risk of unauthorized actions

**Cons**:
- Limited practical utility (no email, no social media)
- Requires constant manual intervention
- Cannot leverage AI for routine tasks

**Rejected Because**: User explicitly requested productivity features that require external integrations.

### Alternative 2: Skip to Gold Tier
**Pros**:
- Maximum capabilities immediately
- No need for incremental progression

**Cons**:
- Too much complexity at once
- Higher security risk without Silver Tier validation
- Violates incremental validation principle
- WhatsApp automation not yet needed

**Rejected Because**: Constitution requires documented success at each tier before progression. Silver Tier provides sufficient capabilities for current needs.

### Alternative 3: Multiple MCP Servers
**Pros**:
- Separation of concerns (one server per integration type)
- Easier to disable specific integrations

**Cons**:
- Increased architectural complexity
- Multiple security boundaries to audit
- Harder to maintain and debug

**Rejected Because**: Single MCP server maintains simplicity while providing all needed capabilities. Can be reconsidered for Gold Tier if needed.

### Alternative 4: No Approval Workflow
**Pros**:
- Faster execution (no human intervention)
- Simpler implementation

**Cons**:
- Risk of unauthorized email sending
- Risk of unintended social media posts
- No audit trail for sensitive actions
- Violates user control principle

**Rejected Because**: Approval workflow is essential for maintaining user control over sensitive actions. The productivity gain from automation is not worth the risk of unauthorized actions.

## Consequences

### Positive
1. **Productivity**: AI can handle routine tasks (email, social media) autonomously
2. **User Control**: Approval workflow ensures human oversight for sensitive actions
3. **Auditability**: All external actions logged via MCP server
4. **Modularity**: Skills architecture enables reusable, testable AI capabilities
5. **Incremental Validation**: Silver Tier validates architecture before Gold Tier
6. **Security Boundary**: Single MCP server provides controlled external access

### Negative
1. **Increased Complexity**: More folders, approval workflows, MCP server management
2. **New Failure Modes**: MCP server downtime, approval workflow bottlenecks
3. **Configuration Overhead**: User must configure MCP server, define skills
4. **Testing Burden**: Must validate approval workflows, scheduled loops, MCP boundary
5. **Credential Management**: API keys and tokens must be securely stored in MCP config

### Risks and Mitigations

| Risk | Impact | Mitigation |
|------|--------|-----------|
| Unauthorized email sending | High | Approval workflow mandatory for all emails |
| Facebook API rate limits | Medium | MCP server implements rate limiting |
| MCP server compromise | High | Credentials stored in MCP config only, not vault |
| Runaway scheduled loops | Medium | User-defined frequency, Plan.md-driven actions only |
| Skill execution errors | Low | Error logging, failed skills generate reports |
| Approval workflow bypass | High | Constitutional prohibition, code review enforcement |

## Implementation Plan

### Phase 1: Infrastructure (Foundational)
1. Create new folder structure (/Pending_Approval, /Approved, /Rejected, /Skills, /mcp_server)
2. Implement approval workflow logic (generate requests, process approvals/rejections)
3. Setup MCP server configuration framework
4. Implement audit trail logging

### Phase 2: MCP Integration
1. Configure MCP server with email and Facebook Pages tools
2. Implement MCP tool invocation layer
3. Setup credential management in MCP config
4. Test MCP boundary (verify no direct API calls)

### Phase 3: Scheduled Processing
1. Implement scheduled Claude reasoning loop
2. Add user-configurable frequency settings
3. Integrate loop with approval workflow
4. Test loop respects Plan.md-driven actions constraint

### Phase 4: Agent Skills
1. Create Agent Skills framework
2. Define initial skills (email sending, Facebook posting)
3. Implement skill loader and executor
4. Create skill templates and documentation

### Phase 5: Validation
1. Test approval workflow prevents unauthorized actions
2. Validate MCP server boundary enforcement
3. Verify scheduled loop behavior
4. Audit trail completeness check
5. Security review of credential management

## Compliance

This decision complies with:
- **Constitution v2.0.0**: All Silver Tier authorizations and prohibitions
- **Amendment Process**: Impact analysis, version bump, template updates, ADR creation
- **Governance**: Explicit user request, documented rationale, migration plan

## Success Criteria

Silver Tier will be considered successful when:
1. Scheduled loop processes tasks without manual intervention
2. Approval workflow successfully prevents unauthorized actions
3. Email sending works via MCP server
4. Facebook Page posting works via MCP server
5. All external actions logged to audit trail
6. No direct API calls from Claude (MCP boundary enforced)
7. User can configure loop frequency and disable processing
8. Skills are modular, reusable, and testable

## Rollback Plan

If Silver Tier proves problematic:
1. Disable scheduled loop (revert to manual triggers)
2. Disable MCP server (revert to Bronze Tier capabilities)
3. Revert constitution to v1.0.0
4. Remove Silver Tier folders (preserve data in archive)
5. Document lessons learned for future tier progression

## References

- Constitution v2.0.0: `.specify/memory/constitution.md`
- PHR-002: `history/prompts/constitution/002-silver-tier-constitutional-amendment.constitution.prompt.md`
- Bronze Tier Implementation: Branch `001-bronze-ai-employee`
- Template Updates: `.specify/templates/plan-template.md`, `spec-template.md`, `tasks-template.md`

## Notes

This ADR represents a significant architectural evolution from Bronze to Silver Tier. The decision prioritizes user control (approval workflows) and security (MCP boundary) while enabling practical productivity features. Future progression to Gold Tier will require documented success with Silver Tier capabilities and explicit user request for additional features (e.g., WhatsApp automation, multiple MCP servers).
