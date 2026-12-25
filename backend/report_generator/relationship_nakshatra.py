# backend/report_generator/relationship_nakshatra.py
# RELATIONSHIP NAKSHATRA FREQUENCY ANALYSIS - REAL VBS SCORING

from .relationship_data import (
    RELATIONSHIP_NAKSHATRAS,
    CATEGORY_DEFINITIONS,
    RULING_PLANETS,
    RELATIONSHIP_ARCHETYPES,
    GOLDEN_RULES,
    WHEN_HONORED,
    WHEN_VIOLATED,
    ANTI_PATTERNS,
    STATUS_DEFINITIONS,
    SCORE_THRESHOLDS,
    PATTERN_DESCRIPTIONS,
    CATEGORY_PATTERNS,
    COMPLETE_CYCLE_DESCRIPTIONS,
    TRANSFORMATION_TIMELINE,
    DAILY_PRACTICES,
    SUCCESS_INDICATORS,
    INACTION_CONSEQUENCES,
    GLOSSARY,
    CALCULATION_METHOD,
    COMPLETE_MAPPING
)
from .data_loader import load_nakshatra_map
from datetime import datetime
from collections import defaultdict
import sys

# The print package contains exactly these 12 nakshatras. Keep this report
# list local so broader reference data can remain available for other packages.
RELATIONSHIP_REPORT_NAKSHATRAS = [
    "Ashwini",
    "Rohini",
    "Purva Phalguni",
    "Mrigashirsha",
    "Shravana",
    "Ardra",
    "Bharani",
    "Uttara Phalguni",
    "Purva Ashadha",
    "Revati",
    "Punarvasu",
    "Uttara Ashadha",
]
RELATIONSHIP_REPORT_CATEGORIES = {
    "INITIATION": ["Ashwini", "Rohini", "Purva Phalguni"],
    "COMMUNICATION": ["Mrigashirsha", "Shravana", "Ardra"],
    "COMMITMENT": ["Bharani", "Uttara Phalguni", "Purva Ashadha"],
    "HEALING": ["Revati", "Punarvasu", "Uttara Ashadha"],
}
RELATIONSHIP_REPORT_NAKSHATRA_SET = set(RELATIONSHIP_REPORT_NAKSHATRAS)
RELATIONSHIP_REPORT_MAPPING = [
    entry for entry in COMPLETE_MAPPING
    if entry.get("nakshatra") in RELATIONSHIP_REPORT_NAKSHATRA_SET
]

# ==================== INTERNAL MAPPING ====================
# One nakshatra = one note, globally: taken from the master map in data_loader.py.
NAKSHATRA_NOTE_MAP = {nak: row["note"] for nak, row in load_nakshatra_map().items()}


# --- scoring calibration + threshold helpers ---
DENOMINATOR_FACTOR = 1.08


def _threshold_num(v):
    if isinstance(v, dict):
        return v.get("min", 0)
    if isinstance(v, (tuple, list)):
        return v[0] if v else 0
    try:
        return float(v)
    except Exception:
        return 0


def _get_thresholds():
    th = {"EXALTED": 70, "NORMAL": 50, "WEAK": 20, "MALEFIC": 0}
    if isinstance(SCORE_THRESHOLDS, dict):
        for k in ("EXALTED", "NORMAL", "WEAK", "MALEFIC"):
            if k in SCORE_THRESHOLDS:
                th[k] = _threshold_num(SCORE_THRESHOLDS[k])
    return th


def _status_for(score, hits, thresholds):
    if hits == 0:
        return "INACTIVE"
    for status in ("EXALTED", "NORMAL", "WEAK"):
        if score >= thresholds.get(status, 0):
            return status
    return "MALEFIC"


def _score_from_hits(hits, max_hits):
    if not max_hits:
        return 0.0
    denom = max_hits * DENOMINATOR_FACTOR
    return round(min(100.0, (hits / denom) * 100.0), 1)



def relationship_nakshatra(hit_counts_octave4, client_info=None):
    """
    Generates Relationship Nakshatra Frequency Analysis report using REAL VBS scoring logic.
    """

    if client_info is None:
        client_info = {
            "client_name": "Client Name",
            "age_gender": "Age / Gender",
            "scan_date": datetime.now().strftime("%Y-%m-%d %H:%M"),
            "report_id": f"RN{datetime.now().strftime('%y%m%d%H%M%S')}RAND"
        }

    # ========== COMPUTE HITS AND AVERAGE FOR RELATIONSHIP NAKSHATRAS ==========
    total_hits = 0
    naks_hits = {}

    for nak in RELATIONSHIP_REPORT_NAKSHATRAS:
        note = NAKSHATRA_NOTE_MAP[nak]
        hits = hit_counts_octave4.get(note, 0)
        naks_hits[nak] = hits
        total_hits += hits

    avg_hits = total_hits / len(RELATIONSHIP_REPORT_NAKSHATRAS) if total_hits else 0
    max_hits = max(naks_hits.values()) if naks_hits.values() else 1

    # ========== BUILD DETAILED NAKSHATRA DATA ==========
    nakshatra_results = []
    status_counts = {"EXALTED": 0, "NORMAL": 0, "WEAK": 0, "MALEFIC": 0, "INACTIVE": 0}

    thresholds = _get_thresholds()

    for nak in RELATIONSHIP_REPORT_NAKSHATRAS:
        hits = naks_hits[nak]
        score_pct = _score_from_hits(hits, max_hits)
        status = _status_for(score_pct, hits, thresholds)
        status_counts[status] += 1

        # Get category for this nakshatra
        category = "Other"
        for cat_name, naks_list in RELATIONSHIP_REPORT_CATEGORIES.items():
            if nak in naks_list:
                category = cat_name
                break

        # Create result object
        nakshatra_results.append({
            "nakshatra": nak,
            "planet": RULING_PLANETS.get(nak, ""),
            "score": score_pct,
            "status": status,
            "category": category,
            "archetype": RELATIONSHIP_ARCHETYPES.get(nak, ""),
            "golden_rule": GOLDEN_RULES.get(nak, ""),
            "when_honored": WHEN_HONORED.get(nak, ""),
            "when_violated": WHEN_VIOLATED.get(nak, ""),
            "anti_patterns": ANTI_PATTERNS.get(nak, []),
            "interpretation": f"Your {nak} energy is {status}. {GOLDEN_RULES.get(nak, '')}"
        })

    # Calculate overall score
    overall_score = round(sum(n["score"] for n in nakshatra_results) / len(RELATIONSHIP_REPORT_NAKSHATRAS), 1)

    # Calculate category scores
    category_scores = {}
    for cat_name, naks_list in RELATIONSHIP_REPORT_CATEGORIES.items():
        cat_scores = [n["score"] for n in nakshatra_results if n["nakshatra"] in naks_list]
        if cat_scores:
            category_scores[cat_name] = round(sum(cat_scores) / len(cat_scores), 1)
        else:
            category_scores[cat_name] = 0

    # Sort for classification
    exalted = [n for n in nakshatra_results if n["status"] == "EXALTED"]
    normal = [n for n in nakshatra_results if n["status"] == "NORMAL"]
    weak = [n for n in nakshatra_results if n["status"] == "WEAK"]
    malefic = [n for n in nakshatra_results if n["status"] == "MALEFIC"]
    inactive = [n for n in nakshatra_results if n["status"] == "INACTIVE"]
    malefic_inactive = malefic + inactive

    # ========== AREAS OF CONCERN ==========
    areas_of_concern = []

    # Add Malefic/Inactive first
    malefic_inactive_sorted = sorted(malefic_inactive, key=lambda x: x["score"])
    for i, nak in enumerate(malefic_inactive_sorted[:3]):
        areas_of_concern.append({
            "priority": i + 1,
            "nakshatra": nak["nakshatra"],
            "category": nak["category"],
            "status": nak["status"],
            "current_score": nak["score"],
            "target_score": 50,
            "impact": f"Your {nak['status']} {nak['nakshatra']} is creating relationship blocks: {nak['when_violated']}"
        })

    # Then add Weak
    weak_sorted = sorted(weak, key=lambda x: x["score"])
    for i, nak in enumerate(weak_sorted[:2]):
        areas_of_concern.append({
            "priority": len(areas_of_concern) + 1,
            "nakshatra": nak["nakshatra"],
            "category": nak["category"],
            "status": nak["status"],
            "current_score": nak["score"],
            "target_score": 70,
            "impact": f"Your {nak['status']} {nak['nakshatra']} needs activation: {nak['when_violated']}"
        })

    # Combined impact
    if areas_of_concern:
        if len(areas_of_concern) > 1:
            second = f"{areas_of_concern[1]['status']} {areas_of_concern[1]['nakshatra']}"
        else:
            second = "other"
        combined_impact = f"Together, your {areas_of_concern[0]['status']} {areas_of_concern[0]['nakshatra']} and {second} energies create a pattern where {areas_of_concern[0]['impact'].lower()}"
    else:
        combined_impact = "Your Relationship Nakshatras are well-balanced with no immediate areas of concern."

    # ========== SUPERPOWERS ==========
    superpowers = [n for n in nakshatra_results if n["score"] >= 70]
    ranked_categories = sorted(category_scores, key=category_scores.get)
    growth_category = ranked_categories[0] if ranked_categories else ""
    strength_category = ranked_categories[-1] if ranked_categories else ""

    activation_items = malefic_inactive + weak
    def protocol_rows(items, commitment):
        return [{
            "area": item["nakshatra"],
            "practice": f"Honor the Golden Rule: {item['golden_rule']}",
            "commitment": commitment,
        } for item in items]

    activation_plan = {
        "first_principles": [{
            "nakshatra": item["nakshatra"],
            "stop": item["when_violated"],
            "start": item["golden_rule"],
        } for item in activation_items[:4]],
        "month1": {
            "focus_categories": ranked_categories[:2],
            "protocol": protocol_rows(activation_items[:3], "10–15 minutes daily"),
            "goal": "Raise deficient frequencies to 50%+",
        },
        "month2": {
            "protocol": protocol_rows((activation_items[3:] + normal)[:3], "Daily practice plus weekly review"),
            "goal": "Bring Weak Nakshatras to Normal",
        },
        "month3": {
            "protocol": protocol_rows((superpowers or normal)[:3], "Maintain strengths through conscious practice"),
            "goal": "Raise Normal frequencies toward Exalted",
        },
    }
    success_indicators = {key: list(values) for key, values in SUCCESS_INDICATORS.items()}
    success_indicators["baseline"] = [
        f"Overall Relationship Score: {overall_score}%",
        f"Initiation Category: {category_scores.get('INITIATION', 0)}%",
        f"Communication Category: {category_scores.get('COMMUNICATION', 0)}%",
        f"Commitment Category: {category_scores.get('COMMITMENT', 0)}%",
        f"Healing Category: {category_scores.get('HEALING', 0)}%",
    ]
    couples_invitation = {
        "shared_practice": "When both partners consent, compare the strongest and growth categories without blame. Choose one Golden Rule to practise together for one week.",
        "discussion_prompts": [
            f"What helps us experience more {strength_category.lower()} together?" if strength_category else "What currently supports our connection?",
            f"What small action would support our {growth_category.lower()} patterns?" if growth_category else "What pattern needs conscious attention?",
            "What should we pause, and what would a respectful alternative look like?",
        ],
        "boundary": "This is a voluntary reflection exercise, not a compatibility verdict or a substitute for professional support.",
    }

    # ========== BUILD COMPLETE REPORT ==========
    report = {
        "report_title": "RELATIONSHIP NAKSHATRA FREQUENCY ANALYSIS",
        "subtitle": "Your Blueprint for Love, Connection & Harmony",
        "cover": client_info,

        "section1_introduction": {
            "what_are_relationship_nakshatras": "Relationship Nakshatras are specific lunar mansions that govern love, connection, and partnership.",
            "four_categories": CATEGORY_DEFINITIONS,
            "voice_as_instrument": "Your voice reveals the activation levels of each Relationship Nakshatra.",
            "how_transforms": "Understanding your relationship frequencies transforms your love life."
        },

        "section2_categories": CATEGORY_DEFINITIONS,

        "section3_status_definitions": STATUS_DEFINITIONS,

        "section4_analysis": {
            "overall_score": overall_score,
            "status_breakdown": status_counts,
            "status_map": nakshatra_results,
            "category_breakdown": {
                "initiation": {"score": category_scores.get("INITIATION", 0), "nakshatras": RELATIONSHIP_REPORT_CATEGORIES["INITIATION"]},
                "communication": {"score": category_scores.get("COMMUNICATION", 0), "nakshatras": RELATIONSHIP_REPORT_CATEGORIES["COMMUNICATION"]},
                "commitment": {"score": category_scores.get("COMMITMENT", 0), "nakshatras": RELATIONSHIP_REPORT_CATEGORIES["COMMITMENT"]},
                "healing": {"score": category_scores.get("HEALING", 0), "nakshatras": RELATIONSHIP_REPORT_CATEGORIES["HEALING"]}
            }
        },

        "section5_areas_of_concern": {
            "priority_list": areas_of_concern,
            "combined_impact": combined_impact
        },

        "section6_golden_rules": [
            {
                "nakshatra": nak,
                "core_requirement": GOLDEN_RULES.get(nak, ""),
                "when_honored": WHEN_HONORED.get(nak, ""),
                "when_violated": WHEN_VIOLATED.get(nak, "")
            } for nak in RELATIONSHIP_REPORT_NAKSHATRAS
        ],

        "section7_detailed_analysis": nakshatra_results,

        "section8_root_cause": {
            "overall_score": overall_score,
            "category_scores": category_scores,
            "patterns": {},
            "complete_cycle": combined_impact
        },

        "section9_superpowers": {
            "list": superpowers,
            "how_to_leverage": "Apply your strongest relationship energies daily."
        },

        "section10_activation_plan": activation_plan,

        "section11_daily_practices": DAILY_PRACTICES,

        "section12_transformation_timeline": TRANSFORMATION_TIMELINE,

        "section13_success_indicators": success_indicators,

        "section14_couples_invitation": couples_invitation,

        "section15_conclusion": {
            "overall_score": overall_score,
            "strength_category": strength_category,
            "growth_category": growth_category,
            "recurring_pattern": combined_impact,
            "inaction_consequences": [f"{category}: {INACTION_CONSEQUENCES.get(category.title(), 'Review this category consciously.')}" for category in ranked_categories[:2]],
            "immediate_actions": [
                "Download your prescribed frequency tracks",
                "Begin daily 10-minute practice for your lowest category",
                "Start your relationship journal",
                "Notice your patterns without judgment"
            ],
            "invitation": "Your relationship destiny is written in frequencies that YOU can change."
        },

        "appendix": {
            "complete_mapping": RELATIONSHIP_REPORT_MAPPING,
            "glossary": GLOSSARY,
            "calculation_method": CALCULATION_METHOD
        }
    }

    return report
