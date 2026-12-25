"""Shared presentation adapter for Planetary, Money, and Relationship reports.

Scoring engines remain unchanged; this module only normalizes their public JSON
for the common chart and PDF template.
"""

REPORT_CONFIGS = {
    "planetary": {
        "label": "Planetary", "title": "ASTRO PLANETARY", "accent": "FREQUENCY ANALYSIS",
        "subtitle": "Your Complete Physical & Karmic Blueprint — 9 Planets",
        "score_label": "Overall vitality", "point_label": "Planets", "file_prefix": "Planetary",
        "disclaimer": "This report is a reflective wellness and development tool based on the supplied VoiceMatrix scoring model. It is not a medical diagnosis or a guarantee of health outcomes. Use qualified professional advice for health decisions.",
        "sections": [
            ("introduction", "Introduction", "Planetary energies and physical expression"),
            ("voice_reveals", "What Your Voice Reveals", "Planetary readings and frequency states"),
            ("executive_summary", "Executive Summary", "Composite vitality and priority patterns"),
            ("profile_at_a_glance", "Profile at a Glance", "Nine-planet status matrix"),
            ("detailed_planets", "Detailed Planetary Analysis", "Complete generated interpretation for every planet"),
            ("strength_summary", "Strength Summary", "Strongest and most vulnerable planetary signals"),
            ("health_mapping", "Health Mapping", "Body systems, strengths, and vulnerability areas"),
            ("disease_predispositions", "Preventive Priorities", "Generated risks and recommended checkups"),
            ("karmic_patterns", "Karmic Patterns", "Dosha analysis and generated life lessons"),
            ("remedies", "Remedies", "Complete planetary remediation output"),
            ("balancing_plan", "Balancing Plan", "Generated daily and longer-term integration"),
            ("conclusion", "Conclusion", "Priority actions and closing guidance"),
            ("appendix", "Appendix", "Complete mapping, glossary, and calculation method"),
        ],
    },
    "money": {
        "label": "Money", "title": "MONEY NAKSHATRA", "accent": "FREQUENCY ANALYSIS",
        "subtitle": "Your Wealth & Abundance Blueprint — 8 Nakshatras",
        "score_label": "Overall money score", "point_label": "Nakshatras", "file_prefix": "Money",
        "disclaimer": "This report is a reflective financial-development tool based on the supplied VoiceMatrix scoring model. It does not guarantee income, wealth, business success, or investment outcomes. Use independent qualified advice for financial decisions.",
        "sections": [
            ("section1_introduction", "Introduction", "Money Nakshatras and the voice as a wealth instrument"),
            ("section2_status_definitions", "Nakshatra States", "Status thresholds and financial meanings"),
            ("section3_analysis", "Frequency Analysis", "Eight readings and classification"),
            ("section4_areas_of_concern", "Areas of Concern", "Prioritised financial activation areas"),
            ("section5_golden_rules", "Golden Rules", "The operating principle for every Money Nakshatra"),
            ("section6_detailed_analysis", "Detailed Nakshatra Readings", "Complete generated interpretation for every reading"),
            ("section7_dosha_analysis", "Dosha Analysis", "Violated rules, patterns, and financial consequences"),
            ("section8_remediation", "Remediation Protocol", "First principles and activation sequence"),
            ("section9_daily_practices", "Daily Practices", "Morning, workday, evening, and weekly integration"),
            ("section10_transformation_timeline", "Transformation Timeline", "Generated milestones and expectations"),
            ("section11_success_indicators", "Success Indicators", "Measured baseline and progress markers"),
            ("section12_conclusion", "Conclusion", "Strengths, growth areas, and immediate actions"),
            ("appendix", "Appendix", "Complete mapping, glossary, and calculation method"),
        ],
    },
    "relationship": {
        "label": "Relationship", "title": "RELATIONSHIP NAKSHATRA", "accent": "FREQUENCY ANALYSIS",
        "subtitle": "Your Blueprint for Love, Connection & Harmony — 12 Nakshatras",
        "score_label": "Overall relationship score", "point_label": "Nakshatras", "file_prefix": "Relationship",
        "disclaimer": "This report is a reflective relationship-development tool based on the supplied VoiceMatrix scoring model. It does not guarantee relationship outcomes or compatibility. Use it alongside consent, communication, circumstances, and qualified support where needed.",
        "sections": [
            ("section1_introduction", "Introduction", "Relationship Nakshatras and the four connection categories"),
            ("section2_categories", "Relationship Categories", "The complete relational archetype framework"),
            ("section3_status_definitions", "Nakshatra States", "Status thresholds and relationship meanings"),
            ("section4_analysis", "Frequency Analysis", "Twelve readings and four category averages"),
            ("section5_areas_of_concern", "Areas of Concern", "Prioritised relationship activation areas"),
            ("section6_golden_rules", "Golden Rules", "The operating principle for every Relationship Nakshatra"),
            ("section7_detailed_analysis", "Detailed Nakshatra Readings", "Complete generated interpretation for every reading"),
            ("section8_root_cause", "Root Cause Analysis", "Category patterns and the complete relationship cycle"),
            ("section9_superpowers", "Relationship Superpowers", "Strongest signals and how to apply them"),
            ("section10_activation_plan", "Activation Protocol", "Generated three-month activation sequence"),
            ("section11_daily_practices", "Daily Practices", "Daily and weekly relationship integration"),
            ("section12_transformation_timeline", "Transformation Timeline", "Generated milestones and expectations"),
            ("section13_success_indicators", "Success Indicators", "Measured baseline and progress markers"),
            ("section14_couples_invitation", "Couples Invitation", "Generated shared-practice guidance"),
            ("section15_conclusion", "Conclusion", "Priority actions and closing guidance"),
            ("appendix", "Appendix", "Complete mapping, glossary, and calculation method"),
        ],
    },
}


def cover(report):
    return report.get("cover_page") or report.get("cover") or {"client_name": "Client", "scan_date": "—", "report_id": "VMREPORT"}


def points(kind, report):
    if kind == "planetary":
        rows = report.get("profile_at_a_glance", [])
        details = report.get("detailed_planets", [])
    elif kind == "money":
        rows = report.get("section3_analysis", {}).get("status_map", [])
        details = []
    else:
        rows = report.get("section4_analysis", {}).get("status_map", [])
        details = []
    result = []
    for item in rows:
        name = item.get("nakshatra") or item.get("planet") or item.get("name")
        detail = next((entry for entry in details if entry.get("planet") == name), {})
        merged = {**detail, **item}
        merged.update({"name": name, "planet": name, "score": float(item.get("score", 0)), "status": item.get("status", "INACTIVE")})
        result.append(merged)
    return result


def analysis(kind, report):
    if kind == "planetary":
        summary = report.get("executive_summary", {})
        counts = summary.get("planetary_health_summary", {})
        return {"overall_score": float(summary.get("overall_score", 0)), "status_breakdown": {key.upper(): value for key, value in counts.items()}}
    source = report.get("section3_analysis" if kind == "money" else "section4_analysis", {})
    return {"overall_score": float(source.get("overall_score", 0)), "status_breakdown": source.get("status_breakdown", {})}


def categories(kind, report):
    readings = points(kind, report)
    if kind == "relationship":
        return [{"key": key, "label": key, "score": float(value.get("score", 0)), "members": [p["name"] for p in readings if p.get("category", "").lower() == key]} for key, value in report.get("section4_analysis", {}).get("category_breakdown", {}).items()]
    group_key = "element" if kind == "planetary" else "planet"
    groups = {}
    for point in readings:
        key = point.get(group_key) or point.get("category")
        if key:
            groups.setdefault(key, []).append(point)
    return [{"key": key, "label": key, "members": [p["name"] for p in members], "score": round(sum(p["score"] for p in members) / len(members), 1)} for key, members in groups.items()]


def concerns(kind, report):
    if kind == "planetary":
        result = []
        for index, item in enumerate(report.get("executive_summary", {}).get("most_afflicted_planets", [])):
            if not item.get("planet") or item["planet"] == "None":
                continue
            match = next((p for p in points(kind, report) if p["name"] == item["planet"]), {})
            result.append({**item, "nakshatra": item["planet"], "priority": index + 1, "current_score": item.get("score", 0), "target_score": 70, "status": match.get("status", "WEAK"), "impact": item.get("key_risk") or item.get("body_areas") or "Priority balancing area"})
        return result
    key = "section4_areas_of_concern" if kind == "money" else "section5_areas_of_concern"
    return report.get(key, {}).get("priority_list", [])


def humanize(key):
    import re
    text = re.sub(r"^section\d+_", "", str(key)).replace("_", " ")
    return " ".join(word[:1].upper() + word[1:] for word in text.split())
