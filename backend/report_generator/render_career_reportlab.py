"""ReportLab renderer for the complete 17-section Career Nakshatra report."""
from __future__ import annotations

import argparse
import json
from pathlib import Path

from reportlab.lib.colors import HexColor
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from reportlab.platypus import KeepTogether, PageBreak, Paragraph, Preformatted, SimpleDocTemplate, Spacer

try:
    from .render_career_charts import make_career_charts
    from .render_reportlab import DARK, GOLD, MUTED, build_styles, esc, make_table, scaled_image
except ImportError:
    from render_career_charts import make_career_charts
    from render_reportlab import DARK, GOLD, MUTED, build_styles, esc, make_table, scaled_image

DISCLAIMER = (
    "This report is a reflective career-development tool based on the supplied VoiceMatrix scoring model. "
    "It does not guarantee employment, income, promotion, business success, or suitability for a profession. "
    "Use it alongside experience, qualifications, circumstances, and independent professional advice."
)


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
    canvas.setTitle(f'VoiceMatrix Career Nakshatra Report — {doc.report_id}')
    canvas.setAuthor('VoiceMatrix')
    canvas.setSubject('Career Nakshatra Frequency Analysis')
    canvas.restoreState()


def later_pages(canvas, doc):
    width, height = A4
    canvas.saveState()
    canvas.setStrokeColor(HexColor('#d1d5db'))
    canvas.setLineWidth(0.4)
    canvas.line(doc.leftMargin, height - 14 * mm, width - doc.rightMargin, height - 14 * mm)
    canvas.setFont('Helvetica', 7)
    canvas.setFillColor(MUTED)
    canvas.drawString(doc.leftMargin, height - 11.5 * mm, 'VOICEMATRIX · CAREER NAKSHATRA FREQUENCY ANALYSIS')
    canvas.drawRightString(width - doc.rightMargin, 10 * mm, f'Page {doc.page}')
    canvas.restoreState()


def render(report: dict, charts: dict[str, Path], output: Path):
    styles = build_styles()
    doc = SimpleDocTemplate(str(output), pagesize=A4, rightMargin=17 * mm, leftMargin=17 * mm,
                            topMargin=20 * mm, bottomMargin=18 * mm,
                            title=f'VoiceMatrix Career — {report["cover_page"]["report_id"]}', author='VoiceMatrix')
    doc.report_id = report['cover_page']['report_id']
    story = []
    add = story.append
    p = lambda text, style='body': Paragraph(esc(text), styles[style])
    heading = lambda anchor, text: Paragraph(f'<a name="{anchor}"/>{esc(text)}', styles['h1'])

    def bullets(items, ordered=False):
        for index, item in enumerate(items, 1):
            add(p(f'{index}. {item}' if ordered else f'• {item}'))

    def break_and_heading(anchor, text):
        add(PageBreak())
        add(heading(anchor, text))

    cover = report['cover_page']
    add(Spacer(1, 18 * mm))
    add(Paragraph('VOICEMATRIX · NAKSHATRA MITRA', styles['cover_brand']))
    add(Paragraph('CAREER NAKSHATRA<br/><font color="#fbbf24">FREQUENCY ANALYSIS</font>', styles['cover_title']))
    add(Paragraph('Your Professional Destiny Blueprint — 12 Nakshatras · 5 Categories', styles['cover_sub']))
    add(Spacer(1, 59 * mm))
    add(Paragraph(f'CLIENT&nbsp;&nbsp; {esc(cover["client_name"])}<br/>SCAN DATE&nbsp;&nbsp; {esc(cover["scan_date"])}<br/>REPORT ID&nbsp;&nbsp; {esc(cover["report_id"])}<br/>EDITION&nbsp;&nbsp; DEMONSTRATION PREVIEW', styles['cover_meta']))
    add(PageBreak())

    add(heading('contents', 'Report contents'))
    add(p('This edition renders the complete generator output: all seventeen sections, twelve detailed Nakshatra readings, five category analyses, every profession list, activation protocol, daily practice, success indicator, and appendix entry.'))
    toc = [
        ('introduction', '01 · Introduction'), ('categories', '02 · Five Career Categories'),
        ('states', '03 · Career Nakshatra States'), ('frequency', '04 · Frequency Analysis'),
        ('category-analysis', '05 · Career Category Analysis'), ('concerns', '06 · Areas of Concern'),
        ('superpowers', '07 · Career Superpowers'), ('golden-rules', '08 · Golden Rules'),
        ('recommendations', '09 · Career Recommendations'), ('dos-donts', '10 · Dos and Don’ts'),
        ('root-cause', '11 · Root Cause Analysis'), ('activation', '12 · Activation Protocol'),
        ('daily-practices', '13 · Daily Practices'), ('timeline', '14 · Transformation Timeline'),
        ('success', '15 · Success Indicators'), ('conclusion', '16 · Conclusion'), ('appendix', '17 · Appendix'),
    ]
    for anchor, text in toc:
        add(Paragraph(f'<a href="#{anchor}" color="#273244">{esc(text)}</a>', styles['toc']))
    add(Spacer(1, 5 * mm))
    add(p('The web report preserves the interactive three-dimensional Nakshatra chart and real-time demonstration updates. This PDF includes static perspective charts generated from the same report data.', 'small'))

    break_and_heading('introduction', '01 · Introduction')
    intro = report['section1_introduction']
    add(p(intro['what_are_career_nakshatras']))
    add(p(intro['voice_as_instrument']))
    add(p(intro['how_transforms']))
    add(Paragraph('The five career energies', styles['h2']))
    add(make_table(styles, ['Category', 'Core energy', 'Career Nakshatras'],
                   [[x['category'], x['core_energy'], x['nakshatras']] for x in intro['five_categories_table']],
                   [0.28, 0.34, 0.38], doc.width))

    break_and_heading('categories', '02 · Five Career Categories')
    for category in report['section2_categories']:
        add(Paragraph(esc(category['name']), styles['h2']))
        add(p(category['narrative']))
        add(p(f"Core energy: {category['core_energy']}"))
        add(p(f"Best suited to: {category['best_for']}"))
        add(p(f"Career Nakshatras: {', '.join(category['nakshatras'])}", 'small'))

    break_and_heading('states', '03 · Career Nakshatra States')
    states = report['section3_status_definitions']
    add(make_table(styles, ['State', 'Score range', 'Description', 'Career meaning'],
                   [[status, states['score_ranges'].get(status, 'No detected signal'), definition['description'], definition['meaning']]
                    for status, definition in states['status_definitions'].items()],
                   [0.14, 0.18, 0.32, 0.36], doc.width))
    add(Paragraph('Twelve Career Nakshatra reference', styles['h2']))
    add(make_table(styles, ['Nakshatra', 'Category', 'Planet', 'Archetype'],
                   [[x['nakshatra'], x['category'], x['planet'], x['archetype']] for x in states['nakshatra_reference']],
                   [0.27, 0.19, 0.17, 0.37], doc.width))

    break_and_heading('frequency', '04 · Frequency Analysis')
    analysis = report['section4_analysis']
    add(make_table(styles, ['Overall score', 'Exalted', 'Normal', 'Weak', 'Malefic', 'Inactive'],
                   [[f"{analysis['overall_score']:.1f} / 100", str(analysis['status_breakdown']['EXALTED']),
                     str(analysis['status_breakdown']['NORMAL']), str(analysis['status_breakdown']['WEAK']),
                     str(analysis['status_breakdown']['MALEFIC']), str(analysis['status_breakdown']['INACTIVE'])]],
                   [0.24, 0.15, 0.15, 0.15, 0.16, 0.15], doc.width))
    add(Spacer(1, 3 * mm))
    add(KeepTogether([scaled_image(charts['overall'], doc.width, 76 * mm),
                      p('Figure 1 · Composite career score and twelve-Nakshatra status distribution.', 'caption')]))
    add(KeepTogether([scaled_image(charts['distribution'], doc.width, 77 * mm),
                      p('Figure 2 · Relative Career Nakshatra signal distribution on a bounded 0–100 scale.', 'caption')]))
    add(PageBreak())
    add(Paragraph('Three-dimensional and category visualisations', styles['h2']))
    add(KeepTogether([scaled_image(charts['spectrum'], doc.width, 95 * mm),
                      p('Figure 3 · Static PDF rendering of the interactive 3D Career Nakshatra field.', 'caption')]))
    add(KeepTogether([scaled_image(charts['categories'], doc.width, 75 * mm),
                      p('Figure 4 · Five category scores calculated as averages of their member Nakshatras.', 'caption')]))
    add(PageBreak())
    add(Paragraph('Nakshatra status map', styles['h2']))
    add(make_table(styles, ['Nakshatra', 'Category', 'Planet', 'Archetype', 'Score', 'Status'],
                   [[x['nakshatra'], x['category'], x['planet'], x['archetype'], f"{x['score']:.1f}%", x['status']]
                    for x in analysis['status_map']], [0.20, 0.14, 0.12, 0.26, 0.12, 0.16], doc.width))
    add(Paragraph('Category score calculation', styles['h2']))
    add(make_table(styles, ['Category', 'Included Nakshatras', 'Average score'],
                   [[key.title(), ', '.join(item['nakshatras']), f"{item['score']:.1f}%"]
                    for key, item in analysis['category_breakdown'].items()], [0.20, 0.62, 0.18], doc.width))
    add(PageBreak())
    add(Paragraph('Detailed Nakshatra readings', styles['h2']))
    add(p('Each generated reading includes the career expression, golden rule, honored and violated expressions, all anti-patterns, and the complete interpretation.'))
    for index, item in enumerate(report['detailed_analysis'], 1):
        add(Paragraph(f"{index:02d} · {esc(item['nakshatra'])} — {item['score']:.1f}% · {esc(item['status'])}", styles['h2']))
        add(p(f"{item['archetype']} · {item['category']} · Ruling planet: {item['planet']}", 'small'))
        add(Paragraph('<strong>Interpretation</strong><br/>' + esc(item['interpretation']), styles['note']))
        add(p(f"Career expression: {item['career_expression']}"))
        add(p(f"Golden rule: {item['golden_rule']}"))
        add(p(f"When honored: {item['when_honored']}"))
        add(p(f"When violated: {item['when_violated']}"))
        add(Paragraph('Anti-patterns to avoid', styles['h3']))
        bullets(item['anti_patterns'])

    break_and_heading('category-analysis', '05 · Career Category Analysis')
    for category in report['section5_category_analysis']['categories']:
        add(Paragraph(f"{esc(category['category_name'])} · {category['score']:.1f}%", styles['h2']))
        add(p(category['what_this_means']))
        add(make_table(styles, ['Nakshatra', 'Score', 'Status', 'Career expression'],
                       [[x['nakshatra'], f"{x['score']:.1f}%", x['status'], x['career_expression']]
                        for x in category['nakshatra_rows']], [0.20, 0.11, 0.15, 0.54], doc.width))
        add(Paragraph('Ideal career directions', styles['h3']))
        for career in category['ideal_careers']:
            add(p(f"• {career['title']} — {career['description']}"))

    break_and_heading('concerns', '06 · Areas of Concern')
    concerns = report['section6_areas_of_concern']
    if concerns['priority_list']:
        add(make_table(styles, ['Priority', 'Nakshatra', 'Category', 'Status', 'Current', 'Target', 'Impact'],
                       [[str(x['priority']), x['nakshatra'], x['category'], x['status'], f"{x['current_score']:.1f}%",
                         f"{x['target_score']}%", x['impact']] for x in concerns['priority_list']],
                       [0.08, 0.14, 0.12, 0.13, 0.10, 0.09, 0.34], doc.width))
    else:
        add(p('No concern-priority items were generated for this scan.'))
    add(Paragraph('<strong>Combined impact</strong><br/>' + esc(concerns['combined_impact']), styles['note']))

    break_and_heading('superpowers', '07 · Career Superpowers')
    powers = report['section7_superpowers']
    if powers['list']:
        for item in powers['list']:
            add(Paragraph(f"{esc(item['nakshatra'])} · {item['score']:.1f}% · {esc(item['status'])}", styles['h2']))
            add(p(f"{item['archetype']} · {item['category']} · {item['planet']}", 'small'))
            add(p(item['interpretation']))
            add(p(f"Golden rule: {item['golden_rule']}"))
            add(p(f"Career expression: {item['career_expression']}"))
            add(p(f"When honored: {item['when_honored']}"))
            add(p(f"When violated: {item['when_violated']}"))
            bullets(item['anti_patterns'])
    else:
        add(p('No Nakshatra crosses the Exalted threshold in this scan. The category analysis identifies the strongest available directions.'))
    add(Paragraph('<strong>How to leverage these strengths</strong><br/>' + esc(powers['how_to_leverage']), styles['note']))

    break_and_heading('golden-rules', '08 · Golden Rules')
    add(make_table(styles, ['Nakshatra', 'Core requirement', 'When honored', 'When violated'],
                   [[x['nakshatra'], x['core_requirement'], x['when_honored'], x['when_violated']]
                    for x in report['section8_golden_rules']], [0.17, 0.27, 0.28, 0.28], doc.width))

    break_and_heading('recommendations', '09 · Career Recommendations')
    rec = report['section9_career_recommendations']
    add(p(f"Natural direction: {rec['natural_direction']}"))
    add(p(f"Growth direction: {rec['growth_direction']}"))
    for label, direction in [('Primary direction', rec['primary']), ('Secondary direction', rec['secondary'])]:
        add(Paragraph(f"{label} · {esc(direction['category'])} · {direction['score']:.1f}%", styles['h2']))
        add(p(direction['why_fits']))
        add(p('Top Nakshatras: ' + ', '.join(f"{x['nakshatra']} ({x['score']:.1f}%, {x['status']})" for x in direction['top_nakshatras'])))
        for career in direction['careers']:
            add(p(f"• {career['title']} — {career['description']}"))
    add(Paragraph('Categories requiring conscious activation', styles['h2']))
    if rec['caution_categories']:
        for item in rec['caution_categories']:
            add(p(f"{item['category']} · {item['score']:.1f}% — {item['reason']}"))
    else:
        add(p('No category is flagged for caution in this scan.'))
    add(Paragraph('Top five ranked careers', styles['h2']))
    add(make_table(styles, ['Rank', 'Career', 'Description', 'Source category', 'Category score'],
                   [[str(i), x['career'], x['description'], x['from_category'], f"{x['category_score']:.1f}%"]
                    for i, x in enumerate(rec['top_5_careers'], 1)], [0.07, 0.21, 0.32, 0.27, 0.13], doc.width))

    break_and_heading('dos-donts', '10 · Dos and Don’ts')
    add(Paragraph('Do', styles['h2']))
    bullets(report['section10_dos_donts']['dos'])
    add(Paragraph('Don’t', styles['h2']))
    bullets(report['section10_dos_donts']['donts'])

    break_and_heading('root-cause', '11 · Root Cause Analysis')
    root = report['section11_root_cause']
    if root['category_analysis']:
        for category in root['category_analysis']:
            add(Paragraph(f"{esc(category['category'])} · {category['category_score']:.1f}%", styles['h2']))
            add(p(category['root_cause']))
            add(p('Blocked: ' + (', '.join(f"{x['nakshatra']} ({x['score']:.1f}%, {x['status']})" for x in category['blocked_nakshatras']) or 'None')))
            add(p('Weak: ' + (', '.join(f"{x['nakshatra']} ({x['score']:.1f}%, {x['status']})" for x in category['weak_nakshatras']) or 'None')))
    else:
        add(p('No category-level root-cause pattern was generated for this scan.'))
    add(Paragraph('<strong>Complete pattern cycle</strong><br/>' + esc(root['complete_cycle']), styles['note']))

    break_and_heading('activation', '12 · Activation Protocol')
    for index, (month, plan) in enumerate(report['section12_activation_plan'].items(), 1):
        add(Paragraph(f"Month {index} · {esc(plan['focus'])}", styles['h2']))
        add(p('Focus Nakshatras: ' + (', '.join(plan['focus_nakshatras']) or 'All protocol areas listed below')))
        add(make_table(styles, ['Area', 'Protocol', 'Commitment'],
                       [[x['area'], x['protocol'], x['commitment']] for x in plan['protocol']], [0.25, 0.57, 0.18], doc.width))

    break_and_heading('daily-practices', '13 · Daily Practices')
    practices = report['section13_daily_practices']
    for key, title, ordered in [('morning_ritual', 'Morning ritual', True), ('workday_integration', 'Workday integration', True),
                                ('evening_review', 'Evening review', False), ('weekly_review', 'Weekly review', False)]:
        add(Paragraph(title, styles['h2']))
        bullets(practices[key], ordered)

    break_and_heading('timeline', '14 · Transformation Timeline')
    add(make_table(styles, ['Timeline', 'Expected shift', 'Milestone'],
                   [[x['timeline'], x['expectation'], x['milestone']] for x in report['section14_transformation_timeline']],
                   [0.18, 0.45, 0.37], doc.width))

    break_and_heading('success', '15 · Success Indicators')
    for stage, items in report['section15_success_indicators'].items():
        add(Paragraph('Measured baseline' if stage == 'baseline' else f"Month {stage[-1]}", styles['h2']))
        bullets(items)

    break_and_heading('conclusion', '16 · Conclusion')
    conclusion = report['section16_conclusion']
    add(p(f"Overall career score: {conclusion['overall_score']:.1f} / 100"))
    add(p(f"Natural category: {conclusion['natural_category']}"))
    add(p(f"Growth category: {conclusion['growth_category']}"))
    add(Paragraph('<strong>Recurring pattern</strong><br/>' + esc(conclusion['recurring_pattern']), styles['note']))
    add(Paragraph('Immediate actions', styles['h2']))
    bullets(conclusion['immediate_actions'], True)
    add(Paragraph(esc(conclusion['invitation']), styles['quote']))

    break_and_heading('appendix', '17 · Appendix')
    appendix = report['section17_appendix']
    add(Paragraph('Complete Career Nakshatra mapping', styles['h2']))
    add(make_table(styles, ['Nakshatra', 'Category', 'Planet', 'Element', 'Chakra', 'Deity', 'Archetype', 'Golden rule'],
                   [[x['nakshatra'], x['category'], x['planet'], x['element'], x['chakra'], x['deity'], x['archetype'], x['golden_rule']]
                    for x in appendix['complete_mapping']], [0.13, 0.10, 0.09, 0.09, 0.12, 0.15, 0.14, 0.18], doc.width))
    add(Paragraph('Glossary', styles['h2']))
    add(make_table(styles, ['Term', 'Definition'], [[x['term'], x['definition']] for x in appendix['glossary']], [0.25, 0.75], doc.width))
    add(PageBreak())
    add(Paragraph('Calculation method', styles['h2']))
    for line in appendix['calculation_method'].splitlines():
        add(p(line, 'small'))
    add(Spacer(1, 6 * mm))
    add(Paragraph('<strong>Career reflection disclaimer</strong><br/>' + esc(DISCLAIMER) +
                  f'<br/><font size="8" color="#64748b">VoiceMatrix · {esc(cover["report_id"])} · {esc(cover["scan_date"])}</font>', styles['note']))
    doc.build(story, onFirstPage=first_page, onLaterPages=later_pages)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('report_json', type=Path)
    parser.add_argument('--build-dir', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    report = json.loads(args.report_json.read_text(encoding='utf-8'))
    charts = make_career_charts(report, args.build_dir)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    render(report, charts, args.output)
    print(args.output)


if __name__ == '__main__':
    main()
