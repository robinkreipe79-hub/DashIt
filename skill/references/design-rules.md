# DashIt design rules (distilled from product research — the anti-slop checklist)

Verified against real products (Stripe, Vercel/Geist, Linear, Grafana, Plausible,
Geckoboard, Shopify/Polaris, Maybe Finance) and design-paradigms.md.
Rules 13–34 were learned the hard way: every one of them fixed a concrete,
recurring defect found when real viewers reviewed real generated dashboards.

## Contents

1. The 12 hard-won rules
2. Learned: context, sizing, color semantics (13–18)
3. Learned: reduction, legends, locale (19–21)
4. Learned: identity, contrast, closure, prose (22–25)
5. Learned: quiet vs loud contexts (26)
6. Learned: assertion titles and canvas fit (27–28)
7. Learned: complete artifacts and print-grade curation (29–30)
8. Learned: fewer, bigger units (31)
9. Learned: accent dose window (32)
10. Learned: whitespace rhythm and micro type (33)
11. Learned: compactness and anchors (34)
12. Layout patterns that read as professional

## The 12 hard-won rules

1. **Color encodes meaning, never decoration.** Semantic roles only: accent =
   primary data, pos = gains, neg = losses. Never use color to separate
   categories when position/length already does (Polaris rule).
2. **A number without context is worthless** (Geckoboard). Every kpi gets a
   comparison (delta), a scope (note), or both.
3. **Hierarchy comes from size, not ornament.** Important blocks get larger
   spans; the reader's eye should rank content without reading it.
4. **Bento only with reason.** Mixed cell sizes must reflect importance. A
   perfectly uniform grid of cards is template noise.
5. **"Numbers, bars, lines and tables and not much else."** (Geckoboard's
   founding rule.) Icons, illustrations and decoration subtract credibility.
6. **tabular-nums everywhere numbers align** — columns of digits must line up.
7. **One accent color.** Everything else is a gray scale + pos/neg semantics.
8. **Density is a choice:** comfortable (default) vs compact — never accident.
9. **Losses must be visible.** Negative bars in neg color, pivot cells tinted
   red. Hiding negatives is the classic spin-move readers smell instantly.
10. **Show units and period on every axis and kpi.** "€40K" without "per month,
    2014–2017" is a fragment, not information.
11. **Empty states and truncation are honest:** fewer bars with a note beat a
    wall of noise. The build report tells you when you truncate.
12. **The KI-look signals (auto-checked by the build):** purple/blue gradients,
   emoji-in-circle icons, ghost buttons, border-radius excess, hardcoded colors
   in custom blocks, overload >14 blocks. None of these survive review.

## Learned: context, sizing, color semantics (13–18)

13. **A number with a trend reads as product.** KPI tiles win with sparklines
    and comparison context — a bare number, however big, reads as report.
    Keep cards uniform: color the value, never the card background.
14. **Charts must size to their span.** A 900-unit SVG squeezed into a
    4-column block produces unreadable microtext — labels and bars must keep
    their relative size (the engine maps span→width; never force one width).
15. **Signed metrics keep one color system.** Bars and heatmaps for
    profit-type metrics use pos/neg semantics consistently — do not mix an
    accent-colored bar chart with a red/green heatmap for the same metric.
16. **Whitespace frames content; it must not trail it.** Presentations and
    full-page screenshots end at the content, not at an arbitrary window height.
17. **Colorblind-safe semantics: red/teal, never red/green.** Diverging
    heatmaps and signed bars pair a red family with a teal family — the
    classic colorblind-safe opposition (engine defaults do this now).
18. **One number format per view.** Never mix "$753.10" with "$10.5K" in the
    same chart or table — magnitudes unify (engine compact format enforces
    this). In narrow blocks (span 3–4) cap bars to ~6 and keep labels at
    readable size instead of squeezing a wide chart.

## Learned: reduction, legends, locale (19–21)

19. **Radical reduction beats completeness.** One message → one annotated hero
    chart + minimal support. Readers reward "understood in seconds" over
    "impressive in scope". Annotate the hero: reference lines (thresholds),
    direct labels, one key event marker. Sparklines must NOT repeat the hero.
20. **Every heatmap needs its legend.** Color without a scale is decoration;
    the engine renders min/0/max legends on diverging pivots now.
21. **Locale is a dashboard decision, not an accident.** manifest.locale
    drives all number formatting (engine-enforced); UI language and data
    labels follow it uniformly.

## Learned: identity, contrast, closure, prose (22–25)

22. **Every dashboard needs a Focal Signature.** One deliberate element
    that catches the first view and anchors the identity (a masthead rule,
    exhibit counters, a title band, a split-metric hero). Airy without a
    signature reads as bland and generated.
23. **Contrast is hierarchy.** Background, surface and chart layers must
    step apart clearly; pale-on-pale palettes blur cards into mush. "Light
    and airy" needs DARK ink and at least one saturated anchor.
24. **Close the grid.** No holes under a shorter hero (align row heights or
    span the hero full width); KPI tiles share one baseline; rows end
    flush. Uneven bottoms read as unfinished.
25. **No text walls.** Insight panels scan in bolded key sentences, not
    dense paragraphs; numbers in prose must match the KPI formatting
    exactly (never pre-scale in text what the engine formats in tiles).

## Learned: quiet vs loud contexts (26)

26. **In quiet, purist contexts: keep the identity quiet.** Radical
    reduction alone can still read as "generated" next to a single
    well-set chart; what closes the gap is typographic identity
    (constructivist bands, tracked caps read as "stylized"). The same
    7-unit structure with an editorial-quiet skin — serif headline,
    newspaper rule, grotesk tabular numerals, warm paper — reads as
    deliberate. Loud paradigms for loud contexts; quiet skin for
    quiet ones.

## Learned: assertion titles and canvas fit (27–28)

27. **Assertion titles are complete, grammatical sentences.** Read every
    headline aloud before shipping: a missing head-noun ("…ein
    chinesischer") reads as truncated to a cold viewer and breaks
    credibility in the first second. Verbatim-check the RENDERED title in
    the screenshot, not just the block JSON. This defect recurs — always
    check.
28. **Charts fill their canvas with data.** If the value band hugs one
    edge of a tall chart, fix it: lower `options.height`, densify the
    series, or rescale — dead margin above or below data reads as broken
    layout. Irregular time intervals (2022/2025/2035 in one series) must
    be visibly marked or regularized. KPI sparklines need span ≥ 4; a
    value + delta + note + sparkline squeezed onto a span-3 tile reads as
    clutter, not density.

## Learned: complete artifacts and print-grade curation (29–30)

29. **The screenshot must show the LAST section complete.** Iterate the
    window height until content truly ends, then verify in the full-page
    shot that the final block's last row is fully visible before cropping.
    A mid-table cutoff reads as unfinished and breaks trust instantly —
    it is a shipping bug, not a style choice. (Same class as title
    truncation in rule 27: verify the artifact, not the intention.)
30. **Next to poster-grade design, win on curation, not on counter-shock.**
    A branded editorial poster (one color system, one message, instant
    scan) beats an analytics report on first impression every time. The
    answer is your own print-grade curation: ONE color system over the
    whole page (paradigm accent as signature, not one accent per section),
    one clear camera/hierarchy with breathing room, method notes NEVER in
    the header (footer/notes only), one number-scale system across all
    charts (no M/B mix without a legend, consistent label placement).
    Brutalist raw frames everywhere read as "cut apart", not as identity.

## Learned: fewer, bigger units (31)

31. **For a poster-grade look, radical reduction means FEWER, BIGGER units.**
    Curation alone (rule 30) is not enough; what still loses is scope: a
    37-bar year wall reads as report, not as message. Cap at 5–7 blocks,
    aggregate the hero to at most ~12 bars (eras / top years, not every
    year), give sections visible act dividers (space + rule, not text size
    alone), and cut prose between charts to a single lede — inline-bold
    numbers in flowing paragraphs read as essay. One number format
    page-wide INCLUDING thousands grouping: "882,6M" next to "1.405M" is a
    bug (grep-check it like titles).

## Learned: accent dose window (32)

32. **An accent color has a dose window — measure it like any check.**
    Cutting the accent from dominant (1.8% of page pixels: 156px display
    numeral + full-bleed hero bars → "color dominates the page") down to
    trace (0.4%: thin markers only → "flat, printerly, no visual anchor")
    flipped one loss reason into its opposite; both lose. Keep one accent
    working as THE data color (solid slim bars in the hero are right;
    150px+ numerals and full-bleed panels are not): target roughly
    0.8–1.2% of page pixels and verify with a pixel scan in QA. Same
    lesson for encodings: mixed fill styles per chart (outline vs solid
    vs grey) without a direct label at the bar read as inconsistency,
    not curation — one fill style per chart, and label the exception
    ("katalog-arm") where it is.

## Learned: whitespace rhythm and micro type (33)

33. **Whitespace is rhythm, not void — and micro type has a floor.** Both
    extremes of act spacing lose: 30px dividers read "no pauses, monotone",
    66px empty gaps read "huge empty white space, hierarchy washed out".
    Bind the divider to what follows: act label + one-line kicker sit IN
    the gap, gap-to-next-section small (<24px), gap-after-previous
    moderate (~32px) — the pause carries content, never blank paper.
    Floor for micro typography (ticks, legends, footnotes, table
    captions) is 13px rendered; a hero line chart needs stroke ≥2.5px and
    visible point markers — thin lines at small size read "illegible
    microtext" against any glossy page.

## Learned: compactness and anchors (34)

34. **Calm comes from compactness and anchors, never from stretching.** A
    compact page (1400×3369, tight tables) can lose votes to "no resting
    points"; adding air — stretched dividers, oversized section indexes,
    +277px of page — makes it WORSE ("no resting zone, strenuous to scan,
    reads like a PDF study, everything equally weighted"). Air between
    the same number of units lengthens the scan path; perceived calm
    comes from fewer, larger units (rule 31) plus anchored pauses
    (rule 33), at constant or shorter page height. Budget: page height
    ≲ 2.45 × width for a 3-act longform page (3369/1400 = 2.41 won;
    3646/1400 = 2.60 lost) — check it in QA like any dose window.
    Materiality upgrades that cost zero height (darker secondary text
    ≥4.5:1, hairline table rules, warm ink/paper tokens) are safe and
    reliably read as "premium"; height-costing ornament (oversized index
    numerals) is not.

## Layout patterns that read as professional

- **KPI row first** (3–5 tiles, span 3 each), then the main visual large
  (span 8) with a supporting split (span 4), pivot/table full width, insight
  text next to a ranked bar, footer last.
- **Sparklines near numbers** when trend matters more than value.
- **Ranked bars beat pie charts** for categories — every time.
- **Editorial theme** for storytelling dashboards (serif reads as journalism);
  light/dark for operational monitoring; mono for dev/tool audiences.
