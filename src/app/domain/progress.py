"""Progress calculation logic for task evaluation.

Implements the progress classification rule from research.md Decision 3:
compares expected progress (based on today's date in task timeline) against
actual progress (from TaskItem.progress) to determine ProgressState.
"""

from datetime import date

from src.app.domain.models import (
    ProgressEvaluation,
    ProgressState,
    TaskItem,
)


def calculate_progress_state(
    task: TaskItem,
    today: date,
) -> ProgressEvaluation:
    """Calculate progress evaluation for a task relative to today's date.

    Implements the rule from research.md:
    - expected_progress = clamp(((today - start) / (end - start)) * 100, 0, 100)
    - delta = actual_progress - expected_progress
    - if actual >= 100: Completed
    - else if delta >= 10: Ahead
    - else if delta >= -10: OnTrack
    - else if delta >= -25: AtRisk
    - else: Delayed

    Args:
        task: TaskItem to evaluate
        today: Current date for time-based comparison

    Returns:
        ProgressEvaluation with computed state and deltas
    """
    # Clamp today to task date range for expected progress calculation
    if today < task.start_date:
        expected_progress = 0.0
    elif today > task.end_date:
        expected_progress = 100.0
    else:
        # Calculate expected progress based on elapsed portion of timeline
        total_days = (task.end_date - task.start_date).days + 1
        elapsed_days = (today - task.start_date).days
        expected_progress = min(
            100.0,
            max(0.0, (elapsed_days / total_days) * 100.0),
        )

    actual_progress = float(task.progress)
    delta = actual_progress - expected_progress

    # Classify state based on delta thresholds
    if actual_progress >= 100.0:
        state = ProgressState.COMPLETED
    elif delta >= 10:
        state = ProgressState.AHEAD
    elif delta >= -10:
        state = ProgressState.ON_TRACK
    elif delta >= -25:
        state = ProgressState.AT_RISK
    else:
        state = ProgressState.DELAYED

    return ProgressEvaluation(
        task_id=task.id,
        expected_progress=expected_progress,
        actual_progress=actual_progress,
        delta=delta,
        state=state,
    )


def progress_state_to_color(state: ProgressState) -> str:
    """Map ProgressState to Tailwind CSS color class.

    Args:
        state: ProgressState to map

    Returns:
        Tailwind CSS class string for rendering
    """
    mapping = {
        ProgressState.NOT_STARTED: "bg-gray-300 text-gray-800",
        ProgressState.AHEAD: "bg-blue-400 text-white",
        ProgressState.ON_TRACK: "bg-green-500 text-white",
        ProgressState.AT_RISK: "bg-orange-400 text-white",
        ProgressState.DELAYED: "bg-red-500 text-white",
        ProgressState.COMPLETED: "bg-emerald-600 text-white",
    }
    return mapping.get(state, "bg-gray-400 text-white")
