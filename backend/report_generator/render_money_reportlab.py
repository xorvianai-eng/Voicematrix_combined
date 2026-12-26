"""ReportLab renderer for the complete 13-section Money Nakshatra report."""
from __future__ import annotations

import argparse, json
from pathlib import Path

from reportlab.lib.colors import HexColor
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from reportlab.graphics.shapes import Drawing, Rect, String
from reportlab.platypus import KeepTogether, PageBreak, Paragraph, SimpleDocTemplate, Spacer, TableStyle

try:
    from .render_money_charts import make_money_charts
    from .render_reportlab import build_styles, esc, make_table as base_make_table, scaled_image
except ImportError:
    from render_money_charts import make_money_charts
    from render_reportlab import build_styles, esc, make_table as base_make_table, scaled_image

DISCLAIMER = (
    "This report is a reflective financial-development tool based on the supplied VoiceMatrix scoring model. "
    "It does not guarantee income, wealth, business success, or investment outcomes. Use independent qualified "
    "advice for financial decisions."
)

VISUAL_BG = HexColor('#0A0B0D')
VISUAL_PANEL = HexColor('#121316')
VISUAL_GRID = HexColor('#262A31')
VISUAL_SIGNAL = HexColor('#FF9E40')
VISUAL_CYAN = HexColor('#5FA8C7')
VISUAL_TEXT = HexColor('#FBFBFB')
VISUAL_MUTED = HexColor('#B8BCC4')


def make_table(styles, headers, rows, widths, total_width):
    table = base_make_table(styles, headers, rows, widths, total_width)
    table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), VISUAL_PANEL),
        ('ROWBACKGROUNDS', (0, 1), (-1, -1), [VISUAL_BG, HexColor('#0F1115')]),
        ('LINEABOVE', (0, 0), (-1, 0), 1.2, VISUAL_SIGNAL),
        ('LINEBELOW', (0, 0), (-1, 0), 0.7, VISUAL_GRID),
        ('LINEBELOW', (0, -1), (-1, -1), 1.2, VISUAL_SIGNAL),
        ('LINEBELOW', (0, 1), (-1, -2), 0.25, VISUAL_GRID),
        ('TEXTCOLOR', (0, 0), (-1, -1), VISUAL_MUTED),
    ]))
    return table


def score_bar(score, status, width=150 * mm):
    colors = {'EXALTED': '#FF9E40', 'NORMAL': '#5FA8C7', 'WEAK': '#D9A24A', 'MALEFIC': '#D85C46', 'INACTIVE': '#69707A'}
    drawing = Drawing(width, 15)
    drawing.add(Rect(0, 3, width, 7, fillColor=VISUAL_GRID, strokeColor=None, rx=3, ry=3))
    drawing.add(Rect(0, 3, max(1.5, width * score / 100), 7, fillColor=HexColor(colors.get(status, '#5FA8C7')), strokeColor=None, rx=3, ry=3))
    drawing.add(String(width + 5, 3, f'{score:.1f}%', fontName='Helvetica-Bold', fontSize=8, fillColor=VISUAL_TEXT))
    drawing.width = width + 32
    return drawing


def first_page(canvas, doc):
    width, height = A4
    canvas.saveState()
    canvas.setFillColor(VISUAL_BG)
    canvas.rect(0, 0, width, height, stroke=0, fill=1)
    canvas.setStrokeColor(HexColor('#5f4b1c'))
    canvas.setLineWidth(0.8)
    canvas.circle(width + 18 * mm, height - 8 * mm, 62 * mm, stroke=1, fill=0)
    canvas.circle(width + 18 * mm, height - 8 * mm, 48 * mm, stroke=1, fill=0)
    canvas.setStrokeColor(HexColor('#334155'))
    canvas.line(18 * mm, 45 * mm, width - 18 * mm, 45 * mm)
    for x in range(18, 195, 8):
        canvas.line(x * mm, 20 * mm, x * mm, 42 * mm)
    canvas.setTitle(f'VoiceMatrix Money Nakshatra Report — {doc.report_id}')
    canvas.setAuthor('VoiceMatrix')
    canvas.setSubject('Money Nakshatra Frequency Analysis')
    canvas.restoreState()


def later_pages(canvas, doc):
    width, height = A4
    canvas.saveState()
    canvas.setFillColor(VISUAL_BG)
    canvas.rect(0, 0, width, height, stroke=0, fill=1)
    canvas.setStrokeColor(HexColor('#14171C'))
    canvas.setLineWidth(0.25)
    for x in range(20, 200, 20):
        canvas.line(x * mm, 18 * mm, x * mm, height - 18 * mm)
    for y in range(30, 285, 20):
        canvas.line(16 * mm, y * mm, width - 16 * mm, y * mm)
    canvas.setLineWidth(0.4)
    canvas.setStrokeColor(VISUAL_GRID)
    canvas.line(doc.leftMargin, height - 14 * mm, width - doc.rightMargin, height - 14 * mm)
    canvas.setFont('Helvetica', 7)
    canvas.setFillColor(VISUAL_MUTED)
    canvas.drawString(doc.leftMargin, height - 11.5 * mm, 'VOICEMATRIX · MONEY NAKSHATRA FREQUENCY ANALYSIS')
    canvas.drawRightString(width - doc.rightMargin, 10 * mm, f'Page {doc.page}')
    canvas.restoreState()


def render(report: dict, charts: dict[str, Path], output: Path):
    styles = build_styles()
    for name in ('body', 'small', 'table', 'caption', 'note', 'code', 'toc'):
        styles[name].textColor = VISUAL_MUTED
    styles['h1'].textColor = VISUAL_TEXT
    styles['h2'].textColor = VISUAL_SIGNAL
    styles['h3'].textColor = VISUAL_CYAN
    styles['table_head'].textColor = VISUAL_SIGNAL
    styles['note'].backColor = VISUAL_PANEL
    styles['note'].borderColor = VISUAL_SIGNAL
    styles['note'].textColor = VISUAL_MUTED
    styles['code'].backColor = VISUAL_PANEL
    styles['quote'].textColor = VISUAL_SIGNAL
    styles['cover_brand'].textColor = VISUAL_SIGNAL

    cover = report.get('cover_page') or report.get('cover') or {}
    report_id = str(cover.get('report_id', 'VMMONEY'))
    doc = SimpleDocTemplate(str(output), pagesize=A4, rightMargin=17 * mm, leftMargin=17 * mm,
                            topMargin=20 * mm, bottomMargin=18 * mm,
                            title=f'VoiceMatrix Money — {report_id}', author='VoiceMatrix')
    doc.report_id = report_id
    story = []
    add = story.append
    p = lambda text, style='body': Paragraph(esc(text), styles[style])
    heading = lambda anchor, text: Paragraph(f'<a name="{anchor}"/>{esc(text)}', styles['h1'])

    def visual(key, caption, height=65 * mm):
        if key in charts:
            add(KeepTogether([scaled_image(charts[key], doc.width, height), p(caption, 'caption')]))

    def bullets(items, ordered=False):
        for i, item in enumerate(items, 1):
            add(p(f'{i}. {item}' if ordered else f'• {item}'))

    def break_and_heading(anchor, text):
        add(PageBreak()); add(heading(anchor, text))

    # ---------- COVER ----------
    add(Spacer(1, 18 * mm))
    add(Paragraph('VOICEMATRIX · NAKSHATRA MITRA', styles['cover_brand']))
    add(Paragraph('MONEY NAKSHATRA<br/><font color="#FF9E40">FREQUENCY ANALYSIS</font>', styles['cover_title']))
    add(Paragraph('Your Wealth &amp; Abundance Blueprint — 8 Nakshatras', styles['cover_sub']))
    add(Spacer(1, 59 * mm))
    edition = 'DEMONSTRATION PREVIEW' if ('PREVIEW' in report_id.upper() or 'DEMO' in report_id.upper()) else 'CLIENT REPORT'
    add(Paragraph(
        f'CLIENT&nbsp;&nbsp; {esc(cover.get("client_name", "Client"))}<br/>'
        f'SCAN DATE&nbsp;&nbsp; {esc(cover.get("scan_date", "—"))}<br/>'
        f'REPORT ID&nbsp;&nbsp; {esc(report_id)}<br/>'
        f'EDITION&nbsp;&nbsp; {edition}',
        styles['cover_meta']))
    add(PageBreak())

    # ---------- TOC ----------
    add(heading('contents', 'Report contents'))
    add(p('This edition renders the complete generator output: all thirteen sections, eight detailed Nakshatra readings, wealth archetypes, dosha analysis, remediation protocol, daily practice, success indicators, and appendix entry.'))
    toc = [
        ('introduction', '01 · Introduction'), ('states', '02 · Nakshatra States'),
        ('frequency', '03 · Frequency Analysis'), ('concerns', '04 · Areas of Concern'),
        ('golden-rules', '05 · Golden Rules'), ('detailed', '06 · Detailed Nakshatra Readings'),
        ('dosha', '07 · Dosha Analysis'), ('remediation', '08 · Remediation Protocol'),
        ('practices', '09 · Daily Practices'), ('timeline', '10 · Transformation Timeline'),
        ('success', '11 · Success Indicators'), ('conclusion', '12 · Conclusion'),
        ('appendix', '13 · Appendix'),
    ]
    for anchor, text in toc:
        add(Paragraph(f'<a href="#{anchor}" color="#B8BCC4">{esc(text)}</a>', styles['toc']))
    add(Spacer(1, 5 * mm))
    add(p('The web report preserves the interactive three-dimensional Nakshatra chart and real-time demonstration updates. This PDF includes static perspective charts generated from the same report data.', 'small'))

    # ---------- 01 Introduction ----------
    break_and_heading('introduction', '01 · Introduction')
    intro = report.get('section1_introduction', {})
    add(p(intro.get('what_are_money_nakshatras', '')))
    add(p(intro.get('how_voice_reveals', '')))
    add(p(intro.get('cosmic_connection', '')))
    add(Paragraph('The eight primary Money Nakshatras', styles['h2']))
    naks = intro.get('primary_nakshatras', []) or [x['nakshatra'] for x in report.get('section3_analysis', {}).get('status_map', [])]
    add(p(', '.join(naks), 'small'))
    visual('element_pie', 'Visual 1 · Money framework composition; member count by element.', 60 * mm)

    # ---------- 02 Nakshatra States ----------
    break_and_heading('states', '02 · Nakshatra States')
    visual('status_pie', 'Visual 2 · Status composition as a proportion of all eight readings.', 60 * mm)
    states = report.get('section2_status_definitions', {})
    add(make_table(styles, ['State', 'Description', 'Meaning', 'Threshold'],
                   [[status, definition.get('description', ''), definition.get('meaning', ''), str(definition.get('threshold', '—'))]
                    for status, definition in states.items()],
                   [0.16, 0.36, 0.32, 0.16], doc.width))

    # ---------- 03 Frequency Analysis ----------
    break_and_heading('frequency', '03 · Frequency Analysis')
    analysis = report.get('section3_analysis', {})
    add(make_table(styles, ['Overall score', 'Exalted', 'Normal', 'Weak', 'Malefic', 'Inactive'],
                   [[f"{analysis.get('overall_score', 0):.1f} / 100",
                     str(analysis.get('status_breakdown', {}).get('EXALTED', 0)),
                     str(analysis.get('status_breakdown', {}).get('NORMAL', 0)),
                     str(analysis.get('status_breakdown', {}).get('WEAK', 0)),
                     str(analysis.get('status_breakdown', {}).get('MALEFIC', 0)),
                     str(analysis.get('status_breakdown', {}).get('INACTIVE', 0))]],
                   [0.24, 0.15, 0.15, 0.15, 0.16, 0.15], doc.width))
    add(Spacer(1, 3 * mm))
    add(KeepTogether([scaled_image(charts['overall'], doc.width, 76 * mm),
                      p('Figure 1 · Composite money score and eight-Nakshatra status distribution.', 'caption')]))
    add(KeepTogether([scaled_image(charts['distribution'], doc.width, 77 * mm),
                      p('Figure 2 · Relative Money Nakshatra signal distribution on a bounded 0–100 scale.', 'caption')]))
    add(PageBreak())
    add(Paragraph('Three-dimensional and element visualisations', styles['h2']))
    add(KeepTogether([scaled_image(charts['spectrum'], doc.width, 95 * mm),
                      p('Figure 3 · Static PDF rendering of the interactive 3D Money Nakshatra field.', 'caption')]))
    add(KeepTogether([scaled_image(charts['categories'], doc.width, 75 * mm),
                      p('Figure 4 · Element averages across the eight Money Nakshatras.', 'caption')]))
    add(PageBreak())
    add(Paragraph('Nakshatra status map', styles['h2']))
    add(make_table(styles, ['Nakshatra', 'Planet', 'Archetype', 'Score', 'Status'],
                   [[x['nakshatra'], x.get('planet', ''), x.get('archetype', ''),
                     f"{x.get('score', 0):.1f}%", x.get('status', '')]
                    for x in analysis.get('status_map', [])],
                   [0.22, 0.14, 0.30, 0.14, 0.20], doc.width))
    visual('score_matrix', 'Visual 3 · Nakshatra score matrix · all readings against status thresholds.', 90 * mm)
    visual('strength_ladder', 'Visual 4 · Strength ladder · strongest to weakest signal.', 65 * mm)
    visual('element_radar', 'Visual 5 · Four-axis element balance across Money Nakshatras.', 62 * mm)
    add(PageBreak())

    # ---------- 04 Areas of Concern ----------
    break_and_heading('concerns', '04 · Areas of Concern')
    concerns = report.get('section4_areas_of_concern', {})
    visual('concern_gaps', 'Visual 6 · Current readings and generated activation targets shown side by side.', 70 * mm)
    if concerns.get('priority_list'):
        add(make_table(styles, ['Priority', 'Nakshatra', 'Status', 'Current', 'Target', 'Impact'],
                       [[str(x['priority']), x['nakshatra'], x['status'], f"{x['current_score']:.1f}%",
                         f"{x['target_score']}%", x.get('impact', '')]
                        for x in concerns['priority_list']],
                       [0.10, 0.16, 0.13, 0.12, 0.10, 0.39], doc.width))
    else:
        add(p('No concern-priority items were generated for this scan.'))
    add(Paragraph('<strong>Combined impact</strong><br/>' + esc(concerns.get('combined_impact', '')), styles['note']))

    # ---------- 05 Golden Rules ----------
    break_and_heading('golden-rules', '05 · Golden Rules')
    visual('golden_rules_summary', 'Visual 7 · Golden rule compliance · score across each Money Nakshatra.', 90 * mm)
    add(make_table(styles, ['Nakshatra', 'Core requirement', 'When honored', 'When violated'],
                   [[x.get('nakshatra', ''), x.get('core_requirement', ''), x.get('when_honored', ''), x.get('when_violated', '')]
                    for x in report.get('section5_golden_rules', [])],
                   [0.16, 0.28, 0.28, 0.28], doc.width))

    # ---------- 06 Detailed Readings ----------
    break_and_heading('detailed', '06 · Detailed Nakshatra Readings')
    add(p('Each generated reading includes the Golden Rule, honored and violated expressions, all anti-patterns, and the complete interpretation.'))
    for index, item in enumerate(report.get('section6_detailed_analysis', []), 1):
        add(Paragraph(f"{index:02d} · {esc(item.get('nakshatra', ''))} — {item.get('score', 0):.1f}% · {esc(item.get('status', ''))}", styles['h2']))
        add(score_bar(item.get('score', 0), item.get('status', ''), doc.width - 12 * mm))
        add(Spacer(1, 2 * mm))
        add(p(f"{item.get('archetype', '')} · Ruling planet: {item.get('planet', '')}", 'small'))
        add(Paragraph('<strong>Interpretation</strong><br/>' + esc(item.get('interpretation', '')), styles['note']))
        add(p(f"Golden rule: {item.get('golden_rule', '')}"))
        add(p(f"When honored: {item.get('when_honored', '')}"))
        add(p(f"When violated: {item.get('when_violated', '')}"))
        add(Paragraph('Anti-patterns to avoid', styles['h3']))
        bullets(item.get('anti_patterns', []))

    # ---------- 07 Dosha Analysis ----------
    break_and_heading('dosha', '07 · Dosha Analysis')
    dosha = report.get('section7_dosha_analysis', {})
    visual('dosha_chart', 'Visual 8 · Nakshatra Dosha · priority financial blocks.', 65 * mm)
    if dosha.get('dosha_nakshatras'):
        add(make_table(styles, ['Nakshatra', 'Violated rule', 'Financial consequence'],
                       [[x['nakshatra'], x.get('violated_rule', ''), x.get('financial_consequence', '')]
                        for x in dosha['dosha_nakshatras']],
                       [0.18, 0.37, 0.45], doc.width))
    rc = dosha.get('root_causes', {})
    add(Paragraph('Root cause analysis', styles['h2']))
    for label, key in [('Violated rules', 'violated_rules'), ('Psychological patterns', 'psychological_patterns'),
                       ('Emotional blocks', 'emotional_blocks'), ('Karmic lessons', 'karmic_lessons')]:
        items = rc.get(key, [])
        if items:
            add(Paragraph(label, styles['h3']))
            bullets(items)
    if dosha.get('cost_of_violation'):
        add(Paragraph('The cost of violation', styles['h2']))
        bullets(dosha['cost_of_violation'])

    # ---------- 08 Remediation Protocol ----------
    break_and_heading('remediation', '08 · Remediation Protocol')
    visual('remediation_roadmap', 'Visual 9 · Protocol-action load across the three-month remediation sequence.', 62 * mm)
    visual('first_principles_balance', 'Visual 10 · First-principles balance · what to stop versus what to start.', 55 * mm)
    rem = report.get('section8_remediation', {})
    if rem.get('first_principles'):
        add(Paragraph('First principles', styles['h2']))
        add(make_table(styles, ['Nakshatra', 'Stop', 'Start'],
                       [[x['nakshatra'], x.get('stop', ''), x.get('start', '')]
                        for x in rem['first_principles']],
                       [0.20, 0.42, 0.38], doc.width))
    plan = rem.get('activation_plan', {})
    for i, (month_key, month_plan) in enumerate(plan.items(), 1):
        add(Paragraph(f"Month {i} · {esc(month_plan.get('title', ''))}", styles['h2']))
        add(p(f"Goal: {month_plan.get('goal', '')}"))
        if month_plan.get('focus_areas'):
            add(make_table(styles, ['Area', 'Protocol', 'Commitment'],
                           [[a.get('area', ''), a.get('protocol', ''), a.get('commitment', '')]
                            for a in month_plan['focus_areas']],
                           [0.25, 0.55, 0.20], doc.width))

    # ---------- 09 Daily Practices ----------
    break_and_heading('practices', '09 · Daily Practices')
    visual('practice_rhythm', 'Visual 11 · Number of practices and reflection prompts in each review cycle.', 55 * mm)
    practices = report.get('section9_daily_practices', {})
    for key, title, ordered in [('morning_ritual', 'Morning ritual', True),
                                ('workday_integration', 'Workday integration', True),
                                ('evening_practice', 'Evening practice', False),
                                ('weekly_review', 'Weekly review', False)]:
        add(Paragraph(title, styles['h2']))
        bullets(practices.get(key, []), ordered)

    # ---------- 10 Transformation Timeline ----------
    break_and_heading('timeline', '10 · Transformation Timeline')
    visual('transformation_path', 'Visual 12 · Seven-stage transformation path from awareness to integration.', 60 * mm)
    add(make_table(styles, ['Timeline', 'Expected shift', 'Milestone'],
                   [[x.get('timeline', ''), x.get('expectation', ''), x.get('milestone', '')]
                    for x in report.get('section10_transformation_timeline', [])],
                   [0.18, 0.45, 0.37], doc.width))

    # ---------- 11 Success Indicators ----------
    break_and_heading('success', '11 · Success Indicators')
    visual('target_trajectory', 'Visual 13 · Section 11 improvement targets; these are goals, not measured future results.', 55 * mm)
    si = report.get('section11_success_indicators', {})
    for stage, items in si.items():
        label = {'baseline': 'Measured baseline', 'month1_check_in': 'Month 1',
                 'month2_check_in': 'Month 2', 'month3_check_in': 'Month 3'}.get(stage, stage.replace('_', ' ').title())
        add(Paragraph(label, styles['h2']))
        bullets(items)

    # ---------- 12 Conclusion ----------
    break_and_heading('conclusion', '12 · Conclusion')
    visual('overall', 'Visual 14 · Closing dashboard · composite score and status distribution.', 55 * mm)
    visual('archetype_ranking', 'Visual 15 · Wealth archetype ranking · score by Money Nakshatra archetype.', 70 * mm)
    concl = report.get('section12_conclusion', {})
    add(p(f"Overall money score: {concl.get('overall_score', 0):.1f} / 100"))
    if concl.get('wealth_superpowers'):
        add(p(f"Wealth superpowers: {', '.join(concl['wealth_superpowers'])}"))
    if concl.get('growth_areas'):
        add(p(f"Growth areas: {', '.join(concl['growth_areas'])}"))
    if concl.get('primary_golden_rule'):
        add(p(f"Primary golden rule: {concl['primary_golden_rule']}"))
    if concl.get('price_of_violation'):
        add(Paragraph('<strong>Price of violation</strong>', styles['note']))
        bullets(concl['price_of_violation'])
    add(Paragraph('Immediate actions', styles['h2']))
    bullets(concl.get('immediate_actions', []), True)
    follow = concl.get('follow_up', {})
    if follow:
        add(Paragraph('Follow-up cadence', styles['h2']))
        for k, v in follow.items():
            add(p(f"{k.replace('_', ' ').title()}: {v}"))

    # ---------- 13 Appendix ----------
    break_and_heading('appendix', '13 · Appendix')
    ap = report.get('appendix', {})
    add(Paragraph('Complete Money Nakshatra mapping', styles['h2']))
    add(make_table(styles, ['Nakshatra', 'Planet', 'Element', 'Chakra', 'Deity', 'Symbol', 'Archetype', 'Golden rule'],
                   [[x.get('nakshatra', ''), x.get('planet', ''), x.get('element', ''), x.get('chakra', ''),
                     x.get('deity', ''), x.get('symbol', ''), x.get('wealth_archetype', ''), x.get('golden_rule', '')]
                    for x in ap.get('complete_mapping', [])],
                   [0.14, 0.10, 0.10, 0.12, 0.13, 0.12, 0.14, 0.15], doc.width))
    add(Paragraph('Glossary', styles['h2']))
    add(make_table(styles, ['Term', 'Definition'],
                   [[x.get('term', ''), x.get('definition', '')] for x in ap.get('glossary', [])],
                   [0.25, 0.75], doc.width))
    add(PageBreak())
    add(Paragraph('Calculation method', styles['h2']))
    for line in (ap.get('calculation_method') or '').splitlines():
        add(p(line, 'small'))
    add(Spacer(1, 6 * mm))
    add(Paragraph('<strong>Money reflection disclaimer</strong><br/>' + esc(DISCLAIMER) +
                  f'<br/><font size="8" color="#9A9AAB">VoiceMatrix · {esc(report_id)} · {esc(cover.get("scan_date", ""))}</font>',
                  styles['note']))

    doc.build(story, onFirstPage=first_page, onLaterPages=later_pages)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('report_json', type=Path)
    parser.add_argument('--build-dir', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    report = json.loads(args.report_json.read_text(encoding='utf-8'))
    charts = make_money_charts(report, args.build_dir)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    render(report, charts, args.output)
    print(args.output)


if __name__ == '__main__':
    main()