"""Planner skill for Silver Tier AI Employee.

Generates execution plans for tasks using structured reasoning.
"""
import logging
from typing import Dict, Any
from datetime import datetime

from src.skills.base_skill import BaseSkill, SkillMetadata, SkillCategory
from src.models.task import Task
from src.models.plan import Plan


class PlannerSkill(BaseSkill):
    """Skill for generating execution plans from tasks.

    Analyzes task requirements and creates structured plans
    with appropriate skill assignments and approval requirements.
    """

    def get_metadata(self) -> SkillMetadata:
        """Get skill metadata.

        Returns:
            SkillMetadata for planner skill
        """
        return SkillMetadata(
            name="planner_skill",
            description="Generate execution plans for tasks using structured reasoning",
            category=SkillCategory.PLANNING,
            version="1.0.0",
            requires_approval=False,  # Planning itself doesn't require approval
            required_tools=[],  # Planner doesn't need external tools
            author="system"
        )

    def validate_context(self, context: Dict[str, Any]) -> bool:
        """Validate execution context.

        Args:
            context: Execution context

        Returns:
            True if valid, False otherwise
        """
        # Check base requirements
        if not super().validate_context(context):
            return False

        # Check for task
        if 'task' not in context:
            logging.error("Planner skill requires 'task' in context")
            return False

        return True

    def execute(self, context: Dict[str, Any]) -> Dict[str, Any]:
        """Execute plan generation.

        Args:
            context: Execution context containing:
                - task: Task object to plan for
                - mcp_client: MCP client
                - audit_logger: Audit logger

        Returns:
            Execution result with generated plan
        """
        task = context['task']
        audit_logger = context['audit_logger']

        logging.info(f"Generating plan for task: {task.id}")

        try:
            # Analyze task to determine required actions
            analysis = self._analyze_task(task)

            # Generate plan based on analysis
            plan = self._generate_plan(task, analysis)

            # Validate plan
            if not plan.validate():
                raise ValueError(f"Generated invalid plan for task: {task.id}")

            # Log plan creation
            audit_logger.log_plan_created(
                plan.id,
                task.id,
                plan.requires_approval
            )

            logging.info(f"Generated plan: {plan.id} with {len(plan.skills_required)} skills")

            return {
                'success': True,
                'result': {
                    'plan': plan,
                    'analysis': analysis
                },
                'actions_taken': [
                    f"Analyzed task: {task.title}",
                    f"Generated plan with skills: {', '.join(plan.skills_required)}"
                ],
                'requires_approval': plan.requires_approval
            }

        except Exception as e:
            error_msg = f"Failed to generate plan: {e}"
            logging.error(error_msg)

            return {
                'success': False,
                'error': error_msg,
                'actions_taken': []
            }

    def _analyze_task(self, task: Task) -> Dict[str, Any]:
        """Analyze task to determine required actions.

        Args:
            task: Task to analyze

        Returns:
            Analysis result with action requirements
        """
        analysis = {
            'requires_email': False,
            'requires_facebook': False,
            'requires_external_action': False,
            'keywords': [],
            'priority': task.priority,
            'source': task.source
        }

        # Analyze task body for keywords
        task_text = f"{task.title} {task.body}".lower()

        # Email keywords
        email_keywords = ['email', 'send', 'mail', 'message', 'notify', 'contact']
        for keyword in email_keywords:
            if keyword in task_text:
                analysis['requires_email'] = True
                analysis['keywords'].append(keyword)
                break

        # Facebook keywords
        facebook_keywords = ['facebook', 'post', 'social', 'share', 'publish']
        for keyword in facebook_keywords:
            if keyword in task_text:
                analysis['requires_facebook'] = True
                analysis['keywords'].append(keyword)
                break

        # Determine if external action is required
        analysis['requires_external_action'] = (
            analysis['requires_email'] or analysis['requires_facebook']
        )

        logging.debug(f"Task analysis: {analysis}")

        return analysis

    def _generate_plan(self, task: Task, analysis: Dict[str, Any]) -> Plan:
        """Generate execution plan based on task analysis.

        Args:
            task: Task to plan for
            analysis: Task analysis result

        Returns:
            Generated plan
        """
        plan_id = f"plan-{task.id}-{int(datetime.now().timestamp())}"

        # Determine required skills
        skills_required = []

        if analysis['requires_email']:
            skills_required.append('email_skill')

        if analysis['requires_facebook']:
            skills_required.append('facebook_skill')

        # If no specific skills identified, this is a generic task
        if not skills_required:
            skills_required.append('generic_skill')

        # Determine if approval is required
        requires_approval = analysis['requires_external_action']

        # Generate execution steps
        steps = self._generate_steps(task, analysis, skills_required)

        # Estimate duration based on complexity
        estimated_duration = self._estimate_duration(skills_required, analysis)

        plan = Plan(
            id=plan_id,
            task_id=task.id,
            created=datetime.now(),
            requires_approval=requires_approval,
            skills_required=skills_required,
            estimated_duration=estimated_duration,
            steps=steps
        )

        return plan

    def _generate_steps(self, task: Task, analysis: Dict[str, Any],
                       skills: list) -> list:
        """Generate execution steps for plan.

        Args:
            task: Task being planned
            analysis: Task analysis
            skills: Required skills

        Returns:
            List of execution steps
        """
        steps = [
            f"1. Analyze task: {task.title}"
        ]

        step_num = 2

        if analysis['requires_email']:
            steps.append(f"{step_num}. Prepare and send email via email_skill")
            step_num += 1

        if analysis['requires_facebook']:
            steps.append(f"{step_num}. Prepare and post to Facebook via facebook_skill")
            step_num += 1

        if not analysis['requires_external_action']:
            steps.append(f"{step_num}. Process task using generic workflow")
            step_num += 1

        steps.append(f"{step_num}. Verify completion and log results")

        return steps

    def _estimate_duration(self, skills: list, analysis: Dict[str, Any]) -> str:
        """Estimate plan execution duration.

        Args:
            skills: Required skills
            analysis: Task analysis

        Returns:
            Duration estimate string
        """
        # Base duration
        minutes = 5

        # Add time for each skill
        minutes += len(skills) * 3

        # Add time for high priority tasks (more careful execution)
        if analysis['priority'] == 'high':
            minutes += 5

        return f"{minutes} minutes"


# Export skill class for dynamic loading
__all__ = ['PlannerSkill']
