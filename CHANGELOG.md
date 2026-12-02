# Changelog

## 0.2.0 — 2026-11-23

Live mode: dashboards can execute functions and hold state.

- `dashit.py serve` — localhost-only server (127.0.0.1) for the build +
  JSON API (`/api/state`, `/api/actions`, `/api/run`)
- New block type `actions`: button row (primary/default/quiet/danger)
- `actions.json` as the trust boundary: open (URL/app), run (argv, no
  shell, confirm by default), state_set, state_cycle
- `{{state:dotted.path}}` bindings in any text field; current value baked
  in as offline fallback, live-updating when served
- Static projects unchanged: client JS only injected when actions/bindings
  exist
- `serve` request hardening: Host allowlist (DNS-rebinding), Origin check
  (cross-site fire), JSON content-type enforcement on POST
- Python floor raised 3.8 → 3.10 (3.8/3.9 are EOL); unit tests moved to
  `tests/` (`python -m unittest discover`), CI on 3.10/3.13/3.15 ×
  ubuntu/windows, ruff-clean
- Locale-aware engine strings (en/de) — no hardcoded language regardless
  of manifest locale
- Test suite: `tests/` (pure unit tests, no server —
  `python -m unittest discover`) + `tools/test_actions_api.py` (live API
  smoke incl. guard checks)
- New example: `examples/product-status`

## 0.1.0 — 2026-11-23

First public release.

- Block types: `header` (status line), `kpi` (sparkline, target, delta, note),
  `line` (thresholds, area), `bar` (ranked, signed negatives), `table`,
  `pivot` (semantic diverging heatmap, row totals), `markdown`, `image`,
  `footer`, `custom` (free HTML/CSS on theme tokens)
- Deterministic renderer → one self-contained HTML file (no CDNs, no JS libs)
- 4 themes (light / dark / editorial / mono), 13 documented design
  paradigms (P01–P13 reference token sets)
- Sketch mode: `dashit.py build <proj> --sketch draft-block.json`
- Build report: structural errors + design recommendations (nothing forbidden)
- Locale-aware number formatting (en/de), tabular numerals
- 34 distilled design rules + anti-slop auto checks
- Python 3.8+, stdlib only
- Example project: `examples/superstore` (synthetic data, editorial theme)
