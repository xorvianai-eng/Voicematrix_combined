"""Full-detail PDF renderer for the four astro reports.

A schema-agnostic recursive renderer walks each report dict and emits every
section (status maps as tables, everything else as headings, bullets and
key/value blocks) under NAKSHATRA MITRA branding.
"""
import re

from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import mm
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, HRFlowable,
)
from astro_charts import gauge, hbar, vbar, spectrum

GOLD = colors.HexColor("#8A7320")
INK = colors.HexColor("#1E2620")
MUT = colors.HexColor("#6E7B72")
LINE = colors.HexColor("#D8DEDA")
ZEBRA = colors.HexColor("#F4F6F4")

STATUS_HEX = {
    "EXALTED": "#2e7d32", "NORMAL": "#1976d2", "AFFLICTED": "#ed6c02",
    "WEAK": "#ed6c02", "MALEFIC": "#c62828", "INACTIVE": "#6a1b9a",
    "DEPLETED": "#5a6b60",
}

TITLE_MAP = {
    "planetary": ("Astro Planetary Frequency Analysis", "Your Complete Physical & Karmic Blueprint"),
    "money": ("Money Nakshatra Frequency Analysis", "Your Wealth & Abundance Blueprint"),
    "career": ("Career Nakshatra Frequency Analysis", "Your Professional Destiny Blueprint"),
    "relationship": ("Relationship Nakshatra Frequency Analysis", "Your Blueprint for Love, Connection & Harmony"),
    "nakshatra": ("Full Nakshatra Frequency Analysis", "Your Complete Cosmic Blueprint – 27 Nakshatras"),
}


def _styles():
    s = getSampleStyleSheet()
    s.add(ParagraphStyle("Brand", parent=s["Normal"], fontSize=10, textColor=GOLD, spaceAfter=2))
    s.add(ParagraphStyle("HTitle", parent=s["Title"], fontSize=23, textColor=INK, spaceAfter=6, leading=27))
    s.add(ParagraphStyle("Sub", parent=s["Normal"], fontSize=12, textColor=MUT, spaceAfter=10))
    s.add(ParagraphStyle("H1", parent=s["Heading1"], fontSize=15, textColor=INK, spaceBefore=14, spaceAfter=6))
    s.add(ParagraphStyle("H2", parent=s["Heading2"], fontSize=12, textColor=GOLD, spaceBefore=8, spaceAfter=3))
    s.add(ParagraphStyle("Body2", parent=s["Normal"], fontSize=10.5, leading=15, spaceAfter=2))
    s.add(ParagraphStyle("Bull", parent=s["Normal"], fontSize=10, leading=14, leftIndent=10, spaceAfter=1))
    s.add(ParagraphStyle("KV", parent=s["Normal"], fontSize=10, leading=14, spaceAfter=1))
    s.add(ParagraphStyle("Disc", parent=s["Italic"], fontSize=8.5, leading=12, textColor=MUT))
    return s


def _humanize(key: str) -> str:
    key = re.sub(r"^section\d+_", "", key)
    key = re.sub(r"^appendix$", "Appendix", key)
    return key.replace("_", " ").strip().title()


SKIP_KEYS = {"color", "icon", "threshold", "hz", "fill"}


def _clean(v):
    if v is None:
        return ""
    text = str(v)
    return text.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def _is_row_list(v):
    return (isinstance(v, list) and v and all(isinstance(i, dict) for i in v)
            and all(("score" in i) for i in v)
            and all(any(k in i for k in ("nakshatra", "planet", "name")) for i in v))


def _status_chip(status):
    hexc = STATUS_HEX.get(str(status).upper(), "#6E7B72")
    return f'<font color="{hexc}"><b>{_clean(status)}</b></font>'


def _row_table(rows, S):
    name_key = "nakshatra" if "nakshatra" in rows[0] else ("planet" if "planet" in rows[0] else "name")
    has_planet = "planet" in rows[0] and name_key != "planet"
    has_arch = "archetype" in rows[0]
    header = [name_key.title()]
    if has_planet:
        header.append("Planet")
    header += ["Score", "Status"]
    if has_arch:
        header.append("Archetype")
    data = [header]
    for r in rows:
        line = [Paragraph(_clean(r.get(name_key, "")), S["Bull"])]
        if has_planet:
            line.append(Paragraph(_clean(r.get("planet", "")), S["Bull"]))
        line.append(Paragraph(f"{r.get('score', 0)}%", S["Bull"]))
        line.append(Paragraph(_status_chip(r.get("status", "")), S["Bull"]))
        if has_arch:
            line.append(Paragraph(_clean(r.get("archetype", "")), S["Bull"]))
        data.append(line)
    ncol = len(header)
    widths = [95] if not has_planet else [80, 55]
    widths += [42, 70]
    if has_arch:
        widths.append(468 - sum(widths))
    else:
        widths[-1] = 468 - sum(widths[:-1])
    t = Table(data, colWidths=widths[:ncol], repeatRows=1)
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), INK),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("FONTSIZE", (0, 0), (-1, -1), 9),
        ("GRID", (0, 0), (-1, -1), 0.4, LINE),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, ZEBRA]),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("TOPPADDING", (0, 0), (-1, -1), 4), ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
        ("LEFTPADDING", (0, 0), (-1, -1), 5), ("RIGHTPADDING", (0, 0), (-1, -1), 5),
    ]))
    return t


def _render(value, flow, S, depth=0):
    if isinstance(value, (str, int, float)):
        txt = _clean(value)
        if txt:
            flow.append(Paragraph(txt, S["Body2"]))
        return
    if isinstance(value, list):
        if not value:
            return
        if _is_row_list(value):
            flow.append(_row_table(value, S))
            flow.append(Spacer(1, 4))
            return
        for item in value:
            if isinstance(item, dict):
                label = item.get("nakshatra") or item.get("planet") or item.get("name") or \
                    item.get("term") or item.get("timeline") or item.get("system") or item.get("title")
                if label:
                    extra = ""
                    if "score" in item:
                        extra = f' — {item["score"]}% · {_status_chip(item.get("status", ""))}'
                    flow.append(Paragraph(f'<b>{_clean(label)}</b>{extra}', S["KV"]))
                    for k, v in item.items():
                        if k in ("nakshatra", "planet", "name", "term", "timeline", "system", "title", "score", "status") or k in SKIP_KEYS:
                            continue
                        if isinstance(v, (str, int, float)) and str(v).strip():
                            flow.append(Paragraph(f'&nbsp;&nbsp;<i>{_humanize(k)}:</i> {_clean(v)}', S["Bull"]))
                        elif isinstance(v, list) and v and all(isinstance(x, str) for x in v):
                            flow.append(Paragraph(f'&nbsp;&nbsp;<i>{_humanize(k)}:</i> {_clean(", ".join(v))}', S["Bull"]))
                    flow.append(Spacer(1, 2))
                else:
                    _render(item, flow, S, depth + 1)
            else:
                flow.append(Paragraph(f"• {_clean(item)}", S["Bull"]))
        return
    if isinstance(value, dict):
        for k, v in value.items():
            if k in SKIP_KEYS:
                continue
            if isinstance(v, (dict, list)) and v:
                if depth < 2:
                    flow.append(Paragraph(_humanize(k), S["H2"]))
                _render(v, flow, S, depth + 1)
            elif isinstance(v, (str, int, float)) and str(v).strip():
                flow.append(Paragraph(f'<b>{_humanize(k)}:</b> {_clean(v)}', S["KV"]))
        return


def _overall_block(report, S, flow):
    """Pull overall score + status breakdown to the top when present."""
    overall = None
    breakdown = None
    for key in ("section3_analysis", "section4_analysis", "executive_summary"):
        sec = report.get(key)
        if isinstance(sec, dict):
            overall = sec.get("overall_score", overall)
            breakdown = sec.get("status_breakdown") or sec.get("planetary_health_summary") or breakdown
    if overall is not None:
        flow.append(Paragraph(f"Overall Frequency Score: <b>{overall}%</b>", S["H1"]))
    if isinstance(breakdown, dict):
        chips = "  ·  ".join(f"{_clean(k).title()}: {v}" for k, v in breakdown.items())
        flow.append(Paragraph(chips, S["Body2"]))
    flow.append(Spacer(1, 6))


def _visuals(report_type, report, S, flow):
    """Embed the same charts shown on the live dashboard."""
    if report_type == "planetary":
        analysis = report.get("executive_summary", {})
        overall = analysis.get("overall_score", 0)
        rows = report.get("profile_at_a_glance", [])
        body = report.get("health_mapping", {}).get("body_systems", [])
    else:
        analysis = report.get("section3_analysis") or report.get("section4_analysis") or {}
        overall = analysis.get("overall_score", 0)
        rows = analysis.get("status_map", [])
        body = []
    if not rows:
        return
    name_key = "planet" if report_type == "planetary" else "nakshatra"

    flow.append(Paragraph("Frequency Visualisation", S["H1"]))
    try:
        g = gauge(overall)
        g.hAlign = "CENTER"
        flow.append(g)
        flow.append(Spacer(1, 6))
        labels = [r.get(name_key, "") for r in rows]
        scores = [r.get("score", 0) for r in rows]
        statuses = [r.get("status", "") for r in rows]
        flow.append(spectrum(labels, scores, "#FBBF24" if report_type == "planetary" else "#22D3EE"))
        flow.append(Spacer(1, 6))
        title = "Planetary strength (%)" if report_type == "planetary" else "Nakshatra strength (%)"
        flow.append(hbar(labels, scores, statuses, title))
        flow.append(Spacer(1, 6))

        cat = analysis.get("category_breakdown")
        if cat:
            cl = [k.title() for k in cat.keys()]
            cs = [round(v.get("score", 0)) for v in cat.values()]
            flow.append(vbar(cl, cs, ["NORMAL"] * len(cl), "Category balance (%)"))
            flow.append(Spacer(1, 6))

        if body:
            bl = [b.get("system", "") for b in body]
            bs = [round(b.get("score", 0)) for b in body]
            flow.append(hbar(bl, bs, ["NORMAL"] * len(bl), "Body-system mapping (%)"))
            flow.append(Spacer(1, 6))
    except Exception:
        pass


def build_report_pdf(buf, report_type, report, client_info):
    S = _styles()
    doc = SimpleDocTemplate(buf, pagesize=A4, topMargin=20 * mm, bottomMargin=16 * mm,
                            leftMargin=18 * mm, rightMargin=18 * mm)
    title, subtitle = TITLE_MAP.get(report_type, (report.get("report_title", "Astro Report"),
                                                   report.get("subtitle", "")))
    flow = [
        Paragraph("NAKSHATRA MITRA™ · VoiceMatrix AI", S["Brand"]),
        Paragraph(_clean(report.get("report_title", title)), S["HTitle"]),
        Paragraph(_clean(report.get("subtitle", subtitle)), S["Sub"]),
    ]
    ci = client_info or {}
    meta = f"{_clean(ci.get('client_name', 'Client'))}  ·  {_clean(ci.get('scan_date', ''))}  ·  Report ID: {_clean(ci.get('report_id', ''))}"
    flow.append(Paragraph(meta, S["Body2"]))
    flow.append(HRFlowable(width="100%", thickness=0.6, color=LINE, spaceBefore=6, spaceAfter=8))

    _overall_block(report, S, flow)
    _visuals(report_type, report, S, flow)

    skip = {"report_title", "subtitle", "cover"}
    for key, value in report.items():
        if key in skip or not value:
            continue
        flow.append(HRFlowable(width="100%", thickness=0.4, color=LINE, spaceBefore=8, spaceAfter=4))
        flow.append(Paragraph(_humanize(key), S["H1"]))
        _render(value, flow, S)

    flow.append(Spacer(1, 12))
    flow.append(Paragraph(
        "This is a voice-frequency wellness insight for reflection and self-care — not a "
        "prediction, medical diagnosis, or professional astrological consultation.", S["Disc"]))
    doc.build(flow)
