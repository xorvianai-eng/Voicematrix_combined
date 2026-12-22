from report_generator.physical import generate_physical_report
from report_generator.emotional import generate_emotional_report
from report_generator.biomarker import generate_biomarker_report

TITLES = {
    "physical": "Physical Health Mapping",
    "emotional": "Emotional Frequency Mapping",
    "blood": "Blood Biomarker Indicators",
}
OCTAVE = {"physical": "5", "emotional": "4", "blood": "6"}
DISPLAY_STATUS = {
    "hyperactive": "strong", "high": "normal", "normal": "normal",
    "low": "weak", "weak": "weak", "missing": "missing",
    "not_reached": "missing", "supported": "normal", "monitor": "weak",
}

def _scan_v3(grid, voice_profile=None):
    octaves = {}
    for k in ("4", "5", "6"):
        notes = grid.get(k) or grid.get(str(k)) or []
        octaves[k] = {"notes": notes}
    return {"octaves": octaves, "voice_profile": voice_profile or {}}

def _finding(area, status, label, text):
    return {
        "area": area,
        "status": DISPLAY_STATUS.get(status, "normal"),
        "v3_status": status,
        "label": label,
        "text": text,
    }

def build_v3_report(report_type, grid, voice_profile=None, client_info=None):
    scan_v3 = _scan_v3(grid, voice_profile)
    if report_type == "physical":
        v3 = generate_physical_report(scan_v3, client_info)
        bal = v3.get("overall", {}).get("balance_percent")
        summary = v3.get("overall", {}).get("interpretation", "")
        findings = []
        for grp in v3.get("areas_to_support", {}).get("by_note", []):
            areas = grp.get("body_areas") or []
            area_txt = ", ".join(areas) if areas else "Body-area frequency"
            findings.append(_finding(area_txt, grp.get("status"), grp.get("label"), f"{area_txt}: {grp.get('label')}."))
        for imm in v3.get("immunity_support", {}).get("areas", []):
            if imm.get("state") == "monitor":
                findings.append(_finding(imm.get("area", "Immunity support"), imm.get("status"), imm.get("label"), f"{imm.get('area')}: {imm.get('label')}."))
        if not findings and summary:
            findings.append(_finding("Overall physical balance", "normal", "Balanced", summary))
        priority = [{"area": f["area"], "status": f["label"]} for f in findings]
    elif report_type == "emotional":
        v3 = generate_emotional_report(scan_v3, client_info)
        bal = v3.get("overall", {}).get("balance_percent")
        summary = v3.get("overall", {}).get("interpretation", "")
        findings = []
        for grp in v3.get("positive_traits", {}).get("by_note", []):
            traits = ", ".join(grp.get("traits") or [])
            if traits:
                findings.append(_finding("Positive traits", "normal", "Balanced", f"Balanced traits: {traits}."))
        for grp in v3.get("patterns_to_work_on", {}).get("by_note", []):
            pats = ", ".join(grp.get("patterns") or [])
            if pats:
                findings.append(_finding("Patterns to work on", grp.get("status"), grp.get("label"), f"Emotional themes: {pats}."))
        for grp in v3.get("coping", {}).get("over_engaged_by_note", []):
            pats = ", ".join(grp.get("patterns") or [])
            if pats:
                findings.append(_finding("Coping patterns", "hyperactive", "Over-engaged", f"Over-engaged themes: {pats}."))
        if not findings and summary:
            findings.append(_finding("Overall emotional balance", "normal", "Balanced", summary))
        priority = [{"area": f["area"], "status": f["label"]} for f in findings]
    else:
        v3 = generate_biomarker_report(scan_v3, client_info)
        cats = v3.get("categories", [])
        percents = [c.get("percent") for c in cats if c.get("percent") is not None]
        bal = round(sum(percents) / len(percents)) if percents else None
        summary = "Blood biomarker wellness indicators based on octave 6 vocal frequencies."
        findings = []
        for c in cats:
            if c.get("percent") is None and not c.get("monitor") and not c.get("supported"):
                continue
            mon = ", ".join(c.get("markers_to_monitor") or [])
            txt = f"{c['category']}: {c.get('percent')}% supported."
            if mon:
                txt += f" Monitor: {mon}."
            findings.append(_finding(c["category"], "monitor" if c.get("monitor") else "normal", f"{c.get('supported', 0)}/{c.get('total', 0)} supported", txt))
        if not findings and v3.get("not_reached", {}).get("all"):
            findings.append(_finding("Blood biomarker range", "missing", "Not reached", "Octave 6 was not reached by this vocal range."))
        priority = [{"area": c["category"], "status": f"{c.get('monitor', 0)} to monitor"} for c in cats if c.get("monitor")]
    return {
        "type": report_type,
        "title": TITLES[report_type],
        "octave": OCTAVE[report_type],
        "balance_score": bal if bal is not None else 0,
        "summary": summary or "Voice frequency wellness report.",
        "findings": findings,
        "priority_areas": priority,
        "disclaimer": v3.get("disclaimer", ""),
        "v3": v3,
    }
