---
name: dashit
description: Builds, extends, restyles, and sketches data dashboards from CSV data as maintainable projects — validated JSON blocks rendered by a deterministic engine (self-contained HTML, no CDNs). Use when the user wants a dashboard, KPI/report overview, or wants to add/change/sketch a section of an existing dashit dashboard.
license: MIT
compatibility: Requires Python 3.10+ (stdlib only, no pip packages). Designed for Claude Code.
metadata:
  version: 0.2.0
  author: DashIt contributors
---

# DashIt — dashboards are projects, not one-shot HTML

You DECLARE blocks; the engine RENDERS quality. You never write the final HTML.
Extending later means editing small JSON files — diffable, reviewable, restylable.

## Core rules

1. **Never write the dashboard HTML yourself.** Declare blocks (JSON), run the build.
   Free HTML/CSS is allowed ONLY inside a `custom` block, and it must use the
   theme's CSS variables (`var(--accent)`, `var(--surface)`) instead of hardcoded
   colors — the build warns otherwise.
2. **Story before blocks.** Before creating anything, formulate a 3-sentence story
   (what insight, for whom, which decision does it support) and show the block plan.
   The story goes into `dashboard.json` ("story"); every block carries a "goal".
3. **Scan before you assume.** Run `scan` on the CSV first — never guess column
   names or types.
4. **Recommendations, not prohibitions.** The build report lists recommendations
   (span hierarchy, kpi context, overload...). Read them and act; nothing is forbidden.
5. **Static first.** The build artifact is one self-contained HTML file — no
   external fonts/CDNs/libraries, no animations, no interactivity beyond
   hover. Live actions & state (`serve`, below) are a progressive enhancement
   on top; the static file must stay fully readable without a server.
6. **Radical reduction beats completeness.**
   If the story has ONE message: one annotated hero chart (thresholds, direct
   labels) + minimal support (6–8 blocks). Every block must advance the story
   or go. Sparklines must show a DIFFERENT window/metric than the hero chart —
   repetition reads as noise.
7. **One language, one number format per dashboard.** Set `locale` ("de"/"en")
   in the manifest; keep UI text AND data labels (country/category names) in
   that language — translate data values in your prep if needed.
8. **KPI rows are uniform.** All tiles in a row get the same treatment
   (all with sparkline or none, all with notes). One outlier breaks the row.
   Delta/note references must match the headline context — one reference
   per tile, stated consistently.

## Workflow

### Create a new dashboard
```bash
python "${CLAUDE_SKILL_DIR}/scripts/dashit.py" init "Dashboard Name" ./my-dash
# put CSV at my-dash/data/main.csv (document source+license in data/SOURCE.md)
python "${CLAUDE_SKILL_DIR}/scripts/dashit.py" scan my-dash/data/main.csv
# write story + block plan (show it), then create blocks/*.json per plan
python "${CLAUDE_SKILL_DIR}/scripts/dashit.py" build my-dash
```
Read `build/report.txt` — fix structural errors (build fails), weigh recommendations.

### Extend an existing dashboard
Read `dashboard.json` + the story + each block's `goal`. Add a new block file,
register it in the manifest with a `span` that fits the hierarchy. Rebuild.
Never regenerate the whole thing.

### Sketch a change before building it (cheap to negotiate, expensive to build)
Write ONLY a draft block file, then:
```bash
python "${CLAUDE_SKILL_DIR}/scripts/dashit.py" build my-dash --sketch draft-block.json
```
The draft needs `"insert_after": "09-bar-subcat-profit"` (block id without .json)
and renders as a hand-drawn sketch at that position. Show the user, iterate on the
sketch, only promote it to a real block + manifest entry after approval.

### Run it live (actions & state)

Dashboards can execute functions — open apps/URLs, run scripts, change state on
click (e.g. a product status). Two files, one rule:

- `actions.json` (project root) registers what may run. **Commands live ONLY
  here — never in blocks or HTML.** The HTML references actions by id; the
  local server executes only registered actions (argv lists, no shell).
- `state.json` (project root) holds live values. Any text field may bind with
  `{{state:product.status}}` — the build bakes the current value in as offline
  fallback and wraps it in a live-updating span.
- An `actions` block renders the buttons: `{"type":"actions","title":"…",
  "buttons":[{"action":"cycle-status","label":"Next status",
  "style":"primary"}]}` (styles: primary / default / quiet / danger).

```bash
python "${CLAUDE_SKILL_DIR}/scripts/dashit.py" serve my-dash   # http://127.0.0.1:8765
```

`serve` binds to localhost only. Rules: `run` actions always get
`"confirm": true`; bind state that carries the story (status, owner, target),
not toy counters; verify the static build (buttons disabled, values shown)
BEFORE serving — the offline page is still the artifact of record.

## Manifest (dashboard.json)

```json
{
  "name": "…", "subtitle": "…",
  "story": "3 sentences: insight, audience, decision supported",
  "grid": { "columns": 12, "gap": 16, "density": "comfortable" },
  "theme": "light | dark | editorial | mono",
  "locale": "en | de",
  "data": [ { "id": "main", "file": "data/main.csv", "format": "csv",
              "source_note": "…", "source_url": "…" } ],
  "blocks": [ { "file": "blocks/01-header.json", "span": 12 }, … ]
}
```
Spans: content blocks usually 3/4/6/8/12. Vary spans to create hierarchy
(all-same-span grids read as template noise).

## Blocks — quick reference

Every block: `type`, `title`, `goal` (required!), `data`, `options`.
Field-level detail and design guidance per type: `references/block-spec.md`.

**kpi** — `data: {source, aggregate:{column,fn}, format}` · `options: {note,
delta, sparkline, target}` · fn: sum/avg/count/min/max.
**line** — `data: {source, filter?, group_by:{column, granularity}, aggregate,
y_format}` · `options: {area, height, thresholds}`.
**bar** — `data: {source, group_by: "column", aggregate, value_format}` ·
`options: {sort, max_bars, height}` · negative values render in neg color.
**table** — same query spec as bar · `options: {max_rows}`.
**pivot** — `data: {rows, columns, aggregate, value_format}` · `options:
{heatmap, row_totals, max_rows}` · heatmap diverges around 0.
**header** — `title, subtitle, meta, status[]` (quiet context line), optional
`image` + `image_source`.
**markdown** — `text`: the insight block, 2–3 short paragraphs.
**image** — `src, caption, source` (attribution required).
**actions** — `buttons: [{action, label, style?}]` (live mode; ids must exist
in `actions.json`). Any text field accepts `{{state:dotted.path}}` bindings.
**custom** — `html`, `css` on theme tokens (`var(--…)`).
**footer** — no fields; attribution auto from data source_note.

**Filters:** `{column, op: eq|neq|in|gt|lt|notnull, value|values}`.

## Themes & fine control

`light` (neutral pro), `dark` (dark-first), `editorial` (serif, newsroom style),
`mono` (terminal aesthetic). Semantic roles: `--pos` gains, `--neg` losses —
color encodes meaning, never decoration. Numbers use tabular-nums.
The theme CSS is the single source of design truth — the agent follows it.

**User fine control (one CSS center, but the user decides
everything):** every block accepts `"class": "..."` (extra class names on the
block element) and `"css": "..."` (free CSS, injected after the theme CSS —
full cascade wins, down to a single letter via your own selectors; use
`var(--token)` colors to stay in-system; the build warns on hardcoded colors
and gradients). See `references/design-paradigms.md` for a library of 13
curated reference looks (P01–P13, each documented with its token set): pick
one and apply it by overriding the theme tokens via project/block CSS — vary
the choice between dashboards so they do not all look alike.

## Before you call it done — copy this checklist

- [ ] `build` exits 0 and I read the report recommendations
- [ ] I looked at the rendered HTML (screenshot if possible) against the
      anti-slop checklist in `references/design-rules.md` — no gradients, no
      emoji icons, no template-look, hierarchy from span sizes
- [ ] Every kpi has a note or delta; line charts have units; pivot losses
      are visible
- [ ] I read every headline aloud: assertion titles are complete sentences
      with their head-noun — and I verbatim-checked the RENDERED title in
      the screenshot, not just the JSON
- [ ] The full-page screenshot END shows the last block's final row
      completely (iterated window height until content truly ends); method/
      metadata notes live in the footer, never in the header
- [ ] I grepped the rendered HTML for number-format consistency: one scale
      AND one thousands-grouping page-wide; no chart wall over ~20 bars
- [ ] Accent dose (pixel scan of the screenshot) is roughly 0.8–1.2% of page
      pixels, accent as THE data color; one fill style per chart
- [ ] Act dividers carry label + one-line kicker IN the gap (no blank paper
      over ~50px); no rendered tick/legend/footnote text under 13px; hero
      line charts stroke ≥ 2.5px
