# TaskAtlas Development Guidelines

Auto-generated from all feature plans. Last updated: 2026-03-11

## Active Technologies
- Python 3.12 (uv 管理), 実行環境 Python 3.13.7 + fastapi, uvicorn, pydantic v2, pydantic-settings, jinja2, pyyaml, python-dateutil（すべて uv 管理済み。追加ライブラリ不要） (002-taskbar-detail-fiscal-start)
- YAML ファイル（src/sample_data/annual_plan.yaml） (002-taskbar-detail-fiscal-start)

- Python 3.12 + FastAPI, Uvicorn, Pydantic v2, Jinja2, htmx, Tailwind CSS, python-dateutil (001-annual-plan-viewer)

## Project Structure

```text
src/app/
tests/
specs/
```

## Commands

uv sync
uv run pytest --cov=src --cov-report=term-missing
uv run ruff check .
uv run ty check

## Code Style

Python 3.12: Follow standard conventions

## Recent Changes
- 002-taskbar-detail-fiscal-start: Added Python 3.12 (uv 管理), 実行環境 Python 3.13.7 + fastapi, uvicorn, pydantic v2, pydantic-settings, jinja2, pyyaml, python-dateutil（すべて uv 管理済み。追加ライブラリ不要）

- 001-annual-plan-viewer: Added Python 3.12 + FastAPI, Uvicorn, Pydantic v2, Jinja2, htmx, Tailwind CSS, python-dateutil

<!-- MANUAL ADDITIONS START -->
<!-- MANUAL ADDITIONS END -->
