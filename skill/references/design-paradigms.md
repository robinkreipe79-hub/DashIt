# DashIt Design-Paradigmen — kuratierte Arbeitsliste (P01–P14)

> **Zweck:** Shuffle-Pool echter, unterscheidbarer Design-Paradigmen für DashIt-Dashboards.
> Ein Paradigma ist immer **Struktur + Typografie + Farbe + Raster zusammen** — nie nur
> eine Farbpalette (das war der Fehler der alten 4 Themes). Partner-Dokumente:
> `references/design-rules.md` (Anti-Slop-Checkliste), `research/design-paradigms.md`
> (Belege + SLOP-01..20). Stand: 2026-11-12. Referenz-URLs geprüft (HTTP 200 bzw. Inhalt).

## Nutzung durch den Skill/Agenten

- **Shuffle (Default):** Agent würfelt ein Paradigma aus der Kernrotation (s. unten) und
  begründet die Wahl im Manifest. Kein Paradigma zweimal hintereinander.
- **User-Override:** User kann ein Paradigma namentlich verlangen (`P07 Bauhaus`, "so wie
  The Economist", "Terminal-Style") — dann greift die Auswahlregel des jeweiligen Paradigmas.
- **Zwei Dimensionen:** `paradigm` (Layout/Typo/Farb-Logik) × `mode` (hell/dunkel).
> Empfehlung fürs Manifest: `theme: {paradigm: "swiss", mode: "light"}` statt flacher Strings.
- **Regeln gelten paradigmenübergreifend:** tabular-nums, Kontextpflicht bei KPIs,
  Ein-Akzent-Budget, keine Icons/Deko (SLOP-Katalog). Paradigmen ändern nur, *wie* die
  Regeln aussehen — nie die Regeln selbst.

## Token-Mapping (Engine-Rollen)

Die Engine kennt: `--bg --surface --border --text --muted --accent --pos --neg --grid`
sowie `--font --font-num`, Dichte über `--pad/--fs`, Theme-Daten zusätzlich `series[8]`
(Kategorienskala) und `seq[4]` (Sequenzskala). **Erweiterung nötig (M3+):** `--radius`
(Heute hartkodiert 8px) und `--radius-s`. Die Werte hier sind Startpunkte, keine Dogmen —
aber Radius > 12px bleibt SLOP-06-verboten.

**System-Font-Stacks (self-contained, keine Downloads):**

| Charakter | Stack |
|---|---|
| Grotesk neutral | `-apple-system, 'Segoe UI', system-ui, sans-serif` |
| Grotesk schweizerisch | `'Helvetica Neue', Helvetica, Arial, system-ui, sans-serif` |
| Serif (Editorial) | `Georgia, 'Times New Roman', serif` |
| Mono (Terminal) | `'Cascadia Code', 'JetBrains Mono', Consolas, 'SF Mono', Menlo, 'Courier New', monospace` |
| Typewriter (Akten) | `'Courier New', Consolas, monospace` |
| Geometrisch (Bauhaus) | `'Century Gothic', 'URW Gothic', 'Trebuchet MS', system-ui, sans-serif` |
| Menschlich-freundlich | `Verdana, 'Segoe UI', system-ui, sans-serif` |

## Schnellübersicht

| Nr | Paradigma | Hell | Dunkel | Dichte | Risiko | Rotation |
|---|---|---|---|---|---|---|
| P01 | Swiss/International | ✓ | ✓ | comfortable | niedrig | **Kern** |
| P02 | Editorial/Newsroom | ✓ | ✓ | comfortable | niedrig | **Kern** |
| P03 | Data-Ink/Tufte | ✓ | ✓ | compact | niedrig | **Kern** |
| P04 | Bento/SaaS (Geist) | ✓ | ✓ | comfortable | niedrig | **Kern** |
| P05 | Terminal/Mono | ✓ (Printout) | ✓ | compact | niedrig | **Kern** |
| P06 | Brutalismus | ✓ | ✓ | comfortable | **hoch** | Welle 2 |
| P07 | Bauhaus | ✓ | ✓ | comfortable | mittel | Kern (Platz 10) |
| P08 | Retro-Print/Amtlich | ✓ | bedingt | comfortable | mittel | Welle 2 |
| P09 | Corporate Clean | ✓ | ✓ | comfortable | niedrig | **Kern** |
| P10 | Dark-Tech/Neon | ✓ (Cleanroom) | ✓ | compact | mittel | situativ |
| P11 | Scandi-Minimal | ✓ | ✓ | comfortable+ | niedrig | **Kern** |
| P12 | Data-Pop/Pudding | ✓ | ✓ | comfortable | mittel | Kern (Platz 9) |
| P13 | Ops-Dichte/Monitoring | ✓ | ✓ | compact | niedrig | **Kern** |
| P14 | Neumorphism | ~ | ✗ | — | sehr hoch | **gesperrt** |

12 von 14 Paradigmen funktionieren in beiden Modi (Anforderung: ≥ 8 ✓).
Bestands-Mapping: `light`/`dark` ≈ P04, `editorial` ≈ P02, `mono` ≈ P05 — die jetzigen
4 Themes sind also bereits 4 Paradigmen-Keime, keine Farbvarianten.

---

## P01 — Swiss / International Typographic Style

**Charakter:** Sachliche Objektivität — ein strenges Raster und eine Grotesk tragen alles,
Dekoration existiert nicht; der Inhalt ist das Design.

- **Typo:** Grotesk (Helvetica-Linie), Headlines groß und eng getrackt (letter-spacing −0.02em),
  linksbündiger Flattersatz; klare Sprünge in der Größenskala (~Faktor 1.5); Labels klein in
  Versalien mit weitem Tracking (0.08em); Zahlen gleiche Grotesk, tabular-nums.
- **Farben:** Papier-Weiß + fast-Schwarz + **genau ein kräftiger Ton** (klassisch Rot);
  Grau nur für Sekundärstufen; harte Kontraste, keine Verläufe, keine Transparenz.
- **Layout:** Strenges 12er-Modulraster mit **asymmetrischen** Spans (z. B. 5/7, 4/8),
  großzügiger Weißraum, Wichtigstes oben links; Dichte comfortable.
- **Linien/Rahmen:** Haarlinien, wenige, exakt durchgezogen. Blöcke werden bevorzugt durch
  Linien + Weißraum getrennt, nicht durch Boxen.
- **Tokens:** `--font/--font-num: 'Helvetica Neue', Helvetica, Arial, …` · `--accent: #d0021b`
  (hell) / `#ff5a5f` (dunkel), dunkler Modus: #111 + weiße Grotesk · `--radius: 0` ·
  `--pad: 20–24px` · `--border: #dcdcdc` / `#2e2e2e` · `series:` gedeckte Gegenfarben
  (Schwarz, Rot, Blau, Grau-Blau).
- **Passt für:** öffentliche Daten, Forschung/Statistik, alles, wobei Neutralität zählt.
- **Referenz:** https://en.wikipedia.org/wiki/International_Typographic_Style ✓

## P02 — Editorial / Newsroom (FT/Economist)

**Charakter:** Grafik-Journalismus — warmes Papier, Serifen-Text, Charts mit direkten
Labels statt Legenden; das Dashboard liest sich wie ein Zeitungsartikel.

- **Typo:** Serif (Georgia-Linie) für Titel/Fließtext; **Zahlen und Achsen in Grotesk**
  (Georgia hat Old-Style-Figuren — für Werte ungeeignet). Hierarchie: kleine Versal-Dachzeile
  → große Serif-Headline → einzeilige Unterzeile → Chart → Quelle.
- **Farben:** Warmes Papier (#faf9f7), Tinte fast-Schwarz; Akzent tiefes Teal (FT: #0d7680)
  oder Claret (#990f3d) — **nur eines**; Kategorienskala gedeckt, niedrig gesättigt.
- **Layout:** Hero-Chart breit (span 8–12) mit Annotation/Threshold, darunter 2-spaltige
  Kolumnen wie im Feuilleton; Tabellen mit Quellenzeile; Dichte comfortable.
- **Linien/Rahmen:** Feine Trennlinien, **doppelte Linie unter der Headline** (Zeitungssignet),
  Boxen nur mit Hairline oder ganz ohne — Trennung über Linien.
- **Tokens:** `--font: Georgia, 'Times New Roman', serif` · `--font-num: 'Helvetica Neue', …` ·
  `--accent: #0d7680` / dunkel: #4fd1c5 auf #1a202c · `--radius: 0–2px` · `--bg: #faf9f7` /
  `#171a20` · `series:` FT-artig entsättigt (#0f5499, #b8860b, #5f5b52 …).
- **Passt für:** Storytelling-Dashboards, Daten-Essays — „ein Dashboard = ein Artikel".
- **Referenz:** https://ft-interactive.github.io/visual-vocabulary/ ✓ (FT Visual Vocabulary)

## P03 — Data-Ink / Tufte-Minimalismus

**Charakter:** Maximaler Daten-Tinten-Anteil — jede gedruckte Linie trägt Information;
Chrome wird weggekürzt, die Daten füllen die Fläche selbst.

- **Typo:** Serif (Georgia) fürs Narrativ in Textgröße; **Sparklines und Zahlen stehen
  inline im Fließtext**; keine KPI-Monumente — Werte kaum größer als Text; kleine Skala.
- **Farben:** Weiß/Papier + Tinte; ein sparsamer Akzent (Slate-Blau) nur für die
  Kernserie; Sequenzen über Grau-Abstufungen (`seq` monochrom), keine bunten Kategorien.
- **Layout:** Small Multiples statt einem Riesenchart; breite Randspalte für Annotationen;
  Blöcke **ohne Kartenrahmen** — nur Weißraum trennt; Dichte compact.
- **Linien/Rahmen:** Achsen nur wo nötig, Gridlines fast unsichtbar (#f0f0ee) oder weg;
  keine Boxen, keine Border um Charts.
- **Tokens:** `--font: Georgia, serif` (auch `--font-num`) · `--accent: #3b5b8c` /
  `#93b0dd` (dunkel) · `--radius: 0` · `--border: transparent` (Blöcke rahmenlos!) ·
  `--grid: #f2f1ec` / `#242622` · `seq: [Weiß→Grau→Schwarz]` monochrom.
- **Passt für:** dichte Analysen, viele kleine Zeitreihen, Experten-Publikationen.
- **Referenz:** https://www.edwardtufte.com/tufte/ ✓

## P04 — Bento / SaaS-Dashboard (Vercel/Geist, Linear)

**Charakter:** Produkt-Dashboard-Ästhetik — eine neutrale Grau-Skala trägt das Layout,
KPI-Karten mit Sparkline und Delta, exakt eine Akzentfarbe; heutiger DashIt-Default.

- **Typo:** moderne Grotesk (system-ui), Basis 13–14px; wenige Gewichte (400/600/700);
  Werte groß (30–36px) mit leicht negativem Tracking; alles tabular-nums.
- **Farben:** Neutral-Skala in 8–10 Stufen; bg/surface nah beieinander (#fff/#f7f7f8);
  Akzent Blau oder Teal; pos/neg semantisch und dezent; Farbe kodiert nie Deko (Geist-Regel).
- **Layout:** Bento-Grid **mit echten Span-Hierarchien** (≥ 2 verschiedene Spans ab
  3 Blöcken — SLOP-19); Karten mit 1px Border, gap 12–16px; Dichte comfortable.
- **Linien/Rahmen:** 1px Border auf allem, Radius konsistent 8px, Schatten praktisch
  keiner (nur Elevation), Border statt Schatten.
- **Tokens:** direkt die Engine-Themes `light`/`dark` · `--accent: #2563eb` / `#60a5fa` ·
  `--radius: 8px` · `--pad: 20/12px` · `series:` wie vorhanden.
- **Passt für:** Produkt-/Betriebs-Metriken, alles, was „wie ein Tool gebaut" wirken soll.
- **Referenz:** https://vercel.com/geist/introduction ✓ (+ https://linear.app/method ✓)

## P05 — Terminal / Developer-Mono

**Charakter:** Konsolen-Ästhetik — alles Monospace, Daten als Text, tmux-artige Panels
mit ASCII-Anmutung statt Grafik-Chrome.

- **Typo:** Mono überall (Cascadia/Consolas); kleine Basis (13px), Größenkontrast
  gering-hart; UI-Chrome als `[eckige Klammern]`, `>`-Prompts oder `$`-Prefixe;
  Header wie eine tmux-Statuszeile (invertiert oder unterstrichen).
- **Farben:** Near-black + hellgrüner oder weißer Text; Akzent = Grün (gedämpft #4ade80,
  niemals Leucht-Neon) oder schlicht Weiß; pos/neg hell grün/rot mit Kontrast-Check.
- **Layout:** zeilenorientiert, maximale Dichte (compact: pad 10–12px, fs 13px);
  Panels als tmux-Splits (1px Rahmen); Dividenden als ASCII (`────`).
- **Linien/Rahmen:** Mono-Rahmen 1px, gestrichelte Trenner erlaubt, Radius 0.
- **Tokens:** Engine-Theme `mono` als Basis · `--accent: #4ade80` (dunkel) /
  `#0a7a33` (heller „Printout"-Modus: Papier + grüne Tinte) · `--radius: 0` ·
  Dichte compact · `series:` Helligkeits-Staffelung einer Hue.
- **Passt für:** Dev-/Infra-Metriken, Logs, jedes Entwickler-Publikum.
- **Referenz:** https://htop.dev/ ✓ (htop = das Referenz-Terminal-Dashboard)

## P06 — (Neo-)Brutalismus

**Charakter:** Rohe Ehrlichkeit — dicke schwarze Rahmen, harte Offset-Schatten,
System-Fonts, keine Beschönigung; das Dashboard bekennt Farbe.

- **Typo:** System-Sans (Arial) oder Mono; sehr große Headline (32px+), konsequent
  linksbündig; keine Fineinstellung, keine Versalien-Feinheiten.
- **Farben:** Weiß/Bone + Schwarz + 1–2 satte Flat-Farben (Gelb, Rot) als Blockflächen;
  Kontrast maximal; **keine Verläufe, keine Transparenz, keine Schatten-Weichheit**.
- **Layout:** blockig, dicke Rahmen; versetzte Schatten `4px 4px 0 #000` (hart, ohne
  Blur — kein Glow, SLOP-08-konform, da neutral+hart); Dichte comfortable.
- **Linien/Rahmen:** 2–3px Schwarz; der Rahmen **ist** das Design; Radius 0.
- **Tokens:** `--border: #000 2px` · `--radius: 0` · neuer Token `--shadow: 4px 4px 0 #000`
  (hell) / `#fff`-Variante auf dunkel · `--accent: #ffd60a` · `--font: Arial, system-ui` ·
  `series:` maximal 3 Flat-Farben + Schwarz.
- **Passt für:** provokante One-Pager, Kultur/Events, Aufmerksamkeits-Storys.
- **Referenz:** https://brutalistwebsites.com/ ✓
- **Ehrlich:** kann schnell „unprofessionell" wirken — deshalb nur Welle 2, nie für
  Business/Operating-Daten.

## P07 — Bauhaus / Konstruktivismus

**Charakter:** Geometrie als Rhetorik — Kreis, Balken, Diagonale in Primärfarben auf
hellem Grund; das Dashboard arbeitet wie ein Plakat.

- **Typo:** geometrische Grotesk (Century-Gothic-/Futura-Linie), **Versal-Headlines mit
  weitem Tracking**; Zahlen groß und rund; strenge Ausrichtung an Achsen.
- **Farben:** Primärfarben Gelb/Rot/Blau + Schwarz/Weiß/Bone, alles flach (0 Verlauf);
  **eine** Primärfarbe ist Akzent, die anderen zwei gehören den Serien.
- **Layout:** klare Zonierung in wenige große Blöcke, ein starker geometrischer Anker
  (z. B. ein großer Balken-Chart als Held), asymmetrisch, aber balanciert; Dichte
  comfortable.
- **Linien/Rahmen:** dicke schwarze Linien (2–4px), Kontrast dick/dünn als Prinzip;
  Radius 0 (Quadrat = ehrliche Form).
- **Tokens:** `--font: 'Century Gothic', 'URW Gothic', 'Trebuchet MS', …` ·
  `--accent: #e63312` (rot) oder #1547c8 (blau) · `--radius: 0` · `--border: #111` ·
  `series: [Schwarz, Rot, Blau, Gelb, Grau]` · `seq:` Rot→Gelb-Staffelung.
- **Passt für:** Kampagnen-/Jubiläums-Dashboards, Ausstellungen, Daten mit plakativer
  Kopfaussage.
- **Referenz:** https://www.bauhaus-dessau.de/en/ ✓ (Stiftung Bauhaus Dessau)
- **Achtung:** keine Donut-/Ring-Inflation (SLOP-16) — Geometrie über Balken und
  Positionen, nicht über Kreise pro KPI.

## P08 — Retro-Print / Amtlich (90er Zeitung & Behörde)

**Charakter:** Behördenakte trifft Zeitungstableau — Papier, Schreibmaschinen-Akzente,
dick/dünn-Liniengefüge, tabellenlastige Gründlichkeit.

- **Typo:** Serif (Times/Georgia) für Text; **Typewriter-Mono ('Courier New')** für
  Aktenzeichen, Labels, Stempel; Überschriften gesperrte Versalien; Zahlen Serif,
  tabular-nums, bündig rechts.
- **Farben:** Off-White-Papier (#fbfaf4), Tinten-Schwarzblau (#1a1d2e); Akzent
  Behördenblau (#1a4480) oder Stempelrot (sparsam!); alle Farben leicht entsättigt wie
  im Vierfarbdruck.
- **Layout:** formularartig: Kopfzeile mit „Aktenzeichen/Datum/Stand", Tabellen als
  Rückgrat, Blöcke über volle Breite; Dichte comfortable, gap kleiner (12px).
- **Linien/Rahmen:** 1px- und 3px-Linien im Wechsel (Zeitungsregel), gestrichelte
  Trenner, „Stempel"-Kasten mit doppelter Umrandung als bewusstes Element (max. 1×).
- **Tokens:** `--font: Georgia, 'Times New Roman', serif` · `--font-num: 'Courier New', …`
  · `--accent: #1a4480` · `--radius: 0` · `--border: #c9c4b4` · `--bg: #fbfaf4` ·
  `series:` Druck-entsättigt (#7a4a2b, #4a5d23, #6b3555 …).
- **Passt für:** öffentliche Statistik, Verwaltungs-/Transparenzdaten, historische
  Serien; auch als bewusster Stilbruch in internen Reports.
- **Referenz:** https://www.gov.uk/design-system ✓ (professionalisiertes Amt-Design)
  + https://www.spacejam.com/1996/ ✓ (90er-Pol).
- **Modus:** hell ist der ehrliche Modus; dunkel nur als „Phosphor-Akte"-Gag — hell
  priorisieren.

## P09 — Corporate Clean / Consulting-Exhibit (McKinsey)

**Charakter:** Die Beratungsfolie als Dashboard — jeder Blocktitel ist eine Aussage,
Exhibit-Nummer oben, Quellenzeile unten, wasserdicht gelabelt.

- **Typo:** serifenlose Systemgrotesk (Segoe/Arial); **Blocktitel 16–18px als
  Behauptung** („Der Umsatz konzentriert sich auf drei Segmente"), nicht als Thema;
  Labels klein, aber vollständig; alles linksbündig, ein Format pro Metrik.
- **Farben:** Navy/Slate + Grau dominiert; Akzent Corporate-Blau; max. 4 Kategorien im
  Chart, Serien gedeckt; pos/neg ernst (dunkelgrün/dunkelrot), keine Signal-Popfarben.
- **Layout:** KPI-Zeile → Hero-Chart (span 8) mit Aussage-Titel → Tabelle voll breit →
  Insight-Text; **Exhibit-Nummer** („Exhibit 1") klein oben rechts pro Block;
  Quellenzeile Pflicht; Dichte comfortable.
- **Linien/Rahmen:** feine durchgezogene Linien, klare Tabellen-Header-Trennung,
  Radius 2px (Folienecke), keine Schatten.
- **Tokens:** `--font: -apple-system, 'Segoe UI', …` · `--accent: #1f5fbf` / dunkel
  `#6ea8ff` · `--radius: 2px` · `--border: #d9dee5` · `series:` Blau/Grau-Ordnung
  (#2c5f8a, #7c8ea3, #b9c4d1, #3d3d3d).
- **Passt für:** Management-Reports, Board-Summies, Entscheidungsvorlagen.
- **Referenz:** https://www.mckinsey.com/featured-insights ✓ („Chart of the Week")

## P10 — Dark-Tech / Neon (Cyberpunk-light)

**Charakter:** nächtliches Kontroll-Deck — blauschwarzer Grund, EINE elektrische
Akzentfarbe, Hairlines statt Glow; Neon als Farbton, nie als Leuchten.

- **Typo:** technische Grotesk fürs UI, Mono für Werte/Achsen; Versal-Labels mit weitem
  Tracking (0.1em) für den Konsole-Effekt; Zahlen mono tabular.
- **Farben:** blauschwarze Böden (#0a0f1e), Flächen kaum abgesetzt; Akzent elektrisch
  (Cyan #22d3ee **oder** Magenta — nur eins); pos/neg als kalte Gegenpole (Teal/Kaltrot).
- **Layout:** dicht und panelartig, aber diszipliniert im 12er-Raster; Dichte compact.
- **Linien/Rahmen:** 1px Hairlines in dunklem Blau (#1c2a44), Radius 4–6px.
  **Explizit verboten:** Glow-Schatten, Verläufe, Gradient-Text (SLOP-01/08/17) — die
  Cyberpunk-Wirkung entsteht aus Hue + Hairline + dunklem Grund.
- **Tokens:** `--bg: #0a0f1e` · `--surface: #0e1628` · `--border: #1c2a44` ·
  `--accent: #22d3ee` · `--pos: #2dd4bf` · `--neg: #fb7185` · `--radius: 4px` ·
  heller Modus = „Cleanroom": Weiß + Cyan + Hairlines. `series:` 6 kalte Töne.
- **Passt für:** Tech-/Crypto-/Gaming-Metriken, Streaming- und Dev-Monitoring mit Stil.
- **Referenz:** https://www.cyberpunk.net/ ✓ (Pop-Kultur-Anker der Ästhetik)
- **Ehrlich:** SLOP-nah — nur mit strikter Ein-Akzent-Regel; „dezent" ist Pflicht,
  nicht Option.

## P11 — Scandi-Minimal (Muuto/IKEA-artig)

**Charakter:** freundliche Sachlichkeit — warme helle Töne, großzügiger Weißraum,
sanfte Rundungen, leise Farben; das Dashboard wirkt wie gutes Küchendesign.

- **Typo:** menschliche Grotesk (Verdana-Linie: breit, freundlich), moderat große Werte,
  gute Zeilenhöhe (1.6); keine Versalien-Härte — Labels normal groß, muted.
- **Farben:** Warmweiß (#faf9f6), Sand-/Beige-Flächen, **gedecktes Salbeigrün oder
  Gedämpft-Blau als Akzent** (Muuto-Logik); pos/neg weich (Salbei/Terrakotta statt
  Giftgrün/Knallrot).
- **Layout:** wenige, großzügige Blöcke (6–8), **größere Gaps (20–24px)** und Paddings;
  Dichte comfortable+; Hierarchie über Span-Größen, nicht über Rahmen.
- **Linien/Rahmen:** kaum Borders — Trennung über surface-vs-bg-Flächen und Weißraum;
  Radius 10–12px (Obergrenze SLOP-06!), keine Schatten.
- **Tokens:** `--font: Verdana, 'Segoe UI', …` · `--bg: #faf9f6` / dunkel `#23211d`
  (warmes Charcoal) · `--surface: #f1efe9` / `#2c2a25` · `--border: #e5e1d8` ·
  `--accent: #7d9b76` (Salbei) · `--radius: 12px` · `--pad: 24px`.
- **Passt für:** Gesundheits-, Bildungs-, Nachhaltigkeitsdaten, Konsumenten-Panels.
- **Referenz:** https://www.muuto.com/ ✓

## P12 — Data-Pop / Maximalist (The Pudding)

**Charakter:** Daten als Story-Fahrt — große Serifen-Headlines, satte Spot-Farben,
Charts mit Persönlichkeit; das Dashboard will gelesen *und* genossen werden.

- **Typo:** große Serif-Display-Titel (Georgia Bold, 30–40px), Sans fürs UI-Chrome;
  Zwischenüberschriften als Fragen („Und wer zahlt am meisten?"); Persönlichkeit über
  Typo + Farbe, **nie über Emoji oder Icons** (SLOP-02/10).
- **Farben:** heller Grund mit Ton (#fffdf5); satte Spot-Palette (3–5 Töne) —
  **Ausnahme vom Ein-Akzent-Budget nur, weil jede Farbe eine Daten-Serie kodiert**
  (SLOP-09 bleibt: Farbe nur mit Datenbezug).
- **Layout:** Scroll-Story: Hero-Statement → Chart + Text im Wechsel; mutige,
  unterschiedliche Spans; Markdown-Blöcke als Erzähler zwischen den Charts.
- **Linien/Rahmen:** kaum Linien — Farbflächen, große Zahlen und Weißraum gliedern;
  Radius 8–12px gemischt.
- **Tokens:** `--font: Georgia, serif` (Display) + Sans für UI · `--accent: #ff5c39`
  (Koralle) · `--bg: #fffdf5` / dunkel `#1c1a26` · `series:` 5 satze Töne
  (#ff5c39, #009f77, #2e6fdb, #f2b705, #8a4fff) · `--radius: 10px`.
- **Passt für:** Verbraucher-Themen, Kultur/Sport/Popkultur, Publikums-Storys.
- **Referenz:** https://pudding.cool/ ✓

## P13 — Ops-Dichte / Monitoring-Console (Bloomberg/Grafana)

**Charakter:** Wanduhr für Zahlen — extrem dichte Panels, kleine Fonts, Statusfarben
ticken im Sekundentakt; alles auf einen Blick, nichts zu hübsch.

- **Typo:** kompakte Sans (12.5–13px) + Mono-Zahlen; Einheiten im Label; Panel-Titel
  mini-caps; Dichte compact (pad 10–12px) — der einzige Paradigmenfall, in dem
  Enge selbst Programm ist.
- **Farben:** dunkler Graphit bevorzugt (#111318); **Amber als Akzent** (Bloomberg-Erbe,
  #f59e0b) oder neutral + semantisch Grün/Rot für Bewegung; Serienskala mit 6+
  unterscheidbaren Tönen.
- **Layout:** 12er-Raster voll ausgenutzt, viele kleine Panels (10–14 Blöcke erlaubt),
  KPI-Zeilen mit Delta + Sparkline; Header als Statuszeile mit Stand/Uhrzeit.
- **Linien/Rahmen:** 1px Panels, Radius 4px, Panel-Titel mit Border-bottom; keine
  Schatten.
- **Tokens:** `--bg: #111318` / hell `#f4f4f2` („Trading Floor am Tag") ·
  `--surface: #171a21` / `#ececea` · `--accent: #f59e0b` · `--pos: #34d399` ·
  `--neg: #f87171` · `--radius: 4px` · Dichte compact.
- **Passt für:** Monitoring, SLOs/SLAs, Marktdaten, Race-Telemetrie (F1-Dataset!).
- **Referenz:** https://play.grafana.org/ ✓ (live Demo-Dashboards) — Amber-Urahn:
  Bloomberg Terminal (https://en.wikipedia.org/wiki/Bloomberg_Terminal ✓).

## P14 — Neumorphism / Soft-UI (ehrliche Bewertung: GESPERRT)

**Charakter:** extrudierter Plastik-Look — einfarbige Flächen, doppelter Schatten
(Licht oben links, Schatten unten rechts), alles wirkt gedrückt/stehend.

- **Ehrliche Bewertung für Dashboards: ungeeignet.** (1) Der Look lebt von
  Low-Contrast-Flächen — genau das, was Datenlesbarkeit (Heatmaps, Balken, Tabellen)
  zerstört; Geist/Polaris-Regel „Neutral-Skala muss tragen" gilt Gegenteiliges.
  (2) Braucht zwingend Schatten-Budget → Konflikt mit SLOP-08 (Schatten nur neutral +
  klein). (3) Typische Radien 16–24px verletzen SLOP-06 (>12px). (4) 2020er-Trend mit
  hohem „KI/Dated"-Look-Risiko. (5) Hell-Modus-only (dunkler Neumorphism
  kollabiert komplett).
- **Verdict:** **Nicht in die Rotation.** Falls je wieder diskutiert: nur als reiner
  Chrome-Stil mit komplett unberührten Daten-Elementen — praktisch nicht sauber
  trennbar, deshalb gesperrt.
- **Tokens (falls doch, zur Dokumentation):** `--bg == --surface: #e6e7ee` ·
  `--shadow: -9px -9px 18px #fff, 9px 9px 18px #c8cad0` · `--radius: 20px`
  (verletzt SLOP-06 — weiteres Argument dagegen).
- **Referenz:** https://neumorphism.io/ ✓ · https://en.wikipedia.org/wiki/Neumorphism ✓

---

## Focal Signature (Pflicht je Paradigma — D10-Lehre, 0:10)

Jede Paradigma-Umsetzung MUSS genau ein Signatur-Element definieren, das
den ersten Blick fängt (Beispiele): P01 Masthead-Regel · P03 Tinte-Schwelle
· P07 Bauhaus-Primärform · P09 Exhibit-Zähler · P11 Salbei-Titelband mit
dunkler Ink-Typo. Ohne Signatur wirkt das Ergebnis generiert.

## Shuffle-Empfehlung

**Kernrotation (8 — sofort umsetzen):**
**P01 Swiss · P02 Editorial · P03 Tufte · P04 Bento/SaaS · P05 Terminal · P09 Corporate ·
P11 Scandi · P13 Ops-Dichte**

Begründung: maximale visuelle Unterscheidbarkeit (Papier-Serif vs. Raster-Grotesk vs.
Mono-Console vs. Amber-Wanduhr), alle 8 in hell+dunkel, alle SLOP-konform, alle mit
niedrigem Risiko — sie decken zudem die vier Achsen ab, zwischen denen Dashboards
schwanken: *Lesen vs. Operieren*, *warm vs. neutral*, *dicht vs. luftig*, *Story vs. Status*.

**Auf 10 erweitern (wenn die Rotation breiter wirken soll):** **P12 Data-Pop** (für
Popkultur-/Konsumenten-Datasets) und **P07 Bauhaus** (für kampagnenartige Stories).

**Zweite Welle / situativ:** **P06 Brutalismus** (Risiko: wirkt schnell unprofessionell — nur wenn
die Story Provokation verträgt), **P08 Retro-Print** (starker Charakter, aber Nische:
Verwaltungs-/historische Daten; hell-first), **P10 Neon** (nur Tech-/Gaming-Publikum,
strikt „dezent").

**Gesperrt:** P14 Neumorphism (Begründung s. dort).

**Wechselregeln für den Agenten:**
1. Paradigma passend zur Story wählen, nicht nur zur Laune: Newsroom für Erzählung,
   Ops-Dichte für Monitoring, Corporate für Entscheidungen — der Shuffle zieht aus der
   Kernrotation, verwirft Kandidaten, deren Auswahlregel („Passt für") nicht zur Story
   passt, und würfelt neu.
2. Kein Paradigma zweimal hintereinander (auch nicht über Sessions desselben Users).
3. Hell/Dunkel separat entscheiden (OS-Präferenz/Manifest-Override); bei P08 hell
   priorisieren.
4. Bei gemischten Datasets (z. B. F1 = Telemetrie + Story) gewinnt die dominante
   Lesart: Monitoring → P13, Feature/Story → P02/P12.
