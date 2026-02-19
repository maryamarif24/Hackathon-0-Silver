"""Skill loader for Silver Tier AI Employee.

Dynamically loads and manages Agent Skills from the Skills directory.
"""
import importlib.util
import inspect
import logging
from pathlib import Path
from typing import Dict, List, Optional, Type
from src.skills.base_skill import BaseSkill, SkillCategory


class SkillLoader:
    """Loads and manages Agent Skills dynamically."""

    def __init__(self, skills_dir: Optional[Path] = None):
        """Initialize skill loader.

        Args:
            skills_dir: Directory containing skill modules (default: vault_root/Skills)
        """
        if skills_dir is None:
            from src.lib.folder_manager import get_vault_root
            skills_dir = get_vault_root() / "Skills"

        self.skills_dir = skills_dir
        self.skills_dir.mkdir(parents=True, exist_ok=True)

        # Registry of loaded skills
        self._skills: Dict[str, BaseSkill] = {}
        self._skill_classes: Dict[str, Type[BaseSkill]] = {}

        logging.info(f"Skill loader initialized with directory: {skills_dir}")

    def load_all_skills(self) -> None:
        """Load all skills from the Skills directory.

        Scans for Python files and loads classes that inherit from BaseSkill.
        """
        if not self.skills_dir.exists():
            logging.warning(f"Skills directory does not exist: {self.skills_dir}")
            return

        # Find all Python files in Skills directory
        skill_files = list(self.skills_dir.glob("*.py"))

        if not skill_files:
            logging.info("No skill files found in Skills directory")
            return

        for skill_file in skill_files:
            # Skip __init__.py and private files
            if skill_file.name.startswith('_'):
                continue

            try:
                self._load_skill_from_file(skill_file)
            except Exception as e:
                logging.error(f"Failed to load skill from {skill_file}: {e}")

        logging.info(f"Loaded {len(self._skills)} skills")

    def _load_skill_from_file(self, file_path: Path) -> None:
        """Load skill class from a Python file.

        Args:
            file_path: Path to skill Python file
        """
        module_name = file_path.stem

        # Load module dynamically
        spec = importlib.util.spec_from_file_location(module_name, file_path)
        if spec is None or spec.loader is None:
            logging.warning(f"Could not load module spec from {file_path}")
            return

        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)

        # Find BaseSkill subclasses in the module
        for name, obj in inspect.getmembers(module, inspect.isclass):
            # Skip BaseSkill itself and non-subclasses
            if obj is BaseSkill or not issubclass(obj, BaseSkill):
                continue

            # Skip abstract classes
            if inspect.isabstract(obj):
                continue

            try:
                # Instantiate the skill
                skill_instance = obj()

                # Validate it's properly implemented
                if not self._validate_skill(skill_instance):
                    logging.warning(f"Skill validation failed: {name}")
                    continue

                # Register the skill
                skill_name = skill_instance.get_name()
                self._skills[skill_name] = skill_instance
                self._skill_classes[skill_name] = obj

                logging.info(f"Loaded skill: {skill_name} from {file_path.name}")

            except Exception as e:
                logging.error(f"Failed to instantiate skill {name}: {e}")

    def _validate_skill(self, skill: BaseSkill) -> bool:
        """Validate that a skill is properly implemented.

        Args:
            skill: Skill instance to validate

        Returns:
            True if valid, False otherwise
        """
        try:
            # Check metadata is available
            metadata = skill.get_metadata()

            if not metadata.name:
                logging.error("Skill has empty name")
                return False

            if not metadata.description:
                logging.error(f"Skill {metadata.name} has empty description")
                return False

            if not metadata.version:
                logging.error(f"Skill {metadata.name} has empty version")
                return False

            # Check execute method is implemented
            if not hasattr(skill, 'execute'):
                logging.error(f"Skill {metadata.name} missing execute method")
                return False

            return True

        except Exception as e:
            logging.error(f"Skill validation error: {e}")
            return False

    def get_skill(self, skill_name: str) -> Optional[BaseSkill]:
        """Get a loaded skill by name.

        Args:
            skill_name: Name of the skill

        Returns:
            Skill instance or None if not found
        """
        return self._skills.get(skill_name)

    def list_skills(self) -> List[str]:
        """List all loaded skill names.

        Returns:
            List of skill names
        """
        return list(self._skills.keys())

    def get_skills_by_category(self, category: SkillCategory) -> List[BaseSkill]:
        """Get all skills in a specific category.

        Args:
            category: Skill category

        Returns:
            List of skills in the category
        """
        return [
            skill for skill in self._skills.values()
            if skill.get_category() == category
        ]

    def get_skills_requiring_approval(self) -> List[BaseSkill]:
        """Get all skills that require human approval.

        Returns:
            List of skills requiring approval
        """
        return [
            skill for skill in self._skills.values()
            if skill.requires_approval()
        ]

    def reload_skill(self, skill_name: str) -> bool:
        """Reload a specific skill.

        Useful for development and testing.

        Args:
            skill_name: Name of skill to reload

        Returns:
            True if reloaded successfully, False otherwise
        """
        if skill_name not in self._skills:
            logging.warning(f"Skill not found: {skill_name}")
            return False

        # Find the skill file
        skill_files = list(self.skills_dir.glob("*.py"))

        for skill_file in skill_files:
            if skill_file.name.startswith('_'):
                continue

            try:
                # Try to load and check if it contains the skill
                self._load_skill_from_file(skill_file)

                if skill_name in self._skills:
                    logging.info(f"Reloaded skill: {skill_name}")
                    return True

            except Exception as e:
                logging.error(f"Failed to reload skill from {skill_file}: {e}")

        return False

    def reload_all_skills(self) -> None:
        """Reload all skills from the Skills directory.

        Clears the current registry and reloads everything.
        """
        self._skills.clear()
        self._skill_classes.clear()
        self.load_all_skills()

    def get_skill_info(self, skill_name: str) -> Optional[Dict[str, any]]:
        """Get detailed information about a skill.

        Args:
            skill_name: Name of the skill

        Returns:
            Dictionary with skill information or None if not found
        """
        skill = self.get_skill(skill_name)

        if skill is None:
            return None

        metadata = skill.get_metadata()

        return {
            'name': metadata.name,
            'description': metadata.description,
            'category': metadata.category.value,
            'version': metadata.version,
            'requires_approval': metadata.requires_approval,
            'required_tools': metadata.required_tools,
            'author': metadata.author
        }

    def list_all_skill_info(self) -> List[Dict[str, any]]:
        """Get information about all loaded skills.

        Returns:
            List of skill information dictionaries
        """
        return [
            self.get_skill_info(skill_name)
            for skill_name in self.list_skills()
        ]

    def validate_skill_dependencies(self, skill_name: str,
                                   available_tools: List[str]) -> bool:
        """Validate that a skill's required tools are available.

        Args:
            skill_name: Name of the skill
            available_tools: List of available MCP tool names

        Returns:
            True if all dependencies are met, False otherwise
        """
        skill = self.get_skill(skill_name)

        if skill is None:
            return False

        required_tools = skill.get_required_tools()

        for tool in required_tools:
            if tool not in available_tools:
                logging.warning(
                    f"Skill {skill_name} requires unavailable tool: {tool}"
                )
                return False

        return True

    def get_skills_for_plan(self, plan) -> List[BaseSkill]:
        """Get skill instances needed to execute a plan.

        Args:
            plan: Plan object with skills_required list

        Returns:
            List of skill instances
        """
        skills = []

        for skill_name in plan.skills_required:
            skill = self.get_skill(skill_name)

            if skill is None:
                logging.warning(f"Plan requires unknown skill: {skill_name}")
                continue

            skills.append(skill)

        return skills


# Singleton instance for global access
_skill_loader_instance: Optional[SkillLoader] = None


def get_skill_loader(skills_dir: Optional[Path] = None) -> SkillLoader:
    """Get singleton skill loader instance.

    Args:
        skills_dir: Skills directory (only used on first call)

    Returns:
        SkillLoader instance
    """
    global _skill_loader_instance

    if _skill_loader_instance is None:
        _skill_loader_instance = SkillLoader(skills_dir)
        _skill_loader_instance.load_all_skills()

    return _skill_loader_instance


def reset_skill_loader() -> None:
    """Reset singleton skill loader instance.

    Useful for testing.
    """
    global _skill_loader_instance
    _skill_loader_instance = None
