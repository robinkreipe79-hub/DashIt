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

**kpi** — query spec with single result. `delta: {filter: <query filter for the
base period>, label}` renders ±% vs base. `options: {note}` = scope line.

**line** — grouped query over ≥2 points (build warns below that). `options:
{area: bool, y_format, height}`.

**bar** — grouped query. `options: {sort: true|false|"asc", max_bars, height,
value_format}`. Horizontal, negative values in neg color.

**table** — grouped query. `options: {max_rows}` (default 10). `data:
{label_column, value_column}` for headers.

**pivot** — `rows` (dimension), `columns` (dimension), `aggregate`,
`value_format`. `options: {heatmap, row_totals, max_rows}`. Heatmap diverges
around 0 when signs mix.

**image** — `src, caption, source` (required).

**markdown** — `text` (≤1200 chars; `**bold**`, `*italic*`, blank line = paragraph).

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
