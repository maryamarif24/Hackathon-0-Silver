"""Base class for Agent Skills in Silver Tier AI Employee.

All AI capabilities must be implemented as Agent Skills following this interface.
"""
from abc import ABC, abstractmethod
from typing import Dict, Any, List, Optional
from dataclasses import dataclass
from enum import Enum


class SkillCategory(Enum):
    """Categories of Agent Skills."""
    PLANNING = "planning"
    COMMUNICATION = "communication"
    AUTOMATION = "automation"
    ANALYSIS = "analysis"
    UTILITY = "utility"


@dataclass
class SkillMetadata:
    """Metadata describing an Agent Skill."""
    name: str
    description: str
    category: SkillCategory
    version: str
    requires_approval: bool
    required_tools: List[str]  # MCP tools required by this skill
    author: str = "system"


class BaseSkill(ABC):
    """Abstract base class for all Agent Skills.

    All AI capabilities in Silver Tier must be implemented as skills
    following this interface. Skills encapsulate specific capabilities
    and can request external actions through the MCP server.
    """

    def __init__(self):
        """Initialize the skill."""
        self._metadata: Optional[SkillMetadata] = None
        self._validate_metadata()

    @abstractmethod
    def get_metadata(self) -> SkillMetadata:
        """Get skill metadata.

        Returns:
            SkillMetadata describing this skill
        """
        pass

    @abstractmethod
    def execute(self, context: Dict[str, Any]) -> Dict[str, Any]:
        """Execute the skill with given context.

        Args:
            context: Execution context containing:
                - task: Task object (if applicable)
                - plan: Plan object (if applicable)
                - mcp_client: MCP client for external actions
                - audit_logger: Audit logger for tracking
                - Additional skill-specific parameters

        Returns:
            Execution result containing:
                - success: bool
                - result: Any skill-specific result data
                - error: Optional error message
                - actions_taken: List of actions performed
                - requires_approval: Whether approval is needed
        """
        pass

    def validate_context(self, context: Dict[str, Any]) -> bool:
        """Validate that context contains required parameters.

        Args:
            context: Execution context

        Returns:
            True if context is valid, False otherwise
        """
        # Base validation - subclasses can override
        required_keys = ['mcp_client', 'audit_logger']

        for key in required_keys:
            if key not in context:
                return False

        return True

    def _validate_metadata(self) -> None:
        """Validate skill metadata on initialization."""
        metadata = self.get_metadata()

        if not metadata.name:
            raise ValueError("Skill name cannot be empty")

        if not metadata.description:
            raise ValueError("Skill description cannot be empty")

        if not metadata.version:
            raise ValueError("Skill version cannot be empty")

        self._metadata = metadata

    def get_required_tools(self) -> List[str]:
        """Get list of MCP tools required by this skill.

        Returns:
            List of tool names
        """
        return self.get_metadata().required_tools

    def requires_approval(self) -> bool:
        """Check if this skill requires human approval.

        Returns:
            True if approval required, False otherwise
        """
        return self.get_metadata().requires_approval

    def get_name(self) -> str:
        """Get skill name.

        Returns:
            Skill name
        """
        return self.get_metadata().name

    def get_description(self) -> str:
        """Get skill description.

        Returns:
            Skill description
        """
        return self.get_metadata().description

    def get_category(self) -> SkillCategory:
        """Get skill category.

        Returns:
            Skill category
        """
        return self.get_metadata().category

    def pre_execute(self, context: Dict[str, Any]) -> bool:
        """Hook called before execute().

        Can be overridden for setup, validation, or logging.

        Args:
            context: Execution context

        Returns:
            True to proceed with execution, False to abort
        """
        # Log skill execution start
        if 'audit_logger' in context:
            audit_logger = context['audit_logger']
            task_id = context.get('task', {}).get('id', 'unknown')
            audit_logger.log_skill_execution(
                self.get_name(),
                task_id,
                success=True  # Starting execution
            )

        return True

    def post_execute(self, context: Dict[str, Any],
                    result: Dict[str, Any]) -> None:
        """Hook called after execute().

        Can be overridden for cleanup, logging, or result processing.

        Args:
            context: Execution context
            result: Execution result
        """
        # Log skill execution completion
        if 'audit_logger' in context:
            audit_logger = context['audit_logger']
            task_id = context.get('task', {}).get('id', 'unknown')
            success = result.get('success', False)
            error = result.get('error')

            audit_logger.log_skill_execution(
                self.get_name(),
                task_id,
                success=success,
                error=error
            )

    def handle_error(self, context: Dict[str, Any],
                    error: Exception) -> Dict[str, Any]:
        """Handle execution errors.

        Can be overridden for custom error handling.

        Args:
            context: Execution context
            error: Exception that occurred

        Returns:
            Error result dictionary
        """
        error_msg = f"Skill execution failed: {str(error)}"

        # Log error
        if 'audit_logger' in context:
            audit_logger = context['audit_logger']
            audit_logger.log_error(
                error_type=self.get_name(),
                error_message=error_msg,
                context={'task_id': context.get('task', {}).get('id')}
            )

        return {
            'success': False,
            'error': error_msg,
            'actions_taken': []
        }

    def run(self, context: Dict[str, Any]) -> Dict[str, Any]:
        """Run the skill with full lifecycle hooks.

        This is the main entry point that should be called to execute a skill.
        It handles pre/post execution hooks and error handling.

        Args:
            context: Execution context

        Returns:
            Execution result
        """
        # Validate context
        if not self.validate_context(context):
            return {
                'success': False,
                'error': 'Invalid execution context',
                'actions_taken': []
            }

        try:
            # Pre-execution hook
            if not self.pre_execute(context):
                return {
                    'success': False,
                    'error': 'Pre-execution check failed',
                    'actions_taken': []
                }

            # Execute skill
            result = self.execute(context)

            # Post-execution hook
            self.post_execute(context, result)

            return result

        except Exception as e:
            return self.handle_error(context, e)
