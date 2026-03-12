"""Plan file validation logic.

Provides comprehensive validation of plan structure, rules, and constraints
beyond what Pydantic validation covers.
"""

from src.app.domain.models import PlanFile

MIN_YEAR = 1900
MAX_YEAR = 2100
REQUIRED_KEYS = {"year", "project_name", "assignees", "tasks"}


def validate_plan(_plan: PlanFile) -> list[str]:
    """Validate plan and return list of validation errors, if any.

    Note: PlanFile Pydantic model already validates basic constraints
    (date ranges, progress bounds, unique IDs, assignee references).
    This function can be extended for additional business logic validation.

    Args:
        plan: PlanFile to validate

    Returns:
        List of error messages; empty if plan is valid
    """
    errors: list[str] = []

    # Note: Most validation is already handled by Pydantic in models.py
    # This function exists as an extension point for additional rules

    return errors


def _validate_required_keys(data: dict) -> list[str]:
    missing_keys = REQUIRED_KEYS - set(data.keys())
    if not missing_keys:
        return []
    return [f"Missing required keys: {missing_keys}"]


def _validate_year(data: dict) -> list[str]:
    year = data.get("year")
    if year is None:
        return []
    if isinstance(year, int) and MIN_YEAR <= year <= MAX_YEAR:
        return []
    return [f"year must be 4-digit integer ({MIN_YEAR}-{MAX_YEAR})"]


def _validate_tasks_list(data: dict) -> list[str]:
    tasks = data.get("tasks")
    if tasks is None:
        return []
    if isinstance(tasks, list) and tasks:
        return []
    return ["tasks list must not be empty"]


def _validate_assignees(data: dict) -> list[str]:
    assignees = data.get("assignees")
    if not isinstance(assignees, list):
        return []

    assignee_ids = [assignee.get("id") for assignee in assignees if isinstance(assignee, dict)]
    if len(assignee_ids) == len(set(assignee_ids)):
        return []
    return ["assignee IDs must be unique"]


def _validate_tasks_and_references(data: dict) -> list[str]:
    tasks = data.get("tasks")
    if not isinstance(tasks, list):
        return []

    errors: list[str] = []
    task_ids = [task.get("id") for task in tasks if isinstance(task, dict)]
    if len(task_ids) != len(set(task_ids)):
        errors.append("task IDs must be unique")

    assignee_ids = {
        assignee.get("id") for assignee in data.get("assignees", []) if isinstance(assignee, dict)
    }
    for task in tasks:
        if not isinstance(task, dict):
            continue
        assignee_id = task.get("assignee_id")
        if assignee_id and assignee_id not in assignee_ids:
            errors.append(
                f"task '{task.get('id')}' references undefined assignee '{assignee_id}'"
            )

    return errors


def validate_plan_from_data(data: dict) -> list[str]:
    """Validate plan data dict and return errors before full deserialization.

    This is useful for providing detailed error messages about specific
    validation failures.

    Args:
        data: Dictionary of plan data to validate

    Returns:
        List of error messages; empty if valid
    """
    errors = _validate_required_keys(data)
    errors.extend(_validate_year(data))
    errors.extend(_validate_tasks_list(data))
    errors.extend(_validate_assignees(data))
    errors.extend(_validate_tasks_and_references(data))
    return errors
