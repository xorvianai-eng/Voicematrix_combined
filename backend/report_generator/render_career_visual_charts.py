"""Additional visual-first charts for the premium Career Nakshatra report."""
from __future__ import annotations

from pathlib import Path
import textwrap

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

BG = "#0A0B0D"
PANEL = "#121316"
GRID = "#262A31"
SIGNAL = "#FF9E40"
CYAN = "#5FA8C7"
WARN = "#D9A24A"
FAIL = "#D85C46"
TEXT = "#FBFBFB"
MUTED = "#9A9AAB"
STATUS = {"EXALTED": SIGNAL, "NORMAL": CYAN, "WEAK": WARN, "MALEFIC": FAIL, "INACTIVE": "#69707A"}


def style(ax):
    ax.set_facecolor(BG)
    ax.tick_params(colors=MUTED, labelsize=8)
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
    ax.set_facecolor(BG)
    ax.axis("off")
    ax.set_title(title, color=TEXT, fontsize=15, pad=16)
    ax.text(0.5, 0.5, message, color=MUTED, ha="center", va="center", transform=ax.transAxes)
    return save(fig, folder, name)


def make_additional_career_charts(report: dict, folder: Path, paths: dict[str, Path]) -> None:
    analysis = report["section4_analysis"]
    points = analysis["status_map"]
    names = [x["nakshatra"] for x in points]
    scores = [x["score"] for x in points]
    statuses = [x["status"] for x in points]

    # Framework composition pie.
    categories = analysis["category_breakdown"]
    labels = [key.title() for key in categories]
    members = [len(item["nakshatras"]) for item in categories.values()]
    fig, ax = plt.subplots(figsize=(9, 4.6), facecolor=BG)
    ax.set_facecolor(BG)
    wedges, _, autotexts = ax.pie(
        members, labels=labels, autopct=lambda pct: f"{round(pct * 12 / 100)}",
        startangle=90, colors=[SIGNAL, CYAN, "#8B7CF6", "#4FC3A1", WARN],
        wedgeprops={"width": 0.38, "edgecolor": BG, "linewidth": 2},
        textprops={"color": TEXT, "fontsize": 9}, pctdistance=0.79,
    )
    for text in autotexts:
        text.set_color(TEXT)
        text.set_fontweight("bold")
    ax.text(0, 0.06, "12", ha="center", color=TEXT, fontsize=30, fontweight="bold")
    ax.text(0, -0.20, "NAKSHATRAS", ha="center", color=MUTED, fontsize=9)
    ax.set_title("Career framework composition · member count by category", color=TEXT, fontsize=15, pad=16)
    paths["category_membership"] = save(fig, folder, "career-category-membership")

    # Status composition donut.
    state_names = ["EXALTED", "NORMAL", "WEAK", "MALEFIC", "INACTIVE"]
    state_values = [analysis["status_breakdown"][x] for x in state_names]
    positive = [(name, value) for name, value in zip(state_names, state_values) if value]
    fig, ax = plt.subplots(figsize=(9, 4.6), facecolor=BG)
    ax.set_facecolor(BG)
    ax.pie([x[1] for x in positive], labels=[x[0] for x in positive], autopct="%1.0f%%",
           startangle=90, colors=[STATUS[x[0]] for x in positive], pctdistance=0.78,
           wedgeprops={"width": 0.34, "edgecolor": BG, "linewidth": 2},
           textprops={"color": TEXT, "fontsize": 9})
    ax.text(0, 0.08, f"{analysis['overall_score']:.1f}", ha="center", color=SIGNAL, fontsize=28, fontweight="bold")
    ax.text(0, -0.18, "OVERALL", ha="center", color=MUTED, fontsize=9)
    ax.set_title("Status composition · proportion of 12 readings", color=TEXT, fontsize=15, pad=16)
    paths["status_pie"] = save(fig, folder, "career-status-pie")

    # Full score matrix with thresholds.
    fig, ax = plt.subplots(figsize=(11, 6.5), facecolor=BG)
    style(ax)
    y = np.arange(len(names))
    ax.barh(y, scores, color=[STATUS[x] for x in statuses], height=0.58, alpha=0.94)
    ax.set_yticks(y, [f"{name}  ·  {status}" for name, status in zip(names, statuses)])
    ax.invert_yaxis()
    ax.set_xlim(0, 100)
    ax.set_xticks([0, 25, 50, 70, 85, 100])
    for threshold, label in [(50, "WEAK"), (70, "NORMAL"), (85, "EXALTED")]:
        ax.axvline(threshold, color=MUTED, linestyle="--", linewidth=0.8, alpha=0.55)
        ax.text(threshold + 0.8, -0.8, label, color=MUTED, fontsize=7)
    ax.grid(axis="y", visible=False)
    for yi, value in zip(y, scores):
        ax.text(min(value + 1.2, 94), yi, f"{value:.1f}%", va="center", color=TEXT, fontsize=8)
    ax.set_title("Nakshatra score matrix · all readings against status thresholds", color=TEXT, fontsize=15, pad=20)
    paths["score_matrix"] = save(fig, folder, "career-score-matrix")

    # Category radar.
    values = [item["score"] for item in categories.values()]
    angles = np.linspace(0, 2 * np.pi, len(labels), endpoint=False).tolist()
    closed_angles = angles + angles[:1]
    closed_values = values + values[:1]
    fig = plt.figure(figsize=(9, 5.4), facecolor=BG)
    ax = fig.add_subplot(111, polar=True)
    ax.set_facecolor(BG)
    ax.plot(closed_angles, closed_values, color=SIGNAL, linewidth=2.4, marker="o")
    ax.fill(closed_angles, closed_values, color=SIGNAL, alpha=0.18)
    ax.set_xticks(angles, labels, color=TEXT, fontsize=9)
    ax.set_ylim(0, 100)
    ax.set_yticks([25, 50, 75, 100], ["25", "50", "75", "100"], color=MUTED, fontsize=7)
    ax.grid(color=GRID, alpha=0.8)
    ax.spines["polar"].set_color(GRID)
    for angle, value in zip(angles, values):
        ax.text(angle, min(value + 10, 105), f"{value:.1f}%", color=SIGNAL, ha="center", fontsize=8)
    ax.set_title("Career category signature · five-axis balance", color=TEXT, fontsize=15, pad=24)
    paths["category_radar"] = save(fig, folder, "career-category-radar")

    # Category member small multiples.
    fig, axes = plt.subplots(1, 5, figsize=(14, 4.6), facecolor=BG)
    for ax, (key, item) in zip(axes, categories.items()):
        style(ax)
        members = [point for point in points if point["nakshatra"] in item["nakshatras"]]
        member_names = [textwrap.fill(x["nakshatra"], 12) for x in members]
        member_scores = [x["score"] for x in members]
        ax.bar(np.arange(len(members)), member_scores,
               color=[STATUS[x["status"]] for x in members], width=0.58)
        ax.set_xticks(np.arange(len(members)), member_names, rotation=38, ha="right", fontsize=7)
        ax.set_ylim(0, 100)
        ax.set_yticks([0, 50, 100])
        ax.set_title(f"{key.title()}\n{item['score']:.1f}%", color=TEXT, fontsize=10)
        ax.grid(axis="x", visible=False)
    fig.suptitle("Category anatomy · every member reading", color=TEXT, fontsize=15, y=1.02)
    paths["category_small_multiples"] = save(fig, folder, "career-category-small-multiples")

    # Concern current-to-target gaps.
    concerns = report["section6_areas_of_concern"]["priority_list"]
    if concerns:
        fig, ax = plt.subplots(figsize=(11, 5.5), facecolor=BG)
        style(ax)
        y = np.arange(len(concerns))
        current = [x["current_score"] for x in concerns]
        target = [x["target_score"] for x in concerns]
        ax.barh(y + 0.17, target, height=0.28, color=GRID, label="Target")
        ax.barh(y - 0.17, current, height=0.28, color=[STATUS[x["status"]] for x in concerns], label="Current")
        ax.set_yticks(y, [x["nakshatra"] for x in concerns])
        ax.invert_yaxis()
        ax.set_xlim(0, 100)
        ax.grid(axis="y", visible=False)
        for yi, now, goal in zip(y, current, target):
            ax.text(now + 1, yi - 0.17, f"{now:.1f}%", color=TEXT, va="center", fontsize=8)
            ax.text(goal + 1, yi + 0.17, f"{goal}%", color=MUTED, va="center", fontsize=8)
        ax.legend(facecolor=PANEL, edgecolor=GRID, labelcolor=TEXT, loc="lower right")
        ax.set_title("Activation priority gaps · current reading versus target", color=TEXT, fontsize=15, pad=18)
        paths["concern_gaps"] = save(fig, folder, "career-concern-gaps")
    else:
        paths["concern_gaps"] = empty_figure("Activation priority gaps", "No priority concerns in this scan", folder, "career-concern-gaps")

    # Strength ladder.
    ranked = sorted(points, key=lambda x: x["score"], reverse=True)
    fig, ax = plt.subplots(figsize=(10, 4.8), facecolor=BG)
    style(ax)
    x = np.arange(len(ranked))
    values = [x["score"] for x in ranked]
    ax.vlines(x, 0, values, color=[STATUS[x["status"]] for x in ranked], linewidth=3, alpha=0.8)
    ax.scatter(x, values, s=95, color=[STATUS[x["status"]] for x in ranked], edgecolor=TEXT, linewidth=0.6, zorder=3)
    ax.set_xticks(x, [textwrap.fill(x["nakshatra"], 11) for x in ranked], rotation=35, ha="right")
    ax.set_ylim(0, 105)
    ax.grid(axis="x", visible=False)
    for xi, value in zip(x, values):
        ax.text(xi, value + 3, f"{value:.1f}", color=TEXT, ha="center", fontsize=7)
    ax.set_title("Strength ladder · strongest to weakest signal", color=TEXT, fontsize=15, pad=18)
    paths["strength_ladder"] = save(fig, folder, "career-strength-ladder")

    # Career alignment ranking.
    careers = report["section9_career_recommendations"]["top_5_careers"]
    fig, ax = plt.subplots(figsize=(10, 4.8), facecolor=BG)
    style(ax)
    y = np.arange(len(careers))
    values = [x["category_score"] for x in careers]
    ax.barh(y, values, color=[SIGNAL, CYAN, "#8B7CF6", WARN, FAIL], height=0.56)
    ax.set_yticks(y, [textwrap.fill(x["career"], 27) for x in careers])
    ax.invert_yaxis()
    ax.set_xlim(0, 100)
    ax.grid(axis="y", visible=False)
    for yi, value in zip(y, values):
        ax.text(min(value + 1.2, 94), yi, f"{value:.1f}%", color=TEXT, va="center", fontsize=8)
    ax.set_xlabel("Source-category alignment (%)", color=MUTED)
    ax.set_title("Top five career directions · ranked by category alignment", color=TEXT, fontsize=15, pad=18)
    paths["career_fit"] = save(fig, folder, "career-fit-ranking")

    # Root-cause counts by category.
    root = report["section11_root_cause"]["category_analysis"]
    if root:
        fig, ax = plt.subplots(figsize=(10, 4.8), facecolor=BG)
        style(ax)
        x = np.arange(len(root))
        blocked = [len(x["blocked_nakshatras"]) for x in root]
        weak = [len(x["weak_nakshatras"]) for x in root]
        ax.bar(x - 0.18, blocked, width=0.36, color=FAIL, label="Blocked")
        ax.bar(x + 0.18, weak, width=0.36, color=WARN, label="Weak")
        ax.set_xticks(x, [textwrap.fill(x["category"], 18) for x in root])
        ax.set_yticks(range(0, max(blocked + weak + [1]) + 2))
        ax.grid(axis="x", visible=False)
        ax.legend(facecolor=PANEL, edgecolor=GRID, labelcolor=TEXT)
        for xi, value in zip(x, blocked):
            ax.text(xi - 0.18, value + 0.08, str(value), color=TEXT, ha="center")
        for xi, value in zip(x, weak):
            ax.text(xi + 0.18, value + 0.08, str(value), color=TEXT, ha="center")
        ax.set_title("Root-cause matrix · blocked and weak members", color=TEXT, fontsize=15, pad=18)
        paths["root_cause"] = save(fig, folder, "career-root-cause-matrix")
    else:
        paths["root_cause"] = empty_figure("Root-cause matrix", "No category root-cause pattern generated", folder, "career-root-cause-matrix")

    # Three-month activation roadmap.
    activation = report["section12_activation_plan"]
    fig, ax = plt.subplots(figsize=(11, 4.6), facecolor=BG)
    style(ax)
    month_names = list(activation)
    counts = [len(plan["protocol"]) for plan in activation.values()]
    bars = ax.bar([f"MONTH {i + 1}" for i in range(3)], counts, color=[SIGNAL, CYAN, "#8B7CF6"], width=0.48)
    ax.set_ylim(0, max(counts + [1]) + 1)
    ax.set_ylabel("Protocol actions", color=MUTED)
    ax.grid(axis="x", visible=False)
    for bar, count, plan in zip(bars, counts, activation.values()):
        ax.text(bar.get_x() + bar.get_width() / 2, count + 0.12, str(count), color=TEXT, ha="center", fontweight="bold")
        ax.text(bar.get_x() + bar.get_width() / 2, -0.65, textwrap.fill(plan["focus"], 24), color=MUTED, ha="center", fontsize=8)
    ax.set_title("90-day activation load · protocol actions by month", color=TEXT, fontsize=15, pad=18)
    paths["activation_roadmap"] = save(fig, folder, "career-activation-roadmap")

    # Daily-practice rhythm.
    practices = report["section13_daily_practices"]
    practice_labels = ["Morning", "Workday", "Evening", "Weekly"]
    practice_keys = ["morning_ritual", "workday_integration", "evening_review", "weekly_review"]
    practice_counts = [len(practices[key]) for key in practice_keys]
    fig, ax = plt.subplots(figsize=(10, 4.4), facecolor=BG)
    style(ax)
    bars = ax.bar(practice_labels, practice_counts, color=[SIGNAL, CYAN, "#8B7CF6", "#4FC3A1"], width=0.52)
    ax.set_ylim(0, max(practice_counts) + 1)
    ax.set_ylabel("Practices / reflection prompts", color=MUTED)
    ax.grid(axis="x", visible=False)
    for bar, value in zip(bars, practice_counts):
        ax.text(bar.get_x() + bar.get_width() / 2, value + 0.1, str(value), color=TEXT, ha="center", fontweight="bold")
    ax.set_title("Practice rhythm · daily and weekly integration", color=TEXT, fontsize=15, pad=18)
    paths["practice_rhythm"] = save(fig, folder, "career-practice-rhythm")

    # Do / don't composition.
    dos = len(report["section10_dos_donts"]["dos"])
    donts = len(report["section10_dos_donts"]["donts"])
    fig, ax = plt.subplots(figsize=(9, 4.4), facecolor=BG)
    ax.set_facecolor(BG)
    ax.pie([dos, donts], labels=[f"DO · {dos}", f"DON'T · {donts}"], autopct="%1.0f%%", startangle=90,
           colors=[CYAN, FAIL], wedgeprops={"width": 0.38, "edgecolor": BG, "linewidth": 2},
           textprops={"color": TEXT, "fontsize": 10})
    ax.text(0, 0, str(dos + donts), ha="center", va="center", color=TEXT, fontsize=27, fontweight="bold")
    ax.set_title("Behavioral guardrails · generated action balance", color=TEXT, fontsize=15, pad=16)
    paths["practice_balance"] = save(fig, folder, "career-practice-balance")

    # Seven-stage transformation path.
    timeline = report["section14_transformation_timeline"]
    fig, ax = plt.subplots(figsize=(12, 4.4), facecolor=BG)
    ax.set_facecolor(BG)
    ax.axis("off")
    x = np.linspace(0.06, 0.94, len(timeline))
    ax.plot(x, [0.56] * len(x), color=GRID, linewidth=4, transform=ax.transAxes)
    ax.scatter(x, [0.56] * len(x), s=420, color=[SIGNAL, CYAN, "#8B7CF6", WARN, "#4FC3A1", CYAN, SIGNAL],
               edgecolor=TEXT, linewidth=0.8, transform=ax.transAxes, zorder=3)
    for index, (xi, item) in enumerate(zip(x, timeline), 1):
        ax.text(xi, 0.56, f"{index:02d}", color=BG, ha="center", va="center", fontweight="bold", transform=ax.transAxes)
        ax.text(xi, 0.80, item["timeline"], color=TEXT, ha="center", fontsize=9, transform=ax.transAxes)
        ax.text(xi, 0.25, textwrap.fill(item["expectation"].split(" - ")[0], 14), color=MUTED,
                ha="center", fontsize=8, transform=ax.transAxes)
    ax.set_title("Transformation path · seven visual milestones", color=TEXT, fontsize=15, pad=18)
    paths["transformation_path"] = save(fig, folder, "career-transformation-path")

    # Explicit target trajectory from Section 15, not observed outcomes.
    baseline = analysis["overall_score"]
    targets = [baseline, min(100, baseline * 1.2), min(100, baseline * 1.3)]
    fig, ax = plt.subplots(figsize=(10, 4.6), facecolor=BG)
    style(ax)
    x = np.arange(3)
    ax.plot(x, targets, color=SIGNAL, linewidth=2.8, marker="o", markersize=10)
    ax.fill_between(x, targets, color=SIGNAL, alpha=0.12)
    ax.set_xticks(x, ["BASELINE", "MONTH 2 TARGET", "MONTH 3 TARGET"])
    ax.set_ylim(0, 105)
    ax.grid(axis="x", visible=False)
    for xi, value in zip(x, targets):
        ax.text(xi, value + 4, f"{value:.1f}%", color=TEXT, ha="center", fontweight="bold")
    ax.set_title("Success trajectory · stated improvement targets, not measured results", color=TEXT, fontsize=14, pad=18)
    paths["target_trajectory"] = save(fig, folder, "career-target-trajectory")
