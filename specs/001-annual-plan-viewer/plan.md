# Implementation Plan: Annual Plan Viewer

**Branch**: `001-annual-plan-viewer` | **Date**: 2026-03-11 | **Spec**: `/specs/001-annual-plan-viewer/spec.md`
**Input**: Feature specification from `/specs/001-annual-plan-viewer/spec.md`

**Note**: This template is filled in by the `/speckit.plan` command. See `.specify/templates/plan-template.md` for the execution workflow.

## Summary

テキストファイルで管理された年間計画データを、ブラウザで見やすく可視化する
オンデマンド起動型のWebアプリを構築する。Python中心のモダン構成として
FastAPI + Jinja2 + htmx + Tailwind CSS を採用し、担当者行と右側タイムライン、
今日基準の進捗色分け、再読み込み反映を実現する。

## Technical Context

<!--
  ACTION REQUIRED: Replace the content in this section with the technical details
  for the project. The structure here is presented in advisory capacity to guide
  the iteration process.
-->

**Language/Version**: Python 3.12
**Primary Dependencies**: FastAPI, Uvicorn, Pydantic v2, Jinja2, htmx, Tailwind CSS, python-dateutil
**Storage**: Version-controlled text files (YAML), no mandatory RDBMS
**Testing**: pytest, pytest-cov, httpx (integration), snapshot-style rendering assertions
**Target Platform**: Linux/macOS local environment, modern desktop browsers (Chrome/Edge/Firefox/Safari latest)
**Project Type**: Web application (Python backend + server-rendered frontend)
**Performance Goals**: 100 task itemsで初期表示5秒以内、通常操作(再読み込み)2秒以内
**Constraints**: 常駐前提なし、ローカル起動で完結、入力フォーマット不正時は人が修正可能なエラーを返す
**Scale/Scope**: 1プロジェクトあたり年間1データセット、~300タスク/年、同時利用1-5人想定

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

- [x] Confirms Python project workflow is managed with uv (install, lock, run commands).
- [x] Defines pytest strategy for unit/integration tests tied to user stories.
- [x] States C0 coverage target and any known justified gaps.
- [x] Includes ruff lint/readability gate in validation steps.
- [x] Includes ty type-annotation/type-check gate in validation steps.
- [x] Ensures every planned task maps to spec requirements or user stories.

Gate Result (Pre-Design): PASS

## Project Structure

### Documentation (this feature)

```text
specs/001-annual-plan-viewer/
├── plan.md              # This file (/speckit.plan command output)
├── research.md          # Phase 0 output (/speckit.plan command)
├── data-model.md        # Phase 1 output (/speckit.plan command)
├── quickstart.md        # Phase 1 output (/speckit.plan command)
├── contracts/           # Phase 1 output (/speckit.plan command)
└── tasks.md             # Phase 2 output (/speckit.tasks command - NOT created by /speckit.plan)
```

### Source Code (repository root)
<!--
  ACTION REQUIRED: Replace the placeholder tree below with the concrete layout
  for this feature. Delete unused options and expand the chosen structure with
  real paths (e.g., apps/admin, packages/something). The delivered plan must
  not include Option labels.
-->

```text
src/
├── app/
│   ├── main.py
│   ├── config.py
│   ├── api/
│   │   ├── routes_web.py
│   │   └── routes_api.py
│   ├── domain/
│   │   ├── models.py
│   │   ├── progress.py
│   │   └── timeline.py
│   ├── services/
│   │   ├── plan_loader.py
│   │   ├── plan_validator.py
│   │   └── plan_presenter.py
│   ├── templates/
│   │   ├── base.html
│   │   ├── annual_board.html
│   │   └── partials/
│   └── static/
│       ├── css/
│       └── js/
└── sample_data/
  └── annual_plan.yaml

tests/
├── unit/
│   ├── test_progress.py
│   ├── test_timeline.py
│   └── test_validator.py
├── integration/
│   ├── test_web_view.py
│   └── test_reload_flow.py
└── contract/
  └── test_plan_api_contract.py
```

**Structure Decision**: Web application structureを採用。バックエンド/フロントの責務は
`src/app` 配下で分離し、ドメインロジックを `domain` と `services` に分けて拡張容易性を確保する。

## Phase 0: Research Output

- See `/specs/001-annual-plan-viewer/research.md`.
- All previously unknowns are resolved (file format, UI rendering model, status color rule, startup model).

## Phase 1: Design Output

- Data model: `/specs/001-annual-plan-viewer/data-model.md`
- Contracts: `/specs/001-annual-plan-viewer/contracts/plan-viewer.openapi.yaml`
- Quickstart: `/specs/001-annual-plan-viewer/quickstart.md`

## Post-Design Constitution Check

- [x] uv workflow remains the single dependency/runtime interface.
- [x] pytest strategy includes unit, integration, and contract coverage paths.
- [x] C0 100% target recorded; acceptable temporary gap limited to UI template branches.
- [x] ruff gate included in validation commands.
- [x] ty gate included in validation commands.
- [x] Design artifacts map back to FRs and User Stories.

Gate Result (Post-Design): PASS

## Validation Commands

```bash
uv sync
uv run pytest --cov=src --cov-report=term-missing
uv run ruff check .
uv run ty check
```

## Complexity Tracking

> **Fill ONLY if Constitution Check has violations that must be justified**

| Violation | Why Needed | Simpler Alternative Rejected Because |
|-----------|------------|-------------------------------------|
| None | N/A | N/A |
