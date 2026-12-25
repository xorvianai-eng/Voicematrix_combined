"""Premium chart library shared by Planetary, Money, and Relationship PDFs."""
from pathlib import Path
import textwrap
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

from premium_report import analysis, categories, concerns, points

BG = "#0A0B0D"
PANEL = "#121316"
GRID = "#262A31"
TEXT = "#FBFBFB"
MUTED = "#9A9AAB"
ORANGE = "#FF9E40"
CYAN = "#5FA8C7"
RED = "#D85C46"
STATUS = {"EXALTED": "#FF9E40", "STRONG": "#FF9E40", "NORMAL": "#5FA8C7", "AFFLICTED": "#D9A24A", "WEAK": "#D9A24A", "MALEFIC": "#D85C46", "DEPLETED": "#B91C1C", "INACTIVE": "#64748B"}


def color(status):
    return STATUS.get(str(status).upper(), CYAN)


def style_ax(ax):
    ax.set_facecolor(BG)
    ax.tick_params(colors=MUTED, labelsize=8)
    for spine in ax.spines.values():
        spine.set_visible(False)
    ax.grid(color=GRID, linewidth=0.7, alpha=0.75)
    ax.set_axisbelow(True)


def save(fig, path):
    fig.patch.set_facecolor(BG)
    fig.savefig(path, dpi=165, bbox_inches="tight", facecolor=BG)
    plt.close(fig)


def title(ax, text):
    ax.set_title(text, color=TEXT, fontsize=12, fontweight="bold", pad=14)


def overview_chart(report, kind, path):
    summary = analysis(kind, report)
    statuses = summary["status_breakdown"]
    fig, (left, right) = plt.subplots(1, 2, figsize=(10.5, 4.3), gridspec_kw={"width_ratios": [1, 1.35]})
    score = summary["overall_score"]
    left.pie([score, max(0, 100 - score)], startangle=90, counterclock=False, colors=[ORANGE, GRID], wedgeprops={"width": 0.18, "edgecolor": BG})
    left.text(0, 0.06, f"{score:.1f}", ha="center", va="center", color=ORANGE, fontsize=29, fontweight="bold")
    left.text(0, -0.25, "COMPOSITE SCORE / 100", ha="center", color=MUTED, fontsize=8)
    left.set_facecolor(BG)
    names = list(statuses)
    values = [statuses[name] for name in names]
    y = np.arange(len(names))
    style_ax(right)
    right.barh(y, values, color=[color(name) for name in names], height=0.56)
    right.set_yticks(y, names)
    right.set_xlim(0, max(12, max(values or [0]) + 2))
    right.invert_yaxis()
    right.set_xlabel("Number of readings", color=MUTED, fontsize=8)
    title(right, "Status distribution")
    for index, value in enumerate(values):
        right.text(value + 0.15, index, str(value), va="center", color=TEXT, fontsize=8)
    fig.subplots_adjust(wspace=0.35)
    save(fig, path)


def spectrum_chart(report, kind, path):
    data = points(kind, report)
    fig, ax = plt.subplots(figsize=(10.5, 4.5))
    style_ax(ax)
    x = np.arange(len(data))
    values = [p["score"] for p in data]
    ax.plot(x, values, color=ORANGE, linewidth=2.2, marker="o", markersize=4)
    ax.fill_between(x, values, color=ORANGE, alpha=0.13)
    ax.set_ylim(0, 105)
    ax.set_xticks(x, [textwrap.shorten(p["name"], 18) for p in data], rotation=32, ha="right")
    ax.set_ylabel("Relative strength (%)", color=MUTED, fontsize=8)
    title(ax, "Signal distribution")
    save(fig, path)


def spectrum3d_chart(report, kind, path):
    data = points(kind, report)
    fig = plt.figure(figsize=(10.5, 5.5))
    ax = fig.add_subplot(111, projection="3d")
    ax.set_facecolor(BG)
    count = len(data)
    angles = np.linspace(0, 2 * np.pi, count, endpoint=False)
    radius = 3.6
    xs, ys = np.cos(angles) * radius, np.sin(angles) * radius
    heights = np.array([max(0.08, p["score"] / 22) for p in data])
    ax.bar3d(xs - 0.25, ys - 0.25, np.zeros(count), np.full(count, 0.5), np.full(count, 0.5), heights, color=[color(p["status"]) for p in data], alpha=0.92, shade=True)
    for x, y, height, point in zip(xs, ys, heights, data):
        ax.text(x, y, height + 0.15, textwrap.shorten(point["name"], 12), color=TEXT, fontsize=6.5, ha="center")
    ax.view_init(elev=27, azim=-52)
    ax.set_axis_off()
    ax.set_title("Three-dimensional strength field", color=TEXT, fontsize=12, pad=8)
    save(fig, path)


def status_pie_chart(report, kind, path):
    statuses = analysis(kind, report)["status_breakdown"]
    data = [(name, value) for name, value in statuses.items() if value > 0]
    fig, ax = plt.subplots(figsize=(8.5, 4.8))
    values = [value for _, value in data]
    ax.pie(values, startangle=90, counterclock=False, colors=[color(name) for name, _ in data], wedgeprops={"width": 0.28, "edgecolor": BG, "linewidth": 2})
    ax.text(0, 0.06, str(sum(values)), ha="center", color=TEXT, fontsize=28, fontweight="bold")
    ax.text(0, -0.22, "READINGS", ha="center", color=MUTED, fontsize=8)
    ax.legend([f"{name} · {value}" for name, value in data], loc="center left", bbox_to_anchor=(1.0, 0.5), frameon=False, labelcolor=TEXT, fontsize=9)
    ax.set_title("Status composition", color=TEXT, fontsize=12, fontweight="bold")
    save(fig, path)


def category_chart(report, kind, path):
    data = categories(kind, report)
    if len(data) < 2:
        return strength_chart(report, kind, path)
    data = sorted(data, key=lambda item: item["score"])
    fig, ax = plt.subplots(figsize=(10.5, max(4.2, len(data) * 0.58 + 1.8)))
    style_ax(ax)
    names = [item["label"] for item in data]
    values = [item["score"] for item in data]
    y = np.arange(len(data))
    ax.barh(y, values, color=ORANGE, height=0.58)
    ax.set_yticks(y, [textwrap.shorten(name, 20) for name in names])
    ax.set_xlim(0, 110)
    ax.set_xlabel("Average score", color=MUTED, fontsize=8)
    title(ax, "Category balance")
    for index, value in enumerate(values):
        ax.text(value + 1, index, f"{value:.1f}%", va="center", color=TEXT, fontsize=8)
    save(fig, path)


def radar_chart(report, kind, path):
    data = categories(kind, report)
    if len(data) < 3:
        return category_chart(report, kind, path)
    labels = [item["label"] for item in data]
    values = [item["score"] for item in data]
    angles = np.linspace(0, 2 * np.pi, len(data), endpoint=False).tolist()
    values += values[:1]
    angles += angles[:1]
    fig, ax = plt.subplots(figsize=(7.5, 6.2), subplot_kw={"projection": "polar"})
    ax.set_facecolor(BG)
    ax.plot(angles, values, color=ORANGE, linewidth=2)
    ax.fill(angles, values, color=ORANGE, alpha=0.18)
    ax.set_xticks(angles[:-1], [textwrap.shorten(label, 16) for label in labels], color=TEXT, fontsize=8)
    ax.set_ylim(0, 100)
    ax.set_yticks([25, 50, 75, 100], ["25", "50", "75", "100"], color=MUTED, fontsize=7)
    ax.grid(color=GRID)
    ax.spines["polar"].set_color(GRID)
    ax.set_title("Category signature", color=TEXT, fontsize=12, fontweight="bold", pad=22)
    save(fig, path)


def score_matrix_chart(report, kind, path):
    data = points(kind, report)
    fig, ax = plt.subplots(figsize=(11, 5.4))
    style_ax(ax)
    x = np.arange(len(data))
    values = [p["score"] for p in data]
    ax.bar(x, values, color=[color(p["status"]) for p in data], width=0.66)
    ax.axhline(85, color=ORANGE, linestyle="--", linewidth=0.8)
    ax.axhline(70, color=CYAN, linestyle="--", linewidth=0.8)
    ax.axhline(50, color=RED, linestyle="--", linewidth=0.8)
    ax.set_ylim(0, 110)
    ax.set_xticks(x, [textwrap.shorten(p["name"], 18) for p in data], rotation=32, ha="right")
    ax.set_ylabel("Score", color=MUTED, fontsize=8)
    title(ax, "Complete reading matrix · 50 / 70 / 85 thresholds")
    for index, value in enumerate(values):
        ax.text(index, value + 2, f"{value:.0f}", color=TEXT, fontsize=7, ha="center")
    save(fig, path)


def concern_chart(report, kind, path):
    data = concerns(kind, report)[:7]
    if not data:
        return strength_chart(report, kind, path)
    fig, ax = plt.subplots(figsize=(10.5, max(4.2, len(data) * 0.62 + 1.8)))
    style_ax(ax)
    y = np.arange(len(data))
    current = [float(item.get("current_score", 0)) for item in data]
    target = [float(item.get("target_score", 70)) for item in data]
    ax.barh(y + 0.18, current, height=0.3, color=RED, label="Current")
    ax.barh(y - 0.18, target, height=0.3, color=CYAN, label="Target")
    ax.set_yticks(y, [textwrap.shorten(item.get("nakshatra") or item.get("planet", "Priority"), 18) for item in data])
    ax.invert_yaxis()
    ax.set_xlim(0, 105)
    ax.legend(frameon=False, labelcolor=TEXT, fontsize=8)
    title(ax, "Activation priorities · current versus target")
    save(fig, path)


def strength_chart(report, kind, path):
    data = sorted(points(kind, report), key=lambda item: item["score"], reverse=True)[:10]
    data = list(reversed(data))
    fig, ax = plt.subplots(figsize=(10.5, max(4.5, len(data) * 0.52 + 1.8)))
    style_ax(ax)
    y = np.arange(len(data))
    values = [p["score"] for p in data]
    ax.barh(y, values, color=[color(p["status"]) for p in data], height=0.58)
    ax.set_yticks(y, [textwrap.shorten(p["name"], 19) for p in data])
    ax.set_xlim(0, 110)
    title(ax, "Strength ladder")
    for index, value in enumerate(values):
        ax.text(value + 1, index, f"{value:.1f}%", va="center", color=TEXT, fontsize=8)
    save(fig, path)


def trajectory_chart(report, kind, path):
    score = analysis(kind, report)["overall_score"]
    values = [score, min(100, round(score * 1.2, 1)), min(100, round(score * 1.3, 1))]
    labels = ["Measured baseline", "Month 2 target", "Month 3 target"]
    fig, ax = plt.subplots(figsize=(10.5, 4.2))
    style_ax(ax)
    x = np.arange(3)
    ax.plot(x, values, color=ORANGE, linewidth=2.4, marker="o", markersize=6)
    ax.fill_between(x, values, color=ORANGE, alpha=0.12)
    ax.set_ylim(0, 110)
    ax.set_xticks(x, labels)
    ax.set_ylabel("Score", color=MUTED, fontsize=8)
    title(ax, "Improvement trajectory · stated goals, not measured future results")
    for index, value in enumerate(values):
        ax.text(index, value + 4, f"{value:.1f}%", color=TEXT, fontsize=8, ha="center")
    save(fig, path)


def make_premium_charts(report, kind, folder):
    folder = Path(folder)
    folder.mkdir(parents=True, exist_ok=True)
    makers = {
        "overview": overview_chart,
        "spectrum": spectrum_chart,
        "spectrum3d": spectrum3d_chart,
        "status_pie": status_pie_chart,
        "categories": category_chart,
        "radar": radar_chart,
        "score_matrix": score_matrix_chart,
        "concerns": concern_chart,
        "strengths": strength_chart,
        "trajectory": trajectory_chart,
    }
    paths = {}
    for key, maker in makers.items():
        path = folder / f"{key}.png"
        maker(report, kind, path)
        paths[key] = str(path)
    return paths
