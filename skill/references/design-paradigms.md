# DashIt design paradigms — curated working list (P01–P14)

> **Purpose:** a pool of genuinely distinct design paradigms for DashIt
> dashboards. A paradigm is always **structure + typography + color + grid
> together** — never just a palette. Companion docs:
> `references/design-rules.md` (the anti-slop checklist). Status: 2026-11-12;
> reference URLs verified.

## Contents

1. How the skill / agent uses this
2. Token mapping (engine roles)
3. Quick overview
4. P01 Swiss · P02 Editorial · P03 Data-Ink/Tufte · P04 Bento/SaaS
5. P05 Terminal · P06 Brutalism · P07 Bauhaus · P08 Retro-Print/Official
6. P09 Corporate Clean · P10 Dark-Tech/Neon · P11 Scandi-Minimal
7. P12 Data-Pop · P13 Ops-Density · P14 Neumorphism (blocked)
8. Focal signature (mandatory per paradigm)
9. Shuffle recommendation + switching rules

## How the skill / agent uses this

- **Shuffle (default):** the agent draws a paradigm from the core rotation
  (below) and records the choice — with a reason — in the project docs. Never
  the same paradigm twice in a row.
- **User override:** the user may ask for a paradigm by name (`P07 Bauhaus`,
  "like The Economist", "terminal style") — then that paradigm's
  "fits for" rule applies.
- **Two dimensions:** `paradigm` (layout/typography/color logic) × `mode`
  (light/dark).
- **How a paradigm is applied:** the engine ships four themes
  (`light | dark | editorial | mono`, ≈ P04/P04/P02/P05). Any other paradigm
  is realized by overriding the theme tokens via the project/block CSS
  mechanism (`"css"` on blocks or the manifest-level user CSS) — copy the
  token set from the paradigm entry below.
- **Rules hold across paradigms:** tabular-nums, context on every KPI, the
  one-accent budget, no icon/decoration (see design-rules.md). Paradigms
  change *how* the rules look — never the rules themselves.

## Token mapping (engine roles)

The engine knows: `--bg --surface --border --text --muted --accent --pos --neg
--grid` plus `--font --font-num`, density via `--pad/--fs`; theme data
additionally `series[8]` (category scale) and `seq[4]` (sequential scale).
**Future extension:** `--radius` (currently hardcoded 8px) and `--radius-s`.
The values here are starting points, not dogma — but a radius above 12px
stays forbidden (see design-rules).

**System font stacks (self-contained, no downloads):**

| Character | Stack |
|---|---|
| Neutral grotesk | `-apple-system, 'Segoe UI', system-ui, sans-serif` |
| Swiss grotesk | `'Helvetica Neue', Helvetica, Arial, system-ui, sans-serif` |
| Serif (editorial) | `Georgia, 'Times New Roman', serif` |
| Mono (terminal) | `'Cascadia Code', 'JetBrains Mono', Consolas, 'SF Mono', Menlo, 'Courier New', monospace` |
| Typewriter (records) | `'Courier New', Consolas, monospace` |
| Geometric (Bauhaus) | `'Century Gothic', 'URW Gothic', 'Trebuchet MS', system-ui, sans-serif` |
| Humanist-friendly | `Verdana, 'Segoe UI', system-ui, sans-serif` |

## Quick overview

| Nr | Paradigm | Light | Dark | Density | Risk | Rotation |
|---|---|---|---|---|---|---|
| P01 | Swiss/International | ✓ | ✓ | comfortable | low | **core** |
| P02 | Editorial/Newsroom | ✓ | ✓ | comfortable | low | **core** |
| P03 | Data-Ink/Tufte | ✓ | ✓ | compact | low | **core** |
| P04 | Bento/SaaS (Geist) | ✓ | ✓ | comfortable | low | **core** |
| P05 | Terminal/Mono | ✓ (printout) | ✓ | compact | low | **core** |
| P06 | Brutalism | ✓ | ✓ | comfortable | **high** | wave 2 |
| P07 | Bauhaus | ✓ | ✓ | comfortable | medium | core (slot 10) |
| P08 | Retro-Print/Official | ✓ | limited | comfortable | medium | wave 2 |
| P09 | Corporate Clean | ✓ | ✓ | comfortable | low | **core** |
| P10 | Dark-Tech/Neon | ✓ (cleanroom) | ✓ | compact | medium | situational |
| P11 | Scandi-Minimal | ✓ | ✓ | comfortable+ | low | **core** |
| P12 | Data-Pop/Pudding | ✓ | ✓ | comfortable | medium | core (slot 9) |
| P13 | Ops-Density/Monitoring | ✓ | ✓ | compact | low | **core** |
| P14 | Neumorphism | ~ | ✗ | — | very high | **blocked** |

12 of 14 paradigms work in both modes (requirement: ≥ 8 ✓). Stock mapping:
`light`/`dark` ≈ P04, `editorial` ≈ P02, `mono` ≈ P05 — the four engine
themes are already four paradigm seeds, not color variants.

---

## P01 — Swiss / International Typographic Style

**Character:** matter-of-fact objectivity — a strict grid and a grotesk carry
everything, decoration does not exist; the content is the design.

- **Typography:** grotesk (Helvetica line), headlines large and tightly
  tracked (letter-spacing −0.02em), ragged-right; clear jumps in the size
  scale (~factor 1.5); labels small in caps with wide tracking (0.08em);
  numbers same grotesk, tabular-nums.
- **Color:** paper white + near-black + **exactly one strong tone**
  (classically red); gray only for secondary steps; hard contrast, no
  gradients, no transparency.
- **Layout:** strict 12-column modular grid with **asymmetric** spans
  (e.g. 5/7, 4/8), generous whitespace, the most important thing top-left;
  density comfortable.
- **Lines/frames:** hairlines, few, exactly drawn. Blocks are separated by
  lines + whitespace, not by boxes.
- **Tokens:** `--font/--font-num: 'Helvetica Neue', Helvetica, Arial, …` ·
  `--accent: #d0021b` (light) / `#ff5a5f` (dark), dark mode: #111 + white
  grotesk · `--radius: 0` · `--pad: 20–24px` · `--border: #dcdcdc` /
  `#2e2e2e` · `series:` muted counter-colors (black, red, blue, gray-blue).
- **Fits for:** public data, research/statistics, anything where neutrality
  matters.
- **Reference:** https://en.wikipedia.org/wiki/International_Typographic_Style ✓

## P02 — Editorial / Newsroom (FT/Economist)

**Character:** graphic journalism — warm paper, serif text, charts with
direct labels instead of legends; the dashboard reads like a newspaper
article.

- **Typography:** serif (Georgia line) for titles/body; **numbers and axes in
  a grotesk** (Georgia has old-style figures — unsuitable for values).
  Hierarchy: small caps kicker → large serif headline → one-line standfirst →
  chart → source.
- **Color:** warm paper (#faf9f7), ink near-black; accent deep teal
  (FT: #0d7680) or claret (#990f3d) — **only one**; category scale muted,
  low saturation.
- **Layout:** hero chart wide (span 8–12) with annotation/threshold, below
  two-column layout like a features section; tables with a source row;
  density comfortable.
- **Lines/frames:** fine rules, **double rule under the headline** (newspaper
  signature), boxes only hairline or none at all — separation via lines.
- **Tokens:** `--font: Georgia, 'Times New Roman', serif` · `--font-num:
  'Helvetica Neue', …` · `--accent: #0d7680` / dark: #4fd1c5 on #1a202c ·
  `--radius: 0–2px` · `--bg: #faf9f7` / `#171a20` · `series:` FT-style
  desaturated (#0f5499, #b8860b, #5f5b52 …).
- **Fits for:** storytelling dashboards, data essays — "one dashboard =
  one article".
- **Reference:** https://ft-interactive.github.io/visual-vocabulary/ ✓

## P03 — Data-Ink / Tufte minimalism

**Character:** maximum data-ink ratio — every printed line carries
information; chrome is cut away, the data fills the surface itself.

- **Typography:** serif (Georgia) for narrative at text size; **sparklines
  and numbers sit inline in the running text**; no KPI monuments — values
  barely larger than text; small scale.
- **Color:** white/paper + ink; one sparing accent (slate blue) only for the
  core series; sequences via gray steps (`seq` monochrome), no colorful
  categories.
- **Layout:** small multiples instead of one giant chart; wide margin column
  for annotations; blocks **without card frames** — whitespace alone
  separates; density compact.
- **Lines/frames:** axes only where needed, gridlines almost invisible
  (#f0f0ee) or gone; no boxes, no borders around charts.
- **Tokens:** `--font: Georgia, serif` (also `--font-num`) · `--accent:
  #3b5b8c` / `#93b0dd` (dark) · `--radius: 0` · `--border: transparent`
  (frameless blocks!) · `--grid: #f2f1ec` / `#242622` · `seq:
  [white→gray→black]` monochrome.
- **Fits for:** dense analyses, many small time series, expert
  publications.
- **Reference:** https://www.edwardtufte.com/tufte/ ✓

## P04 — Bento / SaaS dashboard (Vercel/Geist, Linear)

**Character:** product-dashboard aesthetic — a neutral gray scale carries
the layout, KPI cards with sparkline and delta, exactly one accent color;
the current DashIt default.

- **Typography:** modern grotesk (system-ui), base 13–14px; few weights
  (400/600/700); values large (30–36px) with slight negative tracking;
  everything tabular-nums.
- **Color:** neutral scale in 8–10 steps; bg/surface close together
  (#fff/#f7f7f8); accent blue or teal; pos/neg semantic and restrained;
  color never encodes decoration (Geist rule).
- **Layout:** bento grid **with real span hierarchy** (≥ 2 different spans
  from 3 blocks on — uniform grids read as template noise); cards with 1px
  border, gap 12–16px; density comfortable.
- **Lines/frames:** 1px border on everything, radius consistently 8px,
  practically no shadows (elevation at most), borders over shadows.
- **Tokens:** exactly the engine themes `light`/`dark` · `--accent: #2563eb`
  / `#60a5fa` · `--radius: 8px` · `--pad: 20/12px` · `series:` as shipped.
- **Fits for:** product/operations metrics, anything that should feel
  "built like a tool".
- **Reference:** https://vercel.com/geist/introduction ✓
  (+ https://linear.app/method ✓)

## P05 — Terminal / developer mono

**Character:** console aesthetic — everything monospace, data as text,
tmux-style panels with an ASCII feel instead of graphic chrome.

- **Typography:** mono everywhere (Cascadia/Consolas); small base (13px),
  size contrast low-but-hard; UI chrome as `[square brackets]`, `>` prompts
  or `$` prefixes; header like a tmux status line (inverted or underlined).
- **Color:** near-black + light green or white text; accent = green (muted
  #4ade80, never neon) or simply white; pos/neg light green/red with a
  contrast check.
- **Layout:** row-oriented, maximum density (compact: pad 10–12px, fs 13px);
  panels as tmux splits (1px frame); dividers as ASCII (`────`).
- **Lines/frames:** mono frame 1px, dashed separators allowed, radius 0.
- **Tokens:** engine theme `mono` as base · `--accent: #4ade80` (dark) /
  `#0a7a33` (light "printout" mode: paper + green ink) · `--radius: 0` ·
  density compact · `series:` brightness steps of one hue.
- **Fits for:** dev/infra metrics, logs, any developer audience.
- **Reference:** https://htop.dev/ ✓ (htop = the reference terminal
  dashboard)

## P06 — (Neo-)Brutalism

**Character:** raw honesty — thick black frames, hard offset shadows,
system fonts, no varnish; the dashboard owns its look.

- **Typography:** system sans (Arial) or mono; very large headline (32px+),
  consistently left-aligned; no fine adjustment, no caps subtleties.
- **Color:** white/bone + black + 1–2 saturated flat colors (yellow, red) as
  block fills; maximum contrast; **no gradients, no transparency, no soft
  shadows**.
- **Layout:** blocky, thick frames; offset shadows `4px 4px 0 #000` (hard,
  no blur — no glow; shadows stay neutral and hard); density comfortable.
- **Lines/frames:** 2–3px black; the frame **is** the design; radius 0.
- **Tokens:** `--border: #000 2px` · `--radius: 0` · new token `--shadow:
  4px 4px 0 #000` (light) / `#fff` variant on dark · `--accent: #ffd60a` ·
  `--font: Arial, system-ui` · `series:` at most 3 flat colors + black.
- **Fits for:** provocative one-pagers, culture/events, attention-driven
  stories.
- **Reference:** https://brutalistwebsites.com/ ✓
- **Honest note:** can quickly read "unprofessional" — wave 2 only, never
  for business/operations data.

## P07 — Bauhaus / Constructivism

**Character:** geometry as rhetoric — circle, bar, diagonal in primary
colors on light ground; the dashboard works like a poster.

- **Typography:** geometric grotesk (Century Gothic/Futura line), **caps
  headlines with wide tracking**; numbers large and round; strict alignment
  to axes.
- **Color:** primaries yellow/red/blue + black/white/bone, all flat (zero
  gradients); **one** primary is the accent, the other two belong to series.
- **Layout:** clear zoning into few large blocks, one strong geometric
  anchor (e.g. a large bar chart as hero), asymmetric but balanced; density
  comfortable.
- **Lines/frames:** thick black lines (2–4px), thick/thin contrast as the
  principle; radius 0 (the square is the honest form).
- **Tokens:** `--font: 'Century Gothic', 'URW Gothic', 'Trebuchet MS', …` ·
  `--accent: #e63312` (red) or #1547c8 (blue) · `--radius: 0` ·
  `--border: #111` · `series: [black, red, blue, yellow, gray]` · `seq:`
  red→yellow steps.
- **Fits for:** campaign/anniversary dashboards, exhibitions, data with a
  poster-grade headline message.
- **Reference:** https://www.bauhaus-dessau.de/en/ ✓
- **Caution:** no donut/ring inflation — geometry via bars and positions,
  not via circles per KPI.

## P08 — Retro-Print / Official (90s newspaper & agency)

**Character:** agency record meets newspaper tableau — paper, typewriter
accents, a thick/thin line system, table-heavy thoroughness.

- **Typography:** serif (Times/Georgia) for text; **typewriter mono
  ('Courier New')** for file numbers, labels, stamps; headings in tracked
  caps; numbers serif, tabular-nums, flush right.
- **Color:** off-white paper (#fbfaf4), ink blue-black (#1a1d2e); accent
  agency blue (#1a4480) or stamp red (sparingly!); all colors slightly
  desaturated like four-color print.
- **Layout:** form-like: header with "file number/date/status", tables as
  the backbone, blocks full width; density comfortable, smaller gap (12px).
- **Lines/frames:** 1px and 3px lines alternating (newspaper rule), dashed
  separators, a "stamp" box with double border as a deliberate element
  (max 1×).
- **Tokens:** `--font: Georgia, 'Times New Roman', serif` · `--font-num:
  'Courier New', …` · `--accent: #1a4480` · `--radius: 0` · `--border:
  #c9c4b4` · `--bg: #fbfaf4` · `series:` print-desaturated (#7a4a2b,
  #4a5d23, #6b3555 …).
- **Fits for:** public statistics, administrative/transparency data,
  historical series; also as a deliberate style break in internal reports.
- **Reference:** https://www.gov.uk/design-system ✓ (professionalized
  official design) + https://www.spacejam.com/1996/ ✓ (90s pole).
- **Mode:** light is the honest mode; dark only as a "phosphor file" gag —
  prefer light.

## P09 — Corporate Clean / consulting exhibit (McKinsey)

**Character:** the consulting slide as a dashboard — every block title is an
assertion, exhibit number on top, source line at the bottom, watertight
labeling.

- **Typography:** sans system grotesk (Segoe/Arial); **block titles 16–18px
  as assertions** ("Revenue concentrates in three segments"), not topics;
  labels small but complete; everything left-aligned, one format per
  metric.
- **Color:** navy/slate + gray dominate; accent corporate blue; max 4
  categories per chart, series muted; pos/neg serious (dark green/dark
  red), no signal pop colors.
- **Layout:** KPI row → hero chart (span 8) with assertion title → table
  full width → insight text; **exhibit number** ("Exhibit 1") small top
  right per block; source line mandatory; density comfortable.
- **Lines/frames:** fine solid lines, clear table header separation, radius
  2px (slide corner), no shadows.
- **Tokens:** `--font: -apple-system, 'Segoe UI', …` · `--accent: #1f5fbf` /
  dark `#6ea8ff` · `--radius: 2px` · `--border: #d9dee5` · `series:`
  blue/gray order (#2c5f8a, #7c8ea3, #b9c4d1, #3d3d3d).
- **Fits for:** management reports, board summaries, decision papers.
- **Reference:** https://www.mckinsey.com/featured-insights ✓
  ("Chart of the Week")

## P10 — Dark-Tech / Neon (cyberpunk-light)

**Character:** nocturnal control deck — blue-black ground, ONE electric
accent, hairlines instead of glow; neon as a hue, never as a shine.

- **Typography:** technical grotesk for UI, mono for values/axes; caps
  labels with wide tracking (0.1em) for the console effect; numbers mono
  tabular.
- **Color:** blue-black grounds (#0a0f1e), surfaces barely set off; accent
  electric (cyan #22d3ee **or** magenta — only one); pos/neg as cold
  counterpoles (teal/cold red).
- **Layout:** dense and panel-like, but disciplined in the 12-column grid;
  density compact.
- **Lines/frames:** 1px hairlines in dark blue (#1c2a44), radius 4–6px.
  **Explicitly forbidden:** glow shadows, gradients, gradient text — the
  cyberpunk effect comes from hue + hairline + dark ground.
- **Tokens:** `--bg: #0a0f1e` · `--surface: #0e1628` · `--border: #1c2a44` ·
  `--accent: #22d3ee` · `--pos: #2dd4bf` · `--neg: #fb7185` · `--radius:
  4px` · light mode = "cleanroom": white + cyan + hairlines. `series:`
  6 cold tones.
- **Fits for:** tech/crypto/gaming metrics, streaming and dev monitoring
  with style.
- **Reference:** https://www.cyberpunk.net/ ✓ (pop-culture anchor of the
  aesthetic)
- **Honest note:** close to the AI-look cliff — only with a strict
  one-accent rule; "restrained" is mandatory, not optional.

## P11 — Scandi-Minimal (Muuto/IKEA-ish)

**Character:** friendly matter-of-factness — warm light tones, generous
whitespace, soft rounding, quiet colors; the dashboard feels like good
kitchen design.

- **Typography:** humanist grotesk (Verdana line: wide, friendly), moderately
  large values, good line height (1.6); no caps harshness — labels normal
  size, muted.
- **Color:** warm white (#faf9f6), sand/beige surfaces, **muted sage green
  or softened blue as accent** (Muuto logic); pos/neg soft (sage/terracotta
  instead of poison green/hard red).
- **Layout:** few, generous blocks (6–8), **larger gaps (20–24px)** and
  paddings; density comfortable+; hierarchy via span sizes, not frames.
- **Lines/frames:** almost no borders — separation via surface-vs-bg and
  whitespace; radius 10–12px (upper limit!), no shadows.
- **Tokens:** `--font: Verdana, 'Segoe UI', …` · `--bg: #faf9f6` / dark
  `#23211d` (warm charcoal) · `--surface: #f1efe9` / `#2c2a25` ·
  `--border: #e5e1d8` · `--accent: #7d9b76` (sage) · `--radius: 12px` ·
  `--pad: 24px`.
- **Fits for:** health, education, sustainability data, consumer panels.
- **Reference:** https://www.muuto.com/ ✓

## P12 — Data-Pop / Maximalist (The Pudding)

**Character:** data as a story ride — big serif headlines, saturated spot
colors, charts with personality; the dashboard wants to be read *and*
enjoyed.

- **Typography:** large serif display titles (Georgia Bold, 30–40px), sans
  for UI chrome; subheadings as questions ("And who pays the most?");
  personality via type + color, **never via emoji or icons**.
- **Color:** light ground with tone (#fffdf5); saturated spot palette
  (3–5 tones) — **exemption from the one-accent budget only because every
  color encodes a data series** (color still only ever means data).
- **Layout:** scroll story: hero statement → chart + text alternating;
  bold, varied spans; markdown blocks as the narrator between charts.
- **Lines/frames:** almost no lines — color fields, big numbers and
  whitespace structure; radius 8–12px mixed.
- **Tokens:** `--font: Georgia, serif` (display) + sans for UI ·
  `--accent: #ff5c39` (coral) · `--bg: #fffdf5` / dark `#1c1a26` ·
  `series:` 5 saturated tones (#ff5c39, #009f77, #2e6fdb, #f2b705,
  #8a4fff) · `--radius: 10px`.
- **Fits for:** consumer topics, culture/sports/pop culture, audience
  stories.
- **Reference:** https://pudding.cool/ ✓

## P13 — Ops-Density / monitoring console (Bloomberg/Grafana)

**Character:** a wall clock for numbers — extremely dense panels, small
fonts, status colors ticking every second; everything at a glance, nothing
too pretty.

- **Typography:** compact sans (12.5–13px) + mono numbers; units in the
  label; panel titles mini-caps; density compact (pad 10–12px) — the one
  paradigm where tightness itself is the program.
- **Color:** dark graphite preferred (#111318); **amber as accent**
  (Bloomberg heritage, #f59e0b) or neutral + semantic green/red for
  movement; series scale with 6+ distinguishable tones.
- **Layout:** 12-column grid fully used, many small panels (10–14 blocks
  allowed), KPI rows with delta + sparkline; header as a status line with
  timestamp.
- **Lines/frames:** 1px panels, radius 4px, panel titles with
  border-bottom; no shadows.
- **Tokens:** `--bg: #111318` / light `#f4f4f2` ("trading floor by day") ·
  `--surface: #171a21` / `#ececea` · `--accent: #f59e0b` · `--pos: #34d399` ·
  `--neg: #f87171` · `--radius: 4px` · density compact.
- **Fits for:** monitoring, SLOs/SLAs, market data, race telemetry.
- **Reference:** https://play.grafana.org/ ✓ (live demo dashboards) — amber
  ancestor: Bloomberg Terminal
  (https://en.wikipedia.org/wiki/Bloomberg_Terminal ✓).

## P14 — Neumorphism / Soft-UI (honest verdict: BLOCKED)

**Character:** extruded plastic look — monochrome surfaces, double shadow
(light top-left, shadow bottom-right), everything appears pressed/raised.

- **Honest assessment for dashboards: unsuitable.** (1) The look lives off
  low-contrast surfaces — exactly what destroys data readability (heatmaps,
  bars, tables); the "neutral scale must carry" rule inverts. (2) It
  strictly needs a shadow budget → conflicts with "shadows stay neutral and
  small". (3) Typical radii 16–24px break the 12px cap. (4) A 2020s trend
  with high "AI/dated" look risk. (5) Light-mode-only (dark neumorphism
  collapses completely).
- **Verdict:** **not in the rotation.** If ever reconsidered: only as pure
  chrome style with completely untouched data elements — practically not
  separable, therefore blocked.
- **Tokens (for documentation, if ever):** `--bg == --surface: #e6e7ee` ·
  `--shadow: -9px -9px 18px #fff, 9px 9px 18px #c8cad0` · `--radius: 20px`
  (breaks the radius cap — another argument against).
- **Reference:** https://neumorphism.io/ ✓ ·
  https://en.wikipedia.org/wiki/Neumorphism ✓

---

## Focal signature (mandatory per paradigm — learned the hard way)

Every paradigm application MUST define exactly one signature element that
catches the first view (examples): P01 masthead rule · P03 ink threshold ·
P07 Bauhaus primary form · P09 exhibit counter · P11 sage title band with
dark ink type. Without a signature the result reads as generated.

## Shuffle recommendation

**Core rotation (8 — use immediately):**
**P01 Swiss · P02 Editorial · P03 Tufte · P04 Bento/SaaS · P05 Terminal ·
P09 Corporate · P11 Scandi · P13 Ops-Density**

Rationale: maximum visual distinctiveness (paper serif vs. grid grotesk vs.
mono console vs. amber wall clock), all 8 in light+dark, all anti-slop
compliant, all low-risk — and they cover the four axes dashboards swing
between: *reading vs. operating*, *warm vs. neutral*, *dense vs. airy*,
*story vs. status*.

**Extended to 10 (when the rotation should feel broader):** **P12 Data-Pop**
(for pop-culture/consumer datasets) and **P07 Bauhaus** (for campaign-style
stories).

**Second wave / situational:** **P06 Brutalism** (risk: quickly reads
unprofessional — only if the story tolerates provocation), **P08
Retro-Print** (strong character but niche: administrative/historical data;
light-first), **P10 Neon** (tech/gaming audiences only, strictly
"restrained").

**Blocked:** P14 Neumorphism (see there).

**Switching rules for the agent:**
1. Choose the paradigm to fit the story, not the mood: newsroom for
   narration, ops-density for monitoring, corporate for decisions — the
   shuffle draws from the core rotation, discards candidates whose "fits
   for" rule contradicts the story, and draws again.
2. Never the same paradigm twice in a row (across a user's sessions, too).
3. Decide light/dark separately (OS preference/manifest override); for P08
   prefer light.
4. For mixed datasets (e.g. telemetry + story) the dominant reading wins:
   monitoring → P13, feature/story → P02/P12.
