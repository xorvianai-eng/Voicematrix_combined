"""Additional visual-first charts for the premium Nakshatra report."""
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
STATUS = {"EXALTED": SIGNAL, "NORMAL": CYAN, "MALEFIC": FAIL, "INACTIVE": "#69707A", "WEAK": WARN}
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


def make_additional_nakshatra_charts(report: dict, folder: Path, paths: dict[str, Path]) -> None:
    exec_summary = report.get("executive_summary", {}) or {}
    profile = report.get("profile_at_a_glance", []) or []
    detailed = report.get("detailed_nakshatras", []) or []
    names = [p.get("nakshatra", "") for p in profile]
    scores = [float(p.get("score", 0)) for p in profile]
    statuses = [p.get("status", "INACTIVE") for p in profile]

    # element map from detailed
    elem_of = {d.get("nakshatra"): d.get("element", "Space") for d in detailed if d.get("nakshatra")}
    elem_groups: dict[str, list] = {}
    for p in profile:
        el = elem_of.get(p.get("nakshatra"), "Space") or "Space"
        elem_groups.setdefault(el, []).append(p)
    elab = list(elem_groups.keys())
    elavgs = [round(sum(float(x.get("score", 0)) for x in members) / len(members), 1)
              for members in elem_groups.values()]

    # 1) Element pie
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
    ax.text(0, -0.20, "NAKSHATRAS", ha="center", color=MUTED, fontsize=9)
    ax.set_title("Nakshatra framework composition · member count by element",
                 color=TEXT, fontsize=15, pad=16)
    paths["element_pie"] = save(fig, folder, "nakshatra-element-pie")

    # 2) Element radar
    if len(elab) >= 3:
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
        ax.set_title("Nakshatra element signature · five-axis balance",
                     color=TEXT, fontsize=15, pad=24)
        paths["element_radar"] = save(fig, folder, "nakshatra-element-radar")
    else:
        paths["element_radar"] = empty_figure("Element signature",
                                              "Not enough elements for radar",
                                              folder, "nakshatra-element-radar")

    # 3) Status donut
    breakdown = exec_summary.get("breakdown", {}) or {}
    states = ["EXALTED", "NORMAL", "MALEFIC", "INACTIVE"]
    vals = [int(breakdown.get(s.lower(), 0)) for s in states]
    positive = [(s, v) for s, v in zip(states, vals) if v]
    fig, ax = plt.subplots(figsize=(9, 4.6), facecolor=BG); ax.set_facecolor(BG)
    if positive:
        ax.pie([x[1] for x in positive], labels=[x[0] for x in positive],
               autopct="%1.0f%%", startangle=90,
               colors=[STATUS[x[0]] for x in positive], pctdistance=0.78,
               wedgeprops={"width": 0.34, "edgecolor": BG, "linewidth": 2},
               textprops={"color": TEXT, "fontsize": 9})
    ax.text(0, 0.08, f"{float(exec_summary.get('overall_score', 0)):.1f}",
            ha="center", color=SIGNAL, fontsize=28, fontweight="bold")
    ax.text(0, -0.18, "OVERALL", ha="center", color=MUTED, fontsize=9)
    ax.set_title("Status composition · proportion of 27 readings",
                 color=TEXT, fontsize=15, pad=16)
    paths["status_pie"] = save(fig, folder, "nakshatra-status-pie")

    # 4) Full score matrix (27 rows — taller figure)
    fig, ax = plt.subplots(figsize=(11, 11), facecolor=BG); style(ax)
    y = np.arange(len(names))
    ax.barh(y, scores, color=[STATUS.get(s, CYAN) for s in statuses], height=0.62, alpha=0.94)
    ax.set_yticks(y, [f"{n}  ·  {s}" for n, s in zip(names, statuses)], fontsize=7)
    ax.invert_yaxis(); ax.set_xlim(0, 100)
    ax.set_xticks([0, 25, 50, 70, 85, 100])
    for threshold, label in [(50, "MALEFIC"), (70, "NORMAL"), (85, "EXALTED")]:
        ax.axvline(threshold, color=MUTED, linestyle="--", linewidth=0.7, alpha=0.55)
        ax.text(threshold + 0.6, -0.8, label, color=MUTED, fontsize=6)
    ax.grid(axis="y", visible=False)
    for yi, v in zip(y, scores):
        ax.text(min(v + 1.2, 94), yi, f"{v:.1f}%", va="center", color=TEXT, fontsize=7)
    ax.set_title("Nakshatra score matrix · all 27 readings against thresholds",
                 color=TEXT, fontsize=15, pad=20)
    paths["score_matrix"] = save(fig, folder, "nakshatra-score-matrix")

    # 5) Strength ladder (27 ranked)
    ranked = sorted(profile, key=lambda x: float(x.get("score", 0)), reverse=True)
    fig, ax = plt.subplots(figsize=(13, 5.4), facecolor=BG); style(ax)
    x = np.arange(len(ranked)); values = [float(r.get("score", 0)) for r in ranked]
    cols = [STATUS.get(r.get("status"), CYAN) for r in ranked]
    ax.vlines(x, 0, values, color=cols, linewidth=2.5, alpha=0.8)
    ax.scatter(x, values, s=70, color=cols, edgecolor=TEXT, linewidth=0.6, zorder=3)
    ax.set_xticks(x, [textwrap.fill(r.get("nakshatra", ""), 10) for r in ranked],
                  rotation=55, ha="right", fontsize=7)
    ax.set_ylim(0, 105); ax.grid(axis="x", visible=False)
    for xi, v in zip(x, values):
        ax.text(xi, v + 3, f"{v:.1f}", color=TEXT, ha="center", fontsize=6)
    ax.set_title("Strength ladder · strongest to weakest Nakshatra signal",
                 color=TEXT, fontsize=15, pad=18)
    paths["strength_ladder"] = save(fig, folder, "nakshatra-strength-ladder")

    # 6) Concern gaps
    concerns = (report.get("areas_of_concern", {}) or {}).get("list", []) or []
    if concerns:
        fig, ax = plt.subplots(figsize=(11, 5.5), facecolor=BG); style(ax)
        y = np.arange(len(concerns))
        cur = [float(c.get("score", c.get("current_score", 0))) for c in concerns]
        tgt = [70 for _ in concerns]
        ax.barh(y + 0.17, tgt, height=0.28, color=GRID, label="NORMAL target (70%)")
        ax.barh(y - 0.17, cur, height=0.28,
                color=[STATUS.get(c.get("status"), FAIL) for c in concerns], label="Current")
        ax.set_yticks(y, [c.get("nakshatra", "") for c in concerns]); ax.invert_yaxis()
        ax.set_xlim(0, 100); ax.grid(axis="y", visible=False)
        for yi, now, goal in zip(y, cur, tgt):
            ax.text(now + 1, yi - 0.17, f"{now:.1f}%", color=TEXT, va="center", fontsize=8)
            ax.text(goal + 1, yi + 0.17, f"{goal}%", color=MUTED, va="center", fontsize=8)
        ax.legend(facecolor=PANEL, edgecolor=GRID, labelcolor=TEXT, loc="lower right")
        ax.set_title("Activation priority gaps · current reading versus target",
                     color=TEXT, fontsize=15, pad=18)
        paths["concern_gaps"] = save(fig, folder, "nakshatra-concern-gaps")
    else:
        paths["concern_gaps"] = empty_figure("Activation priority gaps",
                                              "No priority concerns in this scan",
                                              folder, "nakshatra-concern-gaps")

    # 7) Chakra balance radar (7-axis)
    chakra = report.get("chakra_balance", []) or []
    if chakra:
        clabels = [c.get("chakra", "") for c in chakra]
        cvals = [float(c.get("score", 0)) for c in chakra]
        angles = np.linspace(0, 2 * np.pi, len(clabels), endpoint=False).tolist()
        ca = angles + angles[:1]; cv = cvals + cvals[:1]
        fig = plt.figure(figsize=(9, 6), facecolor=BG)
        ax = fig.add_subplot(111, polar=True); ax.set_facecolor(BG)
        ax.plot(ca, cv, color=CYAN, linewidth=2.4, marker="o")
        ax.fill(ca, cv, color=CYAN, alpha=0.18)
        ax.set_xticks(angles, clabels, color=TEXT, fontsize=9)
        ax.set_ylim(0, 100)
        ax.set_yticks([25, 50, 75, 100], ["25", "50", "75", "100"], color=MUTED, fontsize=7)
        ax.grid(color=GRID, alpha=0.8); ax.spines["polar"].set_color(GRID)
        for a, v in zip(angles, cvals):
            ax.text(a, min(v + 10, 105), f"{v:.1f}%", color=CYAN, ha="center", fontsize=7)
        ax.set_title("Chakra balance · seven-axis profile", color=TEXT, fontsize=15, pad=24)
        paths["chakra_radar"] = save(fig, folder, "nakshatra-chakra-radar")
    else:
        paths["chakra_radar"] = empty_figure("Chakra balance", "No chakra data",
                                              folder, "nakshatra-chakra-radar")

    # 8) Chakra bars (with status labels)
    if chakra:
        fig, ax = plt.subplots(figsize=(10, 4.8), facecolor=BG); style(ax)
        y = np.arange(len(chakra))
        vals = [float(c.get("score", 0)) for c in chakra]
        ax.barh(y, vals,
                color=[SIGNAL if v >= 70 else CYAN if v >= 40 else WARN if v >= 20 else FAIL for v in vals],
                height=0.56)
        ax.set_yticks(y, [c.get("chakra", "") for c in chakra]); ax.invert_yaxis()
        ax.set_xlim(0, 100); ax.grid(axis="y", visible=False)
        for yi, v in zip(y, vals):
            ax.text(min(v + 1.2, 94), yi, f"{v:.1f}%", va="center", color=TEXT, fontsize=8)
        ax.set_xlabel("Score (%)", color=MUTED)
        ax.set_title("Chakra balance · score per chakra", color=TEXT, fontsize=15, pad=18)
        paths["chakra_bars"] = save(fig, folder, "nakshatra-chakra-bars")
    else:
        paths["chakra_bars"] = empty_figure("Chakra balance", "No chakra data",
                                             folder, "nakshatra-chakra-bars")

    # 9) Elements balance (5 elements)
    elem_list = (report.get("elements_balance", {}) or {}).get("elements", []) or []
    if elem_list:
        fig, ax = plt.subplots(figsize=(10, 4.4), facecolor=BG); style(ax)
        labels = [e.get("element", "") for e in elem_list]
        vals = [float(e.get("score", 0)) for e in elem_list]
        bars = ax.bar(labels, vals,
                      color=[ELEMENT_COLORS.get(l, CYAN) for l in labels],
                      width=0.55)
        ax.set_ylim(0, 100); ax.set_ylabel("Average element score (%)", color=MUTED)
        ax.grid(axis="x", visible=False)
        for bar, v in zip(bars, vals):
            ax.text(bar.get_x() + bar.get_width() / 2, v + 1.5,
                    f"{v:.1f}%", color=TEXT, ha="center", fontweight="bold", fontsize=9)
        ax.set_title("Five-element balance", color=TEXT, fontsize=15, pad=16)
        paths["elements_bar"] = save(fig, folder, "nakshatra-elements-bar")
    else:
        paths["elements_bar"] = empty_figure("Elements balance", "No element data",
                                              folder, "nakshatra-elements-bar")

    # 10) Planetary summary (avg score per ruling planet — 9 bars)
    psum = (report.get("planetary_summary", {}) or {}).get("planet_scores", []) or []
    if psum:
        fig, ax = plt.subplots(figsize=(10, 5.2), facecolor=BG); style(ax)
        pnames = [p.get("planet", "") for p in psum]
        pavgs = [float(p.get("avg_score", 0)) for p in psum]
        y = np.arange(len(pnames))
        bars = ax.barh(y, pavgs,
                       color=[SIGNAL if v >= 70 else CYAN if v >= 40 else WARN if v >= 30 else FAIL for v in pavgs],
                       height=0.56)
        ax.set_yticks(y, pnames); ax.invert_yaxis()
        ax.set_xlim(0, 100); ax.grid(axis="y", visible=False)
        for bar, v in zip(bars, pavgs):
            ax.text(min(v + 1.2, 94), bar.get_y() + bar.get_height() / 2,
                    f"{v:.1f}", va="center", color=TEXT, fontsize=8)
        ax.set_xlabel("Average score (%)", color=MUTED)
        ax.set_title("Planetary summary · average score per ruling planet",
                     color=TEXT, fontsize=15, pad=18)
        paths["planetary_summary"] = save(fig, folder, "nakshatra-planetary-summary")
    else:
        paths["planetary_summary"] = empty_figure("Planetary summary", "No planet data",
                                                   folder, "nakshatra-planetary-summary")

    # 11) Emotional mapping — count per missing note
    emap = (report.get("emotional_mapping", {}) or {}).get("missing_frequencies", {}) or {}
    if emap:
        fig, ax = plt.subplots(figsize=(10, 4.4), facecolor=BG); style(ax)
        notes = list(emap.keys())
        counts_n = [len(emap[n].get("nakshatras", []) or []) for n in notes]
        bars = ax.bar(notes, counts_n,
                      color=[WARN, FAIL, CYAN, "#8B7CF6", SIGNAL][:len(notes)],
                      width=0.55)
        ax.set_ylim(0, max(counts_n + [1]) + 1)
        ax.set_ylabel("Number of Nakshatras missing", color=MUTED)
        ax.grid(axis="x", visible=False)
        for bar, v in zip(bars, counts_n):
            ax.text(bar.get_x() + bar.get_width() / 2, v + 0.1,
                    str(v), color=TEXT, ha="center", fontweight="bold")
        ax.set_title("Emotional mapping · Nakshatras per missing note",
                     color=TEXT, fontsize=15, pad=16)
        paths["emotional_mapping"] = save(fig, folder, "nakshatra-emotional-mapping")
    else:
        paths["emotional_mapping"] = empty_figure("Emotional mapping", "No missing frequencies",
                                                   folder, "nakshatra-emotional-mapping")

    # 12) Soundscape layer load (5 layers × count)
    sscape = report.get("soundscape", {}) or {}
    if sscape:
        layer_keys = ["layer1_frequency", "layer2_name_mantra", "layer3_note_music",
                      "layer4_deity_mantra", "layer5_bija_mantra"]
        layer_labels = ["Frequency", "Name mantra", "Note music", "Deity mantra", "Bija mantra"]
        counts_s = [len(sscape.get(k, []) or []) for k in layer_keys]
        fig, ax = plt.subplots(figsize=(10, 4.4), facecolor=BG); style(ax)
        bars = ax.bar(layer_labels, counts_s,
                      color=[SIGNAL, CYAN, "#8B7CF6", "#4FC3A1", WARN],
                      width=0.55)
        ax.set_ylim(0, max(counts_s + [1]) + 1)
        ax.set_ylabel("Items per layer", color=MUTED); ax.grid(axis="x", visible=False)
        for bar, v in zip(bars, counts_s):
            ax.text(bar.get_x() + bar.get_width() / 2, v + 0.1,
                    str(v), color=TEXT, ha="center", fontweight="bold")
        ax.set_title("Soundscape load · remedy items per layer",
                     color=TEXT, fontsize=15, pad=16)
        paths["soundscape_load"] = save(fig, folder, "nakshatra-soundscape-load")
    else:
        paths["soundscape_load"] = empty_figure("Soundscape load", "No soundscape data",
                                                 folder, "nakshatra-soundscape-load")

    # 13) Transformation roadmap path
    roadmap = (report.get("transformation_roadmap", {}) or {}).get("roadmap", []) or []
    if roadmap:
        fig, ax = plt.subplots(figsize=(12, 4.4), facecolor=BG)
        ax.set_facecolor(BG); ax.axis("off")
        x = np.linspace(0.06, 0.94, len(roadmap))
        ax.plot(x, [0.56] * len(x), color=GRID, linewidth=4, transform=ax.transAxes)
        ax.scatter(x, [0.56] * len(x), s=420,
                   color=[SIGNAL, CYAN, "#8B7CF6", WARN, "#4FC3A1", CYAN, SIGNAL][:len(roadmap)],
                   edgecolor=TEXT, linewidth=0.8, transform=ax.transAxes, zorder=3)
        for i, (xi, item) in enumerate(zip(x, roadmap), 1):
            ax.text(xi, 0.56, f"{i:02d}", color=BG, ha="center", va="center",
                    fontweight="bold", transform=ax.transAxes)
            ax.text(xi, 0.80, item.get("timeline", ""), color=TEXT, ha="center",
                    fontsize=9, transform=ax.transAxes)
            exp = item.get("expectation", "").split(" - ")[0].split(" – ")[0]
            ax.text(xi, 0.25, textwrap.fill(exp, 14), color=MUTED, ha="center",
                    fontsize=8, transform=ax.transAxes)
        ax.set_title("Transformation roadmap · seven visual milestones",
                     color=TEXT, fontsize=15, pad=18)
        paths["transformation_path"] = save(fig, folder, "nakshatra-transformation-path")
    else:
        paths["transformation_path"] = empty_figure("Transformation roadmap",
                                                      "No timeline entries",
                                                      folder, "nakshatra-transformation-path")

    # 14) Target trajectory
    baseline = float(exec_summary.get("overall_score", 0))
    targets = [baseline, min(100, baseline * 1.2), min(100, baseline * 1.3)]
    fig, ax = plt.subplots(figsize=(10, 4.6), facecolor=BG); style(ax)
    x = np.arange(3)
    ax.plot(x, targets, color=SIGNAL, linewidth=2.8, marker="o", markersize=10)
    ax.fill_between(x, targets, color=SIGNAL, alpha=0.12)
    ax.set_xticks(x, ["BASELINE", "MONTH 2 TARGET", "MONTH 3 TARGET"])
    ax.set_ylim(0, 105); ax.grid(axis="x", visible=False)
    for xi, v in zip(x, targets):
        ax.text(xi, v + 4, f"{v:.1f}%", color=TEXT, ha="center", fontweight="bold")
    ax.set_title("Success trajectory · stated improvement targets, not measured results",
                 color=TEXT, fontsize=14, pad=18)
    paths["target_trajectory"] = save(fig, folder, "nakshatra-target-trajectory")