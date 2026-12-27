"""Additional visual-first charts for the premium Planetary report."""
from __future__ import annotations
from pathlib import Path
import textwrap
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

BG = "#0A0B0D"; PANEL = "#121316"; GRID = "#262A31"
SIGNAL = "#FF9E40"; CYAN = "#5FA8C7"; WARN = "#D9A24A"; FAIL = "#D85C46"
TEXT = "#FBFBFB"; MUTED = "#9A9AAB"
STATUS = {
    "EXALTED": SIGNAL, "NORMAL": CYAN, "AFFLICTED": WARN,
    "WEAK": "#E8853A", "DEPLETED": FAIL,
}
ELEMENT_COLORS = {"Fire": SIGNAL, "Earth": "#4FC3A1", "Air": "#8B7CF6",
                  "Water": CYAN, "Space": "#B088D9"}


def style(ax):
    ax.set_facecolor(BG); ax.tick_params(colors=MUTED, labelsize=8)
    for spine in ax.spines.values():
        spine.set_color(GRID)
    ax.grid(color=GRID, linewidth=0.65, alpha=0.7)


def save(fig, folder: Path, name: str) -> Path:
    path = folder / f"{name}.png"
    fig.savefig(path, dpi=180, facecolor=BG, bbox_inches="tight")
    plt.close(fig)
    return path


def empty_figure(title: str, message: str, folder: Path, name: str) -> Path:
    fig, ax = plt.subplots(figsize=(10, 4.2), facecolor=BG)
    ax.set_facecolor(BG); ax.axis("off")
    ax.set_title(title, color=TEXT, fontsize=15, pad=16)
    ax.text(0.5, 0.5, message, color=MUTED, ha="center", va="center", transform=ax.transAxes)
    return save(fig, folder, name)


def make_additional_planetary_charts(report: dict, folder: Path, paths: dict[str, Path]) -> None:
    summary = report.get("executive_summary", {}) or {}
    profile = report.get("profile_at_a_glance", []) or []
    detailed = report.get("detailed_planets", []) or []
    names = [p.get("planet", "") for p in profile]
    scores = [float(p.get("score", 0)) for p in profile]
    statuses = [p.get("status", "WEAK") for p in profile]
    elem_of = {d.get("planet"): d.get("element", "Space") for d in detailed if d.get("planet")}

    # element groups
    elem_groups: dict[str, list] = {}
    for p in profile:
        el = elem_of.get(p.get("planet"), "Space") or "Space"
        elem_groups.setdefault(el, []).append(p)
    elab = list(elem_groups.keys())
    elavgs = [round(sum(float(x.get("score", 0)) for x in members) / len(members), 1)
              for members in elem_groups.values()]

    # 1. element pie
    counts = [len(v) for v in elem_groups.values()]
    fig, ax = plt.subplots(figsize=(9, 4.6), facecolor=BG); ax.set_facecolor(BG)
    _, _, autotexts = ax.pie(
        counts, labels=elab,
        autopct=lambda pct: f"{round(pct * len(names) / 100)}",
        startangle=90, colors=[ELEMENT_COLORS.get(l, CYAN) for l in elab],
        wedgeprops={"width": 0.38, "edgecolor": BG, "linewidth": 2},
        textprops={"color": TEXT, "fontsize": 9}, pctdistance=0.79,
    )
    for t in autotexts:
        t.set_color(TEXT); t.set_fontweight("bold")
    ax.text(0, 0.06, str(len(names)), ha="center", color=TEXT, fontsize=30, fontweight="bold")
    ax.text(0, -0.20, "PLANETS", ha="center", color=MUTED, fontsize=9)
    ax.set_title("Planetary framework composition · member count by element", color=TEXT, fontsize=15, pad=16)
    paths["element_pie"] = save(fig, folder, "planetary-element-pie")

    # 2. element radar
    angles = np.linspace(0, 2 * np.pi, len(elab), endpoint=False).tolist()
    ca = angles + angles[:1]; cv = elavgs + elavgs[:1]
    fig = plt.figure(figsize=(9, 5.4), facecolor=BG)
    ax = fig.add_subplot(111, polar=True); ax.set_facecolor(BG)
    ax.plot(ca, cv, color=SIGNAL, linewidth=2.4, marker="o")
    ax.fill(ca, cv, color=SIGNAL, alpha=0.18)
    ax.set_xticks(angles, elab, color=TEXT, fontsize=9)
    ax.set_ylim(0, 100)
    ax.set_yticks([25, 50, 75, 100], ["25", "50", "75", "100"], color=MUTED, fontsize=7)
    ax.grid(color=GRID, alpha=0.8); ax.spines["polar"].set_color(GRID)
    for a, v in zip(angles, elavgs):
        ax.text(a, min(v + 10, 105), f"{v:.1f}%", color=SIGNAL, ha="center", fontsize=8)
    ax.set_title("Planetary element signature · five-axis balance", color=TEXT, fontsize=15, pad=24)
    paths["element_radar"] = save(fig, folder, "planetary-element-radar")

    # 3. status pie
    states = ["EXALTED", "NORMAL", "AFFLICTED", "WEAK", "DEPLETED"]
    counts_raw = summary.get("planetary_health_summary", {}) or {}
    state_vals = [int(counts_raw.get(s.lower(), counts_raw.get(s, 0))) for s in states]
    positive = [(s, v) for s, v in zip(states, state_vals) if v]
    fig, ax = plt.subplots(figsize=(9, 4.6), facecolor=BG); ax.set_facecolor(BG)
    if positive:
        ax.pie([x[1] for x in positive], labels=[x[0] for x in positive],
               autopct="%1.0f%%", startangle=90,
               colors=[STATUS[x[0]] for x in positive], pctdistance=0.78,
               wedgeprops={"width": 0.34, "edgecolor": BG, "linewidth": 2},
               textprops={"color": TEXT, "fontsize": 9})
    ax.text(0, 0.08, f"{float(summary.get('overall_score', 0)):.1f}",
            ha="center", color=SIGNAL, fontsize=28, fontweight="bold")
    ax.text(0, -0.18, "OVERALL", ha="center", color=MUTED, fontsize=9)
    ax.set_title("Status composition · proportion of 9 planets", color=TEXT, fontsize=15, pad=16)
    paths["status_pie"] = save(fig, folder, "planetary-status-pie")

    # 4. score matrix
    fig, ax = plt.subplots(figsize=(11, 6), facecolor=BG); style(ax)
    y = np.arange(len(names))
    ax.barh(y, scores, color=[STATUS.get(s, CYAN) for s in statuses], height=0.58, alpha=0.94)
    ax.set_yticks(y, [f"{n}  ·  {s}" for n, s in zip(names, statuses)])
    ax.invert_yaxis(); ax.set_xlim(0, 100); ax.set_xticks([0, 25, 50, 70, 85, 100])
    for threshold, label in [(50, "AFFLICTED"), (70, "NORMAL"), (85, "EXALTED")]:
        ax.axvline(threshold, color=MUTED, linestyle="--", linewidth=0.8, alpha=0.55)
        ax.text(threshold + 0.8, -0.8, label, color=MUTED, fontsize=7)
    ax.grid(axis="y", visible=False)
    for yi, v in zip(y, scores):
        ax.text(min(v + 1.2, 94), yi, f"{v:.1f}%", va="center", color=TEXT, fontsize=8)
    ax.set_title("Planetary score matrix · all readings against status thresholds", color=TEXT, fontsize=15, pad=20)
    paths["score_matrix"] = save(fig, folder, "planetary-score-matrix")

    # 5. strength ladder
    ranked = sorted(profile, key=lambda x: float(x.get("score", 0)), reverse=True)
    fig, ax = plt.subplots(figsize=(10, 4.8), facecolor=BG); style(ax)
    x = np.arange(len(ranked)); values = [float(r.get("score", 0)) for r in ranked]
    cols = [STATUS.get(r.get("status"), CYAN) for r in ranked]
    ax.vlines(x, 0, values, color=cols, linewidth=3, alpha=0.8)
    ax.scatter(x, values, s=95, color=cols, edgecolor=TEXT, linewidth=0.6, zorder=3)
    ax.set_xticks(x, [textwrap.fill(r.get("planet", ""), 11) for r in ranked], rotation=35, ha="right")
    ax.set_ylim(0, 105); ax.grid(axis="x", visible=False)
    for xi, v in zip(x, values):
        ax.text(xi, v + 3, f"{v:.1f}", color=TEXT, ha="center", fontsize=7)
    ax.set_title("Strength ladder · strongest to weakest planetary signal", color=TEXT, fontsize=15, pad=18)
    paths["strength_ladder"] = save(fig, folder, "planetary-strength-ladder")

    # 6. concern gaps (from most_afflicted_planets)
    afflicted = summary.get("most_afflicted_planets", []) or []
    afflicted = [a for a in afflicted if a.get("planet") and a["planet"] != "None"]
    if afflicted:
        fig, ax = plt.subplots(figsize=(11, 5.5), facecolor=BG); style(ax)
        y = np.arange(len(afflicted))
        cur = [float(a.get("score", 0)) for a in afflicted]
        tgt = [70 for _ in afflicted]  # NORMAL target
        ax.barh(y + 0.17, tgt, height=0.28, color=GRID, label="Target (NORMAL)")
        ax.barh(y - 0.17, cur, height=0.28, color=FAIL, label="Current")
        ax.set_yticks(y, [a.get("planet", "") for a in afflicted]); ax.invert_yaxis()
        ax.set_xlim(0, 100); ax.grid(axis="y", visible=False)
        for yi, now, goal in zip(y, cur, tgt):
            ax.text(now + 1, yi - 0.17, f"{now:.1f}%", color=TEXT, va="center", fontsize=8)
            ax.text(goal + 1, yi + 0.17, f"{goal}%", color=MUTED, va="center", fontsize=8)
        ax.legend(facecolor=PANEL, edgecolor=GRID, labelcolor=TEXT, loc="lower right")
        ax.set_title("Afflicted planet gaps · current reading versus NORMAL target", color=TEXT, fontsize=15, pad=18)
        paths["concern_gaps"] = save(fig, folder, "planetary-concern-gaps")
    else:
        paths["concern_gaps"] = empty_figure("Afflicted planet gaps", "No afflicted planets in this scan",
                                              folder, "planetary-concern-gaps")

    # 7. body systems (from health_mapping)
    systems = (report.get("health_mapping", {}) or {}).get("body_systems", []) or []
    if systems:
        fig, ax = plt.subplots(figsize=(10, 5.2), facecolor=BG); style(ax)
        y = np.arange(len(systems))
        vals = [float(s.get("score", 0)) for s in systems]
        colors = [SIGNAL if v >= 70 else CYAN if v >= 50 else WARN if v >= 30 else FAIL for v in vals]
        ax.barh(y, vals, color=colors, height=0.56)
        ax.set_yticks(y, [s.get("system", "") for s in systems]); ax.invert_yaxis()
        ax.set_xlim(0, 100); ax.grid(axis="y", visible=False)
        for yi, v in zip(y, vals):
            ax.text(min(v + 1.2, 94), yi, f"{v:.1f}", va="center", color=TEXT, fontsize=8)
        ax.set_xlabel("Relative strength", color=MUTED)
        ax.set_title("Body systems · relative score per system", color=TEXT, fontsize=15, pad=18)
        paths["body_systems"] = save(fig, folder, "planetary-body-systems")
    else:
        paths["body_systems"] = empty_figure("Body systems", "No body system entries", folder, "planetary-body-systems")

    # 8. body blueprint — strengths vs vulnerabilities donut
    bp = (report.get("health_mapping", {}) or {}).get("body_blueprint", {}) or {}
    strengths = bp.get("strength_areas", []) or []
    vulns = bp.get("vulnerability_areas", []) or []
    total = len(strengths) + len(vulns)
    if total:
        fig, ax = plt.subplots(figsize=(9, 4.4), facecolor=BG); ax.set_facecolor(BG)
        ax.pie([len(strengths), len(vulns)],
               labels=[f"Strength · {len(strengths)}", f"Vulnerability · {len(vulns)}"],
               autopct="%1.0f%%", startangle=90,
               colors=[CYAN, FAIL],
               wedgeprops={"width": 0.38, "edgecolor": BG, "linewidth": 2},
               textprops={"color": TEXT, "fontsize": 10})
        ax.text(0, 0, str(total), ha="center", va="center", color=TEXT, fontsize=27, fontweight="bold")
        ax.set_title("Body blueprint · strengths vs vulnerabilities", color=TEXT, fontsize=15, pad=16)
        paths["body_blueprint"] = save(fig, folder, "planetary-body-blueprint")
    else:
        paths["body_blueprint"] = empty_figure("Body blueprint", "No blueprint entries",
                                                folder, "planetary-body-blueprint")

    # 9. disease priority (from high_priority list)
    hp = (report.get("disease_predispositions", {}) or {}).get("high_priority", []) or []
    if hp:
        fig, ax = plt.subplots(figsize=(10, 4.4), facecolor=BG); style(ax)
        y = np.arange(len(hp))
        counts_pa = [len(p.get("preventive_actions", []) or []) for p in hp]
        ax.barh(y, counts_pa, color=FAIL, height=0.56)
        ax.set_yticks(y, [p.get("planet", "") for p in hp]); ax.invert_yaxis()
        ax.set_xlim(0, max(counts_pa + [1]) + 1)
        ax.set_xlabel("Preventive actions suggested", color=MUTED)
        ax.grid(axis="y", visible=False)
        for yi, v in zip(y, counts_pa):
            ax.text(v + 0.06, yi, str(v), va="center", color=TEXT, fontsize=9)
        ax.set_title("Preventive priority · actions per high-priority planet", color=TEXT, fontsize=15, pad=16)
        paths["disease_priority"] = save(fig, folder, "planetary-disease-priority")
    else:
        paths["disease_priority"] = empty_figure("Preventive priority", "No high-priority planets",
                                                  folder, "planetary-disease-priority")

    # 10. karmic chart (dosha analysis)
    dosha = (report.get("karmic_patterns", {}) or {}).get("dosha_analysis", []) or []
    if dosha:
        fig, ax = plt.subplots(figsize=(10, 4.4), facecolor=BG); style(ax)
        dosha_planets = []
        for d in dosha:
            for pl in d.get("affected_planets", []) or []:
                dosha_planets.append((pl, d.get("dosha_type", "AFFLICTED")))
        if dosha_planets:
            y = np.arange(len(dosha_planets))
            vals = [next((float(p.get("score", 0)) for p in profile if p.get("planet") == pl), 0) for pl, _ in dosha_planets]
            ax.barh(y, vals, color=FAIL, height=0.56)
            ax.set_yticks(y, [pl for pl, _ in dosha_planets]); ax.invert_yaxis()
            ax.set_xlim(0, 100); ax.grid(axis="y", visible=False)
            for yi, v in zip(y, vals):
                ax.text(min(v + 1.2, 94), yi, f"{v:.1f}%", va="center", color=TEXT, fontsize=8)
        ax.set_title("Karmic dosha · affected planets", color=TEXT, fontsize=15, pad=16)
        paths["karmic_chart"] = save(fig, folder, "planetary-karmic-chart")
    else:
        paths["karmic_chart"] = empty_figure("Karmic dosha", "No dosha entries",
                                              folder, "planetary-karmic-chart")

    # 11. remedies load (remedies count per planet)
    remedies = report.get("remedies", []) or []
    if remedies:
        fig, ax = plt.subplots(figsize=(10, 4.8), facecolor=BG); style(ax)
        y = np.arange(len(remedies))
        counts_cat = [
            sum(1 for cat in ("sound_therapy", "gemstone_therapy", "dietary", "lifestyle", "color_aroma")
                if r.get(cat))
            for r in remedies
        ]
        ax.barh(y, counts_cat, color=[STATUS.get(r.get("status"), CYAN) for r in remedies], height=0.56)
        ax.set_yticks(y, [f"{r.get('planet','')} · {r.get('status','')}" for r in remedies]); ax.invert_yaxis()
        ax.set_xlim(0, max(counts_cat + [1]) + 1)
        ax.set_xlabel("Remedy categories", color=MUTED)
        ax.grid(axis="y", visible=False)
        for yi, v in zip(y, counts_cat):
            ax.text(v + 0.06, yi, str(v), va="center", color=TEXT, fontsize=9)
        ax.set_title("Remedies load · therapy categories per afflicted planet", color=TEXT, fontsize=15, pad=16)
        paths["remedies_load"] = save(fig, folder, "planetary-remedies-load")
    else:
        paths["remedies_load"] = empty_figure("Remedies load", "No remedies generated",
                                               folder, "planetary-remedies-load")

    # 12. balancing roadmap (3-month step counts)
    bp_plan = report.get("balancing_plan", {}) or {}
    if bp_plan:
        fig, ax = plt.subplots(figsize=(11, 4.6), facecolor=BG); style(ax)
        months = list(bp_plan.keys())
        counts_p = [len(p.get("daily_protocol", {}) or {}) for p in bp_plan.values()]
        bars = ax.bar([f"MONTH {i+1}" for i in range(len(months))], counts_p,
                      color=[SIGNAL, CYAN, "#8B7CF6"][:len(months)], width=0.48)
        ax.set_ylim(0, max(counts_p + [1]) + 1)
        ax.set_ylabel("Protocol steps", color=MUTED); ax.grid(axis="x", visible=False)
        for bar, c, plan in zip(bars, counts_p, bp_plan.values()):
            ax.text(bar.get_x() + bar.get_width() / 2, c + 0.12, str(c),
                    color=TEXT, ha="center", fontweight="bold")
            goal = plan.get("goal", "")
            ax.text(bar.get_x() + bar.get_width() / 2, -0.65,
                    textwrap.fill(goal, 22), color=MUTED, ha="center", fontsize=8)
        ax.set_title("90-day balancing load · protocol steps by month", color=TEXT, fontsize=15, pad=18)
        paths["balancing_roadmap"] = save(fig, folder, "planetary-balancing-roadmap")
    else:
        paths["balancing_roadmap"] = empty_figure("Balancing load", "No balancing plan entries",
                                                   folder, "planetary-balancing-roadmap")

    # 13. target trajectory
    baseline = float(summary.get("overall_score", 0))
    targets = [baseline, min(100, baseline * 1.1), min(100, baseline * 1.2), min(100, baseline * 1.3)]
    fig, ax = plt.subplots(figsize=(10, 4.6), facecolor=BG); style(ax)
    x = np.arange(4)
    ax.plot(x, targets, color=SIGNAL, linewidth=2.8, marker="o", markersize=10)
    ax.fill_between(x, targets, color=SIGNAL, alpha=0.12)
    ax.set_xticks(x, ["BASELINE", "MONTH 1", "MONTH 2", "MONTH 3"])
    ax.set_ylim(0, 105); ax.grid(axis="x", visible=False)
    for xi, v in zip(x, targets):
        ax.text(xi, v + 4, f"{v:.1f}%", color=TEXT, ha="center", fontweight="bold")
    ax.set_title("Success trajectory · stated improvement targets, not measured results",
                 color=TEXT, fontsize=14, pad=18)
    paths["target_trajectory"] = save(fig, folder, "planetary-target-trajectory")

    # 14. archetype ranking
    arch = [(d.get("planet", ""), d.get("archetype", ""), float(d.get("score", 0)), d.get("status", "WEAK"))
            for d in detailed if d.get("archetype")]
    arch_sorted = sorted(arch, key=lambda t: t[2], reverse=True)
    if arch_sorted:
        fig, ax = plt.subplots(figsize=(11, 5.2), facecolor=BG); style(ax)
        y = np.arange(len(arch_sorted))
        vals = [a[2] for a in arch_sorted]
        cols = [STATUS.get(a[3], CYAN) for a in arch_sorted]
        ax.barh(y, vals, color=cols, height=0.56)
        ax.set_yticks(y, [textwrap.fill(f"{a[0]} · {a[1]}", 30) for a in arch_sorted])
        ax.invert_yaxis(); ax.set_xlim(0, 100); ax.grid(axis="y", visible=False)
        for yi, v in zip(y, vals):
            ax.text(min(v + 1.2, 94), yi, f"{v:.1f}%", va="center", color=TEXT, fontsize=8)
        ax.set_xlabel("Score (%)", color=MUTED)
        ax.set_title("Planetary archetype ranking · score by planet archetype",
                     color=TEXT, fontsize=15, pad=18)
        paths["archetype_ranking"] = save(fig, folder, "planetary-archetype-ranking")
    else:
        paths["archetype_ranking"] = empty_figure("Archetype ranking", "No archetype entries",
                                                   folder, "planetary-archetype-ranking")