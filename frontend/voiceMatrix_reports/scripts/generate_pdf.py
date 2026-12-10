#!/usr/bin/env python3
"""Generate a premium, static PDF from one validated VoiceMatrix report JSON.

Optional production tooling dependencies: matplotlib and Playwright for Python.
No customer data is sent to a remote service.
"""
import argparse
import base64
import html
import json
import mimetypes
import tempfile
from pathlib import Path

import matplotlib.pyplot as plt
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]


def data_uri(path):
    mime = mimetypes.guess_type(path)[0] or 'application/octet-stream'
    return f"data:{mime};base64,{base64.b64encode(Path(path).read_bytes()).decode()}"


def make_charts(report, directory):
    directory = Path(directory)
    colors = report['statusColors']
    plt.rcParams.update({'font.family': 'DejaVu Sans', 'font.size': 9, 'axes.edgecolor': '#bbbbbb'})

    nakshatras = list(reversed(report['nakshatras']))
    fig, ax = plt.subplots(figsize=(10, 6))
    fig.patch.set_facecolor('white'); ax.set_facecolor('white')
    values = [item['score'] for item in nakshatras]
    bars = ax.barh([item['name'] for item in nakshatras], values,
                   color=[colors[item['status']] for item in nakshatras], height=0.58)
    ax.set_xlim(0, 105); ax.set_xlabel('Score reproduced from the source report (%)')
    ax.grid(axis='x', alpha=.18); ax.set_axisbelow(True)
    ax.spines[['top', 'right', 'left']].set_visible(False)
    for bar, value in zip(bars, values):
        ax.text(value + 1.2, bar.get_y() + bar.get_height()/2, f'{value:g}%', va='center', fontsize=8)
    fig.tight_layout()
    nak_path = directory / 'nakshatras.png'; fig.savefig(nak_path, dpi=170, bbox_inches='tight'); plt.close(fig)

    categories = report['categories']
    fig, ax = plt.subplots(figsize=(10, 4.8))
    fig.patch.set_facecolor('white'); ax.set_facecolor('white')
    bars = ax.barh([item['name'] for item in categories], [item['score'] for item in categories],
                   color=[item['color'] for item in categories], height=.55)
    ax.invert_yaxis(); ax.set_xlim(0, 100); ax.set_xlabel('Combined category score (%)')
    ax.grid(axis='x', alpha=.18); ax.set_axisbelow(True); ax.spines[['top', 'right', 'left']].set_visible(False)
    for bar, item in zip(bars, categories):
        ax.text(item['score'] + 1.2, bar.get_y() + bar.get_height()/2, f"{item['score']:g}%", va='center')
    fig.tight_layout()
    cat_path = directory / 'categories.png'; fig.savefig(cat_path, dpi=170, bbox_inches='tight'); plt.close(fig)

    fig, ax = plt.subplots(figsize=(10, 5.2))
    fig.patch.set_facecolor('white')
    nonzero = [item for item in report['statuses'] if item['count']]
    wedges, _ = ax.pie([item['count'] for item in nonzero], startangle=90,
                       colors=[colors[item['key']] for item in nonzero],
                       wedgeprops={'width': .36, 'edgecolor': 'white', 'linewidth': 2})
    ax.text(0, .05, str(report['meta']['mapped']), ha='center', va='center', fontsize=28, color='#26332f')
    ax.text(0, -.18, 'mapped signals', ha='center', va='center', fontsize=9, color='#66716d')
    ax.legend(wedges, [f"{item['name']}: {item['count']}" for item in nonzero],
              loc='center left', bbox_to_anchor=(1.02, .5), frameon=False)
    ax.set(aspect='equal'); fig.tight_layout()
    status_path = directory / 'statuses.png'; fig.savefig(status_path, dpi=170, bbox_inches='tight'); plt.close(fig)

    careers = list(reversed(report['careers']))
    fig, ax = plt.subplots(figsize=(10, 5.5))
    fig.patch.set_facecolor('white'); ax.set_facecolor('white')
    bars = ax.barh([item['name'] for item in careers], [item['match'] for item in careers], color='#b28a32', height=.55)
    ax.set_xlim(0, 105); ax.set_xlabel('Report match score (%)'); ax.grid(axis='x', alpha=.18); ax.set_axisbelow(True)
    ax.spines[['top', 'right', 'left']].set_visible(False)
    for bar, item in zip(bars, careers):
        ax.text(item['match'] + 1, bar.get_y() + bar.get_height()/2, f"{item['match']:g}%", va='center')
    fig.tight_layout()
    career_path = directory / 'careers.png'; fig.savefig(career_path, dpi=170, bbox_inches='tight'); plt.close(fig)
    return {'nakshatras': data_uri(nak_path), 'categories': data_uri(cat_path),
            'statuses': data_uri(status_path), 'careers': data_uri(career_path)}


CSS = """
@page { size: A4; margin: 17mm 16mm 16mm; }
@page :first { margin: 0; }
* { box-sizing: border-box; }
body { margin: 0; color: #27332f; font-family: Manrope, Arial, sans-serif; font-size: 9.5pt; line-height: 1.5; }
.cover { width: 210mm; height: 297mm; margin: 0; position: relative; overflow: hidden; page-break-after: always; background: #09100e; color: #f3eedf; padding: 28mm 24mm; }
.cover:before, .cover:after { content: ''; position: absolute; border: 1px solid #806d38; width: 120mm; height: 120mm; border-radius: 50%; opacity: .35; }
.cover:before { right: -55mm; top: -38mm; } .cover:after { left: -75mm; bottom: -45mm; }
.brand { font-size: 12pt; letter-spacing: .08em; color: #e6bd58; }
.cover-kicker { margin-top: 48mm; font-size: 8pt; letter-spacing: .22em; color: #e6bd58; }
h1, h2, h3 { font-family: Playfair, Georgia, serif; font-weight: 400; }
.cover h1 { font-size: 36pt; line-height: 1.08; margin: 8mm 0; max-width: 145mm; }
.cover-subtitle { color: #b9b9ab; max-width: 120mm; font-size: 11pt; }
.cover-score { position: absolute; right: 24mm; top: 160mm; text-align: right; }
.cover-score strong { display: block; font: 400 48pt/1 Playfair, Georgia, serif; color: #e6bd58; }
.cover-score span { font-size: 7pt; letter-spacing: .16em; color: #b9b9ab; }
.cover-profile { position: absolute; left: 24mm; bottom: 47mm; border-left: 2px solid #e6bd58; padding-left: 6mm; }
.cover-profile strong { display: block; font: 400 20pt Playfair, Georgia, serif; }
.cover-profile p { margin: 2mm 0 0; color: #b9b9ab; }
.cover-note { position: absolute; left: 24mm; right: 24mm; bottom: 20mm; padding-top: 5mm; border-top: 1px solid #3c4641; color: #9ca69f; font-size: 7.5pt; }
.pdf-page { page-break-before: always; }
.section-number { color: #9a7527; font-size: 7pt; letter-spacing: .16em; text-transform: uppercase; }
h2 { font-size: 24pt; line-height: 1.15; margin: 3mm 0 3mm; color: #1d2a26; }
.intro { margin: 0 0 6mm; color: #626d68; max-width: 160mm; }
figure { margin: 4mm 0; max-width: 100%; page-break-inside: avoid; }
figure img { display: block; width: 100%; max-width: 100%; max-height: 112mm; object-fit: contain; }
figcaption { margin-top: 2mm; font-size: 7pt; color: #6d7672; }
table { width: 100%; max-width: 100%; border-collapse: collapse; margin: 4mm 0; font-size: 8pt; }
thead { display: table-header-group; }
th { text-align: left; color: #59645f; font-weight: 500; border-top: 1.5px solid #8e6d27; border-bottom: 1px solid #aab0ad; padding: 2.2mm 1.5mm; }
td { border-bottom: 1px solid #d8dcd9; padding: 2mm 1.5mm; vertical-align: top; }
tr { page-break-inside: avoid; }
td:last-child, th:last-child { text-align: right; }
.small { font-size: 7.5pt; color: #65706b; }
.note { border-left: 2px solid #a77f29; padding: 2mm 0 2mm 4mm; margin: 4mm 0; page-break-inside: avoid; }
.note strong { color: #765917; }
.two-col { display: grid; grid-template-columns: 1fr 1fr; gap: 7mm; }
.insight { border-top: 1px solid #b7bdbc; padding: 3mm 0; page-break-inside: avoid; }
.insight strong { font-family: Playfair, Georgia, serif; font-size: 12pt; color: #765917; }
.insight p { margin: 1mm 0; }
.issue { margin: 0 0 4mm; padding-top: 3mm; border-top: 1px solid #c3c9c5; page-break-inside: avoid; }
.issue h3 { font-size: 12pt; margin: 0 0 2mm; color: #765917; }
.issue p { margin: 1mm 0; font-size: 8pt; }
.footer-note { margin-top: 7mm; padding-top: 3mm; border-top: 1px solid #b7bdbc; font-size: 7pt; color: #65706b; }
.compact-table { font-size: 7pt; }
.compact-table td { padding: 1.35mm 1.2mm; }
.compact-table th { padding: 1.6mm 1.2mm; }
img, table, figure { max-width: 100%; }
"""


def make_common_charts(report, directory):
    """Chart common-contract values without presenting visual scaling as source data."""
    directory = Path(directory)
    colors = report['statusColors']
    plt.rcParams.update({'font.family': 'DejaVu Sans', 'font.size': 9, 'axes.edgecolor': '#bbbbbb'})
    charts = {}

    signals = list(reversed(report['signals']))
    fig, ax = plt.subplots(figsize=(10, max(3.2, len(signals) * .43)))
    fig.patch.set_facecolor('white'); ax.set_facecolor('white')
    values = [item['score'] for item in signals]
    bars = ax.barh([item['name'] for item in signals], values,
                   color=[colors[item['status']] for item in signals], height=.58)
    ax.set_xlim(0, 112); ax.set_xlabel('Visualization scale (0–100); labels retain source values')
    ax.grid(axis='x', alpha=.18); ax.set_axisbelow(True)
    ax.spines[['top', 'right', 'left']].set_visible(False)
    for bar, item in zip(bars, signals):
        ax.text(item['score'] + 1.2, bar.get_y() + bar.get_height()/2, item['displayValue'], va='center', fontsize=8)
    fig.tight_layout()
    path = directory / 'common-signals.png'; fig.savefig(path, dpi=170, bbox_inches='tight'); plt.close(fig)
    charts['signals'] = data_uri(path)

    if report['groups']:
        groups = report['groups']
        fig, ax = plt.subplots(figsize=(10, max(3.2, len(groups) * .65)))
        fig.patch.set_facecolor('white'); ax.set_facecolor('white')
        bars = ax.barh([item['name'] for item in groups], [item['score'] for item in groups],
                       color=[item['color'] for item in groups], height=.55)
        ax.invert_yaxis(); ax.set_xlim(0, 112); ax.set_xlabel('Visualization scale (0–100); labels retain source values')
        ax.grid(axis='x', alpha=.18); ax.set_axisbelow(True); ax.spines[['top', 'right', 'left']].set_visible(False)
        for bar, item in zip(bars, groups):
            ax.text(item['score'] + 1.2, bar.get_y() + bar.get_height()/2, item['displayValue'], va='center')
        fig.tight_layout()
        path = directory / 'common-groups.png'; fig.savefig(path, dpi=170, bbox_inches='tight'); plt.close(fig)
        charts['groups'] = data_uri(path)

    nonzero = [item for item in report['statuses'] if item['count']]
    fig, ax = plt.subplots(figsize=(10, 5.2)); fig.patch.set_facecolor('white')
    wedges, _ = ax.pie([item['count'] for item in nonzero], startangle=90,
                       colors=[colors[item['key']] for item in nonzero],
                       wedgeprops={'width': .36, 'edgecolor': 'white', 'linewidth': 2})
    ax.text(0, .05, str(report['meta']['mapped']), ha='center', va='center', fontsize=28, color='#26332f')
    ax.text(0, -.18, 'mapped signals', ha='center', va='center', fontsize=9, color='#66716d')
    ax.legend(wedges, [f"{item['name']}: {item['count']}" for item in nonzero],
              loc='center left', bbox_to_anchor=(1.02, .5), frameon=False)
    ax.set(aspect='equal'); fig.tight_layout()
    path = directory / 'common-statuses.png'; fig.savefig(path, dpi=170, bbox_inches='tight'); plt.close(fig)
    charts['statuses'] = data_uri(path)

    if report['rankings']:
        rankings = list(reversed(report['rankings']))
        fig, ax = plt.subplots(figsize=(10, max(3.2, len(rankings) * .65)))
        fig.patch.set_facecolor('white'); ax.set_facecolor('white')
        bars = ax.barh([item['name'] for item in rankings], [item['score'] for item in rankings], color='#b28a32', height=.55)
        ax.set_xlim(0, 112); ax.set_xlabel('Source ranking score (%)'); ax.grid(axis='x', alpha=.18); ax.set_axisbelow(True)
        ax.spines[['top', 'right', 'left']].set_visible(False)
        for bar, item in zip(bars, rankings):
            ax.text(item['score'] + 1, bar.get_y() + bar.get_height()/2, item['displayValue'], va='center')
        fig.tight_layout()
        path = directory / 'common-rankings.png'; fig.savefig(path, dpi=170, bbox_inches='tight'); plt.close(fig)
        charts['rankings'] = data_uri(path)
    return charts


def generate_common(report, output_path, browser_executable=None):
    from report_core import validate_common_report
    validate_common_report(report)
    e = lambda value: html.escape(str(value))
    meta, profile, presentation = report['meta'], report['profile'], report['presentation']
    with tempfile.TemporaryDirectory(prefix='voicematrix-common-pdf-') as temp:
        charts = make_common_charts(report, temp)
        font_dir = ROOT / 'public' / 'fonts'
        fonts = f"""
        @font-face {{ font-family: Playfair; src: url('{data_uri(font_dir / 'playfair-display.woff2')}') format('woff2'); }}
        @font-face {{ font-family: Manrope; src: url('{data_uri(font_dir / 'manrope.woff2')}') format('woff2'); }}
        """
        overall = 'N/A' if meta['overall'] is None else f"{meta['overall']:g}%"
        signal_rows = ''.join(
            f"<tr><td><strong>{e(row['name'])}</strong><br><span class='small'>{e(row['archetype'])}</span></td>"
            f"<td>{e(row['categoryLabel'])}</td><td>{e(row['planet'])}</td><td>{e(row['status'])}</td>"
            f"<td>{e(row['displayValue'])}</td><td>{row['score']:g}%</td></tr>" for row in report['signals'])
        group_rows = ''.join(
            f"<tr><td>{e(row['name'])}</td><td>{e(row['interpretation'])}</td><td>{e(row['displayValue'])}</td><td>{row['score']:g}%</td></tr>"
            for row in report['groups'])
        ranking_rows = ''.join(
            f"<tr><td>{index}</td><td><strong>{e(row['name'])}</strong><br><span class='small'>{e(row['field'])}</span></td><td>{e(row['displayValue'])}</td></tr>"
            for index, row in enumerate(report['rankings'], 1))
        timeline_rows = ''.join(
            f"<tr><td>{e(row['range'])}</td><td><strong>{e(row['title'])}</strong> — {e(row['expectation'])}</td><td>{e(row['milestone'])}</td></tr>"
            for row in report['timeline'])
        def insights(rows):
            return ''.join(f"<div class='insight'><strong>{e(row['name'])} · {e(row['displayValue'])}</strong><p>{e(row['text'])}</p><span class='small'>{e(row['source'])}</span></div>" for row in rows)
        issues = ''.join(
            f"<div class='issue'><h3>{index}. {e(row['item'])}</h3><p><strong>Original value:</strong> {e(row['original'])}</p>"
            f"<p><strong>Actual source:</strong> {e(row['source'])}</p><p><strong>Conflict:</strong> {e(row['conflict'])}</p>"
            f"<p><strong>Required clarification:</strong> {e(row['clarification'])}</p></div>"
            for index, row in enumerate(report['integrityIssues'], 1))
        disclosures = ''.join(f"<div class='note'>{e(text)}</div>" for text in dict.fromkeys(report['disclosures']))
        sections = []
        sections.append(f"""<section class='pdf-page'><span class='section-number'>01 · {e(presentation['signalPlural'])}</span>
        <h2>{e(presentation['frequencyTitle'])} {e(presentation['frequencyAccent'])}</h2><p class='intro'>{e(presentation['frequencyIntro'])}</p>
        <figure><img style='max-height:82mm' src='{charts['signals']}' alt='Signal visualization chart'><figcaption>Figure 1 · Source values are printed beside a visualization-only 0–100 scale.</figcaption></figure>
        <table class='compact-table'><thead><tr><th>{e(presentation['signalColumn'])}</th><th>{e(presentation['groupColumn'])}</th><th>Reference</th><th>Status</th><th>Source value</th><th>Visual bar</th></tr></thead><tbody>{signal_rows}</tbody></table></section>""")
        group_figure = f"<figure><img style='max-height:82mm' src='{charts['groups']}' alt='Group visualization chart'><figcaption>Figure 2 · Source group values; bar lengths use the visualization scale.</figcaption></figure>" if report['groups'] else ''
        group_table = f"<table><thead><tr><th>{e(presentation['groupColumn'])}</th><th>Source interpretation</th><th>Source value</th><th>Visual bar</th></tr></thead><tbody>{group_rows}</tbody></table>" if report['groups'] else ''
        sections.append(f"""<section class='pdf-page'><span class='section-number'>02 · Distribution</span><h2>Groups and source statuses.</h2>
        <div class='two-col'>{group_figure}<figure><img style='max-height:82mm' src='{charts['statuses']}' alt='Status distribution'><figcaption>Status counts are preserved from the supplied generator output.</figcaption></figure></div>{group_table}
        <div class='note'><strong>Source versus visualization.</strong> Raw hits, qualitative displays and source scores are not converted into new scientific measurements. The visual bar column exists only for consistent geometry.</div></section>""")
        section_number = 3
        if report['rankings']:
            sections.append(f"""<section class='pdf-page'><span class='section-number'>{section_number:02d} · {e(presentation['rankingEyebrow'])}</span><h2>{e(presentation['rankingTitle'])} {e(presentation['rankingAccent'])}</h2>
            <p class='intro'>{e(presentation['rankingIntro'])}</p><figure><img src='{charts['rankings']}' alt='Source rankings'><figcaption>Rankings reproduced from the supplied output.</figcaption></figure>
            <table><thead><tr><th>Rank</th><th>Name / field</th><th>Source value</th></tr></thead><tbody>{ranking_rows}</tbody></table><div class='note'>{e(presentation['rankingNote'])}</div></section>""")
            section_number += 1
        if report['strengths'] or report['opportunities'] or report['timeline']:
            strength_block = f"<div><h3>{e(presentation['strengthTitle'])}</h3>{insights(report['strengths'])}</div>" if report['strengths'] else ''
            opportunity_block = f"<div><h3>{e(presentation['opportunityTitle'])}</h3>{insights(report['opportunities'])}</div>" if report['opportunities'] else ''
            timeline_block = f"<h3>{e(presentation['timelineEyebrow'])}</h3><p class='intro'>{e(presentation['timelineIntro'])}</p><table><thead><tr><th>Timeline</th><th>What to expect</th><th>{e(presentation['milestoneLabel'])}</th></tr></thead><tbody>{timeline_rows}</tbody></table>" if report['timeline'] else ''
            sections.append(f"""<section class='pdf-page'><span class='section-number'>{section_number:02d} · Interpretation</span><h2>Source interpretation and reflection.</h2>
            <div class='two-col'>{strength_block}{opportunity_block}</div>{timeline_block}</section>""")
            section_number += 1
        issue_content = issues or '<p>No integrity issues were supplied to the adapter. This is not a claim that the source has been independently audited.</p>'
        sections.append(f"""<section class='pdf-page'><span class='section-number'>{section_number:02d} · Data integrity</span><h2>Source and disclosures remain visible.</h2>
        <p class='intro'>Source: {e(meta['source'])}. The adapter does not silently reconcile discrepancies or replace generator values.</p>{issue_content}{disclosures}
        <div class='note'><strong>Report access.</strong> Static report IDs provide routing, not authentication. Confidential production reports require authenticated, ownership-checked delivery.</div>
        <p class='footer-note'>VoiceMatrix AI · {e(profile['reportId'])} · Generated locally from the common report JSON. No external AI or data service is called by this exporter.</p></section>""")
        document = f"""<!doctype html><html lang='en'><head><meta charset='utf-8'><title>{e(meta['title'])} — {e(profile['reportId'])}</title><style>{fonts}{CSS}</style></head><body>
        <section class='cover'><div class='brand'>VOICEMATRIX AI · NAKSHATRA MITRA</div><div class='cover-kicker'>{e(presentation['eyebrow'])} · STATIC REPORT</div>
        <h1>{e(meta['title'])}</h1><p class='cover-subtitle'>{e(presentation['heroIntro'])}</p><div class='cover-score'><strong>{e(overall)}</strong><span>{e(presentation['overallLabel'])} · {e(meta['overallBasis'])}</span></div>
        <div class='cover-profile'><strong>{e(profile['name'])}</strong><p>{e(profile['ageGender'])}</p><p>Report ID · {e(profile['reportId'])}</p><p>Scan date · {e(meta['scanDate'])}</p></div>
        <div class='cover-note'>{e(meta['disclaimer'])}</div></section>{''.join(sections)}</body></html>"""
        html_path = Path(temp) / 'report.html'; html_path.write_text(document)
        Path(output_path).parent.mkdir(parents=True, exist_ok=True)
        with sync_playwright() as p:
            options = {'headless': True, 'args': ['--no-sandbox']}
            if browser_executable: options['executable_path'] = browser_executable
            browser = p.chromium.launch(**options)
            page = browser.new_page(); page.goto(html_path.as_uri(), wait_until='load')
            page.pdf(path=str(output_path), print_background=True, prefer_css_page_size=True, display_header_footer=False)
            browser.close()
    return Path(output_path)


def generate(report_path, output_path, browser_executable=None):
    report = json.loads(Path(report_path).read_text())
    if report.get('schemaVersion') == 2:
        return generate_common(report, output_path, browser_executable)
    assert len(report['nakshatras']) == 12 and len(report['categories']) == 5
    assert len(report['statuses']) == 5 and len(report['careers']) == 7 and len(report['timeline']) == 7
    e = lambda value: html.escape(str(value))
    meta, profile = report['meta'], report['profile']
    with tempfile.TemporaryDirectory(prefix='voicematrix-pdf-') as temp:
        charts = make_charts(report, temp)
        font_dir = ROOT / 'public' / 'fonts'
        fonts = f"""
        @font-face {{ font-family: Playfair; src: url('{data_uri(font_dir / 'playfair-display.woff2')}') format('woff2'); }}
        @font-face {{ font-family: Manrope; src: url('{data_uri(font_dir / 'manrope.woff2')}') format('woff2'); }}
        """
        nak_rows = ''.join(f"<tr><td><strong>{e(n['name'])}</strong><br><span class='small'>{e(n['archetype'])}</span></td><td>{e(n['category'])}</td><td>{e(n['planet'])}</td><td>{e(n['status'])}</td><td>{n['score']:g}%</td></tr>" for n in report['nakshatras'])
        cat_rows = ''.join(f"<tr><td>{e(c['name'])}</td><td>{e(c['interpretation'])}</td><td>{c['score']:g}%</td></tr>" for c in report['categories'])
        career_rows = ''.join(f"<tr><td>{i}</td><td><strong>{e(c['name'])}</strong><br><span class='small'>{e(c['field'])}</span></td><td>{c['match']:g}%</td></tr>" for i, c in enumerate(report['careers'], 1))
        timeline_rows = ''.join(f"<tr><td>{e(p['range'])}</td><td><strong>{e(p['title'])}</strong> — {e(p['expectation'])}</td><td>{e(p['milestone'])}</td></tr>" for p in report['timeline'])
        strengths = ''.join(f"<div class='insight'><strong>{e(i['name'])} · {i['score']:g}%</strong><p>{e(i['text'])}</p><span class='small'>{e(i['source'])}</span></div>" for i in report['strengths'])
        opportunities = ''.join(f"<div class='insight'><strong>{e(i['name'])} · {i['score']:g}%</strong><p>{e(i['text'])}</p><span class='small'>{e(i['source'])}</span></div>" for i in report['opportunities'])
        issues = ''.join(f"<div class='issue'><h3>{idx}. {e(i['item'])}</h3><p><strong>Original value:</strong> {e(i['original'])}</p><p><strong>Actual source:</strong> {e(i['source'])}</p><p><strong>Conflict:</strong> {e(i['conflict'])}</p><p><strong>Required clarification:</strong> {e(i['clarification'])}</p></div>" for idx, i in enumerate(report['integrityIssues'], 1))

        document = f"""<!doctype html><html lang='en'><head><meta charset='utf-8'><title>{e(meta['title'])} — {e(profile['reportId'])}</title><style>{fonts}{CSS}</style></head><body>
        <section class='cover'><div class='brand'>VOICEMATRIX AI · NAKSHATRA MITRA</div><div class='cover-kicker'>PERSONAL CAREER INTELLIGENCE · STATIC REPORT</div><h1>{e(meta['title'])}</h1><p class='cover-subtitle'>A premium visual review of twelve Nakshatra frequencies, five professional categories and seven career recommendations.</p><div class='cover-score'><strong>{meta['overall']:g}%</strong><span>OVERALL SCORE · AS PRINTED</span></div><div class='cover-profile'><strong>{e(profile['name'])}</strong><p>{e(profile['ageGender'])}</p><p>Report ID · {e(profile['reportId'])}</p><p>Scan date · {e(meta['scanDate'])}</p></div><div class='cover-note'>Source: {e(meta['source'])}. Astrological interpretations and numerical report outputs are presented for reflection; they are not scientifically validated aptitude measurements or guarantees of career or financial outcomes.</div></section>

        <section class='pdf-page'><span class='section-number'>01 · Nakshatra profile</span><h2>Twelve signals, one professional pattern.</h2><p class='intro'>Every score below is reproduced from physical PDF page 6, Section 4.2. Status colors are presentation aids; no source values have been recalculated or corrected.</p><figure><img style='max-height:78mm' src='{charts['nakshatras']}' alt='Nakshatra score bar chart'><figcaption>Figure 1 · Twelve Nakshatra scores from the source report.</figcaption></figure><table class='compact-table'><thead><tr><th>Nakshatra / archetype</th><th>Category</th><th>Planet</th><th>Status</th><th>Score</th></tr></thead><tbody>{nak_rows}</tbody></table></section>

        <section class='pdf-page'><span class='section-number'>02 · Distribution</span><h2>Category activation and status groups.</h2><p class='intro'>Category values come from Section 5 and the baseline on physical page 19. The status counts come from Section 4.1. Uttara Ashadha remains an explanatory reference, not a thirteenth bar.</p><div class='two-col'><figure><img style='max-height:82mm' src='{charts['categories']}' alt='Career category scores'><figcaption>Figure 2 · Five career category scores.</figcaption></figure><figure><img style='max-height:82mm' src='{charts['statuses']}' alt='Nakshatra status distribution'><figcaption>Figure 3 · Five status groups; Inactive has zero records.</figcaption></figure></div><table><thead><tr><th>Category</th><th>Source interpretation</th><th>Score</th></tr></thead><tbody>{cat_rows}</tbody></table><div class='note'><strong>Calculated scores.</strong> These percentages are reproduced report outputs. They must not be represented as scientifically validated career aptitude measurements.</div></section>

        <section class='pdf-page'><span class='section-number'>03 · Career recommendations</span><h2>Seven paths for exploration.</h2><p class='intro'>The ranking is reproduced from physical PDF page 15, Section 9, primary recommendation: Technology &amp; Innovation. The percentages are source match scores, not probabilities of success.</p><figure><img src='{charts['careers']}' alt='Seven career match rankings'><figcaption>Figure 4 · Career match ranking from the source report.</figcaption></figure><table><thead><tr><th>Rank</th><th>Career / field</th><th>Match</th></tr></thead><tbody>{career_rows}</tbody></table><div class='note'><strong>Career recommendations.</strong> These are interpretive suggestions for exploration, not guarantees of employment, career success, income or financial outcomes.</div></section>

        <section class='pdf-page'><span class='section-number'>04 · Interpretation and reflection</span><h2>Strengths, opportunities and a 90-day plan.</h2><div class='two-col'><div><h3>Strengths · Section 7</h3>{strengths}</div><div><h3>Opportunities · Section 6</h3>{opportunities}</div></div><h3>Suggested timeline · Section 14</h3><table><thead><tr><th>Timeline</th><th>What to expect</th><th>Career milestone</th></tr></thead><tbody>{timeline_rows}</tbody></table><div class='note'><strong>Suggested timeline.</strong> This is a reflective plan reproduced from physical PDF page 19. It is not a prediction that opportunities or milestones will occur on schedule.</div></section>

        <section class='pdf-page'><span class='section-number'>05 · Data integrity</span><h2>Source discrepancies remain visible.</h2><p class='intro'>The original report is the source of truth. No conflict below has been silently reconciled. Physical PDF page numbers are one-based.</p>{issues}<div class='two-col'><div class='note'><strong>Astrological interpretation</strong><br>Archetypes, statuses and reflective prompts belong to the source report’s interpretive framework.</div><div class='note'><strong>Report access</strong><br>Static report IDs provide routing, not authentication. Confidential production reports require authenticated, ownership-checked delivery.</div></div><p class='footer-note'>VoiceMatrix AI · {e(profile['reportId'])} · Generated from the same per-customer JSON used by the interactive report. No external AI or data service is called by this exporter.</p></section>
        </body></html>"""
        html_path = Path(temp) / 'report.html'
        html_path.write_text(document)
        Path(output_path).parent.mkdir(parents=True, exist_ok=True)
        with sync_playwright() as p:
            options = {'headless': True, 'args': ['--no-sandbox']}
            if browser_executable:
                options['executable_path'] = browser_executable
            browser = p.chromium.launch(**options)
            page = browser.new_page()
            page.goto(html_path.as_uri(), wait_until='load')
            page.pdf(path=str(output_path), print_background=True, prefer_css_page_size=True, display_header_footer=False)
            browser.close()
    return Path(output_path)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--report', type=Path, help='Path to the customer report JSON')
    parser.add_argument('--output', type=Path, help='Destination PDF')
    parser.add_argument('--browser', help='Optional Chromium executable path')
    args = parser.parse_args()
    default_id = 'NS260307130540704B'
    source = args.report or ROOT / 'public' / 'reports' / f'{default_id}.json'
    report_id = json.loads(source.read_text())['profile']['reportId']
    destination = args.output or ROOT / 'public' / 'reports' / f'{report_id}.pdf'
    result = generate(source, destination, args.browser)
    print(result)
