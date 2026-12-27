"""ReportLab renderer for the complete 13-section Planetary report."""
from __future__ import annotations

import argparse, json
from pathlib import Path

from reportlab.lib.colors import HexColor
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from reportlab.graphics.shapes import Drawing, Rect, String
from reportlab.platypus import KeepTogether, PageBreak, Paragraph, SimpleDocTemplate, Spacer, TableStyle

try:
    from .render_planetary_charts import make_planetary_charts
    from .render_reportlab import build_styles, esc, make_table as base_make_table, scaled_image
except ImportError:
    from render_planetary_charts import make_planetary_charts
    from render_reportlab import build_styles, esc, make_table as base_make_table, scaled_image

DISCLAIMER = (
    "This report is a reflective wellness and development tool based on the supplied VoiceMatrix scoring model. "
    "It is not a medical diagnosis or a guarantee of health outcomes. Use qualified professional advice for "
    "health decisions."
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
    colors = {'EXALTED': '#FF9E40', 'NORMAL': '#5FA8C7', 'AFFLICTED': '#D9A24A',
              'WEAK': '#E8853A', 'DEPLETED': '#D85C46'}
    drawing = Drawing(width, 15)
    drawing.add(Rect(0, 3, width, 7, fillColor=VISUAL_GRID, strokeColor=None, rx=3, ry=3))
    drawing.add(Rect(0, 3, max(1.5, width * score / 100), 7,
                     fillColor=HexColor(colors.get(status, '#5FA8C7')),
                     strokeColor=None, rx=3, ry=3))
    drawing.add(String(width + 5, 3, f'{score:.1f}%', fontName='Helvetica-Bold',
                       fontSize=8, fillColor=VISUAL_TEXT))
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
    canvas.setTitle(f'VoiceMatrix Planetary Report — {doc.report_id}')
    canvas.setAuthor('VoiceMatrix')
    canvas.setSubject('Astro Planetary Frequency Analysis')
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
    canvas.drawString(doc.leftMargin, height - 11.5 * mm,
                      'VOICEMATRIX · ASTRO PLANETARY FREQUENCY ANALYSIS')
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

    cover = report.get('cover') or report.get('cover_page') or {}
    report_id = str(cover.get('report_id', 'VMPLANET'))
    doc = SimpleDocTemplate(str(output), pagesize=A4, rightMargin=17 * mm, leftMargin=17 * mm,
                            topMargin=20 * mm, bottomMargin=18 * mm,
                            title=f'VoiceMatrix Planetary — {report_id}', author='VoiceMatrix')
    doc.report_id = report_id
    story = []
    add = story.append
    p = lambda text, style='body': Paragraph(esc(text), styles[style])
    heading = lambda anchor, text: Paragraph(f'<a name="{anchor}"/>{esc(text)}', styles['h1'])

    def visual(key, caption, height=65 * mm):
        if key in charts:
            add(KeepTogether([scaled_image(charts[key], doc.width, height),
                              p(caption, 'caption')]))

    def bullets(items, ordered=False):
        for i, item in enumerate(items or [], 1):
            add(p(f'{i}. {item}' if ordered else f'• {item}'))

    def break_and_heading(anchor, text):
        add(PageBreak()); add(heading(anchor, text))

    # ---------- COVER ----------
    add(Spacer(1, 18 * mm))
    add(Paragraph('VOICEMATRIX · NAKSHATRA MITRA', styles['cover_brand']))
    add(Paragraph('ASTRO PLANETARY<br/><font color="#FF9E40">FREQUENCY ANALYSIS</font>',
                  styles['cover_title']))
    add(Paragraph('Your Complete Physical &amp; Karmic Blueprint — 9 Planets', styles['cover_sub']))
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
    add(p('This edition renders the complete generator output: all thirteen sections, nine detailed planetary readings, body-system mapping, dosha analysis, remedies, balancing plan, and appendix entry.'))
    toc = [
        ('introduction', '01 · Introduction'),
        ('voice-reveals', '02 · What Your Voice Reveals'),
        ('executive-summary', '03 · Executive Summary'),
        ('profile', '04 · Profile at a Glance'),
        ('detailed', '05 · Detailed Planetary Analysis'),
        ('strength', '06 · Strength Summary'),
        ('health', '07 · Health Mapping'),
        ('disease', '08 · Preventive Priorities'),
        ('karmic', '09 · Karmic Patterns'),
        ('remedies', '10 · Remedies'),
        ('balancing', '11 · Balancing Plan'),
        ('conclusion', '12 · Conclusion'),
        ('appendix', '13 · Appendix'),
    ]
    for anchor, text in toc:
        add(Paragraph(f'<a href="#{anchor}" color="#B8BCC4">{esc(text)}</a>', styles['toc']))
    add(Spacer(1, 5 * mm))
    add(p('The web report preserves the interactive three-dimensional planetary chart and real-time demonstration updates. This PDF includes static perspective charts generated from the same report data.', 'small'))

    # ---------- 01 Introduction ----------
    break_and_heading('introduction', '01 · Introduction')
    intro = report.get('introduction', {}) or {}
    add(Paragraph('Planet health examples', styles['h2']))
    examples = intro.get('planet_health_examples', []) or []
    if examples:
        add(make_table(styles, ['Planet', 'Traditional body-area associations'],
                       [[ex.get('planet', ''), ex.get('body_areas', '')] for ex in examples],
                       [0.18, 0.82], doc.width))
    visual('element_pie', 'Visual 1 · Planetary framework composition · member count by element.', 60 * mm)

    # ---------- 02 What Your Voice Reveals ----------
    break_and_heading('voice-reveals', '02 · What Your Voice Reveals')
    vr = report.get('voice_reveals', {}) or {}
    visual('status_pie', 'Visual 2 · Status composition as a proportion of all nine readings.', 60 * mm)
    states = vr.get('frequency_states', []) or []
    if states:
        add(make_table(styles, ['State', 'Condition', 'Meaning'],
                       [[s.get('status', ''), s.get('condition', ''), s.get('meaning', '')]
                        for s in states],
                       [0.18, 0.22, 0.60], doc.width))
    freq = vr.get('planet_frequencies', []) or []
    if freq:
        add(Paragraph('Planet frequencies', styles['h2']))
        add(make_table(styles, ['Planet', 'Ruled body areas'],
                       [[f.get('planet', ''), f.get('ruled_body_areas', '')] for f in freq],
                       [0.18, 0.82], doc.width))

    # ---------- 03 Executive Summary ----------
    break_and_heading('executive-summary', '03 · Executive Summary')
    summary = report.get('executive_summary', {}) or {}
    counts = summary.get('planetary_health_summary', {}) or {}
    add(make_table(styles, ['Overall vitality', 'Exalted', 'Normal', 'Afflicted', 'Weak', 'Depleted'],
                   [[f"{float(summary.get('overall_score', 0)):.1f} / 100",
                     str(counts.get('exalted', 0)), str(counts.get('normal', 0)),
                     str(counts.get('afflicted', 0)), str(counts.get('weak', 0)),
                     str(counts.get('depleted', 0))]],
                   [0.24, 0.15, 0.15, 0.16, 0.15, 0.15], doc.width))
    add(Spacer(1, 3 * mm))
    add(KeepTogether([scaled_image(charts['overall'], doc.width, 76 * mm),
                      p('Figure 1 · Composite planetary vitality and nine-planet status distribution.', 'caption')]))
    add(KeepTogether([scaled_image(charts['distribution'], doc.width, 77 * mm),
                      p('Figure 2 · Relative planetary signal distribution on a bounded 0–100 scale.', 'caption')]))
    add(PageBreak())
    add(Paragraph('Three-dimensional and element visualisations', styles['h2']))
    add(KeepTogether([scaled_image(charts['spectrum'], doc.width, 95 * mm),
                      p('Figure 3 · Static PDF rendering of the interactive 3D planetary field.', 'caption')]))
    add(KeepTogether([scaled_image(charts['categories'], doc.width, 75 * mm),
                      p('Figure 4 · Element averages across the nine planets.', 'caption')]))
    strongest = summary.get('strongest_planets', []) or []
    weakest = summary.get('most_afflicted_planets', []) or []
    if strongest:
        add(Paragraph('Strongest planets', styles['h2']))
        add(make_table(styles, ['Planet', 'Score', 'Body areas'],
                       [[s.get('planet', ''), f"{float(s.get('score', 0)):.1f}%", s.get('body_areas', '')]
                        for s in strongest], [0.22, 0.16, 0.62], doc.width))
    if weakest:
        add(Paragraph('Most afflicted planets', styles['h2']))
        add(make_table(styles, ['Planet', 'Score', 'Body areas', 'Key risk'],
                       [[w.get('planet', ''), f"{float(w.get('score', 0)):.1f}%",
                         w.get('body_areas', ''), w.get('key_risk', '')]
                        for w in weakest], [0.18, 0.14, 0.34, 0.34], doc.width))

    # ---------- 04 Profile at a Glance ----------
    break_and_heading('profile', '04 · Profile at a Glance')
    add(p('Nine-planet status matrix with each planet’s score, status, and key body areas.'))
    profile = report.get('profile_at_a_glance', []) or []
    if profile:
        add(make_table(styles, ['Planet', 'Status', 'Score', 'Key body areas'],
                       [[x.get('planet', ''), x.get('status', ''),
                         f"{float(x.get('score', 0)):.1f}%", x.get('key_body_areas', '')]
                        for x in profile],
                       [0.14, 0.14, 0.12, 0.60], doc.width))
    visual('score_matrix', 'Visual 3 · Planetary score matrix · all readings against status thresholds.', 90 * mm)
    visual('strength_ladder', 'Visual 4 · Strength ladder · strongest to weakest signal.', 65 * mm)
    visual('element_radar', 'Visual 5 · Five-axis element balance across planets.', 62 * mm)

    # ---------- 05 Detailed Planetary Analysis ----------
    break_and_heading('detailed', '05 · Detailed Planetary Analysis')
    add(p('Each generated reading includes the archetype, governing body areas, traits, interpretation, and preventive recommendations.'))
    detailed = report.get('detailed_planets', []) or []
    for index, item in enumerate(detailed, 1):
        add(Paragraph(f"{index:02d} · {esc(item.get('planet', ''))} — {float(item.get('score', 0)):.1f}% · {esc(item.get('status', ''))}", styles['h2']))
        add(score_bar(float(item.get('score', 0)), item.get('status', ''), doc.width - 12 * mm))
        add(Spacer(1, 2 * mm))
        add(p(f"{item.get('archetype', '')} · Element: {item.get('element', '')} · Temperament: {item.get('temperament', '')}", 'small'))
        add(Paragraph('<strong>Interpretation</strong><br/>' + esc(item.get('interpretation', '')), styles['note']))
        pos = item.get('positive_traits') or []
        neg = item.get('negative_traits') or []
        if pos:
            add(p('Supportive traits: ' + ', '.join(pos)))
        if neg:
            add(p('Traits to balance: ' + ', '.join(neg)))
        bp = item.get('body_parts_governed') or []
        if bp:
            add(p('Body areas governed: ' + ', '.join(bp[:12]), 'small'))
        recs = item.get('preventive_recommendations') or []
        if recs:
            add(Paragraph('Preventive and supportive recommendations', styles['h3']))
            bullets(recs)

    # ---------- 06 Strength Summary ----------
    break_and_heading('strength', '06 · Strength Summary')
    ss = report.get('strength_summary', {}) or {}
    visual('archetype_ranking', 'Visual 6 · Planetary archetype ranking · score by planet archetype.', 75 * mm)
    if ss.get('strongest_planets'):
        add(Paragraph('Strongest planets', styles['h2']))
        add(make_table(styles, ['Planet', 'Score', 'Key strength'],
                       [[x.get('planet', ''), f"{float(x.get('score', 0)):.1f}%", x.get('key_strength', '')]
                        for x in ss['strongest_planets']],
                       [0.20, 0.14, 0.66], doc.width))
    if ss.get('weakest_planets'):
        add(Paragraph('Weakest planets', styles['h2']))
        add(make_table(styles, ['Planet', 'Score', 'Key vulnerability'],
                       [[x.get('planet', ''), f"{float(x.get('score', 0)):.1f}%", x.get('key_vulnerability', '')]
                        for x in ss['weakest_planets']],
                       [0.20, 0.14, 0.66], doc.width))

    # ---------- 07 Health Mapping ----------
    break_and_heading('health', '07 · Health Mapping')
    visual('body_systems', 'Visual 7 · Body systems · relative score per system.', 80 * mm)
    visual('body_blueprint', 'Visual 8 · Body blueprint · strengths vs vulnerabilities.', 55 * mm)
    hm = report.get('health_mapping', {}) or {}
    systems = hm.get('body_systems', []) or []
    if systems:
        add(Paragraph('Body system scores', styles['h2']))
        add(make_table(styles, ['System', 'Planets', 'Score'],
                       [[s.get('system', ''), ', '.join(s.get('planets', []) or []),
                         f"{float(s.get('score', 0)):.1f}"] for s in systems],
                       [0.28, 0.50, 0.22], doc.width))
    bp = hm.get('body_blueprint', {}) or {}
    if bp.get('strength_areas'):
        add(Paragraph('Strength areas', styles['h3']))
        bullets(bp['strength_areas'])
    if bp.get('vulnerability_areas'):
        add(Paragraph('Vulnerability areas', styles['h3']))
        bullets(bp['vulnerability_areas'])

    # ---------- 08 Preventive Priorities ----------
    break_and_heading('disease', '08 · Preventive Priorities')
    visual('disease_priority', 'Visual 9 · Preventive priority · actions per high-priority planet.', 60 * mm)
    dp = report.get('disease_predispositions', {}) or {}
    hp = dp.get('high_priority', []) or []
    if hp:
        add(Paragraph('High-priority planets', styles['h2']))
        add(make_table(styles, ['Planet', 'Risk areas', 'Preventive actions'],
                       [[p_.get('planet', ''), p_.get('risk_areas', ''),
                         '; '.join(p_.get('preventive_actions', []) or [])] for p_ in hp],
                       [0.14, 0.36, 0.50], doc.width))
    checkups = dp.get('recommended_checkups', []) or []
    if checkups:
        add(Paragraph('Recommended checkups', styles['h2']))
        add(make_table(styles, ['Checkup', 'Frequency'],
                       [[c.get('checkup', ''), c.get('frequency', '')] for c in checkups],
                       [0.60, 0.40], doc.width))

    # ---------- 09 Karmic Patterns ----------
    break_and_heading('karmic', '09 · Karmic Patterns')
    visual('karmic_chart', 'Visual 10 · Karmic dosha · affected planets.', 60 * mm)
    kp = report.get('karmic_patterns', {}) or {}
    if kp.get('dosha_analysis'):
        add(Paragraph('Dosha analysis', styles['h2']))
        add(make_table(styles, ['Dosha', 'Planets', 'Karmic implication'],
                       [[d.get('dosha_type', ''), ', '.join(d.get('affected_planets', []) or []),
                         d.get('karmic_implication', '')] for d in kp['dosha_analysis']],
                       [0.16, 0.20, 0.64], doc.width))
    if kp.get('karmic_life_lessons'):
        add(Paragraph('Karmic life lessons', styles['h2']))
        bullets([l.get('lesson', '') for l in kp['karmic_life_lessons']])

    # ---------- 10 Remedies ----------
    break_and_heading('remedies', '10 · Remedies')
    visual('remedies_load', 'Visual 11 · Remedies load · therapy categories per afflicted planet.', 60 * mm)
    remedies = report.get('remedies', []) or []
    for r in remedies:
        add(Paragraph(f"{esc(r.get('planet', ''))} · {esc(r.get('status', ''))}", styles['h2']))
        st = r.get('sound_therapy', {}) or {}
        gt = r.get('gemstone_therapy', {}) or {}
        di = r.get('dietary', {}) or {}
        ls = r.get('lifestyle', {}) or {}
        ca = r.get('color_aroma', {}) or {}
        if st:
            add(p(f"Sound therapy: {st.get('frequency_sound', '')} · Beej mantra: {st.get('beej_mantra', '')} · Planetary mantra: {st.get('planetary_mantra', '')}"))
        if gt:
            add(p(f"Gemstone: {gt.get('gemstone', '')} — {gt.get('usage', '')}"))
        if di:
            add(p(f"Foods to favor: {', '.join(di.get('foods_to_favor', []) or [])}"))
            add(p(f"Foods to avoid: {', '.join(di.get('foods_to_avoid', []) or [])}"))
        if ls:
            add(p(f"Yoga: {ls.get('yoga_asanas', '')} · Routine: {ls.get('daily_routine', '')}"))
        if ca:
            add(p(f"Color: {ca.get('color', '')} · Essential oil: {ca.get('essential_oil', '')}"))

    # ---------- 11 Balancing Plan ----------
    break_and_heading('balancing', '11 · Balancing Plan')
    visual('balancing_roadmap', 'Visual 12 · Balancing load · protocol steps by month.', 60 * mm)
    visual('target_trajectory', 'Visual 13 · Stated improvement targets, not measured future results.', 55 * mm)
    bp_plan = report.get('balancing_plan', {}) or {}
    for i, (month_key, plan) in enumerate(bp_plan.items(), 1):
        add(Paragraph(f"Month {i} · {esc(plan.get('goal', ''))}", styles['h2']))
        fp = plan.get('focus_planets')
        if fp:
            if isinstance(fp, list):
                add(p('Focus planets: ' + ', '.join(str(x) for x in fp)))
            else:
                add(p('Focus: ' + str(fp)))
        dp_ = plan.get('daily_protocol', {}) or {}
        if dp_:
            add(make_table(styles, ['Time', 'Protocol'],
                           [[k.title(), v] for k, v in dp_.items()],
                           [0.22, 0.78], doc.width))

    # ---------- 12 Conclusion ----------
    break_and_heading('conclusion', '12 · Conclusion')
    visual('overall', 'Visual 14 · Closing dashboard · composite vitality and status distribution.', 55 * mm)
    concl = report.get('conclusion', {}) or {}
    if concl.get('strongest_planets'):
        add(Paragraph('Strongest planets', styles['h2']))
        add(make_table(styles, ['Planet', 'Body areas'],
                       [[s.get('planet', ''), s.get('body_areas', '')]
                        for s in concl['strongest_planets']],
                       [0.22, 0.78], doc.width))
    if concl.get('weakest_planets'):
        add(Paragraph('Weakest planets', styles['h2']))
        add(make_table(styles, ['Planet', 'Body areas', 'Key practice'],
                       [[w.get('planet', ''), w.get('body_areas', ''), w.get('key_practice', '')]
                        for w in concl['weakest_planets']],
                       [0.18, 0.48, 0.34], doc.width))
    if concl.get('karmic_focus'):
        add(Paragraph('<strong>Karmic focus</strong><br/>' + esc(concl['karmic_focus']), styles['note']))
    if concl.get('invitation'):
        add(Paragraph(esc(concl['invitation']), styles['quote']))
    if concl.get('quote'):
        add(p(concl['quote'], 'small'))

    # ---------- 13 Appendix ----------
    break_and_heading('appendix', '13 · Appendix')
    ap = report.get('appendix', {}) or {}
    add(Paragraph('Complete health mapping', styles['h2']))
    hmap = ap.get('complete_health_mapping', []) or []
    if hmap:
        add(make_table(styles, ['Planet', 'Body parts', 'Diseases'],
                       [[h.get('planet', ''), h.get('body_parts', ''), h.get('diseases', '')]
                        for h in hmap],
                       [0.15, 0.42, 0.43], doc.width))
    add(Paragraph('Glossary', styles['h2']))
    add(make_table(styles, ['Term', 'Definition'],
                   [[g.get('term', ''), g.get('definition', '')]
                    for g in ap.get('glossary', []) or []],
                   [0.25, 0.75], doc.width))
    add(PageBreak())
    add(Paragraph('Calculation method', styles['h2']))
    for line in (ap.get('calculation_method') or '').splitlines():
        add(p(line, 'small'))
    add(Spacer(1, 6 * mm))
    add(Paragraph('<strong>Planetary reflection disclaimer</strong><br/>' + esc(DISCLAIMER) +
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
    charts = make_planetary_charts(report, args.build_dir)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    render(report, charts, args.output)
    print(args.output)


if __name__ == '__main__':
    main()