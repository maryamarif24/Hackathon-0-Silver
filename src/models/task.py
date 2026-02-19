"""Task entity model for Silver Tier AI Employee.

Represents a work item with description, priority, required actions, and current state.
"""
from dataclasses import dataclass
from datetime import datetime
from typing import Optional, List
import frontmatter
from pathlib import Path


@dataclass
class Task:
    """Task entity with YAML frontmatter parsing."""

    id: str
    title: str
    created: datetime
    priority: str  # "high" | "medium" | "low"
    source: str  # "manual" | "gmail" | "scheduled"
    status: str  # "pending" | "processing" | "completed" | "failed"
    tags: List[str]
    body: str

    @classmethod
    def from_file(cls, file_path: Path) -> 'Task':
        """Load task from markdown file with YAML frontmatter."""
        with open(file_path, 'r', encoding='utf-8') as f:
            post = frontmatter.load(f)

        return cls(
            id=post.get('id', ''),
            title=post.get('title', ''),
            created=datetime.fromisoformat(post.get('created', datetime.now().isoformat())),
            priority=post.get('priority', 'medium'),
            source=post.get('source', 'manual'),
            status=post.get('status', 'pending'),
            tags=post.get('tags', []),
            body=post.content
        )

    def to_file(self, file_path: Path) -> None:
        """Save task to markdown file with YAML frontmatter."""
        post = frontmatter.Post(self.body)
        post['id'] = self.id
        post['title'] = self.title
        post['created'] = self.created.isoformat()
        post['priority'] = self.priority
        post['source'] = self.source
        post['status'] = self.status
        post['tags'] = self.tags

        with open(file_path, 'w', encoding='utf-8') as f:
            f.write(frontmatter.dumps(post))

    def validate(self) -> bool:
        """Validate task has required fields."""
        if not self.id or not self.title:
            return False
        if self.priority not in ['high', 'medium', 'low']:
            return False
        if self.source not in ['manual', 'gmail', 'scheduled']:
            return False
        if self.status not in ['pending', 'processing', 'completed', 'failed']:
            return False
        return True
