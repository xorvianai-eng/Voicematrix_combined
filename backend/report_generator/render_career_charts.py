"""Static career-report charts, including the preserved 3D Nakshatra field."""
from __future__ import annotations

from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from mpl_toolkits.mplot3d import Axes3D  # noqa: F401

BG = "#0A0B0D"
GOLD = "#FF9E40"
MINT = "#5FA8C7"
ORANGE = "#D9A24A"
CORAL = "#D85C46"
MUTED = "#9A9AAB"
STATUS_COLORS = {"EXALTED": GOLD, "NORMAL": MINT, "WEAK": ORANGE, "MALEFIC": CORAL, "INACTIVE": MUTED}


def chart_style(ax):
    ax.set_facecolor(BG)
    ax.tick_params(colors=MUTED, labelsize=9)
    for spine in ax.spines.values():
        spine.set_color("#334155")
    ax.grid(color="#1e293b", linewidth=0.7, alpha=0.75)


def make_career_charts(report: dict, folder: Path) -> dict[str, Path]:
    folder.mkdir(parents=True, exist_ok=True)
    analysis = report["section4_analysis"]
    points = analysis["status_map"]
    names = [item["nakshatra"] for item in points]
    scores = [item["score"] for item in points]
    paths: dict[str, Path] = {}

    overall = analysis["overall_score"]
    fig = plt.figure(figsize=(10, 4.8), facecolor=BG)
    left = fig.add_axes([0.04, 0.06, 0.39, 0.82])
    left.set_facecolor(BG)
    left.pie([overall, 100 - overall], startangle=90, counterclock=False,
             colors=[GOLD, "#1e293b"], wedgeprops={"width": 0.19, "edgecolor": BG})
    left.text(0, 0.08, f"{overall:.1f}", ha="center", va="center", color=GOLD, fontsize=44, fontweight="bold")
    left.text(0, -0.25, "CAREER SCORE / 100", ha="center", color=MUTED, fontsize=10)
    left.set_title("Composite career frequency", color="#f8fafc", fontsize=15, pad=18)
    right = fig.add_axes([0.56, 0.16, 0.38, 0.64])
    chart_style(right)
    statuses = ["EXALTED", "NORMAL", "WEAK", "MALEFIC", "INACTIVE"]
    values = [analysis["status_breakdown"][status] for status in statuses]
    bars = right.barh(statuses, values, color=[STATUS_COLORS[x] for x in statuses], height=0.52)
    right.invert_yaxis()
    right.set_xlim(0, 12)
    right.set_xlabel("Number of Nakshatras", color=MUTED, fontsize=9)
    right.set_title("Status distribution", color="#f8fafc", fontsize=15, pad=18)
    right.grid(axis="y", visible=False)
    for bar, value in zip(bars, values):
        right.text(value + 0.16, bar.get_y() + bar.get_height() / 2, str(value), va="center", color="#f8fafc")
    fig.savefig(folder / "career-overall.png", dpi=180, facecolor=BG, bbox_inches="tight")
    plt.close(fig)
    paths["overall"] = folder / "career-overall.png"

    fig, ax = plt.subplots(figsize=(11, 5.2), facecolor=BG)
    chart_style(ax)
    x = np.arange(len(names))
    ax.fill_between(x, scores, color=GOLD, alpha=0.14)
    ax.plot(x, scores, color=GOLD, linewidth=2.3, marker="o", markersize=5)
    ax.set_xticks(x, names, rotation=36, ha="right")
    ax.set_ylim(0, 105)
    ax.set_yticks([0, 25, 50, 75, 100])
    ax.set_ylabel("Relative strength (%)", color=MUTED)
    ax.set_title("Career Nakshatra signal distribution", color="#f8fafc", fontsize=15, pad=16)
    fig.savefig(folder / "career-distribution.png", dpi=180, facecolor=BG, bbox_inches="tight")
    plt.close(fig)
    paths["distribution"] = folder / "career-distribution.png"

    fig = plt.figure(figsize=(11, 6.2), facecolor=BG)
    ax = fig.add_subplot(111, projection="3d")
    ax.set_facecolor(BG)
    xpos = np.arange(len(names))
    ypos = np.zeros(len(names))
    ax.bar3d(xpos, ypos, np.zeros(len(names)), np.full(len(names), 0.56), np.full(len(names), 0.56),
             np.array(scores), color=[STATUS_COLORS[item["status"]] for item in points], shade=True, alpha=0.94)
    ax.set_xticks(xpos + 0.28, names, fontsize=7, rotation=25)
    ax.set_yticks([])
    ax.set_zlim(0, 100)
    ax.set_zlabel("Strength (%)", color=MUTED, fontsize=9)
    ax.tick_params(colors=MUTED, labelsize=8)
    ax.view_init(elev=25, azim=-61)
    ax.set_title("Three-dimensional Career Nakshatra strength field", color="#f8fafc", fontsize=15, pad=18)
    for pane in (ax.xaxis.pane, ax.yaxis.pane, ax.zaxis.pane):
        pane.fill = False
        pane.set_edgecolor("#334155")
    ax.grid(color="#334155", alpha=0.5)
    fig.savefig(folder / "career-spectrum-3d.png", dpi=180, facecolor=BG, bbox_inches="tight")
    plt.close(fig)
    paths["spectrum"] = folder / "career-spectrum-3d.png"

    labels = []
    values = []
    for key, item in analysis["category_breakdown"].items():
        labels.append(key.title())
        values.append(item["score"])
    fig, ax = plt.subplots(figsize=(10, 4.8), facecolor=BG)
    chart_style(ax)
    y = np.arange(len(labels))
    bars = ax.barh(y, values, color=[GOLD if v >= 85 else MINT if v >= 70 else ORANGE if v >= 50 else CORAL for v in values], height=0.56)
    ax.set_yticks(y, labels)
    ax.invert_yaxis()
    ax.set_xlim(0, 100)
    ax.set_xticks([0, 25, 50, 75, 100])
    ax.set_xlabel("Average category score (%)", color=MUTED)
    ax.set_title("Five career category averages", color="#f8fafc", fontsize=15, pad=16)
    ax.grid(axis="y", visible=False)
    for bar, value in zip(bars, values):
        ax.text(min(value + 1.2, 94), bar.get_y() + bar.get_height() / 2, f"{value:.1f}%", va="center", color="#f8fafc", fontsize=8)
    fig.savefig(folder / "career-categories.png", dpi=180, facecolor=BG, bbox_inches="tight")
    plt.close(fig)
    paths["categories"] = folder / "career-categories.png"
    try:
        from .render_career_visual_charts import make_additional_career_charts
    except ImportError:
        from render_career_visual_charts import make_additional_career_charts
    make_additional_career_charts(report, folder, paths)
    return paths
