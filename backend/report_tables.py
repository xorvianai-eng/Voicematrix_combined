"""Deterministic rule tables mapping each note to a wellness focus area.

Customer-facing copy is written as *risk indicators* with a "confirm with your
physician" framing. There is no diagnosis, no disease-probability claim, and no
alarming organ/condition language. Scores/tables stay intact; only the sentences
are calibrated to be responsible and compliant.

Octave -> report:
  display 4 -> Emotional
  display 5 -> Physical (free)
  display 6 -> Blood Biomarkers
"""

PHYSICAL = {
    "C":  ("Grounding & lower body", "circulation, legs and overall physical stamina"),
    "C#": ("Reproductive & pelvic region", "hydration balance and lower-abdominal wellbeing"),
    "D":  ("Digestive core", "digestion, metabolism and gut comfort"),
    "D#": ("Lower back & kidneys", "fluid balance and lower-back support"),
    "E":  ("Solar plexus & liver", "energy metabolism and detox support"),
    "F":  ("Heart & chest", "cardiovascular rhythm and chest openness"),
    "F#": ("Lungs & breath", "respiratory capacity and breathing ease"),
    "G":  ("Throat & thyroid", "voice, throat comfort and thyroid balance"),
    "G#": ("Shoulders & upper back", "muscular tension in the upper body"),
    "A":  ("Head & sinuses", "head comfort and sinus clarity"),
    "B":  ("Nervous system", "rest, recovery and nervous-system balance"),
}

EMOTIONAL = {
    "C":  ("Security & stability", "feeling grounded and safe"),
    "C#": ("Creativity & flow", "creative expression and adaptability"),
    "D":  ("Confidence & drive", "personal drive and self-assurance"),
    "D#": ("Boundaries", "healthy boundaries and self-respect"),
    "E":  ("Self-worth", "self-esteem and inner steadiness"),
    "F":  ("Compassion & love", "openness in relationships and self-compassion"),
    "F#": ("Expression", "expressing feelings and being heard"),
    "G":  ("Communication", "clear, honest communication"),
    "G#": ("Intuition", "trusting inner guidance"),
    "A":  ("Clarity & focus", "mental clarity and focus"),
    "B":  ("Calm & peace", "emotional calm and letting go of stress"),
}

BLOOD = {
    "C":  ("Iron & oxygen carriers", "energy-carrying blood markers"),
    "C#": ("Hydration & electrolytes", "fluid and electrolyte balance"),
    "D":  ("Blood sugar rhythm", "steady energy and glucose balance"),
    "D#": ("Kidney filtration markers", "waste-clearing balance"),
    "E":  ("Liver enzyme balance", "metabolic and detox markers"),
    "F":  ("Lipid & heart markers", "healthy fat balance for the heart"),
    "F#": ("Oxygenation markers", "oxygen exchange indicators"),
    "G":  ("Thyroid-linked markers", "metabolic-rate indicators"),
    "G#": ("Inflammation markers", "recovery and inflammation balance"),
    "A":  ("Vitamin & mineral balance", "micronutrient sufficiency"),
    "B":  ("Immune resilience markers", "immune and recovery balance"),
}

REPORT_META = {
    "physical": {"table": PHYSICAL, "octave": "5", "title": "Physical Health Mapping",
                 "free": True},
    "emotional": {"table": EMOTIONAL, "octave": "4", "title": "Emotional Frequency Mapping",
                  "free": False},
    "blood": {"table": BLOOD, "octave": "6", "title": "Blood Biomarker Indicators",
              "free": False},
}

DISCLAIMER = (
    "This report is a wellness screening based on the frequency patterns in your voice. "
    "It is a set of risk indicators and areas to observe — not a medical diagnosis, and it "
    "does not predict or confirm any disease. Please confirm any concern with a qualified "
    "physician before making health decisions."
)


def _line(area: str, focus: str, note: str, octave: str, status: str) -> str:
    ref = f"{note}{octave}"
    if status == "normal":
        return (f"{area} ({ref}): resonating in a balanced range — a positive indicator "
                f"for {focus}.")
    if status == "strong":
        return (f"{area} ({ref}): resonating strongly. Energy here is very active; keep an "
                f"eye on {focus} and stay well-rested. Confirm with your physician if you "
                f"notice related discomfort.")
    if status == "weak":
        return (f"{area} ({ref}): registering below its balanced range. A gentle indicator "
                f"to give some attention to {focus}. Confirm with your physician.")
    return (f"{area} ({ref}): not detected in this scan. Consider re-scanning; if it "
            f"persists it may be an indicator worth discussing with your physician "
            f"regarding {focus}.")


def build_report(report_type: str, grid: dict) -> dict:
    meta = REPORT_META[report_type]
    table = meta["table"]
    octave = meta["octave"]
    notes = grid.get(octave, [])
    findings = []
    priority = []
    for entry in notes:
        note = entry["note"]
        status = entry["status"]
        area, focus = table.get(note, (note, "general wellbeing"))
        text = _line(area, focus, note, octave, status)
        findings.append({"note": note, "area": area, "status": status, "text": text})
        if status in ("weak", "missing", "strong"):
            priority.append({"area": area, "status": status})

    balanced = sum(1 for f in findings if f["status"] in ("normal", "strong"))
    score = round((balanced / len(findings)) * 100) if findings else 0
    if score >= 75:
        summary = ("Your voice shows a largely balanced frequency profile in this area. "
                   "A few points below invite gentle attention.")
    elif score >= 45:
        summary = ("Your voice shows a mixed frequency profile. Several areas are balanced, "
                   "while others are worth observing over your next scans.")
    else:
        summary = ("Several frequencies in this area are registering outside their balanced "
                   "range. Treat these as areas to observe and confirm with your physician.")

    return {
        "type": report_type,
        "title": meta["title"],
        "octave": octave,
        "balance_score": score,
        "summary": summary,
        "findings": findings,
        "priority_areas": priority,
        "disclaimer": DISCLAIMER,
    }


def report_to_text(report: dict) -> str:
    lines = [report["title"], "", report["summary"], "",
             f"Balance score: {report['balance_score']} out of 100.", "", "Detailed findings:"]
    for f in report["findings"]:
        lines.append(f"- {f['text']}")
    lines += ["", report["disclaimer"]]
    return "\n".join(lines)
