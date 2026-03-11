# Implementation Plan: タスクバー詳細表示と会計年度開始月設定

**Branch**: `002-taskbar-detail-fiscal-start` | **Date**: 2026-03-11 | **Spec**: [spec.md](spec.md)
**Input**: Feature specification from `/specs/002-taskbar-detail-fiscal-start/spec.md`

## Summary

年間計画ビューアに2つの機能を追加する。

1. **タスクバー詳細表示（US1/P1）**: 各タスクバー内にタスク名・進捗率を常時表示し、ホバー時にツールチップで担当者・日付を含む詳細を表示する。CSS のみで実装（追加 JavaScript 不要）。
2. **会計年度開始月設定（US2/P2）**: アプリ設定（環境変数 `FISCAL_START_MONTH`）で開始月を 1〜12 で指定可能にする。デフォルトは 4（4月始まり）。タイムライン位置計算を開始月起点に変更し、月ラベルも順に並べる。

既存実装（Python 3.12, FastAPI, Pydantic v2, Jinja2, CSS Grid 3カラム）への差分追加として実装する。

## Technical Context

**Language/Version**: Python 3.12 (uv 管理), 実行環境 Python 3.13.7
**Primary Dependencies**: fastapi, uvicorn, pydantic v2, pydantic-settings, jinja2, pyyaml, python-dateutil（すべて uv 管理済み。追加ライブラリ不要）
**Storage**: YAML ファイル（src/sample_data/annual_plan.yaml）
**Testing**: pytest 9.0.2 + httpx (TestClient) + pytest-cov; ドメインロジック 100% C0 カバレッジ目標、テンプレートは除外
**Target Platform**: Linux サーバー（ローカル開発環境と同一）
**Project Type**: Web サービス（単一構成）
**Performance Goals**: ページ初期表示 <1秒（既存と同水準）
**Constraints**: CSS のみでツールチップ実装（JS ライブラリ追加禁止）; 既存 12 テストをリグレッションなく維持

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

- [x] Confirms Python project workflow is managed with uv (install, lock, run commands).
- [x] Defines pytest strategy for unit/integration tests tied to user stories.
- [x] States C0 coverage target and any known justified gaps. (ドメインロジック 100%, テンプレート除外)
- [x] Includes ruff lint/readability gate in validation steps.
- [x] Includes mypy type-annotation/type-check gate in validation steps. (ty 不可のため mypy で代替 — 既存 ADR 準拠)
- [x] Ensures every planned task maps to spec requirements or user stories.

**Constitution Violations**: なし。ty の代わりに mypy を使用する点は 001 フィーチャーで確立した ADR に準拠。

## Project Structure

### Documentation (this feature)

```
specs/002-taskbar-detail-fiscal-start/
├── plan.md              # This file
├── research.md          # Phase 0 output
├── data-model.md        # Phase 1 output
├── quickstart.md        # Phase 1 output (updated from 001)
├── contracts/           # Phase 1 output
└── tasks.md             # Phase 2 output (speckit.tasks)
```

### Source Code (repository root)

```
src/
├── app/
│   ├── config.py                     # MODIFY: fiscal_start_month 追加
│   ├── domain/
│   │   ├── models.py                 # MODIFY: TimelineRow に progress_int 追加
│   │   ├── timeline.py               # MODIFY: fiscal_start_month 対応の位置計算
│   │   └── fiscal.py                 # NEW: FiscalYear ヘルパー (month_labels, fiscal dates)
│   ├── services/
│   │   └── plan_presenter.py         # MODIFY: fiscal_start_month + month_labels を渡す
│   ├── api/
│   │   └── routes_web.py             # MODIFY: month_labels をテンプレートコンテキストに追加
│   └── templates/
│       └── annual_board.html         # MODIFY: バーテキスト・ツールチップ・動的月ラベル
├── static/
│   └── css/
│       └── main.css                  # MODIFY: .task-bar-text, tooltip スタイル追加
└── sample_data/
    └── annual_plan.yaml              # MODIFY: 4月始まりデータに調整

tests/
├── unit/
│   ├── test_fiscal_year.py           # NEW: FiscalYear 単体テスト
│   └── test_timeline_fiscal.py       # NEW: fiscal_start_month 対応位置計算テスト
├── integration/
│   └── test_fiscal_display.py        # NEW: 会計年度表示の統合テスト
└── contract/                         # UNCHANGED (リグレッション確認)
```

**Structure Decision**: 既存の単一プロジェクト構成を維持。新規ドメインロジック（fiscal.py）のみ新ファイルとして追加し、他は既存ファイルへの差分変更。

## Complexity Tracking

> **Constitution Check に違反はなし。このセクションは記録不要。**
