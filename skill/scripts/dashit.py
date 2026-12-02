#!/usr/bin/env python3
"""
dashit — block-based dashboard builder (v1, stdlib only).

CLI:
  dashit.py init <dir>              scaffold a dashboard project
  dashit.py scan <csv>              print a column profile (types, cardinality)
  dashit.py build [dir]             manifest -> build/index.html (+ report)
  dashit.py build --sketch <file>   render with a draft block sketched in
  dashit.py serve [dir] [--port N]  live mode: state bindings + actions over
                                    localhost (see actions.json - commands
                                    never live in the HTML)

Philosophy: the agent DECLARES blocks (JSON),
the engine RENDERS quality. Structural errors fail the build; design rules
are warnings (recommendations, never prohibitions).
"""
import argparse
import csv
import json
import math
import os
import random
import re
import subprocess
import sys
import threading
import urllib.parse
import webbrowser
import zlib
from datetime import datetime
from html import escape
from string import Template

# number formatting locale, set from manifest ("de" | "en", default "en")
LOCALE = "en"


def set_locale(loc: str) -> None:
    global LOCALE
    LOCALE = loc if loc in ("de", "en") else "en"


def _dec(s):
    """decimal separator per locale: 37.1 -> 37,1 (de)"""
    return s.replace(".", ",") if LOCALE == "de" else s


def _grp(x):
    """thousands-grouped integer per locale: 9268 -> 9.268 (de) / 9,268 (en)"""
    s = "{:,.0f}".format(x)
    return s.replace(",", ".") if LOCALE == "de" else s


def _t(de: str, en: str) -> str:
    """UI string per locale (engine text follows manifest locale, like numbers)."""
    return de if LOCALE == "de" else en


# --------------------------------------------------------------------------
# Data loading & typing
# --------------------------------------------------------------------------

DATE_FORMATS = ["%Y-%m-%d", "%Y-%m-%d %H:%M:%S", "%m/%d/%Y", "%d/%m/%Y", "%Y/%m/%d"]


def _try_number(s):
    s2 = s.strip().replace("$", "").replace("%", "").replace("€", "")
    if s2 == "" or s2.upper() in ("NA", "N/A", "NULL", "NAN", "-", "–", "?"):
        return None
    # en-US style: 1,234.56 ; plain: 42
    try:
        if "," in s2 and "." in s2:
            return float(s2.replace(",", ""))
        if "," in s2:
            # ambiguous: 1,234 -> thousands; 1,5 -> not a number in en-US
            parts = s2.split(",")
            if len(parts[-1]) == 3 and all(p.isdigit() for p in parts):
                return float(s2.replace(",", ""))
            return None
        return float(s2)
    except ValueError:
        return None


def _try_date(s):
    t = s.strip()
    if not t or t.upper() in ("NA", "N/A", "NULL", "NAN"):
        return None
    if not re.match(r"^\d{4}-\d{2}-\d{2}", t) and not re.match(r"^\d{1,2}[/.]\d{1,2}[/.]\d{2,4}$", t):
        return None
    for f in DATE_FORMATS:
        try:
            return datetime.strptime(t[:19], f)
        except ValueError:
            continue
    return None


def load_csv(path: str) -> tuple[dict[str, str], list[dict]]:
    """Return (columns {name: type}, rows [dict]). Types: num|date|str."""
    with open(path, newline="", encoding="utf-8-sig") as f:
        reader = csv.DictReader(f)
        raw = list(reader)
    if not raw:
        return {}, []
    cols = {}
    for name in reader.fieldnames:
        vals = [r.get(name, "") for r in raw[:200]]
        nums = [_try_number(v) for v in vals]
        dates = [_try_date(v) for v in vals]
        # NA markers count as missing, not as non-numeric strings
        filled = [v for v in vals
                  if v.strip() and v.strip().upper() not in ("NA", "N/A", "NULL", "NAN")]
        if filled and sum(1 for d in dates if d) / max(len(filled), 1) > 0.9:
            cols[name] = "date"
        elif filled and sum(1 for n in nums if n is not None) / max(len(filled), 1) > 0.8:
            cols[name] = "num"
        else:
            cols[name] = "str"

    def conv(name, v):
        if v is None or v == "":
            return None
        t = cols[name]
        if t == "num":
            return _try_number(v)
        if t == "date":
            return _try_date(v) or v
        return v

    rows = []
    for r in raw:
        rows.append({k: conv(k, v) for k, v in r.items()})
    return cols, rows


# --------------------------------------------------------------------------
# Query engine
# --------------------------------------------------------------------------

def _granulate(v, gran):
    if gran == "year":
        return v.strftime("%Y")
    if gran == "quarter":
        return "%d-Q%d" % (v.year, (v.month - 1) // 3 + 1)
    if gran == "month":
        return v.strftime("%Y-%m")
    if gran == "week":
        return v.strftime("%G-W%V")
    return v.strftime("%Y-%m-%d")


def _sort_key(label):
    # labels are ISO-ish (YYYY, YYYY-Qn, YYYY-MM, dates) or plain strings/numbers
    if isinstance(label, (int, float)):
        return (0, label)
    m = re.match(r"^(\d{4})(?:-?Q(\d)|-(\d{2}))?", str(label))
    if m:
        return (0, str(label))
    return (1, str(label))


def _coerce(val, sample):
    """Coerce a filter value to the column's value type (date/num) so
    gt/lt comparisons never raise TypeError."""
    if isinstance(sample, datetime) and not isinstance(val, datetime):
        return _try_date(str(val)) if isinstance(val, str) else val
    if isinstance(sample, (int, float)) and not isinstance(val, (int, float)):
        return _try_number(str(val))
    return val


def _group_label(v):
    """Group/pivot axis labels: whole floats render as ints (2015.0 -> 2015)."""
    if isinstance(v, float) and v.is_integer():
        return str(int(v))
    return str(v)


def query(rows: list[dict], spec: dict) -> list[tuple]:
    """spec: {source rows, filter?, group_by?, aggregate} -> [(label, value)]."""
    data = rows
    flt = spec.get("filter")
    if flt:
        col = flt.get("column")
        op = flt.get("op", "eq")
        val = flt.get("value")
        vals = flt.get("values")

        def match(r):
            v = r.get(col)
            if op == "eq":
                return v == val
            if op == "neq":
                return v != val
            if op == "in":
                return v in (vals or val)
            if op == "gt":
                return v is not None and v > _coerce(val, v)
            if op == "lt":
                return v is not None and v < _coerce(val, v)
            if op == "notnull":
                return v is not None and v != ""
            return True
        data = [r for r in data if match(r)]

    agg = spec.get("aggregate", {"column": None, "fn": "count"})
    fn = agg.get("fn", "count")
    acol = agg.get("column")

    def agg_value(subset):
        if fn == "count":
            return len(subset)
        vs = [r.get(acol) for r in subset if isinstance(r.get(acol), (int, float))]
        if not vs:
            return 0.0
        if fn == "sum":
            return sum(vs)
        if fn == "avg":
            return sum(vs) / len(vs)
        if fn == "min":
            return min(vs)
        if fn == "max":
            return max(vs)
        raise BuildError("unknown aggregate fn: %s" % fn)

    gb = spec.get("group_by")
    if gb is None:
        return [("", agg_value(data))]
    if isinstance(gb, dict):
        gcol, gran = gb.get("column"), gb.get("granularity")
    else:
        gcol, gran = gb, None
    groups = {}
    for r in data:
        v = r.get(gcol)
        key = _granulate(v, gran) if (gran and isinstance(v, datetime)) else v
        if key is None:
            continue
        groups.setdefault(_group_label(key), []).append(r)
    out = [(k, agg_value(v)) for k, v in groups.items()]
    out.sort(key=lambda kv: _sort_key(kv[0]))
    return out


def pivot_query(rows, spec):
    """rows_dim x cols_dim x aggregate -> (row_labels, col_labels, matrix)."""
    rd, cd = spec.get("rows"), spec.get("columns")
    data = rows
    flt = spec.get("filter")
    if flt:
        data = [r for r in data if r.get(flt.get("column")) in
                (flt.get("values") or [flt.get("value")])]
    agg = spec.get("aggregate", {"column": None, "fn": "count"})
    fn, acol = agg.get("fn", "count"), agg.get("column")

    def val(sub):
        if fn == "count":
            return len(sub)
        vs = [r.get(acol) for r in sub if isinstance(r.get(acol), (int, float))]
        if not vs:
            return 0.0
        return {"sum": sum(vs), "avg": sum(vs) / len(vs), "min": min(vs),
                "max": max(vs)}.get(fn, float(len(vs)))

    rlabels, clabels = set(), set()
    for r in data:
        if r.get(rd) is not None:
            rlabels.add(_group_label(r.get(rd)))
        if cd and r.get(cd) is not None:
            clabels.add(_group_label(r.get(cd)))
    rlabels = sorted(rlabels, key=_sort_key)
    clabels = sorted(clabels, key=_sort_key)
    matrix = {}
    for r in data:
        rk = _group_label(r.get(rd))
        ck = _group_label(r.get(cd)) if cd else ""
        matrix.setdefault(rk, {}).setdefault(ck, []).append(r)
    return rlabels, clabels, {rk: {ck: val(sub) for ck, sub in rowmap.items()}
                              for rk, rowmap in matrix.items()}


# --------------------------------------------------------------------------
# Formatting
# --------------------------------------------------------------------------

def fmt(v: float | None, f: str = "compact") -> str:
    if v is None:
        return "–"
    sign = "-" if v < 0 else ""
    a = abs(v)
    if f == "eur":
        return "%s€%s" % (sign, _compact(a))
    if f == "usd":
        return "%s$%s" % (sign, _compact(a))
    if f == "int":
        return "%s%s" % (sign, _grp(a))
    if f == "pct":
        # pct expects a share (0..1) and renders as percent: 0.201 -> "20.1%"
        return _dec("%s%.1f%%" % (sign, a * 100))
    if f == "signed":
        return ("+" if v > 0 else "") + _compact(v)
    if f == "eur_signed":
        return ("+" if v > 0 else "") + "€" + _compact(a) if v >= 0 else "-€" + _compact(a)
    return _compact(v)


def _compact(a: float) -> str:
    """Consistent magnitude formatting: no mixed decimals next to K-notation
    (early iteration finding). >=100 renders integer, below that max 1 decimal."""
    if a < 0:
        return "-" + _compact(-a)  # negatives take the same magnitude path
    if a >= 1_000_000_000:
        s = "%.1fB" % (a / 1e9)
    elif a >= 1_000_000:
        s = "%.1fM" % (a / 1e6)
    elif a >= 100_000:
        s = "%.0fK" % (a / 1e3)
    elif a >= 10_000:
        s = "%.1fK" % (a / 1e3)
    elif a >= 100:
        s = _grp(a)
    elif a == int(a):
        s = "%.0f" % a
    else:
        s = "%.1f" % a
    s = _dec(s.replace(".0B", "B").replace(".0M", "M").replace(".0K", "K"))
    return s.replace(",0B", "B").replace(",0M", "M").replace(",0K", "K")


def nice_ticks(lo, hi, n=5):
    if lo == hi:
        hi = lo + 1
    span = hi - lo
    step = 10 ** math.floor(math.log10(span / n))
    for m in (1, 2, 2.5, 5, 10):
        if span / (step * m) <= n:
            step *= m
            break
    start = math.floor(lo / step) * step
    ticks = []
    t = start
    while t <= hi + step * 0.001:
        ticks.append(round(t, 10))
        t += step
    return ticks


# --------------------------------------------------------------------------
# Themes (token roles per Geist model: roles + scales, 2 backgrounds max)
# --------------------------------------------------------------------------

THEMES = {
    "light": {
        "bg": "#ffffff", "surface": "#f7f7f8", "border": "#e4e4e7",
        "text": "#18181b", "muted": "#71717a", "accent": "#2563eb",
        "pos": "#0f766e", "neg": "#dc2626", "grid": "#ececee",
        "font": "-apple-system, 'Segoe UI', system-ui, sans-serif",
        "font_num": "-apple-system, 'Segoe UI', system-ui, sans-serif",
        "series": ["#2563eb", "#0d9488", "#d97706", "#9333ea", "#0f766e", "#be185d", "#4d7c0f", "#a16207"],
        "seq": ["#eff6ff", "#bfdbfe", "#60a5fa", "#1d4ed8"],
    },
    "dark": {
        "bg": "#0b0b0d", "surface": "#151518", "border": "#26262b",
        "text": "#f4f4f5", "muted": "#8b8b93", "accent": "#60a5fa",
        "pos": "#2dd4bf", "neg": "#f87171", "grid": "#1e1e23",
        "font": "-apple-system, 'Segoe UI', system-ui, sans-serif",
        "font_num": "-apple-system, 'Segoe UI', system-ui, sans-serif",
        "series": ["#60a5fa", "#2dd4bf", "#fbbf24", "#c084fc", "#34d399", "#f472b6", "#a3e635", "#fb923c"],
        "seq": ["#1e293b", "#1d4ed8", "#3b82f6", "#93c5fd"],
    },
    "editorial": {
        "bg": "#faf9f7", "surface": "#f1efe9", "border": "#ddd8cd",
        "text": "#1c1917", "muted": "#78716c", "accent": "#0d7680",
        "pos": "#0d7680", "neg": "#990f3d", "grid": "#e7e3d9",
        "font": "Georgia, 'Times New Roman', serif",
        "font_num": "Georgia, 'Times New Roman', serif",
        "series": ["#0d7680", "#990f3d", "#0f5499", "#b8860b", "#5f5b52", "#8c6d31", "#005a32", "#76448a"],
        "seq": ["#e8f0ef", "#b3cfcc", "#4e958f", "#0d7680"],
    },
    "mono": {
        "bg": "#101010", "surface": "#171717", "border": "#2e2e2e",
        "text": "#e8e8e8", "muted": "#9a9a9a", "accent": "#ffffff",
        "pos": "#b0ffb0", "neg": "#ffb3b3", "grid": "#222222",
        "font": "'Cascadia Code', 'JetBrains Mono', Consolas, 'Courier New', monospace",
        "font_num": "'Cascadia Code', 'JetBrains Mono', Consolas, monospace",
        "series": ["#ffffff", "#c0c0c0", "#8a8a8a", "#e0e0e0", "#5a5a5a", "#d0d0d0", "#707070", "#f0f0f0"],
        "seq": ["#1a1a1a", "#3a3a3a", "#7a7a7a", "#ffffff"],
    },
}


class BuildError(Exception):
    pass


SPAN_W = {12: 900, 11: 860, 10: 820, 9: 790, 8: 760, 7: 700, 6: 620, 5: 560, 4: 500, 3: 460}


def _chart_width(block, default=620):
    return SPAN_W.get(block.get("_span", 6), default)


# --------------------------------------------------------------------------
# SVG chart primitives
# --------------------------------------------------------------------------

def line_chart_svg(points, theme, opts, height=260, width=760, legend=None):
    """points: [(label, value)]. Returns inline SVG string."""
    if len(points) < 2:
        raise BuildError("line block needs >= 2 points (got %d) - maybe use bar?" % len(points))
    w = width
    pad_l, pad_r, pad_t, pad_b = 56, 16, 12, 34
    vals = [v for _, v in points]
    lo, hi = min(0, min(vals)), max(vals)
    ticks = nice_ticks(lo, hi)
    lo, hi = min(lo, ticks[0]), max(hi, ticks[-1])
    iw, ih = w - pad_l - pad_r, height - pad_t - pad_b

    def X(i):
        return pad_l + (iw * i / (len(points) - 1))

    def Y(v):
        return pad_t + ih - (ih * (v - lo) / (hi - lo or 1))

    out = ['<svg viewBox="0 0 %d %d" class="chart" role="img">' % (w, height)]
    for t in ticks:
        y = Y(t)
        out.append('<line x1="%d" y1="%.1f" x2="%d" y2="%.1f" class="gridline"/>' % (pad_l, y, w - pad_r, y))
        out.append('<text x="%d" y="%.1f" class="tick tick-y" text-anchor="end">%s</text>'
                   % (pad_l - 8, y + 4, fmt(t, opts.get("y_format", "compact"))))
    path = "M" + " L".join("%.1f,%.1f" % (X(i), Y(v)) for i, (_, v) in enumerate(points))
    if opts.get("area"):
        out.append('<path d="%s L%.1f,%.1f L%.1f,%.1f Z" fill="%s" opacity="0.10"/>'
                   % (path, X(len(points) - 1), Y(lo), X(0), Y(lo), theme["accent"]))
    out.append('<path d="%s" fill="none" stroke="%s" stroke-width="2" stroke-linejoin="round"/>'
               % (path, theme["accent"]))
    if len(points) <= 12:
        for i, (_, v) in enumerate(points):
            out.append('<circle cx="%.1f" cy="%.1f" r="2.5" fill="%s"/>'
                       % (X(i), Y(v), theme["accent"]))
    # reference lines / thresholds: dashed hline + right-aligned label
    for th in opts.get("thresholds", []) or []:
        tv = th.get("value")
        if not isinstance(tv, (int, float)) or tv < lo or tv > hi:
            continue
        y = Y(tv)
        out.append('<line x1="%d" y1="%.1f" x2="%d" y2="%.1f" stroke="%s" '
                   'stroke-width="1.2" stroke-dasharray="5 4"/>'
                   % (pad_l, y, w - pad_r, y, theme["muted"]))
        if th.get("label"):
            # label above the line; if near the top edge, place below instead
            ly = y - 12 if y > 26 else y + 16
            out.append('<text x="%d" y="%.1f" class="tick th-label" text-anchor="end">%s</text>'
                       % (w - pad_r - 4, ly, escape(str(th["label"]))))
    # x ticks: ~6 evenly spaced, always including the LAST point (no axis
    # ending before the data does - early iteration finding)
    step = max(1, len(points) // 6)
    idxs = list(range(0, len(points), step))
    if idxs[-1] != len(points) - 1:
        idxs.append(len(points) - 1)
    for i in idxs:
        out.append('<text x="%.1f" y="%d" class="tick tick-x" text-anchor="middle">%s</text>'
                   % (X(i), height - 10, escape(str(points[i][0]))))
    out.append("</svg>")
    return "".join(out)


def bar_chart_svg(items, theme, opts, height=260, width=620):
    """items: [(label, value)] horizontal bars, negative values in neg color."""
    w = width
    maxlab = max((len(str(lab)) for lab, _ in items), default=10)
    pad_l = min(220, 14 + maxlab * 7.2)
    pad_r, pad_t = 70, 8
    ih = height - pad_t - 8
    bh = min(26, ih / max(len(items), 1) * 0.62)
    gap = ih / max(len(items), 1)
    vals = [v for _, v in items]
    lo, hi = min(0, min(vals) or 0), max(vals, default=1)
    ticks = nice_ticks(lo, hi, 4)
    lo, hi = min(lo, ticks[0]), max(hi, ticks[-1])
    iw = w - pad_l - pad_r

    def X(v):
        return pad_l + iw * (v - lo) / (hi - lo or 1)

    out = ['<svg viewBox="0 0 %d %d" class="chart" role="img">' % (w, height)]
    for t in ticks:
        x = X(t)
        out.append('<line x1="%.1f" y1="%d" x2="%.1f" y2="%d" class="gridline-v"/>' % (x, 0, x, height - 14))
        out.append('<text x="%.1f" y="%d" class="tick tick-y" text-anchor="middle">%s</text>'
                   % (x, height - 2, fmt(t, opts.get("value_format", opts.get("y_format", "compact")))))
    if lo < 0:
        out.append('<line x1="%.1f" y1="0" x2="%.1f" y2="%d" stroke="%s" stroke-width="1"/>' % (X(0), X(0), height - 14, theme["muted"]))
    for i, (lab, v) in enumerate(items):
        y = pad_t + i * gap + (gap - bh) / 2
        x0, x1 = X(min(0, v)), X(max(0, v))
        color = theme["neg"] if v < 0 else theme["accent"]
        out.append('<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" rx="2" fill="%s"/>'
                   % (x0, y, max(x1 - x0, 1), bh, color))
        out.append('<text x="%d" y="%.1f" class="tick bar-label" text-anchor="end">%s</text>'
                   % (pad_l - 8, y + bh / 2 + 4, escape(str(lab))))
        out.append('<text x="%.1f" y="%.1f" class="tick bar-value">%s</text>'
                   % (max(x0, x1) + 6, y + bh / 2 + 4,
                      fmt(v, opts.get("value_format", opts.get("y_format", "compact")))))
    out.append("</svg>")
    return "".join(out)


# --------------------------------------------------------------------------
# Block renderers
# --------------------------------------------------------------------------

def render_header(b, manifest, warn):
    img = ""
    if b.get("image"):
        img = ('<img src="%s" alt="" class="hero-img"/>' % escape(b["image"]))
        if not b.get("image_source"):
            warn(b["_id"], "header image without image_source (attribution)")
    status = ""
    if b.get("status"):
        parts = " · ".join(escape(s) for s in b["status"] if s)
        status = '<div class="header-status">%s</div>' % parts
    return ('<section class="block block-header">'
            '%s<div class="header-text"><h1>%s</h1>'
            '<p class="sub">%s</p>%s</div>'
            '<div class="header-meta">%s</div></section>'
            % (img, escape(b.get("title", manifest.get("name", ""))),
               escape(b.get("subtitle", manifest.get("subtitle", ""))),
               status, escape(b.get("meta", ""))))


def sparkline_svg(points, theme, w=150, h=34):
    """Minimal inline sparkline for kpi tiles (no axes, last point marked)."""
    vals = [v for _, v in points]
    if len(vals) < 2:
        return ""
    lo, hi = min(vals), max(vals)
    span = (hi - lo) or 1

    def X(i):
        return 2 + (w - 8) * i / (len(points) - 1)

    def Y(v):
        return h - 4 - (h - 10) * (v - lo) / span

    path = "M" + " L".join("%.1f,%.1f" % (X(i), Y(v)) for i, v in enumerate(vals))
    lastx, lasty = X(len(vals) - 1), Y(vals[-1])
    return ('<svg viewBox="0 0 %d %d" class="spark" aria-hidden="true">'
            '<path d="%s" fill="none" stroke="%s" stroke-width="1.6"/>'
            '<circle cx="%.1f" cy="%.1f" r="2.4" fill="%s"/></svg>'
            % (w, h, path, theme["accent"], lastx, lasty, theme["accent"]))


def render_kpi(b, rows, theme, warn):
    res = query(rows, b.get("data", {}))
    val = res[0][1] if res else 0
    f = b.get("data", {}).get("format", "compact")
    delta_html = ""
    d = b.get("delta")
    if not d and not b.get("options", {}).get("note"):
        warn(b["_id"], "kpi without delta or note - a bare number lacks context")
    if d:
        cmp_spec = json.loads(json.dumps(b.get("data", {})))
        cmp_spec["filter"] = d.get("filter")
        base = query(rows, cmp_spec)[0][1] if cmp_spec.get("filter") else None
        if base:
            pct = (val - base) / abs(base) * 100 if base else 0
            cls = "pos" if pct >= 0 else "neg"
            delta_html = '<div class="kpi-delta %s">%s%s%% vs %s</div>' % (
                cls, "+" if pct >= 0 else "", _dec("%.1f" % pct), escape(d.get("label", "base")))
    note = '<div class="kpi-note">%s</div>' % escape(b.get("options", {}).get("note", "")) \
        if b.get("options", {}).get("note") else ""
    spark = ""
    sp = b.get("options", {}).get("sparkline")
    if sp:
        spec = {"source": b.get("data", {}).get("source"),
                "group_by": sp.get("group_by"),
                "aggregate": sp.get("aggregate", b.get("data", {}).get("aggregate"))}
        pts = query(rows, spec)
        spark = sparkline_svg(pts, theme)
    target_html = ""
    tg = b.get("target")
    if tg and isinstance(tg.get("value"), (int, float)):
        pct_t = 100.0 * val / tg["value"] if tg["value"] else 0
        bar_w = min(100.0, max(0.0, pct_t))
        target_html = ('<div class="kpi-target"><div class="kpi-target-bar">'
                       '<div class="kpi-target-fill" style="width:%.0f%%"></div></div>'
                       '<div class="kpi-note">%s</div></div>'
                       % (bar_w, _t("%.0f%% vom Ziel (%s)" % (pct_t, fmt(tg["value"], f)),
                                   "%.0f%% of target (%s)" % (pct_t, fmt(tg["value"], f)))))
    return ('<section class="block block-kpi"><div class="kpi-label">%s</div>'
            '<div class="kpi-value">%s</div>%s%s%s%s</section>'
            % (escape(b.get("title", "")), fmt(val, f), delta_html, note, spark, target_html))


def render_line(b, rows, theme, warn):
    pts = query(rows, b.get("data", {}))
    if len(pts) < 2:
        warn(b["_id"], "line with <2 points after grouping - consider bar")
    opts = dict(b.get("options", {}))
    # formats may live in data or options - data wins (block-spec + SKILL.md)
    opts.setdefault("y_format", b.get("data", {}).get("format", "compact"))
    svg = line_chart_svg(pts, theme, opts, height=opts.get("height", 260),
                         width=_chart_width(b, 760))
    return ('<section class="block block-chart"><h3 class="block-title">%s</h3>%s</section>'
            % (escape(b.get("title", "")), svg))


def render_bar(b, rows, theme, warn):
    spec = b.get("data", {})
    items = query(rows, spec)
    if not items:
        warn(b["_id"], "bar query returned 0 rows - check source/filter/columns")
        return ('<section class="block block-chart"><h3 class="block-title">%s</h3>'
                '<div class="kpi-note">%s</div></section>'
                % (escape(b.get("title", "")),
                   _t("Keine Daten für diese Abfrage (Quelle/Filter prüfen).",
                      "No data for this query (check source/filter/columns).")))
    opts = dict(b.get("options", {}))
    opts.setdefault("value_format", spec.get("format",
                    opts.get("y_format", "compact")))
    if opts.get("sort", True):
        items.sort(key=lambda kv: kv[1], reverse=opts.get("sort") != "asc")
    mb = opts.get("max_bars")
    if mb and len(items) > mb:
        rest = items[mb:]
        items = items[:mb]
        if rest:
            warn(b["_id"], "bar truncated to %d bars (%d hidden)" % (mb, len(rest)))
    svg = bar_chart_svg(items, theme, opts, height=opts.get("height", 260),
                        width=_chart_width(b, 620))
    return ('<section class="block block-chart"><h3 class="block-title">%s</h3>%s</section>'
            % (escape(b.get("title", "")), svg))


def render_table(b, rows, warn):
    spec = b.get("data", {})
    items = query(rows, spec)
    opts = b.get("options", {})
    if opts.get("sort", True):
        items.sort(key=lambda kv: kv[1] if isinstance(kv[1], (int, float)) else 0,
                   reverse=True)
    mz = opts.get("max_rows", 10)
    items = items[:mz]
    f = spec.get("format", spec.get("value_format", "compact"))
    head = '<tr><th>%s</th><th class="num">%s</th></tr>' % (
        escape(spec.get("label_column", "Label")), escape(spec.get("value_column", "Value")))
    body = "".join("<tr><td>%s</td><td class=\"num\">%s</td></tr>"
                   % (escape(str(lab)), fmt(v, f)) for lab, v in items)
    return ('<section class="block block-table"><h3 class="block-title">%s</h3>'
            '<table><thead>%s</thead><tbody>%s</tbody></table></section>'
            % (escape(b.get("title", "")), head, body))


def _mix(c1, c2, t):
    r1, g1, b1 = int(c1[1:3], 16), int(c1[3:5], 16), int(c1[5:7], 16)
    r2, g2, b2 = int(c2[1:3], 16), int(c2[3:5], 16), int(c2[5:7], 16)
    return "#%02x%02x%02x" % (round(r1 + (r2 - r1) * t),
                               round(g1 + (g2 - g1) * t),
                               round(b1 + (b2 - b1) * t))


def _heat(v, vmin, vmax, theme):
    """Semantic heat: diverging around 0 when signs are mixed (neg color for
    losses, pos color for gains), sequential accent otherwise. Saturation is
    capped so dark text stays readable and cells never scream."""
    base = theme["surface"]
    if vmin < 0 < vmax:
        if v < 0:
            return _mix(base, theme["neg"], 0.12 + 0.55 * (abs(v) / abs(vmin or 1)))
        return _mix(base, theme["pos"], 0.12 + 0.55 * (v / (vmax or 1)))
    span = (vmax - vmin) or 1
    return _mix(theme["seq"][0], theme["seq"][-1], (v - vmin) / span)


def _compact_k(v):
    """Uniform K-notation for table consistency: 3926 -> '3.9K' (rule 18).
    Locale-aware like every other number (de: '3,9K') — early iteration finding."""
    sign = "-" if v < 0 else ""
    a = abs(v)
    return "%s%sK" % (sign, _dec("%.1f" % (a / 1000.0)))


def render_pivot(b, rows, theme, warn):
    spec = b.get("data", {})
    rlabels, clabels, matrix = pivot_query(rows, spec)
    opts = b.get("options", {})
    if opts.get("max_rows") and len(rlabels) > opts["max_rows"]:
        warn(b["_id"], "pivot truncated to %d rows" % opts["max_rows"])
        rlabels = rlabels[: opts["max_rows"]]
    f = spec.get("value_format", "compact")
    all_vals = [matrix[r].get(c, 0) for r in rlabels for c in clabels]
    vmin, vmax = (min(all_vals), max(all_vals)) if all_vals else (0, 1)
    # rule 18: ONE format per table - if any magnitude reaches 1000, render
    # every cell in uniform K-notation instead of mixing $3,926 with $17.8K
    uniform_k = max(abs(vmin), abs(vmax)) >= 1000 and f in ("compact", "int", "usd", "eur")

    def cellfmt(v):
        if uniform_k:
            prefix = ("$" if f in ("usd", "eur") else "")
            return prefix + _compact_k(v)
        return fmt(v, f)
    head = "<tr><th></th>" + "".join("<th>%s</th>" % escape(c) for c in clabels)
    if opts.get("row_totals"):
        head += "<th>Σ</th>"
    head += "</tr>"
    body_rows = []
    for rl in rlabels:
        cells = []
        for cl in clabels:
            v = matrix[rl].get(cl, 0)
            style = ' style="background:%s"' % _heat(v, vmin, vmax, theme) if opts.get("heatmap") else ""
            cells.append('<td class="num"%s>%s</td>' % (style, cellfmt(v)))
        if opts.get("row_totals"):
            tot = sum(matrix[rl].values())
            cells.append('<td class="num total">%s</td>' % cellfmt(tot))
        body_rows.append("<tr><th>%s</th>%s</tr>" % (escape(rl), "".join(cells)))
    legend = ""
    if opts.get("heatmap"):
        cells_l = []
        diverging = bool(all_vals and min(all_vals) < 0 < max(all_vals))
        steps = [-1.0, -0.5, 0.0, 0.5, 1.0] if diverging else [0.0, 0.25, 0.5, 0.75, 1.0]
        for st in steps:
            # negative steps walk toward vmin, positive toward vmax
            v = st * abs(vmin) if st < 0 else st * vmax
            bg = _heat(v, vmin, vmax, theme)
            cells_l.append('<span class="heat-cell" style="background:%s"></span>' % bg)
        legend = ('<div class="heat-legend"><span class="tick">%s</span>%s'
                  '<span class="tick">%s</span></div>'
                  % (fmt(vmin, f), "".join(cells_l), fmt(vmax, f)))
    return ('<section class="block block-table block-pivot"><h3 class="block-title">%s</h3>'
            '<table class="pivot"><thead>%s</thead><tbody>%s</tbody></table>%s</section>'
            % (escape(b.get("title", "")), head, "".join(body_rows), legend))


def render_image(b, warn):
    if not b.get("source"):
        warn(b["_id"], "image without source attribution")
    return ('<section class="block block-image"><img src="%s" alt="%s"/>'
            '<div class="img-caption">%s</div></section>'
            % (escape(b.get("src", "")), escape(b.get("alt", "")),
               escape(b.get("caption", ""))))


_MD = re.compile(r"(\*\*[^*]+\*\*|\*[^*]+\*)")


def render_markdown(b, warn):
    text = b.get("text", "")
    if len(text) > 1200:
        warn(b["_id"], "markdown block is very long - dashboards are not essays")
    parts = []
    for para in text.split("\n\n"):
        html = ""
        pos = 0
        for m in _MD.finditer(para):
            html += escape(para[pos:m.start()])
            t = m.group(0)
            html += ("<strong>%s</strong>" if t.startswith("**") else "<em>%s</em>") % escape(t.strip("*"))
            pos = m.end()
        html += escape(para[pos:])
        parts.append("<p>%s</p>" % html)
    return '<section class="block block-markdown">%s</section>' % "".join(parts)


def render_custom(b, theme, warn):
    html = b.get("html", "")
    css = b.get("css", "")
    for m in re.finditer(r"#[0-9a-fA-F]{3,8}\b", html + css):
        warn(b["_id"], "custom block hardcodes color %s - prefer var(--token)" % m.group(0))
    if re.search(r"linear-gradient", css + html, re.I):
        warn(b["_id"], "custom block uses a gradient - classic AI-look signal")
    if re.search(r"[\U0001F300-\U0001FAFF☀-➿]", html):
        warn(b["_id"], "custom block contains emoji icons")
    style = "<style>%s</style>" % css if css else ""
    return '<section class="block block-custom">%s%s</section>' % (style, html)


def render_footer(manifest, theme):
    src = manifest.get("data", [{}])[0].get("source_note", "")
    url = manifest.get("data", [{}])[0].get("source_url", "")
    lbl_data, lbl_asof = ("Data:", "As of:") if LOCALE == "en" else ("Daten:", "Stand:")
    return ('<footer class="block block-footer"><span>%s %s</span>'
            '<span>%s %s</span><span>built with DashIt</span></footer>'
            % (lbl_data,
               '<a href="%s">%s</a>' % (escape(url), escape(src)) if url else escape(src),
               lbl_asof, datetime.now().strftime("%Y-%m-%d")))


# --------------------------------------------------------------------------
# CSS
# --------------------------------------------------------------------------

def theme_css(theme, density="comfortable"):
    pad = {"comfortable": 20, "compact": 12}.get(density, 20)
    fs = {"comfortable": 15, "compact": 13.5}.get(density, 15)
    css = Template("""
:root{--bg:$bg;--surface:$surface;--border:$border;--text:$text;
--muted:$muted;--accent:$accent;--pos:$pos;--neg:$neg;--grid:$grid;
--font:$font;--font-num:$font_num;--pad:${pad}px;--fs:${fs}px}
*{box-sizing:border-box;margin:0;padding:0}
body{background:var(--bg);color:var(--text);font-family:var(--font);
 font-size:var(--fs);line-height:1.5;-webkit-font-smoothing:antialiased}
.wrap{max-width:1280px;margin:0 auto;padding:32px 28px 20px}
.grid{display:grid;grid-template-columns:repeat(12,1fr);gap:16px}
.block{grid-column:span 6;border:1px solid var(--border);border-radius:8px;
 background:var(--bg);padding:var(--pad)}
.block-header,.block-footer{grid-column:span 12;border:none;background:transparent;padding:0}
.block-title{font-size:11.5px;font-weight:600;color:var(--muted);margin-bottom:10px;
 text-transform:uppercase;letter-spacing:.07em}
h1{font-size:26px;font-weight:700;letter-spacing:-.01em}
.header-text{display:inline-block;vertical-align:middle}
.sub{color:var(--muted);margin-top:4px;font-size:14px}
.header-meta{float:right;color:var(--muted);font-size:13px;margin-top:6px}
.hero-img{max-height:72px;margin-right:18px;vertical-align:middle;border-radius:6px}
.kpi-label{font-size:13px;color:var(--muted)}
.kpi-value{font-size:34px;font-weight:700;font-family:var(--font-num);
 font-variant-numeric:tabular-nums;letter-spacing:-.02em;margin:6px 0 2px}
.kpi-delta{font-size:13px;font-family:var(--font-num);font-variant-numeric:tabular-nums}
.kpi-delta.pos{color:var(--pos)}.kpi-delta.neg{color:var(--neg)}
.kpi-note{font-size:11.5px;color:var(--muted);margin-top:2px;
 text-wrap:balance}
.spark{width:100%;max-width:150px;height:34px;display:block;margin-top:8px}
.kpi-target{margin-top:8px}
.kpi-target-bar{height:4px;background:var(--grid);border-radius:2px;overflow:hidden}
.kpi-target-fill{height:100%;background:var(--accent)}
.th-label{font-weight:600;fill:var(--muted)}
.heat-legend{display:flex;align-items:center;gap:6px;margin-top:8px}
.heat-cell{width:22px;height:10px;border-radius:2px;display:inline-block;
 border:1px solid var(--border)}
.header-status{margin-top:10px;font-size:12px;color:var(--muted);
 letter-spacing:.02em}
.chart{width:100%;height:auto;display:block}
.gridline{stroke:var(--grid);stroke-width:1}
.gridline-v{stroke:var(--grid);stroke-width:1}
.tick{font-size:11px;fill:var(--muted);font-family:var(--font-num);
 font-variant-numeric:tabular-nums}
.bar-label{font-family:var(--font)}
.bar-value{font-weight:600;fill:var(--text)}
table{width:100%;border-collapse:collapse;font-size:13.5px}
th{font-size:12px;color:var(--muted);font-weight:600;text-align:left;
 border-bottom:1px solid var(--border);padding:7px 10px 7px 0}
td{border-bottom:1px solid var(--grid);padding:7px 10px 7px 0}
td.num,th.num{text-align:right;font-family:var(--font-num);
 font-variant-numeric:tabular-nums}
td.total{font-weight:700}
table.pivot td{text-align:right}
.block-image img{width:100%;border-radius:6px;display:block}
.img-caption{font-size:12px;color:var(--muted);margin-top:8px}
.block-markdown p{margin:10px 0;max-width:68ch;line-height:1.65}
.block-custom{overflow:auto}
.block-footer{display:flex;justify-content:space-between;gap:12px;
 color:var(--muted);font-size:12px;border-top:1px solid var(--border);
 padding-top:12px;margin-top:8px}
.block-footer a{color:var(--muted)}
.block.sketch{border:2px dashed var(--accent);border-radius:6px;position:relative;
 transform:rotate(-.3deg)}
.sketch-badge{position:absolute;top:-11px;left:12px;background:var(--bg);
 color:var(--accent);border:1px dashed var(--accent);border-radius:4px;
 font-size:11px;padding:1px 8px;font-family:var(--font-num)}
.sketch .kpi-value,.sketch .block-title,.sketch .tick,.sketch .bar-label{
 font-family:'Segoe Print','Bradley Hand',cursive}
.block-actions .action-row{display:flex;flex-wrap:wrap;gap:10px;align-items:center}
.action-btn{appearance:none;-webkit-appearance:none;border:1px solid var(--border);
 background:var(--surface);color:var(--text);font:inherit;font-size:13.5px;
 padding:8px 14px;border-radius:6px;cursor:pointer}
.action-btn:hover:not(:disabled){border-color:var(--accent);color:var(--accent)}
.action-btn:disabled{opacity:.45;cursor:not-allowed}
.action-btn.primary{background:var(--accent);border-color:var(--accent);color:var(--bg)}
.action-btn.primary:hover:not(:disabled){color:var(--bg);filter:brightness(1.08)}
.action-btn.quiet{border-color:transparent;background:transparent;color:var(--muted);
 text-decoration:underline;padding-left:4px;padding-right:4px}
.action-btn.danger{border-color:var(--neg);color:var(--neg)}
.state-bind{font-family:var(--font-num);font-variant-numeric:tabular-nums}
#dashit-toast{position:fixed;right:18px;bottom:18px;max-width:420px;
 background:var(--surface);border:1px solid var(--border);border-radius:8px;
 padding:12px 14px;font-size:13px;color:var(--text);box-shadow:0 6px 24px rgba(0,0,0,.14);
 display:none;z-index:99}
#dashit-toast .t-out{font-family:var(--font-num);font-variant-numeric:tabular-nums;
 color:var(--muted);margin-top:6px;white-space:pre-wrap;max-height:120px;overflow:auto}
.serve-hint{position:fixed;left:18px;bottom:18px;background:var(--surface);
 border:1px dashed var(--border);border-radius:8px;padding:10px 14px;font-size:12px;
 color:var(--muted);z-index:98}
@media (max-width:900px){.grid{grid-template-columns:repeat(6,1fr)}.block{grid-column:span 6}}
""")
    return css.substitute(**{**theme, "pad": pad, "fs": fs})


# --------------------------------------------------------------------------
# Actions & live state (v0.2) — reference: "Run it live" in SKILL.md
#
# Security model: commands live ONLY in the project's actions.json (the trust
# boundary, same trust level as typing them into a terminal). The rendered
# HTML references actions by id alone; the local server executes only
# registered actions, binds to 127.0.0.1, and never renders a shell string.
# --------------------------------------------------------------------------

STATE_RE = re.compile(r"\{\{state:([a-zA-Z0-9_.\- ]+?)\}\}")

ACTION_TYPES = ("open", "run", "state_set", "state_cycle")


def state_path(project_dir):
    return os.path.join(project_dir, "state.json")


def load_state(project_dir: str) -> dict:
    p = state_path(project_dir)
    if os.path.exists(p):
        try:
            with open(p, encoding="utf-8-sig") as f:
                data = json.load(f)
            return data if isinstance(data, dict) else {}
        except (ValueError, OSError):
            return {}
    return {}


def save_state(project_dir: str, state: dict) -> None:
    with open(state_path(project_dir), "w", encoding="utf-8") as f:
        json.dump(state, f, indent=2, ensure_ascii=False)
        f.write("\n")


def state_get(state: dict, dotted: str):
    cur = state
    for part in dotted.split("."):
        if not isinstance(cur, dict) or part not in cur:
            return None
        cur = cur[part]
    return cur


def state_set(state: dict, dotted: str, value) -> None:
    parts = dotted.split(".")
    cur = state
    for part in parts[:-1]:
        if not isinstance(cur.get(part), dict):
            cur[part] = {}
        cur = cur[part]
    cur[parts[-1]] = value


def load_actions(project_dir: str) -> dict:
    """Read + validate actions.json. Returns {id: action} or {} if absent."""
    p = os.path.join(project_dir, "actions.json")
    if not os.path.exists(p):
        return {}
    try:
        with open(p, encoding="utf-8-sig") as f:
            raw = json.load(f)
    except ValueError as e:
        raise BuildError("actions.json is not valid JSON: %s" % e) from e
    out = {}
    for a in raw.get("actions", []):
        aid = a.get("id")
        t = a.get("type")
        if not aid or not isinstance(aid, str):
            raise BuildError("actions.json: entry without 'id'")
        if aid in out:
            raise BuildError("actions.json: duplicate id '%s'" % aid)
        if t not in ACTION_TYPES:
            raise BuildError("actions.json: '%s' has unknown type '%s' "
                             "(expected one of %s)" % (aid, t, ", ".join(ACTION_TYPES)))
        if t == "open" and not a.get("target"):
            raise BuildError("actions.json: open action '%s' needs 'target'" % aid)
        if t == "run":
            cmd = a.get("command")
            if (not isinstance(cmd, list) or not cmd
                    or not all(isinstance(x, str) for x in cmd)):
                raise BuildError("actions.json: run action '%s' needs 'command' "
                                 "as a list of strings (argv, no shell)" % aid)
            a.setdefault("confirm", True)
            a.setdefault("timeout", 30)
        if t == "state_set" and ("key" not in a or "value" not in a):
            raise BuildError("actions.json: state_set '%s' needs 'key' and 'value'" % aid)
        if t == "state_cycle":
            vals = a.get("values")
            if "key" not in a or not isinstance(vals, list) or not vals:
                raise BuildError("actions.json: state_cycle '%s' needs 'key' and "
                                 "non-empty 'values'" % aid)
        out[aid] = a
    return out


def apply_state_bindings(html: str, state: dict) -> tuple[str, list]:
    """Replace {{state:a.b}} with a live-bound span carrying the current
    value as offline fallback. Returns (html, [bound_paths])."""
    paths = []

    def _sub(m):
        path = m.group(1).strip()
        paths.append(path)
        cur = state_get(state, path)
        shown = "—" if cur is None else str(cur)
        return '<span class="state-bind" data-state="%s">%s</span>' % (
            escape(path), escape(shown))

    return STATE_RE.sub(_sub, html), paths


def render_actions(b, actions, warn):
    btns = []
    for btn in b.get("buttons", []):
        aid = str(btn.get("action", ""))
        label = btn.get("label", aid)
        style = btn.get("style", "")
        cls = "action-btn"
        if style in ("primary", "quiet", "danger"):
            cls += " " + style
        if aid not in actions:
            warn(b["_id"], "action '%s' is not registered in actions.json - "
                 "button renders disabled" % aid)
            btns.append('<button type="button" class="%s" data-action="%s" disabled '
                        'title="action not registered in actions.json">%s</button>'
                        % (cls, escape(aid), escape(label)))
            continue
        conf = ' data-confirm="1"' if actions[aid].get("confirm") else ""
        btns.append('<button type="button" class="%s" data-action="%s"%s>%s</button>'
                    % (cls, escape(aid), conf, escape(label)))
    return ('<section class="block block-actions"><h3 class="block-title">%s</h3>'
            '<div class="action-row">%s</div></section>'
            % (escape(b.get("title", "Actions")), "".join(btns)))


CLIENT_JS = """<script>
(function(){
"use strict";
var offline=false;
function esc(s){return String(s).replace(/[&<>"']/g,function(c){return {'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c];});}
function dig(o,p){var c=o;var ks=p.split('.');for(var i=0;i<ks.length;i++){if(c===null||typeof c!=='object'){return undefined;}c=c[ks[i]];}return c;}
function fill(){
  fetch('/api/state').then(function(r){return r.json();}).then(function(s){
    var els=document.querySelectorAll('[data-state]');
    for(var i=0;i<els.length;i++){var v=dig(s,els[i].getAttribute('data-state'));
      if(v!==undefined&&v!==null){els[i].textContent=v;}}
  }).catch(function(){offline=true;disableAll('interactive mode: run  python dashit.py serve  and reload');});
}
function disableAll(msg){
  var bs=document.querySelectorAll('[data-action]');
  for(var i=0;i<bs.length;i++){bs[i].disabled=true;}
  var h=document.createElement('div');h.className='serve-hint';h.textContent=msg;
  document.body.appendChild(h);
}
function toast(inner){
  var t=document.getElementById('dashit-toast');
  if(!t){t=document.createElement('div');t.id='dashit-toast';document.body.appendChild(t);}
  t.innerHTML=inner;t.style.display='block';
  clearTimeout(t._h);t._h=setTimeout(function(){t.style.display='none';},4000);
}
document.addEventListener('click',function(e){
  var el=e.target;
  while(el&&el!==document.body&&!el.getAttribute){el=el.parentNode;}
  var b=(el&&el.getAttribute&&el.getAttribute('data-action'))?el:null;
  if(!b||b.disabled){return;}
  e.preventDefault();
  if(b.hasAttribute('data-confirm')&&!window.confirm('Run: '+b.textContent.trim()+'?')){return;}
  b.disabled=true;
  fetch('/api/run',{method:'POST',headers:{'Content-Type':'application/json'},
    body:JSON.stringify({action:b.getAttribute('data-action')})})
    .then(function(r){return r.json();})
    .then(function(j){
      var tail=(j.stdout_tail||'')+(j.stderr_tail||'');
      toast('<strong>'+esc(b.textContent.trim())+'</strong> — '+
        (j.ok?'done':'exit '+j.exit)+
        (tail?'<div class="t-out">'+esc(tail.slice(-600))+'</div>':''));
    })
    .catch(function(){toast('no server — run: python dashit.py serve');})
    .then(function(){if(!offline){b.disabled=false;}fill();});
});
fill();
})();
</script>"""


def _run_action(a, project_dir, state, lock):
    """Execute one registered action. Returns a JSON-serializable result."""
    t = a["type"]
    if t == "state_set":
        with lock:
            state_set(state, a["key"], a["value"])
            save_state(project_dir, state)
        return {"ok": True, "kind": "state"}
    if t == "state_cycle":
        with lock:
            cur = state_get(state, a["key"])
            vals = a["values"]
            nxt = vals[0]
            if cur in vals:
                nxt = vals[(vals.index(cur) + 1) % len(vals)]
            state_set(state, a["key"], nxt)
            save_state(project_dir, state)
        return {"ok": True, "kind": "state", "value": nxt}
    if t == "open":
        target = a["target"]
        if re.match(r"^https?://", target):
            webbrowser.open(target)
        else:
            path = os.path.normpath(os.path.join(project_dir, target))
            if not os.path.exists(path):
                return {"ok": False, "kind": "open", "error": "not found: %s" % target}
            if os.name == "nt":
                # registered OS handler for a user-owned file
                os.startfile(path)
            else:
                subprocess.run(["xdg-open", path], check=False, timeout=10)
        return {"ok": True, "kind": "open"}
    # run
    try:
        proc = subprocess.run(a["command"], cwd=project_dir, capture_output=True,
                              text=True, timeout=a.get("timeout", 30), check=False)
        out = proc.stdout or ""
        err = proc.stderr or ""
        return {"ok": proc.returncode == 0, "kind": "run", "exit": proc.returncode,
                "stdout_tail": out[-2000:], "stderr_tail": err[-2000:]}
    except subprocess.TimeoutExpired:
        return {"ok": False, "kind": "run", "error": "timeout after %ss" % a.get("timeout", 30)}
    except OSError as e:
        return {"ok": False, "kind": "run", "error": str(e)}


def serve(project_dir: str, port: int = 8765, build_first: bool = True) -> None:
    """Live mode: serve build/index.html + a localhost-only JSON API."""
    from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

    if build_first:
        build(project_dir)
    actions = load_actions(project_dir)
    state = load_state(project_dir)
    lock = threading.Lock()

    class Handler(BaseHTTPRequestHandler):
        def _json(self, code, payload):
            body = json.dumps(payload).encode("utf-8")
            self.send_response(code)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

        def _body(self):
            n = int(self.headers.get("Content-Length") or 0)
            raw = self.rfile.read(n) if n else b"{}"
            try:
                obj = json.loads(raw.decode("utf-8"))
                return obj if isinstance(obj, dict) else None
            except ValueError:
                return None

        def _guard(self, post=False):
            """Local-only hardening.

            The API can trigger registered actions, so it must not be
            reachable from web content (this server, other pages in the
            browser, DNS-rebound names):
            - Host must name this machine (blocks DNS rebinding).
            - Origin, when a browser sends one, must be this server; absent
              Origin is a non-browser client (curl, tests) and is allowed.
            - POST bodies must be application/json — blocks cross-site
              no-cors form fires riding on CORS-safelisted content types.
            """
            raw_host = (self.headers.get("Host") or "").lower()
            host = raw_host[1:].split("]")[0] if raw_host.startswith("[") \
                else raw_host.split(":")[0]
            if host not in ("127.0.0.1", "localhost", "::1"):
                self._json(403, {"error": "forbidden host"})
                return False
            origin = self.headers.get("Origin")
            if origin:
                try:
                    ohost = (urllib.parse.urlsplit(origin).hostname or "").lower()
                except ValueError:
                    ohost = ""
                if ohost not in ("127.0.0.1", "localhost", "::1"):
                    self._json(403, {"error": "forbidden origin"})
                    return False
            if post:
                ctype = (self.headers.get("Content-Type") or "").split(";")[0].strip().lower()
                if ctype != "application/json":
                    self._json(415, {"error": "content-type must be application/json"})
                    return False
            return True

        def do_GET(self):
            path = self.path.split("?", 1)[0]
            if not self._guard():
                return
            if path == "/":
                try:
                    with open(os.path.join(project_dir, "build", "index.html"), "rb") as f:
                        body = f.read()
                except OSError:
                    self._json(404, {"error": "no build - run dashit.py build"})
                    return
                self.send_response(200)
                self.send_header("Content-Type", "text/html; charset=utf-8")
                self.send_header("Content-Length", str(len(body)))
                self.end_headers()
                self.wfile.write(body)
            elif path == "/api/state":
                with lock:
                    snap = json.loads(json.dumps(state))
                self._json(200, snap)
            elif path == "/api/actions":
                self._json(200, [{"id": k, "type": v["type"],
                                  "confirm": bool(v.get("confirm"))}
                                 for k, v in actions.items()])
            else:
                self._json(404, {"error": "not found"})

        def do_POST(self):
            nonlocal state
            path = self.path.split("?", 1)[0]
            if not self._guard(post=True):
                return
            if path == "/api/run":
                obj = self._body()
                a = actions.get((obj or {}).get("action", ""))
                if not a:
                    self._json(404, {"error": "unknown action"})
                    return
                self._json(200, _run_action(a, project_dir, state, lock))
            elif path == "/api/state":
                obj = self._body()
                if not obj:
                    self._json(400, {"error": "bad json"})
                    return
                with lock:
                    for k, v in obj.items():
                        state_set(state, k, v)
                    save_state(project_dir, state)
                self._json(200, {"ok": True})
            else:
                self._json(404, {"error": "not found"})

        def log_message(self, fmt, *args):
            sys.stderr.write("[dashit-serve] %s - %s\n"
                             % (self.address_string(), fmt % args))

    httpd = ThreadingHTTPServer(("127.0.0.1", port), Handler)
    url = "http://127.0.0.1:%d/" % port
    print("dashit live mode: %s  (Ctrl+C to stop)" % url)
    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        print("\nstopped.")


# --------------------------------------------------------------------------
# Sketch mode
# --------------------------------------------------------------------------

def jitter(seed_str, n, amp=2.0):
    rng = random.Random(zlib.crc32(seed_str.encode("utf-8")))
    return [rng.uniform(-amp, amp) for _ in range(n)]


def render_sketch_block(b, rows, theme, warn):
    """Render a draft block in Excalidraw-style hand-drawn look."""
    j = jitter(b["_id"], 12)
    inner = ""
    t = b.get("type", "custom")
    if t in ("line", "bar"):
        pts = query(rows, b.get("data", {}))
        # coarse sample: ~8 points, wobbly path
        step = max(1, len(pts) // 8)
        pts = pts[::step]
        vals = [v for _, v in pts] or [0, 1]
        lo, hi = min(vals), max(vals)
        w, h = 900, 180
        wl = jitter(b["_id"] + "line", len(pts) * 2, 3.0)
        k = 0
        d = "M"
        for i, (_, v) in enumerate(pts):
            x = 40 + i * (w - 80) / max(len(pts) - 1, 1) + wl[k]
            y = h - 30 - (h - 60) * (v - lo) / (hi - lo or 1) + wl[k + 1]
            k += 2
            d += "%.0f,%.0f " % (x, y)
            if i == 0:
                d = d.replace("M%.0f,%.0f " % (x, y), "M%.0f,%.0f L" % (x, y))
        gb = b.get("data", {}).get("group_by", _t("Zeit", "Time"))
        xlab = "%s (%s)" % (gb.get("column"), gb.get("granularity")) if isinstance(gb, dict) else str(gb)
        ag = b.get("data", {}).get("aggregate", {})
        ylab = "%s (%s)" % (ag.get("column") or "count", ag.get("fn", "count"))
        inner = ('<svg viewBox="0 0 %d %d" class="chart">'
                 '<path d="%s" fill="none" stroke="var(--accent)" stroke-width="2.4" '
                 'stroke-linecap="round" stroke-linejoin="round" stroke-dasharray="0"/>'
                 '<text x="40" y="20" class="tick">X: %s · Y: %s</text></svg>'
                 % (w, h, d, escape(xlab), escape(ylab)))
    else:
        inner = ('<div style="font-family:%s;font-size:18px;color:var(--text)">'
                 "%s: %s</div>"
                 % ("'Segoe Print','Bradbury Hand',cursive",
                    escape(t), escape(b.get("title", _t("Entwurf", "Draft")))))
    return ('<section class="block sketch" data-block="%s"><span class="sketch-badge">'
            '%s</span>%s<div class="kpi-note" style="font-size:12px">'
            "%s</div></section>"
            % (escape(b["_id"]), _t("ENTWURF", "DRAFT"), inner,
               " ".join("%.1f" % x for x in j[:3])))  # seed visible but harmless


# --------------------------------------------------------------------------
# Build
# --------------------------------------------------------------------------

def load_project(project_dir):
    mpath = os.path.join(project_dir, "dashboard.json")
    if not os.path.exists(mpath):
        raise BuildError("no dashboard.json in %s" % project_dir)
    # utf-8-sig: tolerates the BOM Windows editors (e.g. Notepad) write
    with open(mpath, encoding="utf-8-sig") as f:
        manifest = json.load(f)
    blocks = []
    for entry in manifest.get("blocks", []):
        bpath = os.path.join(project_dir, entry["file"])
        if not os.path.exists(bpath):
            raise BuildError("block file missing: %s" % entry["file"])
        with open(bpath, encoding="utf-8-sig") as f:
            b = json.load(f)
        b["_id"] = os.path.basename(bpath)
        b["_span"] = entry.get("span", 6)
        b["_file"] = entry["file"]
        if not b.get("goal"):
            raise BuildError("block %s: missing required 'goal' field" % b["_id"])
        blocks.append(b)
    return manifest, blocks


def slop_checks(blocks, warnings):
    spans = [b["_span"] for b in blocks if b.get("type") not in ("header", "footer")]
    if len(spans) > 3 and len(set(spans)) == 1:
        warnings.append(("layout", "all %d content blocks share span %d - vary spans to "
                         "create hierarchy" % (len(spans), spans[0])))
    if len(blocks) > 14:
        warnings.append(("layout", "%d blocks - overload reads as noise; consider trimming" % len(blocks)))
    # (kpi-context check lives in render_kpi - single source, no double warnings)


def build(project_dir: str, sketch_file: str | None = None) -> None:
    manifest, blocks = load_project(project_dir)
    set_locale(manifest.get("locale", "en"))
    theme = THEMES.get(manifest.get("theme", "light"), THEMES["light"])
    datasets = {}
    for d in manifest.get("data", []):
        path = os.path.join(project_dir, d["file"])
        if not os.path.exists(path):
            raise BuildError("data file missing: %s" % d["file"])
        datasets[d["id"]] = load_csv(path)[1]

    actions_reg = load_actions(project_dir)
    state = load_state(project_dir)

    warnings = []

    def warn(bid, msg):
        warnings.append((bid, msg))

    sketch_block = None
    if sketch_file:
        with open(sketch_file, encoding="utf-8-sig") as f:
            sketch_block = json.load(f)
        sketch_block["_id"] = "sketch:" + os.path.basename(sketch_file)
        sketch_block["_span"] = sketch_block.get("span", 6)
        if not sketch_block.get("insert_after"):
            warn(sketch_block["_id"], "sketch has no insert_after - appended at end")

    sections = []
    user_css = []
    for b in blocks:
        rows = datasets.get(b.get("data", {}).get("source"), [])
        bc = b.get("class")
        if bc:
            b["_pending_class"] = bc
        bcss = b.get("css")
        if bcss:
            for m in re.finditer(r"#[0-9a-fA-F]{3,8}\b", bcss):
                warn(b["_id"], "block css hardcodes color %s - prefer var(--token)" % m.group(0))
            if re.search(r"linear-gradient", bcss, re.IGNORECASE):
                warn(b["_id"], "block css uses a gradient - classic AI-look signal")
            user_css.append("/* %s */\n%s" % (b["_id"], bcss))
        t = b.get("type")
        if t == "header":
            html = render_header(b, manifest, warn)
        elif t == "kpi":
            html = render_kpi(b, rows, theme, warn)
        elif t == "line":
            html = render_line(b, rows, theme, warn)
        elif t == "bar":
            html = render_bar(b, rows, theme, warn)
        elif t == "table":
            html = render_table(b, rows, warn)
        elif t == "pivot":
            html = render_pivot(b, rows, theme, warn)
        elif t == "image":
            html = render_image(b, warn)
        elif t == "markdown":
            html = render_markdown(b, warn)
        elif t == "custom":
            html = render_custom(b, theme, warn)
        elif t == "actions":
            html = render_actions(b, actions_reg, warn)
        elif t == "footer":
            html = render_footer(manifest, theme)
        else:
            raise BuildError("block %s: unknown type '%s'" % (b["_id"], t))
        if sketch_block and sketch_block.get("insert_after") == b["_id"].replace(".json", ""):
            sections.append((sketch_block["_span"], render_sketch_block(
                sketch_block, datasets.get(sketch_block.get("data", {}).get("source"), []),
                theme, warn)))
        pc = b.get("_pending_class")
        if pc:
            html = html.replace('class="block', 'class="block %s' % escape(pc), 1)
        sections.append((b["_span"], html))
    if sketch_block and not sketch_block.get("insert_after"):
        sections.append((sketch_block["_span"], render_sketch_block(
            sketch_block, datasets.get(sketch_block.get("data", {}).get("source"), []),
            theme, warn)))

    slop_checks(blocks, warnings)
    grid = "".join('<div style="grid-column:span %d">%s</div>' % (s, h) for s, h in sections)
    grid, bound_paths = apply_state_bindings(grid, state)
    live = bool(bound_paths) or "data-action=" in grid
    css = theme_css(theme, manifest.get("grid", {}).get("density", "comfortable"))
    extra = "\n".join(user_css)
    page = ("<!doctype html><html><head><meta charset=\"utf-8\">"
            "<meta name=\"viewport\" content=\"width=device-width,initial-scale=1\">"
            "<title>%s</title><style>%s</style>%s</head><body><div class=\"wrap\">"
            "<div class=\"grid\">%s</div></div>%s</body></html>"
            % (escape(manifest.get("name", "Dashboard")), css,
               ("<style>/* user block css */\n%s</style>" % extra) if extra else "",
               grid, CLIENT_JS if live else ""))

    outdir = os.path.join(project_dir, "build")
    os.makedirs(outdir, exist_ok=True)
    html_path = os.path.join(outdir, "index.html")
    with open(html_path, "w", encoding="utf-8") as f:
        f.write(page)
    report = ["build ok -> %s" % html_path]
    if warnings:
        report.append("\n%d recommendation(s) (nothing is forbidden):" % len(warnings))
        for bid, msg in warnings:
            report.append("  [%s] %s" % (bid, msg))
    else:
        report.append("no recommendations - clean build")
    rep = "\n".join(report)
    with open(os.path.join(outdir, "report.txt"), "w", encoding="utf-8") as f:
        f.write(rep)
    print(rep)
    return html_path


# --------------------------------------------------------------------------
# init / scan
# --------------------------------------------------------------------------

SCAFFOLD_MANIFEST = """{
  "name": "%s",
  "subtitle": "",
  "story": "3 sentences: what story does this dashboard tell, for whom?",
  "grid": { "columns": 12, "gap": 16, "density": "comfortable" },
  "theme": "light",
  "data": [
    { "id": "main", "file": "data/main.csv", "format": "csv",
      "source_note": "TODO source", "source_url": "" }
  ],
  "blocks": [
    { "file": "blocks/01-header.json", "span": 12 },
    { "file": "blocks/02-kpi.json", "span": 3 },
    { "file": "blocks/03-bar.json", "span": 6 },
    { "file": "blocks/04-footer.json", "span": 12 }
  ]
}
"""

SCAFFOLD_BLOCKS = {
    "01-header.json": '{\n  "type": "header",\n  "title": "%s",\n  "subtitle": "subtitle",\n  "meta": "data as of YYYY-MM-DD",\n  "goal": "orient the reader in one glance"\n}\n',
    "02-kpi.json": '{\n  "type": "kpi",\n  "title": "Total",\n  "goal": "the one number that matters most",\n  "data": { "source": "main", "aggregate": { "column": "value", "fn": "sum" }, "format": "compact" },\n  "delta": { "filter": { "column": "date", "op": "lt", "value": "2020-01-01" }, "label": "previous period" },\n  "options": { "note": "scope of the number" }\n}\n',
    "03-bar.json": '{\n  "type": "bar",\n  "title": "By category",\n  "goal": "rank the main dimension",\n  "data": { "source": "main", "group_by": "category", "aggregate": { "column": "value", "fn": "sum" } },\n  "options": { "sort": true, "max_bars": 8 }\n}\n',
    "04-footer.json": '{\n  "type": "footer",\n  "goal": "attribution and freshness"\n}\n',
}


def init(name: str, target: str | None = None) -> None:
    d = target or re.sub(r"[^a-z0-9-]+", "-", name.lower()).strip("-")
    os.makedirs(os.path.join(d, "blocks"), exist_ok=True)
    os.makedirs(os.path.join(d, "data"), exist_ok=True)
    with open(os.path.join(d, "dashboard.json"), "w", encoding="utf-8") as f:
        f.write(SCAFFOLD_MANIFEST % name)
    for fn, tpl in SCAFFOLD_BLOCKS.items():
        body = tpl % name if "header" in fn else tpl
        with open(os.path.join(d, "blocks", fn), "w", encoding="utf-8") as f:
            f.write(body)
    with open(os.path.join(d, "data", "SOURCE.md"), "w", encoding="utf-8") as f:
        f.write("# Data source\\n\\n- Dataset:\\n- License:\\n- URL:\\n- Downloaded:\\n")
    with open(os.path.join(d, "actions.json"), "w", encoding="utf-8") as f:
        f.write('{\n  "actions": []\n}\n')
    with open(os.path.join(d, ".gitignore"), "w", encoding="utf-8") as f:
        f.write("state.json\n")
    print("scaffold created: %s (next: put CSV at data/main.csv, then scan it)" % d)


def scan(path: str) -> None:
    cols, rows = load_csv(path)
    print("columns (%d rows):" % len(rows))
    for name, typ in cols.items():
        vals = {str(r.get(name)) for r in rows}
        card = len(vals)
        sample = sorted(vals)[:3] if card <= 50 else sorted(vals)[:: max(1, card // 3)][:3]
        print("  %-24s %-5s cardinality=%-6d e.g. %s" % (name, typ, card, ", ".join(sample)))
    datecols = [n for n, t in cols.items() if t == "date"]
    for n in datecols:
        ds = [r.get(n) for r in rows if isinstance(r.get(n), datetime)]
        if ds:
            print("date range %s: %s .. %s" % (n, min(ds).date(), max(ds).date()))


def main():
    p = argparse.ArgumentParser(prog="dashit")
    sub = p.add_subparsers(dest="cmd", required=True)
    pi = sub.add_parser("init")
    pi.add_argument("name")
    pi.add_argument("target", nargs="?")
    ps = sub.add_parser("scan")
    ps.add_argument("csv")
    pb = sub.add_parser("build")
    pb.add_argument("dir", nargs="?", default=".")
    pb.add_argument("--sketch")
    pv = sub.add_parser("serve")
    pv.add_argument("dir", nargs="?", default=".")
    pv.add_argument("--port", type=int, default=8765)
    pv.add_argument("--no-build", action="store_true",
                    help="serve the existing build without rebuilding")
    a = p.parse_args()
    try:
        if a.cmd == "init":
            init(a.name, a.target)
        elif a.cmd == "scan":
            scan(a.csv)
        elif a.cmd == "build":
            build(a.dir, a.sketch)
        elif a.cmd == "serve":
            serve(a.dir, a.port, build_first=not a.no_build)
    except BuildError as e:
        print("BUILD ERROR: %s" % e, file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
