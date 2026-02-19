# Research: Silver Tier AI Employee Upgrade

**Feature**: 002-silver-tier-upgrade
**Date**: 2026-02-13
**Phase**: Phase 0 - Research & Technology Decisions

## Research Questions

This document consolidates research findings for technology decisions required to implement the Silver Tier AI Employee upgrade.

---

## Question 1: MCP Server Implementation

**Question**: Which MCP SDK/framework should we use for Python?

**Research Conducted**:
- Evaluated official Anthropic MCP Python SDK
- Reviewed custom HTTP server approach
- Considered FastAPI-based implementation

**Decision**: Official MCP Python SDK (anthropic/mcp-python)

**Rationale**:
- Official SDK ensures compatibility with Claude
- Provides standard tool definition patterns
- Includes built-in server lifecycle management
- Well-documented and maintained by Anthropic
- Reduces implementation complexity

**Alternatives Considered**:
- **Custom HTTP server**: More control but requires reimplementing MCP protocol, higher maintenance burden
- **FastAPI-based**: Good for REST APIs but MCP SDK is purpose-built for this use case

**Implementation Notes**:
- Install via: `pip install anthropic-mcp`
- Server runs on localhost:3000
- Tools registered via `server.register_tool()`

---

## Question 2: Gmail IMAP Best Practices

**Question**: How should we handle Gmail IMAP authentication, rate limiting, and connection management?

**Research Conducted**:
- Reviewed Gmail IMAP documentation
- Studied rate limiting policies
- Evaluated authentication methods

**Decision**: Built-in `imaplib` with app-specific passwords

**Rationale**:
- Standard library, no external dependencies
- Sufficient for basic IMAP operations
- App-specific passwords more secure than account password
- Well-tested and stable

**Best Practices Identified**:
1. **Authentication**: Use app-specific password (not account password)
2. **Rate Limiting**: Implement exponential backoff (start at 1s, max 60s)
3. **Connection Management**: Close connections properly to avoid quota issues
4. **Duplicate Prevention**: Mark emails as "seen" after processing
5. **Filtering**: Exclude spam and trash folders
6. **Error Handling**: Log IMAP errors, continue processing other tasks

**Alternatives Considered**:
- **imapclient**: Higher-level API but adds dependency
- **Gmail API**: Requires OAuth2 complexity, IMAP simpler for read-only monitoring

**Implementation Notes**:
```python
import imaplib
mail = imaplib.IMAP4_SSL('imap.gmail.com', 993)
mail.login(username, app_password)
mail.select('inbox')
# Process emails
mail.logout()
```

---

## Question 3: Facebook Graph API Integration

**Question**: Which Facebook Graph API version and endpoints should we use for Page posting?

**Research Conducted**:
- Reviewed Facebook Graph API documentation
- Evaluated API versions and deprecation timeline
- Studied Page Access Token requirements

**Decision**: Graph API v19.0 with `/me/feed` endpoint

**Rationale**:
- v19.0 is latest stable version (as of Feb 2026)
- `/me/feed` endpoint supports Page posting
- Page Access Token provides secure Page-only access
- Long-lived tokens (60 days) reduce maintenance

**Best Practices Identified**:
1. **Token Management**: Use long-lived Page Access Tokens
2. **Permissions**: Require `pages_manage_posts` permission
3. **Validation**: Validate token before posting
4. **Error Handling**: Handle rate limits, expired tokens gracefully
5. **Audit Trail**: Log all API requests
6. **Personal Profile Protection**: Reject any personal profile posting attempts

**Alternatives Considered**:
- **Older API versions**: Less secure, deprecated features
- **Third-party SDKs**: Adds dependencies, direct requests API is simple enough

**Implementation Notes**:
```python
import requests
url = f"https://graph.facebook.com/v19.0/{page_id}/feed"
params = {
    "message": message,
    "access_token": page_access_token
}
response = requests.post(url, params=params)
```

---

## Question 4: Windows Task Scheduler Configuration

**Question**: How should we configure reliable 10-minute scheduled tasks on Windows?

**Research Conducted**:
- Reviewed Windows Task Scheduler documentation
- Studied reliability best practices
- Evaluated alternative scheduling approaches

**Decision**: Windows Task Scheduler with XML task definition

**Rationale**:
- Native Windows solution, no additional services
- Reliable and well-tested
- Supports retry on failure
- Can run whether user is logged on or not
- XML definition allows version control

**Configuration Best Practices**:
1. **Trigger**: Repeat every 10 minutes (PT10M interval)
2. **Execution**: "Run whether user is logged on or not"
3. **Power**: "Start the task only if the computer is on AC power" = false
4. **Retry**: 3 attempts, 1-minute intervals
5. **Timeout**: 5 minutes (PT5M)
6. **Concurrency**: IgnoreNew (prevent overlapping executions)

**Alternatives Considered**:
- **Python `schedule` library**: Requires always-running process, less reliable
- **Cron (WSL)**: Adds WSL dependency, Task Scheduler is native

**Implementation Notes**:
```bash
schtasks /create /tn "AI_Employee_Silver_Loop" /xml scheduler\task_scheduler.xml
```

---

## Question 5: Agent Skills Architecture

**Question**: How should we implement a modular, testable skill system?

**Research Conducted**:
- Evaluated plugin architectures
- Reviewed Python module patterns
- Studied testability requirements

**Decision**: Python modules with standard interface

**Rationale**:
- Simplest implementation for 3 skills
- Easy to test and extend
- Follows Python conventions
- No over-engineering
- Clear interface contract

**Interface Design**:
```python
class AgentSkill:
    @staticmethod
    def execute(task: Task, plan: Plan) -> ExecutionLog
    @staticmethod
    def validate(task: Task) -> bool
    @staticmethod
    def requires_approval() -> bool
    @staticmethod
    def get_metadata() -> Dict[str, Any]
```

**Alternatives Considered**:
- **Plugin system**: Over-engineered for fixed set of 3 skills
- **Class-based inheritance**: Modules are simpler and more Pythonic

**Implementation Notes**:
- Skills stored in `/Skills` directory
- Each skill is a Python module (e.g., `email_skill.py`)
- SkillLoader dynamically imports and validates skills

---

## Question 6: Approval Workflow Detection

**Question**: How should we detect which actions require human approval?

**Research Conducted**:
- Evaluated pattern matching approaches
- Considered LLM-based detection
- Studied skill-level metadata

**Decision**: Skill-level `requires_approval()` method

**Rationale**:
- Each skill knows if it needs approval
- Centralized in skill definition
- Simple and deterministic
- Easy to test and maintain

**Detection Logic**:
```python
# In planner_skill
for step in plan.steps:
    skill = SkillLoader.load_skill(step['skill'])
    if skill.requires_approval():
        plan.requires_approval = True
        break
```

**Alternatives Considered**:
- **Regex pattern matching**: Brittle, hard to maintain
- **LLM-based detection**: Adds latency and complexity, non-deterministic

**Implementation Notes**:
- All external actions (email, Facebook) require approval
- Planning and read-only operations don't require approval
- Approval requirement is explicit in skill metadata

---

## Technology Stack Summary

| Component | Technology | Version | Rationale |
|-----------|-----------|---------|-----------|
| Language | Python | 3.11+ | Modern features, type hints, async support |
| MCP Server | anthropic-mcp | 0.1.0 | Official SDK, Claude compatibility |
| File Watching | watchdog | 4.0.0 | Cross-platform, reliable |
| YAML Parsing | pyyaml | 6.0.1 | Standard library for YAML |
| Markdown | python-frontmatter | 1.1.0 | YAML frontmatter support |
| HTTP Requests | requests | 2.31.0 | Simple, well-tested |
| Gmail IMAP | imaplib | built-in | Standard library, no dependencies |
| Email Sending | smtplib | built-in | Standard library, no dependencies |
| Task Scheduling | Windows Task Scheduler | built-in | Native, reliable |

---

## Security Considerations

### Credential Storage
- All credentials stored in `mcp_server/config.md`
- Environment variables recommended for production
- Never commit credentials to version control
- Use `.gitignore` for `.env` files

### Token Management
- Gmail: App-specific passwords (16 characters)
- Facebook: Long-lived Page Access Tokens (60-day expiration)
- Rotate tokens regularly
- Monitor for unauthorized access

### Network Security
- MCP server runs on localhost only (no external access)
- TLS/SSL for SMTP and IMAP connections
- HTTPS for Facebook Graph API
- Validate all external inputs

### Audit Trail
- Log all external actions to `mcp_server/logs/audit.log`
- JSON Lines format for easy parsing
- Include timestamps, user, parameters, outcomes
- Tamper-evident (append-only)

---

## Performance Considerations

### Scheduled Loop
- Target: Complete in <5 minutes for 10-20 tasks
- Timeout: 5 minutes (Task Scheduler setting)
- Concurrency: Prevent overlapping executions

### Gmail IMAP
- Connection time: <10 seconds
- Fetch limit: 50 emails per check
- Rate limiting: Exponential backoff on errors

### MCP Tools
- Email sending: <5 seconds per email
- Facebook posting: <5 seconds per post
- Rate limits: 100 emails/hour, 50 posts/hour

### File Operations
- Atomic file moves (no partial states)
- Markdown parsing: <100ms per file
- YAML frontmatter: <50ms per file

---

## Risk Mitigation

### MCP Server Unavailability
- **Risk**: External actions fail
- **Mitigation**: Graceful degradation, retry mechanism, monitoring logs

### Gmail Rate Limiting
- **Risk**: Email monitoring stops
- **Mitigation**: Exponential backoff, continue processing other tasks

### Facebook Token Expiration
- **Risk**: Posting fails
- **Mitigation**: Long-lived tokens, validation before posting, user alerts

### Approval Workflow Bypass
- **Risk**: Unauthorized actions
- **Mitigation**: Skills enforce approval, audit trail, compliance tests

### Task Scheduler Failure
- **Risk**: Loop doesn't run
- **Mitigation**: Retry on failure, execution logs, manual fallback

---

## Testing Strategy

### Unit Testing
- Test each skill in isolation
- Mock MCP server responses
- Validate input/output contracts
- Test error handling

### Integration Testing
- End-to-end approval workflow
- MCP server integration
- Gmail IMAP connection
- Facebook Graph API calls

### Manual Testing
- Create test tasks
- Verify approval requests
- Test email sending
- Test Facebook posting
- Verify audit trail

### Constitutional Compliance Testing
- No direct API calls from Claude
- All external actions require approval
- Personal Facebook automation blocked
- Audit trail completeness

---

## Dependencies

### Python Packages
```
watchdog==4.0.0
pyyaml==6.0.1
python-frontmatter==1.1.0
requests==2.31.0
anthropic-mcp==0.1.0
```

### System Requirements
- Windows 10/11
- Python 3.11+
- Network connectivity
- Obsidian vault

### External Services
- Gmail (IMAP enabled)
- Facebook Page (Admin access)
- SMTP server (Gmail)

---

## Conclusion

All research questions have been answered with concrete technology decisions. The chosen stack prioritizes:
- **Simplicity**: Standard libraries where possible
- **Reliability**: Well-tested, mature technologies
- **Security**: Credential isolation, audit trails
- **Maintainability**: Clear interfaces, modular design
- **Constitutional Compliance**: All decisions align with Silver Tier constraints

Ready to proceed with implementation (Phase 2).
