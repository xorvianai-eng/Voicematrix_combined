"""Additional visual-first charts for the premium Money Nakshatra report."""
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
STATUS = {"EXALTED": SIGNAL, "NORMAL": CYAN, "WEAK": WARN, "MALEFIC": FAIL, "INACTIVE": "#69707A"}
ELEMENT_COLORS = {"Water": CYAN, "Earth": "#4FC3A1", "Fire": SIGNAL, "Air": "#8B7CF6"}


def style(ax):
    ax.set_facecolor(BG); ax.tick_params(colors=MUTED, labelsize=8)
    for spine in ax.spines.values():
        spine.set_color(GRID)
    ax.grid(color=GRID, linewidth=0.65, alpha=0.7)


def save(fig, folder: Path, name: str) -> Path:
    path = folder / f"{name}.png"
    fig.savefig(path, dpi=180, facecolor=BG, bbox_inches="tight"); plt.close(fig)
    return path


def empty_figure(title: str, message: str, folder: Path, name: str) -> Path:
    fig, ax = plt.subplots(figsize=(10, 4.2), facecolor=BG)
    ax.set_facecolor(BG); ax.axis("off")
    ax.set_title(title, color=TEXT, fontsize=15, pad=16)
    ax.text(0.5, 0.5, message, color=MUTED, ha="center", va="center", transform=ax.transAxes)
    return save(fig, folder, name)


def _element_map(report):
    mapping = (report.get("appendix") or {}).get("complete_mapping") or []
    return {m.get("nakshatra"): m.get("element", "Earth") for m in mapping if isinstance(m, dict)}


def make_additional_money_charts(report: dict, folder: Path, paths: dict[str, Path]) -> None:
    analysis = report["section3_analysis"]
    points = analysis["status_map"]
    names = [p["nakshatra"] for p in points]
    scores = [p["score"] for p in points]
    statuses = [p["status"] for p in points]
    elements = _element_map(report)

    # Element composition donut
    elem_groups: dict[str, list] = {}
    for p in points:
        el = elements.get(p["nakshatra"], "Earth")
        elem_groups.setdefault(el, []).append(p)
    elabels = list(elem_groups.keys())
    counts = [len(v) for v in elem_groups.values()]
    fig, ax = plt.subplots(figsize=(9, 4.6), facecolor=BG); ax.set_facecolor(BG)
    _, _, autotexts = ax.pie(counts, labels=elabels, autopct=lambda pct: f"{round(pct * len(names) / 100)}",
        startangle=90, colors=[ELEMENT_COLORS.get(l, CYAN) for l in elabels],
        wedgeprops={"width": 0.38, "edgecolor": BG, "linewidth": 2},
        textprops={"color": TEXT, "fontsize": 9}, pctdistance=0.79)
    for t in autotexts:
        t.set_color(TEXT); t.set_fontweight("bold")
    ax.text(0, 0.06, str(len(names)), ha="center", color=TEXT, fontsize=30, fontweight="bold")
    ax.text(0, -0.20, "NAKSHATRAS", ha="center", color=MUTED, fontsize=9)
    ax.set_title("Money framework composition · member count by element", color=TEXT, fontsize=15, pad=16)
    paths["element_pie"] = save(fig, folder, "money-element-pie")

    # Element radar
    elem_avgs = {el: round(sum(m["score"] for m in members) / len(members), 1) for el, members in elem_groups.items()}
    elab = list(elem_avgs.keys()); evals = [elem_avgs[e] for e in elab]
    angles = np.linspace(0, 2 * np.pi, len(elab), endpoint=False).tolist()
    ca = angles + angles[:1]; cv = evals + evals[:1]
    fig = plt.figure(figsize=(9, 5.4), facecolor=BG)
    ax = fig.add_subplot(111, polar=True); ax.set_facecolor(BG)
    ax.plot(ca, cv, color=SIGNAL, linewidth=2.4, marker="o")
    ax.fill(ca, cv, color=SIGNAL, alpha=0.18)
    ax.set_xticks(angles, elab, color=TEXT, fontsize=9)
    ax.set_ylim(0, 100)
    ax.set_yticks([25, 50, 75, 100], ["25", "50", "75", "100"], color=MUTED, fontsize=7)
    ax.grid(color=GRID, alpha=0.8); ax.spines["polar"].set_color(GRID)
    for a, v in zip(angles, evals):
        ax.text(a, min(v + 10, 105), f"{v:.1f}%", color=SIGNAL, ha="center", fontsize=8)
    ax.set_title("Money element signature · four-axis balance", color=TEXT, fontsize=15, pad=24)
    paths["element_radar"] = save(fig, folder, "money-element-radar")

    # Status donut
    state_names = ["EXALTED", "NORMAL", "WEAK", "MALEFIC", "INACTIVE"]
    state_values = [analysis["status_breakdown"].get(x, 0) for x in state_names]
    positive = [(n, v) for n, v in zip(state_names, state_values) if v]
    fig, ax = plt.subplots(figsize=(9, 4.6), facecolor=BG); ax.set_facecolor(BG)
    if positive:
        ax.pie([x[1] for x in positive], labels=[x[0] for x in positive], autopct="%1.0f%%",
               startangle=90, colors=[STATUS[x[0]] for x in positive], pctdistance=0.78,
               wedgeprops={"width": 0.34, "edgecolor": BG, "linewidth": 2},
               textprops={"color": TEXT, "fontsize": 9})
    ax.text(0, 0.08, f"{analysis['overall_score']:.1f}", ha="center", color=SIGNAL, fontsize=28, fontweight="bold")
    ax.text(0, -0.18, "OVERALL", ha="center", color=MUTED, fontsize=9)
    ax.set_title("Status composition · proportion of 8 readings", color=TEXT, fontsize=15, pad=16)
    paths["status_pie"] = save(fig, folder, "money-status-pie")

    # Score matrix
    fig, ax = plt.subplots(figsize=(11, 6), facecolor=BG); style(ax)
    y = np.arange(len(names))
    ax.barh(y, scores, color=[STATUS[s] for s in statuses], height=0.58, alpha=0.94)
    ax.set_yticks(y, [f"{n}  ·  {s}" for n, s in zip(names, statuses)])
    ax.invert_yaxis(); ax.set_xlim(0, 100); ax.set_xticks([0, 25, 50, 70, 85, 100])
    for threshold, label in [(50, "WEAK"), (70, "NORMAL"), (85, "EXALTED")]:
        ax.axvline(threshold, color=MUTED, linestyle="--", linewidth=0.8, alpha=0.55)
        ax.text(threshold + 0.8, -0.8, label, color=MUTED, fontsize=7)
    ax.grid(axis="y", visible=False)
    for yi, v in zip(y, scores):
        ax.text(min(v + 1.2, 94), yi, f"{v:.1f}%", va="center", color=TEXT, fontsize=8)
    ax.set_title("Nakshatra score matrix · all readings against status thresholds", color=TEXT, fontsize=15, pad=20)
    paths["score_matrix"] = save(fig, folder, "money-score-matrix")

    # Strength ladder
    ranked = sorted(points, key=lambda x: x["score"], reverse=True)
    fig, ax = plt.subplots(figsize=(10, 4.8), facecolor=BG); style(ax)
    x = np.arange(len(ranked)); values = [r["score"] for r in ranked]
    ax.vlines(x, 0, values, color=[STATUS[r["status"]] for r in ranked], linewidth=3, alpha=0.8)
    ax.scatter(x, values, s=95, color=[STATUS[r["status"]] for r in ranked], edgecolor=TEXT, linewidth=0.6, zorder=3)
    ax.set_xticks(x, [textwrap.fill(r["nakshatra"], 11) for r in ranked], rotation=35, ha="right")
    ax.set_ylim(0, 105); ax.grid(axis="x", visible=False)
    for xi, v in zip(x, values):
        ax.text(xi, v + 3, f"{v:.1f}", color=TEXT, ha="center", fontsize=7)
    ax.set_title("Strength ladder · strongest to weakest signal", color=TEXT, fontsize=15, pad=18)
    paths["strength_ladder"] = save(fig, folder, "money-strength-ladder")

    # Concern gaps
    concerns = report["section4_areas_of_concern"]["priority_list"]
    if concerns:
        fig, ax = plt.subplots(figsize=(11, 5.5), facecolor=BG); style(ax)
        y = np.arange(len(concerns))
        cur = [c["current_score"] for c in concerns]; tgt = [c["target_score"] for c in concerns]
        ax.barh(y + 0.17, tgt, height=0.28, color=GRID, label="Target")
        ax.barh(y - 0.17, cur, height=0.28, color=[STATUS[c["status"]] for c in concerns], label="Current")
        ax.set_yticks(y, [c["nakshatra"] for c in concerns]); ax.invert_yaxis()
        ax.set_xlim(0, 100); ax.grid(axis="y", visible=False)
        for yi, now, goal in zip(y, cur, tgt):
            ax.text(now + 1, yi - 0.17, f"{now:.1f}%", color=TEXT, va="center", fontsize=8)
            ax.text(goal + 1, yi + 0.17, f"{goal}%", color=MUTED, va="center", fontsize=8)
        ax.legend(facecolor=PANEL, edgecolor=GRID, labelcolor=TEXT, loc="lower right")
        ax.set_title("Activation priority gaps · current reading versus target", color=TEXT, fontsize=15, pad=18)
        paths["concern_gaps"] = save(fig, folder, "money-concern-gaps")
    else:
        paths["concern_gaps"] = empty_figure("Activation priority gaps", "No priority concerns in this scan", folder, "money-concern-gaps")

    # Golden rules summary
    rules = report.get("section5_golden_rules", [])
    score_of = {p["nakshatra"]: p for p in points}
    rows = [r for r in rules if r.get("nakshatra") in score_of]
    fig, ax = plt.subplots(figsize=(11, 6), facecolor=BG); style(ax)
    if rows:
        y = np.arange(len(rows))
        vals = [score_of[r["nakshatra"]]["score"] for r in rows]
        sts = [score_of[r["nakshatra"]]["status"] for r in rows]
        ax.barh(y, vals, color=[STATUS[s] for s in sts], height=0.58)
        ax.set_yticks(y, [textwrap.fill(r["nakshatra"], 16) for r in rows]); ax.invert_yaxis()
        ax.set_xlim(0, 100)
        for t in [50, 70, 85]:
            ax.axvline(t, color=MUTED, linestyle="--", linewidth=0.8, alpha=0.5)
        ax.grid(axis="y", visible=False)
        for yi, v in zip(y, vals):
            ax.text(min(v + 1.2, 94), yi, f"{v:.1f}%", va="center", color=TEXT, fontsize=8)
    ax.set_title("Golden rule compliance · score across each Money Nakshatra", color=TEXT, fontsize=15, pad=18)
    paths["golden_rules_summary"] = save(fig, folder, "money-golden-rules")

    # Dosha chart
    dosha = report.get("section7_dosha_analysis", {}).get("dosha_nakshatras", [])
    if dosha:
        fig, ax = plt.subplots(figsize=(10, 4.8), facecolor=BG); style(ax)
        y = np.arange(len(dosha))
        vals = [score_of.get(d["nakshatra"], {}).get("score", 0) for d in dosha]
        sts = [score_of.get(d["nakshatra"], {}).get("status", "WEAK") for d in dosha]
        ax.barh(y, vals, color=[STATUS[s] for s in sts], height=0.56)
        ax.set_yticks(y, [d["nakshatra"] for d in dosha]); ax.invert_yaxis()
        ax.set_xlim(0, 100); ax.grid(axis="y", visible=False)
        for yi, v in zip(y, vals):
            ax.text(min(v + 1.2, 94), yi, f"{v:.1f}%", va="center", color=TEXT, fontsize=8)
        ax.set_title("Nakshatra Dosha · priority financial blocks", color=TEXT, fontsize=15, pad=18)
        paths["dosha_chart"] = save(fig, folder, "money-dosha-chart")
    else:
        paths["dosha_chart"] = empty_figure("Nakshatra Dosha", "No active dosha readings in this scan", folder, "money-dosha-chart")

    # Remediation roadmap
    activation = report.get("section8_remediation", {}).get("activation_plan", {})
    if activation:
        fig, ax = plt.subplots(figsize=(11, 4.6), facecolor=BG); style(ax)
        counts = [len(plan.get("focus_areas", [])) for plan in activation.values()]
        titles = [plan.get("title", f"Month {i+1}") for i, plan in enumerate(activation.values())]
        bars = ax.bar([f"MONTH {i+1}" for i in range(len(counts))], counts,
                      color=[SIGNAL, CYAN, "#8B7CF6"][:len(counts)], width=0.48)
        ax.set_ylim(0, max(counts + [1]) + 1)
        ax.set_ylabel("Protocol actions", color=MUTED); ax.grid(axis="x", visible=False)
        for bar, cnt, title in zip(bars, counts, titles):
            ax.text(bar.get_x() + bar.get_width() / 2, cnt + 0.12, str(cnt), color=TEXT, ha="center", fontweight="bold")
            ax.text(bar.get_x() + bar.get_width() / 2, -0.65, textwrap.fill(title, 20), color=MUTED, ha="center", fontsize=8)
        ax.set_title("90-day remediation load · protocol actions by month", color=TEXT, fontsize=15, pad=18)
        paths["remediation_roadmap"] = save(fig, folder, "money-remediation-roadmap")
    else:
        paths["remediation_roadmap"] = empty_figure("Remediation load", "No protocol entries generated", folder, "money-remediation-roadmap")

    # First principles balance
    fp = report.get("section8_remediation", {}).get("first_principles", [])
    if fp:
        fig, ax = plt.subplots(figsize=(10, 4.4), facecolor=BG); ax.set_facecolor(BG)
        y = np.arange(len(fp))
        stop_len = [len(f.get("stop", "")) for f in fp]
        start_len = [len(f.get("start", "")) for f in fp]
        ax.barh(y - 0.18, stop_len, height=0.34, color=FAIL, label="Stop")
        ax.barh(y + 0.18, start_len, height=0.34, color=CYAN, label="Start")
        ax.set_yticks(y, [f["nakshatra"] for f in fp]); ax.invert_yaxis()
        ax.set_xlabel("Character length", color=MUTED)
        ax.legend(facecolor=PANEL, edgecolor=GRID, labelcolor=TEXT, loc="lower right")
        ax.grid(axis="y", visible=False)
        ax.set_title("First-principles balance · what to stop versus what to start", color=TEXT, fontsize=14, pad=18)
        paths["first_principles_balance"] = save(fig, folder, "money-first-principles")
    else:
        paths["first_principles_balance"] = empty_figure("First principles", "No first-principles entries", folder, "money-first-principles")

    # Practice rhythm
    practices = report.get("section9_daily_practices", {})
    p_labels = ["Morning", "Workday", "Evening", "Weekly"]
    p_keys = ["morning_ritual", "workday_integration", "evening_practice", "weekly_review"]
    p_counts = [len(practices.get(k, [])) for k in p_keys]
    fig, ax = plt.subplots(figsize=(10, 4.4), facecolor=BG); style(ax)
    bars = ax.bar(p_labels, p_counts, color=[SIGNAL, CYAN, "#8B7CF6", "#4FC3A1"], width=0.52)
    ax.set_ylim(0, max(p_counts + [1]) + 1)
    ax.set_ylabel("Practices / reflection prompts", color=MUTED); ax.grid(axis="x", visible=False)
    for bar, v in zip(bars, p_counts):
        ax.text(bar.get_x() + bar.get_width() / 2, v + 0.1, str(v), color=TEXT, ha="center", fontweight="bold")
    ax.set_title("Practice rhythm · daily and weekly integration", color=TEXT, fontsize=15, pad=18)
    paths["practice_rhythm"] = save(fig, folder, "money-practice-rhythm")

    # Transformation path
    timeline = report.get("section10_transformation_timeline", [])
    if timeline:
        fig, ax = plt.subplots(figsize=(12, 4.4), facecolor=BG)
        ax.set_facecolor(BG); ax.axis("off")
        x = np.linspace(0.06, 0.94, len(timeline))
        ax.plot(x, [0.56] * len(x), color=GRID, linewidth=4, transform=ax.transAxes)
        ax.scatter(x, [0.56] * len(x), s=420,
                   color=[SIGNAL, CYAN, "#8B7CF6", WARN, "#4FC3A1", CYAN, SIGNAL][:len(timeline)],
                   edgecolor=TEXT, linewidth=0.8, transform=ax.transAxes, zorder=3)
        for i, (xi, item) in enumerate(zip(x, timeline), 1):
            ax.text(xi, 0.56, f"{i:02d}", color=BG, ha="center", va="center", fontweight="bold", transform=ax.transAxes)
            ax.text(xi, 0.80, item.get("timeline", ""), color=TEXT, ha="center", fontsize=9, transform=ax.transAxes)
            exp = item.get("expectation", "").split(" - ")[0]
            ax.text(xi, 0.25, textwrap.fill(exp, 14), color=MUTED, ha="center", fontsize=8, transform=ax.transAxes)
        ax.set_title("Transformation path · seven visual milestones", color=TEXT, fontsize=15, pad=18)
        paths["transformation_path"] = save(fig, folder, "money-transformation-path")
    else:
        paths["transformation_path"] = empty_figure("Transformation path", "No timeline entries", folder, "money-transformation-path")

    # Target trajectory
    baseline = analysis["overall_score"]
    targets = [baseline, min(100, baseline * 1.1), min(100, baseline * 1.2), min(100, baseline * 1.3)]
    fig, ax = plt.subplots(figsize=(10, 4.6), facecolor=BG); style(ax)
    x = np.arange(4)
    ax.plot(x, targets, color=SIGNAL, linewidth=2.8, marker="o", markersize=10)
    ax.fill_between(x, targets, color=SIGNAL, alpha=0.12)
    ax.set_xticks(x, ["BASELINE", "MONTH 1", "MONTH 2", "MONTH 3"])
    ax.set_ylim(0, 105); ax.grid(axis="x", visible=False)
    for xi, v in zip(x, targets):
        ax.text(xi, v + 4, f"{v:.1f}%", color=TEXT, ha="center", fontweight="bold")
    ax.set_title("Success trajectory · stated improvement targets, not measured results", color=TEXT, fontsize=14, pad=18)
    paths["target_trajectory"] = save(fig, folder, "money-target-trajectory")

    # Archetype ranking
    arch = [(p.get("archetype", ""), p["score"], p["status"]) for p in points if p.get("archetype")]
    arch_sorted = sorted(arch, key=lambda t: t[1], reverse=True)
    fig, ax = plt.subplots(figsize=(11, 5.2), facecolor=BG); style(ax)
    y = np.arange(len(arch_sorted))
    vals = [a[1] for a in arch_sorted]; sts = [a[2] for a in arch_sorted]
    ax.barh(y, vals, color=[STATUS[s] for s in sts], height=0.56)
    ax.set_yticks(y, [textwrap.fill(a[0], 26) for a in arch_sorted]); ax.invert_yaxis()
    ax.set_xlim(0, 100); ax.grid(axis="y", visible=False)
    for yi, v in zip(y, vals):
        ax.text(min(v + 1.2, 94), yi, f"{v:.1f}%", va="center", color=TEXT, fontsize=8)
    ax.set_xlabel("Score (%)", color=MUTED)
    ax.set_title("Wealth archetype ranking · score by Money Nakshatra archetype", color=TEXT, fontsize=15, pad=18)
    paths["archetype_ranking"] = save(fig, folder, "money-archetype-ranking")