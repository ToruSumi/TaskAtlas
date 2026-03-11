"""Plan file validation logic.

Provides comprehensive validation of plan structure, rules, and constraints
beyond what Pydantic validation covers.
"""

from src.app.domain.models import PlanFile


def validate_plan(plan: PlanFile) -> list[str]:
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


def validate_plan_from_data(data: dict) -> list[str]:
    """Validate plan data dict and return errors before full deserialization.

    This is useful for providing detailed error messages about specific
    validation failures.

    Args:
        data: Dictionary of plan data to validate

    Returns:
        List of error messages; empty if valid
    """
    errors: list[str] = []

    # Check required top-level keys
    required_keys = {"year", "project_name", "assignees", "tasks"}
    missing_keys = required_keys - set(data.keys())
    if missing_keys:
        errors.append(f"Missing required keys: {missing_keys}")

    # Check year format
    if "year" in data:
        if not isinstance(data["year"], int) or not (1900 <= data["year"] <= 2100):
            errors.append("year must be 4-digit integer (1900-2100)")

    # Check tasks not empty
    if "tasks" in data:
        if not isinstance(data["tasks"], list) or len(data["tasks"]) == 0:
            errors.append("tasks list must not be empty")

    # Check assignees have unique IDs
    if "assignees" in data and isinstance(data["assignees"], list):
        assignee_ids = [a.get("id") for a in data["assignees"] if isinstance(a, dict)]
        if len(assignee_ids) != len(set(assignee_ids)):
            errors.append("assignee IDs must be unique")

    # Check tasks have unique IDs and valid assignee references
    if "tasks" in data and isinstance(data["tasks"], list):
        task_ids = [t.get("id") for t in data["tasks"] if isinstance(t, dict)]
        if len(task_ids) != len(set(task_ids)):
            errors.append("task IDs must be unique")

        assignee_ids_set = set(
            a.get("id") for a in data.get("assignees", []) if isinstance(a, dict)
        )
        for task in data["tasks"]:
            if isinstance(task, dict):
                assignee_id = task.get("assignee_id")
                if assignee_id and assignee_id not in assignee_ids_set:
                    errors.append(
                        f"task '{task.get('id')}' references undefined assignee '{assignee_id}'"
                    )

    return errors
