<!--
Sync Impact Report
- Version change: template -> 1.0.0
- Modified principles:
	- template principle 1 -> I. Python and uv as the Single Project Interface
	- template principle 2 -> II. Pytest-First Verification with Coverage Target
	- template principle 3 -> III. Ruff-Enforced Readability and Static Hygiene
	- template principle 4 -> IV. Type Annotation Discipline with ty
	- template principle 5 -> V. Spec-Driven Delivery and Traceability
- Added sections:
	- Engineering Constraints
	- Delivery Workflow and Quality Gates
- Removed sections:
	- None
- Templates requiring updates:
	- ✅ .specify/templates/plan-template.md
	- ✅ .specify/templates/spec-template.md
	- ✅ .specify/templates/tasks-template.md
	- ⚠ pending: .specify/templates/commands/*.md (directory not present)
- Follow-up TODOs:
	- None
-->

# TaskAtlas Constitution

## Core Principles

### I. Python and uv as the Single Project Interface
All runtime, dependency, and task execution workflows MUST use Python and uv.
Contributors MUST manage dependencies through uv and MUST execute project commands
through uv-managed environments. Direct ad-hoc tool execution outside uv is prohibited
for committed workflows.
Rationale: a single toolchain prevents environment drift and keeps setup reproducible.

### II. Pytest-First Verification with Coverage Target
Every feature and bug fix MUST include automated tests using pytest. New behavior MUST
be validated by tests that fail before implementation and pass after implementation.
The project target is C0 (statement) coverage at 100%, but this target is aspirational;
shortfalls are allowed when explicitly justified in PR notes with a follow-up plan.
Rationale: required tests preserve correctness, and a clear coverage target drives quality
without blocking pragmatic delivery.

### III. Ruff-Enforced Readability and Static Hygiene
All committed Python code MUST pass ruff checks. Ruff configuration MUST prioritize
human readability and maintainability over stylistic novelty. Lint suppressions MUST be
minimal, documented inline, and limited to justified cases.
Rationale: machine-enforced static checks keep code review focused on design and behavior.

### IV. Type Annotation Discipline with ty
Production Python modules MUST include explicit type annotations for public functions,
method signatures, and key data structures. Code introduced or modified in a change
MUST pass ty checks (or equivalent configured ty command) before merge.
Rationale: explicit types reduce ambiguity, improve tooling, and prevent runtime defects.

### V. Spec-Driven Delivery and Traceability
Work MUST flow from spec to plan to tasks, and each implementation task MUST trace back
to user stories or explicit requirements. Pull requests MUST identify impacted stories,
tests, and quality-gate results (pytest, ruff, ty).
Rationale: traceability keeps scope controlled and makes reviews verifiable.

## Engineering Constraints

- Language runtime for project code is Python.
- Dependency and environment management is uv.
- Test framework is pytest.
- Static analysis and formatting gate is ruff.
- Type-checking/annotation gate is ty.
- Any deviation from this stack requires a documented ADR and constitution amendment.

## Delivery Workflow and Quality Gates

1. Specification: Requirements and acceptance scenarios are documented before coding.
2. Planning: Implementation plan defines constraints, tooling usage, and constitution gates.
3. Tasks: Work is broken into traceable tasks mapped to user stories.
4. Implementation: Tests are added first or in the same change and must validate behavior.
5. Validation: Before merge, contributors MUST run pytest, ruff, and ty successfully.
6. Review: PR reviewers MUST verify traceability, quality gate output, and justification for
	any temporary coverage gap.

## Governance

This constitution overrides conflicting project conventions.

Amendment Process:
1. Propose changes in a PR that includes rationale, impact, and migration notes.
2. Obtain approval from project maintainers.
3. Update dependent templates and guidance in the same PR.

Versioning Policy:
1. MAJOR for incompatible governance changes or principle removal/redefinition.
2. MINOR for new principles/sections or materially expanded policy.
3. PATCH for clarifications, wording improvements, and non-semantic edits.

Compliance Review Expectations:
1. Every PR review MUST include a constitution compliance check.
2. Violations MUST be fixed before merge or explicitly waived with owner approval and a
	dated follow-up issue.
3. Periodic compliance audits SHOULD occur at release boundaries.

**Version**: 1.0.0 | **Ratified**: 2026-03-11 | **Last Amended**: 2026-03-11
