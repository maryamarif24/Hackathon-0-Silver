"""Approval entity model for Silver Tier AI Employee.

Represents an approval request for sensitive actions.
"""
from dataclasses import dataclass
from datetime import datetime
from typing import Optional
import frontmatter
from pathlib import Path


@dataclass
class Approval:
    """Approval request entity with YAML frontmatter parsing."""

    id: str
    plan_id: str
    task_id: str
    created: datetime
    action_type: str  # "email" | "facebook_post" | "other"
    risk_level: str  # "low" | "medium" | "high"
    action_description: str
    rationale: str
    expected_outcome: str

    @classmethod
    def from_file(cls, file_path: Path) -> 'Approval':
        """Load approval from markdown file with YAML frontmatter."""
        with open(file_path, 'r', encoding='utf-8') as f:
            post = frontmatter.load(f)

        # Parse body for action details
        body = post.content

        return cls(
            id=post.get('id', ''),
            plan_id=post.get('plan_id', ''),
            task_id=post.get('task_id', ''),
            created=datetime.fromisoformat(post.get('created', datetime.now().isoformat())),
            action_type=post.get('action_type', 'other'),
            risk_level=post.get('risk_level', 'medium'),
            action_description=body,
            rationale='',
            expected_outcome=''
        )

    def to_file(self, file_path: Path) -> None:
        """Save approval request to markdown file with YAML frontmatter."""
        body = f"""# Approval Request: {self.action_type}

## Action Description

{self.action_description}

## Rationale

{self.rationale}

## Expected Outcome

{self.expected_outcome}

## Risk Assessment

**Risk Level**: {self.risk_level}

## Approval Decision

**Instructions**: Move this file to one of:
- `/Approved` - Execute this action
- `/Rejected` - Decline this action
"""

        post = frontmatter.Post(body)
        post['id'] = self.id
        post['plan_id'] = self.plan_id
        post['task_id'] = self.task_id
        post['created'] = self.created.isoformat()
        post['action_type'] = self.action_type
        post['risk_level'] = self.risk_level

        with open(file_path, 'w', encoding='utf-8') as f:
            f.write(frontmatter.dumps(post))

    def validate(self) -> bool:
        """Validate approval request has required fields."""
        if not self.id or not self.plan_id or not self.task_id:
            return False
        if self.action_type not in ['email', 'facebook_post', 'other']:
            return False
        if self.risk_level not in ['low', 'medium', 'high']:
            return False
        return True
