"""Blood biomarker wellness indicators, V3 octave 6 (C6-B6, 1046.50-1975.53 Hz).

Replaces the old biomarker.py + biomarker_scoring.py. Input: a V3 scan result.
Biomarkers and categories come only from data/jvscan/octave6_biomarkers.csv (no hardcoded table),
so category totals and imbalance use the same list. Each biomarker takes its note's V3 status:
  supported   normal / high / hyperactive
  monitor     low / weak / missing (reached)
  not reached missing note the voice cannot reach (always for male voices in octave 6)
Category % = supported / evaluated (not-reached markers are left out). No diagnosis. Deterministic.
"""
from .common import (DISCLAIMER, NOT_REACHED, NOTES, SUPPORTIVE, WELLNESS_LABEL, apply_reach,
                     load_csv, octave_notes, status_counts, with_labels)

OCTAVE = 6


def _state(status):
    if status == NOT_REACHED:
        return "not_reached"
    if status in SUPPORTIVE or status == "hyperactive":
        return "supported"
    return "monitor"


def _suggestion(pct):
    if pct is None:
        return "Not reached by this vocal range."
    if pct >= 75:
        return "Well supported - maintain current habits."
    if pct >= 50:
        return "Mostly supported - a few markers worth monitoring."
    return "Several markers worth monitoring - a routine check-up with your doctor can confirm."


def _data():
    markers, seen, unmapped = [], set(), []
    for r in load_csv("octave6_biomarkers.csv", ("category", "subcategory", "biomarker", "note")):
        if not r["biomarker"]:
            continue
        if r["note"] not in NOTES:
            unmapped.append({"category": r["category"], "biomarker": r["biomarker"]})
            continue
        key = (r["category"], r["biomarker"], r["note"])
        if key in seen:                       # exact duplicate row
            continue
        seen.add(key)
        markers.append(r)
    return markers, unmapped


def generate_biomarker_report(scan: dict, client_info: dict = None) -> dict:
    markers, unmapped = _data()
    notes = with_labels(apply_reach(octave_notes(scan, OCTAVE), OCTAVE, scan, client_info))
    status = {n["note"]: n["status"] for n in notes}

    categories = {}
    for m in markers:
        s = status[m["note"]]
        cat = categories.setdefault(m["category"], {"category": m["category"], "markers": []})
        cat["markers"].append({"biomarker": m["biomarker"], "subcategory": m["subcategory"],
                               "note": m["note"], "status": s, "label": WELLNESS_LABEL[s],
                               "state": _state(s)})

    out = []
    for cat in categories.values():
        ev = [x for x in cat["markers"] if x["state"] != "not_reached"]
        sup = sum(x["state"] == "supported" for x in ev)
        pct = round(100 * sup / len(ev)) if ev else None
        out.append({
            "category": cat["category"],
            "supported": sup,
            "monitor": sum(x["state"] == "monitor" for x in ev),
            "not_reached": len(cat["markers"]) - len(ev),
            "total": len(cat["markers"]),
            "percent": pct,
            "suggestion": _suggestion(pct),
            "markers_to_monitor": [x["biomarker"] for x in ev if x["state"] == "monitor"],
            "markers": cat["markers"],
        })

    not_reached = [n["note"] for n in notes if n["status"] == NOT_REACHED]
    return {
        "section": "blood",
        "octave": OCTAVE,
        "notes": notes,
        "status_counts": status_counts(notes),
        "not_reached": {"notes": not_reached, "label": WELLNESS_LABEL[NOT_REACHED],
                        "all": len(not_reached) == len(NOTES)},
        "categories": out,
        "unmapped_biomarkers": unmapped,
        "disclaimer": DISCLAIMER,
        "rules": ("Statuses are the V3 engine's for octave 6 (C6-B6). Supported = normal, high or hyperactive; "
                  "monitor = low, weak or missing; missing notes above this vocal range are 'not reached' "
                  "and left out of the category %."),
    }
