# DashIt

> Dashboards are projects, not one-shot HTML.

[![CI](https://github.com/robinkreipe79-hub/DashIt/actions/workflows/ci.yml/badge.svg)](https://github.com/robinkreipe79-hub/DashIt/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![Python 3.10+](https://img.shields.io/badge/python-3.10%2B-3776AB?logo=python&logoColor=white)](https://devguide.python.org/versions/)
[![Ruff](https://img.shields.io/endpoint?url=https://raw.githubusercontent.com/astral-sh/ruff/main/assets/badge/v2.json)](https://github.com/astral-sh/ruff)

**DashIt** is a skill for [Claude Code](https://claude.com/claude-code) that
builds data dashboards from CSV files — as **maintainable projects** instead of
one giant generated HTML file. **Zero dependencies** (Python ≥ 3.10, stdlib
only), one self-contained HTML file as the artifact.

You (or the agent) **declare blocks** — small, validated JSON files — and a
deterministic engine renders them into a single self-contained HTML dashboard.
No CDNs, no JavaScript frameworks, no build tooling beyond Python. The result
opens offline in any browser and still behaves like a repo: extend, restyle and
version your dashboard block by block, diffable in git.

![Example dashboard built with DashIt](examples/superstore/build/shot-cropped.png)

*(Example: `examples/superstore` — built from synthetic demo data, light theme.)*

## Why blocks?

Asking an LLM for "a dashboard" produces impressive one-shot HTML that is
painful to change: every edit means regenerating (and re-reviewing) the whole
page. DashIt splits that monolith into parts with a lifecycle:

- **Create** — the agent scans your CSV, agrees on a story, writes blocks, builds.
- **Extend** — add one block file, register it, rebuild. Nothing else moves.
- **Restyle** — switch theme or paradigm, rebuild. Content untouched.
- **Sketch** — propose a change as a hand-drawn sketch inside the real layout
  first (`--sketch`); build only after you approve.

The engine enforces the boring correctness (grid, spans, number formatting,
color semantics, chart geometry) so the agent can focus on story and structure.

## Install

Requires Python 3.10+ (stdlib only, nothing to pip-install).

Project-local (recommended — the skill travels with the repo):

```bash
mkdir -p .claude/skills
cp -r skill .claude/skills/dashit
```

Personal (available in every project):

```bash
git clone https://github.com/robinkreipe79-hub/DashIt ~/.claude/skills/dashit-skill
ln -s ~/.claude/skills/dashit-skill/skill ~/.claude/skills/dashit   # or copy
```

Windows:

```powershell
New-Item -ItemType Directory -Force .claude\skills | Out-Null
Copy-Item skill .claude\skills\dashit -Recurse
```

Then just ask Claude: *"build me a dashboard from data/sales.csv"* — the skill
triggers automatically once it is in `.claude/skills/dashit/`.

## Quickstart

Run these from the project root where you installed the skill
(`.claude/skills/dashit` lives there):

```bash
python .claude/skills/dashit/scripts/dashit.py init "My Dashboard" ./my-dash
# put your CSV at my-dash/data/main.csv (document source + license in data/SOURCE.md)
python .claude/skills/dashit/scripts/dashit.py scan my-dash/data/main.csv
# ... agent writes story + blocks/*.json ...
python .claude/skills/dashit/scripts/dashit.py build my-dash
```

`build` writes `my-dash/build/index.html` plus a report: structural **errors**
(fail the build) and design **recommendations** (nothing is forbidden — read
them and act).

Try the shipped example without any data of your own:

```bash
python .claude/skills/dashit/scripts/dashit.py build examples/superstore
```

## Blocks

`header` · `kpi` (sparkline, target, delta) · `line` (thresholds, area) ·
`bar` (ranked, signed) · `table` (top-N) · `pivot` (semantic heatmap) ·
`markdown` (the insight block) · `actions` (buttons for the live mode) ·
`image` · `footer` · `custom` (free HTML/CSS inside the block frame — must
use the theme's CSS variables).

Spans (3–12 columns) create hierarchy; every block carries a `goal` so later
editors (human or agent) know why it exists. Full field reference:
[`skill/references/block-spec.md`](skill/references/block-spec.md).

## Themes & paradigms

Four themes ship as first-class citizens: **light** (neutral pro), **dark**,
**editorial** (serif newsroom), **mono** (terminal). Color roles are semantic
(`--accent` data, `--pos` gains, `--neg` losses — red/teal, colorblind-safe),
numbers are tabular. Thirteen design paradigms (Swiss, Data-Ink, Bento,
Brutalist, Retro-Print, …) are documented as ready-to-copy token sets you
apply via the CSS override mechanism — pick one per dashboard so your
dashboards don't all look alike:
[`skill/references/design-paradigms.md`](skill/references/design-paradigms.md).

The design rules the engine nags you about are distilled in
[`skill/references/design-rules.md`](skill/references/design-rules.md) —
34 rules, every one earned from a real defect.

## Design principles

1. **Declare, don't hand-render.** You never write the final HTML.
2. **Story before blocks.** A 3-sentence story (insight, audience, decision)
   lives in `dashboard.json`; every block serves it.
3. **Numbers in context.** A KPI without comparison or scope is worthless.
4. **Losses stay visible.** Negative bars, tinted pivot cells — no spin.
5. **Recommendations, not prohibitions.** The build advises; you decide.
6. **Static by default.** One HTML file, zero external dependencies.

## Run it live: actions & state

Dashboards can also **do** things — open apps or URLs, run scripts, change
state on click (think: product status board). The security model keeps it
sane: commands live only in the project's `actions.json` (argv lists, no
shell, same trust as typing them yourself), the HTML references actions by
id, and `dashit.py serve` exposes a localhost-only API. `{{state:…}}`
bindings bake the last known value into the static HTML, so the page stays
fully readable offline.

```bash
python .claude/skills/dashit/scripts/dashit.py serve examples/product-status
# -> http://127.0.0.1:8765 — click "Status weiterschalten" and watch it change
```

## Status & roadmap

**v0.2** — static dashboards + live mode (actions & state), 4 themes,
13 paradigms, sketch mode.

Planned: more block types (maps), theme extensions.

## Development

```bash
python -m unittest discover -v                          # unit tests
python skill/scripts/dashit.py build examples/superstore  # smoke build
ruff check .                                            # lint (pip install ruff)
```

The live-mode API smoke test needs a running server — see
[CONTRIBUTING.md](CONTRIBUTING.md).

## License

[MIT](LICENSE)
