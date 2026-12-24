"""Generate deterministic Career Nakshatra preview data from the supplied engine."""
from __future__ import annotations

import json
import math
from pathlib import Path

try:
    from .career_nakshatra import career_nakshatra
except ImportError:
    from career_nakshatra import career_nakshatra

ROOT = Path(__file__).resolve().parents[2]
FRONTEND_DATA = ROOT / "frontend/src/data"
CLIENT = {
    "client_name": "Demo Client",
    "age_gender": "Sample preview",
    "email": "demo@example.com",
    "phone": "Not provided",
    "scan_date": "2026-12-24 12:58",
    "report_id": "VMCAREERPREVIEW01",
    "total_pages": 17,
}
BASE_HITS = {"A": 12, "C#": 11, "D#": 9, "E": 8, "F": 6, "A#": 4, "C": 10}


def write_json(path: Path, value: object) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def main() -> None:
    sample = career_nakshatra(BASE_HITS, CLIENT)
    write_json(FRONTEND_DATA / "career-sample.json", sample)
    write_json(ROOT / "frontend/public/assets/career-sample.json", sample)

    frames = []
    keys = list(BASE_HITS)
    for frame_index in range(8):
        hits = {
            key: max(1, round(BASE_HITS[key] * (0.84 + 0.15 * math.sin(frame_index * 0.83 + key_index * 0.91) + 0.08 * frame_index)))
            for key_index, key in enumerate(keys)
        }
        frames.append(career_nakshatra(hits, CLIENT))
    write_json(FRONTEND_DATA / "career-demo-frames.json", frames)
    print(f"Generated career preview: {len(sample['detailed_analysis'])} nakshatras, 17 sections, {len(frames)} demo frames")


if __name__ == "__main__":
    main()
