---
description: "Task list for Annual Plan Viewer feature implementation"
references: ["spec.md", "plan.md", "research.md", "data-model.md", "contracts/"]
---

# Tasks: Annual Plan Viewer

**Input**: Design documents from `/specs/001-annual-plan-viewer/`
**Prerequisites**: plan.md, spec.md (user stories P1/P2/P3), research.md, data-model.md, contracts/plan-viewer.openapi.yaml
**Tests**: pytest-based tests REQUIRED for all behavior changes and user stories

**Organization**: Tasks grouped by user story to enable independent implementation, testing, and deployment of each story.

---

## Phase 1: Setup (Shared Infrastructure)

**Purpose**: Project initialization and basic structure
**Duration**: 1-2 hours
**Completion Gate**: All dependencies installed, pytest/ruff/ty configured, project structure ready

- [ ] T001 Create project structure per plan.md layout (`src/app/`, `src/sample_data/`, `tests/unit/`, `tests/integration/`, `tests/contract/`)
- [ ] T002 Initialize Python project with `uv init` and create pyproject.toml with FastAPI, Uvicorn, Pydantic v2, Jinja2, htmx, Tailwind CSS, python-dateutil, pytest, pytest-cov, httpx dependencies
- [ ] T003 [P] Configure ruff.toml with strict readability rules and add lint command to pyproject.toml
- [ ] T004 [P] Configure type checking baseline (py.typed marker) and add ty check command to pyproject.toml
- [ ] T005 [P] Configure pytest with `pytest.ini` or pyproject.toml, set coverage reporting to `--cov=src`, add coverage.xml output

**Checkpoint**: `uv sync`, `uv run pytest`, `uv run ruff check`, and `uv run ty check` all succeed

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: Core infrastructure that MUST complete before ANY user story implementation. All 3 user stories depend on these models, services, and utilities.

**⚠️ CRITICAL**: No user story work can begin until Phase 2 is complete

- [ ] T006 [P] Implement YAML plan file loader in `src/app/services/plan_loader.py` with functions to read, parse, and deserialize PlanFile from `src/sample_data/annual_plan.yaml`
- [ ] T007 [P] Implement YAML plan validator in `src/app/services/plan_validator.py` with validation rules for PlanFile structure, TaskItem date ranges (start_date <= end_date), progress bounds (0-100), unique IDs, and assignee references
- [ ] T008 [P] Create ProgressState enum in `src/app/domain/models.py`: `NotStarted`, `Ahead`, `OnTrack`, `AtRisk`, `Delayed`, `Completed`
- [ ] T009 [P] Implement progress calculation rule in `src/app/domain/progress.py` with function `calculate_progress_state(task: TaskItem, today: date) -> ProgressEvaluation` using research.md Decision 3 formula (expected vs actual delta comparison)
- [ ] T010 [P] Create domain models in `src/app/domain/models.py`: Pydantic v2 models for PlanFile, Assignee, TaskItem, ProgressEvaluation, TimelineRow with full type annotations and validation rules from data-model.md
- [ ] T011 [P] Implement timeline calculation service in `src/app/domain/timeline.py` with function to compute TimelineRow view models (left_percent, width_percent position calculation, progress_state mapping)
- [ ] T012 Create FastAPI application config in `src/app/config.py` with settings for timezone (default Asia/Tokyo), data directory path, and environment variables
- [ ] T013 Initialize FastAPI app in `src/app/main.py` with basic lifespan context manager for startup/shutdown

**Checkpoint**: All domain models load successfully, validators reject invalid data, progress rule calculates correctly, timeline positions are accurate. Foundation ready - user story implementation can now begin in parallel.

---

## Phase 3: User Story 1 - 1年計画の可視化 (Priority: P1) 🎯 MVP

**Goal**: Display one-year annual planning scope with assignee-by-row layout and right-side timeline visualization. Users can immediately see full project scope, task durations, and team assignments.

**Independent Test**: Load valid YAML plan file → Display renders one-year timeline with all assignees in rows, each row shows assigned tasks with correct date ranges, visual representation matches data structure

**Acceptance Scenarios**:
1. Given valid annual plan file exists, When user opens web page, Then 1-year planning scope displays in month-unit columns
2. Given multiple assignees with assigned tasks, When plan displays, Then each row shows assignee name and their assigned task durations on timeline

### Tests for User Story 1 (REQUIRED - Write BEFORE implementation) ✅

- [ ] T014 [P] [US1] Contract test for GET / endpoint in `tests/contract/test_plan_viewer_contract.py`: verify endpoint exists, returns 200, returns valid HTML content type
- [ ] T015 [P] [US1] Integration test for annual plan display in `tests/integration/test_annual_plan_display.py`: load sample YAML → render page → verify HTML contains all assignee names, all task titles, correct date range months

### Implementation for User Story 1

- [ ] T016 [P] [US1] Create PlanPresenter service in `src/app/services/plan_presenter.py` with method `prepare_timeline_rows(plan: PlanFile) -> list[TimelineRow]` to transform loaded plan into renderable timeline rows
- [ ] T017 [P] [US1] Create Jinja2 templates: `src/app/templates/base.html` (layout, head, body structure) and `src/app/templates/annual_board.html` (timeline grid, month headers, assignee rows, task bars)
- [ ] T018 [US1] Create Tailwind CSS setup in `src/app/static/css/` with theme tokens for colors (progress states, timeline grid), typography, and responsive layout (depends on T017)
- [ ] T019 [US1] Implement web route in `src/app/api/routes_web.py`: `GET /` renders annual_board.html with timeline data using PlanPresenter service, handles YAML load errors gracefully
- [ ] T020 [US1] Implement static file serving (CSS, JS) middleware in `src/app/main.py`, add Jinja2 template directory configuration
- [ ] T021 [US1] Add logging for page render operations in `src/app/api/routes_web.py` (plan load time, presentation prep time, template render time)
- [ ] T022 [US1] Run quality gates for US1: pytest on `tests/contract/test_plan_viewer_contract.py` and `tests/integration/test_annual_plan_display.py` must pass, ruff check must pass, ty check must pass, record results in `docs/qa-gates/us1-gates.md`

**Checkpoint**: User Story 1 complete and independently testable. `uv run uvicorn src.app.main:app --reload` starts server, opening http://localhost:8000 displays full year timeline with all assignees and tasks. Can view, stop server, modify YAML, restart.

---

## Phase 4: User Story 2 - 今日時点の進捗の色分け把握 (Priority: P2)

**Goal**: Classify each task into progress state (NotStarted, Ahead, OnTrack, AtRisk, Delayed, Completed) based on today's date and actual progress %. Display with clearly distinguishable colors so project leads can immediately spot problems.

**Independent Test**: Prepare multiple tasks with different progress values and date ranges covering today → Render board → Verify each task displays correct progress state color matching rule: expected vs actual delta classification

**Acceptance Scenarios**:
1. Given tasks with progress data and today's date, When plan renders, Then tasks are color-coded: delayed (red), at-risk (orange), on-track (green), ahead (blue), not-started (gray), complete (checkmark)
2. Given a completed task (progress >= 100), When displayed, Then shows completion indicator regardless of date

### Tests for User Story 2 (REQUIRED - Write BEFORE implementation) ✅

- [ ] T023 [P] [US2] Unit test for progress rule in `tests/unit/test_progress_calculation.py`: test all 6 state transitions with sample task/date combinations, verify delta thresholds (±10, ±25) work correctly
- [ ] T024 [P] [US2] Integration test for color display in `tests/integration/test_progress_colors.py`: load plan with mixed progress tasks → verify HTML contains correct CSS classes/color tokens for each progress state

### Implementation for User Story 2

- [ ] T025 [P] [US2] Create color token mapping in `src/app/domain/progress.py`: function `progress_state_to_color(state: ProgressState) -> str` returns Tailwind CSS class/token for each state
- [ ] T026 [P] [US2] Add progress state computation to PlanPresenter in `src/app/services/plan_presenter.py`: enhance `prepare_timeline_rows()` to compute `ProgressEvaluation` for each task using today's date
- [ ] T027 [US2] Update `src/app/templates/annual_board.html` to: render task bars with `progress_state` CSS class from color tokens, add inline legend showing all 6 states with their colors and meanings
- [ ] T028 [US2] Add unit tests to validate progress rule in `tests/unit/test_progress_calculation.py`: verify all edge cases (start date = today, end date = today, progress exactly at boundaries)
- [ ] T029 [US2] Update route handler in `src/app/api/routes_web.py` to pass today's date context (timezone-aware) to PlanPresenter
- [ ] T030 [US2] Run quality gates for US2: pytest on unit tests must pass (coverage 100% for progress.py), pytest on integration tests must pass, ruff check must pass, ty check must pass, compare render performance (5s target for 100 tasks), record results in `docs/qa-gates/us2-gates.md`

**Checkpoint**: User Story 2 complete. Board now displays with color-coded progress indicators. P1+P2 can be viewed together showing both layout and status visualization. Q: "Is the delayed task showing red?" A: Yes, and project lead can instantly spot it.

---

## Phase 5: User Story 3 - テキストファイル運用での更新反映 (Priority: P3)

**Goal**: Support development workflow where team edits plan YAML file in Git, commits changes, then reloads in running app without restarting. Enables diff-based planning and easy audit trail.

**Independent Test**: Start app → Modify YAML file (add task, change progress, update date) → Trigger reload action → Page reflects changes without server restart

**Acceptance Scenarios**:
1. Given plan file is updated and saved, When user clicks reload button, Then page updates with latest data without full page refresh
2. Given app is running, When YAML file is modified externally, When reload is triggered, Then app loads updated file and displays new state

### Tests for User Story 3 (REQUIRED - Write BEFORE implementation) ✅

- [ ] T031 [P] [US3] Integration test for file reload flow in `tests/integration/test_file_reload.py`: start app → call POST /api/plan/reload → verify 200 response with task count, verify subsequent GET / shows updated data
- [ ] T032 [P] [US3] Contract test for POST /api/plan/reload endpoint in `tests/contract/test_reload_contract.py`: verify endpoint exists, returns JSON with {status, loadedTasks} schema, handles file not found gracefully

### Implementation for User Story 3

- [ ] T033 [P] [US3] Implement API reload endpoint in `src/app/api/routes_api.py`: `POST /api/plan/reload` → re-read YAML file → re-validate → re-present → return `{status: "ok", loadedTasks: count}` or error with details
- [ ] T034 [P] [US3] Add htmx reload trigger to `src/app/templates/annual_board.html`: button with `hx-post="/api/plan/reload"` to call endpoint and swap board content with refreshed timeline
- [ ] T035 [US3] Add file change detection and error handling to `routes_api.py`: catch validation errors when reloading, return 422 with actionable error message pointing to YAML syntax issue (supports FR-009)
- [ ] T036 [US3] Update `src/app/main.py` to support on-demand startup: verify app can start when called, load data, display, and shut down cleanly without background processes (supports FR-008)
- [ ] T037 [US3] Add performance tracking to reload endpoint: measure file read + validation + presentation time, target 2s reload per research.md
- [ ] T038 [US3] Run quality gates for US3: pytest on integration and contract tests must pass, ruff check must pass, ty check must pass, record results in `docs/qa-gates/us3-gates.md`

**Checkpoint**: User Story 3 complete. Full workflow tested: edit YAML → commit → run app → click reload → see updates. All 3 user stories working independently and together. MVP is production-ready for priority 1 use case, extensible for higher priorities.

---

## Phase 6: Polish & Cross-Cutting Concerns

**Purpose**: Improvements affecting multiple user stories, quality gates, documentation, and performance validation

- [ ] T039 [P] Create `src/sample_data/annual_plan.yaml` with realistic test data: 2026 project year, ~10 realistic TaskAtlas project tasks, 2-3 assignees with overlapping tasks, various progress states demonstrated (0%, 25%, 50%, 75%, 100%, overdue)
- [ ] T040 [P] Implement comprehensive error handling in `src/app/services/plan_validator.py`: catch all validation errors, format actionable messages (e.g., "Line 37: task_id 'task_05' references undefined assignee 'unknown_id'"), add error display partial in templates
- [ ] T041 [P] Create API error schema and update `src/app/api/routes_api.py`: all endpoints return consistent error response format with status code, message, details array
- [ ] T042 Create contract tests for all HTTP endpoints in `tests/contract/test_plan_api_contract.py`: GET /, GET /api/plan, POST /api/plan/reload with OpenAPI schema validation
- [ ] T043 Add unit tests for domain models in `tests/unit/test_models.py`: Pydantic validation for PlanFile, Assignee, TaskItem roundtrip serialization, edge cases
- [ ] T044 Add unit tests for timeline calculation in `tests/unit/test_timeline_calculation.py`: position calculations for month boundaries, overlapping tasks, year boundaries
- [ ] T045 Add unit tests for validator in `tests/unit/test_validator.py`: test all validation rules (unique IDs, date ranges, progress bounds, timezone parsing)
- [ ] T046 [P] Coverage gap closure: run pytest with coverage report targeting → identify < 100% branches in domain/ and services/, add unit tests to reach 100% C0 for non-UI code
- [ ] T047 Run final ruff check: `uv run ruff check .` on entire codebase, verify all readability rules pass
- [ ] T048 Run final ty check: `uv run ty check` on all src/ files and test files with type annotations, verify no type errors remain
- [ ] T049 Performance validation: run app with sample_data/annual_plan.yaml (100+ tasks if available), measure initial page display time, verify <= 5 seconds per SC-002
- [ ] T050 Performance validation: render board, modify YAML with 10 new tasks, trigger reload, measure response time, verify <= 2 seconds per SC-002
- [ ] T051 Run complete quickstart validation: `uv sync` → create sample_data → `uv run uvicorn` → open browser → add 5 tasks to YAML → reload → verify display updates → stop server → verify clean shutdown
- [ ] T052 Update `specs/001-annual-plan-viewer/quickstart.md` with: actual verified commands, screenshots of rendered board (if possible), troubleshooting section for common YAML errors

**Checkpoint**: All quality gates passing, full test coverage achieved, documentation complete, performance targets met, quickstart validated on clean system.

---

## Dependencies & Execution Strategy

### Phase Dependencies

```
Phase 1 (Setup)
    ↓
Phase 2 (Foundational) ← BLOCKS all stories
    ↓
Phase 3 (US1-P1) ─┐
Phase 4 (US2-P2) ─┼─ Can proceed in parallel after Phase 2
Phase 5 (US3-P3) ─┘
    ↓
Phase 6 (Polish)
```

### User Story Independence

- **User Story 1 (P1)**: MVP core - annual visibility via readable board
  - Can deploy alone to validate layout and date rendering
  - Provides foundation for P2 and P3 feature additions

- **User Story 2 (P2)**: Risk visualization enhancement
  - Depends on US1 UI structure but can be styled/colored independently
  - Adds real-time issue detection to P1 view

- **User Story 3 (P3)**: Developer experience enhancement
  - Depends on US1/US2 existing but adds no new visual elements
  - Pure workflow improvement (reload vs restart)

### Parallel Opportunities

**Phase 1 Setup**: All [P] tasks (T003, T004, T005) can run in parallel once T002 completes
```bash
T002 (init uv + dependencies)
  ├─→ T003 [P] (ruff config)
  ├─→ T004 [P] (ty config)
  └─→ T005 [P] (pytest config)
```

**Phase 2 Foundational**: All [P] model/service tasks (T006-T011) can develop in parallel
```bash
T013 (app init) ← BLOCKS
  ├─→ T006 [P] (plan loader)
  ├─→ T007 [P] (validator)
  ├─→ T008 [P] (ProgressState enum)
  ├─→ T009 [P] (progress rule)
  ├─→ T010 [P] (domain models)
  └─→ T011 [P] (timeline calc)
```

**Phase 3 US1**: Tests and models can develop in parallel
```bash
T014 [P] (contract test) ─┐
T015 [P] (integration test) ⟶ T016-T022 (implementation)
```

**Phase 4 US2**: Tests first, then implementations can parallelize
```bash
T023 [P] (unit test) ─┐
T024 [P] (integration) ⟶ T025-T030 (implementation)
```

**Phase 5 US3**: Similar test-first pattern
```bash
T031 [P] (integration) ─┐
T032 [P] (contract) ⟶ T033-T038 (implementation)
```

**Phase 6 Polish**: All [P] tasks independent
```bash
T039, T040, T041, T043, T044, T045, T046, T047 can all proceed in parallel on separate files
```

### Recommended Execution for Solo Developer

```
1. Complete Phase 1: uv + pytest + ruff + ty setup (2h)
2. Complete Phase 2: models + services sequentially (4h)
3. Complete Phase 3: US1 tests-first, then implementation (6h) ← Stop here for MVP validation
4. Complete Phase 4: US2 tests-first, then implementation (4h)
5. Complete Phase 5: US3 tests-first, then implementation (3h)
6. Complete Phase 6: polish + gates (4h)
Total: ~23 hours for full feature
```

### Recommended Execution for Team (3 developers)

```
1. Together: Phase 1 setup (2h)
2. Together: Phase 2 foundational (2h) - all 8 tasks in parallel
3. Split:
   - Dev A: Phase 3 US1 (6h)
   - Dev B: Phase 4 US2 (4h)
   - Dev C: Phase 5 US3 (3h)
   All in parallel: T014-T015, T023-T024, T031-T032 (tests)
4. Together: Phase 6 polish (2h) - integrate changes
Total: ~19 hours wall-clock time
```

### Test-First Requirement

Each user story MUST write tests before implementation:
1. T014-T015 (US1 tests) write and FAIL ✗
2. T016-T022 (US1 impl) make tests PASS ✓
3. T023-T024 (US2 tests) write and FAIL ✗
4. T025-T030 (US2 impl) make tests PASS ✓
5. T031-T032 (US3 tests) write and FAIL ✗
6. T033-T038 (US3 impl) make tests PASS ✓

---

## Validation Checkpoints

| Checkpoint | Condition | Tasks Completed |
|-----------|-----------|-----------------|
| **Setup Ready** | uv sync, pytest, ruff, ty all configured | T001-T005 |
| **Foundation Ready** | All models load, validators work, progress rule correct | T006-T013 |
| **MVP Ready (US1)** | Board displays, timeline renders, no errors | T014-T022 |
| **Risk Visible (US2)** | Progress colors show, legend displays | T023-T030 |
| **Workflow Ready (US3)** | File reload reflects changes, no restart needed | T031-T038 |
| **Production Ready** | All tests pass, 100% coverage, gates clean | T039-T052 |

---

## Quality Gates

All tasks must satisfy:

- ✅ **QT-001**: Python 3.12, uv for all commands (no pip, no poetry)
- ✅ **QT-002**: Pytest tests REQUIRED for all behavior tasks; write tests BEFORE implementation
- ✅ **QT-003**: `uv run ruff check .` must pass with zero violations
- ✅ **QT-004**: `uv run ty check` must pass for all .py files; type annotations on public API
- ✅ **QT-005**: 100% C0 coverage target; acceptable gap only for Jinja2 template branches (documented in T052)

Final command before merge:
```bash
uv sync && uv run pytest --cov=src --cov-report=term-missing && uv run ruff check . && uv run ty check
```

All must return exit code 0.

---

## Notes

- **[P] marker**: Tasks with different files, no sequential dependency → can parallelize
- **[US1/2/3] label**: Traces task to specific user story for traceability
- **File paths**: All paths relative to repository root; adjust if different structure needed
- **Test-First**: Failing tests MUST exist before implementation starts (TDD)
- **Independent Stories**: Each user story testable, deployable, and runnable alone
- **Stage Commits**: Commit after each task or logical group (checkpoint gates)
- **Dependency Respect**: Phase 2 MUST complete before ANY user story task begins
- **Coverage Target**: 100% C0 for domain/ and services/, acceptable gap: Jinja2 template branches (if...endif), documented in final report
