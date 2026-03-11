# Research: タスクバー詳細表示と会計年度開始月設定

**Phase**: 0 | **Date**: 2026-03-11 | **Status**: Complete

## Decision 1: CSS-only ツールチップ実装方針

**Decision**: `position: relative` コンテナ内に `<div class="tooltip">` を隠し子要素として埋め込み、親要素の `:hover` で `visibility: visible` に切り替える方式を採用する。

**Rationale**:
- `title` 属性はすでに使用中だが、スタイル不可・遅延あり・モバイル非対応のため UX が低い
- `::after` 疑似要素は `content` にカスタム HTML を含められないため複数行表示に不向き
- `.task-bar { position: absolute }` な要素では、`overflow: hidden` の親がある場合ツールチップが切り捨てられる問題がある
- **解決策**: `.timeline-grid { overflow: visible }` に変更しつつ `.task-bar` は `z-index` で前面に出す。ツールチップは `.task-bar` の直下子 div として配置し、`:hover .tooltip { visibility: visible; opacity: 1; }` で表示する

**Alternatives considered**:
- `<details>/<summary>`: クリック操作が必要でホバー体験にならない → 却下
- JavaScript tooltip ライブラリ（Tippy.js など）: 仕様の「JS ライブラリ追加禁止」制約に違反 → 却下
- `[data-tooltip]::after` 疑似要素: 単一行のシンプルなツールチップなら有効だが、複数行 HTML が必要なため不採用

**Implementation notes**:
```css
.task-bar { position: absolute; overflow: visible; z-index: 1; }
.tooltip { visibility: hidden; opacity: 0; position: absolute; ... }
.task-bar:hover .tooltip { visibility: visible; opacity: 1; }
```

---

## Decision 2: タスクバー内テキスト表示（省略）

**Decision**: バー内に `<span class="task-bar-text">` を配置し、CSS で `overflow: hidden; text-overflow: ellipsis; white-space: nowrap` を適用する。バー自体は `overflow: hidden` を削除して tooltip 表示を優先するため、テキスト用の内部コンテナで独立して `overflow: hidden` を設定する。

**Rationale**:
- `text-overflow: ellipsis` はブラウザ標準機能で追加実装コストゼロ
- バーの幅が短い（例: 2週間 ≈ 3.8%）場合でも省略記号で視覚的に一貫した表示になる
- テキスト領域を `width: 100%` の `<span>` に閉じ込めることで、ツールチップがはみ出しても干渉しない

**Alternatives considered**:
- JavaScript で文字数を計算して切り、省略: 過剰実装 → 却下
- バー幅が短い場合はテキスト非表示（JS で動的に）: JS 不使用方針に違反 → 却下

---

## Decision 3: 会計年度（任意開始月）のタイムライン位置計算アルゴリズム

**Decision**: `fiscal.py` に `FiscalYear` データクラスを実装し、fiscal_start (開始月1日) ～ fiscal_end (開始月前月末日) の 365/366 日を基準に位置を計算する。

**Algorithm**:
```python
from datetime import date, timedelta
from calendar import monthrange

def get_fiscal_year(cal_year: int, start_month: int) -> tuple[date, date]:
    fiscal_start = date(cal_year, start_month, 1)
    # fiscal_end = start_month の前月末日 (翌年)
    end_year = cal_year + 1 if start_month > 1 else cal_year
    end_month = start_month - 1 if start_month > 1 else 12
    end_day = monthrange(end_year, end_month)[1]
    fiscal_end = date(end_year, end_month, end_day)
    return fiscal_start, fiscal_end

def calculate_fiscal_position(
    task_start: date, task_end: date,
    fiscal_start: date, fiscal_end: date
) -> tuple[float, float]:
    total_days = (fiscal_end - fiscal_start).days + 1
    # clamp
    ts = max(task_start, fiscal_start)
    te = min(task_end, fiscal_end)
    if ts > fiscal_end or te < fiscal_start:
        return 0.0, 0.0
    left_pct = (ts - fiscal_start).days / total_days * 100.0
    width_pct = ((te - ts).days + 1) / total_days * 100.0
    return left_pct, width_pct
```

**Rationale**:
- 既存の `calculate_timeline_positions(task, year)` は1月1日〜12月31日固定。これを `fiscal_start/fiscal_end` 引数に置き換えることで最小差分で対応できる
- `calendar.monthrange` で月末日を正確に取得するため、うるう年も自動対応

**Edge cases**:
- `start_month=1` の場合: fiscal_start=Jan1, fiscal_end=Dec31 (既存と同一動作)
- `start_month=12` の場合: fiscal_start=Dec1(year), fiscal_end=Nov30(year+1)
- タスクが年度範囲外: left=0, width=0 を返す（既存と同様）
- タスクが年度をまたぐ: fiscal_end でクリップされる

---

## Decision 4: 月ラベルの動的生成（比例幅）

**Decision**: `fiscal.py` に `generate_month_labels(cal_year: int, start_month: int) -> list[dict]` を実装し、各月の名前と幅（%）を返す。幅はその月の実日数 / 会計年度総日数 × 100 とする。

**Rationale**:
- 固定 `width: 8.33%` は等幅であり、月によって実際の日数が異なる（28〜31日）ため厳密には不正確
- 日数比例幅にすることでタスクバーの位置と月ラベルが正確に対応する
- `calendar.monthrange` によるシンプルな計算で実現可能

**Implementation**:
```python
def generate_month_labels(cal_year: int, start_month: int) -> list[dict]:
    fiscal_start, fiscal_end = get_fiscal_year(cal_year, start_month)
    total_days = (fiscal_end - fiscal_start).days + 1
    months = []
    current = fiscal_start
    while current <= fiscal_end:
        _, days_in_month = monthrange(current.year, current.month)
        month_end = date(current.year, current.month, days_in_month)
        # clamp to fiscal range
        effective_end = min(month_end, fiscal_end)
        span = (effective_end - current).days + 1
        width_pct = span / total_days * 100.0
        months.append({
            "label": current.strftime("%b"),
            "width_pct": round(width_pct, 4),
        })
        # advance to next month
        if current.month == 12:
            current = date(current.year + 1, 1, 1)
        else:
            current = date(current.year, current.month + 1, 1)
    return months
```

**Alternatives considered**:
- 固定 8.33%: 位置精度が若干低いが実装を単純化できる。今回は日数比例を採用（精度優先）
- Jinja2 テンプレート内で計算: ドメインロジックをテンプレートに書くことは責務の混在になるため却下

---

## Decision 5: fiscal_start_month の設定管理

**Decision**: 既存の `Settings(BaseSettings)` クラスに `fiscal_start_month: int = Field(default=4, ge=1, le=12)` を追加する。環境変数 `FISCAL_START_MONTH` で上書き可能。

**Rationale**:
- Pydantic v2 の `Field(ge=1, le=12)` で範囲外バリデーションが自動化される（FR-008 の要件を満たす）
- 既存の pydantic-settings パターンと完全一致するため追加コスト最小
- アプリ起動時に Pydantic が ValidationError を raise するため、サーバー起動前にエラーが発見できる

**Alternatives considered**:
- YAML ファイルに `fiscal_start_month` を含める: `PlanFile` モデルに追加が必要になりデータと設定が混在する → 却下（spec Assumption 3 に従い設定ファイルで管理）
- 別の設定ファイル（`.env.local` 等）: 既存の `.env` 対応で十分 → 追加不要

---

## Decision 6: sample_data/annual_plan.yaml の調整

**Decision**: サンプルデータの year を `2026` のまま維持し、タスクの start_date/end_date を 2026-04-01〜2027-03-31 の範囲に調整する。fiscal_start_month=4 のデフォルトで正しく表示されることを確認できるようにする。

**Rationale**:
- 既存テストは `year: 2026` を参照しているため、year 変更はリグレッションリスクがある
- 日付を4月始まりに調整することで、デフォルト設定での表示確認が容易になる
- 一部タスクを前年度や翌年度にまたがせることで「クリップ」動作の確認も可能

**Alternatives considered**:
- 別の YAML ファイルを追加（fiscal_sample.yaml）: テスト設定の複雑化を招く → 単一ファイル調整のほうがシンプル
