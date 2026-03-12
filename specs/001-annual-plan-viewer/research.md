# Research: Annual Plan Viewer

## Decision 1: Text Data Format

- Decision: Use YAML as the canonical plan/progress input format.
- Rationale: YAML is human-readable, git diff-friendly, and supports nested annual/assignee/task structures.
- Alternatives considered:
  - JSON: strict and parse-friendly but less comfortable for frequent manual editing.
  - CSV: simple but weak for nested structures such as assignees and notes.

## Decision 2: Web Rendering Approach

- Decision: Use FastAPI + Jinja2 server-side rendering with htmx for partial reload.
- Rationale: Python-centered stack aligns with constitution, keeps architecture maintainable, and avoids a heavy SPA runtime.
- Alternatives considered:
  - Full SPA (React/Vue): richer frontend tooling but increases JS complexity and split-stack maintenance.
  - Streamlit: fast prototype but limited control for timeline layout and design system consistency.

## Decision 3: Progress Classification Rule

- Decision: Determine schedule status by comparing expected progress at today against actual progress.
- Rationale: rule is deterministic and explainable.
- Alternatives considered:
  - Date-only status: too coarse and misses partial delays.
  - Manual status input only: easy to drift and less objective.

### Rule

- expected_progress = clamp(((today - start_date) / (end_date - start_date)) * 100, 0, 100)
- delta = actual_progress - expected_progress
- if actual_progress >= 100: `Completed`
- else if delta >= 10: `Ahead`
- else if delta >= -10: `OnTrack`
- else if delta >= -25: `AtRisk`
- else: `Delayed`

## Decision 4: On-Demand Startup Model

- Decision: Provide local run commands and avoid background daemon behavior.
- Rationale: satisfies requirement that app is launched only when needed.
- Alternatives considered:
  - Always-on system service: unnecessary resource usage and operational overhead.

## Decision 5: Design Direction

- Decision: Use a clean editorial UI with strong typography and timeline color semantics.
- Rationale: fulfills "stylish" requirement while keeping maintainability through a tokenized style layer.
- Alternatives considered:
  - Utility-only plain table: easy but visually weak for timeline cognition.

## Decision 6: Validation and Quality Gates

- Decision: Enforce pytest + ruff + ty in local validation workflow via uv.
- Rationale: directly matches constitution non-negotiables.
- Alternatives considered:
  - Optional gates: faster short-term but weaker quality baseline.
