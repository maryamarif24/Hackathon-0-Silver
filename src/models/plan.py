"""Plan entity model for Silver Tier AI Employee.

Represents a structured execution plan for a task.
"""
from dataclasses import dataclass
from datetime import datetime
from typing import List, Dict, Any
import frontmatter
from pathlib import Path


@dataclass
class Plan:
    """Plan entity with YAML frontmatter parsing."""

    id: str
    task_id: str
    created: datetime
    requires_approval: bool
    skills_required: List[str]
    estimated_duration: str
    steps: List[Dict[str, Any]]

    @classmethod
    def from_file(cls, file_path: Path) -> 'Plan':
        """Load plan from markdown file with YAML frontmatter."""
        with open(file_path, 'r', encoding='utf-8') as f:
            post = frontmatter.load(f)

        return cls(
            id=post.get('id', ''),
            task_id=post.get('task_id', ''),
            created=datetime.fromisoformat(post.get('created', datetime.now().isoformat())),
            requires_approval=post.get('requires_approval', False),
            skills_required=post.get('skills_required', []),
            estimated_duration=post.get('estimated_duration', ''),
            steps=post.get('steps', [])
        )

    def to_file(self, file_path: Path) -> None:
        """Save plan to markdown file with YAML frontmatter."""
        # Extract objective and steps from body for markdown content
        body = f"# Plan: {self.id}\n\n## Objective\n\n[Generated plan]\n\n## Steps\n\n"
        for i, step in enumerate(self.steps, 1):
            body += f"{i}. {step.get('description', 'Step')}\n"

        post = frontmatter.Post(body)
        post['id'] = self.id
        post['task_id'] = self.task_id
        post['created'] = self.created.isoformat()
        post['requires_approval'] = self.requires_approval
        post['skills_required'] = self.skills_required
        post['estimated_duration'] = self.estimated_duration
        post['steps'] = self.steps

        with open(file_path, 'w', encoding='utf-8') as f:
            f.write(frontmatter.dumps(post))

    def validate(self) -> bool:
        """Validate plan has required fields."""
        if not self.id or not self.task_id:
            return False
        if not self.skills_required:
            return False
        return True
