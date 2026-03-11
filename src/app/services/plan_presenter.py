"""Plan data presentation service.

Transforms loaded PlanFile into presentation models ready for rendering.
Handles data enrichment, error handling, and view model construction.
"""

from datetime import date

from src.app.domain.models import PlanFile
from src.app.domain.timeline import prepare_timeline_rows


def prepare_plan_presentation(
    plan: PlanFile,
    today: date,
) -> dict:
    """Prepare complete plan data for UI presentation.

    Args:
        plan: Loaded and validated PlanFile
        today: Current date for progress evaluation

    Returns:
        Dictionary with presentation data ready for template rendering
    """
    timeline_rows = prepare_timeline_rows(plan, today)

    return {
        "year": plan.year,
        "project_name": plan.project_name,
        "timezone": plan.timezone,
        "assignees": plan.assignees,
        "timeline_rows": timeline_rows,
        "task_count": len(plan.tasks),
        "assignee_count": len(plan.assignees),
    }
