"""Generate deterministic sample and live-demo JSON for the shared visual template."""
from copy import deepcopy
from datetime import datetime
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "backend"))

from report_generator.data_loader import load_nakshatra_map
from report_generator.full_planet import full_planet
from report_generator.money_data import MONEY_NAKSHATRAS
from report_generator.money_nakshatra import money_nakshatra
from report_generator.relationship_nakshatra import RELATIONSHIP_REPORT_NAKSHATRAS, relationship_nakshatra

FRONTEND_DATA = ROOT / "frontend/src/data"
PUBLIC_DATA = ROOT / "frontend/public/assets"
SCAN_DATE = "2026-12-24 13:00"
NOTE_MAP = {name: row["note"] for name, row in load_nakshatra_map().items()}

BASE_VALUES = {
    "planetary": [92, 78, 64, 86, 73, 58, 47, 69, 81],
    "money": [88, 72, 61, 79, 54, 83, 67, 75],
    "relationship": [91, 76, 62, 84, 57, 70, 48, 81, 66, 73, 59, 87],
}
COVERS = {
    "planetary": {"client_name": "Demo Client", "age_gender": "Demonstration", "birth_details": "Demonstration preview", "scan_date": SCAN_DATE, "report_id": "VMPLANETPREVIEW01"},
    "money": {"client_name": "Demo Client", "age_gender": "Demonstration", "scan_date": SCAN_DATE, "report_id": "VMMONEYPREVIEW01"},
    "relationship": {"client_name": "Demo Client", "age_gender": "Demonstration", "scan_date": SCAN_DATE, "report_id": "VMRELPREVIEW01"},
}


def values_for(kind, frame):
    values = []
    for index, base in enumerate(BASE_VALUES[kind]):
        if frame == 0:
            factor = 1.0
        else:
            factor = 0.76 + ((index * 2 + frame * 3) % 7) * 0.055
        values.append(max(1, round(base * factor)))
    return values


def build_report(kind, frame=0):
    values = values_for(kind, frame)
    cover = deepcopy(COVERS[kind])
    if kind == "planetary":
        names = ["sun", "moon", "mars", "mercury", "jupiter", "venus", "saturn", "rahu", "ketu"]
        return full_planet(dict(zip(names, values)), cover)
    if kind == "money":
        hits = {NOTE_MAP[name]: value for name, value in zip(MONEY_NAKSHATRAS, values)}
        return money_nakshatra(hits, cover)
    hits = {NOTE_MAP[name]: value for name, value in zip(RELATIONSHIP_REPORT_NAKSHATRAS, values)}
    return relationship_nakshatra(hits, cover)


def write_json(path, payload):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2, ensure_ascii=False), encoding="utf-8")


def main():
    for kind in BASE_VALUES:
        sample = build_report(kind)
        frames = [build_report(kind, frame) for frame in range(4)]
        write_json(FRONTEND_DATA / f"{kind}-sample.json", sample)
        write_json(FRONTEND_DATA / f"{kind}-demo-frames.json", frames)
        write_json(PUBLIC_DATA / f"{kind}-sample.json", sample)
        print(f"{kind}: sample + {len(frames)} deterministic demo frames")


if __name__ == "__main__":
    main()
