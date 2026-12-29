"""report_tables.py six v3 statuses; astro.py reads octave 4 only; master nakshatra map."""
import os

import pytest

# astro imports db.py, which only builds a lazy Motor client; no database is contacted.
os.environ.setdefault("MONGO_URL", "mongodb://localhost:27017")
os.environ.setdefault("DB_NAME", "jvscan_test")

import report_tables as rt
from report_generator import career_nakshatra as cn, money_nakshatra as mn, relationship_nakshatra as rn
from report_generator.data_loader import load_nakshatra_map

NOTES = "C C# D D# E F F# G G# A A# B".split()
STAT = ["hyperactive", "high", "normal", "low", "weak", "missing", "normal", "normal", "low", "high", "normal", "normal"]


def _grid(octave, statuses, hits=None):
    hits = hits or [10] * 12
    return {octave: [{"note": n, "hits": h, "status": s} for n, h, s in zip(NOTES, hits, statuses)]}


@pytest.mark.parametrize("rtype,octave", [("emotional", "4"), ("physical", "5"), ("blood", "6")])
def test_every_v3_status_has_its_own_wording(rtype, octave):
    rep = rt.build_report(rtype, _grid(octave, STAT))
    texts = {f["status"]: f["text"] for f in rep["findings"]}
    assert set(texts) == set(rt.V3_STATUSES)
    assert len(set(texts.values())) == 6
    assert "hyperactive" in texts["hyperactive"] and "not detected" in texts["missing"]


def test_priority_and_balance_score():
    rep = rt.build_report("physical", _grid("5", STAT))
    assert sorted(p["status"] for p in rep["priority_areas"]) == ["hyperactive", "missing", "weak"]
    assert rep["balance_score"] == round(9 / 12 * 100)  # normal/high/low count as balanced


def test_legacy_v2_strong_still_renders():
    rep = rt.build_report("physical", _grid("5", ["strong"] + ["normal"] * 11))
    assert "resonating strongly" in rep["findings"][0]["text"]
    assert rep["priority_areas"][0]["status"] == "strong"


def test_astro_reads_octave_4_only():
    import astro
    g = {"4": [{"note": n, "hits": i + 1} for i, n in enumerate(NOTES)],
         "5": [{"note": n, "hits": 999} for n in NOTES],
         "6": [{"note": n, "hits": 999} for n in NOTES]}
    assert astro.ASTRO_OCTAVE == "4"
    planets = astro._planet_hits(g)
    assert planets == {p: NOTES.index(n) + 1 for p, n in astro.PLANET_NOTE.items()}
    assert 999 not in astro._octave4_hits(g).values()
    assert not astro.octave4_too_low(g)
    assert astro.octave4_too_low({"4": [{"note": n, "hits": 0} for n in NOTES], "5": g["5"]})
    assert astro.octave4_too_low({})


def test_v2_grid_uses_frames_norm():
    import astro
    g = {"4": [{"note": "C", "hits": 3, "frames_norm": 7}]}
    assert astro._octave4_hits(g) == {"C": 7}


def test_one_nakshatra_one_note_everywhere():
    master = {k: v["note"] for k, v in load_nakshatra_map().items()}
    for mod in (mn, cn, rn):
        assert mod.NAKSHATRA_NOTE_MAP == master
