# Data Model: Annual Plan Viewer

## Entity: PlanFile

- Description: 年間計画ファイルのルート。
- Fields:
  - `year`: int (e.g. 2026)
  - `project_name`: str
  - `timezone`: str (default `Asia/Tokyo`)
  - `assignees`: list[Assignee]
  - `tasks`: list[TaskItem]
- Validation Rules:
  - `year` is 4-digit integer.
  - `tasks` must not be empty.

## Entity: Assignee

- Description: 担当者メタ情報。
- Fields:
  - `id`: str (unique)
  - `display_name`: str
  - `role`: str | null
  - `color_hint`: str | null
- Validation Rules:
  - `id` must be unique in `assignees`.
  - `display_name` must be non-empty.

## Entity: TaskItem

- Description: タイムライン表示対象の個別タスク。
- Fields:
  - `id`: str (unique)
  - `title`: str
  - `assignee_id`: str
  - `start_date`: date
  - `end_date`: date
  - `progress`: int (0-100)
  - `category`: str | null
  - `note`: str | null
- Validation Rules:
  - `start_date <= end_date`.
  - `progress` in [0, 100].
  - `assignee_id` must reference existing `Assignee.id`.

## Entity: ProgressEvaluation

- Description: 今日基準で計算される進捗評価。
- Fields:
  - `task_id`: str
  - `expected_progress`: float
  - `actual_progress`: float
  - `delta`: float
  - `state`: ProgressState
- Derived From:
  - `TaskItem.start_date`, `TaskItem.end_date`, `TaskItem.progress`, `today`

## Enum: ProgressState

- `NotStarted`
- `Ahead`
- `OnTrack`
- `AtRisk`
- `Delayed`
- `Completed`

## View Model: TimelineRow

- Description: UIレンダリング用の行モデル。
- Fields:
  - `assignee_display`: str
  - `task_title`: str
  - `start_label`: str
  - `end_label`: str
  - `left_percent`: float
  - `width_percent`: float
  - `progress_state`: ProgressState
  - `progress_color_token`: str

## Relationships

- One `PlanFile` has many `Assignee`.
- One `PlanFile` has many `TaskItem`.
- One `TaskItem` belongs to one `Assignee` (via `assignee_id`).
- One `TaskItem` maps to one `ProgressEvaluation` at render time.

## State Transitions

- `NotStarted` -> `OnTrack`/`AtRisk`/`Ahead` once current date enters planned range.
- Any active state -> `Completed` when `progress >= 100`.
- `Ahead`/`OnTrack`/`AtRisk` can transition mutually as progress updates.
