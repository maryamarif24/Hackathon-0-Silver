"""Reasoning loop for Silver Tier AI Employee.

Implements the scheduled reasoning loop that scans tasks and generates plans.
Includes mutex to prevent concurrent execution.
"""
import logging
import time
from pathlib import Path
from typing import Dict, Any, Optional, List
from datetime import datetime
import fcntl
import os

from src.models.task import Task
from src.models.plan import Plan
from src.services.file_service import FileService
from src.services.approval_service import get_approval_service
from src.services.approval_handler import get_approval_handler
from src.skills.skill_loader import get_skill_loader
from src.lib.audit_logger import get_audit_logger


class ReasoningLoop:
    """Scheduled reasoning loop for autonomous task processing.

    Scans Needs_Action folder, generates plans, handles approvals,
    and executes approved plans. Uses file-based mutex to prevent
    concurrent execution.
    """

    def __init__(self):
        """Initialize reasoning loop."""
        from src.lib.folder_manager import get_vault_root

        self.vault_root = get_vault_root()
        self.file_service = FileService()
        self.approval_service = get_approval_service()
        self.approval_handler = get_approval_handler()
        self.skill_loader = get_skill_loader()
        self.audit_logger = get_audit_logger()

        # Folder paths
        self.needs_action_dir = self.vault_root / "Needs_Action"
        self.plans_dir = self.vault_root / "Plans"
        self.processing_dir = self.vault_root / "Processing"

        # Mutex file for preventing concurrent execution
        self.mutex_file = self.vault_root / ".reasoning_loop.lock"

        # Ensure folders exist
        self.needs_action_dir.mkdir(parents=True, exist_ok=True)
        self.plans_dir.mkdir(parents=True, exist_ok=True)
        self.processing_dir.mkdir(parents=True, exist_ok=True)

        logging.info("Reasoning loop initialized")

    def acquire_lock(self, timeout: int = 5) -> Optional[int]:
        """Acquire exclusive lock for reasoning loop execution.

        Args:
            timeout: Maximum seconds to wait for lock

        Returns:
            File descriptor if lock acquired, None if timeout
        """
        start_time = time.time()

        while True:
            try:
                # Open lock file
                fd = os.open(str(self.mutex_file), os.O_CREAT | os.O_RDWR)

                # Try to acquire exclusive lock (non-blocking)
                fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)

                logging.debug("Acquired reasoning loop lock")
                return fd

            except (IOError, OSError) as e:
                # Lock is held by another process
                if time.time() - start_time >= timeout:
                    logging.warning("Failed to acquire lock: timeout")
                    return None

                # Wait and retry
                time.sleep(0.5)

    def release_lock(self, fd: int) -> None:
        """Release reasoning loop lock.

        Args:
            fd: File descriptor from acquire_lock()
        """
        try:
            fcntl.flock(fd, fcntl.LOCK_UN)
            os.close(fd)
            logging.debug("Released reasoning loop lock")
        except Exception as e:
            logging.error(f"Failed to release lock: {e}")

    def run_once(self) -> Dict[str, Any]:
        """Execute one iteration of the reasoning loop.

        Returns:
            Execution summary
        """
        # Try to acquire lock
        lock_fd = self.acquire_lock(timeout=5)

        if lock_fd is None:
            logging.info("Another reasoning loop is running, skipping")
            return {
                'success': False,
                'reason': 'lock_held',
                'message': 'Another reasoning loop instance is running'
            }

        try:
            logging.info("Starting reasoning loop iteration")

            # Log system start
            self.audit_logger.log_system_event('start', {
                'component': 'reasoning_loop',
                'timestamp': datetime.now().isoformat()
            })

            # Step 1: Process approved requests
            approved_results = self.approval_handler.process_approved_requests()

            # Step 2: Scan Needs_Action for tasks
            tasks = self.scan_needs_action()

            # Step 3: Generate plans for tasks
            plan_results = []
            for task in tasks:
                result = self.process_task(task)
                plan_results.append(result)

            # Log system stop
            self.audit_logger.log_system_event('stop', {
                'component': 'reasoning_loop',
                'timestamp': datetime.now().isoformat(),
                'tasks_processed': len(tasks),
                'approvals_processed': len(approved_results)
            })

            logging.info(f"Reasoning loop completed: {len(tasks)} tasks, {len(approved_results)} approvals")

            return {
                'success': True,
                'tasks_processed': len(tasks),
                'approvals_processed': len(approved_results),
                'plan_results': plan_results,
                'approved_results': approved_results
            }

        except Exception as e:
            error_msg = f"Reasoning loop failed: {e}"
            logging.error(error_msg)

            self.audit_logger.log_error(
                error_type='reasoning_loop',
                error_message=error_msg
            )

            return {
                'success': False,
                'error': error_msg
            }

        finally:
            # Always release lock
            self.release_lock(lock_fd)

    def scan_needs_action(self) -> List[Task]:
        """Scan Needs_Action folder for tasks.

        Returns:
            List of tasks needing processing
        """
        task_files = self.file_service.list_tasks_in_folder("Needs_Action")

        tasks = []

        for task_file in task_files:
            task = self.file_service.read_task(task_file)

            if task:
                tasks.append(task)
            else:
                logging.warning(f"Failed to read task: {task_file}")

        logging.info(f"Found {len(tasks)} tasks in Needs_Action")

        return tasks

    def process_task(self, task: Task) -> Dict[str, Any]:
        """Process a single task by generating and handling a plan.

        Args:
            task: Task to process

        Returns:
            Processing result
        """
        logging.info(f"Processing task: {task.id}")

        try:
            # Move task to Processing
            task_file = self.needs_action_dir / f"{task.id}.md"
            processing_file = self.processing_dir / f"{task.id}.md"

            if not self.file_service.move_task(task_file, processing_file):
                raise RuntimeError(f"Failed to move task to Processing: {task.id}")

            self.audit_logger.log_task_moved(task.id, "Needs_Action", "Processing")

            # Generate plan for task
            plan = self.generate_plan(task)

            if plan is None:
                raise RuntimeError(f"Failed to generate plan for task: {task.id}")

            # Save plan
            plan_file = self.plans_dir / f"{plan.id}.md"

            if not self.file_service.write_plan(plan, plan_file):
                raise RuntimeError(f"Failed to write plan: {plan.id}")

            self.audit_logger.log_plan_created(
                plan.id,
                task.id,
                plan.requires_approval
            )

            # Check if plan requires approval
            if self.approval_service.check_plan_requires_approval(plan):
                # Create and submit approval request
                approval = self.approval_service.create_approval_request(plan, task)
                approval_file = self.approval_service.submit_for_approval(approval)

                logging.info(f"Plan requires approval: {plan.id}")

                return {
                    'success': True,
                    'task_id': task.id,
                    'plan_id': plan.id,
                    'requires_approval': True,
                    'approval_id': approval.id,
                    'approval_file': str(approval_file)
                }

            else:
                # Plan doesn't require approval - can execute immediately
                logging.info(f"Plan does not require approval: {plan.id}")

                # Execute plan directly
                execution_result = self.approval_handler.execute_approved_plan(
                    plan, task, None
                )

                return {
                    'success': execution_result.get('success', False),
                    'task_id': task.id,
                    'plan_id': plan.id,
                    'requires_approval': False,
                    'executed': True,
                    'execution_result': execution_result
                }

        except Exception as e:
            error_msg = f"Failed to process task {task.id}: {e}"
            logging.error(error_msg)

            self.audit_logger.log_error(
                error_type='task_processing',
                error_message=error_msg,
                context={'task_id': task.id}
            )

            return {
                'success': False,
                'task_id': task.id,
                'error': error_msg
            }

    def generate_plan(self, task: Task) -> Optional[Plan]:
        """Generate execution plan for a task.

        This is a placeholder that would integrate with Claude or
        use the planner_skill to generate plans.

        Args:
            task: Task to plan for

        Returns:
            Generated plan or None if failed
        """
        # For now, create a basic plan structure
        # In full implementation, this would call planner_skill
        # or integrate with Claude to generate intelligent plans

        plan_id = f"plan-{task.id}-{int(datetime.now().timestamp())}"

        # Determine required skills based on task content
        skills_required = []
        requires_approval = False

        # Simple heuristic: check task body for keywords
        task_body_lower = task.body.lower()

        if 'email' in task_body_lower or 'send' in task_body_lower:
            skills_required.append('email_skill')
            requires_approval = True

        if 'facebook' in task_body_lower or 'post' in task_body_lower:
            skills_required.append('facebook_skill')
            requires_approval = True

        # If no specific skills identified, use planner_skill
        if not skills_required:
            skills_required.append('planner_skill')

        plan = Plan(
            id=plan_id,
            task_id=task.id,
            created=datetime.now(),
            requires_approval=requires_approval,
            skills_required=skills_required,
            estimated_duration="10 minutes",
            steps=[
                f"Analyze task: {task.title}",
                f"Execute required actions via {', '.join(skills_required)}",
                "Verify completion and log results"
            ]
        )

        logging.info(f"Generated plan: {plan.id} with skills: {skills_required}")

        return plan

    def run_continuous(self, interval_seconds: int = 600) -> None:
        """Run reasoning loop continuously at specified interval.

        Args:
            interval_seconds: Seconds between iterations (default: 600 = 10 minutes)
        """
        logging.info(f"Starting continuous reasoning loop (interval: {interval_seconds}s)")

        while True:
            try:
                result = self.run_once()

                if result.get('success'):
                    logging.info("Reasoning loop iteration completed successfully")
                else:
                    logging.warning(f"Reasoning loop iteration failed: {result.get('reason', 'unknown')}")

            except Exception as e:
                logging.error(f"Reasoning loop error: {e}")

            # Wait for next iteration
            time.sleep(interval_seconds)


# Singleton instance for global access
_reasoning_loop_instance: Optional[ReasoningLoop] = None


def get_reasoning_loop() -> ReasoningLoop:
    """Get singleton reasoning loop instance.

    Returns:
        ReasoningLoop instance
    """
    global _reasoning_loop_instance

    if _reasoning_loop_instance is None:
        _reasoning_loop_instance = ReasoningLoop()

    return _reasoning_loop_instance


def reset_reasoning_loop() -> None:
    """Reset singleton reasoning loop instance.

    Useful for testing.
    """
    global _reasoning_loop_instance
    _reasoning_loop_instance = None
