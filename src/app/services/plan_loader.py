"""YAML plan file loader and parser.

Handles reading and deserializing YAML files into PlanFile domain models.
"""

from pathlib import Path

import yaml
from pydantic import ValidationError

from src.app.domain.models import PlanFile


def load_plan_from_file(file_path: Path) -> PlanFile:
    """Load and parse YAML plan file into PlanFile model.

    Args:
        file_path: Path to YAML plan file

    Returns:
        Deserialized PlanFile object

    Raises:
        FileNotFoundError: If file does not exist
        ValueError: If YAML is invalid or fails PlanFile validation
    """
    if not file_path.exists():
        raise FileNotFoundError(f"Plan file not found: {file_path}")

    try:
        with open(file_path, encoding="utf-8") as f:
            data = yaml.safe_load(f)

        if data is None:
            raise ValueError("Plan file is empty")

        # Let Pydantic validation handle structure and type checking
        plan = PlanFile(**data)
        return plan

    except yaml.YAMLError as exc:
        raise ValueError(f"Invalid YAML format: {exc}") from exc
    except ValidationError as exc:
        raise ValueError(f"Plan file validation error: {exc}") from exc
