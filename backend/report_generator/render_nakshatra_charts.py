"""Static Nakshatra charts (base set), including the 3D strength field."""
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
STATUS = {"EXALTED": SIGNAL, "NORMAL": CYAN, "MALEFIC": FAIL, "INACTIVE": "#69707A", "WEAK": WARN}


def chart_style(ax):
    ax.set_facecolor(BG)
    ax.tick_params(colors=MUTED, labelsize=9)
    for spine in ax.spines.values():
        spine.set_color(GRID)
    ax.grid(color=GRID, linewidth=0.7, alpha=0.75)


def make_nakshatra_charts(report: dict, folder: Path) -> dict[str, Path]:
    folder.mkdir(parents=True, exist_ok=True)
    exec_summary = report.get("executive_summary", {}) or {}
    profile = report.get("profile_at_a_glance", []) or []
    names = [p.get("nakshatra", "") for p in profile]
    scores = [float(p.get("score", 0)) for p in profile]
    statuses = [p.get("status", "INACTIVE") for p in profile]
    paths: dict[str, Path] = {}

    overall = float(exec_summary.get("overall_score", 0))
    breakdown = exec_summary.get("breakdown", {}) or {}
    states = ["EXALTED", "NORMAL", "MALEFIC", "INACTIVE"]
    state_vals = [int(breakdown.get(s.lower(), 0)) for s in states]

    # 1) Overall ring + status breakdown
    fig = plt.figure(figsize=(10, 4.8), facecolor=BG)
    left = fig.add_axes([0.04, 0.06, 0.39, 0.82]); left.set_facecolor(BG)
    left.pie([overall, max(0, 100 - overall)], startangle=90, counterclock=False,
             colors=[SIGNAL, "#1e293b"], wedgeprops={"width": 0.19, "edgecolor": BG})
    left.text(0, 0.08, f"{overall:.1f}", ha="center", va="center", color=SIGNAL,
              fontsize=44, fontweight="bold")
    left.text(0, -0.25, "NAKSHATRA SCORE / 100", ha="center", color=MUTED, fontsize=10)
    left.set_title("Composite nakshatra score", color=TEXT, fontsize=15, pad=18)
    right = fig.add_axes([0.56, 0.16, 0.38, 0.64]); chart_style(right)
    bars = right.barh(states, state_vals, color=[STATUS[s] for s in states], height=0.52)
    right.invert_yaxis(); right.set_xlim(0, 27)
    right.set_xlabel("Number of Nakshatras", color=MUTED, fontsize=9)
    right.set_title("Status distribution", color=TEXT, fontsize=15, pad=18)
    right.grid(axis="y", visible=False)
    for bar, val in zip(bars, state_vals):
        right.text(val + 0.16, bar.get_y() + bar.get_height() / 2,
                   str(val), va="center", color=TEXT)
    fig.savefig(folder / "nakshatra-overall.png", dpi=180, facecolor=BG, bbox_inches="tight")
    plt.close(fig)
    paths["overall"] = folder / "nakshatra-overall.png"

    # 2) Distribution line
    fig, ax = plt.subplots(figsize=(13, 5.6), facecolor=BG); chart_style(ax)
    x = np.arange(len(names))
    ax.fill_between(x, scores, color=SIGNAL, alpha=0.14)
    ax.plot(x, scores, color=SIGNAL, linewidth=2.0, marker="o", markersize=4)
    ax.set_xticks(x, names, rotation=55, ha="right", fontsize=7)
    ax.set_ylim(0, 105); ax.set_yticks([0, 25, 50, 75, 100])
    ax.set_ylabel("Relative strength (%)", color=MUTED)
    ax.set_title("Nakshatra signal distribution", color=TEXT, fontsize=15, pad=16)
    fig.savefig(folder / "nakshatra-distribution.png", dpi=180, facecolor=BG, bbox_inches="tight")
    plt.close(fig)
    paths["distribution"] = folder / "nakshatra-distribution.png"

    # 3) 3D spectrum
    fig = plt.figure(figsize=(12, 6.6), facecolor=BG)
    ax = fig.add_subplot(111, projection="3d"); ax.set_facecolor(BG)
    xpos = np.arange(len(names)); ypos = np.zeros(len(names))
    ax.bar3d(xpos, ypos, np.zeros(len(names)),
             np.full(len(names), 0.55), np.full(len(names), 0.55),
             np.array(scores),
             color=[STATUS.get(s, CYAN) for s in statuses],
             shade=True, alpha=0.94)
    ax.set_xticks(xpos + 0.27, names, fontsize=6, rotation=25)
    ax.set_yticks([]); ax.set_zlim(0, 100)
    ax.set_zlabel("Strength (%)", color=MUTED, fontsize=9)
    ax.tick_params(colors=MUTED, labelsize=8); ax.view_init(elev=24, azim=-62)
    ax.set_title("Three-dimensional Nakshatra strength field", color=TEXT, fontsize=15, pad=18)
    for pane in (ax.xaxis.pane, ax.yaxis.pane, ax.zaxis.pane):
        pane.fill = False; pane.set_edgecolor(GRID)
    ax.grid(color=GRID, alpha=0.5)
    fig.savefig(folder / "nakshatra-spectrum-3d.png", dpi=180, facecolor=BG, bbox_inches="tight")
    plt.close(fig)
    paths["spectrum"] = folder / "nakshatra-spectrum-3d.png"

    # 4) Chakra balance (nakshatra's "categories" equivalent)
    chakra = report.get("chakra_balance", []) or []
    c_labels = [c.get("chakra", "") for c in chakra]
    c_vals = [float(c.get("score", 0)) for c in chakra]
    fig, ax = plt.subplots(figsize=(10, 4.8), facecolor=BG); chart_style(ax)
    y = np.arange(len(c_labels))
    bars = ax.barh(y, c_vals, color=[SIGNAL if v >= 70 else CYAN if v >= 40 else WARN if v >= 20 else FAIL for v in c_vals], height=0.56)
    ax.set_yticks(y, c_labels); ax.invert_yaxis()
    ax.set_xlim(0, 100); ax.set_xticks([0, 25, 50, 75, 100])
    ax.set_xlabel("Chakra score (%)", color=MUTED)
    ax.set_title("Chakra balance across 27 Nakshatras", color=TEXT, fontsize=15, pad=16)
    ax.grid(axis="y", visible=False)
    for bar, val in zip(bars, c_vals):
        ax.text(min(val + 1.2, 94), bar.get_y() + bar.get_height() / 2,
                f"{val:.1f}%", va="center", color=TEXT, fontsize=8)
    fig.savefig(folder / "nakshatra-chakra-balance.png", dpi=180, facecolor=BG, bbox_inches="tight")
    plt.close(fig)
    paths["categories"] = folder / "nakshatra-chakra-balance.png"

    try:
        from .render_nakshatra_visual_charts import make_additional_nakshatra_charts
    except ImportError:
        from render_nakshatra_visual_charts import make_additional_nakshatra_charts
    make_additional_nakshatra_charts(report, folder, paths)
    return paths