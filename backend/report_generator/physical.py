"""Physical wellness report, V3 octave 5 (C5-B5, 523.25-987.77 Hz).

Input: a V3 scan result. Statuses are the engine's; missing notes the voice cannot reach are
shown as "Not reached by this vocal range". Body areas come from the `body_areas` column of
data/jvscan/octave5_physical_health.csv (the `health_risks` column is never shown).
No diagnosis, no disease names, no risk percentages. Deterministic.
"""
from .common import (DISCLAIMER, NOT_REACHED, SUPPORTIVE, WELLNESS_LABEL, apply_reach,
                     attention_notes, balance_percent, load_csv, octave_notes, split_items,
                     status_counts, with_labels)

OCTAVE = 5
MAX_AREAS = 10


def _data():
    areas = {r["note"]: split_items(r["body_areas"])
             for r in load_csv("octave5_physical_health.csv", ("note", "body_areas")) if r["note"]}
    immunity = [(r["organ"], r["note"]) for r in load_csv("immunity_map.csv", ("organ", "note"))]
    return areas, immunity


def generate_physical_report(scan: dict, client_info: dict = None) -> dict:
    areas, immunity_map = _data()
    notes = with_labels(apply_reach(octave_notes(scan, OCTAVE), OCTAVE, scan, client_info))
    status = {n["note"]: n["status"] for n in notes}
    reached = [n for n in notes if n["status"] != NOT_REACHED]

    notes_4 = with_labels(octave_notes(scan, 4))
    notes_6 = with_labels(apply_reach(octave_notes(scan, 6), 6, scan, client_info))
    status_4 = {n["note"]: n["status"] for n in notes_4}
    status_6 = {n["note"]: n["status"] for n in notes_6}

    # Areas to support: missing (reached), weak, low notes -> body areas, most attention first
    groups = [{"note": n["note"], "status": n["status"], "label": n["label"],
               "body_areas": areas.get(n["note"], [])} for n in attention_notes(notes)]
    # summary list: round-robin across notes (1st area of each note, then 2nd, ...) so one note
    # cannot fill it; order is fixed, so the list is the same for the same scan
    area_list, depth = [], max((len(g["body_areas"]) for g in groups), default=0)
    for i in range(depth):
        for g in groups:
            if i < len(g["body_areas"]) and g["body_areas"][i] not in area_list and len(area_list) < MAX_AREAS:
                area_list.append(g["body_areas"][i])

    # Immunity support (immunity_map.csv)
    imm = []
    for organ, note in immunity_map:
        s = status[note]
        state = ("not_reached" if s == NOT_REACHED
                 else "supported" if s in SUPPORTIVE or s == "hyperactive" else "monitor")
        imm.append({"area": organ, "note": note, "status": s, "label": WELLNESS_LABEL[s], "state": state})
    evaluated = [i for i in imm if i["state"] != "not_reached"]
    supported = sum(i["state"] == "supported" for i in evaluated)

    not_reached = [n["note"] for n in notes if n["status"] == NOT_REACHED]
    balance = balance_percent(notes)

    missing_4 = sum(1 for s in status_4.values() if s == "missing")
    missing_5 = sum(1 for s in status.values() if s == "missing")
    missing_6 = sum(1 for s in status_6.values() if s == "missing")
    if missing_6 > 0:
        progression_level, progression_score = 6, 0.0
    elif missing_5 > 0:
        progression_level, progression_score = 5, 0.5
    elif missing_4 > 0:
        progression_level, progression_score = 4, 1.0
    else:
        progression_level, progression_score = 0, 1.0

    dna_score = round(((12 - missing_5) / 12) * 100, 1)
    immunity_percent = round(100 * supported / len(evaluated)) if evaluated else 0
    organ_risk_present = bool(groups)
    organ_risk_score = 0 if organ_risk_present else 1

    vbs_score = round(
        (
            (supported / len(evaluated) if evaluated else 0)
            + organ_risk_score
            + progression_score
            + (dna_score / 100 if dna_score else 0)
        ) / 4 * 100,
        1
    )

    if not reached:
        overall = "This vocal range did not reach octave 5, so physical indicators are not shown."
        rec = "A recording that includes some higher notes lets this section be assessed."
    elif groups:
        overall = "Some body areas are worth supporting and monitoring."
        rec = ("Rest, hydration, nutrition and sound therapy can support these areas; "
               "repeat the scan in 4-6 weeks to monitor changes.")
    else:
        overall = "All reached notes are in or above the balanced range."
        rec = "Maintain your routine; repeat the scan every 3 months."

    return {
        "section": "physical",
        "octave": OCTAVE,
        "notes": notes,
        "status_counts": status_counts(notes),
        "not_reached": {
            "notes": not_reached,
            "label": WELLNESS_LABEL[NOT_REACHED],
        },
        "areas_to_support": {
            "areas": area_list,
            "by_note": groups,
            "interpretation": ("These areas are linked to notes below the balanced range; worth supporting and monitoring."
                               if groups else "No reached notes below the balanced range."),
        },
        "immunity_support": {
            "supported": supported,
            "evaluated": len(evaluated),
            "score": f"{supported}/{len(evaluated)}",
            "percent": immunity_percent,
            "areas": imm,
            "interpretation": (f"{supported} of {len(evaluated)} immunity-linked notes are supported."
                               if evaluated else "Immunity-linked notes were not reached by this vocal range."),
        },
        "organ_risk": {
            "present": organ_risk_present,
            "score": f"{organ_risk_score}/1",
            "percent": organ_risk_score * 100,
            "organs_at_risk": area_list,
        },
        "pattern_progression": {
            "level": progression_level,
            "score": f"{progression_score:.1f}/1",
            "percent": round(progression_score * 100),
            "interpretation": (
                "No deeper pattern indicator detected." if progression_level == 0
                else f"Layer {progression_level}: deeper pattern indicators detected."
            ),
            "recommendation": (
                "Maintain your current wellness practices." if progression_level == 0
                else "Sound therapy and repeat scanning can support these areas."
            ),
        },
        "dna_health": {
            "score": dna_score,
            "missing_count": missing_5,
            "interpretation": (
                "Deep structural markers are well-supported." if dna_score >= 75
                else "Some deep structural markers are worth monitoring."
            ),
            "recommendation": (
                "Maintain your current routine." if dna_score >= 75
                else "Sound therapy and regular scanning can support these markers."
            ),
        },
        "overall": {
            "balance_percent": balance,
            "vbs_score": vbs_score,
            "interpretation": overall,
            "recommendation": rec,
            "primary_area": (
                min(
                    [("Immunity support", immunity_percent),
                     ("Organ patterns", organ_risk_score * 100),
                     ("Pattern progression", round(progression_score * 100)),
                     ("Deep structural markers", dna_score)],
                    key=lambda x: x[1]
                )
                if evaluated else ("Immunity support", 0)
            ),
        },
        "disclaimer": DISCLAIMER,
        "rules": ("Statuses are the V3 engine's for octave 5 (C5-B5). A missing note is 'not reached' when the "
                  "whole octave is silent or the voice's 90th-percentile pitch is below it. "
                  "Balance % = balanced (normal or high) notes / reached notes."),
    }
