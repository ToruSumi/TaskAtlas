# Feature Specification: Annual Plan Viewer

**Feature Branch**: `001-annual-plan-viewer`
**Created**: 2026-03-11
**Status**: Draft
**Input**: User description: "Browser-based annual project planning and progress visualization from text-managed task data"

## User Scenarios & Testing *(mandatory)*

<!--
  IMPORTANT: User stories should be PRIORITIZED as user journeys ordered by importance.
  Each user story/journey must be INDEPENDENTLY TESTABLE - meaning if you implement just ONE of them,
  you should still have a viable MVP (Minimum Viable Product) that delivers value.

  Assign priorities (P1, P2, P3, etc.) to each story, where P1 is the most critical.
  Think of each story as a standalone slice of functionality that can be:
  - Developed independently
  - Tested independently
  - Deployed independently
  - Demonstrated to users independently
-->

### User Story 1 - 1年計画の可視化 (Priority: P1)

プロジェクトマネージャーとして、1年間分の開発計画を担当者ごとに一覧し、
右側タイムラインで各タスクの開始日と終了日を把握したい。

**Why this priority**: 年間計画の全体像が見えないと、進捗管理の判断そのものができないため。

**Independent Test**: 事前に用意したテキスト計画ファイルを読み込み、年間表示の行ごとに担当者とタスク期間が表示されることを確認する。

**Acceptance Scenarios**:

1. **Given** 有効な計画テキストファイルがある, **When** ユーザーが画面を開く, **Then** 1年間分の計画が月単位で表示される
2. **Given** 複数担当者のタスクが含まれる, **When** 一覧を表示する, **Then** 各行に担当者名と担当タスクが対応して表示される

---

### User Story 2 - 今日時点の進捗の色分け把握 (Priority: P2)

開発リードとして、今日の日付時点で各タスクが予定より進んでいるか遅れているかを、
色分けされた表示で即座に把握したい。

**Why this priority**: 問題タスクの早期発見に直結し、優先順位調整を迅速に行えるため。

**Independent Test**: 進捗率が異なる複数タスクを用意し、当日基準のステータス色が仕様どおりに切り替わることを確認する。

**Acceptance Scenarios**:

1. **Given** タスクの予定期間と実績進捗が記載されている, **When** 今日の日付で画面を表示する, **Then** 遅延・進行中・順調の状態が色分けで区別される
2. **Given** タスクが完了済みである, **When** 進捗表示を確認する, **Then** 完了を示す色と表示ルールで示される

---

### User Story 3 - テキストファイル運用での更新反映 (Priority: P3)

担当者として、計画や進捗をテキストファイルで編集し、必要なときにアプリを起動して
最新内容を確認したい。

**Why this priority**: Gitで差分管理しながら更新しやすい運用を実現するため。

**Independent Test**: テキストファイルを更新して再読み込みし、変更内容が画面へ反映されることを確認する。

**Acceptance Scenarios**:

1. **Given** 計画ファイルを更新して保存した, **When** ユーザーが再読み込み操作を行う, **Then** 画面が最新内容に更新される
2. **Given** アプリが未起動の状態, **When** 必要時に起動する, **Then** 最新の計画ファイルを読み込んで表示できる

---

### Edge Cases

<!--
  ACTION REQUIRED: The content in this section represents placeholders.
  Fill them out with the right edge cases.
-->

- 1年間の範囲外の日付を持つタスクが記載されている場合はどう扱うか
- 担当者名が未設定、または重複表記揺れがある場合にどう表示するか
- 同一担当者で期間が重複する複数タスクがある場合に可読性をどう保つか
- 進捗率が欠損、0未満、100超過の異常値だった場合にどう扱うか
- 計画ファイルのフォーマット不正時に、どこが不正かをどう通知するか
- 計画件数が多い場合でも、年間タイムラインの視認性をどう維持するか

## Requirements *(mandatory)*

<!--
  ACTION REQUIRED: The content in this section represents placeholders.
  Fill them out with the right functional requirements.
-->

### Functional Requirements

- **FR-001**: System MUST load annual planning and progress data from a text file format designed for diff-friendly version control.
- **FR-002**: System MUST display exactly one-year planning scope in the main timeline view.
- **FR-003**: System MUST present each work item row with at least task name, assignee, start date, end date, and progress value.
- **FR-004**: System MUST render a right-side timeline that visually represents task duration from start date to end date.
- **FR-005**: System MUST compute schedule status relative to today's date and classify each task into a progress state.
- **FR-006**: System MUST visualize progress states with clearly distinguishable colors and provide a legend for interpretation.
- **FR-007**: Users MUST be able to reload data without editing source code so that text file updates are reflected in the UI.
- **FR-008**: System MUST support on-demand startup usage, including starting the application, loading data, viewing, and closing without background dependency.
- **FR-009**: System MUST validate input file structure and show actionable validation errors when parsing fails.
- **FR-010**: System MUST keep display labels and timeline positioning consistent when multiple assignees and overlapping tasks are present.
- **FR-011**: System MUST allow easy maintenance and feature extension through modular domain separation in the application architecture.

### Assumptions & Dependencies

- **AD-001**: 計画データはチームで合意したテキストフォーマットに従って管理される。
- **AD-002**: 計画データはGitで管理され、差分確認可能な運用を前提とする。
- **AD-003**: 利用者は必要時のみアプリを起動し、常時監視や常駐通知は対象外とする。
- **AD-004**: 日付判定は利用環境のローカル日付に基づいて実行される。
- **AD-005**: 1年表示の基準年は入力データ側で定義される。

### Quality & Tooling Constraints *(mandatory)*

- **QT-001**: Implementation MUST target Python and use uv for dependency and command management.
- **QT-002**: Behavior changes MUST include pytest tests and define how success is verified.
- **QT-003**: Changes MUST pass ruff checks with readability-focused rules.
- **QT-004**: Public interfaces and core domain types MUST include type annotations compatible with ty checks.
- **QT-005**: If 100% C0 coverage is not feasible for this feature, the spec MUST document acceptable gaps and rationale.

### Key Entities *(include if feature involves data)*

- **PlanFile**: 1年間の計画入力データ全体。年度、表示範囲、タスク配列を持つ。
- **TaskItem**: 個別タスク。ID、名称、担当者ID、開始日、終了日、進捗率、任意メモを持つ。
- **Assignee**: 担当者情報。ID、表示名、色設定（任意）を持つ。
- **ProgressState**: 今日基準で判定される状態。例: NotStarted、OnTrack、AtRisk、Delayed、Completed。
- **TimelineSegment**: タイムライン上の表示区間。TaskItem と 1対1 で対応し、開始位置と終了位置を表す。

## Success Criteria *(mandatory)*

<!--
  ACTION REQUIRED: Define measurable success criteria.
  These must be technology-agnostic and measurable.
-->

### Measurable Outcomes

- **SC-001**: ユーザーは初回利用時に、3分以内で「起動→年間計画確認→終了」まで実行できる。
- **SC-002**: 100件のタスクを含む1年計画データに対し、表示操作後5秒以内に年間タイムラインが描画される。
- **SC-003**: 進捗状態の色分け判定において、サンプル検証データに対する判定一致率が95%以上である。
- **SC-004**: 計画更新の運用で、Git差分確認時に変更箇所（追加・更新・削除）を人間が1分以内に特定できる。
