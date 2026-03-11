# Quickstart: Annual Plan Viewer v2 (タスクバー詳細表示 + 会計年度開始月)

## Prerequisites

- Python 3.12+
- uv installed

## 1. Install Dependencies

```bash
uv sync
```

## 2. Configure Fiscal Year Start Month (Optional)

デフォルトは4月始まり（日本の会計年度）です。変更する場合は `.env` ファイルを作成します。

```bash
# .env (リポジトリルートに配置)
FISCAL_START_MONTH=4   # 1〜12 の整数（デフォルト: 4）
```

または環境変数を直接指定:

```bash
FISCAL_START_MONTH=1 uv run uvicorn src.app.main:app --reload
```

## 3. Prepare Data File

`src/sample_data/annual_plan.yaml` に年間計画を記述します。4月始まりの例:

```yaml
year: 2026
project_name: TaskAtlas
timezone: Asia/Tokyo
assignees:
  - id: alice
    display_name: Alice Johnson
    role: Project Lead
  - id: bob
    display_name: Bob Smith
    role: Developer
tasks:
  - id: T-001
    title: Q1 Planning
    assignee_id: alice
    start_date: 2026-04-01
    end_date: 2026-06-30
    progress: 80
  - id: T-002
    title: API Development
    assignee_id: bob
    start_date: 2026-05-01
    end_date: 2026-09-30
    progress: 45
    note: タスクバーをホバーすると詳細が表示されます
```

## 4. Start App

```bash
uv run uvicorn src.app.main:app --reload
```

ブラウザで開く:

- `http://127.0.0.1:8000/` → 年間ボード（4月始まりカレンダー）

## 5. 機能確認

### タスクバー詳細表示

- タスクバー上にタスク名と進捗率（例: `API Development 45%`）が表示される
- バーが短い場合は省略（`...`）される
- バーにカーソルを合わせると担当者・開始日・終了日・進捗率のツールチップが表示される

### 会計年度開始月

- 横軸カレンダーが設定した開始月から並ぶ（デフォルト: Apr → Mar）
- `FISCAL_START_MONTH=1` で1月始まり（Jan → Dec）になる

## 6. Validate Quality Gates

```bash
# テスト実行（カバレッジ付き）
uv run pytest

# Ruff チェック
uv run ruff check .

# mypy 型チェック
uv run mypy src/
```

## 7. Troubleshooting

| 症状 | 原因 | 対処 |
|------|------|------|
| `FISCAL_START_MONTH must be between 1 and 12` | 設定値が範囲外 | 環境変数を 1〜12 に修正して再起動 |
| タスクバーが表示されない | タスクの日付が会計年度範囲外 | `annual_plan.yaml` の日付を会計年度内に設定 |
| カレンダーが1月始まりになる | デフォルト設定のまま | `.env` に `FISCAL_START_MONTH=4` を追加 |
