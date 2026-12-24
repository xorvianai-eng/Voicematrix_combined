"""ReportLab fallback renderer for complete VoiceMatrix reports."""
from __future__ import annotations

import argparse
import html
import json
from pathlib import Path

from PIL import Image as PILImage
from reportlab.lib import colors
from reportlab.lib.colors import HexColor
from reportlab.lib.enums import TA_CENTER, TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.platypus import (
    Image, KeepTogether, PageBreak, Paragraph, Preformatted, SimpleDocTemplate,
    Spacer, Table, TableStyle,
)

try:
    from .render_pdf import make_charts
except ImportError:
    from render_pdf import make_charts

INK = HexColor('#273244')
DARK = HexColor('#172033')
MUTED = HexColor('#64748b')
GOLD = HexColor('#9a6700')
PALE = HexColor('#f5f5f5')
RULE = HexColor('#9ca3af')


def esc(value: object) -> str:
    return html.escape(str(value), quote=True)


def build_styles():
    base = getSampleStyleSheet()
    return {
        'body': ParagraphStyle('VMBody', parent=base['BodyText'], fontName='Times-Roman', fontSize=10.2, leading=15.4, textColor=INK, spaceAfter=6, alignment=TA_LEFT),
        'small': ParagraphStyle('VMSmall', parent=base['BodyText'], fontName='Helvetica', fontSize=8, leading=11.5, textColor=MUTED, spaceAfter=5),
        'h1': ParagraphStyle('VMH1', parent=base['Heading1'], fontName='Helvetica-Bold', fontSize=18, leading=22, textColor=DARK, spaceBefore=3, spaceAfter=12, keepWithNext=True),
        'h2': ParagraphStyle('VMH2', parent=base['Heading2'], fontName='Helvetica-Bold', fontSize=12, leading=15, textColor=DARK, spaceBefore=12, spaceAfter=6, keepWithNext=True),
        'h3': ParagraphStyle('VMH3', parent=base['Heading3'], fontName='Helvetica-Bold', fontSize=10, leading=13, textColor=INK, spaceBefore=9, spaceAfter=4, keepWithNext=True),
        'table': ParagraphStyle('VMTable', parent=base['BodyText'], fontName='Helvetica', fontSize=7.4, leading=10.2, textColor=INK),
        'table_head': ParagraphStyle('VMTableHead', parent=base['BodyText'], fontName='Helvetica-Bold', fontSize=7, leading=9, textColor=DARK),
        'caption': ParagraphStyle('VMCaption', parent=base['BodyText'], fontName='Helvetica', fontSize=8, leading=10, textColor=MUTED, spaceBefore=3, spaceAfter=10),
        'note': ParagraphStyle('VMNote', parent=base['BodyText'], fontName='Times-Roman', fontSize=10, leading=15, textColor=INK, leftIndent=10, borderColor=GOLD, borderWidth=1, borderPadding=8, backColor=PALE, spaceBefore=7, spaceAfter=8),
        'quote': ParagraphStyle('VMQuote', parent=base['BodyText'], fontName='Times-Italic', fontSize=12, leading=18, textColor=GOLD, leftIndent=14, borderColor=GOLD, borderWidth=1, borderPadding=8, spaceBefore=10),
        'code': ParagraphStyle('VMCode', parent=base['Code'], fontName='Courier', fontSize=8, leading=12, backColor=PALE, borderPadding=8, textColor=INK),
        'toc': ParagraphStyle('VMTOC', parent=base['BodyText'], fontName='Helvetica', fontSize=10, leading=20, textColor=INK, leftIndent=5),
        'cover_brand': ParagraphStyle('VMCoverBrand', parent=base['BodyText'], fontName='Helvetica-Bold', fontSize=12, leading=16, textColor=HexColor('#fbbf24'), spaceAfter=110),
        'cover_title': ParagraphStyle('VMCoverTitle', parent=base['Title'], fontName='Helvetica-Bold', fontSize=28, leading=33, textColor=HexColor('#f8fafc'), alignment=TA_LEFT, spaceAfter=16),
        'cover_sub': ParagraphStyle('VMCoverSub', parent=base['BodyText'], fontName='Helvetica', fontSize=12, leading=18, textColor=HexColor('#cbd5e1')),
        'cover_meta': ParagraphStyle('VMCoverMeta', parent=base['BodyText'], fontName='Helvetica', fontSize=9, leading=16, textColor=HexColor('#e2e8f0')),
    }


def make_table(styles, headers, rows, widths, total_width):
    data = [[Paragraph(esc(x), styles['table_head']) for x in headers]]
    for row in rows:
        data.append([Paragraph(esc(x), styles['table']) for x in row])
    table = Table(data, colWidths=[total_width * value for value in widths], repeatRows=1, hAlign='LEFT')
    table.setStyle(TableStyle([
        ('LINEABOVE', (0, 0), (-1, 0), 1.2, DARK),
        ('LINEBELOW', (0, 0), (-1, 0), 0.7, DARK),
        ('LINEBELOW', (0, -1), (-1, -1), 1.2, DARK),
        ('VALIGN', (0, 0), (-1, -1), 'TOP'),
        ('LEFTPADDING', (0, 0), (-1, -1), 4),
        ('RIGHTPADDING', (0, 0), (-1, -1), 4),
        ('TOPPADDING', (0, 0), (-1, -1), 5),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 5),
    ]))
    return table


def scaled_image(path: Path, width: float, max_height: float = 175 * mm):
    with PILImage.open(path) as image:
        px_w, px_h = image.size
    height = width * px_h / px_w
    if height > max_height:
        height = max_height
        width = height * px_w / px_h
    return Image(str(path), width=width, height=height)


def first_page(canvas, doc):
    width, height = A4
    canvas.saveState()
    canvas.setFillColor(HexColor('#080d17'))
    canvas.rect(0, 0, width, height, stroke=0, fill=1)
    canvas.setStrokeColor(HexColor('#5f4b1c'))
    canvas.setLineWidth(0.8)
    canvas.circle(width + 18 * mm, height - 8 * mm, 62 * mm, stroke=1, fill=0)
    canvas.circle(width + 18 * mm, height - 8 * mm, 48 * mm, stroke=1, fill=0)
    canvas.setStrokeColor(HexColor('#334155'))
    canvas.line(18 * mm, 45 * mm, width - 18 * mm, 45 * mm)
    for x in range(18, 195, 8):
        canvas.line(x * mm, 20 * mm, x * mm, 42 * mm)
    canvas.setTitle(f'VoiceMatrix Complete Planetary Report — {doc.report_id}')
    canvas.setAuthor('VoiceMatrix')
    canvas.setSubject('Astro Planetary Frequency Analysis')
    canvas.restoreState()


def later_pages(canvas, doc):
    width, height = A4
    canvas.saveState()
    canvas.setStrokeColor(HexColor('#d1d5db'))
    canvas.setLineWidth(0.4)
    canvas.line(doc.leftMargin, height - 14 * mm, width - doc.rightMargin, height - 14 * mm)
    canvas.setFont('Helvetica', 7)
    canvas.setFillColor(MUTED)
    canvas.drawString(doc.leftMargin, height - 11.5 * mm, 'VOICEMATRIX · PLANETARY FREQUENCY ANALYSIS')
    canvas.drawRightString(width - doc.rightMargin, 10 * mm, f'Page {doc.page}')
    canvas.restoreState()


def render(report: dict, charts: dict[str, Path], output: Path):
    styles = build_styles()
    doc = SimpleDocTemplate(str(output), pagesize=A4, rightMargin=18 * mm, leftMargin=18 * mm, topMargin=20 * mm, bottomMargin=18 * mm,
                            title=f'VoiceMatrix — {report["cover"]["report_id"]}', author='VoiceMatrix')
    doc.report_id = report['cover']['report_id']
    story = []
    add = story.append
    p = lambda text, style='body': Paragraph(esc(text), styles[style])
    heading = lambda anchor, text: Paragraph(f'<a name="{anchor}"/>{esc(text)}', styles['h1'])
    cover = report['cover']
    summary = report['executive_summary']

    add(Spacer(1, 18 * mm))
    add(Paragraph('VOICEMATRIX · NAKSHATRA MITRA', styles['cover_brand']))
    add(Paragraph('ASTRO PLANETARY<br/><font color="#fbbf24">FREQUENCY ANALYSIS</font>', styles['cover_title']))
    add(Paragraph('Your Complete Physical &amp; Karmic Blueprint — 9 Planets', styles['cover_sub']))
    add(Spacer(1, 70 * mm))
    add(Paragraph(f'CLIENT&nbsp;&nbsp; {esc(cover["client_name"])}<br/>SCAN DATE&nbsp;&nbsp; {esc(cover["scan_date"])}<br/>REPORT ID&nbsp;&nbsp; {esc(cover["report_id"])}', styles['cover_meta']))
    add(PageBreak())

    add(heading('contents', 'Report contents'))
    add(p('This edition renders the complete generator output, including every planetary profile, health mapping, remedy, balancing-plan detail, and appendix entry.'))
    toc = [('introduction', '01 · Introduction'), ('summary', '02 · Executive summary'), ('visualisation', 'Frequency visualisation'), ('planets', '03 · Detailed planetary profiles'), ('health', '04 · Health mapping'), ('karmic', '05 · Karmic patterns'), ('remedies', '06 · Remedies'), ('plan', '07 · Three-month balancing plan'), ('conclusion', '08 · Conclusion'), ('appendix', '09 · Appendix')]
    for anchor, text in toc:
        add(Paragraph(f'<a href="#{anchor}" color="#273244">{esc(text)}</a>', styles['toc']))
    add(Spacer(1, 8 * mm))
    add(p('The interactive web report preserves the three-dimensional planetary chart. This PDF includes a static perspective rendering of the same scores so the chart is not lost in export.', 'small'))

    add(PageBreak())
    add(heading('introduction', '01 · Introduction'))
    add(p(report['introduction']['greeting']))
    add(p(report['introduction']['note'] + ' Status values describe relative signal patterns in this recording and are offered for reflection, not diagnosis.'))
    add(Paragraph('Planet health examples', styles['h2']))
    add(make_table(styles, ['Planet', 'Traditional body-area associations'], [[x['planet'], x['body_areas']] for x in report['introduction']['planet_health_examples']], [0.16, 0.84], doc.width))

    add(PageBreak())
    add(heading('summary', '02 · Executive summary'))
    add(make_table(styles, ['Overall score', 'Exalted', 'Normal', 'Afflicted', 'Weak', 'Depleted'], [[f'{summary["overall_score"]:.1f} / 100', str(summary['planetary_health_summary']['exalted']), str(summary['planetary_health_summary']['normal']), str(summary['planetary_health_summary']['afflicted']), str(summary['planetary_health_summary']['weak']), str(summary['planetary_health_summary']['depleted'])]], [0.24, 0.15, 0.15, 0.16, 0.15, 0.15], doc.width))
    add(Spacer(1, 4 * mm))
    add(scaled_image(charts['overall'], doc.width, 118 * mm))
    add(p('Figure 1 · Composite frequency score and nine-planet status distribution.', 'caption'))
    add(Paragraph('Strongest planets', styles['h2']))
    add(make_table(styles, ['Planet', 'Score', 'Status', 'Body areas'], [[x['planet'], f'{x["score"]:.1f}%', x['status'], x['body_areas']] for x in summary['strongest_planets']], [0.13, 0.12, 0.17, 0.58], doc.width))
    add(Paragraph('Lowest relative readings', styles['h2']))
    add(make_table(styles, ['Planet', 'Score', 'Status', 'Areas to support'], [[x['planet'], f'{x["score"]:.1f}%', x['status'], x['areas_to_support']] for x in summary['most_afflicted_planets']], [0.13, 0.12, 0.17, 0.58], doc.width))
    add(Paragraph('Profile at a glance', styles['h2']))
    add(make_table(styles, ['Planet', 'Score', 'Status', 'Key body areas'], [[x['planet'], f'{x["score"]:.1f}%', x['status'], x['key_body_areas']] for x in report['profile_at_a_glance']], [0.12, 0.11, 0.16, 0.61], doc.width))

    add(PageBreak())
    add(heading('visualisation', 'Frequency visualisation'))
    add(scaled_image(charts['distribution'], doc.width, 120 * mm))
    add(p('Figure 2 · Relative planetary strength on a bounded 0–100 scale.', 'caption'))
    add(scaled_image(charts['spectrum'], doc.width, 100 * mm))
    add(p('Figure 3 · Static PDF rendering of the interactive 3D planetary strength field.', 'caption'))

    add(PageBreak())
    add(heading('planets', '03 · Detailed planetary profiles'))
    add(p('Each profile includes the complete generated interpretation, traits, nakshatras, body associations, signal reading, reflection, and preventive recommendations.'))
    for index, planet in enumerate(report['detailed_planets']):
        if index > 0:
            add(PageBreak())
        add(Paragraph(f'{esc(planet["planet"])}<br/><font name="Helvetica" size="8" color="#9a6700">{esc(planet["archetype"])}</font>', styles['h1']))
        add(p(f'Relative strength: {planet["score"]:.1f}% · Status: {planet["status"]} · Element: {planet["element"]} · Temperament: {planet["temperament"]}', 'small'))
        add(p(planet['description']))
        add(Paragraph('Supportive traits', styles['h2']))
        add(p(', '.join(planet['positive_traits'])))
        add(Paragraph('Traits to balance', styles['h2']))
        add(p(', '.join(planet['negative_traits'])))
        add(Paragraph('Ruled nakshatras', styles['h2']))
        add(make_table(styles, ['Nakshatra', 'Reflection theme'], [[x['name'], x['note']] for x in planet['ruled_nakshatras']], [0.35, 0.65], doc.width))
        add(Paragraph('Body areas traditionally governed', styles['h2']))
        add(p(' · '.join(planet['body_parts_governed'])))
        add(Paragraph('<strong>Interpretation</strong><br/>' + esc(planet['interpretation']), styles['note']))
        add(Paragraph('Signal reading', styles['h2']))
        add(p(planet['prediction']))
        add(Paragraph('Reflection', styles['h2']))
        add(p(planet['reflection']))
        add(Paragraph('Preventive and supportive recommendations', styles['h2']))
        for index, recommendation in enumerate(planet['preventive_recommendations'], 1):
            add(p(f'{index}. {recommendation}'))

    add(PageBreak())
    add(heading('health', '04 · Health mapping'))
    add(scaled_image(charts['systems'], doc.width, 90 * mm))
    add(p('Figure 4 · Every body-system value is an average and remains between 0 and 100%.', 'caption'))
    add(make_table(styles, ['Body system', 'Planets', 'Relative mapping'], [[x['system'], ', '.join(x['planets']), f'{x["score"]:.1f}%'] for x in report['health_mapping']['body_systems']], [0.34, 0.44, 0.22], doc.width))
    blueprint = report['health_mapping']['body_blueprint']
    add(Paragraph('Strength areas', styles['h2']))
    add(p(', '.join(blueprint['strength_areas']) if blueprint['strength_areas'] else 'No system crosses the 70% relative-strength marker in this scan.'))
    add(Paragraph('Areas to support', styles['h2']))
    add(p(', '.join(blueprint['areas_to_support']) if blueprint['areas_to_support'] else 'No system falls below the 50% support marker in this scan.'))

    add(PageBreak())
    add(heading('karmic', '05 · Karmic patterns'))
    add(Paragraph('Dosha analysis', styles['h2']))
    for item in report['karmic_patterns']['dosha_analysis']:
        add(p(f'{item["dosha_type"]} · {", ".join(item["affected_planets"])} — {item["karmic_implication"]}'))
    add(Paragraph('Karmic life lessons', styles['h2']))
    for item in report['karmic_patterns']['karmic_life_lessons']:
        add(p(f'{item["planet"]} — {item["lesson"]}'))
    add(p(report['karmic_patterns']['footnote'], 'small'))

    add(PageBreak())
    add(heading('remedies', '06 · Remedies and supportive practices'))
    for remedy in report['remedies']:
        add(Paragraph(f'{esc(remedy["planet"])} · {esc(remedy["status"])}', styles['h2']))
        add(p(f'Sound therapy — Beej mantra: {remedy["sound_therapy"]["beej_mantra"]}; Planetary mantra: {remedy["sound_therapy"]["planetary_mantra"]}; Sound file: {remedy["sound_therapy"]["sound_file"]}'))
        add(p(f'Crystal therapy — {remedy["crystal_therapy"]["crystal"]}: {remedy["crystal_therapy"]["usage"]}'))
        add(p(f'Dietary guidance — Favour: {", ".join(remedy["dietary"]["foods_to_favor"])}. Limit or avoid: {", ".join(remedy["dietary"]["foods_to_avoid"])}.'))
        add(p(f'Lifestyle — Yoga: {remedy["lifestyle"]["yoga_asanas"]}. Daily routine: {remedy["lifestyle"]["daily_routine"]}'))
        add(p(f'Colour and aroma — {remedy["color_aroma"]["color"]}; {remedy["color_aroma"]["essential_oil"]}.', 'small'))
        add(p(remedy['note'], 'small'))

    add(PageBreak())
    add(heading('plan', '07 · Three-month balancing plan'))
    for index, month in enumerate(('month1', 'month2', 'month3'), 1):
        plan = report['balancing_plan'][month]
        focus = plan.get('focus_planets', plan.get('focus', ''))
        if isinstance(focus, list):
            focus = ', '.join(focus)
        add(Paragraph(f'Month {index} · {esc(plan["goal"])}', styles['h2']))
        add(p(f'Focus: {focus}'))
        for key, value in plan['daily_protocol'].items():
            add(p(f'{key.title()}: {value}'))

    add(PageBreak())
    add(heading('conclusion', '08 · Conclusion'))
    conclusion = report['conclusion']
    add(Paragraph('Strongest planets', styles['h2']))
    add(make_table(styles, ['Planet', 'Status', 'Body areas'], [[x['planet'], x['status'], x['body_areas']] for x in conclusion['strongest_planets']], [0.18, 0.2, 0.62], doc.width))
    add(Paragraph('Weakest relative readings', styles['h2']))
    add(make_table(styles, ['Planet', 'Status', 'Body areas', 'Key practice'], [[x['planet'], x['status'], x['body_areas'], x['key_practice']] for x in conclusion['weakest_planets']], [0.15, 0.18, 0.44, 0.23], doc.width))
    add(p('Karmic focus: ' + conclusion['karmic_focus']))
    add(p(conclusion['invitation']))
    add(Paragraph(esc(conclusion['quote']), styles['quote']))

    add(PageBreak())
    add(heading('appendix', '09 · Appendix'))
    add(Paragraph('Complete health mapping', styles['h2']))
    add(make_table(styles, ['Planet', 'Body areas'], [[x['planet'], x['body_parts']] for x in report['appendix']['complete_health_mapping']], [0.16, 0.84], doc.width))
    add(Paragraph('Glossary', styles['h2']))
    add(make_table(styles, ['Term', 'Definition'], [[x['term'], x['definition']] for x in report['appendix']['glossary']], [0.25, 0.75], doc.width))
    add(Paragraph('Calculation method', styles['h2']))
    add(Preformatted(report['appendix']['calculation_method'], styles['code']))
    add(Paragraph('V3 status rules', styles['h2']))
    add(p(report['appendix']['rules_text']))
    add(Spacer(1, 8 * mm))
    add(Paragraph('<strong>Wellness disclaimer</strong><br/>' + esc(report['disclaimer']) + f'<br/><font size="8" color="#64748b">VoiceMatrix · {esc(cover["report_id"])} · {esc(cover["scan_date"])}</font>', styles['note']))
    doc.build(story, onFirstPage=first_page, onLaterPages=later_pages)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('report_json', type=Path)
    parser.add_argument('--build-dir', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    report = json.loads(args.report_json.read_text())
    charts = make_charts(report, args.build_dir)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    render(report, charts, args.output)
    print(args.output)


if __name__ == '__main__':
    main()
