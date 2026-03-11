# Data Model: タスクバー詳細表示と会計年度開始月設定

**Phase**: 1 | **Date**: 2026-03-11 | **Status**: Complete

## Overview

このフィーチャーは既存の `TimelineRow` ビューモデルの拡張と、新規の `FiscalYear` ヘルパーモデルの追加で構成される。既存の `PlanFile`, `Assignee`, `TaskItem`, `ProgressEvaluation` は変更なし。

---

## 既存モデルへの変更

### `TimelineRow` (src/app/domain/models.py) — MODIFY

既存フィールドはすべて維持し、以下のフィールドを追加する。

| フィールド名 | 型 | 変更 | 説明 |
|---|---|---|---|
| task_id | str | 既存 | タスク ID |
| assignee_display | str | 既存 | 担当者表示名 |
| task_title | str | 既存 | タスク名 |
| start_label | str | 既存 | フォーマット済み開始日 |
| end_label | str | 既存 | フォーマット済み終了日 |
| left_percent | float [0, 100] | 既存 | タイムライン左端位置 % |
| width_percent | float [0, 100] | 既存 | タイムライン幅 % |
| progress_state | ProgressState | 既存 | 進捗状態 |
| progress_color_token | str | 既存 | Tailwind CSS クラス |
| **progress_int** | **int [0, 100]** | **NEW** | 整数型進捗率（バー内テキスト表示用）|

**変更理由**: テンプレートでバー内に `{{ row.progress_int }}%` を表示するため、int 型の進捗率が必要。

---

## 新規モデル

### `FiscalYear` (src/app/domain/fiscal.py) — NEW

会計年度の開始日・終了日・月ラベルリストを保持するデータクラス。

```
FiscalYear
├── fiscal_start: date        # 会計年度開始日 (start_month の 1日)
├── fiscal_end: date          # 会計年度終了日 (start_month の前月末日・翌年)
├── total_days: int           # 会計年度の総日数 (365 or 366)
└── month_labels: list[MonthLabel]  # 月ラベルリスト（12要素）
```

### `MonthLabel` (src/app/domain/fiscal.py) — NEW

月ラベルとその幅パーセンテージを保持する。

```
MonthLabel
├── label: str          # 月の略称 (例: "Apr", "Jan")
└── width_pct: float    # 会計年度総日数に対するその月の割合 (%)
```

**バリデーション**:
- `fiscal_start_month` は 1〜12 （Settings で Pydantic Field(ge=1, le=12) で保証）
- `total_days` は厳密に 365 または 366 （うるう年対応）
- `month_labels` は常に 12 要素

---

## Settings モデルへの変更

### `Settings` (src/app/config.py) — MODIFY

| フィールド名 | 型 | デフォルト | 環境変数 | 説明 |
|---|---|---|---|---|
| timezone | str | "Asia/Tokyo" | TIMEZONE | 既存 |
| data_dir | Path | src/sample_data | DATA_DIR | 既存 |
| debug | bool | False | DEBUG | 既存 |
| **fiscal_start_month** | **int [1, 12]** | **4** | **FISCAL_START_MONTH** | **NEW** |

---

## エンティティ関係図

```
PlanFile ─── year: int
           ─── assignees: list[Assignee]
           └── tasks: list[TaskItem]

TaskItem ──────────────────────────────────────────────────────────────────
  │                                                                        │
  ▼                                                                        ▼
ProgressEvaluation                                                  FiscalYear
  (calculate_progress_state)                                    (get_fiscal_year)
  │                                                                        │
  └──────────────────────┬─────────────────────────────────────────────────
                         ▼
                   TimelineRow  (表示用ビューモデル)
                     ├── assignee_display
                     ├── task_title
                     ├── left_percent    ← FiscalYear から計算
                     ├── width_percent   ← FiscalYear から計算
                     ├── progress_int    ← NEW
                     └── progress_color_token

Settings.fiscal_start_month ──→ FiscalYear.generate()
```

---

## 状態遷移

`TimelineRow` は計算結果ビューモデルであり、状態遷移は持たない。  
`FiscalYear` も不変（イミュータブル）な計算結果として生成される。

---

## バリデーション規則まとめ

| ルール | 適用レイヤー | エラー |
|---|---|---|
| fiscal_start_month は 1〜12 | Settings (Pydantic Field) | ValidationError (起動時) |
| progress_int は 0〜100 | TimelineRow (Pydantic Field ge=0, le=100) | ValidationError |
| month_labels は 12 要素 | fiscal.py 生成ロジック | AssertionError (内部バグ) |
| FiscalYear.total_days が 365 or 366 | fiscal.py 生成ロジック | - (コード保証) |
