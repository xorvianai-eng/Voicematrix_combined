"""Render a complete, print-safe VoiceMatrix report from full_planet JSON output."""
from __future__ import annotations

import argparse
import html
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from mpl_toolkits.mplot3d import Axes3D  # noqa: F401

BG = "#080d17"
PANEL = "#0c1220"
GOLD = "#fbbf24"
CYAN = "#22d3ee"
MINT = "#34d399"
CORAL = "#f87171"
MUTED = "#94a3b8"


def esc(value: object) -> str:
    return html.escape(str(value), quote=True)


def chart_style(ax):
    ax.set_facecolor(BG)
    ax.tick_params(colors=MUTED, labelsize=9)
    for spine in ax.spines.values():
        spine.set_color("#334155")
    ax.grid(color="#1e293b", linewidth=0.7, alpha=0.75)


def make_charts(report: dict, folder: Path) -> dict[str, Path]:
    folder.mkdir(parents=True, exist_ok=True)
    points = report["strength_summary"]["energy_distribution"]
    names = [p["planet"] for p in points]
    scores = [p["score"] for p in points]
    paths: dict[str, Path] = {}

    overall = report["executive_summary"]["overall_score"]
    summary = report["executive_summary"]["planetary_health_summary"]
    fig = plt.figure(figsize=(10, 5.2), facecolor=BG)
    left = fig.add_axes([0.04, 0.08, 0.43, 0.82])
    left.set_facecolor(BG)
    left.pie([overall, 100 - overall], startangle=90, counterclock=False,
             colors=[GOLD, "#1e293b"], wedgeprops={"width": 0.19, "edgecolor": BG})
    left.text(0, 0.08, f"{overall:.1f}", ha="center", va="center", color=GOLD,
              fontsize=44, fontweight="bold")
    left.text(0, -0.25, "OVERALL / 100", ha="center", color=MUTED, fontsize=10)
    left.set_title("Composite frequency score", color="#f8fafc", fontsize=15, pad=18)
    right = fig.add_axes([0.56, 0.15, 0.38, 0.67])
    chart_style(right)
    labels = ["Exalted", "Normal", "Afflicted", "Weak", "Depleted"]
    values = [summary[x.lower()] for x in labels]
    colors = [GOLD, MINT, "#fb923c", CORAL, MUTED]
    bars = right.barh(labels, values, color=colors, height=0.52)
    right.invert_yaxis()
    right.set_xlim(0, 9)
    right.set_xlabel("Number of planets", color=MUTED, fontsize=9)
    right.set_title("Status distribution", color="#f8fafc", fontsize=15, pad=18)
    right.grid(axis="y", visible=False)
    for bar, value in zip(bars, values):
        right.text(value + 0.15, bar.get_y() + bar.get_height() / 2, str(value), va="center", color="#f8fafc")
    fig.savefig(folder / "overall.png", dpi=180, facecolor=BG, bbox_inches="tight")
    plt.close(fig)
    paths["overall"] = folder / "overall.png"

    fig, ax = plt.subplots(figsize=(10, 5.2), facecolor=BG)
    chart_style(ax)
    x = np.arange(len(names))
    ax.fill_between(x, scores, color=GOLD, alpha=0.16)
    ax.plot(x, scores, color=GOLD, linewidth=2.5, marker="o", markersize=5)
    ax.set_xticks(x, names)
    ax.set_ylim(0, 105)
    ax.set_yticks([0, 25, 50, 75, 100])
    ax.set_ylabel("Relative strength (%)", color=MUTED)
    ax.set_title("Planetary signal distribution", color="#f8fafc", fontsize=15, pad=16)
    fig.savefig(folder / "distribution.png", dpi=180, facecolor=BG, bbox_inches="tight")
    plt.close(fig)
    paths["distribution"] = folder / "distribution.png"

    fig = plt.figure(figsize=(10, 6.1), facecolor=BG)
    ax = fig.add_subplot(111, projection="3d")
    ax.set_facecolor(BG)
    xpos = np.arange(len(names))
    ypos = np.zeros(len(names))
    zpos = np.zeros(len(names))
    dx = np.full(len(names), 0.56)
    dy = np.full(len(names), 0.56)
    dz = np.array(scores)
    colors = [GOLD if s >= 85 else MINT if s >= 70 else "#fb923c" if s >= 50 else CORAL if s > 0 else MUTED for s in scores]
    ax.bar3d(xpos, ypos, zpos, dx, dy, dz, color=colors, shade=True, alpha=0.94)
    ax.set_xticks(xpos + 0.28, names, fontsize=8)
    ax.set_yticks([])
    ax.set_zlim(0, 100)
    ax.set_zlabel("Strength (%)", color=MUTED, fontsize=9)
    ax.tick_params(colors=MUTED, labelsize=8)
    ax.view_init(elev=24, azim=-58)
    ax.set_title("Three-dimensional planetary strength field", color="#f8fafc", fontsize=15, pad=18)
    for pane in (ax.xaxis.pane, ax.yaxis.pane, ax.zaxis.pane):
        pane.fill = False
        pane.set_edgecolor("#334155")
    ax.grid(color="#334155", alpha=0.5)
    fig.savefig(folder / "spectrum-3d.png", dpi=180, facecolor=BG, bbox_inches="tight")
    plt.close(fig)
    paths["spectrum"] = folder / "spectrum-3d.png"

    systems = report["health_mapping"]["body_systems"]
    labels = [s["system"] for s in systems]
    values = [s["score"] for s in systems]
    fig, ax = plt.subplots(figsize=(10, 6.5), facecolor=BG)
    chart_style(ax)
    y = np.arange(len(labels))
    bars = ax.barh(y, values, color=CYAN, height=0.56)
    ax.set_yticks(y, labels)
    ax.invert_yaxis()
    ax.set_xlim(0, 100)
    ax.set_xticks([0, 25, 50, 75, 100])
    ax.set_xlabel("Relative mapping (%)", color=MUTED)
    ax.set_title("Body-system mapping — bounded averages", color="#f8fafc", fontsize=15, pad=16)
    ax.grid(axis="y", visible=False)
    for bar, value in zip(bars, values):
        ax.text(min(value + 1.2, 94), bar.get_y() + bar.get_height() / 2, f"{value:.1f}%", va="center", color="#f8fafc", fontsize=8)
    fig.savefig(folder / "body-systems.png", dpi=180, facecolor=BG, bbox_inches="tight")
    plt.close(fig)
    paths["systems"] = folder / "body-systems.png"
    return paths


def table(headers: list[str], rows: list[list[str]]) -> str:
    head = "".join(f"<th>{esc(h)}</th>" for h in headers)
    body = "".join("<tr>" + "".join(f"<td>{cell}</td>" for cell in row) + "</tr>" for row in rows)
    return f"<table><thead><tr>{head}</tr></thead><tbody>{body}</tbody></table>"


def status(status_value: str) -> str:
    return f'<span class="status {esc(status_value.lower())}">{esc(status_value)}</span>'


def render_html(report: dict, charts: dict[str, Path], output: Path) -> None:
    cover = report["cover"]
    summary = report["executive_summary"]
    parts: list[str] = []
    add = parts.append
    add(f'''<!doctype html><html lang="en"><head><meta charset="utf-8"><title>VoiceMatrix — {esc(cover['report_id'])}</title>
<style>
@page {{ size:A4; margin:18mm 16mm 19mm; @top-left {{ content:"VOICEMATRIX · PLANETARY FREQUENCY ANALYSIS"; font:7pt Arial; color:#6b7280; letter-spacing:1px; }} @bottom-right {{ content:counter(page); font:8pt Arial; color:#6b7280; }} }}
@page cover {{ margin:0; @top-left {{ content:none; }} @bottom-right {{ content:none; }} }}
@page front {{ @top-left {{ content:none; }} }}
* {{ box-sizing:border-box; }}
body {{ margin:0; color:#273244; font:9.5pt/1.5 Georgia,serif; text-align:justify; text-align-last:left; orphans:2; widows:2; }}
.cover {{ page:cover; width:210mm; height:297mm; margin:0; position:relative; overflow:hidden; page-break-after:always; color:#f4f5f7; background:radial-gradient(circle at 82% 12%,#3b2d0d 0,transparent 32%),linear-gradient(145deg,#080d17,#0c1422 68%,#111a2b); }}
.cover:before {{ content:""; position:absolute; width:130mm; height:130mm; border:0.35mm solid #7b5e19; border-radius:50%; right:-42mm; top:-36mm; box-shadow:0 0 0 9mm #111a2b,0 0 0 9.3mm #3f391f; }}
.cover:after {{ content:""; position:absolute; left:20mm; right:20mm; bottom:20mm; height:42mm; border-top:0.3mm solid #334155; background:repeating-linear-gradient(90deg,transparent 0,transparent 8mm,#1e293b 8.2mm,#1e293b 8.4mm); opacity:.7; }}
.cover-content {{ position:absolute; left:22mm; right:22mm; top:48mm; z-index:1; }}
.brand {{ font:700 12pt Arial,sans-serif; letter-spacing:2px; color:#fbbf24; }}
.cover h1 {{ margin:40mm 0 5mm; max-width:145mm; font:500 29pt/1.12 Arial,sans-serif; letter-spacing:-1.1px; text-transform:uppercase; }}
.cover h1 span {{ display:block; color:#fbbf24; font-weight:300; }}
.cover .subtitle {{ font:11pt/1.5 Arial,sans-serif; color:#cbd5e1; }}
.cover-meta {{ position:absolute; left:22mm; bottom:28mm; z-index:2; display:grid; grid-template-columns:35mm 65mm; gap:2mm 4mm; font:8pt Arial,sans-serif; }}
.cover-meta dt {{ color:#94a3b8; text-transform:uppercase; letter-spacing:1px; }} .cover-meta dd {{ margin:0; color:#f8fafc; }}
.front {{ page:front; page-break-after:always; }}
h2 {{ margin:0 0 6mm; padding-bottom:3mm; border-bottom:0.5mm solid #273244; font:700 17pt/1.25 Arial,sans-serif; color:#172033; text-align:left; }}
h3 {{ margin:6mm 0 2.5mm; font:700 11pt Arial,sans-serif; color:#172033; text-align:left; page-break-after:avoid; }}
h4 {{ margin:4mm 0 1.5mm; font:700 9.5pt Arial,sans-serif; color:#4c596c; text-align:left; page-break-after:avoid; }}
p {{ margin:0 0 3mm; }} ul,ol {{ margin:1mm 0 3mm 5mm; padding-left:4mm; }}
.toc {{ list-style:none; margin:10mm 0 0; padding:0; }} .toc li {{ border-bottom:0.2mm dotted #9ca3af; font:10pt/2.2 Arial,sans-serif; text-align:left; }}
.toc a {{ color:#273244; text-decoration:none; }} .toc a::after {{ content:target-counter(attr(href url),page); float:right; }}
.section {{ padding-top:3mm; page-break-before:always; }}
table {{ width:100%; max-width:100%; border-collapse:collapse; margin:3mm 0 5mm; border-top:0.5mm solid #273244; border-bottom:0.5mm solid #273244; font:8pt/1.45 Arial,sans-serif; text-align:left; }}
thead {{ display:table-header-group; }} th {{ padding:2.2mm 1.8mm; border-bottom:0.35mm solid #273244; font-size:7pt; text-transform:uppercase; letter-spacing:.4px; }}
td {{ padding:2.1mm 1.8mm; border-bottom:0.2mm solid #d7dce3; vertical-align:top; overflow-wrap:anywhere; }} tr {{ page-break-inside:avoid; }}
td:first-child {{ font-weight:700; color:#172033; }}
figure {{ max-width:100%; margin:4mm 0 6mm; page-break-inside:avoid; text-align:center; }} figure img {{ display:block; max-width:100%; max-height:115mm; height:auto; margin:0 auto; }}
figcaption {{ margin-top:2mm; font:7.5pt Arial,sans-serif; color:#64748b; text-align:left; }}
.kpis {{ display:flex; margin:4mm 0 6mm; border-top:0.4mm solid #273244; border-bottom:0.4mm solid #273244; }}
.kpis div {{ flex:1; padding:4mm; border-right:0.2mm solid #d7dce3; text-align:center; }} .kpis div:last-child {{ border:0; }}
.kpis strong {{ display:block; font:400 19pt Arial,sans-serif; color:#9a6700; }} .kpis span {{ font:7pt Arial,sans-serif; text-transform:uppercase; color:#64748b; }}
.status {{ font:700 7pt Arial,sans-serif; letter-spacing:.3px; }} .exalted {{ color:#9a6700; }} .normal {{ color:#047857; }} .afflicted {{ color:#c2410c; }} .weak {{ color:#b91c1c; }} .depleted {{ color:#64748b; }}
.planet {{ page-break-before:always; }} .planet-head {{ display:flex; align-items:flex-end; gap:4mm; border-bottom:0.5mm solid #273244; padding-bottom:3mm; }}
.planet-head h2 {{ flex:1; margin:0; padding:0; border:0; }} .score {{ font:400 18pt Arial,sans-serif; color:#9a6700; white-space:nowrap; }}
.meta {{ font:8pt Arial,sans-serif; color:#64748b; }} .archetype {{ font:7.5pt Arial,sans-serif; letter-spacing:.7px; color:#9a6700; }}
.traits {{ display:grid; grid-template-columns:1fr 1fr; gap:6mm; }} .plain {{ color:#334155; }}
.note {{ margin:4mm 0; padding:3mm 4mm; border-left:1mm solid #b78918; background:#f7f7f5; page-break-inside:avoid; }}
.tags {{ font:8pt/1.7 Arial,sans-serif; color:#334155; }}
.remedy {{ page-break-inside:avoid; margin-bottom:5mm; padding-bottom:3mm; border-bottom:0.3mm solid #9ca3af; }}
.remedy h3 {{ margin-top:0; }} dl {{ margin:1mm 0 2mm; font:8pt/1.45 Arial,sans-serif; }} dt {{ float:left; clear:left; width:31mm; color:#64748b; }} dd {{ margin-left:34mm; margin-bottom:1mm; overflow-wrap:anywhere; }}
.plan {{ display:grid; grid-template-columns:repeat(3,1fr); gap:4mm; }} .plan article {{ padding-top:3mm; border-top:0.5mm solid #b78918; }}
pre {{ max-width:100%; white-space:pre-wrap; overflow-wrap:anywhere; font:8pt/1.55 Arial,sans-serif; background:#f5f5f5; padding:4mm; }}
blockquote {{ margin:5mm 0; padding-left:5mm; border-left:1mm solid #b78918; color:#6d510f; font-size:11pt; }}
.disclaimer {{ margin-top:8mm; padding-top:4mm; border-top:0.5mm solid #273244; font:8pt Arial,sans-serif; }}
img,svg,table,figure,pre {{ max-width:100%; }}
</style></head><body>
<section class="cover"><div class="cover-content"><div class="brand">VOICEMATRIX · NAKSHATRA MITRA</div><h1>Astro Planetary <span>Frequency Analysis</span></h1><p class="subtitle">Your Complete Physical &amp; Karmic Blueprint — 9 Planets</p></div>
<dl class="cover-meta"><dt>Client</dt><dd>{esc(cover['client_name'])}</dd><dt>Scan date</dt><dd>{esc(cover['scan_date'])}</dd><dt>Report ID</dt><dd>{esc(cover['report_id'])}</dd><dt>Analysis</dt><dd>Nine-planet voice wellness report</dd></dl></section>
<section class="front"><h2>Report contents</h2><p>This edition renders the complete generator output, including all planetary profiles, health mappings, remedies, the balancing plan, and the appendix.</p>
<ul class="toc">''')
    for anchor, title in [("introduction", "01 · Introduction"), ("summary", "02 · Executive summary"), ("visualisation", "Frequency visualisation"), ("planets", "03 · Detailed planetary profiles"), ("health", "04 · Health mapping"), ("karmic", "05 · Karmic patterns"), ("remedies", "06 · Remedies"), ("plan", "07 · Three-month balancing plan"), ("conclusion", "08 · Conclusion"), ("appendix", "09 · Appendix")]:
        add(f'<li><a href="#{anchor}">{title}</a></li>')
    add('</ul><p class="meta">3D visualisations are preserved as interactive charts in the web report and as static perspective renderings in this PDF.</p></section>')

    add('<section id="introduction" class="section"><h2>01 · Introduction</h2>')
    add(f'<p>{esc(report["introduction"]["greeting"])}</p><p>{esc(report["introduction"]["note"])} Status values describe relative signal patterns in this recording and are offered for reflection, not diagnosis.</p>')
    add('<h3>Planet health examples</h3>')
    add(table(["Planet", "Traditional body-area associations"], [[esc(x["planet"]), esc(x["body_areas"])] for x in report["introduction"]["planet_health_examples"]]))
    add('</section>')

    add('<section id="summary" class="section"><h2>02 · Executive summary</h2>')
    add(f'<div class="kpis"><div><strong>{summary["overall_score"]:.1f}</strong><span>Overall / 100</span></div><div><strong>{summary["planetary_health_summary"]["exalted"]}</strong><span>Exalted</span></div><div><strong>{summary["planetary_health_summary"]["normal"]}</strong><span>Normal</span></div><div><strong>{len(summary["planets_needing_attention"])}</strong><span>Needs attention</span></div></div>')
    add(f'<figure><img src="{charts["overall"].name}" alt="Overall score and status distribution"><figcaption>Figure 1 · Composite frequency score and nine-planet status distribution.</figcaption></figure>')
    add('<h3>Strongest planets</h3>')
    add(table(["Planet", "Score", "Status", "Body areas"], [[esc(x["planet"]), f'{x["score"]:.1f}%', status(x["status"]), esc(x["body_areas"])] for x in summary["strongest_planets"]]))
    add('<h3>Lowest relative readings</h3>')
    add(table(["Planet", "Score", "Status", "Areas to support"], [[esc(x["planet"]), f'{x["score"]:.1f}%', status(x["status"]), esc(x["areas_to_support"])] for x in summary["most_afflicted_planets"]]))
    add('<h3>Profile at a glance</h3>')
    add(table(["Planet", "Score", "Status", "Key body areas"], [[esc(x["planet"]), f'{x["score"]:.1f}%', status(x["status"]), esc(x["key_body_areas"])] for x in report["profile_at_a_glance"]]))
    add('</section>')

    add('<section id="visualisation" class="section"><h2>Frequency visualisation</h2>')
    add(f'<figure><img src="{charts["distribution"].name}" alt="Planetary signal distribution"><figcaption>Figure 2 · Relative planetary strength on a bounded 0–100 scale.</figcaption></figure>')
    add(f'<figure><img src="{charts["spectrum"].name}" alt="Three-dimensional planetary strength field"><figcaption>Figure 3 · Static PDF rendering of the interactive 3D planetary field.</figcaption></figure>')
    add('</section>')

    add('<section id="planets" class="section"><h2>03 · Detailed planetary profiles</h2><p>Each profile includes the complete generated interpretation, traits, nakshatras, body associations, signal reading, reflection, and preventive recommendations.</p></section>')
    for planet in report["detailed_planets"]:
        add(f'<article class="planet"><div class="planet-head"><h2>{esc(planet["planet"])}</h2><span class="score">{planet["score"]:.1f}%</span>{status(planet["status"])}</div>')
        add(f'<p class="archetype">{esc(planet["archetype"])}</p><p>{esc(planet["description"])}</p><p class="meta">Element: {esc(planet["element"])} · Temperament: {esc(planet["temperament"])}</p>')
        add('<div class="traits"><div><h3>Supportive traits</h3><p>' + esc(', '.join(planet["positive_traits"])) + '</p></div><div><h3>Traits to balance</h3><p>' + esc(', '.join(planet["negative_traits"])) + '</p></div></div>')
        add('<h3>Ruled nakshatras</h3>')
        add(table(["Nakshatra", "Reflection theme"], [[esc(n["name"]), esc(n["note"])] for n in planet["ruled_nakshatras"]]))
        add('<h3>Body areas traditionally governed</h3><p class="tags">' + esc(' · '.join(planet["body_parts_governed"])) + '</p>')
        add(f'<div class="note"><h4>Interpretation</h4><p>{esc(planet["interpretation"])}</p></div>')
        add(f'<h3>Signal reading</h3><p>{esc(planet["prediction"])}</p><h3>Reflection</h3><p>{esc(planet["reflection"])}</p>')
        add('<h3>Preventive and supportive recommendations</h3><ol>' + ''.join(f'<li>{esc(x)}</li>' for x in planet["preventive_recommendations"]) + '</ol></article>')

    add('<section id="health" class="section"><h2>04 · Health mapping</h2>')
    add(f'<figure><img src="{charts["systems"].name}" alt="Body-system mapping"><figcaption>Figure 4 · Every body-system value is an average and remains between 0 and 100%.</figcaption></figure>')
    add(table(["Body system", "Planets", "Relative mapping"], [[esc(x["system"]), esc(', '.join(x["planets"])), f'{x["score"]:.1f}%'] for x in report["health_mapping"]["body_systems"]]))
    blueprint = report["health_mapping"]["body_blueprint"]
    add('<h3>Strength areas</h3><p>' + esc(', '.join(blueprint["strength_areas"]) if blueprint["strength_areas"] else 'No system crosses the 70% relative-strength marker in this scan.') + '</p>')
    add('<h3>Areas to support</h3><p>' + esc(', '.join(blueprint["areas_to_support"]) if blueprint["areas_to_support"] else 'No system falls below the 50% support marker in this scan.') + '</p></section>')

    add('<section id="karmic" class="section"><h2>05 · Karmic patterns</h2><h3>Dosha analysis</h3>')
    for item in report["karmic_patterns"]["dosha_analysis"]:
        add(f'<p><strong>{esc(item["dosha_type"])} · {esc(", ".join(item["affected_planets"]))}</strong><br>{esc(item["karmic_implication"])}</p>')
    add('<h3>Karmic life lessons</h3>')
    for item in report["karmic_patterns"]["karmic_life_lessons"]:
        add(f'<p><strong>{esc(item["planet"])}</strong><br>{esc(item["lesson"])}</p>')
    add(f'<p class="meta">{esc(report["karmic_patterns"]["footnote"])}</p></section>')

    add('<section id="remedies" class="section"><h2>06 · Remedies and supportive practices</h2>')
    for remedy in report["remedies"]:
        add(f'<article class="remedy"><h3>{esc(remedy["planet"])} · {status(remedy["status"])}</h3>')
        add(f'<h4>Sound therapy</h4><dl><dt>Beej mantra</dt><dd>{esc(remedy["sound_therapy"]["beej_mantra"])}</dd><dt>Planetary mantra</dt><dd>{esc(remedy["sound_therapy"]["planetary_mantra"])}</dd><dt>Sound file</dt><dd>{esc(remedy["sound_therapy"]["sound_file"])}</dd></dl>')
        add(f'<h4>Crystal therapy</h4><p><strong>{esc(remedy["crystal_therapy"]["crystal"])}</strong> — {esc(remedy["crystal_therapy"]["usage"])}</p>')
        add(f'<h4>Dietary guidance</h4><p><strong>Favour:</strong> {esc(", ".join(remedy["dietary"]["foods_to_favor"]))}<br><strong>Limit or avoid:</strong> {esc(", ".join(remedy["dietary"]["foods_to_avoid"]))}</p>')
        add(f'<h4>Lifestyle</h4><p><strong>Yoga:</strong> {esc(remedy["lifestyle"]["yoga_asanas"])}<br><strong>Daily routine:</strong> {esc(remedy["lifestyle"]["daily_routine"])}</p>')
        add(f'<h4>Colour and aroma</h4><p>{esc(remedy["color_aroma"]["color"])} · {esc(remedy["color_aroma"]["essential_oil"])}</p><p class="meta">{esc(remedy["note"])}</p></article>')
    add('</section>')

    add('<section id="plan" class="section"><h2>07 · Three-month balancing plan</h2><div class="plan">')
    for index, month in enumerate(("month1", "month2", "month3"), 1):
        plan = report["balancing_plan"][month]
        focus = plan.get("focus_planets", plan.get("focus", ""))
        if isinstance(focus, list):
            focus = ", ".join(focus)
        add(f'<article><h3>Month {index}</h3><p><strong>{esc(plan["goal"])}</strong></p><p>Focus: {esc(focus)}</p>')
        for key, value in plan["daily_protocol"].items():
            add(f'<p><strong>{esc(key.title())}:</strong> {esc(value)}</p>')
        add('</article>')
    add('</div></section>')

    conclusion = report["conclusion"]
    add('<section id="conclusion" class="section"><h2>08 · Conclusion</h2><h3>Strongest planets</h3>')
    add(table(["Planet", "Status", "Body areas"], [[esc(x["planet"]), status(x["status"]), esc(x["body_areas"])] for x in conclusion["strongest_planets"]]))
    add('<h3>Weakest relative readings</h3>')
    add(table(["Planet", "Status", "Body areas", "Key practice"], [[esc(x["planet"]), status(x["status"]), esc(x["body_areas"]), esc(x["key_practice"])] for x in conclusion["weakest_planets"]]))
    add(f'<p><strong>Karmic focus:</strong> {esc(conclusion["karmic_focus"])}</p><p>{esc(conclusion["invitation"])}</p><blockquote>{esc(conclusion["quote"])}</blockquote></section>')

    add('<section id="appendix" class="section"><h2>09 · Appendix</h2><h3>Complete health mapping</h3>')
    add(table(["Planet", "Body areas"], [[esc(x["planet"]), esc(x["body_parts"])] for x in report["appendix"]["complete_health_mapping"]]))
    add('<h3>Glossary</h3>')
    add(table(["Term", "Definition"], [[esc(x["term"]), esc(x["definition"])] for x in report["appendix"]["glossary"]]))
    add(f'<h3>Calculation method</h3><pre>{esc(report["appendix"]["calculation_method"])}</pre><h3>V3 status rules</h3><p>{esc(report["appendix"]["rules_text"])}</p>')
    add(f'<div class="disclaimer"><strong>Wellness disclaimer</strong><p>{esc(report["disclaimer"])}</p><p>VoiceMatrix · {esc(cover["report_id"])} · {esc(cover["scan_date"])}</p></div></section></body></html>')
    output.write_text(''.join(parts), encoding='utf-8')


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('report_json', type=Path)
    parser.add_argument('--build-dir', type=Path, required=True)
    parser.add_argument('--html-name', default='voicematrix-report.html')
    args = parser.parse_args()
    report = json.loads(args.report_json.read_text())
    args.build_dir.mkdir(parents=True, exist_ok=True)
    charts = make_charts(report, args.build_dir)
    render_html(report, charts, args.build_dir / args.html_name)
    print(args.build_dir / args.html_name)


if __name__ == '__main__':
    main()
