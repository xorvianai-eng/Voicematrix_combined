"""Static Money Nakshatra charts (base set), including the 3D strength field."""
from __future__ import annotations
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from mpl_toolkits.mplot3d import Axes3D  # noqa: F401

BG = "#0A0B0D"; PANEL = "#121316"; GRID = "#262A31"
SIGNAL = "#FF9E40"; CYAN = "#5FA8C7"; WARN = "#D9A24A"; FAIL = "#D85C46"
TEXT = "#FBFBFB"; MUTED = "#9A9AAB"
STATUS = {"EXALTED": SIGNAL, "NORMAL": CYAN, "WEAK": WARN, "MALEFIC": FAIL, "INACTIVE": "#69707A"}
ELEMENT_COLORS = {"Water": CYAN, "Earth": "#4FC3A1", "Fire": SIGNAL, "Air": "#8B7CF6"}


def chart_style(ax):
    ax.set_facecolor(BG)
    ax.tick_params(colors=MUTED, labelsize=9)
    for spine in ax.spines.values():
        spine.set_color(GRID)
    ax.grid(color=GRID, linewidth=0.7, alpha=0.75)


def make_money_charts(report: dict, folder: Path) -> dict[str, Path]:
    folder.mkdir(parents=True, exist_ok=True)
    analysis = report["section3_analysis"]
    points = analysis["status_map"]
    names = [p["nakshatra"] for p in points]
    scores = [p["score"] for p in points]
    paths: dict[str, Path] = {}

    # Overall ring + status breakdown
    overall = analysis["overall_score"]
    fig = plt.figure(figsize=(10, 4.8), facecolor=BG)
    left = fig.add_axes([0.04, 0.06, 0.39, 0.82]); left.set_facecolor(BG)
    left.pie([overall, 100 - overall], startangle=90, counterclock=False,
             colors=[SIGNAL, "#1e293b"], wedgeprops={"width": 0.19, "edgecolor": BG})
    left.text(0, 0.08, f"{overall:.1f}", ha="center", va="center", color=SIGNAL, fontsize=44, fontweight="bold")
    left.text(0, -0.25, "MONEY SCORE / 100", ha="center", color=MUTED, fontsize=10)
    left.set_title("Composite money frequency", color=TEXT, fontsize=15, pad=18)
    right = fig.add_axes([0.56, 0.16, 0.38, 0.64]); chart_style(right)
    statuses = ["EXALTED", "NORMAL", "WEAK", "MALEFIC", "INACTIVE"]
    values = [analysis["status_breakdown"].get(s, 0) for s in statuses]
    bars = right.barh(statuses, values, color=[STATUS[s] for s in statuses], height=0.52)
    right.invert_yaxis(); right.set_xlim(0, 8)
    right.set_xlabel("Number of Nakshatras", color=MUTED, fontsize=9)
    right.set_title("Status distribution", color=TEXT, fontsize=15, pad=18)
    right.grid(axis="y", visible=False)
    for bar, value in zip(bars, values):
        right.text(value + 0.16, bar.get_y() + bar.get_height() / 2, str(value), va="center", color=TEXT)
    fig.savefig(folder / "money-overall.png", dpi=180, facecolor=BG, bbox_inches="tight")
    plt.close(fig)
    paths["overall"] = folder / "money-overall.png"

    # Distribution (line)
    fig, ax = plt.subplots(figsize=(11, 5.2), facecolor=BG); chart_style(ax)
    x = np.arange(len(names))
    ax.fill_between(x, scores, color=SIGNAL, alpha=0.14)
    ax.plot(x, scores, color=SIGNAL, linewidth=2.3, marker="o", markersize=5)
    ax.set_xticks(x, names, rotation=36, ha="right")
    ax.set_ylim(0, 105); ax.set_yticks([0, 25, 50, 75, 100])
    ax.set_ylabel("Relative strength (%)", color=MUTED)
    ax.set_title("Money Nakshatra signal distribution", color=TEXT, fontsize=15, pad=16)
    fig.savefig(folder / "money-distribution.png", dpi=180, facecolor=BG, bbox_inches="tight")
    plt.close(fig)
    paths["distribution"] = folder / "money-distribution.png"

    # Spectrum 3D
    fig = plt.figure(figsize=(11, 6.2), facecolor=BG)
    ax = fig.add_subplot(111, projection="3d"); ax.set_facecolor(BG)
    xpos = np.arange(len(names)); ypos = np.zeros(len(names))
    ax.bar3d(xpos, ypos, np.zeros(len(names)), np.full(len(names), 0.56), np.full(len(names), 0.56),
             np.array(scores), color=[STATUS[p["status"]] for p in points], shade=True, alpha=0.94)
    ax.set_xticks(xpos + 0.28, names, fontsize=7, rotation=25)
    ax.set_yticks([]); ax.set_zlim(0, 100)
    ax.set_zlabel("Strength (%)", color=MUTED, fontsize=9)
    ax.tick_params(colors=MUTED, labelsize=8); ax.view_init(elev=25, azim=-61)
    ax.set_title("Three-dimensional Money Nakshatra strength field", color=TEXT, fontsize=15, pad=18)
    for pane in (ax.xaxis.pane, ax.yaxis.pane, ax.zaxis.pane):
        pane.fill = False; pane.set_edgecolor(GRID)
    ax.grid(color=GRID, alpha=0.5)
    fig.savefig(folder / "money-spectrum-3d.png", dpi=180, facecolor=BG, bbox_inches="tight")
    plt.close(fig)
    paths["spectrum"] = folder / "money-spectrum-3d.png"

    # Element balance (Money's "categories" equivalent)
    mapping = (report.get("appendix") or {}).get("complete_mapping") or []
    element_of = {m.get("nakshatra"): m.get("element", "Earth") for m in mapping if isinstance(m, dict)}
    elem_scores: dict[str, list[float]] = {}
    for item in points:
        el = element_of.get(item["nakshatra"], "Earth")
        elem_scores.setdefault(el, []).append(item["score"])
    elem_labels = list(elem_scores.keys())
    elem_avgs = [round(sum(v) / len(v), 1) for v in elem_scores.values()]
    fig, ax = plt.subplots(figsize=(10, 4.8), facecolor=BG); chart_style(ax)
    y = np.arange(len(elem_labels))
    bars = ax.barh(y, elem_avgs, color=[ELEMENT_COLORS.get(e, CYAN) for e in elem_labels], height=0.56)
    ax.set_yticks(y, elem_labels); ax.invert_yaxis()
    ax.set_xlim(0, 100); ax.set_xticks([0, 25, 50, 75, 100])
    ax.set_xlabel("Average element score (%)", color=MUTED)
    ax.set_title("Element balance across Money Nakshatras", color=TEXT, fontsize=15, pad=16)
    ax.grid(axis="y", visible=False)
    for bar, value in zip(bars, elem_avgs):
        ax.text(min(value + 1.2, 94), bar.get_y() + bar.get_height() / 2, f"{value:.1f}%", va="center", color=TEXT, fontsize=8)
    fig.savefig(folder / "money-element-balance.png", dpi=180, facecolor=BG, bbox_inches="tight")
    plt.close(fig)
    paths["categories"] = folder / "money-element-balance.png"

    try:
        from .render_money_visual_charts import make_additional_money_charts
    except ImportError:
        from render_money_visual_charts import make_additional_money_charts
    make_additional_money_charts(report, folder, paths)
    return paths