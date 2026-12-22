"""Emotional wellness report, V3 octave 4 (C4-B4, 261.63-493.88 Hz).

Input: a V3 scan result (voice_analysis.analyze / build_result). Statuses are the engine's;
nothing is re-classified. Data: data/jvscan/ only. Deterministic: same scan -> same report.
"""
from .common import (DISCLAIMER, NOTES, SUPPORTIVE, WELLNESS_LABEL, attention_notes,
                     balance_percent, load_csv, octave_notes, split_items, status_counts,
                     with_labels)

OCTAVE = 4
PATTERNS_PER_NOTE = 3       # shown per note in the summary list (full list kept per note)
MAX_PATTERNS = 12

# chakra bar fill by V3 status (display only)
CHAKRA_PERCENT = {"normal": 100, "high": 100, "low": 75, "hyperactive": 50, "weak": 50, "missing": 0}


def _by_note(rows, col):
    return {r["note"]: split_items(r[col]) for r in rows if r.get("note")}


def _data():
    positive = _by_note(load_csv("positive_traits.csv", ("note", "normal_traits")), "normal_traits")
    stage4 = {}
    for r in load_csv("octave4_emotional_health.csv", ("note", "stage", "emotions")):
        if r["stage"] == "4" and r["note"]:
            stage4.setdefault(r["note"], [])
            stage4[r["note"]] += [e for e in split_items(r["emotions"]) if e not in stage4[r["note"]]]
    fallback = _by_note(load_csv("note_emotions.csv", ("note", "negative_emotions")), "negative_emotions")
    hyper = {}
    for r in load_csv("hyperactive_octave4_emotions.csv", ("note", "stage", "emotions")):
        if r["stage"] == "4" and r["note"]:
            hyper.setdefault(r["note"], [])
            hyper[r["note"]] += [e for e in split_items(r["emotions"]) if e not in hyper[r["note"]]]
    pairs = [(r["primary_note"], r["balancing_note"])
             for r in load_csv("coping_up_rules.csv", ("primary_note", "balancing_note"))]
    chakras = [(r["note"], r["chakra"]) for r in load_csv("note_chakras.csv", ("note", "chakra"))]
    return positive, stage4, fallback, hyper, pairs, chakras


def _pair_state(a, b):
    low = ("weak", "missing")
    if (a == "hyperactive" and b in low) or (b == "hyperactive" and a in low):
        return "active"
    if a in low and b in low:
        return "inactive"
    if a in SUPPORTIVE and b in SUPPORTIVE:
        return "balanced"
    return "neutral"


def generate_emotional_report(scan: dict, client_info: dict = None) -> dict:
    positive, stage4, fallback, hyper, pairs, chakra_rows = _data()
    notes = with_labels(octave_notes(scan, OCTAVE))
    status = {n["note"]: n["status"] for n in notes}
    total_hits = sum(n["hits"] for n in notes)

    # 1. Positive traits: balanced notes (normal / high)
    trait_groups, traits = [], []
    for n in notes:
        if n["status"] in SUPPORTIVE and positive.get(n["note"]):
            trait_groups.append({"note": n["note"], "traits": positive[n["note"]]})
            traits += [t for t in positive[n["note"]] if t not in traits]

    # 2. Patterns to work on: missing, weak, low (most attention first)
    pattern_groups, patterns = [], []
    for n in attention_notes(notes):
        items, source = stage4.get(n["note"], []), "octave4_emotional_health.csv (stage 4)"
        if not items:
            items, source = fallback.get(n["note"], []), "note_emotions.csv"
        pattern_groups.append({"note": n["note"], "status": n["status"], "label": n["label"],
                               "patterns": items, "source": source})
        for p in items[:PATTERNS_PER_NOTE]:
            if p not in patterns and len(patterns) < MAX_PATTERNS:
                patterns.append(p)

    # 3. Coping: over-engaged notes and the coping pairs
    over_groups, over = [], []
    for n in notes:
        if n["status"] == "hyperactive" and hyper.get(n["note"]):
            over_groups.append({"note": n["note"], "patterns": hyper[n["note"]]})
            over += [p for p in hyper[n["note"]] if p not in over]
    pair_rows = [{"primary": a, "balancing": b, "state": _pair_state(status[a], status[b]),
                  "primary_status": status[a], "balancing_status": status[b],
                  "primary_label": WELLNESS_LABEL[status[a]],
                  "balancing_label": WELLNESS_LABEL[status[b]]}
                 for a, b in pairs]
    coping_active = any(p["state"] == "active" for p in pair_rows)

    # 4. Chakras (natural notes per note_chakras.csv)
    chakras = [{"chakra": c, "note": n, "status": status[n], "label": WELLNESS_LABEL[status[n]],
                "percent": CHAKRA_PERCENT[status[n]]} for n, c in chakra_rows]
    balanced_chakras = sum(c["status"] in SUPPORTIVE for c in chakras)

    positive_score = 1 if traits else 0
    subconscious_score = 0 if pattern_groups else 1
    coping_score = 1 if coping_active else 0
    chakra_score = (balanced_chakras / len(chakras)) if chakras else 0
    vbs_score = round(((positive_score + subconscious_score + coping_score + chakra_score) / 4) * 100, 1)

    balance = balance_percent(notes)
    if pattern_groups:
        primary = "Patterns to work on"
    elif balanced_chakras < len(chakras):
        primary = "Chakras"
    elif over_groups:
        primary = "Coping"
    else:
        primary = "Positive traits (maintain)"

    chakra_recs = []
    for c in chakras:
        if c["status"] == "hyperactive":
            chakra_recs.append(f"{c['chakra']} ({c['label']}): calming practices such as "
                               f"{c['chakra']} chakra guided meditation or brain-wave audio can support balance.")
        elif c["status"] not in SUPPORTIVE:
            chakra_recs.append(f"{c['chakra']} ({c['label']}): sound therapy, affirmations or "
                               f"brain-wave audio can support this area.")

    return {
        "section": "emotional",
        "octave": OCTAVE,
        "recording_too_low": total_hits == 0,
        "notes": notes,
        "status_counts": status_counts(notes),
        "positive_traits": {
            "traits": traits,
            "by_note": trait_groups,
            "score": f"{positive_score}/1 ({positive_score*100}%)",
            "percent": positive_score * 100,
            "interpretation": ("These balanced notes support a positive outlook." if traits
                               else "No notes were in the balanced range in this recording."),
            "recommendation": "Keep up what supports you; repeat the scan in 3-6 months.",
        },
        "patterns_to_work_on": {
            "patterns": patterns,
            "by_note": pattern_groups,
            "score": f"{subconscious_score}/1 ({subconscious_score*100}%)",
            "percent": subconscious_score * 100,
            "interpretation": ("Some notes are below the balanced range; these emotional themes are worth gentle attention."
                               if pattern_groups else "No notes below the balanced range."),
            "recommendation": ("Sound therapy and relaxation practices can support these areas."
                               if pattern_groups else "Maintain your current routine."),
        },
        "coping": {
            "active": coping_active,
            "label": "Active" if coping_active else "Not active",
            "status": "Active" if coping_active else "Not active",
            "score": f"{coping_score}/1 ({coping_score*100}%)",
            "percent": coping_score * 100,
            "how_it_works": (
                "Coping Up is a compensatory protection mechanism. The 12 emotional frequencies "
                "form six partner pairs. When one frequency is over-engaged (hyperactive) while "
                "its partner is weak or not detected, the over-engaged frequency temporarily "
                "compensates to help prevent deeper imbalance. Quiet, mindful practice can "
                "support re-balancing the pair."
            ),
            "over_engaged_patterns": over,
            "over_engaged_by_note": over_groups,
            "pairs": pair_rows,
            "interpretation": ("An over-engaged note is compensating for a quieter partner note."
                               if coping_active else "No compensating note pairs in this recording."),
            "recommendation": ("Quiet, mindful practice (any meditation you like) can support balance."
                               if coping_active else "Monitor with a repeat scan."),
        },
        "chakras": {
            "chakras": chakras,
            "balanced": balanced_chakras,
            "total": len(chakras),
            "score": f"{balanced_chakras}/{len(chakras)} ({round(chakra_score*100) if chakras else 0}%)",
            "percent": round(chakra_score * 100) if chakras else 0,
            "recommendations": chakra_recs,
        },
        "overall": {
            "balance_percent": balance,
            "vbs_score": vbs_score,
            "primary_area": primary,
            "interpretation": ("A good foundation, with a few areas to support." if (balance or 0) >= 60
                               else "Several notes would benefit from support; gentle, regular practice helps."),
        },
        "disclaimer": DISCLAIMER,
        "rules": "Statuses are the V3 engine's for octave 4 (C4-B4). Balance % = notes in the balanced range (normal or high) / 12.",
    }
