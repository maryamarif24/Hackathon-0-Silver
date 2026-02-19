# Approved Folder

**Purpose**: Holds actions that have been reviewed and approved by the user, ready for execution.

## Silver Tier Approval Workflow

Files moved here from `/Pending_Approval` are authorized for execution by the AI system.

### Processing

- AI checks this folder on scheduled loops or manual triggers
- Approved actions are executed via Agent Skills
- After execution, files are moved to `/Done` with execution logs
- All executions are logged to audit trail in `/mcp_server/logs/`

### File Retention

- Files remain here until successfully executed
- Failed executions generate error reports in `/Needs_Action`
- Completed executions are archived to `/Done`
