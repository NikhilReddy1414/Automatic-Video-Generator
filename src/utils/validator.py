"""
CLI argument parser and validation utilities.
"""

from pathlib import Path
from typing import Optional
from config.settings import settings
from src.utils.logger import logger


class InputValidator:
    """Validates CLI inputs, prompt length, and scheduling timestamps."""

    @staticmethod
    def validate_prompt(prompt_text: str) -> bool:
        """Ensures the seed prompt has sufficient context."""
        words = prompt_text.strip().split()
        if len(words) < 5:
            logger.error("Input prompt is too short. Please provide at least 5 words.")
            return False
        return True

    @staticmethod
    def validate_story_file(file_path: Optional[str]) -> Optional[str]:
        """Reads and validates an external story text file."""
        if not file_path:
            return None

        path = Path(file_path)
        if not path.exists():
            logger.error(f"Story file does not exist: {path}")
            return None

        content = path.read_text(encoding="utf-8").strip()
        if not content:
            logger.error(f"Story file is empty: {path}")
            return None

        return content
