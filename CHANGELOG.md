# Changelog

## 0.1.0 — 2026-11-23

First public release.

- Block types: `header` (status line), `kpi` (sparkline, target, delta, note),
  `line` (thresholds, area), `bar` (ranked, signed negatives), `table`,
  `pivot` (semantic diverging heatmap, row totals), `markdown`, `image`,
  `footer`, `custom` (free HTML/CSS on theme tokens)
- Deterministic renderer → one self-contained HTML file (no CDNs, no JS libs)
- 4 themes (light / dark / editorial / mono), 13 design paradigms (P01–P13)
- Sketch mode: `dashit.py build <proj> --sketch draft-block.json`
- Build report: structural errors + design recommendations (nothing forbidden)
- Locale-aware number formatting (en/de), tabular numerals
- 34 distilled design rules + anti-slop auto checks
- Python 3.8+, stdlib only
- Example project: `examples/superstore` (synthetic data, editorial theme)
