"""Unit tests for configurable timeline start month behavior."""

from datetime import date

from src.app.domain.models import TaskItem
from src.app.domain.timeline import build_month_labels, calculate_timeline_positions


def test_build_month_labels_respects_configured_start_month():
    """Month labels should rotate based on the configured start month."""
    assert build_month_labels(4) == [
        "Apr",
        "May",
        "Jun",
        "Jul",
        "Aug",
        "Sep",
        "Oct",
        "Nov",
        "Dec",
        "Jan",
        "Feb",
        "Mar",
    ]


def test_calculate_timeline_positions_uses_configured_start_month():
    """Task positions should be computed within the configured 12-month range."""
    task = TaskItem(
        id="task_1",
        title="Fiscal Task",
        assignee_id="alice",
        start_date=date(2027, 1, 1),
        end_date=date(2027, 1, 31),
        progress=0,
    )

    left_percent, width_percent = calculate_timeline_positions(task, 2026, 4)

    assert 74.0 < left_percent < 76.0
    assert 8.0 < width_percent < 9.0


def test_calculate_timeline_positions_hides_tasks_outside_configured_range():
    """Tasks outside the configured timeline should not render a visible bar."""
    task = TaskItem(
        id="task_2",
        title="Outside Task",
        assignee_id="alice",
        start_date=date(2026, 3, 1),
        end_date=date(2026, 3, 31),
        progress=0,
    )

    assert calculate_timeline_positions(task, 2026, 4) == (0.0, 0.0)