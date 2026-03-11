"""Timeline calculation and positioning logic.

Computes TimelineRow view models from TaskItems and ProgressEvaluations
for presentation layer rendering. Handles position calculation (left_percent,
width_percent) for timeline grid display.
"""

from collections.abc import Mapping
from datetime import date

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
) -> tuple[float, float]:
    """Calculate left and width percentages for timeline grid.

    Positions task within a 1-year timeline (Jan 1 - Dec 31 of given year).

    Args:
        task: TaskItem to position
        year: Year for timeline reference (Jan 1 - Dec 31)

    Returns:
        Tuple of (left_percent, width_percent) where 0-100 represents
        the 1-year calendar span
    """
    # Timeline spans Jan 1 to Dec 31 of the given year
    year_start = date(year, 1, 1)
    year_end = date(year, 12, 31)
    year_total_days = (year_end - year_start).days + 1

    # Clamp task dates to year range
    task_start = max(task.start_date, year_start)
    task_end = min(task.end_date, year_end)

    # Handle tasks entirely outside the year (should be rare but possible)
    if task_start > year_end or task_end < year_start:
        return 0.0, 0.0

    # Calculate left position from year start
    days_to_start = (task_start - year_start).days
    left_percent = (days_to_start / year_total_days) * 100.0

    # Calculate width from task span
    task_span_days = (task_end - task_start).days + 1
    width_percent = (task_span_days / year_total_days) * 100.0

    return left_percent, width_percent


def prepare_timeline_rows(
    plan: PlanFile,
    today: date,
) -> list[TimelineRow]:
    """Prepare timeline rows for rendering from plan and task data.

    Transforms PlanFile into TimelineRow view models for UI rendering.
    Computes progress states, colors, and positions.

    Args:
        plan: PlanFile with tasks and assignees
        today: Current date for progress evaluation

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
        left_percent, width_percent = calculate_timeline_positions(task, plan.year)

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
