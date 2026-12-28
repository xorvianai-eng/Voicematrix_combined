"""ReportLab renderer for the complete 15-section Nakshatra report."""
from __future__ import annotations

import argparse, json
from pathlib import Path

from reportlab.lib.colors import HexColor
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from reportlab.graphics.shapes import Drawing, Rect, String
from reportlab.platypus import KeepTogether, PageBreak, Paragraph, SimpleDocTemplate, Spacer, TableStyle

try:
    from .render_nakshatra_charts import make_nakshatra_charts
    from .render_reportlab import build_styles, esc, make_table as base_make_table, scaled_image
except ImportError:
    from render_nakshatra_charts import make_nakshatra_charts
    from render_reportlab import build_styles, esc, make_table as base_make_table, scaled_image

DISCLAIMER = (
    "This report is a reflective personal-development tool based on the supplied VoiceMatrix scoring model. "
    "It does not guarantee life outcomes, financial results, career success, or any specific future. "
    "Use it alongside your own judgement and qualified professional advice where relevant."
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
    colors = {'EXALTED': '#FF9E40', 'NORMAL': '#5FA8C7', 'WEAK': '#D9A24A',
              'MALEFIC': '#D85C46', 'INACTIVE': '#69707A'}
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
    canvas.setTitle(f'VoiceMatrix Nakshatra Report — {doc.report_id}')
    canvas.setAuthor('VoiceMatrix')
    canvas.setSubject('Full Nakshatra Frequency Analysis')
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
                      'VOICEMATRIX · FULL NAKSHATRA FREQUENCY ANALYSIS')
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
    report_id = str(cover.get('report_id', 'VMNAK'))
    doc = SimpleDocTemplate(str(output), pagesize=A4, rightMargin=17 * mm, leftMargin=17 * mm,
                            topMargin=20 * mm, bottomMargin=18 * mm,
                            title=f'VoiceMatrix Nakshatra — {report_id}', author='VoiceMatrix')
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
    add(Paragraph('FULL NAKSHATRA<br/><font color="#FF9E40">FREQUENCY ANALYSIS</font>',
                  styles['cover_title']))
    add(Paragraph('Your Complete Cosmic Blueprint — 27 Nakshatras', styles['cover_sub']))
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
    add(p('This edition renders the complete generator output: all fifteen sections, 27 Nakshatra readings, chakra and element balances, soundscape protocol, activation plan, and appendix entry.'))
    toc = [
        ('introduction', '01 · Introduction'),
        ('voice-reveals', '02 · What Your Voice Reveals'),
        ('executive-summary', '03 · Executive Summary'),
        ('profile', '04 · Profile at a Glance'),
        ('detailed', '05 · Detailed Nakshatra Analysis'),
        ('planetary', '06 · Planetary Summary'),
        ('emotional', '07 · Emotional Mapping'),
        ('chakra', '08 · Chakra Balance'),
        ('elements', '09 · Elements Balance'),
        ('concerns', '10 · Areas of Concern'),
        ('soundscape', '11 · Soundscape'),
        ('activation', '12 · Activation Plan'),
        ('roadmap', '13 · Transformation Roadmap'),
        ('conclusion', '14 · Conclusion'),
        ('appendix', '15 · Appendix'),
    ]
    for anchor, text in toc:
        add(Paragraph(f'<a href="#{anchor}" color="#B8BCC4">{esc(text)}</a>', styles['toc']))
    add(Spacer(1, 5 * mm))
    add(p('The web report preserves the interactive three-dimensional Nakshatra chart and real-time updates. This PDF includes static perspective charts generated from the same report data.', 'small'))

    # ---------- 01 Introduction ----------
    break_and_heading('introduction', '01 · Introduction')
    intro = report.get('introduction', {}) or {}
    add(p(intro.get('what_are_nakshatras', '')))
    add(p(intro.get('how_nakshatra_mitra_works', '')))
    add(p(intro.get('science_behind', '')))
    visual('element_pie', 'Visual 1 · Nakshatra framework composition · member count by element.', 60 * mm)

    # ---------- 02 What Your Voice Reveals ----------
    break_and_heading('voice-reveals', '02 · What Your Voice Reveals')
    vr = report.get('voice_reveals', {}) or {}
    visual('status_pie', 'Visual 2 · Status composition as a proportion of all 27 readings.', 60 * mm)
    if vr.get('key_aspects'):
        add(Paragraph('Key aspects', styles['h2']))
        bullets(vr['key_aspects'], True)
    states = vr.get('four_states', []) or []
    if states:
        add(Paragraph('Four states', styles['h2']))
        add(make_table(styles, ['State', 'Condition', 'Meaning'],
                       [[s.get('status', ''), s.get('condition', ''), s.get('meaning', '')]
                        for s in states],
                       [0.16, 0.22, 0.62], doc.width))
    if vr.get('avg_hits_calculation'):
        add(p(vr['avg_hits_calculation'], 'small'))

    # ---------- 03 Executive Summary ----------
    break_and_heading('executive-summary', '03 · Executive Summary')
    es = report.get('executive_summary', {}) or {}
    b = es.get('breakdown', {}) or {}
    add(make_table(styles, ['Overall score', 'Exalted', 'Normal', 'Malefic', 'Inactive'],
                   [[f"{float(es.get('overall_score', 0)):.1f} / 100",
                     str(b.get('exalted', 0)), str(b.get('normal', 0)),
                     str(b.get('malefic', 0)), str(b.get('inactive', 0))]],
                   [0.28, 0.18, 0.18, 0.18, 0.18], doc.width))
    add(Spacer(1, 3 * mm))
    add(KeepTogether([scaled_image(charts['overall'], doc.width, 76 * mm),
                      p('Figure 1 · Composite nakshatra score and 27-Nakshatra status distribution.', 'caption')]))
    add(KeepTogether([scaled_image(charts['distribution'], doc.width, 77 * mm),
                      p('Figure 2 · Relative Nakshatra signal distribution on a bounded 0–100 scale.', 'caption')]))
    add(PageBreak())
    add(Paragraph('Three-dimensional and element visualisations', styles['h2']))
    add(KeepTogether([scaled_image(charts['spectrum'], doc.width, 95 * mm),
                      p('Figure 3 · Static PDF rendering of the interactive 3D Nakshatra field.', 'caption')]))
    add(KeepTogether([scaled_image(charts['categories'], doc.width, 75 * mm),
                      p('Figure 4 · Chakra balance across the 27 Nakshatras.', 'caption')]))
    ts = es.get('top_strengths', []) or []
    tg = es.get('top_growth_areas', []) or []
    if ts:
        add(Paragraph('Top strengths', styles['h2']))
        add(make_table(styles, ['Nakshatra', 'Score', 'Key trait'],
                       [[x.get('nakshatra', ''), f"{float(x.get('score', 0)):.1f}%", x.get('key_trait', '')]
                        for x in ts],
                       [0.30, 0.20, 0.50], doc.width))
    if tg:
        add(Paragraph('Top growth areas', styles['h2']))
        add(make_table(styles, ['Nakshatra', 'Score', 'Key challenge'],
                       [[x.get('nakshatra', ''), f"{float(x.get('score', 0)):.1f}%", x.get('key_challenge', '')]
                        for x in tg],
                       [0.30, 0.20, 0.50], doc.width))

    # ---------- 04 Profile at a Glance ----------
    break_and_heading('profile', '04 · Profile at a Glance')
    add(p('27-Nakshatra status matrix with each reading’s planet, status, score, and key archetype.'))
    profile = report.get('profile_at_a_glance', []) or []
    if profile:
        add(make_table(styles, ['Nakshatra', 'Planet', 'Status', 'Score', 'Key trait'],
                       [[x.get('nakshatra', ''), x.get('planet', ''), x.get('status', ''),
                         f"{float(x.get('score', 0)):.1f}%", x.get('key_trait', '')]
                        for x in profile],
                       [0.26, 0.14, 0.15, 0.13, 0.32], doc.width))
    visual('score_matrix', 'Visual 3 · Nakshatra score matrix · all 27 readings against thresholds.', 120 * mm)
    visual('strength_ladder', 'Visual 4 · Strength ladder · strongest to weakest signal.', 68 * mm)
    visual('element_radar', 'Visual 5 · Five-axis element balance across the 27 Nakshatras.', 62 * mm)

    # ---------- 05 Detailed Nakshatra Analysis ----------
    break_and_heading('detailed', '05 · Detailed Nakshatra Analysis')
    add(p('Each generated reading includes the interpretation, ruling planet, traits, element, chakra, deity, symbol, and mantras. Internal notes are omitted from this client edition.'))
    detailed = report.get('detailed_nakshatras', []) or []
    for index, item in enumerate(detailed, 1):
        add(Paragraph(f"{index:02d} · {esc(item.get('nakshatra', ''))} — {float(item.get('score', 0)):.1f}% · {esc(item.get('status', ''))}", styles['h2']))
        add(score_bar(float(item.get('score', 0)), item.get('status', ''), doc.width - 12 * mm))
        add(Spacer(1, 2 * mm))
        add(p(f"{item.get('archetype', '')} · {item.get('planet', '')} · Element: {item.get('element', '')} · Chakra: {item.get('chakra', '')}", 'small'))
        add(Paragraph('<strong>Interpretation</strong><br/>' + esc(item.get('interpretation', '')), styles['note']))
        if item.get('description'):
            add(p(item['description']))
        pos = item.get('positive_traits') or []
        neg = item.get('negative_traits') or []
        ep = item.get('emotional_positive') or []
        en = item.get('emotional_negative') or []
        if pos:
            add(p('Positive traits: ' + ', '.join(pos)))
        if neg:
            add(p('Negative traits: ' + ', '.join(neg)))
        if ep:
            add(p('Emotional positive: ' + ', '.join(ep)))
        if en:
            add(p('Emotional negative: ' + ', '.join(en)))
        detail_rows = []
        if item.get('deity'):
            detail_rows.append(('Deity', item['deity']))
        if item.get('symbol'):
            detail_rows.append(('Symbol', item['symbol']))
        if item.get('bija_mantra'):
            detail_rows.append(('Bija mantra', item['bija_mantra']))
        if item.get('name_mantra'):
            detail_rows.append(('Name mantra', item['name_mantra']))
        if detail_rows:
            add(make_table(styles, ['Attribute', 'Value'],
                           [[k, v] for k, v in detail_rows],
                           [0.30, 0.70], doc.width))

    # ---------- 06 Planetary Summary ----------
    break_and_heading('planetary', '06 · Planetary Summary')
    ps = report.get('planetary_summary', {}) or {}
    visual('planetary_summary', 'Visual 6 · Average score per ruling planet across its Nakshatras.', 78 * mm)
    scores = ps.get('planet_scores', []) or []
    if scores:
        add(Paragraph('Planet scores', styles['h2']))
        add(make_table(styles, ['Planet', 'Average score', 'Nakshatras'],
                       [[x.get('planet', ''), f"{float(x.get('avg_score', 0)):.1f}%",
                         ', '.join(f"{n.get('nakshatra', '')} ({float(n.get('score', 0)):.1f}%)"
                                   for n in x.get('individual_nakshatras', []) or [])]
                        for x in scores],
                       [0.16, 0.16, 0.68], doc.width))
    guide = ps.get('interpretation_guide', []) or []
    if guide:
        add(Paragraph('Interpretation guide', styles['h2']))
        bullets(guide)

    # ---------- 07 Emotional Mapping ----------
    break_and_heading('emotional', '07 · Emotional Mapping')
    em = report.get('emotional_mapping', {}) or {}
    visual('emotional_mapping', 'Visual 7 · Missing frequencies — Nakshatras per note.', 62 * mm)
    missing = em.get('missing_frequencies', {}) or {}
    if missing:
        add(Paragraph('Missing frequencies', styles['h2']))
        for note, data in missing.items():
            nk = ', '.join(data.get('nakshatras', []) or [])
            en = ', '.join(data.get('negative_emotions', []) or [])
            ep = ', '.join(data.get('positive_to_cultivate', []) or [])
            add(Paragraph(esc(note), styles['h3']))
            add(p(f"Nakshatras: {nk}"))
            add(p(f"Negative emotions: {en}"))
            add(p(f"Positive to cultivate: {ep}"))
    if em.get('emotional_summary'):
        add(Paragraph('<strong>Emotional summary</strong><br/>' + esc(em['emotional_summary']), styles['note']))

    # ---------- 08 Chakra Balance ----------
    break_and_heading('chakra', '08 · Chakra Balance')
    visual('chakra_radar', 'Visual 8 · Seven-axis chakra balance profile.', 76 * mm)
    visual('chakra_bars', 'Visual 9 · Chakra balance — score per chakra.', 62 * mm)
    chakra = report.get('chakra_balance', []) or []
    if chakra:
        add(Paragraph('Chakra scores', styles['h2']))
        add(make_table(styles, ['Chakra', 'Score', 'Status', 'Interpretation'],
                       [[c.get('chakra', ''), f"{float(c.get('score', 0)):.1f}", c.get('status', ''),
                         c.get('interpretation', '')] for c in chakra],
                       [0.20, 0.12, 0.16, 0.52], doc.width))

    # ---------- 09 Elements Balance ----------
    break_and_heading('elements', '09 · Elements Balance')
    visual('elements_bar', 'Visual 10 · Five-element balance — average scores.', 62 * mm)
    eb = report.get('elements_balance', {}) or {}
    elems = eb.get('elements', []) or []
    if elems:
        add(Paragraph('Element scores', styles['h2']))
        add(make_table(styles, ['Element', 'Score'],
                       [[e.get('element', ''), f"{float(e.get('score', 0)):.1f}"] for e in elems],
                       [0.5, 0.5], doc.width))
    if eb.get('interpretation'):
        add(Paragraph('<strong>Interpretation</strong><br/>' + esc(eb['interpretation']), styles['note']))

    # ---------- 10 Areas of Concern ----------
    break_and_heading('concerns', '10 · Areas of Concern')
    ac = report.get('areas_of_concern', {}) or {}
    visual('concern_gaps', 'Visual 11 · Current readings versus generated NORMAL targets.', 68 * mm)
    if ac.get('list'):
        add(Paragraph('Priority list', styles['h2']))
        for c in ac['list']:
            add(Paragraph(f"{esc(c.get('nakshatra', ''))} — {c.get('status', '')} · {float(c.get('score', 0)):.1f}%", styles['h2']))
            desc = c.get('description', '')
            if desc:
                add(p(desc))
            if c.get('interpretation'):
                add(Paragraph('<strong>Interpretation</strong><br/>' + esc(c['interpretation']), styles['note']))
            if c.get('impact'):
                add(p(f"Impact: {c['impact']}"))
            ch = c.get('chakra', '')
            el = c.get('element', '')
            de = c.get('deity', '')
            sym = c.get('symbol', '')
            if ch or el or de or sym:
                add(p(f"Chakra: {ch} · Element: {el} · Deity: {de} · Symbol: {sym}", 'small'))
    else:
        add(p('No concern-priority items were generated for this scan.'))
    if ac.get('combined_impact'):
        add(Paragraph('<strong>Combined impact</strong><br/>' + esc(ac['combined_impact']), styles['note']))

    # ---------- 11 Soundscape ----------
    break_and_heading('soundscape', '11 · Soundscape')
    sc = report.get('soundscape', {}) or {}
    visual('soundscape_load', 'Visual 12 · Remedy items per soundscape layer.', 60 * mm)
    layers = [
        ('layer1_frequency', 'Layer 1 · Frequency'),
        ('layer2_name_mantra', 'Layer 2 · Name mantra'),
        ('layer3_note_music', 'Layer 3 · Note music'),
        ('layer4_deity_mantra', 'Layer 4 · Deity mantra'),
        ('layer5_bija_mantra', 'Layer 5 · Bija mantra'),
    ]
    for key, label in layers:
        items = sc.get(key, []) or []
        if not items:
            continue
        add(Paragraph(label, styles['h2']))
        if key == 'layer3_note_music':
            add(make_table(styles, ['Note', 'Instruction'],
                           [[n.get('note', ''), n.get('instruction', '')] for n in items],
                           [0.30, 0.70], doc.width))
        else:
            add(make_table(styles, ['Nakshatra', 'Mantra / Track', 'Instruction'],
                           [[n.get('nakshatra', ''), n.get('mantra') or n.get('mp3', ''),
                             n.get('instruction', '')] for n in items],
                           [0.26, 0.40, 0.34], doc.width))
    extra = sc.get('additional', {}) or {}
    if extra:
        add(Paragraph('Additional practices', styles['h2']))
        add(make_table(styles, ['Category', 'Guidance'],
                       [[k.title(), v] for k, v in extra.items()],
                       [0.25, 0.75], doc.width))

    # ---------- 12 Activation Plan ----------
    break_and_heading('activation', '12 · Activation Plan')
    plan = report.get('activation_plan', {}) or {}
    for i, (month_key, month) in enumerate(plan.items(), 1):
        add(Paragraph(f"Month {i} · {esc(month.get('goal', ''))}", styles['h2']))
        focus = month.get('focus')
        if isinstance(focus, list):
            add(p('Focus Nakshatras: ' + ', '.join(str(x) for x in focus)))
        elif focus:
            add(p('Focus: ' + str(focus)))
        protocol = month.get('daily_protocol', {}) or {}
        if protocol:
            add(make_table(styles, ['Time', 'Protocol'],
                           [[k.title(), v] for k, v in protocol.items()],
                           [0.22, 0.78], doc.width))

    # ---------- 13 Transformation Roadmap ----------
    break_and_heading('roadmap', '13 · Transformation Roadmap')
    tr = report.get('transformation_roadmap', {}) or {}
    visual('transformation_path', 'Visual 13 · Seven-stage transformation path from awareness to integration.', 60 * mm)
    roadmap = tr.get('roadmap', []) or []
    if roadmap:
        add(Paragraph('Roadmap', styles['h2']))
        add(make_table(styles, ['Timeline', 'Expectation'],
                       [[r.get('timeline', ''), r.get('expectation', '')] for r in roadmap],
                       [0.24, 0.76], doc.width))
    si = tr.get('success_indicators', []) or []
    if si:
        add(Paragraph('Success indicators', styles['h2']))
        bullets(si)

    # ---------- 14 Conclusion ----------
    break_and_heading('conclusion', '14 · Conclusion')
    visual('target_trajectory', 'Visual 14 · Stated improvement targets, not measured future results.', 55 * mm)
    concl = report.get('conclusion', {}) or {}
    if concl.get('key_strengths'):
        add(Paragraph('Key strengths', styles['h2']))
        add(make_table(styles, ['Nakshatra', 'Explanation'],
                       [[s.get('nakshatra', ''), s.get('explanation', '')]
                        for s in concl['key_strengths']],
                       [0.32, 0.68], doc.width))
    if concl.get('growth_edge'):
        add(Paragraph('<strong>Growth edge</strong><br/>' + esc(concl['growth_edge']) +
                      (' — ' + esc(concl['growth_explanation']) if concl.get('growth_explanation') else ''),
                      styles['note']))
    if concl.get('immediate_actions'):
        add(Paragraph('Immediate actions', styles['h2']))
        bullets(concl['immediate_actions'], True)
    if concl.get('quote'):
        add(Paragraph(esc(concl['quote']), styles['quote']))

    # ---------- 15 Appendix ----------
    break_and_heading('appendix', '15 · Appendix')
    ap = report.get('appendix', {}) or {}
    add(Paragraph('Complete Nakshatra mapping', styles['h2']))
    add(make_table(styles, ['Nakshatra', 'Planet', 'Element', 'Chakra', 'Deity', 'Symbol'],
                   [[x.get('nakshatra', ''), x.get('planet', ''), x.get('element', ''),
                     x.get('chakra', ''), x.get('deity', ''), x.get('symbol', '')]
                    for x in ap.get('complete_mapping', []) or []],
                   [0.22, 0.14, 0.16, 0.18, 0.15, 0.15], doc.width))
    add(Paragraph('Glossary', styles['h2']))
    add(make_table(styles, ['Term', 'Definition'],
                   [[g.get('term', ''), g.get('definition', '')]
                    for g in ap.get('glossary', []) or []],
                   [0.24, 0.76], doc.width))
    # NOTE: calculation_method is deliberately excluded from this client edition.
    add(Spacer(1, 6 * mm))
    add(Paragraph('<strong>Nakshatra reflection disclaimer</strong><br/>' + esc(DISCLAIMER) +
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
    charts = make_nakshatra_charts(report, args.build_dir)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    render(report, charts, args.output)
    print(args.output)


if __name__ == '__main__':
    main()