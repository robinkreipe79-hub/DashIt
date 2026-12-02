# DashIt block spec (v1)

Full field reference for `dashboard.json` and `blocks/*.json`.
Structural errors fail the build; design hints are report recommendations.

## dashboard.json

| Field | Type | Notes |
|---|---|---|
| name | string | page title + header fallback |
| subtitle | string | |
| story | string | REQUIRED in spirit: 3 sentences — insight, audience, decision |
| grid | object | `{columns:12, gap:16, density:"comfortable"\|"compact"}` |
| theme | string | light \| dark \| editorial \| mono |
| data | array | `{id, file (relative), format:"csv", source_note, source_url}` |
| blocks | array | ordered; `{file, span (1–12)}` — file paths relative to project |

## Common block fields

`type`, `title`, `goal` (required — the block's intent), `data`, `options`.

## Query spec (data)

```
{ "source": "<data id>",
  "filter": { "column": "...", "op": "eq|neq|in|gt|lt|notnull", "value": …, "values": […] },
  "group_by": "column" | { "column": "date_col", "granularity": "year|quarter|month|week|day" },
  "aggregate": { "column": "num_col", "fn": "sum|avg|count|min|max" },
  "format": "eur|usd|int|pct|signed|eur_signed|compact" }
```

Types are inferred on load (num/date/str). Dates parse ISO, US and D/M/Y.

## Types

**header** — `title, subtitle, meta`, optional `image` (URL/path) +
`image_source` (attribution, recommended).

**kpi** — query spec with single result. Formats: `eur, usd, int, pct` (expects
a share 0..1, renders 20.1%), `signed, eur_signed, compact` (in `data.format`
or `options.value_format` — data wins). Context is mandatory — a bare number
is worthless: `options.note` (period/scope) and/or `delta: {filter: <query
filter for the base period>, label}` render ±% vs base. Strongest patterns:
`options.sparkline: {group_by: {column, granularity}}` (aggregate inherits
from data) and `target: {value: N, label}` (progress bar + "% of target"
line) — a number with trend and target reads as product, not as report.
Sparklines need span ≥ 4; on a span-3 tile keep it to value + delta OR note
(four elements on a narrow tile read as clutter). Keep kpi cards visually
uniform: color the VALUE (neg/pos), never the card. All tiles in a row get
the same treatment (all with sparkline or none, all with notes); delta/note
references must match the headline context.

**line** — grouped time series over ≥2 points (build warns below that).
`data: {source, filter?, group_by: {column, granularity: year|quarter|month|
week|day}, aggregate, y_format}` · `options: {area, height, thresholds:
[{value, label}]}` — thresholds render as dashed reference lines with a
right-aligned label: the strongest way to annotate a hero chart (prior
periods, records, targets). Size `height` to the data band — values hugging
one edge of a tall canvas read as broken layout; irregular intervals (e.g.
2022/2025/2035) must be marked or regularized. Few categorical points →
use bar instead.

**bar** — grouped query. `options: {sort: true|false|"asc", max_bars, height,
value_format}`. Horizontal, negative values in neg color.

**table** — grouped query. `options: {max_rows}` (default 10). `data:
{label_column, value_column}` for headers.

**pivot** — `rows` (dimension), `columns` (dimension), `aggregate`,
`value_format`. `options: {heatmap, row_totals, max_rows}`. Heatmap diverges
around 0 when signs mix.

**image** — `src, caption, source` (required).

**markdown** — the insight block. `text` (≤1200 chars; `**bold**`,
`*italic*`, blank line = paragraph). Write **2–3 short paragraphs**, never a
wall of text: one paragraph per idea, **bold** for the takeaway, `*italic*`
sparingly.

**custom** — `html`, `css`. CSS variables available: `--bg --surface --border
--text --muted --accent --pos --neg --grid --font --font-num --pad --fs`.
Hardcoded hex colors / gradients / emoji icons produce report warnings.

**footer** — no fields; renders data attribution + build date automatically.

**actions** (live mode) — `title`, `buttons: [{action, label, style?}]`.
`action` must be an id registered in the project's `actions.json`;
`style`: `primary` (accent fill) · default (outlined) · `quiet` (text link) ·
`danger` (neg). Unregistered ids render disabled and produce a build warning.

## State bindings (live mode)

Any text field — title, subtitle, meta, note, delta label, markdown body,
custom HTML — accepts `{{state:dotted.path}}`. The build resolves it against
`state.json`, bakes the current value in as offline fallback and wraps it in
`<span class="state-bind" data-state="…">`. With `dashit.py serve` running,
values update live after every action.

## actions.json (the trust boundary)

```json
{ "actions": [
  { "id": "open-warehouse", "type": "open", "target": "https://…" },
  { "id": "open-report", "type": "open", "target": "reports/q4.pdf" },
  { "id": "run-export", "type": "run", "command": ["python", "scripts/export.py"],
    "confirm": true, "timeout": 30 },
  { "id": "cycle-status", "type": "state_cycle", "key": "product.status",
    "values": ["Geplant", "Läuft", "Fertig"] },
  { "id": "set-owner", "type": "state_set", "key": "product.owner", "value": "Lena" }
] }
```

- `open`: http(s) URL → browser tab; local path → OS default app.
- `run`: argv list (no shell), cwd = project dir, stdout/stderr tail returned
  as click feedback. `confirm` defaults to true for `run`.
- `state_set` / `state_cycle`: write `state.json` via dotted paths.
- Commands never appear in the HTML; the server (`dashit.py serve`,
  127.0.0.1 only) executes exclusively what is registered here.
  Authoring this file = same trust as typing the command yourself.

## Formats

`eur`/`usd` compact with sign (€1.2M, $45.0K) · `int` thousands-dotted ·
`pct` one decimal · `signed`/`eur_signed` with explicit + · `compact` unitless.

## Build output

`build/index.html` (self-contained), `build/report.txt` (errors + recommendations).
Exit code 1 only on structural errors (missing files/fields, unknown types,
unknown columns referenced by filters are surfaced at scan-time — scan first).
