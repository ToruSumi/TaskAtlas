"""Plan data presentation service.

Transforms loaded PlanFile into presentation models ready for rendering.
Handles data enrichment, error handling, and view model construction.
"""

from datetime import date

from src.app.domain.models import PlanFile
from src.app.domain.timeline import build_month_labels, prepare_timeline_rows


def prepare_plan_presentation(
    plan: PlanFile,
    today: date,
    timeline_start_month: int = 1,
) -> dict:
    """Prepare complete plan data for UI presentation.

    Args:
        plan: Loaded and validated PlanFile
        today: Current date for progress evaluation
        timeline_start_month: Start month for displayed 12-month timeline

    Returns:
        Dictionary with presentation data ready for template rendering
    """
    timeline_rows = prepare_timeline_rows(plan, today, timeline_start_month)

    return {
        "year": plan.year,
        "project_name": plan.project_name,
        "timezone": plan.timezone,
        "month_labels": build_month_labels(timeline_start_month),
        "assignees": plan.assignees,
        "timeline_rows": timeline_rows,
        "task_count": len(plan.tasks),
        "assignee_count": len(plan.assignees),
    }
