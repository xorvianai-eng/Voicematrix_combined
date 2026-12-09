"""V3 health reports: deterministic, V3 statuses only, data/jvscan only, wellness wording."""
import csv
import json
import os
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
os.environ.setdefault("MONGO_URL", "mongodb://localhost:27017")
os.environ.setdefault("DB_NAME", "test")

from voice_analysis import build_result, classify_octave  # noqa: E402
from report_generator.health import (generate_biomarker_report, generate_emotional_report,  # noqa: E402
                                     generate_health_reports, generate_physical_report)
from report_generator.health import common  # noqa: E402

DATA = Path(__file__).resolve().parent.parent / "data" / "jvscan"
SMG = [22, 16, 35, 36, 57, 100, 56, 38, 32, 12, 14, 12]          # real SMG row
SIX = [0, 5, 40, 40, 40, 40, 40, 70, 12, 58, 40, 22]              # missing, weak, low, normal, hyperactive
BANNED = ["sick dna", "chance", "disease", "tumour", "tumor", "schizophrenia", "alzheimer",
          "cancer", "critical imbalance", "immediate", "severe risk", "stage 6"]


def scan(o4, o5, o6, p90=None):
    r = build_result({4: o4, 5: o5, 6: o6}, 30.0, 1000, 1300)
    r["voice_profile"]["p90_hz"] = p90
    return r


MALE = {"gender": "Male"}
FEMALE = {"gender": "Female"}


def test_deterministic_same_scan_same_report():
    s = scan(SIX, SMG, SIX, p90=2000)
    a = json.dumps(generate_health_reports(s, FEMALE), sort_keys=True)
    for _ in range(5):
        assert json.dumps(generate_health_reports(s, FEMALE), sort_keys=True) == a


def test_uses_v3_statuses_unchanged():
    s = scan(SIX, SMG, SMG, p90=2000)
    _st, expected = classify_octave(SIX)
    rep = generate_emotional_report(s)
    assert [n["status"] for n in rep["notes"]] == expected


def test_emotion_patterns_come_from_emotions_column_not_category():
    rep = generate_emotional_report(scan(SIX, SMG, SMG))
    cats = {r["emotion_category"] for r in csv.DictReader(open(DATA / "octave4_emotional_health.csv"))}
    pats = rep["patterns_to_work_on"]["patterns"]
    assert pats and not (set(pats) & cats)
    c = next(g for g in rep["patterns_to_work_on"]["by_note"] if g["note"] == "C")
    assert "Identity crisis" in c["patterns"]


def test_note_a_falls_back_to_note_emotions():
    row = list(SMG)
    row[9] = 0                                   # A missing in octave 4
    rep = generate_emotional_report(scan(row, SMG, SMG))
    a = next(g for g in rep["patterns_to_work_on"]["by_note"] if g["note"] == "A")
    assert a["source"] == "note_emotions.csv" and "Loss of concentration" in a["patterns"]


def test_male_octave6_missing_is_not_reached():
    rep = generate_biomarker_report(scan(SMG, SMG, SIX), MALE)
    c = rep["notes"][0]
    assert c["status"] == "not_reached" and c["label"] == "Not reached by this vocal range"
    assert rep["not_reached"]["notes"] == ["C"]
    # weak note (C#) was reached and stays weak
    assert rep["notes"][1]["status"] == "weak"


def test_female_octave6_missing_within_range_is_missing():
    rep = generate_biomarker_report(scan(SMG, SMG, SIX, p90=2000), FEMALE)
    assert rep["notes"][0]["status"] == "missing"


def test_silent_octave_is_not_reached_not_zero_percent():
    zero = [0] * 12
    phys = generate_physical_report(scan(SMG, zero, zero), MALE)
    assert phys["overall"]["balance_percent"] is None
    assert len(phys["not_reached"]["notes"]) == 12
    assert phys["areas_to_support"]["areas"] == []
    bio = generate_biomarker_report(scan(SMG, zero, zero), FEMALE)
    assert bio["not_reached"]["all"] and all(c["percent"] is None for c in bio["categories"])


def test_p90_below_note_marks_not_reached():
    row = list(SMG)
    row[11] = 0                                   # B5 = 987.77 Hz
    phys = generate_physical_report(scan(SMG, row, SMG, p90=900), FEMALE)
    assert phys["notes"][11]["status"] == "not_reached"


def test_biomarker_totals_match_csv():
    rows = [r for r in csv.DictReader(open(DATA / "octave6_biomarkers.csv")) if r["biomarker"]]
    mapped = {(r["category"], r["biomarker"], r["note"]) for r in rows if r["note"]}
    rep = generate_biomarker_report(scan(SMG, SMG, SMG, p90=2000), FEMALE)
    assert sum(c["total"] for c in rep["categories"]) == len(mapped)
    assert len(rep["unmapped_biomarkers"]) == 3


def test_physical_shows_body_areas_never_health_risks():
    rep = generate_physical_report(scan(SMG, SIX, SMG, p90=2000), FEMALE)
    areas = rep["areas_to_support"]["areas"]
    assert areas and "Skeletal system" in areas


@pytest.mark.parametrize("client", [MALE, FEMALE, None])
def test_no_diagnostic_wording(client):
    for o in (SIX, SMG, [0] * 12):
        text = json.dumps(generate_health_reports(scan(SIX, o, o, p90=2000), client), ensure_ascii=False).lower()
        text = text.replace("tumour necrosis factor-alpha", "")  # a lab marker name, not a diagnosis
        for w in BANNED:
            assert w not in text, w


def test_strict_loading_raises_on_missing_file(monkeypatch, tmp_path):
    common.load_csv.cache_clear()
    monkeypatch.setattr(common, "DATA_DIR", tmp_path)
    with pytest.raises(common.HealthDataError):
        generate_emotional_report(scan(SMG, SMG, SMG))
    common.load_csv.cache_clear()


def test_no_hardcoded_tables_in_modules():
    src = "".join((Path(common.__file__).parent / f).read_text()
                  for f in ("emotional.py", "physical.py", "biomarker.py"))
    for marker in ("FALLBACK", "HARDCODED", "random", "print("):
        assert marker not in src
