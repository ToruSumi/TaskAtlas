"""Domain models for Annual Plan Viewer.

This module contains Pydantic v2 models representing the core entities
used throughout the application, including validation rules from data-model.md.
"""

from datetime import date
from enum import Enum

from pydantic import BaseModel, Field, field_validator


class ProgressState(str, Enum):
    """Enumeration of progress states based on today's date and actual progress.

    States derived from expected vs actual progress comparison per research.md Decision 3.
    """

    NOT_STARTED = "not_started"
    AHEAD = "ahead"
    ON_TRACK = "on_track"
    AT_RISK = "at_risk"
    DELAYED = "delayed"
    COMPLETED = "completed"


class Assignee(BaseModel):
    """Assignee information.

    Attributes:
        id: Unique identifier for the assignee
        display_name: Name to display in UI
        role: Optional role designation
        color_hint: Optional color token for UI rendering
    """

    id: str = Field(..., description="Unique identifier")
    display_name: str = Field(..., description="Display name")
    role: str | None = Field(default=None, description="Optional role")
    color_hint: str | None = Field(default=None, description="Optional color token")

    @field_validator("display_name")
    @classmethod
    def display_name_not_empty(cls, v: str) -> str:
        """Validate display_name is not empty."""
        if not v or not v.strip():
            raise ValueError("display_name must be non-empty")
        return v.strip()


class TaskItem(BaseModel):
    """Individual task in the annual plan.

    Attributes:
        id: Unique task identifier
        title: Task title
        assignee_id: Reference to Assignee.id
        start_date: Task start date
        end_date: Task end date
        progress: Progress percentage (0-100)
        category: Optional category
        note: Optional note
    """

    id: str = Field(..., description="Unique task identifier")
    title: str = Field(..., description="Task title")
    assignee_id: str = Field(..., description="Reference to Assignee.id")
    start_date: date = Field(..., description="Task start date")
    end_date: date = Field(..., description="Task end date")
    progress: int = Field(default=0, ge=0, le=100, description="Progress 0-100%")
    category: str | None = Field(default=None, description="Optional category")
    note: str | None = Field(default=None, description="Optional note")

    @field_validator("end_date")
    @classmethod
    def end_date_after_start(cls, v: date, info) -> date:
        """Validate end_date >= start_date."""
        if "start_date" in info.data and v < info.data["start_date"]:
            raise ValueError("end_date must be >= start_date")
        return v


class ProgressEvaluation(BaseModel):
    """Evaluation of task progress relative to today's date.

    Computed at render time based on TaskItem and today's date.

    Attributes:
        task_id: Reference to TaskItem.id
        expected_progress: Expected % complete at today's date
        actual_progress: Actual % complete from TaskItem.progress
        delta: actual_progress - expected_progress
        state: Classified ProgressState
    """

    task_id: str = Field(..., description="Reference to TaskItem.id")
    expected_progress: float = Field(..., ge=0, le=100, description="Expected %")
    actual_progress: float = Field(..., ge=0, le=100, description="Actual %")
    delta: float = Field(..., description="Actual - Expected")
    state: ProgressState = Field(..., description="Classified state")


class TimelineRow(BaseModel):
    """View model for rendering timeline row in UI.

    Computed from TaskItem and ProgressEvaluation for presentation.

    Attributes:
        task_id: Reference to TaskItem.id
        assignee_display: Assignee display name from UI
        task_title: Task title
        start_label: Formatted start date label
        end_label: Formatted end date label
        left_percent: Left position % in timeline (0-100)
        width_percent: Width % in timeline (0-100)
        progress_state: Classified progress state
        progress_color_token: Tailwind CSS color class for progress state
    """

    task_id: str = Field(..., description="Reference to TaskItem.id")
    assignee_display: str = Field(..., description="Assignee display name")
    task_title: str = Field(..., description="Task title")
    start_label: str = Field(..., description="Formatted start date")
    end_label: str = Field(..., description="Formatted end date")
    left_percent: float = Field(..., ge=0, le=100, description="Left position %")
    width_percent: float = Field(..., ge=0, le=100, description="Width %")
    progress_state: ProgressState = Field(..., description="Progress state")
    progress_color_token: str = Field(..., description="Tailwind CSS color class")


class PlanFile(BaseModel):
    """Root entity of annual plan containing all tasks and assignees.

    This is the top-level structure loaded from YAML files.

    Attributes:
        year: 4-digit year for plan scope
        project_name: Project name
        timezone: Timezone string (default Asia/Tokyo)
        assignees: List of assignees
        tasks: List of tasks
    """

    year: int = Field(..., ge=1900, le=2100, description="4-digit year")
    project_name: str = Field(..., description="Project name")
    timezone: str = Field(default="Asia/Tokyo", description="Timezone")
    assignees: list[Assignee] = Field(default_factory=list, description="Assignees")
    tasks: list[TaskItem] = Field(default_factory=list, description="Tasks")

    @field_validator("tasks")
    @classmethod
    def tasks_not_empty(cls, v: list[TaskItem]) -> list[TaskItem]:
        """Validate tasks list is not empty."""
        if not v:
            raise ValueError("tasks must not be empty")
        return v

    @field_validator("assignees")
    @classmethod
    def unique_assignee_ids(cls, v: list[Assignee]) -> list[Assignee]:
        """Validate assignee IDs are unique."""
        ids = [a.id for a in v]
        if len(ids) != len(set(ids)):
            raise ValueError("assignee IDs must be unique")
        return v

    @field_validator("tasks")
    @classmethod
    def unique_task_ids(cls, v: list[TaskItem]) -> list[TaskItem]:
        """Validate task IDs are unique."""
        ids = [t.id for t in v]
        if len(ids) != len(set(ids)):
            raise ValueError("task IDs must be unique")
        return v

    @field_validator("tasks")
    @classmethod
    def task_assignees_exist(cls, v: list[TaskItem], info) -> list[TaskItem]:
        """Validate all task assignee_ids reference existing assignees."""
        if "assignees" not in info.data:
            return v
        assignee_ids = {a.id for a in info.data["assignees"]}
        for task in v:
            if task.assignee_id not in assignee_ids:
                raise ValueError(
                    f"task '{task.id}' references undefined assignee '{task.assignee_id}'"
                )
        return v
