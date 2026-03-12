"""Timeline calculation and positioning logic.

Computes TimelineRow view models from TaskItems and ProgressEvaluations
for presentation layer rendering. Handles position calculation (left_percent,
width_percent) for timeline grid display.
"""

from calendar import month_abbr
from collections.abc import Mapping
from datetime import date, timedelta

from src.app.domain.models import (
    Assignee,
    PlanFile,
    TaskItem,
    TimelineRow,
)
from src.app.domain.progress import (
    calculate_progress_state,
    progress_state_to_color,
)


def calculate_timeline_positions(
    task: TaskItem,
    year: int,
    start_month: int = 1,
) -> tuple[float, float]:
    """Calculate left and width percentages for timeline grid.

    Positions task within a 12-month timeline starting from the configured month.

    Args:
        task: TaskItem to position
        year: Start year for timeline reference
        start_month: Start month for timeline reference (1-12)

    Returns:
        Tuple of (left_percent, width_percent) where 0-100 represents
        the configured 12-month span
    """
    timeline_start, timeline_end = get_timeline_bounds(year, start_month)
    timeline_total_days = (timeline_end - timeline_start).days + 1

    # Clamp task dates to the configured timeline range
    task_start = max(task.start_date, timeline_start)
    task_end = min(task.end_date, timeline_end)

    # Handle tasks entirely outside the timeline (should be rare but possible)
    if task_start > timeline_end or task_end < timeline_start:
        return 0.0, 0.0

    # Calculate left position from timeline start
    days_to_start = (task_start - timeline_start).days
    left_percent = (days_to_start / timeline_total_days) * 100.0

    # Calculate width from task span
    task_span_days = (task_end - task_start).days + 1
    width_percent = (task_span_days / timeline_total_days) * 100.0

    return left_percent, width_percent


def get_timeline_bounds(year: int, start_month: int) -> tuple[date, date]:
    """Return inclusive start and end dates for a 12-month timeline."""
    timeline_start = date(year, start_month, 1)
    next_period_start = date(year + 1, start_month, 1)
    timeline_end = next_period_start - timedelta(days=1)
    return timeline_start, timeline_end


def build_month_labels(start_month: int) -> list[str]:
    """Build month labels for the configured 12-month timeline."""
    return [month_abbr[((start_month - 1 + offset) % 12) + 1] for offset in range(12)]


def prepare_timeline_rows(
    plan: PlanFile,
    today: date,
    start_month: int = 1,
) -> list[TimelineRow]:
    """Prepare timeline rows for rendering from plan and task data.

    Transforms PlanFile into TimelineRow view models for UI rendering.
    Computes progress states, colors, and positions.

    Args:
        plan: PlanFile with tasks and assignees
        today: Current date for progress evaluation
        start_month: Start month for the displayed 12-month timeline

    Returns:
        List of TimelineRow objects sorted by assignee then task
    """
    # Build assignee lookup map
    assignee_map: Mapping[str, Assignee] = {a.id: a for a in plan.assignees}

    rows: list[TimelineRow] = []

    for task in plan.tasks:
        # Get assignee
        assignee = assignee_map.get(task.assignee_id)
        if not assignee:
            # Should not happen due to PlanFile validation, but handle gracefully
            continue

        # Calculate progress evaluation
        eval_ = calculate_progress_state(task, today)

        # Calculate timeline positions
        left_percent, width_percent = calculate_timeline_positions(task, plan.year, start_month)

        # Get color token for progress state
        color_token = progress_state_to_color(eval_.state)

        # Format date labels
        start_label = task.start_date.strftime("%Y-%m-%d")
        end_label = task.end_date.strftime("%Y-%m-%d")

        # Create timeline row
        row = TimelineRow(
            task_id=task.id,
            assignee_display=assignee.display_name,
            task_title=task.title,
            start_label=start_label,
            end_label=end_label,
            left_percent=left_percent,
            width_percent=width_percent,
            progress_state=eval_.state,
            progress_color_token=color_token,
        )

        rows.append(row)

    # Sort by assignee display name then task title for consistent ordering
    rows.sort(key=lambda r: (r.assignee_display, r.task_title))

    return rows
