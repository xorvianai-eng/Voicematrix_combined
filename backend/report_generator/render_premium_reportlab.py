"""Shared premium ReportLab renderer for Planetary, Money, and Relationship JSON."""
from __future__ import annotations
import argparse
import json
from pathlib import Path

from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from reportlab.platypus import KeepTogether, PageBreak, Paragraph, SimpleDocTemplate, Spacer

try:
    from .premium_report import REPORT_CONFIGS, analysis, cover, humanize, points
    from .render_premium_charts import make_premium_charts
    from .render_career_reportlab import VISUAL_BG, VISUAL_CYAN, VISUAL_GRID, VISUAL_MUTED, VISUAL_PANEL, VISUAL_SIGNAL, VISUAL_TEXT, make_table, score_bar
    from .render_reportlab import build_styles, esc, scaled_image
except ImportError:
    from premium_report import REPORT_CONFIGS, analysis, cover, humanize, points
    from render_premium_charts import make_premium_charts
    from render_career_reportlab import VISUAL_BG, VISUAL_CYAN, VISUAL_GRID, VISUAL_MUTED, VISUAL_PANEL, VISUAL_SIGNAL, VISUAL_TEXT, make_table, score_bar
    from render_reportlab import build_styles, esc, scaled_image


def first_page(canvas, doc):
    width, height = A4
    canvas.saveState()
    canvas.setFillColor(VISUAL_BG)
    canvas.rect(0, 0, width, height, stroke=0, fill=1)
    canvas.setStrokeColor(VISUAL_GRID)
    canvas.setLineWidth(0.8)
    canvas.circle(width + 18 * mm, height - 8 * mm, 62 * mm, stroke=1, fill=0)
    canvas.circle(width + 18 * mm, height - 8 * mm, 48 * mm, stroke=1, fill=0)
    canvas.setStrokeColor(VISUAL_SIGNAL)
    canvas.line(18 * mm, 45 * mm, width - 18 * mm, 45 * mm)
    for x in range(18, 195, 8):
        canvas.line(x * mm, 20 * mm, x * mm, 42 * mm)
    canvas.setTitle(f"VoiceMatrix {doc.report_label} Report — {doc.report_id}")
    canvas.setAuthor("VoiceMatrix")
    canvas.setSubject(f"{doc.report_label} Frequency Analysis")
    canvas.restoreState()


def later_pages(canvas, doc):
    width, height = A4
    canvas.saveState()
    canvas.setFillColor(VISUAL_BG)
    canvas.rect(0, 0, width, height, stroke=0, fill=1)
    canvas.setStrokeColor(VISUAL_GRID)
    canvas.setLineWidth(0.25)
    for x in range(20, 200, 20):
        canvas.line(x * mm, 18 * mm, x * mm, height - 18 * mm)
    for y in range(30, 285, 20):
        canvas.line(16 * mm, y * mm, width - 16 * mm, y * mm)
    canvas.setLineWidth(0.4)
    canvas.line(doc.leftMargin, height - 14 * mm, width - doc.rightMargin, height - 14 * mm)
    canvas.setFont("Helvetica", 7)
    canvas.setFillColor(VISUAL_MUTED)
    canvas.drawString(doc.leftMargin, height - 11.5 * mm, f"VOICEMATRIX · {doc.report_label.upper()} FREQUENCY ANALYSIS")
    canvas.drawRightString(width - doc.rightMargin, 10 * mm, f"Page {doc.page}")
    canvas.restoreState()


def scalar(value):
    return value is None or isinstance(value, (str, int, float, bool))


def display(value):
    if isinstance(value, bool):
        return "Yes" if value else "No"
    return str(value if value is not None else "—")


def item_title(item, index):
    for key in ("nakshatra", "planet", "category", "name", "title", "term", "timeline", "checkup", "archetype"):
        if item.get(key):
            return str(item[key])
    return f"Entry {index + 1}"


def render(report, kind, charts, output):
    config = REPORT_CONFIGS[kind]
    styles = build_styles()
    for name in ("body", "small", "table", "caption", "note", "code", "toc"):
        styles[name].textColor = VISUAL_MUTED
    styles["h1"].textColor = VISUAL_TEXT
    styles["h2"].textColor = VISUAL_SIGNAL
    styles["h3"].textColor = VISUAL_CYAN
    styles["table_head"].textColor = VISUAL_SIGNAL
    styles["note"].backColor = VISUAL_PANEL
    styles["note"].borderColor = VISUAL_SIGNAL
    styles["note"].textColor = VISUAL_MUTED
    styles["quote"].textColor = VISUAL_SIGNAL
    styles["cover_brand"].textColor = VISUAL_SIGNAL
    meta = cover(report)
    doc = SimpleDocTemplate(str(output), pagesize=A4, rightMargin=17 * mm, leftMargin=17 * mm, topMargin=20 * mm, bottomMargin=18 * mm, title=f"VoiceMatrix {config['label']} — {meta['report_id']}", author="VoiceMatrix")
    doc.report_id = meta["report_id"]
    doc.report_label = config["label"]
    story = []
    add = story.append

    def paragraph(text, style="body"):
        return Paragraph(esc(display(text)).replace("\n", "<br/>"), styles[style])

    def heading(anchor, text):
        return Paragraph(f'<a name="{anchor}"/>{esc(text)}', styles["h1"])

    def visual(key, caption, height=63 * mm):
        if key in charts:
            add(KeepTogether([scaled_image(charts[key], doc.width, height), paragraph(caption, "caption")]))

    SKIP_KEYS = {"color", "icon", "threshold"}

    def render_value(value, label=None, depth=0):
        if value is None or value == "":
            return
        if label:
            add(Paragraph(esc(humanize(label)), styles["h3"] if depth < 2 else styles["h2"]))
        if scalar(value):
            add(paragraph(value))
            return
        if isinstance(value, list):
            if not value:
                return
            if all(scalar(item) for item in value):
                for item in value:
                    add(paragraph(f"• {display(item)}"))
                return
            if all(isinstance(item, dict) for item in value) and all(all(scalar(v) for v in item.values()) for item in value):
                headers = []
                for item in value:
                    for key, nested in item.items():
                        if scalar(nested) and key not in headers and key not in SKIP_KEYS:
                            headers.append(key)
                rows = [[display(item.get(key)) for key in headers] for item in value]
                first = 0.19 if len(headers) > 2 else 0.28
                rest = (1 - first) / (len(headers) - 1) if len(headers) > 1 else 1
                widths = [first] + [rest] * (len(headers) - 1) if len(headers) > 1 else [1]
                add(make_table(styles, [humanize(key) for key in headers], rows, widths, doc.width))
                return
            for index, item in enumerate(value):
                if isinstance(item, dict):
                    add(Paragraph(esc(item_title(item, index)), styles["h2"]))
                    title_keys = {"nakshatra", "planet", "category", "name", "title", "term", "timeline", "checkup", "archetype"}
                    for key, nested in item.items():
                        if key not in title_keys:
                            render_value(nested, key, depth + 1)
                else:
                    render_value(item, depth=depth + 1)
            return
        if isinstance(value, dict):
            for key, nested in value.items():
                if key in SKIP_KEYS:
                    continue
                render_value(nested, key, depth + 1)

    def render_analysis(value):
        status_rows = value.get("status_map", [])
        if status_rows:
            fields = [field for field in ("nakshatra", "category", "planet", "archetype", "score", "status") if any(field in row for row in status_rows)]
            weights = {"nakshatra": 0.19, "category": 0.15, "planet": 0.12, "archetype": 0.28, "score": 0.09, "status": 0.17}
            total = sum(weights[field] for field in fields)
            rows = [[f"{float(row.get(field, 0)):.1f}%" if field == "score" else display(row.get(field)) for field in fields] for row in status_rows]
            add(Paragraph("Complete reading matrix", styles["h2"]))
            add(make_table(styles, [humanize(field) for field in fields], rows, [weights[field] / total for field in fields], doc.width))
        breakdown = value.get("category_breakdown", {})
        if breakdown:
            add(Paragraph("Category score calculation", styles["h2"]))
            rows = [[humanize(key), ", ".join(item.get("nakshatras", [])) or "See detailed readings", f"{float(item.get('score', 0)):.1f}%"] for key, item in breakdown.items()]
            add(make_table(styles, ["Category", "Included Nakshatras", "Average score"], rows, [0.2, 0.62, 0.18], doc.width))
        classification = value.get("classification", {})
        if classification:
            rows = []
            for group, items in classification.items():
                readings = ", ".join(f"{item.get('nakshatra', item.get('planet', 'Reading'))} ({float(item.get('score', 0)):.1f}% · {item.get('status', '')})" for item in items) if items else "No readings in this classification."
                rows.append([humanize(group), readings])
            add(Paragraph("Classification summary", styles["h2"]))
            add(make_table(styles, ["Classification", "Readings"], rows, [0.2, 0.8], doc.width))

    def detailed_profiles(rows):
        omitted = {"nakshatra", "planet", "score", "status", "archetype", "category", "interpretation", "description"}
        for index, item in enumerate(rows, 1):
            _start = len(story)
            name = item.get("nakshatra") or item.get("planet")
            add(Paragraph(f"{index:02d} · {esc(name)} — {float(item.get('score', 0)):.1f}% · {esc(item.get('status', ''))}", styles["h2"]))
            add(score_bar(float(item.get("score", 0)), item.get("status", ""), doc.width - 36))
            subtitle = " · ".join(str(v) for v in (item.get("archetype"), item.get("category"), item.get("planet") if item.get("nakshatra") else None) if v)
            if subtitle:
                add(paragraph(subtitle, "small"))
            interpretation = item.get("interpretation") or item.get("description")
            if interpretation:
                add(Paragraph(f"<strong>Generated interpretation</strong><br/>{esc(interpretation)}", styles["note"]))
            for key, nested in item.items():
                if key not in omitted:
                    render_value(nested, key, 1)
            add(Spacer(1, 5 * mm))
            _chunk = story[_start:]
            del story[_start:]
            add(KeepTogether(_chunk))

    add(Spacer(1, 18 * mm))
    add(Paragraph("VOICEMATRIX · NAKSHATRA MITRA", styles["cover_brand"]))
    add(Paragraph(f'{esc(config["title"])}<br/><font color="#FF9E40">{esc(config["accent"])}</font>', styles["cover_title"]))
    add(Paragraph(esc(config["subtitle"]), styles["cover_sub"]))
    add(Spacer(1, 57 * mm))
    _rid = str(meta.get("report_id", "")).upper()
    _edition = "DEMONSTRATION PREVIEW" if ("PREVIEW" in _rid or "DEMO" in _rid) else "CLIENT REPORT"
    add(Paragraph(f'CLIENT&nbsp;&nbsp; {esc(meta.get("client_name", "Client"))}<br/>SCAN DATE&nbsp;&nbsp; {esc(meta.get("scan_date", "—"))}<br/>REPORT ID&nbsp;&nbsp; {esc(meta.get("report_id", "VMREPORT"))}<br/>EDITION&nbsp;&nbsp; {_edition}', styles["cover_meta"]))
    add(PageBreak())
    add(heading("contents", "Report contents"))
    add(paragraph(f"This edition uses the shared VoiceMatrix premium template and renders every generated section, all {len(points(kind, report))} readings, nested protocols, mappings, and appendix entries."))
    for index, (key, title_text, _) in enumerate(config["sections"], 1):
        add(Paragraph(f'<a href="#{kind}-{key}" color="#B8BCC4">{index:02d} · {esc(title_text)}</a>', styles["toc"]))
    add(Spacer(1, 5 * mm))
    add(paragraph("The web report includes interactive 3D and real-time demonstration updates. This PDF includes static perspective charts generated from the same public report data.", "small"))

    for index, (key, title_text, subtitle) in enumerate(config["sections"], 1):
        add(PageBreak())
        add(heading(f"{kind}-{key}", f"{index:02d} · {title_text}"))
        add(paragraph(subtitle, "small"))
        if key == "introduction":
            visual("radar", "Category signature · common visual framework.", 67 * mm)
        elif key in ("voice_reveals", "section2_categories"):
            visual("categories", "Category balance across the generated readings.", 60 * mm)
            visual("spectrum3d", "Static three-dimensional strength field.", 67 * mm)
        elif key == "executive_summary":
            visual("overview", "Composite score and status distribution.", 62 * mm)
            visual("strengths", "Strongest available signals.", 58 * mm)
        elif key in ("section3_analysis", "section4_analysis"):
            visual("overview", "Composite score and status distribution.", 48 * mm)
            visual("spectrum", "Relative signal distribution on a bounded 0–100 scale.", 45 * mm)
        elif key == "profile_at_a_glance":
            visual("score_matrix", "Complete reading matrix with common thresholds.", 62 * mm)
        elif key in ("section4_areas_of_concern", "section5_areas_of_concern", "section7_dosha_analysis", "section8_root_cause", "disease_predispositions"):
            visual("concerns", "Current readings and explicit protocol targets.", 42 * mm if key == "section7_dosha_analysis" else 52 * mm)
        elif key in ("strength_summary", "section9_superpowers"):
            visual("strengths", "Strength ladder · strongest available signals.", 62 * mm)
        elif key in ("section11_success_indicators", "section13_success_indicators", "section12_conclusion", "section15_conclusion", "conclusion"):
            visual("trajectory", "Improvement targets are goals, not measured future outcomes.", 42 * mm if "success" in key else 40 * mm)
        value = report.get(key)
        if key in ("detailed_planets", "section6_detailed_analysis", "section7_detailed_analysis") and isinstance(value, list):
            detailed_profiles(value)
        elif key in ("section3_analysis", "section4_analysis") and isinstance(value, dict):
            render_analysis(value)
        elif key == "section9_superpowers" and isinstance(value, dict):
            if value.get("how_to_leverage"):
                add(Paragraph(f"<strong>How to leverage these strengths</strong><br/>{esc(value['how_to_leverage'])}", styles["note"]))
            rows = [[item.get("nakshatra", "Reading"), item.get("category", "—"), f"{float(item.get('score', 0)):.1f}%", item.get("status", ""), item.get("golden_rule", "")] for item in value.get("list", [])]
            add(Paragraph("Strength readings", styles["h2"]))
            if rows:
                add(make_table(styles, ["Nakshatra", "Category", "Score", "Status", "Golden rule"], rows, [0.16, 0.17, 0.09, 0.13, 0.45], doc.width))
                add(paragraph("Complete interpretations, anti-patterns, and honored/violated expressions are retained in Section 07.", "small"))
            else:
                add(paragraph("No Nakshatra crosses the generated strength threshold in this scan. Use the category analysis to identify the strongest available directions."))
        elif key == "section7_dosha_analysis" and isinstance(value, dict):
            render_value(value.get("dosha_nakshatras", []), "Dosha Nakshatras")
            root_causes = value.get("root_causes", {})
            if root_causes:
                add(Paragraph("Root causes", styles["h2"]))
                rows = [[humanize(pattern), "; ".join(str(entry) for entry in entries)] for pattern, entries in root_causes.items()]
                add(make_table(styles, ["Pattern", "Generated entries"], rows, [0.22, 0.78], doc.width))
            render_value(value.get("cost_of_violation", []), "Cost of violation")
        elif key == "section2_categories" and kind == "relationship" and isinstance(value, (dict, list)):
            items = value.items() if isinstance(value, dict) else [(item.get("name", f"Category {index + 1}"), item) for index, item in enumerate(value)]
            rows = [[name, ", ".join(item.get("nakshatras", [])), item.get("function", ""), item.get("optimal_range", ""), item.get("description", "")] for name, item in items]
            add(make_table(styles, ["Category", "Nakshatras", "Function", "Optimal range", "Description"], rows, [0.18, 0.19, 0.22, 0.11, 0.30], doc.width))
        elif key == "section12_conclusion" and isinstance(value, dict):
            for nested_key, nested_value in value.items():
                if nested_key != "follow_up":
                    render_value(nested_value, nested_key)
            follow_up = value.get("follow_up", {})
            if follow_up:
                add(Paragraph("Follow up", styles["h2"]))
                add(make_table(styles, ["Checkpoint", "Action"], [[humanize(key), action] for key, action in follow_up.items()], [0.2, 0.8], doc.width))
        elif key == "section1_introduction" and kind == "relationship" and isinstance(value, dict):
            for nested_key, nested_value in value.items():
                if nested_key != "four_categories":
                    render_value(nested_value, nested_key)
            add(paragraph("The complete four-category framework follows in Section 02.", "small"))
        elif value is None or value == "" or value == [] or value == {}:
            add(paragraph("No additional entries were generated for this section.", "note"))
        else:
            render_value(value)
        if key == "appendix":
            add(Spacer(1, 7 * mm))
            add(Paragraph(f'<strong>{esc(config["label"])} reflection disclaimer</strong><br/>{esc(config["disclaimer"])}<br/><font size="8" color="#9A9AAB">VoiceMatrix · {esc(meta["report_id"])} · {esc(meta.get("scan_date", "—"))}</font>', styles["note"]))
    output.parent.mkdir(parents=True, exist_ok=True)
    doc.build(story, onFirstPage=first_page, onLaterPages=later_pages)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("kind", choices=list(REPORT_CONFIGS))
    parser.add_argument("report_json", type=Path)
    parser.add_argument("--build-dir", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    report = json.loads(args.report_json.read_text(encoding="utf-8"))
    charts = make_premium_charts(report, args.kind, args.build_dir)
    render(report, args.kind, charts, args.output)
    print(args.output)


if __name__ == "__main__":
    main()
