#!/usr/bin/env python3
"""Generate presentation/index.html from agenda.yaml + content/slides/*.md.

Separation of concerns:
  - CONTENT (text labels, table rows, diagram node copy) lives in the per-slide
    Markdown files under content/slides/, tied together in order by agenda.yaml.
  - VISUALS (colors, exact diagram pixel geometry, animation timing, CSS/JS)
    live in styles.css, script.js, and the layout tables in this file.
Editing what a slide SAYS never requires touching this file; changing how a
slide LOOKS never requires touching the content files.

Usage: python3 build.py
Requires: pyyaml (pip install pyyaml)
"""
import re
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).parent
AGENDA_FILE = ROOT / "agenda.yaml"
SHELL_FILE = ROOT / "templates" / "shell.html"
OUTPUT_FILE = ROOT / "index.html"

FRONTMATTER_RE = re.compile(r"^---\s*\n(.*?\n)---\s*\n?(.*)$", re.S)


# ==============================================================================
# Content-file loading
# ==============================================================================
def load_slide(path):
    """Parse a slide's YAML frontmatter. The markdown body (if any) below the
    closing `---` is treated as human-readable context only and is not rendered
    — every value the templates use comes from the frontmatter."""
    text = path.read_text(encoding="utf-8")
    m = FRONTMATTER_RE.match(text)
    if not m:
        raise ValueError(f"{path}: missing YAML frontmatter (expected leading --- block)")
    data = yaml.safe_load(m.group(1)) or {}
    data["_source"] = str(path.relative_to(ROOT))
    return data


# ==============================================================================
# Inline text formatting shared by every template:
#   `code`              -> <code class="cmd">code</code>
#   **bold**             -> <strong>bold</strong>
#   {{highlight:text}}   -> <span style="color:var(--cyan)">text</span>
# ==============================================================================
def fmt(text):
    if text is None:
        return ""
    text = str(text)
    text = re.sub(r"\{\{highlight:(.*?)\}\}", r'<span style="color:var(--cyan)">\1</span>', text)
    text = re.sub(r"`([^`]+)`", r'<code class="cmd">\1</code>', text)
    text = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", text)
    return text


# ==============================================================================
# Icon library — the ONLY place SVG iconography is defined. Content files
# reference an icon purely by name (e.g. `icon: target`).
# ==============================================================================
ICONS = {
    "person": '<svg class="panel-glyph icon" viewBox="0 0 100 100"><circle cx="50" cy="34" r="17"/><path d="M12 92c5-26 24-38 38-38s33 12 38 38"/></svg>',
    "warning": '<svg class="panel-glyph icon" viewBox="0 0 100 100"><path d="M50 8 L94 88 H6 Z"/><path d="M50 38v24"/><circle cx="50" cy="72" r="2.6" fill="currentColor" stroke="none"/></svg>',
    "toolkit": '<svg class="panel-glyph icon" viewBox="0 0 100 100"><rect x="18" y="26" width="64" height="46" rx="6"/><path d="M18 40h64"/><path d="M30 54l8 6-8 6"/><path d="M46 66h14"/></svg>',
    "terminal": '<svg class="panel-glyph icon" viewBox="0 0 100 100"><rect x="12" y="20" width="76" height="56" rx="6"/><path d="M22 40l10 8-10 8"/><path d="M40 56h20"/></svg>',
    "fork": '<svg class="panel-glyph icon" viewBox="0 0 100 100"><path d="M50 12v34"/><path d="M50 46 26 90"/><path d="M50 46 74 90"/><circle cx="50" cy="12" r="6" fill="currentColor" stroke="none"/><circle cx="26" cy="90" r="6" fill="currentColor" stroke="none"/><circle cx="74" cy="90" r="6" fill="currentColor" stroke="none"/></svg>',
    "shield-crack": '<svg class="panel-glyph icon" viewBox="0 0 100 100"><path d="M50 10 20 24v22c0 22 13 36 30 42 17-6 30-20 30-42V24z"/><path d="M40 30 55 46 45 50 60 66" stroke-width="3"/></svg>',
    "play": '<svg class="panel-glyph icon" viewBox="0 0 100 100"><circle cx="50" cy="50" r="38"/><path d="M42 34 68 50 42 66Z" fill="currentColor" stroke="none"/></svg>',
    "question": '<svg class="panel-glyph icon" viewBox="0 0 100 100"><path d="M28 30a22 22 0 1 1 30 30l-8 12v-10a22 22 0 0 1-22-32z"/><text x="42" y="58" font-size="30" stroke="none" fill="currentColor" font-family="Consolas,monospace">?</text></svg>',
    "seedling": '<svg class="panel-glyph icon" viewBox="0 0 100 100"><path d="M50 90V52"/><path d="M50 52c0-18-16-24-28-22 2 14 12 24 28 22z"/><path d="M50 60c0-14 14-20 24-18-2 12-10 20-24 18z"/></svg>',
    "building": '<svg class="panel-glyph icon" viewBox="0 0 100 100"><rect x="24" y="30" width="52" height="60"/><path d="M24 30 50 12 76 30"/><path d="M40 90V66h20v24"/><path d="M32 42h8v8h-8zM60 42h8v8h-8z"/></svg>',
    "target": '<svg class="icon" viewBox="0 0 48 48"><circle cx="24" cy="24" r="18"/><circle cx="24" cy="24" r="10"/><circle cx="24" cy="24" r="2.4" fill="currentColor" stroke="none"/></svg>',
    "layers": '<svg class="icon" viewBox="0 0 48 48"><path d="M24 8 42 18 24 28 6 18Z"/><path d="M6 26l18 10 18-10"/><path d="M6 34l18 10 18-10"/></svg>',
    "chip": '<svg class="icon" viewBox="0 0 48 48"><rect x="14" y="14" width="20" height="20" rx="3"/><path d="M20 14v-5M28 14v-5M20 39v-5M28 39v-5M14 20h-5M14 28h-5M39 20h-5M39 28h-5"/><circle cx="24" cy="24" r="4" fill="currentColor" stroke="none"/></svg>',
    "broken-chain": '<svg class="icon" viewBox="0 0 48 48"><path d="M14 24a8 8 0 0 1 8-8h4"/><path d="M34 24a8 8 0 0 1-8 8h-4"/><path d="M20 18l-4-4 4-4M28 30l4 4-4 4"/><circle cx="16" cy="24" r="5"/><circle cx="32" cy="24" r="5"/></svg>',
    "drift": '<svg class="icon" viewBox="0 0 48 48"><circle cx="24" cy="24" r="16"/><path d="M24 24 32 16" stroke-width="3"/><circle cx="24" cy="24" r="2" fill="currentColor" stroke="none"/></svg>',
    "tokens": '<svg class="icon" viewBox="0 0 48 48"><ellipse cx="24" cy="15" rx="12" ry="5"/><path d="M12 15v9c0 2.8 5.4 5 12 5s12-2.2 12-5v-9"/><path d="M12 24v9c0 2.8 5.4 5 12 5s12-2.2 12-5v-9"/></svg>',
    "quote": '<svg class="icon" viewBox="0 0 48 48"><path d="M14 14h20v12H22l-5 5v-5h-3z"/><path d="M19 20h10M19 24h6"/></svg>',
    "prompt-bubble": '<svg class="cell-icon icon" viewBox="0 0 64 44"><path d="M6 8h44a4 4 0 0 1 4 4v14a4 4 0 0 1-4 4H26l-9 8v-8H6a4 4 0 0 1-4-4V12a4 4 0 0 1 4-4z"/><path d="M12 16h32M12 22h24M12 28h28"/></svg>',
    "chat-history": '<svg class="cell-icon icon" viewBox="0 0 64 44"><path d="M6 8h36a4 4 0 0 1 4 4v14a4 4 0 0 1-4 4H24l-8 8v-8H6a4 4 0 0 1-4-4V12a4 4 0 0 1 4-4z"/><circle cx="24" cy="20" r="7"/><path d="M24 16v4l3 2"/></svg>',
    "eye-question": '<svg class="cell-icon icon" viewBox="0 0 64 44"><path d="M4 20c6-9 16-13 24-13s18 4 24 13c-6 9-16 13-24 13S10 29 4 20z"/><circle cx="28" cy="20" r="6"/><text x="46" y="17" font-size="15" stroke="none" fill="currentColor" font-family="Consolas,monospace">?</text></svg>',
    "cracked-blocks": '<svg class="cell-icon icon" viewBox="0 0 64 44"><rect x="6" y="20" width="13" height="13" transform="rotate(-8 12 26)"/><rect x="21" y="15" width="13" height="13" transform="rotate(5 27 21)"/><rect x="10" y="5" width="11" height="11" transform="rotate(10 15 10)"/><path d="M30 4 24 15 34 21 26 39" stroke-width="2"/></svg>',
    "git-branch": '<svg class="cell-icon icon" viewBox="0 0 64 44"><rect x="4" y="6" width="16" height="20" rx="2"/><path d="M8 12h8M8 17h8M8 22h5"/><path d="M20 16h9M29 16v-6h13M29 16v12h13"/><circle cx="42" cy="10" r="3" fill="currentColor" stroke="none"/><circle cx="42" cy="28" r="3" fill="currentColor" stroke="none"/><circle cx="29" cy="16" r="2.6" fill="currentColor" stroke="none"/></svg>',
    "module-network": '<svg class="cell-icon icon" viewBox="0 0 64 44"><rect x="3" y="7" width="10" height="10" rx="2"/><rect x="3" y="27" width="10" height="10" rx="2"/><rect x="19" y="17" width="10" height="10" rx="2"/><path d="M13 12h6M13 32h6M24 17v-4M24 27v4M29 22h9"/><circle cx="46" cy="14" r="6"/><circle cx="46" cy="30" r="6"/><path d="M40 22l6-8M40 22l6 8"/></svg>',
    "flow-steps": (
        '<svg class="cell-icon flow-icon" viewBox="0 0 64 44" stroke="currentColor" fill="currentColor">'
        '<path class="flow-seg s1" d="M6 36 19 28" stroke-width="2" fill="none"/>'
        '<path class="flow-seg s2" d="M19 28 32 22" stroke-width="2" fill="none"/>'
        '<path class="flow-seg s3" d="M32 22 45 14" stroke-width="2" fill="none"/>'
        '<path class="flow-seg s4" d="M45 14 58 8" stroke-width="2" fill="none"/>'
        '<circle class="flow-dot d1" cx="6" cy="36" r="4" stroke="none"/>'
        '<circle class="flow-dot d2" cx="19" cy="28" r="4" stroke="none"/>'
        '<circle class="flow-dot d3" cx="32" cy="22" r="4" stroke="none"/>'
        '<circle class="flow-dot d4" cx="45" cy="14" r="4" stroke="none"/>'
        '<circle class="flow-dot d5" cx="58" cy="8" r="4" stroke="none"/>'
        "</svg>"
    ),
    "quality-checks": (
        '<svg class="cell-icon flow-icon" viewBox="0 0 64 44" stroke="currentColor" fill="none">'
        '<path class="flow-seg s1" d="M12 22h9" stroke-width="2"/>'
        '<path class="flow-seg s2" d="M29 22h9" stroke-width="2"/>'
        '<path class="flow-seg s3" d="M46 22h6" stroke-width="2"/>'
        '<g class="flow-dot d1" transform="translate(6,22)"><circle r="6"/><path d="M-3 0l2 2 4-4"/></g>'
        '<g class="flow-dot d2" transform="translate(23,22)"><circle r="6"/><path d="M-3 0l2 2 4-4"/></g>'
        '<g class="flow-dot d3" transform="translate(40,22)"><circle r="6"/><path d="M-3 0l2 2 4-4"/></g>'
        '<g class="flow-dot d4" transform="translate(57,22)"><circle r="6" fill="currentColor"/><path d="M-3 0l2 2 4-4" stroke="#0b1220"/></g>'
        "</svg>"
    ),
}


def icon(name):
    try:
        return ICONS[name]
    except KeyError:
        raise KeyError(f"Unknown icon '{name}' — add it to ICONS in build.py") from None


def replay_button():
    return (
        '<button class="replay-btn" data-replay type="button">'
        '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">'
        '<path d="M20 11A8 8 0 1 0 19 15"/><path d="M20 5v6h-6"/></svg>'
        "Replay</button>"
    )


def chrome(deck, slide_no):
    """Footer + slide-number chrome shared by every slide."""
    return (
        f'<div class="slide-footer"><span class="wordmark">{deck["wordmark"]}</span>'
        f'<span>{deck["footer"]}</span></div>\n'
        f'      <div class="slide-number">{slide_no:02d} / {deck["_total"]}</div>'
    )


# ==============================================================================
# Per-layout templates — each returns one <section class="slide ..."> block.
# ==============================================================================
def t_cover(d, deck, n):
    return f"""    <section class="slide slide--cover" data-index="{n - 1}">
      <div class="aurora-bg"></div>
      <div class="cover-inner slide__content">
        <div class="cover-logo">{d['logo']}</div>
        <h1 class="cover-title">{fmt(d['title'])}</h1>
        <p class="cover-subtitle">{fmt(d['subtitle'])}</p>
        <div class="cover-date">{fmt(d['date'])}</div>
      </div>
      {chrome(deck, n)}
    </section>"""


def t_bio(d, deck, n):
    facts = "\n".join(f"            <li>{fmt(f)}</li>" for f in d["facts"])
    links = "\n".join(
        f'            <div><b>{fmt(l["label"])}:</b> {fmt(l["value"])}</div>' for l in d["links"]
    )
    return f"""    <section class="slide slide--section" data-index="{n - 1}">
      <div class="aurora-bg"></div>
      <div class="split-layout slide__content">
        <div class="split-content">
          <h1 class="bio-name">{fmt(d['name'])}</h1>
          <ul class="bio-list">
{facts}
          </ul>
          <div class="bio-links">
{links}
          </div>
        </div>
        <div class="split-photo photo-panel photo-panel--{d['accent']}">
          {icon(d['icon'])}
        </div>
      </div>
      {chrome(deck, n)}
    </section>"""


def t_agenda(d, deck, n):
    items = "\n".join(
        f'          <div class="agenda-item" data-step="{i + 1}">'
        f'<span class="agenda-index">{it["number"]}</span>'
        f'<span class="agenda-label">{fmt(it["label"])}</span></div>'
        for i, it in enumerate(d["items"])
    )
    return f"""    <section class="slide slide--agenda" data-index="{n - 1}">
      <div class="aurora-bg"></div>
      <div class="slide__content">
        <h1 class="agenda-title">{fmt(d['title'])}</h1>
        <div class="agenda-list">
{items}
        </div>
      </div>
      {chrome(deck, n)}
    </section>"""


def t_section(d, deck, n):
    desc = fmt(d.get("description", ""))
    return f"""    <section class="slide slide--section" data-index="{n - 1}">
      <div class="aurora-bg"></div>
      <div class="split-layout slide__content">
        <div class="split-content">
          <span class="section-num">{d['number']}</span>
          <h1 class="section-title">{fmt(d['title'])}</h1>
          <p class="section-desc">{desc}</p>
        </div>
        <div class="split-photo photo-panel photo-panel--{d['accent']}">
          {icon(d['icon'])}
        </div>
      </div>
      {chrome(deck, n)}
    </section>"""


def t_section_half(d, deck, n):
    if "link" in d:
        body = f'<p class="section-link">{fmt(d["link"])}</p>'
    else:
        body = f'<p class="section-desc">{fmt(d.get("description", ""))}</p>'
    return f"""    <section class="slide slide--section-half" data-index="{n - 1}">
      <div class="aurora-bg"></div>
      <div class="split-layout slide__content">
        <div class="split-content">
          <span class="section-num">{d['number']}</span>
          <h1 class="section-title" style="font-size:60px">{fmt(d['title'])}</h1>
          {body}
        </div>
        <div class="split-photo photo-panel photo-panel--{d['accent']}">
          {icon(d['icon'])}
        </div>
      </div>
      {chrome(deck, n)}
    </section>"""


def t_columns(d, deck, n):
    count = len(d["columns"])
    cards = []
    for i, col in enumerate(d["columns"], start=1):
        descs = "\n".join(f'          <div class="col-desc">{fmt(p)}</div>' for p in col["desc"])
        cards.append(
            f'        <div class="col-card" data-step="{i}">\n'
            f'          <div class="col-icon">{icon(col["icon"])}</div>\n'
            f'          <div class="col-title">{fmt(col["title"])}</div>\n'
            f"{descs}\n"
            "        </div>"
        )
    cards_html = "\n".join(cards)
    return f"""    <section class="slide slide--columns" data-index="{n - 1}">
      <div class="aurora-bg"></div>
      <div class="slide-header">
        <span class="eyebrow">{fmt(d['eyebrow'])}</span>
        <h2 class="hero-title">{fmt(d['title'])}</h2>
      </div>
      <div class="columns-wrap cols-{count}">
{cards_html}
      </div>
      {chrome(deck, n)}
    </section>"""


def t_table(d, deck, n):
    subtitle_html = ""
    if d.get("subtitle"):
        variant = " hero-subtitle--warn" if d.get("subtitle_variant") == "warn" else ""
        subtitle_html = f'\n        <p class="hero-subtitle{variant}">{fmt(d["subtitle"])}</p>'
    headers = "".join(f"<th>{fmt(h)}</th>" for h in d["headers"])
    rows = []
    for i, row in enumerate(d["rows"], start=1):
        cells = "".join(f"<td>{fmt(c)}</td>" for c in row)
        rows.append(f'            <tr data-step="{i}">{cells}</tr>')
    rows_html = "\n".join(rows)
    return f"""    <section class="slide slide--table" data-index="{n - 1}">
      <div class="slide-header">
        <span class="eyebrow">{fmt(d['eyebrow'])}</span>
        <h2 class="hero-title">{fmt(d['title'])}</h2>{subtitle_html}
      </div>
      <div class="table-wrap">
        <table class="pptx-table">
          <thead><tr>{headers}</tr></thead>
          <tbody>
{rows_html}
          </tbody>
        </table>
      </div>
      {chrome(deck, n)}
    </section>"""


def t_compare2(d, deck, n):
    cols = []
    for col in d["columns"]:
        items = "\n".join(
            f'              <li data-step="{i + 1}">{fmt(it)}</li>' for i, it in enumerate(col["items"])
        )
        cols.append(
            '        <div class="compare2-col">\n'
            f'          <div class="photo-panel photo-panel--{col["accent"]}">{icon(col["icon"])}</div>\n'
            '          <div class="compare2-body">\n'
            f'            <div class="compare2-kicker">{fmt(col["kicker"])}</div>\n'
            f'            <div class="compare2-tag">{fmt(col["tag"])}</div>\n'
            "            <ul>\n"
            f"{items}\n"
            "            </ul>\n"
            "          </div>\n"
            "        </div>"
        )
    left, right = cols
    return f"""    <section class="slide slide--compare2" data-index="{n - 1}">
      <div class="compare2">
{left}
        <div class="compare2-divider"></div>
{right}
      </div>
      {chrome(deck, n)}
    </section>"""


def t_callouts(d, deck, n):
    pills = "\n".join(
        f'          <div class="callout-pill" data-step="{i + 1}">'
        f'<span class="pill-index">{i + 1:02d}</span>{fmt(it)}</div>'
        for i, it in enumerate(d["items"])
    )
    return f"""    <section class="slide slide--callouts" data-index="{n - 1}">
      <div class="aurora-bg"></div>
      <div class="callout-slide">
        <div class="callout-left">
          <span class="eyebrow" style="color:var(--text-muted)">{fmt(d['eyebrow'])}</span>
          <h2 class="hero-title" style="font-size:40px">{fmt(d['title'])}</h2>
          <p class="hero-subtitle" style="font-weight:400;color:var(--text-muted)">{fmt(d['subtitle'])}</p>
        </div>
        <div class="callout-right">
{pills}
        </div>
      </div>
      {chrome(deck, n)}
    </section>"""


def t_references(d, deck, n):
    items = "\n".join(
        f'          <li data-step="{i + 1}">{fmt(it)}</li>' for i, it in enumerate(d["items"])
    )
    return f"""    <section class="slide slide--references" data-index="{n - 1}">
      <div class="aurora-bg"></div>
      <div class="refs-wrap">
        <h2 class="hero-title">{fmt(d['title'])}</h2>
        <ul class="refs-list">
{items}
        </ul>
      </div>
      {chrome(deck, n)}
    </section>"""


def t_disclaimer(d, deck, n):
    points = "\n".join(f"          <div>{fmt(p)}</div>" for p in d["points"])
    return f"""    <section class="slide slide--disclaimer" data-index="{n - 1}">
      <div class="aurora-bg"></div>
      <div class="disclaimer-wrap">
        <h2 class="hero-title">{fmt(d['title'])}</h2>
        <div class="disclaimer-points">
{points}
        </div>
        <div class="disclaimer-badge">
          <b>{fmt(d['badge_bold'])}</b>
          {fmt(d['badge_text'])}
        </div>
      </div>
      {chrome(deck, n)}
    </section>"""


def t_thankyou(d, deck, n):
    c = d["contact"]
    community_items = d.get("communities") or []
    communities = "\n".join(
        f'            <div class="name">{fmt(cm["name"])}</div>\n            <div class="link">{fmt(cm["link"])}</div>'
        for cm in community_items
    )
    community_block = (
        f'          <div class="thankyou-community">\n{communities}\n          </div>\n' if community_items else ""
    )
    email_line = f'            <div class="value">{fmt(c["email"])}</div>\n' if c.get("email") else ""
    return f"""    <section class="slide slide--thankyou" data-index="{n - 1}">
      <div class="aurora-bg"></div>
      <div class="split-layout slide__content">
        <div class="split-content">
          <h1 class="thankyou-title">{fmt(d['title'])}</h1>
          <div class="thankyou-block">
            <div class="label">{fmt(c['intro'])}</div>
            <div class="value strong">{fmt(c['name'])}</div>
            <div class="value">{fmt(c['role'])}</div>
{email_line}            <div class="value">{fmt(c['location'])}</div>
          </div>
{community_block}        </div>
        <div class="split-photo photo-panel photo-panel--{d['accent']}">
          {icon(d['icon'])}
        </div>
      </div>
      {chrome(deck, n)}
    </section>"""


def t_diagram_compare(d, deck, n):
    rows = []
    for i, row in enumerate(d["rows"], start=1):
        rows.append(f"""        <div class="compare-row" data-step="{i}">
          <div class="compare-label">{fmt(row['label'])}</div>
          <div class="compare-cell compare-cell--left">
            {icon(row['left_icon'])}
            <p>{fmt(row['left_text'])}</p>
          </div>
          <div class="compare-cell compare-cell--right">
            {icon(row['right_icon'])}
            <p>{fmt(row['right_text'])}</p>
          </div>
        </div>""")
    rows_html = "\n".join(rows)
    return f"""    <section class="slide slide--diagram" data-index="{n - 1}">
      <div class="slide-header">
        <span class="eyebrow">{fmt(d['eyebrow'])}</span>
        <h2 class="hero-title">{fmt(d['title'])}</h2>
        <p class="hero-subtitle" style="font-weight:400;color:var(--text-muted)">{fmt(d['subtitle'])}</p>
      </div>
      {replay_button()}
      <div class="compare-diagram">
        <div class="compare-head-row">
          <div></div>
          <div class="compare-head compare-head--left">{fmt(d['left_label'])}</div>
          <div class="compare-head compare-head--right">{fmt(d['right_label'])}</div>
        </div>
{rows_html}
      </div>
      {chrome(deck, n)}
    </section>"""


# ------------------------------------------------------------------------------
# Flow diagrams (slides 11 & 12) — exact pixel geometry extracted from the
# original PowerPoint's grouped shapes. This is pure VISUAL data: content files
# only supply each node's step number / command / description / category, in
# whatever order communicates the workflow; geometry below is keyed by node id
# so reordering nodes.yaml can never desync the picture.
# ------------------------------------------------------------------------------
FLOW_LAYOUTS = {
    "short": {
        "viewbox": "0 0 1169 281",
        "box": {"left": 56, "top": 300, "width": 1169, "height": 281},
        "positions": {
            "constitution": (0, 45, 200.5, 87),
            "specify": (242.1, 45, 200.5, 87),
            "plan": (484.1, 45, 200.5, 87),
            "tasks": (726.2, 45, 200.5, 87),
            "implement": (968.2, 45, 200.5, 87),
            "converge": (968.2, 194, 200.5, 87),
        },
        "node_step": {
            "constitution": 1,
            "specify": 3,
            "plan": 5,
            "tasks": 7,
            "implement": 9,
            "converge": 11,
        },
        "edges": [
            {"step": 2, "cls": "", "d": "M200.5 88.5H242.1", "marker": "arrowBlue1"},
            {"step": 4, "cls": "", "d": "M442.6 88.5H484.1", "marker": "arrowBlue1"},
            {"step": 6, "cls": "", "d": "M684.6 89.5H726.2", "marker": "arrowBlue1"},
            {"step": 8, "cls": "", "d": "M926.7 88.5H968.2", "marker": "arrowBlue1"},
            {"step": 10, "cls": "situational", "d": "M1068.5 132V194", "marker": "arrowMint1"},
        ],
        "markers": [("arrowBlue1", "arrow-blue"), ("arrowMint1", "arrow-mint")],
        "legends": [
            {"cls": "core", "label": "CORE Chain", "left": 11, "top": 2, "step": 1},
            {"cls": "situational", "label": "CORE – Used Situationally", "left": 11, "top": 160, "step": 11},
        ],
    },
    "full": {
        "viewbox": "0 0 1169 431",
        "box": {"left": 56, "top": 186, "width": 1169, "height": 431},
        "positions": {
            "constitution": (0, 193.9, 200.5, 87),
            "specify": (242.1, 193.9, 200.5, 87),
            "plan": (484.1, 193.9, 200.5, 87),
            "tasks": (726.2, 193.9, 200.5, 87),
            "implement": (968.2, 193.9, 200.5, 87),
            "clarify": (363.1, 45, 200.5, 87),
            "checklist": (605.1, 45, 200.5, 87),
            "analyze": (847.2, 45, 200.5, 87),
            "taskstoissues": (726.2, 342.9, 200.5, 87),
            "converge": (968.2, 342.9, 200.5, 87),
        },
        "node_step": {
            "constitution": 1,
            "specify": 3,
            "clarify": 4,
            "plan": 6,
            "checklist": 7,
            "tasks": 9,
            "analyze": 10,
            "implement": 12,
            "converge": 13,
            "taskstoissues": 14,
        },
        "edges": [
            {"step": 2, "cls": "", "d": "M200.5 237.4H242.1", "marker": "arrowBlue2"},
            {"step": 5, "cls": "", "d": "M442.6 237.4H484.1", "marker": "arrowBlue2"},
            {"step": 8, "cls": "", "d": "M684.6 237.4H726.2", "marker": "arrowBlue2"},
            {"step": 11, "cls": "", "d": "M926.7 237.4H968.2", "marker": "arrowBlue2"},
            {"step": 4, "cls": "optional", "d": "M463.35 132V193.9", "marker": "arrowPurple2"},
            {"step": 7, "cls": "optional", "d": "M705.35 132V193.9", "marker": "arrowPurple2"},
            {"step": 10, "cls": "optional", "d": "M947.45 132V193.9", "marker": "arrowPurple2"},
            {"step": 13, "cls": "situational", "d": "M1068.45 280.9V342.9", "marker": "arrowMint2"},
            {"step": 14, "cls": "situational", "d": "M826.45 280.9V342.9", "marker": "arrowMint2"},
            # Step 8 (converge) -> Step 9 (taskstoissues)
            {"step": 15, "cls": "situational", "d": "M968.2 386.4H926.7", "marker": "arrowMint2"},
        ],
        "markers": [("arrowBlue2", "arrow-blue"), ("arrowPurple2", "arrow-purple"), ("arrowMint2", "arrow-mint")],
        "legends": [
            {"cls": "optional", "label": "OPTIONAL – Quality & Validation", "left": 11, "top": 0, "step": 4},
            {"cls": "core", "label": "CORE Chain", "left": 11, "top": 149, "step": 1},
            {"cls": "situational", "label": "CORE – Used Situationally", "left": 11, "top": 312, "step": 13},
        ],
    },
}

CATEGORY_TAG = {"optional": "Optional", "situational": "Situational"}


def t_flow(d, deck, n):
    layout = FLOW_LAYOUTS[d["variant"]]
    nodes_by_id = {node["id"]: node for node in d["nodes"]}

    node_divs = []
    for node_id, (left, top, w, h) in layout["positions"].items():
        node = nodes_by_id[node_id]
        category = node["category"]
        step = layout["node_step"][node_id]
        tag_html = f'<span class="tag">{CATEGORY_TAG[category]}</span>' if category != "core" else ""
        node_divs.append(
            f'        <div class="flow-node {category}" data-step="{step}" '
            f'style="left:{left}px; top:{top}px; width:{w}px; height:{h}px;">\n'
            f'          <span class="step-label">STEP {node["step"]}</span>'
            f'<span class="cmd">{fmt(node["command"])}</span>{tag_html}'
            f'<span class="desc">{fmt(node["desc"])}</span>\n'
            "        </div>"
        )

    marker_defs = "\n".join(
        f'            <marker id="{mid}" viewBox="0 0 10 10" refX="8.5" refY="5" markerWidth="7" '
        f'markerHeight="7" orient="auto-start-reverse"><path class="{acls}" d="M0 0L10 5L0 10z"/></marker>'
        for mid, acls in layout["markers"]
    )
    edges = "\n".join(
        f'          <path class="flow-edge{" " + e["cls"] if e["cls"] else ""}" data-step="{e["step"]}" '
        f'd="{e["d"]}" marker-end="url(#{e["marker"]})"/>'
        for e in layout["edges"]
    )
    legends = "\n".join(
        f'        <div class="flow-legend flow-legend--{lg["cls"]}" data-step="{lg["step"]}" '
        f'style="left:{lg["left"]}px; top:{lg["top"]}px;"><span class="dot"></span>{fmt(lg["label"])}</div>'
        for lg in layout["legends"]
    )
    box = layout["box"]

    return f"""    <section class="slide slide--flow" data-index="{n - 1}">
      <div class="slide-header">
        <span class="eyebrow">{fmt(d['eyebrow'])}</span>
        <h2 class="hero-title">{fmt(d['title'])}</h2>
        <p class="hero-subtitle" style="font-weight:400">{fmt(d['subtitle'])}</p>
      </div>
      {replay_button()}
      <div class="flow-diagram" style="position:absolute; left:{box['left']}px; top:{box['top']}px; width:{box['width']}px; height:{box['height']}px;">
        <svg class="flow-connectors" viewBox="{layout['viewbox']}" preserveAspectRatio="none">
          <defs>
{marker_defs}
          </defs>
{edges}
        </svg>
{legends}
{chr(10).join(node_divs)}
      </div>
      {chrome(deck, n)}
    </section>"""


TEMPLATES = {
    "cover": t_cover,
    "bio": t_bio,
    "agenda": t_agenda,
    "section": t_section,
    "section-half": t_section_half,
    "columns": t_columns,
    "table": t_table,
    "compare2": t_compare2,
    "callouts": t_callouts,
    "references": t_references,
    "disclaimer": t_disclaimer,
    "thankyou": t_thankyou,
    "diagram-compare": t_diagram_compare,
    "flow": t_flow,
}


# ==============================================================================
# Driver
# ==============================================================================
def main():
    agenda = yaml.safe_load(AGENDA_FILE.read_text(encoding="utf-8"))
    deck = agenda["deck"]
    slide_files = agenda["slides"]
    deck["_total"] = len(slide_files)

    sections = []
    for i, rel_path in enumerate(slide_files, start=1):
        data = load_slide(ROOT / rel_path)
        layout = data.get("layout")
        template = TEMPLATES.get(layout)
        if template is None:
            raise ValueError(f"{rel_path}: unknown layout '{layout}'")
        try:
            sections.append(template(data, deck, i))
        except KeyError as exc:
            raise ValueError(f"{rel_path}: missing required field {exc}") from None

    shell = SHELL_FILE.read_text(encoding="utf-8")
    html = (
        shell.replace("{{DECK_TITLE}}", deck["title"])
        .replace("{{TOTAL}}", str(deck["_total"]))
        .replace("{{SLIDES}}", "\n\n".join(sections))
    )
    OUTPUT_FILE.write_text(html, encoding="utf-8")
    print(f"Wrote {OUTPUT_FILE.relative_to(ROOT)} from {len(slide_files)} slides.")


if __name__ == "__main__":
    try:
        main()
    except Exception as exc:  # surface a clean message instead of a raw traceback
        print(f"build.py: {exc}", file=sys.stderr)
        sys.exit(1)
