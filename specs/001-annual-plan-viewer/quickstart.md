# Quickstart: Annual Plan Viewer

## Prerequisites

- Python 3.12+
- uv installed

## 1. Install Dependencies

```bash
uv sync
```

## 2. Prepare Data File

Create `src/sample_data/annual_plan.yaml`:

```yaml
year: 2026
project_name: TaskAtlas
timezone: Asia/Tokyo
assignees:
  - id: toru
    display_name: Toru
  - id: sumi
    display_name: Sumi
tasks:
  - id: T-001
    title: Platform bootstrap
    assignee_id: toru
    start_date: 2026-01-10
    end_date: 2026-02-20
    progress: 100
  - id: T-002
    title: Timeline UI
    assignee_id: sumi
    start_date: 2026-02-21
    end_date: 2026-04-15
    progress: 60
```

## 3. Start App (On Demand)

```bash
uv run uvicorn src.app.main:app --reload
```

Open in browser:

- `http://127.0.0.1:8000/` (annual board)

## 4. Update Plan and Reload

1. Edit `annual_plan.yaml`
2. Trigger UI reload button or call reload endpoint
3. Confirm timeline/status colors update

## 5. Validate Quality Gates

```bash
uv run pytest --cov=src --cov-report=term-missing
uv run ruff check .
uv run ty check
```

## 6. Stop

- Stop server with `Ctrl+C`
