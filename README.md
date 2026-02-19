# Silver Tier AI Employee

A personal AI assistant that automates business tasks through email and Facebook Page posting with human-in-the-loop approval.

## Overview

Silver Tier AI Employee is an autonomous task management system that:
- Monitors task folders for work to be done
- Generates execution plans using AI reasoning
- Requires human approval for sensitive external actions
- Executes approved plans via secure MCP server
- Maintains complete audit trail of all actions

**Key Features**:
- ✅ Email automation via SMTP
- ✅ Facebook Page posting via Graph API
- ✅ Human approval workflow for all external actions
- ✅ Scheduled reasoning loop (10-minute intervals)
- ✅ File-based task management
- ✅ Agent Skills architecture
- ✅ Complete audit logging
- ✅ Local-first (no cloud required)

## Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                     Silver Tier AI Employee                  │
├─────────────────────────────────────────────────────────────┤
│                                                               │
│  ┌──────────────┐      ┌──────────────┐                     │
│  │   Watchers   │      │ Reasoning    │                     │
│  │              │      │ Loop         │                     │
│  │ • Inbox      │─────▶│              │                     │
│  │ • Gmail      │      │ • Scan tasks │                     │
│  └──────────────┘      │ • Generate   │                     │
│                        │   plans      │                     │
│                        └──────┬───────┘                     │
│                               │                              │
│                               ▼                              │
│                        ┌──────────────┐                     │
│                        │  Approval    │                     │
│                        │  Workflow    │                     │
│                        │              │                     │
│                        │ • Pending    │◀────Human           │
│                        │ • Approved   │     Review          │
│                        │ • Rejected   │                     │
│                        └──────┬───────┘                     │
│                               │                              │
│                               ▼                              │
│                        ┌──────────────┐                     │
│                        │ Agent Skills │                     │
│                        │              │                     │
│                        │ • Planner    │                     │
│                        │ • Email      │                     │
│                        │ • Facebook   │                     │
│                        └──────┬───────┘                     │
│                               │                              │
│                               ▼                              │
│                        ┌──────────────┐                     │
│                        │  MCP Server  │                     │
│                        │              │                     │
│                        │ • SMTP       │                     │
│                        │ • Graph API  │                     │
│                        └──────────────┘                     │
│                                                               │
└─────────────────────────────────────────────────────────────┘
```

## Quick Start

### Prerequisites

- Python 3.11 or higher
- `uv` package manager
- Gmail account with app-specific password
- Facebook Page with access token (optional)
- Windows (for Task Scheduler integration)

### Installation

1. **Clone the repository**:
```bash
git clone <repository-url>
cd AI_Employee_Vault
```

2. **Install dependencies**:
```bash
uv pip install -r requirements.txt
```

3. **Configure MCP server**:
```bash
# Edit mcp_server/config.md with your credentials
# See Configuration section below
```

4. **Verify installation**:
```bash
python -m src.cli.silver_loop status
```

### Configuration

#### Email (SMTP)

Edit `mcp_server/config.md`:

```yaml
smtp:
  host: smtp.gmail.com
  port: 587
  use_tls: true
  username: your-email@gmail.com
  password: YOUR_GMAIL_APP_PASSWORD
  from_address: your-email@gmail.com
  rate_limit: 100
```

**Get Gmail App Password**:
1. Go to Google Account → Security → 2-Step Verification
2. Generate app-specific password
3. Use this password in config (not your regular password)

#### Facebook Page (Optional)

Edit `mcp_server/config.md`:

```yaml
facebook:
  api_version: v19.0
  page_id: YOUR_FACEBOOK_PAGE_ID
  page_access_token: YOUR_PAGE_ACCESS_TOKEN
  rate_limit: 50
```

**Get Page Access Token**:
1. Go to Facebook Developers → Graph API Explorer
2. Select your Page
3. Request `pages_manage_posts` permission
4. Generate long-lived token (60 days)

### Running the System

#### Manual Execution

Run reasoning loop once:
```bash
python -m src.cli.silver_loop run --verbose
```

Run continuously (10-minute interval):
```bash
python -m src.cli.silver_loop continuous
```

Check status:
```bash
python -m src.cli.silver_loop status
```

#### Scheduled Execution (Windows Task Scheduler)

1. Open Task Scheduler
2. Create Basic Task
3. Set trigger: Every 10 minutes
4. Set action: Run program
   - Program: `python`
   - Arguments: `-m src.cli.silver_loop run`
   - Start in: `D:\path\to\AI_Employee_Vault`
5. Save and enable

## Usage

### Creating Tasks

1. **Create task file** in `Inbox/` folder:

```markdown
---
id: task-001
title: Send project update email
created: 2024-01-15T10:00:00
priority: medium
source: manual
status: pending
tags:
  - email
---

# Task Description

---
to: team@example.com
subject: Project Update
---

Here's the weekly project update...
```

2. **Move to Needs_Action**:
```bash
# Manually move file or let inbox watcher do it
mv Inbox/task-001.md Needs_Action/
```

3. **Reasoning loop processes**:
   - Scans Needs_Action
   - Generates plan
   - Creates approval request (if needed)

4. **Human approval**:
   - Review request in `Pending_Approval/`
   - Move to `Approved/` or `Rejected/`

5. **Execution**:
   - Reasoning loop executes approved plans
   - Task moves to `Done/`

### Folder Structure

```
AI_Employee_Vault/
├── Inbox/              # New tasks (manual or from watchers)
├── Needs_Action/       # Tasks ready for processing
├── Processing/         # Tasks currently being processed
├── Plans/              # Generated execution plans
├── Pending_Approval/   # Awaiting human approval
├── Approved/           # Approved for execution
├── Rejected/           # Rejected by human
├── Done/               # Completed tasks
├── Skills/             # Agent Skills (AI capabilities)
├── mcp_server/         # MCP server for external integrations
├── src/                # Source code
├── tests/              # Test scripts
├── docs/               # Documentation
└── logs/               # Audit logs and system logs
```

## Workflows

### Email Workflow

See [docs/email_workflow.md](docs/email_workflow.md) for complete documentation.

**Quick Example**:
```markdown
---
to: recipient@example.com
subject: Hello
---
Email body here...
```

### Facebook Workflow

See [docs/facebook_workflow.md](docs/facebook_workflow.md) for complete documentation.

**Quick Example**:
```markdown
---
message: Post content here...
link: https://example.com
---
```

## Security

### Approval Enforcement

- **All external actions require human approval**
- Approval middleware blocks unauthorized execution
- Folder-based approval workflow
- Complete audit trail

### Credential Security

- Credentials stored in `mcp_server/config.md`
- Config file in `.gitignore` (never committed)
- Use environment variables for production
- Rotate tokens every 60 days

### Audit Logging

All actions logged to `logs/audit.jsonl`:
- Task creation and transitions
- Plan generation
- Approval decisions
- External actions (email, Facebook)
- Errors and failures

## Testing

### Email Workflow Test

```bash
python tests/test_email_workflow.py
```

### Facebook Workflow Test

```bash
python tests/test_facebook_workflow.py
```

### Manual Testing

1. Create test task in `Inbox/test_email.md`
2. Run: `python -m src.cli.silver_loop run --verbose`
3. Review approval in `Pending_Approval/`
4. Move to `Approved/`
5. Run reasoning loop again
6. Verify in `Done/` and check logs

## Development

### Project Structure

```
src/
├── cli/                # Command-line interfaces
├── lib/                # Utility libraries
├── models/             # Data models (Task, Plan, Approval)
├── services/           # Business logic services
└── skills/             # Agent Skills framework

Skills/                 # Agent Skills implementations
├── planner_skill.py    # Plan generation
├── email_skill.py      # Email sending
└── facebook_skill.py   # Facebook posting

mcp_server/            # MCP server
├── server.py          # Server initialization
└── tools/             # MCP tools
    ├── email_tool.py
    └── facebook_tool.py
```

### Adding New Skills

1. Create skill file in `Skills/` directory
2. Inherit from `BaseSkill`
3. Implement required methods:
   - `get_metadata()`
   - `execute()`
4. Skill automatically loaded by skill loader

Example:
```python
from src.skills.base_skill import BaseSkill, SkillMetadata, SkillCategory

class MySkill(BaseSkill):
    def get_metadata(self) -> SkillMetadata:
        return SkillMetadata(
            name="my_skill",
            description="My custom skill",
            category=SkillCategory.AUTOMATION,
            version="1.0.0",
            requires_approval=True,
            required_tools=["my_tool"],
            author="me"
        )

    def execute(self, context):
        # Implementation here
        pass
```

## Troubleshooting

### Reasoning Loop Not Running

**Check**:
- Lock file: `.reasoning_loop.lock` (delete if stale)
- Logs: `logs/silver_loop.log`
- Python version: `python --version` (need 3.11+)

### Email Not Sending

**Check**:
- SMTP credentials in `mcp_server/config.md`
- Gmail app-specific password (not regular password)
- Approval granted (file in `Approved/` folder)
- Logs: `logs/audit.jsonl` and `logs/errors.log`

### Facebook Not Posting

**Check**:
- Page Access Token not expired
- Token has `pages_manage_posts` permission
- Page ID correct
- Approval granted
- Logs: `mcp_server/logs/audit.log`

### Common Issues

1. **"Module not found"**: Run `uv pip install -r requirements.txt`
2. **"Permission denied"**: Check file permissions on vault folders
3. **"Lock timeout"**: Another instance running, wait or delete lock file
4. **"Invalid token"**: Regenerate Facebook Page Access Token

## Limitations

1. **Email**: SMTP only, no IMAP reading yet (Phase 5)
2. **Facebook**: Page posting only, no personal profiles
3. **Approval**: Manual file movement required
4. **Scheduling**: Windows Task Scheduler only
5. **Media**: No image/video upload support yet

## Roadmap

### Phase 5: Gmail Monitoring (In Progress)
- IMAP email monitoring
- Automatic task creation from emails
- Email threading support

### Phase 6: Advanced Features
- Image/video upload for Facebook
- Email attachments
- Multiple Facebook Pages
- Slack integration

### Phase 7: Intelligence
- Better plan generation with Claude
- Learning from past actions
- Predictive task prioritization

## Contributing

This is a personal AI employee system. Contributions welcome:
1. Fork the repository
2. Create feature branch
3. Add tests for new features
4. Submit pull request

## License

[Your License Here]

## Support

- Documentation: `docs/` directory
- Issues: GitHub Issues
- Logs: `logs/` directory
- Audit Trail: `logs/audit.jsonl`

## Acknowledgments

- Built with Claude Code
- Uses Meta Graph API for Facebook
- SMTP for email delivery
- Python frontmatter for markdown parsing
