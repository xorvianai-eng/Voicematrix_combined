"""Static Planetary charts (base set), including the 3D strength field."""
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
STATUS = {
    "EXALTED": SIGNAL, "NORMAL": CYAN, "AFFLICTED": WARN,
    "WEAK": "#E8853A", "DEPLETED": FAIL,
}
ELEMENT_COLORS = {"Fire": SIGNAL, "Earth": "#4FC3A1", "Air": "#8B7CF6",
                  "Water": CYAN, "Space": "#B088D9"}


def chart_style(ax):
    ax.set_facecolor(BG)
    ax.tick_params(colors=MUTED, labelsize=9)
    for spine in ax.spines.values():
        spine.set_color(GRID)
    ax.grid(color=GRID, linewidth=0.7, alpha=0.75)


def make_planetary_charts(report: dict, folder: Path) -> dict[str, Path]:
    folder.mkdir(parents=True, exist_ok=True)
    summary = report.get("executive_summary", {}) or {}
    profile = report.get("profile_at_a_glance", []) or []
    names = [p.get("planet", "") for p in profile]
    scores = [float(p.get("score", 0)) for p in profile]
    statuses = [p.get("status", "WEAK") for p in profile]
    paths: dict[str, Path] = {}

    overall = float(summary.get("overall_score", 0))
    counts_raw = summary.get("planetary_health_summary", {}) or {}
    states = ["EXALTED", "NORMAL", "AFFLICTED", "WEAK", "DEPLETED"]
    state_vals = [int(counts_raw.get(s.lower(), counts_raw.get(s, 0))) for s in states]

    fig = plt.figure(figsize=(10, 4.8), facecolor=BG)
    left = fig.add_axes([0.04, 0.06, 0.39, 0.82]); left.set_facecolor(BG)
    left.pie([overall, max(0, 100 - overall)], startangle=90, counterclock=False,
             colors=[SIGNAL, "#1e293b"],
             wedgeprops={"width": 0.19, "edgecolor": BG})
    left.text(0, 0.08, f"{overall:.1f}", ha="center", va="center", color=SIGNAL,
              fontsize=44, fontweight="bold")
    left.text(0, -0.25, "VITALITY / 100", ha="center", color=MUTED, fontsize=10)
    left.set_title("Composite planetary vitality", color=TEXT, fontsize=15, pad=18)
    right = fig.add_axes([0.56, 0.16, 0.38, 0.64]); chart_style(right)
    bars = right.barh(states, state_vals, color=[STATUS[s] for s in states], height=0.52)
    right.invert_yaxis(); right.set_xlim(0, 9)
    right.set_xlabel("Number of planets", color=MUTED, fontsize=9)
    right.set_title("Status distribution", color=TEXT, fontsize=15, pad=18)
    right.grid(axis="y", visible=False)
    for bar, val in zip(bars, state_vals):
        right.text(val + 0.16, bar.get_y() + bar.get_height() / 2,
                   str(val), va="center", color=TEXT)
    fig.savefig(folder / "planetary-overall.png", dpi=180, facecolor=BG, bbox_inches="tight")
    plt.close(fig)
    paths["overall"] = folder / "planetary-overall.png"

    fig, ax = plt.subplots(figsize=(11, 5.2), facecolor=BG); chart_style(ax)
    x = np.arange(len(names))
    ax.fill_between(x, scores, color=SIGNAL, alpha=0.14)
    ax.plot(x, scores, color=SIGNAL, linewidth=2.3, marker="o", markersize=6)
    ax.set_xticks(x, names, rotation=36, ha="right")
    ax.set_ylim(0, 105); ax.set_yticks([0, 25, 50, 70, 85, 100])
    ax.set_ylabel("Relative strength (%)", color=MUTED)
    ax.set_title("Planetary signal distribution", color=TEXT, fontsize=15, pad=16)
    fig.savefig(folder / "planetary-distribution.png", dpi=180, facecolor=BG, bbox_inches="tight")
    plt.close(fig)
    paths["distribution"] = folder / "planetary-distribution.png"

    fig = plt.figure(figsize=(11, 6.2), facecolor=BG)
    ax = fig.add_subplot(111, projection="3d"); ax.set_facecolor(BG)
    xpos = np.arange(len(names)); ypos = np.zeros(len(names))
    ax.bar3d(xpos, ypos, np.zeros(len(names)),
             np.full(len(names), 0.56), np.full(len(names), 0.56),
             np.array(scores),
             color=[STATUS.get(s, CYAN) for s in statuses],
             shade=True, alpha=0.94)
    ax.set_xticks(xpos + 0.28, names, fontsize=7, rotation=25)
    ax.set_yticks([]); ax.set_zlim(0, 100)
    ax.set_zlabel("Strength (%)", color=MUTED, fontsize=9)
    ax.tick_params(colors=MUTED, labelsize=8); ax.view_init(elev=25, azim=-61)
    ax.set_title("Three-dimensional planetary strength field", color=TEXT, fontsize=15, pad=18)
    for pane in (ax.xaxis.pane, ax.yaxis.pane, ax.zaxis.pane):
        pane.fill = False; pane.set_edgecolor(GRID)
    ax.grid(color=GRID, alpha=0.5)
    fig.savefig(folder / "planetary-spectrum-3d.png", dpi=180, facecolor=BG, bbox_inches="tight")
    plt.close(fig)
    paths["spectrum"] = folder / "planetary-spectrum-3d.png"

    detailed = report.get("detailed_planets", []) or []
    elem_of = {d.get("planet"): d.get("element", "Space") for d in detailed if d.get("planet")}
    elem_scores: dict[str, list[float]] = {}
    for item in profile:
        el = elem_of.get(item.get("planet"), "Space") or "Space"
        elem_scores.setdefault(el, []).append(float(item.get("score", 0)))
    elem_labels = list(elem_scores.keys())
    elem_avgs = [round(sum(v) / len(v), 1) for v in elem_scores.values()]

    fig, ax = plt.subplots(figsize=(10, 4.8), facecolor=BG); chart_style(ax)
    y = np.arange(len(elem_labels))
    bars = ax.barh(y, elem_avgs, color=[ELEMENT_COLORS.get(e, CYAN) for e in elem_labels], height=0.56)
    ax.set_yticks(y, elem_labels); ax.invert_yaxis()
    ax.set_xlim(0, 100); ax.set_xticks([0, 25, 50, 75, 100])
    ax.set_xlabel("Average element score (%)", color=MUTED)
    ax.set_title("Element balance across planets", color=TEXT, fontsize=15, pad=16)
    ax.grid(axis="y", visible=False)
    for bar, val in zip(bars, elem_avgs):
        ax.text(min(val + 1.2, 94), bar.get_y() + bar.get_height() / 2,
                f"{val:.1f}%", va="center", color=TEXT, fontsize=8)
    fig.savefig(folder / "planetary-element-balance.png", dpi=180, facecolor=BG, bbox_inches="tight")
    plt.close(fig)
    paths["categories"] = folder / "planetary-element-balance.png"

    try:
        from .render_planetary_visual_charts import make_additional_planetary_charts
    except ImportError:
        from render_planetary_visual_charts import make_additional_planetary_charts
    make_additional_planetary_charts(report, folder, paths)
    return paths