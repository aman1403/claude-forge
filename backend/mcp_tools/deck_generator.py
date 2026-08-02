"""Deck generation MCP tool — produces HTML slide decks from structured JSON.

The agent calls generate_deck with a title and slides array. Each slide has a
type (title, content, table, chart) and appropriate fields. The tool renders
a self-contained HTML file with a dark teal design system and saves it to disk.

The HTML is also returned as tool output so the backend can stream it to the
frontend for inline rendering.
"""

import json
import os
import re
from datetime import datetime

from claude_agent_sdk import tool, create_sdk_mcp_server

# Where generated decks are saved — can be overridden via create_deck_tools(deck_dir=...)
DECK_DIR = os.path.join(os.path.dirname(__file__), "..", "..", "generated_decks")
os.makedirs(DECK_DIR, exist_ok=True)

_DEFAULT_DECK_DIR = DECK_DIR


def _slugify(text: str) -> str:
    return re.sub(r"[^a-z0-9]+", "_", text.lower()).strip("_")[:60]


def _render_slide_html(slide: dict, index: int) -> str:
    """Render a single slide dict to HTML."""
    stype = slide.get("type", "content")
    slide_num = index + 1

    if stype == "title":
        subtitle = slide.get("subtitle", "")
        meta = slide.get("meta", "")
        return f"""
<div class="slide slide-title">
  <h1>{_esc(slide.get("title", ""))}</h1>
  {"<div class='ticker'>" + _esc(subtitle) + "</div>" if subtitle else ""}
  {"<div class='meta'>" + _esc(meta) + "</div>" if meta else ""}
  <div class="slide-num">{slide_num}</div>
</div>"""

    if stype == "content":
        bullets = slide.get("bullets", [])
        body = slide.get("body", "")
        bullets_html = ""
        if bullets:
            items = "\n".join(
                f'    <li>{_format_bullet(b)}</li>' for b in bullets
            )
            bullets_html = f'  <ul class="bullets">\n{items}\n  </ul>'
        body_html = f'  <p class="body-text">{_esc(body)}</p>' if body else ""
        badge = slide.get("badge", "")
        return f"""
<div class="slide slide-content">
  <div class="slide-header">
    <h2>{_esc(slide.get("title", ""))}</h2>
    {"<span class='badge'>" + _esc(badge) + "</span>" if badge else ""}
  </div>
{bullets_html}
{body_html}
  <div class="slide-num">{slide_num}</div>
</div>"""

    if stype == "table":
        headers = slide.get("headers", [])
        rows = slide.get("rows", [])
        badge = slide.get("badge", "")
        th_html = "".join(
            f'<th class="{"num" if i > 0 else ""}">{_esc(h)}</th>'
            for i, h in enumerate(headers)
        )
        tr_html = ""
        for row in rows:
            cells = "".join(
                f'<td class="{"num" if i > 0 else ""}">{_format_cell(c)}</td>'
                for i, c in enumerate(row)
            )
            tr_html += f"      <tr>{cells}</tr>\n"
        note = slide.get("note", "")
        note_html = ""
        if note:
            color_cls = "compliance-pass" if "pass" in note.lower() else "slide-note"
            note_html = f'  <div class="{color_cls}">{_esc(note)}</div>'
        return f"""
<div class="slide slide-content">
  <div class="slide-header">
    <h2>{_esc(slide.get("title", ""))}</h2>
    {"<span class='badge'>" + _esc(badge) + "</span>" if badge else ""}
  </div>
  <table>
    <thead><tr>{th_html}</tr></thead>
    <tbody>
{tr_html}    </tbody>
  </table>
{note_html}
  <div class="slide-num">{slide_num}</div>
</div>"""

    if stype == "chart":
        chart_type = slide.get("chart_type", "bar")
        categories = slide.get("categories", [])
        values = slide.get("values", [])
        badge = slide.get("badge", "")
        if chart_type == "bar" and values:
            max_val = max(values) if values else 1
            bars_html = ""
            for i, (cat, val) in enumerate(zip(categories, values)):
                height = int((val / max_val) * 260) if max_val > 0 else 4
                is_last = i == len(values) - 1
                gradient = "linear-gradient(180deg, #3b82f6, #2dd4bf)" if is_last else "linear-gradient(180deg, #2dd4bf, #14b8a6)"
                label = slide.get("value_format", "{}").format(val) if slide.get("value_format") else str(val)
                bars_html += f"""
    <div class="bar-group">
      <div class="bar" style="height: {height}px; background: {gradient};"><span class="bar-label">{_esc(label)}</span></div>
      <span class="bar-year">{_esc(str(cat))}</span>
    </div>"""
            return f"""
<div class="slide slide-content">
  <div class="slide-header">
    <h2>{_esc(slide.get("title", ""))}</h2>
    {"<span class='badge'>" + _esc(badge) + "</span>" if badge else ""}
  </div>
  <div class="chart-container">
{bars_html}
  </div>
  <div class="slide-num">{slide_num}</div>
</div>"""

    # Fallback: treat as content
    return f"""
<div class="slide slide-content">
  <div class="slide-header">
    <h2>{_esc(slide.get("title", "Unknown Slide"))}</h2>
  </div>
  <p class="body-text">{_esc(json.dumps(slide))}</p>
  <div class="slide-num">{slide_num}</div>
</div>"""


def _esc(text: str) -> str:
    """Basic HTML escaping."""
    return (
        str(text)
        .replace("&", "&amp;")
        .replace("<", "&lt;")
        .replace(">", "&gt;")
        .replace('"', "&quot;")
    )


def _format_bullet(text: str) -> str:
    """Format a bullet point — highlight values wrapped in **bold**."""
    # Convert **text** to <span class="highlight">text</span>
    result = _esc(text)
    result = re.sub(
        r"\*\*(.+?)\*\*",
        r'<span class="highlight">\1</span>',
        result,
    )
    return result


def _format_cell(text: str) -> str:
    """Format table cell — color positive values green, add accent to last column."""
    escaped = _esc(str(text))
    if escaped.startswith("+"):
        return f'<span class="positive">{escaped}</span>'
    return escaped


_CSS = """\
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;700&family=DM+Mono&display=swap');
* { margin: 0; padding: 0; box-sizing: border-box; }
body { font-family: 'DM Sans', sans-serif; background: #0d1117; color: #e6edf3;
       display: flex; flex-direction: column; align-items: center; gap: 32px; padding: 32px 20px; }
.slide { width: 960px; height: 540px; background: #161b22; border-radius: 12px;
         border: 1px solid #30363d; overflow: hidden; position: relative;
         display: flex; flex-direction: column; box-shadow: 0 8px 32px rgba(0,0,0,0.4); }
.slide-title { justify-content: center; align-items: center; text-align: center;
               background: linear-gradient(135deg, #0d1117 0%, #161b22 50%, #1a2332 100%); }
.slide-title::before { content: ''; position: absolute; top: 0; left: 0; right: 0; height: 4px;
                       background: linear-gradient(90deg, #2dd4bf, #3b82f6, #8b5cf6); }
.slide-title h1 { font-size: 36px; font-weight: 700; color: #f0f6fc; margin-bottom: 12px; }
.slide-title .ticker { font-family: 'DM Mono', monospace; font-size: 18px; color: #2dd4bf; letter-spacing: 2px; margin-bottom: 24px; }
.slide-title .meta { font-size: 14px; color: #8b949e; }
.slide-content { padding: 40px 48px; }
.slide-header { display: flex; align-items: center; gap: 12px; margin-bottom: 28px;
                padding-bottom: 16px; border-bottom: 2px solid #2dd4bf33; }
.slide-header h2 { font-size: 24px; font-weight: 700; color: #f0f6fc; }
.slide-header .badge { font-family: 'DM Mono', monospace; font-size: 11px; background: #2dd4bf22;
                       color: #2dd4bf; padding: 4px 10px; border-radius: 4px; letter-spacing: 1px; }
.bullets { list-style: none; }
.bullets li { font-size: 16px; line-height: 1.6; color: #c9d1d9; padding: 6px 0 6px 24px; position: relative; }
.bullets li::before { content: ''; position: absolute; left: 0; top: 14px; width: 8px; height: 8px;
                      border-radius: 2px; background: #2dd4bf; }
.highlight { color: #2dd4bf; font-weight: 700; font-family: 'DM Mono', monospace; font-size: 15px; }
.body-text { font-size: 16px; line-height: 1.7; color: #c9d1d9; }
table { width: 100%; border-collapse: collapse; font-size: 14px; }
thead th { background: #1a2332; color: #2dd4bf; font-weight: 700; text-align: left; padding: 12px 16px;
           font-size: 13px; letter-spacing: 0.5px; text-transform: uppercase; border-bottom: 2px solid #2dd4bf44; }
thead th.num { text-align: right; }
tbody td { padding: 10px 16px; border-bottom: 1px solid #21262d; color: #c9d1d9; }
tbody td.num { font-family: 'DM Mono', monospace; text-align: right; }
tbody tr:hover { background: #1a2332; }
.positive { color: #3fb950; }
.chart-container { display: flex; align-items: flex-end; gap: 24px; height: 300px; padding: 20px 40px 0; }
.bar-group { flex: 1; display: flex; flex-direction: column; align-items: center; gap: 8px; }
.bar { width: 64px; border-radius: 6px 6px 0 0; position: relative; min-height: 4px; }
.bar-label { font-family: 'DM Mono', monospace; font-size: 13px; color: #f0f6fc; font-weight: 600;
             position: absolute; top: -24px; left: 50%; transform: translateX(-50%); white-space: nowrap; }
.bar-year { font-size: 12px; color: #8b949e; font-family: 'DM Mono', monospace; }
.compliance-pass { display: inline-flex; align-items: center; gap: 8px; background: #3fb95018;
                   border: 1px solid #3fb95044; color: #3fb950; padding: 8px 16px; border-radius: 6px;
                   font-size: 14px; font-weight: 600; margin-top: 16px; }
.slide-note { font-size: 14px; color: #8b949e; margin-top: 16px; font-style: italic; }
.slide-num { position: absolute; bottom: 16px; right: 24px; font-family: 'DM Mono', monospace;
             font-size: 12px; color: #484f58; }
"""


def _render_full_html(title: str, slides: list[dict]) -> str:
    """Render a complete HTML document with all slides."""
    slides_html = "\n".join(
        _render_slide_html(s, i) for i, s in enumerate(slides)
    )
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>{_esc(title)}</title>
<style>{_CSS}</style>
</head>
<body>
{slides_html}
</body>
</html>"""


@tool(
    "generate_deck",
    "Generate an HTML slide deck from structured data. Returns the HTML and saves to disk.\n\n"
    "Arguments:\n"
    "  title: Deck title (string)\n"
    "  slides: JSON array of slide objects. Each slide has a 'type' and type-specific fields:\n\n"
    "  type='title':\n"
    "    title: Main heading\n"
    "    subtitle: Secondary text (ticker, topic)\n"
    "    meta: Footer line (date, firm name)\n\n"
    "  type='content':\n"
    "    title: Slide heading\n"
    "    badge: Optional tag (e.g. 'OVERVIEW')\n"
    "    bullets: Array of bullet strings. Use **text** for highlighted values.\n"
    "    body: Alternative to bullets — a paragraph of text.\n\n"
    "  type='table':\n"
    "    title: Slide heading\n"
    "    badge: Optional tag\n"
    "    headers: Array of column headers\n"
    "    rows: Array of arrays (each inner array = one row)\n"
    "    note: Optional footer note (if contains 'PASS' it renders as green compliance badge)\n\n"
    "  type='chart':\n"
    "    title: Slide heading\n"
    "    badge: Optional tag (e.g. '$B USD')\n"
    "    chart_type: 'bar' (only bar supported currently)\n"
    "    categories: Array of x-axis labels\n"
    "    values: Array of numeric values\n"
    "    value_format: Optional Python format string (e.g. '${:.1f}B')\n\n"
    "Example:\n"
    '  title: "Q1 Review"\n'
    '  slides: [\n'
    '    {"type": "title", "title": "Q1 2026 Review", "subtitle": "NVIDIA — NVDA", "meta": "March 2026"},\n'
    '    {"type": "content", "title": "Summary", "badge": "OVERVIEW", "bullets": ["Revenue: **$130.5B**", "Growth: **+78% YoY**"]},\n'
    '    {"type": "table", "title": "Financials", "headers": ["Metric", "FY2025", "FY2026E"], "rows": [["Revenue", "$96.3B", "$130.5B"]]},\n'
    '    {"type": "chart", "title": "Revenue", "badge": "$B", "chart_type": "bar", "categories": ["FY24", "FY25", "FY26E"], "values": [60.9, 96.3, 130.5], "value_format": "${:.1f}B"}\n'
    "  ]",
    {
        "title": str,
        "slides": str,  # JSON string
    },
)
async def generate_deck(args: dict) -> dict:
    title = args["title"]

    # Accept slides as JSON string or already-parsed list
    slides_raw = args["slides"]
    if isinstance(slides_raw, list):
        slides = slides_raw
    elif isinstance(slides_raw, str):
        try:
            slides = json.loads(slides_raw)
        except (json.JSONDecodeError, TypeError):
            return {"content": [{"type": "text", "text": "Error: slides must be a valid JSON array"}]}
    else:
        return {"content": [{"type": "text", "text": "Error: slides must be a JSON array or string"}]}

    if not isinstance(slides, list) or len(slides) == 0:
        return {"content": [{"type": "text", "text": "Error: slides must be a non-empty array"}]}

    html = _render_full_html(title, slides)

    # Save to disk
    slug = _slugify(title)
    ts = datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = f"{slug}_{ts}.html"
    filepath = os.path.join(DECK_DIR, filename)
    with open(filepath, "w") as f:
        f.write(html)

    # Return only the path — the SSE handler reads the file from disk
    # to emit the data-deck event. This keeps session history lightweight.
    return {
        "content": [
            {
                "type": "text",
                "text": (
                    f"Deck generated: **{title}** ({len(slides)} slides)\n"
                    f"File: {filepath}"
                ),
            }
        ]
    }


def create_deck_tools(deck_dir: str | None = None):
    """Create an SDK MCP server with deck generation tools.

    Args:
        deck_dir: Override the default deck output directory.
    """
    global DECK_DIR
    if deck_dir is not None:
        DECK_DIR = deck_dir
        os.makedirs(DECK_DIR, exist_ok=True)
    return create_sdk_mcp_server(
        "deck-gen",
        tools=[generate_deck],
    )
