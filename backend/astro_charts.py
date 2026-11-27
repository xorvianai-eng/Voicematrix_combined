"""Matplotlib chart images (cosmic dark theme) embedded into the astro/health PDFs."""
import io

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from reportlab.platypus import Image as RLImage

BG = "#0C1017"
GRID = "#1b2431"
TXT = "#F8FAFC"
MUT = "#94A3B8"

STATUS_HEX = {
    "EXALTED": "#FBBF24", "STRONG": "#FBBF24", "NORMAL": "#22D3EE", "AFFLICTED": "#F59E0B",
    "WEAK": "#F87171", "MALEFIC": "#EF4444", "DEPLETED": "#B91C1C", "INACTIVE": "#64748B",
    "MISSING": "#334155",
}


def _score_color(v):
    return "#FBBF24" if v >= 70 else "#22D3EE" if v >= 50 else "#F59E0B" if v >= 20 else "#EF4444"


def _flow(fig, w_in, h_in):
    buf = io.BytesIO()
    fig.savefig(buf, format="png", dpi=150, bbox_inches="tight", facecolor=BG)
    plt.close(fig)
    buf.seek(0)
    return RLImage(buf, width=w_in * 72, height=h_in * 72)


def gauge(score):
    score = max(0, min(100, round(score)))
    col = _score_color(score)
    fig, ax = plt.subplots(figsize=(2.1, 2.1), facecolor=BG)
    ax.pie([score, 100 - score], startangle=90, counterclock=False,
           colors=[col, "#1b2431"], wedgeprops={"width": 0.3, "edgecolor": BG})
    ax.text(0, 0.05, f"{score}", ha="center", va="center", fontsize=30, color=col, fontweight="bold")
    ax.text(0, -0.42, "/ 100", ha="center", va="center", fontsize=9, color=MUT)
    ax.set(aspect="equal")
    return _flow(fig, 1.85, 1.85)


def spectrum(labels, scores, color="#22D3EE"):
    fig, ax = plt.subplots(figsize=(6.4, 2.3), facecolor=BG)
    ax.set_facecolor(BG)
    x = range(len(labels))
    ax.fill_between(list(x), scores, color=color, alpha=0.28, zorder=2)
    ax.plot(list(x), scores, color=color, lw=2.2, marker="o", ms=3.5, zorder=3)
    ax.set_xticks(list(x))
    ax.set_xticklabels(labels, fontsize=7.5, color=TXT, rotation=35 if len(labels) > 9 else 0,
                       ha="right" if len(labels) > 9 else "center")
    ax.set_ylim(0, 100)
    ax.tick_params(axis="y", labelsize=8, colors=MUT)
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    ax.spines["left"].set_color(GRID)
    ax.spines["bottom"].set_color(GRID)
    ax.grid(axis="y", color=GRID, alpha=0.5, zorder=0)
    return _flow(fig, 6.4, 2.3)


def hbar(labels, scores, statuses, title=""):
    n = len(labels)
    h = max(1.4, 0.34 * n + 0.5)
    fig, ax = plt.subplots(figsize=(6.4, h), facecolor=BG)
    ax.set_facecolor(BG)
    colors = [STATUS_HEX.get(str(s).upper(), "#22D3EE") for s in statuses]
    y = range(n)
    ax.barh(list(y), scores, color=colors, height=0.62, zorder=3)
    ax.set_yticks(list(y))
    ax.set_yticklabels(labels, fontsize=9, color=TXT)
    ax.invert_yaxis()
    ax.set_xlim(0, 100)
    ax.set_xticks([0, 25, 50, 75, 100])
    ax.tick_params(axis="x", labelsize=8, colors=MUT)
    for s in ("top", "right", "left"):
        ax.spines[s].set_visible(False)
    ax.spines["bottom"].set_color(GRID)
    ax.grid(axis="x", color=GRID, alpha=0.5, zorder=0)
    for i, v in enumerate(scores):
        ax.text(min(v + 1.5, 99), i, f"{v}%", va="center", fontsize=8, color=TXT)
    if title:
        ax.set_title(title, fontsize=10, color=TXT, loc="left", pad=8)
    return _flow(fig, 6.4, h)


def vbar(labels, scores, statuses, title=""):
    n = len(labels)
    fig, ax = plt.subplots(figsize=(6.4, 2.6), facecolor=BG)
    ax.set_facecolor(BG)
    colors = [STATUS_HEX.get(str(s).upper(), "#22D3EE") for s in statuses]
    x = range(n)
    ax.bar(list(x), scores, color=colors, width=0.62, zorder=3)
    ax.set_xticks(list(x))
    ax.set_xticklabels(labels, fontsize=8, color=TXT, rotation=35, ha="right")
    ax.set_ylim(0, 100)
    ax.tick_params(axis="y", labelsize=8, colors=MUT)
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    ax.spines["left"].set_color(GRID)
    ax.spines["bottom"].set_color(GRID)
    ax.grid(axis="y", color=GRID, alpha=0.5, zorder=0)
    for i, v in enumerate(scores):
        ax.text(i, min(v + 1.5, 96), f"{v}", ha="center", fontsize=7.5, color=TXT)
    if title:
        ax.set_title(title, fontsize=10, color=TXT, loc="left", pad=8)
    return _flow(fig, 6.4, 2.6)
