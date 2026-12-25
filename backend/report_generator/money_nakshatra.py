# backend/report_generator/money_nakshatra.py
# MONEY NAKSHATRA FREQUENCY ANALYSIS - REAL VBS SCORING FROM FULL NAKSHATRA

from .money_data import (
    MONEY_NAKSHATRAS,
    RULING_PLANETS,
    WEALTH_ARCHETYPES,
    GOLDEN_RULES,
    WHEN_HONORED,
    WHEN_VIOLATED,
    ANTI_PATTERNS,
    STATUS_DEFINITIONS,
    SCORE_THRESHOLDS,
    COMPLETE_MAPPING,
    GLOSSARY,
    CALCULATION_METHOD,
    REMEDIATION_PROTOCOL,
    TRANSFORMATION_TIMELINE,
    SUCCESS_INDICATORS
)
from .data_loader import load_nakshatra_map
from datetime import datetime
from collections import defaultdict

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


def money_nakshatra(hit_counts_octave4, client_info=None):
    """
    Generates Money Nakshatra Frequency Analysis report using REAL VBS scoring logic.
    Follows same calculation method as full_nakshatra.py
    """
    
    
    if client_info is None:
        client_info = {
            "client_name": "Client Name",
            "age_gender": "Age / Gender",
            "scan_date": datetime.now().strftime("%Y-%m-%d %H:%M"),
            "report_id": f"MN{datetime.now().strftime('%y%m%d%H%M%S')}RAND"
        }

    # ========== COMPUTE HITS AND AVERAGE FOR MONEY NAKSHATRAS ==========
    total_hits = 0
    naks_hits = {}
    
    for nak in MONEY_NAKSHATRAS:
        note = NAKSHATRA_NOTE_MAP[nak]  # every report nakshatra must be mapped; no silent "C" fallback
        hits = hit_counts_octave4.get(note, 0)
        naks_hits[nak] = hits
        total_hits += hits

    avg_hits = total_hits / len(MONEY_NAKSHATRAS) if total_hits else 0
    max_hits = max(naks_hits.values()) if naks_hits.values() else 1

    # ========== BUILD DETAILED NAKSHATRA DATA ==========
    nakshatra_results = []
    status_counts = {"EXALTED": 0, "NORMAL": 0, "WEAK": 0, "MALEFIC": 0, "INACTIVE": 0}
    
    thresholds = _get_thresholds()

    for nak in MONEY_NAKSHATRAS:
        hits = naks_hits[nak]
        score_pct = _score_from_hits(hits, max_hits)
        status = _status_for(score_pct, hits, thresholds)
        status_counts[status] += 1
        
        # Create result object
        nakshatra_results.append({
            "nakshatra": nak,
            "planet": RULING_PLANETS[nak],
            "score": score_pct,
            "status": status,
            "archetype": WEALTH_ARCHETYPES[nak],
            "golden_rule": GOLDEN_RULES[nak],
            "when_honored": WHEN_HONORED[nak],
            "when_violated": WHEN_VIOLATED[nak],
            "anti_patterns": ANTI_PATTERNS[nak],
            "interpretation": f"Your {nak} energy is {status}. {GOLDEN_RULES[nak]}"
        })
    
    # Calculate overall score (average of all 8)
    overall_score = round(sum(n["score"] for n in nakshatra_results) / len(MONEY_NAKSHATRAS), 1)
    
    # Sort for classification
    exalted = [n for n in nakshatra_results if n["status"] == "EXALTED"]
    normal = [n for n in nakshatra_results if n["status"] == "NORMAL"]
    weak = [n for n in nakshatra_results if n["status"] == "WEAK"]
    malefic = [n for n in nakshatra_results if n["status"] == "MALEFIC"]
    inactive = [n for n in nakshatra_results if n["status"] == "INACTIVE"]
    malefic_inactive = malefic + inactive
    
    # ========== AREAS OF CONCERN ==========
    areas_of_concern = []
    
    # Add Malefic/Inactive first (sorted by score ascending)
    malefic_inactive_sorted = sorted(malefic_inactive, key=lambda x: x["score"])
    for i, nak in enumerate(malefic_inactive_sorted[:3]):
        areas_of_concern.append({
            "priority": i + 1,
            "nakshatra": nak["nakshatra"],
            "status": nak["status"],
            "current_score": nak["score"],
            "target_score": 50,
            "impact": f"Your {nak['status']} {nak['nakshatra']} is creating financial blocks: {nak['when_violated']}"
        })
    
    # Then add Weak
    weak_sorted = sorted(weak, key=lambda x: x["score"])
    for i, nak in enumerate(weak_sorted[:2]):
        areas_of_concern.append({
            "priority": len(areas_of_concern) + 1,
            "nakshatra": nak["nakshatra"],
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
        combined_impact = "Your Money Nakshatras are well-balanced with no immediate areas of concern."
    
    # ========== DOSHA ANALYSIS ==========
    dosha_nakshatras = []
    for nak in malefic_inactive + weak:
        # Find the original nakshatra data to get when_violated
        original_nak = next((n for n in nakshatra_results if n["nakshatra"] == nak["nakshatra"]), None)
        dosha_nakshatras.append({
            "nakshatra": nak["nakshatra"],
            "violated_rule": nak["golden_rule"],
            "financial_consequence": original_nak["when_violated"] if original_nak else "Financial blocks"
        })
    
    # ========== FIRST PRINCIPLES ==========
    first_principles = []
    all_naks_for_principles = (malefic_inactive + weak)[:4]
    
    principle_map = {
        "Pushya": {"stop": "Quick schemes, gambling, neglecting resources", "start": "Build systems patiently, protect what you have"},
        "Rohini": {"stop": "Hoarding, copying others, undervaluing beauty", "start": "Create original value, enjoy luxury deservedly"},
        "Hasta": {"stop": "Cutting corners, dishonesty, laziness", "start": "Develop genuine skill, trade fairly"},
        "Purva Phalguni": {"stop": "Using people, transactional connections", "start": "Form genuine partnerships, share joy"},
        "Uttara Phalguni": {"stop": "Ego-driven decisions, selfish leadership", "start": "Lead responsibly, build legacy"},
        "Chitra": {"stop": "Copying, lack of planning, impulsiveness", "start": "Design strategically, execute vision"},
        "Revati": {"stop": "Isolation, distrust, rigid thinking", "start": "Network authentically, stay adaptable"},
        "Dhanishta": {"stop": "Taking all credit, ego, destructive competition", "start": "Share credit, build communities"}
    }
    
    for nak in all_naks_for_principles:
        mapping = principle_map.get(nak["nakshatra"], {"stop": "Stop violating", "start": "Start honoring"})
        first_principles.append({
            "nakshatra": nak["nakshatra"],
            "stop": mapping["stop"],
            "start": mapping["start"]
        })
    
    # ========== SUCCESS INDICATORS ==========
    priority1 = areas_of_concern[0] if areas_of_concern else None
    priority2 = areas_of_concern[1] if len(areas_of_concern) > 1 else None
    
    # ========== BUILD COMPLETE REPORT ==========
    report = {
        "report_title": "MONEY NAKSHATRA FREQUENCY ANALYSIS",
        "subtitle": "Your Wealth & Abundance Blueprint",
        "cover": client_info,
        
        "section1_introduction": {
            "what_are_money_nakshatras": "Money Nakshatras are specific lunar mansions with potent energy for wealth, prosperity, and financial success. In Vedic astrology, these 8 Nakshatras are celebrated for their association with abundance, business acumen, and the ability to attract and manage wealth.",
            "primary_nakshatras": MONEY_NAKSHATRAS,
            "how_voice_reveals": "Your voice is a real-time reflection of your astrological energies. Through advanced frequency analysis, we measure the activation levels of each Money Nakshatra in your vocal spectrum, revealing exactly where your wealth energy flows freely, where it's blocked, and where it's completely missing.",
            "cosmic_connection": "Your birth chart shows your financial POTENTIAL. Your voice shows your CURRENT REALITY. The connection between your cosmic blueprint and financial reality is mediated by vibration—when you vibrate at the frequency of abundance, wealth naturally flows to you."
        },
        
        "section2_status_definitions": STATUS_DEFINITIONS,
        
        "section3_analysis": {
            "overall_score": overall_score,
            "status_breakdown": status_counts,
            "status_map": nakshatra_results,
            "classification": {
                "exalted": exalted,
                "normal": normal,
                "weak": weak,
                "malefic_inactive": malefic_inactive
            }
        },
        
        "section4_areas_of_concern": {
            "priority_list": areas_of_concern,
            "combined_impact": combined_impact
        },
        
        "section5_golden_rules": [
            {
                "nakshatra": nak,
                "core_requirement": GOLDEN_RULES[nak],
                "when_honored": WHEN_HONORED[nak],
                "when_violated": WHEN_VIOLATED[nak]
            } for nak in MONEY_NAKSHATRAS
        ],
        
        "section6_detailed_analysis": nakshatra_results,
        
        "section7_dosha_analysis": {
            "dosha_nakshatras": dosha_nakshatras,
            "root_causes": {
                "violated_rules": [f"{d['nakshatra']}: {d['violated_rule']}" for d in dosha_nakshatras],
                "psychological_patterns": [f"{d['nakshatra']}: Limiting beliefs around wealth and self-worth" for d in dosha_nakshatras],
                "emotional_blocks": [f"{d['nakshatra']}: Fear of financial insecurity and scarcity mindset" for d in dosha_nakshatras],
                "karmic_lessons": [f"{d['nakshatra']}: Learning to trust the flow of abundance" for d in dosha_nakshatras]
            },
            "cost_of_violation": [f"{d['nakshatra']}: {d['financial_consequence']}" for d in dosha_nakshatras]
        },
        
        "section8_remediation": {
            "first_principles": first_principles,
            "activation_plan": REMEDIATION_PROTOCOL,
            "month1_focus": [a["nakshatra"] for a in areas_of_concern[:2]],
            "month2_focus": [a["nakshatra"] for a in areas_of_concern[2:4]] if len(areas_of_concern) > 2 else []
        },
        
        "section9_daily_practices": {
            "morning_ritual": [
                "Sacred Sound listening for your weakest nakshatra",
                "Name mantra chanting",
                "Review Golden Rules for your priority Nakshatras",
                "Intention setting: \"Today I will honor [Nakshatra] by...\""
            ],
            "workday_integration": [
                "Healing Melodies in background",
                "Crystal wearing",
                "Conscious financial decisions aligned with Nakshatra rules",
                "Pause before key money decisions: \"Am I honoring or violating my Nakshatras?\""
            ],
            "evening_practice": [
                "Bija mantra chanting",
                "Journaling: Where did I honor my Nakshatras today?",
                "Journaling: Where did I slip into old patterns?",
                "Journaling: What financial shifts am I noticing?"
            ],
            "weekly_review": [
                "Track financial synchronicities",
                "Note completed financial goals",
                "Re-measure priority nakshatra progress",
                "Identify any Golden Rule violations from the week",
                "Adjust protocol for coming week"
            ]
        },
        
        "section10_transformation_timeline": TRANSFORMATION_TIMELINE,
        
        "section11_success_indicators": {
            "baseline": [
                f"Overall Money Nakshatra Score: {overall_score}%",
                f"Priority #1 Score: {priority1['current_score'] if priority1 else 0}%",
                f"Priority #2 Score: {priority2['current_score'] if priority2 else 0}%"
            ],
            "month1_check_in": [
                "Overall Score improved by 10%+",
                f"Priority #1 moved from {priority1['status'] if priority1 else 'Weak'} to Normal" if priority1 else "Priority areas showing improvement",
                "I notice my financial thought patterns more clearly",
                "I catch myself before violating Golden Rules",
                "I remember to do my daily practices consistently"
            ],
            "month2_check_in": [
                "Overall Score improved by 20%+ from baseline",
                "Priority #1 moved from Weak to Normal",
                "Priority #2 moved to Normal" if priority2 else "All priority areas improving",
                "Golden Rule violations are rare",
                "My income feels more stable",
                "I complete projects I previously postponed"
            ],
            "month3_check_in": [
                "Overall Score improved by 30%+ from baseline",
                "At least one Nakshatra moved to Exalted",
                "Golden Rules are now intuitive",
                "I am attracting better financial opportunities",
                "Financial decisions come more naturally",
                "I feel aligned with my wealth potential"
            ]
        },
        
        "section12_conclusion": {
            "overall_score": overall_score,
            "wealth_superpowers": [s["nakshatra"] for s in exalted[:3]],
            "growth_areas": [g["nakshatra"] for g in (malefic_inactive + weak)[:3]],
            "primary_golden_rule": (malefic_inactive + weak)[0]["golden_rule"] if (malefic_inactive + weak) else "Balance all Money Nakshatras",
            "price_of_violation": [ANTI_PATTERNS[g["nakshatra"]][0] for g in (malefic_inactive + weak)[:3]],
            "immediate_actions": [
                "Download your prescribed frequency tracks",
                "Begin daily 10-minute practice for your lowest category",
                "Start your wealth journal",
                "Post the Golden Rules of your weak nakshatras where you can see them daily"
            ],
            "follow_up": {
                "30_day": "Self-assessment using success indicators",
                "60_day": "Progress evaluation and protocol adjustment",
                "90_day": "Recommended follow-up scan to measure vibrational shifts"
            }
        },
        
        "appendix": {
            "complete_mapping": COMPLETE_MAPPING,
            "glossary": GLOSSARY,
            "calculation_method": CALCULATION_METHOD
        }
    }
    
    return report