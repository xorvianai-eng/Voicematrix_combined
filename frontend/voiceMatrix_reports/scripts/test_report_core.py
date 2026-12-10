#!/usr/bin/env python3
"""Synthetic, customer-free tests for report_core.py."""
import copy
import json
import unittest
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from report_core import (ReportContractError, adapt_report, legacy_hit_status,
                         relative_hit_metrics, threshold_status, validate_common_report)

PROFILE = {"reportId": "FIXTURE001", "name": "Synthetic fixture", "ageGender": "Not applicable"}
META = {"profile": PROFILE, "source": "Synthetic unit-test fixture; not customer data", "date": "01 Jan 2000", "scan_date": "2000-01-01 00:00"}
NOTES = "C C# D D# E F F# G G# A A# B".split()
STATUSES = ["hyperactive", "high", "normal", "low", "weak", "missing", "normal", "normal", "low", "high", "normal", "normal"]


def astro_source(prefix="section4"):
    rows = [
        {"nakshatra": "Ashwini", "score": 85, "status": "EXALTED", "category": "PIONEER", "planet": "Ketu", "archetype": "Pioneer", "interpretation": "Initiative."},
        {"nakshatra": "Revati", "score": 38, "status": "MALEFIC", "category": "PIONEER", "planet": "Mercury", "archetype": "Completer", "interpretation": "Completion."},
    ]
    analysis = {"overall_score": 72.4, "status_breakdown": {"EXALTED": 1, "NORMAL": 0, "WEAK": 0, "MALEFIC": 1, "INACTIVE": 0},
                "status_map": rows, "category_breakdown": {"pioneer": {"score": 61.5, "nakshatras": []}}}
    return {
        "report_title": "Synthetic astro report", "section4_analysis": analysis,
        "section2_categories": [{"name": "PIONEER & INNOVATOR", "description": "Synthetic category."}],
        "section8_superpowers": {"list": [rows[0]]}, "section9_superpowers": {"list": [rows[0]]},
        "section5_areas_of_concern": {"priority_list": [{"nakshatra": "Revati", "current_score": 38, "status": "MALEFIC", "impact": "Reflect on completion."}]},
        "section14_transformation_timeline": [{"timeline": "Day 1-7", "expectation": "AWARENESS - Notice patterns", "milestone": "Awareness"}],
        "section12_transformation_timeline": [{"timeline": "Day 1-7", "expectation": "AWARENESS - Notice patterns", "milestone": "Awareness"}],
        "section9_career_recommendations": {"top_5_careers": []},
    }


def wellness_source(section):
    notes = [{"note": n, "hits": i, "status": s, "label": s} for i, (n, s) in enumerate(zip(NOTES, STATUSES))]
    counts = {key: 0 for key in ["hyperactive", "high", "normal", "low", "weak", "missing", "not_reached"]}
    for row in notes:
        counts[row["status"]] += 1
    base = {"section": section, "octave": {"emotional": 4, "physical": 5, "blood": 6}[section], "notes": notes,
            "status_counts": counts, "disclaimer": "Synthetic wellness disclaimer."}
    if section == "emotional":
        base.update({"overall": {"balance_percent": 50}, "positive_traits": {"by_note": [{"note": "C#", "traits": ["Creative"]}]},
                     "patterns_to_work_on": {"by_note": [{"note": "D#", "patterns": ["Boundaries"], "source": "fixture"}]},
                     "chakras": {"chakras": [{"chakra": "Root", "note": "C", "status": "hyperactive", "label": "Over-engaged", "percent": 50}]}})
    elif section == "physical":
        base.update({"overall": {"balance_percent": 50}, "areas_to_support": {"by_note": [{"note": "D#", "body_areas": ["Lower back"], "label": "Monitor"}]},
                     "immunity_support": {"areas": [{"area": "General resilience", "note": "C#", "state": "supported", "status": "high", "label": "Strong"}]}})
    else:
        base.update({"categories": [{"category": "Synthetic markers", "supported": 1, "monitor": 1, "not_reached": 0, "total": 2,
                                      "percent": 50, "suggestion": "Monitor with a qualified professional.", "markers_to_monitor": ["Marker B"]}]})
    return base


class RelativeHitTests(unittest.TestCase):
    def test_relative_hit_arithmetic_and_zero(self):
        result = relative_hit_metrics({"C": 8, "D": 4, "E": 0}, ["C", "D", "E"])
        self.assertEqual(result["scores"], {"C": 100, "D": 50, "E": 0})
        self.assertEqual(result["averageHits"], 4)
        self.assertEqual(relative_hit_metrics({}, ["C"])["scores"], {"C": 0})

    def test_legacy_status_and_explicit_thresholds(self):
        self.assertEqual(legacy_hit_status(0, 4), "INACTIVE")
        self.assertEqual(legacy_hit_status(3, 4), "MALEFIC")
        self.assertEqual(legacy_hit_status(4, 4), "NORMAL")
        self.assertEqual(legacy_hit_status(6, 4), "EXALTED")
        thresholds = {"EXALTED": {"min": 85, "max": 100}, "WEAK": {"min": 0, "max": 84}}
        self.assertEqual(threshold_status(85, thresholds), "EXALTED")


class AdapterTests(unittest.TestCase):
    def test_career_preserves_conflict_and_source_values(self):
        doc = adapt_report("career", astro_source(), **META)
        self.assertEqual(doc["meta"]["overall"], 72.4)
        self.assertEqual([s["sourceScore"] for s in doc["signals"]], [85, 38])
        self.assertEqual(doc["groups"][0]["sourceScore"], 61.5)
        self.assertEqual(doc["timeline"][0]["start"], 1)
        self.assertTrue(any("61.5" in issue["conflict"] for issue in doc["integrityIssues"]))

    def test_money_adapter_has_no_invented_groups_or_rankings(self):
        source = astro_source()
        source["section3_analysis"] = source.pop("section4_analysis")
        source["section4_areas_of_concern"] = source["section5_areas_of_concern"]
        source["section10_transformation_timeline"] = source["section14_transformation_timeline"]
        doc = adapt_report("money", source, **META)
        self.assertEqual(doc["groups"], [])
        self.assertEqual(doc["rankings"], [])
        self.assertEqual(doc["meta"]["overall"], 72.4)

    def test_relationship_adapter_uses_source_categories(self):
        doc = adapt_report("relationship", astro_source(), **META)
        self.assertEqual(len(doc["groups"]), 1)
        self.assertEqual(doc["strengths"][0]["name"], "Ashwini")

    def test_planetary_adapter_nine_signals_and_dynamic_statuses(self):
        names = "Sun Moon Mars Mercury Jupiter Venus Saturn Rahu Ketu".split()
        rows = [{"planet": name, "score": 100 - i * 10, "status": "EXALTED" if i == 0 else "NORMAL" if i < 3 else "AFFLICTED" if i < 5 else "WEAK" if i < 8 else "DEPLETED", "key_body_areas": "Synthetic area"} for i, name in enumerate(names)]
        counts = {key.lower(): sum(row["status"] == key for row in rows) for key in ["EXALTED", "NORMAL", "AFFLICTED", "WEAK", "DEPLETED"]}
        source = {"report_title": "Synthetic planetary", "profile_at_a_glance": rows,
                  "executive_summary": {"overall_score": 60, "planetary_health_summary": counts,
                                        "strongest_planets": [{"planet": "Sun", "score": 100, "body_areas": "Synthetic area"}],
                                        "most_afflicted_planets": [{"planet": "Ketu", "score": 20, "body_areas": "Synthetic area"}]}}
        doc = adapt_report("planetary", source, **META)
        self.assertEqual(len(doc["signals"]), 9)
        self.assertEqual(len(doc["statuses"]), 5)
        self.assertEqual(doc["opportunities"][0]["name"], "Ketu")

    def test_emotional_raw_hits_not_relabelled_as_source_scores(self):
        doc = adapt_report("emotional", wellness_source("emotional"), **META)
        self.assertEqual(doc["signals"][1]["displayValue"], "1 hits")
        self.assertIsNone(doc["signals"][1]["sourceScore"])
        self.assertEqual(doc["signals"][1]["score"], 9.1)
        self.assertEqual(doc["signals"][11]["score"], 100)
        self.assertEqual(doc["meta"]["overall"], 50)
        self.assertEqual(doc["groups"][0]["sourceScore"], None)

    def test_physical_preserves_source_opportunities(self):
        doc = adapt_report("physical", wellness_source("physical"), **META)
        self.assertEqual(doc["opportunities"][0]["name"], "D#")
        self.assertEqual(doc["strengths"][0]["displayValue"], "1 hits")

    def test_biomarker_null_overall_and_category_percentage(self):
        doc = adapt_report("biomarker", wellness_source("blood"), **META)
        self.assertIsNone(doc["meta"]["overall"])
        self.assertEqual(doc["groups"][0]["sourceScore"], 50)
        self.assertIn("No overall", doc["meta"]["overallBasis"])

    def test_validation_rejects_duplicate_and_bad_status_total(self):
        doc = adapt_report("emotional", wellness_source("emotional"), **META)
        duplicate = copy.deepcopy(doc)
        duplicate["signals"][1]["id"] = duplicate["signals"][0]["id"]
        with self.assertRaises(ReportContractError):
            validate_common_report(duplicate)
        bad = copy.deepcopy(doc)
        bad["statuses"][0]["count"] += 1
        with self.assertRaises(ReportContractError):
            validate_common_report(bad)

    def test_adapters_are_deterministic_and_json_serializable(self):
        for report_type, source in [("career", astro_source()), ("emotional", wellness_source("emotional")),
                                    ("physical", wellness_source("physical")), ("biomarker", wellness_source("blood"))]:
            first = adapt_report(report_type, source, **META)
            second = adapt_report(report_type, copy.deepcopy(source), **META)
            self.assertEqual(json.dumps(first, sort_keys=True), json.dumps(second, sort_keys=True))


if __name__ == "__main__":
    unittest.main(verbosity=2)
