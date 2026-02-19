# Agent Skills Contracts

**Feature**: 002-silver-tier-upgrade
**Date**: 2026-02-13

## Overview

This document defines the interface contracts for Agent Skills in the Silver Tier AI Employee system. All AI functionality must be implemented as modular Agent Skills following these contracts.

---

## Agent Skill Interface

All Agent Skills must implement the following Python interface:

```python
from typing import Dict, Any, Optional
from dataclasses import dataclass
from datetime import datetime

@dataclass
class Task:
    """Task entity from data-model.md"""
    id: str
    title: str
    created: datetime
    priority: str
    source: str
    status: str
    tags: list[str]
    body: str

@dataclass
class Plan:
    """Plan entity from data-model.md"""
    id: str
    task_id: str
    created: datetime
    requires_approval: bool
    skills_required: list[str]
    estimated_duration: str
    steps: list[Dict[str, Any]]

@dataclass
class ExecutionLog:
    """Execution log entity from data-model.md"""
    id: str
    task_id: str
    plan_id: str
    skill_name: str
    executed_at: datetime
    status: str  # "success" | "failure"
    duration_ms: int
    parameters: Dict[str, Any]
    output: Dict[str, Any]
    errors: Optional[str]

class AgentSkill:
    """Base interface for all Agent Skills"""

    @staticmethod
    def execute(task: Task, plan: Plan) -> ExecutionLog:
        """
        Execute the skill logic.

        Args:
            task: The task being processed
            plan: The execution plan

        Returns:
            ExecutionLog with execution results

        Raises:
            SkillExecutionError: If execution fails
        """
        raise NotImplementedError

    @staticmethod
    def validate(task: Task) -> bool:
        """
        Validate inputs before execution.

        Args:
            task: The task to validate

        Returns:
            True if valid, False otherwise
        """
        raise NotImplementedError

    @staticmethod
    def requires_approval() -> bool:
        """
        Check if this skill requires human approval.

        Returns:
            True if approval required, False otherwise
        """
        raise NotImplementedError

    @staticmethod
    def get_metadata() -> Dict[str, Any]:
        """
        Get skill metadata.

        Returns:
            Dictionary with skill name, version, description, permissions
        """
        raise NotImplementedError
```

---

## Skill: planner_skill

**Purpose**: Generate structured execution plans from tasks

**Requires Approval**: No (planning is read-only)

### Interface

```python
class PlannerSkill(AgentSkill):
    """Generate execution plans from tasks"""

    @staticmethod
    def execute(task: Task, plan: Plan = None) -> ExecutionLog:
        """
        Generate a structured plan for the task.

        Args:
            task: Task to plan for
            plan: Not used (planning creates the plan)

        Returns:
            ExecutionLog with generated plan
        """
        pass

    @staticmethod
    def validate(task: Task) -> bool:
        """
        Validate task has required fields for planning.

        Checks:
        - Task has non-empty title
        - Task has non-empty body
        - Task priority is valid
        """
        pass

    @staticmethod
    def requires_approval() -> bool:
        """Planning does not require approval"""
        return False

    @staticmethod
    def get_metadata() -> Dict[str, Any]:
        return {
            "skill_name": "planner_skill",
            "version": "1.0.0",
            "description": "Generate structured execution plans from tasks",
            "permissions": [],
            "inputs": ["task"],
            "outputs": ["plan"]
        }
```

### Input Requirements

- Task with valid title, body, and priority
- Task description should contain actionable information

### Output Format

Returns Plan entity with:
- Objective statement
- Ordered steps with skill invocations
- Success criteria
- Risk assessment

### Example Usage

```python
from Skills.planner_skill import PlannerSkill

task = Task(
    id="task-001",
    title="Send project update email",
    created=datetime.now(),
    priority="high",
    source="manual",
    status="pending",
    tags=["email"],
    body="Send email to client@example.com with project status"
)

# Validate task
if PlannerSkill.validate(task):
    # Generate plan
    log = PlannerSkill.execute(task)
    plan = log.output["plan"]
    print(f"Generated plan with {len(plan.steps)} steps")
```

### Error Handling

- Invalid task: Returns ExecutionLog with status="failure" and error message
- Missing required fields: Validation fails, returns False
- Planning failure: Logs error and returns failure status

---

## Skill: email_skill

**Purpose**: Send emails via MCP server

**Requires Approval**: Yes (always)

### Interface

```python
class EmailSkill(AgentSkill):
    """Send emails via MCP server"""

    @staticmethod
    def execute(task: Task, plan: Plan) -> ExecutionLog:
        """
        Send email via MCP server.

        Args:
            task: Task containing email context
            plan: Plan with email parameters

        Returns:
            ExecutionLog with send results
        """
        pass

    @staticmethod
    def validate(task: Task) -> bool:
        """
        Validate email parameters.

        Checks:
        - Recipient is valid email address
        - Subject is non-empty
        - Body is non-empty
        """
        pass

    @staticmethod
    def requires_approval() -> bool:
        """Email sending always requires approval"""
        return True

    @staticmethod
    def get_metadata() -> Dict[str, Any]:
        return {
            "skill_name": "email_skill",
            "version": "1.0.0",
            "description": "Send emails via MCP server",
            "permissions": ["mcp_email_tool"],
            "inputs": ["recipient", "subject", "body"],
            "outputs": ["message_id", "status"]
        }
```

### Input Requirements

From Plan steps:
- `recipient`: Valid email address (string)
- `subject`: Non-empty subject line (string, max 200 chars)
- `body`: Non-empty email body (string)
- `cc`: Optional CC recipients (list of email addresses)
- `bcc`: Optional BCC recipients (list of email addresses)

### Output Format

Returns ExecutionLog with:
- `message_id`: SMTP message ID
- `status`: "sent" or "failed"
- `timestamp`: ISO 8601 timestamp
- `error`: Error message if failed

### Example Usage

```python
from Skills.email_skill import EmailSkill

plan = Plan(
    id="plan-001",
    task_id="task-001",
    created=datetime.now(),
    requires_approval=True,
    skills_required=["email_skill"],
    estimated_duration="5 minutes",
    steps=[{
        "skill": "email_skill",
        "params": {
            "recipient": "client@example.com",
            "subject": "Project Update",
            "body": "Dear Client, ..."
        }
    }]
)

# Check if approval required
if EmailSkill.requires_approval():
    print("This action requires approval")
    # Generate approval request
    # Wait for user to approve
    # Then execute

# Execute after approval
log = EmailSkill.execute(task, plan)
if log.status == "success":
    print(f"Email sent: {log.output['message_id']}")
```

### Error Handling

- MCP server unavailable: Returns failure status with error message
- Invalid recipient: Validation fails
- SMTP error: Returns failure status with SMTP error details
- Rate limit exceeded: Returns failure status with retry instructions

### Approval Workflow

1. Skill detects email sending is required
2. Generate approval request in `/Pending_Approval`
3. Wait for user to move to `/Approved`
4. Execute email sending via MCP
5. Log to audit trail

---

## Skill: facebook_skill

**Purpose**: Post to Facebook Pages via MCP server

**Requires Approval**: Yes (always)

### Interface

```python
class FacebookSkill(AgentSkill):
    """Post to Facebook Pages via MCP server"""

    @staticmethod
    def execute(task: Task, plan: Plan) -> ExecutionLog:
        """
        Post to Facebook Page via MCP server.

        Args:
            task: Task containing post context
            plan: Plan with post parameters

        Returns:
            ExecutionLog with post results
        """
        pass

    @staticmethod
    def validate(task: Task) -> bool:
        """
        Validate Facebook post parameters.

        Checks:
        - Message is non-empty
        - Message length <= 63,206 characters
        - No personal profile posting detected
        """
        pass

    @staticmethod
    def requires_approval() -> bool:
        """Facebook posting always requires approval"""
        return True

    @staticmethod
    def get_metadata() -> Dict[str, Any]:
        return {
            "skill_name": "facebook_skill",
            "version": "1.0.0",
            "description": "Post to Facebook Pages via MCP server",
            "permissions": ["mcp_facebook_tool"],
            "inputs": ["message", "page_id", "link"],
            "outputs": ["post_id", "status", "url"]
        }
```

### Input Requirements

From Plan steps:
- `message`: Non-empty post content (string, max 63,206 chars)
- `page_id`: Optional Facebook Page ID (uses default from config if not provided)
- `link`: Optional URL to include in post (string, valid URI)
- `published`: Whether to publish immediately (boolean, default true)

### Output Format

Returns ExecutionLog with:
- `post_id`: Facebook post ID
- `status`: "published" or "failed"
- `url`: URL to view post on Facebook
- `timestamp`: ISO 8601 timestamp
- `error`: Error message if failed

### Example Usage

```python
from Skills.facebook_skill import FacebookSkill

plan = Plan(
    id="plan-002",
    task_id="task-002",
    created=datetime.now(),
    requires_approval=True,
    skills_required=["facebook_skill"],
    estimated_duration="5 minutes",
    steps=[{
        "skill": "facebook_skill",
        "params": {
            "message": "Excited to announce our new product!",
            "link": "https://example.com/product"
        }
    }]
)

# Execute after approval
log = FacebookSkill.execute(task, plan)
if log.status == "success":
    print(f"Post published: {log.output['url']}")
```

### Error Handling

- MCP server unavailable: Returns failure status with error message
- Invalid token: Returns failure status with token error
- Personal profile detected: Validation fails with explicit error
- Rate limit exceeded: Returns failure status with retry instructions
- Message too long: Validation fails

### Personal Profile Protection

**CRITICAL**: This skill MUST reject any attempts to post to personal profiles.

Detection:
- Check if request is for Page posting (not profile)
- Verify Page ID is provided or default is configured
- Validate token is Page Access Token

Rejection:
- Return validation failure
- Error message: "Personal profile automation is prohibited"
- Log rejection attempt

---

## Skill Loader

**Purpose**: Dynamically load and invoke Agent Skills

### Interface

```python
class SkillLoader:
    """Load and manage Agent Skills"""

    @staticmethod
    def load_skill(skill_name: str) -> AgentSkill:
        """
        Load skill by name.

        Args:
            skill_name: Name of skill to load (e.g., "email_skill")

        Returns:
            AgentSkill instance

        Raises:
            SkillNotFoundError: If skill doesn't exist
        """
        pass

    @staticmethod
    def list_skills() -> list[str]:
        """
        List all available skills.

        Returns:
            List of skill names
        """
        pass

    @staticmethod
    def validate_skill(skill_name: str) -> bool:
        """
        Validate skill exists and has correct interface.

        Args:
            skill_name: Name of skill to validate

        Returns:
            True if valid, False otherwise
        """
        pass
```

### Example Usage

```python
from src.services.skill_loader import SkillLoader

# List available skills
skills = SkillLoader.list_skills()
print(f"Available skills: {skills}")

# Load specific skill
email_skill = SkillLoader.load_skill("email_skill")

# Check if approval required
if email_skill.requires_approval():
    print("Approval required")

# Execute skill
log = email_skill.execute(task, plan)
```

---

## Error Handling

All skills must handle errors gracefully and return ExecutionLog with:
- `status: "failure"`
- `error`: Descriptive error message
- `duration_ms`: Time spent before failure

Common error types:
- `ValidationError`: Input validation failed
- `MCPConnectionError`: Cannot connect to MCP server
- `MCPToolError`: MCP tool execution failed
- `ApprovalRequiredError`: Action requires approval but not approved
- `RateLimitError`: Rate limit exceeded

---

## Testing

### Unit Testing

Each skill must have unit tests covering:
- Valid input execution
- Invalid input validation
- Error handling
- Approval requirement check
- Metadata retrieval

### Integration Testing

- End-to-end skill execution with MCP server
- Approval workflow integration
- Error recovery and retry
- Audit trail logging

### Example Test

```python
import pytest
from Skills.email_skill import EmailSkill

def test_email_skill_requires_approval():
    assert EmailSkill.requires_approval() == True

def test_email_skill_validation():
    task = Task(
        id="test-001",
        title="Test email",
        body="Send email to invalid-email",
        # ... other fields
    )
    assert EmailSkill.validate(task) == False

def test_email_skill_execution():
    # Mock MCP server
    # Create valid task and plan
    # Execute skill
    # Assert success
    pass
```

---

## Skill Development Guidelines

1. **Single Responsibility**: Each skill does one thing well
2. **Stateless**: Skills don't maintain state between executions
3. **Idempotent**: Safe to retry on failure
4. **Testable**: Easy to unit test in isolation
5. **Documented**: Clear docstrings and examples
6. **Error Handling**: Graceful failure with descriptive errors
7. **Logging**: Log all executions to audit trail
8. **Security**: Validate all inputs, never expose credentials
