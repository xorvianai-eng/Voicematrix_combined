"""Shared pieces for the V3 health reports (emotional, physical, biomarker).

* Statuses come only from the V3 voice engine (voice_analysis.classify_octave):
  hyperactive, high, normal, low, weak, missing. Nothing here re-classifies.
* Data comes only from backend/data/jvscan/. A missing file or column raises; there are
  no hardcoded fallback tables.
* Deterministic: no randomness; every list keeps note order (C..B) and CSV order.
* Wellness wording only: no diagnosis, no disease names, no risk percentages.
"""
import csv
from functools import lru_cache
from pathlib import Path

from voice_analysis import NOTE_NAMES, classify_octave

DATA_DIR = Path(__file__).resolve().parents[2] / "data" / "jvscan"
NOTES = list(NOTE_NAMES)

# A note that was never sung because the voice does not go that high.
NOT_REACHED = "not_reached"

# V3 status -> neutral wellness label shown in the health reports
WELLNESS_LABEL = {
    "hyperactive": "Over-engaged",
    "high": "Strong",
    "normal": "Balanced",
    "low": "Monitor",
    "weak": "Needs support",
    "missing": "Not detected",
    NOT_REACHED: "Not reached by this vocal range",
}
SUPPORTIVE = ("normal", "high")                 # counted as balanced
ATTENTION_ORDER = ("missing", "weak", "low")    # most attention first
MALE_WORDS = {"male", "m", "man", "boy"}

OCTAVE_LOW_HZ = {o: 440.0 * 2 ** ((12 * (o + 1) - 69) / 12) for o in (4, 5, 6)}  # C of the octave


class HealthDataError(RuntimeError):
    """A data/jvscan CSV is missing or lacks a required column."""


@lru_cache(maxsize=None)
def load_csv(name: str, required: tuple) -> tuple:
    """Rows of data/jvscan/<name> as dicts (stripped). Raises if the file or a column is missing."""
    path = DATA_DIR / name
    if not path.is_file():
        raise HealthDataError(f"{path} not found")
    with open(path, encoding="utf-8", newline="") as f:
        reader = csv.DictReader(f)
        cols = [c.strip() for c in (reader.fieldnames or [])]
        missing = [c for c in required if c not in cols]
        if missing:
            raise HealthDataError(f"{name}: missing column(s) {missing}; has {cols}")
        rows = []
        for r in reader:
            rows.append({(k or "").strip(): (v or "").strip() for k, v in r.items()})
    return tuple(rows)


def split_items(value: str) -> list:
    """'a;b; c' -> ['a', 'b', 'c'] (CSV order, empties dropped, duplicates removed)."""
    out = []
    for item in (value or "").split(";"):
        item = item.strip()
        if item and item not in out:
            out.append(item)
    return out


def note_freq(note: str, octave: int) -> float:
    return 440.0 * 2 ** ((NOTES.index(note) + 12 * (octave + 1) - 69) / 12)


def octave_notes(scan: dict, octave: int) -> list:
    """[{note, hits, status}] for one octave of a V3 result.

    `scan` is voice_analysis.build_result()/analyze() output (uses scan["octaves"][str(octave)]).
    A bare {note: hits} dict is also accepted and classified with the V3 engine.
    """
    if scan and "octaves" in scan:
        block = scan["octaves"].get(str(octave))
        if not block:
            raise ValueError(f"scan has no octave {octave}")
        by_note = {n["note"]: n for n in block["notes"]}
        return [{"note": n, "hits": int(by_note[n]["hits"]), "status": by_note[n]["status"]}
                for n in NOTES]
    hits = [int((scan or {}).get(n, 0) or 0) for n in NOTES]
    _stats, statuses = classify_octave(hits)
    return [{"note": n, "hits": h, "status": s} for n, h, s in zip(NOTES, hits, statuses)]


def _is_male(client_info) -> bool:
    g = str((client_info or {}).get("gender") or "").strip().lower()
    return g in MALE_WORDS


def apply_reach(notes: list, octave: int, scan: dict = None, client_info: dict = None) -> list:
    """Mark missing notes the voice cannot reach as NOT_REACHED (octaves 5 and 6 only).

    A missing note counts as not reached when any of these holds:
      * octave 6 and the client is male (male speaking/singing range sits below C6);
      * the whole octave has 0 hits (the voice never got there);
      * the voice profile's 90th-percentile pitch is below the note's frequency.
    Weak/low/etc. notes were reached and keep their V3 status.
    """
    if octave not in (5, 6):
        return [dict(n, reach=True) for n in notes]
    total = sum(n["hits"] for n in notes)
    p90 = ((scan or {}).get("voice_profile") or {}).get("p90_hz")
    male6 = octave == 6 and _is_male(client_info)
    out = []
    for n in notes:
        unreachable = n["status"] == "missing" and (
            male6 or total == 0 or (p90 is not None and p90 < note_freq(n["note"], octave)))
        out.append(dict(n, status=NOT_REACHED if unreachable else n["status"], reach=not unreachable))
    return out


def with_labels(notes: list) -> list:
    return [dict(n, label=WELLNESS_LABEL[n["status"]]) for n in notes]


def attention_notes(notes: list) -> list:
    """Notes needing attention, most attention first, then C..B."""
    rank = {s: i for i, s in enumerate(ATTENTION_ORDER)}
    picked = [n for n in notes if n["status"] in rank]
    return sorted(picked, key=lambda n: (rank[n["status"]], NOTES.index(n["note"])))


def balance_percent(notes: list):
    """% of reached notes that are balanced (normal/high). None when nothing was reached."""
    reached = [n for n in notes if n["status"] != NOT_REACHED]
    if not reached:
        return None
    return round(100 * sum(n["status"] in SUPPORTIVE for n in reached) / len(reached))


def status_counts(notes: list) -> dict:
    keys = list(WELLNESS_LABEL)
    return {k: sum(n["status"] == k for n in notes) for k in keys}


DISCLAIMER = (
    "This is a voice-based wellness indicator, not a medical test or diagnosis. "
    "For any health concern, speak with a qualified doctor."
)
