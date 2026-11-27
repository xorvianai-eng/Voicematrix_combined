# backend/report_generator/career_nakshatra.py
# CAREER NAKSHATRA FREQUENCY ANALYSIS - REAL VBS SCORING

from .career_data import (
    CAREER_NAKSHATRAS,
    CATEGORIES,
    CATEGORY_DEFINITIONS,
    RULING_PLANETS,
    CAREER_ARCHETYPES,
    GOLDEN_RULES,
    WHEN_HONORED,
    WHEN_VIOLATED,
    ANTI_PATTERNS,
    STATUS_DEFINITIONS,
    SCORE_THRESHOLDS,
    PROFESSIONS,
    CATEGORY_MATCH_EXPLANATIONS,
    SUCCESS_INDICATORS,
    TRANSFORMATION_TIMELINE,
    DAILY_PRACTICES,
    SUCCESS_INDICATORS_TRACKER,
    GLOSSARY,
    CALCULATION_METHOD,
    COMPLETE_MAPPING
)
from datetime import datetime
from collections import defaultdict
import sys

# ==================== INTERNAL MAPPING ====================
NAKSHATRA_NOTE_MAP = {
    "Ashwini": "A",
    "Bharani": "A#",
    "Krittika": "B",
    "Rohini": "C",
    "Magha": "C#",
    "Uttara Phalguni": "D",
    "Pushya": "D#",
    "Ashlesha": "E",
    "Dhanishta": "F",
    "Shravana": "F#",
    "Uttara Bhadrapada": "G",
    "Revati": "G#"
}

def career_nakshatra(hit_counts_octave4, client_info=None):
    """
    Generates Career Nakshatra Frequency Analysis report using REAL VBS scoring logic.
    """
    
    # ===== DEBUG =====
    print("="*50)
    print("💼 CAREER NAKSHATRA FUNCTION CALLED")
    print(f"hit_counts_octave4: {hit_counts_octave4}")
    sys.stdout.flush()
    # ===== END DEBUG =====
    
    if client_info is None:
        client_info = {
            "client_name": "Client Name",
            "age_gender": "Age / Gender",
            "scan_date": datetime.now().strftime("%Y-%m-%d %H:%M"),
            "report_id": f"CN{datetime.now().strftime('%y%m%d%H%M%S')}RAND"
        }

    # ========== GET ALL CAREER NAKSHATRAS ==========
    all_career_naks = []
    if isinstance(CAREER_NAKSHATRAS, dict):
        for cat_naks in CAREER_NAKSHATRAS.values():
            all_career_naks.extend(cat_naks)
    else:
        all_career_naks = CAREER_NAKSHATRAS

    # ========== COMPUTE HITS AND AVERAGE ==========
    total_hits = 0
    naks_hits = {}
    
    for nak in all_career_naks:
        note = NAKSHATRA_NOTE_MAP.get(nak, "C")
        hits = hit_counts_octave4.get(note, 0)
        naks_hits[nak] = hits
        total_hits += hits

    avg_hits = total_hits / len(all_career_naks) if total_hits else 0
    max_hits = max(naks_hits.values()) if naks_hits.values() else 1

    # ========== BUILD DETAILED NAKSHATRA DATA ==========
    nakshatra_results = []
    status_counts = {"EXALTED": 0, "NORMAL": 0, "WEAK": 0, "MALEFIC": 0, "INACTIVE": 0}
    
    for nak in all_career_naks:
        hits = naks_hits[nak]
        
        # Determine status using same logic as full_nakshatra
        if hits == 0:
            status = "INACTIVE"
        elif hits < avg_hits:
            status = "MALEFIC"
        elif hits < 1.5 * avg_hits:
            status = "NORMAL"
        else:
            status = "EXALTED"
        
        status_counts[status] += 1
        
        # Calculate score percentage based on max hits
        score_pct = round((hits / max_hits) * 100, 1) if max_hits else 0
        
        # Get category for this nakshatra
        category = "Other"
        for cat_name, naks_list in CATEGORIES.items():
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
            "archetype": CAREER_ARCHETYPES.get(nak, ""),
            "golden_rule": GOLDEN_RULES.get(nak, ""),
            "when_honored": WHEN_HONORED.get(nak, ""),
            "when_violated": WHEN_VIOLATED.get(nak, ""),
            "anti_patterns": ANTI_PATTERNS.get(nak, []),
            "interpretation": f"Your {nak} energy is {status}. {GOLDEN_RULES.get(nak, '')}"
        })
    
    # Calculate overall score
    overall_score = round(sum(n["score"] for n in nakshatra_results) / len(all_career_naks), 1)
    
    # Calculate category scores
    category_scores = {}
    for cat_name, naks_list in CATEGORIES.items():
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
            "impact": f"Your {nak['status']} {nak['nakshatra']} is creating career blocks: {nak['when_violated']}"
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
        combined_impact = f"Together, your {areas_of_concern[0]['status']} {areas_of_concern[0]['nakshatra']} and {areas_of_concern[1]['status'] if len(areas_of_concern) > 1 else 'other'} energies create a pattern where {areas_of_concern[0]['impact'].lower()}"
    else:
        combined_impact = "Your Career Nakshatras are well-balanced with no immediate areas of concern."
    
    # ========== SUPERPOWERS ==========
    superpowers = [n for n in nakshatra_results if n["score"] >= 70]
    
    # ========== BUILD COMPLETE REPORT ==========
    report = {
        "report_title": "CAREER NAKSHATRA FREQUENCY ANALYSIS",
        "subtitle": "Your Professional Destiny Blueprint",
        
        "section1_introduction": {
            "what_are_career_nakshatras": "Career Nakshatras are specific lunar mansions with potent energy for professional success, leadership, and fulfillment.",
            "five_categories": CATEGORY_DEFINITIONS,
            "voice_as_instrument": "Your voice reveals the activation levels of each Career Nakshatra.",
            "how_transforms": "Understanding your career frequencies transforms your professional life."
        },
        
        "section2_categories": CATEGORY_DEFINITIONS,
        
        "section3_status_definitions": STATUS_DEFINITIONS,
        
        "section4_analysis": {
            "overall_score": overall_score,
            "status_breakdown": status_counts,
            "status_map": nakshatra_results,
            "category_breakdown": {
                "pioneer": {"score": category_scores.get("PIONEER", 0), "nakshatras": []},
                "creator": {"score": category_scores.get("CREATOR", 0), "nakshatras": []},
                "leader": {"score": category_scores.get("LEADER", 0), "nakshatras": []},
                "communicator": {"score": category_scores.get("COMMUNICATOR", 0), "nakshatras": []},
                "achiever": {"score": category_scores.get("ACHIEVER", 0), "nakshatras": []}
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
            } for nak in all_career_naks
        ],
        
        "section7_detailed_analysis": nakshatra_results,
        
        "section8_superpowers": {
            "list": superpowers,
            "how_to_leverage": "Apply your strongest career energies daily."
        },
        
        "section9_career_recommendations": {
            "primary": {
                "category": list(category_scores.keys())[0] if category_scores else "",
                "score": list(category_scores.values())[0] if category_scores else 0,
                "why_fits": "Your strongest career category",
                "top_nakshatras": [],
                "careers": []
            },
            "secondary": None,
            "caution_categories": [],
            "top_5_careers": []
        },
        
        "section10_dos_donts": {
            "dos": [],
            "donts": []
        },
        
        "section11_root_cause": {
            "category_analysis": [],
            "complete_cycle": combined_impact
        },
        
        "section12_activation_plan": {
            "month1": {
                "focus": "Your lowest category",
                "focus_nakshatras": [a["nakshatra"] for a in areas_of_concern[:2]],
                "protocol": [
                    {"area": "Frequency Sounds", "protocol": "Listen to prescribed tracks", "commitment": "15 min"}
                ]
            },
            "month2": {
                "protocol": []
            },
            "month3": {
                "protocol": []
            }
        },
        
        "section13_daily_practices": DAILY_PRACTICES,
        
        "section14_transformation_timeline": TRANSFORMATION_TIMELINE,
        
        "section15_success_indicators": SUCCESS_INDICATORS_TRACKER,
        
        "section16_conclusion": {
            "overall_score": overall_score,
            "natural_category": list(category_scores.keys())[0] if category_scores else "",
            "growth_category": list(category_scores.keys())[-1] if category_scores else "",
            "recurring_pattern": combined_impact,
            "immediate_actions": [
                "Download your prescribed frequency tracks",
                "Begin daily 10-minute practice for your lowest category",
                "Start your career journal",
                "Post the Golden Rules of your weak nakshatras"
            ],
            "invitation": "Your career destiny is written in frequencies that YOU can change."
        },
        
        "appendix": {
            "complete_mapping": COMPLETE_MAPPING,
            "glossary": GLOSSARY,
            "calculation_method": CALCULATION_METHOD
        }
    }
    
    print("="*50)
    print("📤 CAREER REPORT KEYS:", list(report.keys()))
    print("📤 SECTION NAMES:", [k for k in report.keys() if k.startswith('section')])
    print("="*50)
    sys.stdout.flush()
    return report
