# Feature Specification: タスクバー詳細表示と会計年度開始月設定

**Feature Branch**: `002-taskbar-detail-fiscal-start`
**Created**: 2026-03-11
**Status**: Draft
**Input**: User description: "各タスクのバーに詳細なタスク情報を表示する機能と、年間計画の開始月を指定できる機能の追加。バーにホバー時や常時でタスクの担当者・進捗率・開始終了日などの詳細を表示。また、デフォルトは4月始まりとし、設定で開始月を変更できるようにする。"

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

### User Story 1 - タスクバーへの詳細情報表示 (Priority: P1)

プロジェクトマネージャーとして、タイムライン上のタスクバーに詳細情報（タスク名・進捗率・開始日・終了日）を直接表示し、別の画面を開かずに内容を即座に確認したい。

**Why this priority**: タスクバーに情報が何も表示されていない現状では、タスク題目列と照らし合わせないと内容が把握できず、視認性の中核に関わるため最優先とする。

**Independent Test**: タイムライン上のタスクバーにタスク名・開始日・終了日・進捗率が表示されていることを目視および DOM 内テキスト確認で検証できる。

**Acceptance Scenarios**:

1. **Given** タスク一覧が表示されている, **When** タイムライン上のバーを見る, **Then** バー内にタスク名と進捗率（例: 45%）が表示される
2. **Given** バーの幅が短すぎてテキストが入らない場合, **When** バーを表示する, **Then** テキストは省略（...）または非表示になり、バーがはみ出さない
3. **Given** タスクバーにカーソルを合わせる, **When** ホバーする, **Then** タスク名・担当者・開始日・終了日・進捗率を含むツールチップが表示される

---

### User Story 2 - 会計年度開始月の設定 (Priority: P2)

プロジェクトマネージャーとして、年間計画ボードの表示開始月を「4月始まり（日本の会計年度）」などの任意の月に設定し、組織の年度サイクルに合わせた表示にしたい。

**Why this priority**: 日本企業では4月始まりが標準であり、1月始まりの表示では計画の年度区切りと一致せず混乱が生じるため重要。ただしタスクバー表示（P1）が先行する機能として成立するため P2 とする。

**Independent Test**: YAML または設定ファイルで開始月を 4 に設定した状態で画面を開き、横軸カレンダーが「4月〜翌3月」の順で並んでいることを確認する。

**Acceptance Scenarios**:

1. **Given** 開始月が 4 に設定されている, **When** 年間ボードを表示する, **Then** 横軸カレンダーが 4月・5月・…・翌3月 の順で表示される
2. **Given** 開始月が 1 に設定されている, **When** 年間ボードを表示する, **Then** 横軸カレンダーが 1月・2月・…・12月 の順で表示される
3. **Given** タスクの開始日/終了日が年度をまたぐ, **When** 年間ボードを表示する, **Then** タスクバーの位置は設定された開始月を起点に正しく配置される
4. **Given** 設定ファイルに開始月の指定がない, **When** アプリを起動する, **Then** デフォルトで4月始まりとして動作する

---

### Edge Cases

- タスクバーの幅が非常に細い（1〜2週間など）場合、テキストはどう扱うか？ → 省略または非表示（バーの視覚的整合性を優先）
- 開始月を 13 以上または 0 以下に設定した場合は？ → バリデーションエラーとして起動を拒否し、エラーメッセージを表示
- タスクの期間が表示年度範囲外（例: 前年度・翌年度）にはみ出す場合は？ → 表示範囲内にクリップし、バーは境界で切り捨てる
- 開始月が途中で変更された場合、既存の進捗率計算に影響するか？ → 進捗率は変更されない。表示位置のみ再計算される

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: タイムライン上の各タスクバーは、バー内にタスク名と進捗率（例: 45%）を常時表示しなければならない
- **FR-002**: タスクバーにカーソルを重ねると、タスク名・担当者名・開始日・終了日・進捗率を含むツールチップが表示されなければならない
- **FR-003**: タスクバーの幅がテキスト表示に不十分な場合、テキストはバーの境界を超えてはならない（省略または非表示で対応）
- **FR-004**: 年間ボードの横軸カレンダーの開始月を 1〜12 の整数で設定できなければならない
- **FR-005**: 開始月の設定はアプリケーション全体に適用され、YAML 計画ファイルまたは環境変数（設定ファイル）から読み込まれなければならない
- **FR-006**: 開始月のデフォルト値は 4（4月）でなければならない
- **FR-007**: 開始月を変更した場合、タスクバーの横軸上での左端位置・幅が開始月起点で正しく再計算されなければならない
- **FR-008**: 開始月の設定値が 1〜12 の範囲外の場合、アプリケーションは起動時にバリデーションエラーを出力しなければならない
- **FR-009**: タスクの期間が表示年度範囲（設定開始月〜翌年同月前月末）を超える場合、バーは範囲内にクリップされなければならない
- **FR-010**: ツールチップの表示は既存の画面レイアウト（3カラムグリッド）を崩してはならない

### Quality & Tooling Constraints *(mandatory)*

- **QT-001**: Implementation MUST target Python and use uv for dependency and command management.
- **QT-002**: Behavior changes MUST include pytest tests and define how success is verified.
- **QT-003**: Changes MUST pass ruff checks with readability-focused rules.
- **QT-004**: Public interfaces and core domain types MUST include type annotations compatible with mypy checks.
- **QT-005**: 開始月計算ロジックはドメイン層に単体テストを含み、C0 カバレッジ 100% を達成すること。テンプレート側の表示ロジックのみ例外として許容する。

### Key Entities *(include if feature involves data)*

- **TaskBarDetail**: タスクバー上に表示される情報の集合体。タスク名・担当者名・開始日・終了日・進捗率・進捗カラートークンを含む。`TimelineRow` から派生する表示用モデル。
- **FiscalYear**: 開始月・終了月・対象カレンダー年を持つ会計年度の概念モデル。タイムライン位置計算の基準となる。
- **FiscalConfig**: アプリケーション設定から読み込まれる会計年度設定。`fiscal_start_month: int`（1〜12、デフォルト 4）を保持する。

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: タイムライン上のすべてのタスクバーにタスク名と進捗率が表示され、情報が欠落しないこと（バーが細すぎる場合の省略を除く）
- **SC-002**: ツールチップは 200ms 以内に表示され、ユーザーが特別な操作を必要とせずホバーだけで確認できること
- **SC-003**: 開始月を 1〜12 のいずれかに設定した全パターンで、カレンダー横軸の月順が正しく表示されること
- **SC-004**: タスクバーの位置計算が開始月変更後も正確であること（任意の開始月で、タスク開始日〜終了日がバー左端・幅として正しく反映される）
- **SC-005**: 既存の 12 テスト（001 フィーチャー分）がリグレッションなく通過し続けること

## Assumptions

1. ツールチップは CSS/HTML のみで実装可能であり、追加の JavaScript ライブラリは不要（htmx はすでに導入済み）
2. 会計年度は常に連続する 12 ヶ月とし、部分年度（13 ヶ月など）はサポートしない
3. YAML 計画ファイル自体には開始月の設定を含めず、アプリケーション設定（`config.py` または環境変数）で管理する
4. タスクバー内テキストの省略（`text-overflow: ellipsis`）はブラウザ標準機能で実現でき、追加実装コストは最小
5. `annual_plan.yaml` のサンプルデータは 2026 年 4 月開始に合わせて調整が必要な場合がある

**Acceptance Scenarios**:

1. **Given** [initial state], **When** [action], **Then** [expected outcome]
2. **Given** [initial state], **When** [action], **Then** [expected outcome]

---

### User Story 2 - [Brief Title] (Priority: P2)

[Describe this user journey in plain language]

**Why this priority**: [Explain the value and why it has this priority level]

**Independent Test**: [Describe how this can be tested independently]

**Acceptance Scenarios**:

1. **Given** [initial state], **When** [action], **Then** [expected outcome]

---

### User Story 3 - [Brief Title] (Priority: P3)

[Describe this user journey in plain language]

**Why this priority**: [Explain the value and why it has this priority level]

**Independent Test**: [Describe how this can be tested independently]

**Acceptance Scenarios**:

1. **Given** [initial state], **When** [action], **Then** [expected outcome]

---

[Add more user stories as needed, each with an assigned priority]

### Edge Cases

<!--
  ACTION REQUIRED: The content in this section represents placeholders.
  Fill them out with the right edge cases.
-->

- What happens when [boundary condition]?
- How does system handle [error scenario]?

## Requirements *(mandatory)*

<!--
  ACTION REQUIRED: The content in this section represents placeholders.
  Fill them out with the right functional requirements.
-->

### Functional Requirements

- **FR-001**: System MUST [specific capability, e.g., "allow users to create accounts"]
- **FR-002**: System MUST [specific capability, e.g., "validate email addresses"]
- **FR-003**: Users MUST be able to [key interaction, e.g., "reset their password"]
- **FR-004**: System MUST [data requirement, e.g., "persist user preferences"]
- **FR-005**: System MUST [behavior, e.g., "log all security events"]

*Example of marking unclear requirements:*

- **FR-006**: System MUST authenticate users via [NEEDS CLARIFICATION: auth method not specified - email/password, SSO, OAuth?]
- **FR-007**: System MUST retain user data for [NEEDS CLARIFICATION: retention period not specified]

### Quality & Tooling Constraints *(mandatory)*

- **QT-001**: Implementation MUST target Python and use uv for dependency and command management.
- **QT-002**: Behavior changes MUST include pytest tests and define how success is verified.
- **QT-003**: Changes MUST pass ruff checks with readability-focused rules.
- **QT-004**: Public interfaces and core domain types MUST include type annotations compatible with ty checks.
- **QT-005**: If 100% C0 coverage is not feasible for this feature, the spec MUST document acceptable gaps and rationale.

### Key Entities *(include if feature involves data)*

- **[Entity 1]**: [What it represents, key attributes without implementation]
- **[Entity 2]**: [What it represents, relationships to other entities]

## Success Criteria *(mandatory)*

<!--
  ACTION REQUIRED: Define measurable success criteria.
  These must be technology-agnostic and measurable.
-->

### Measurable Outcomes

- **SC-001**: [Measurable metric, e.g., "Users can complete account creation in under 2 minutes"]
- **SC-002**: [Measurable metric, e.g., "System handles 1000 concurrent users without degradation"]
- **SC-003**: [User satisfaction metric, e.g., "90% of users successfully complete primary task on first attempt"]
- **SC-004**: [Business metric, e.g., "Reduce support tickets related to [X] by 50%"]
