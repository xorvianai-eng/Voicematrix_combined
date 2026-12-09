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
    "A#": ("General vitality", "overall energy and general wellbeing"),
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
    "A#": ("Joy & enjoyment", "enjoyment, romance and creative pleasure"),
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
    "A#": ("General marker balance", "overall blood-marker balance"),
    "B":  ("Immune resilience markers", "immune and recovery balance"),
}

# A# provenance (added Dec 2026). No JVSCAN chart row for A# was found in the codebase.
#  - EMOTIONAL A# is taken from the repo's own A# note meaning
#    (report_generator/data_loader.py: positive = Romantic, Creative, Enjoying).
#  - PHYSICAL and BLOOD A# formalise the fallback production already printed for A#
#    ("general wellbeing") with a neutral label; no organ or biomarker is claimed.
# Replace these three rows when the original JVSCAN chart is supplied.
A_SHARP_PROVISIONAL = {"physical": True, "emotional": False, "blood": True}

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


# Statuses produced by voice_analysis.py scoring v3 (see voice_analysis.scoring_meta()["rules"]).
# "strong" is the legacy v2 status, kept so reports for scans stored before v3 still render.
V3_STATUSES = ("hyperactive", "high", "normal", "low", "weak", "missing")
LEGACY_STATUSES = ("strong",)
# In or next to the octave's balanced band (average +/- SD): counted towards the balance score.
BALANCED_STATUSES = ("normal", "high", "low", "strong")
# Far outside the band: listed as priority areas.
PRIORITY_STATUSES = ("hyperactive", "weak", "missing", "strong")


def _line(area: str, focus: str, note: str, octave: str, status: str) -> str:
    ref = f"{note}{octave}"
    if status == "normal":
        return (f"{area} ({ref}): resonating in a balanced range — a positive indicator "
                f"for {focus}.")
    if status == "high":
        return (f"{area} ({ref}): resonating a little above its balanced range. Energy here "
                f"is slightly elevated; a mild indicator to keep {focus} in balance.")
    if status == "low":
        return (f"{area} ({ref}): resonating a little below its balanced range. A mild "
                f"indicator to give some support to {focus}.")
    if status == "hyperactive":
        return (f"{area} ({ref}): resonating far above the rest of this range (hyperactive). "
                f"Energy here is overactive; ease the load on {focus} and stay well-rested. "
                f"Confirm with your physician if you notice related discomfort.")
    if status == "strong":  # legacy v2 scans
        return (f"{area} ({ref}): resonating strongly. Energy here is very active; keep an "
                f"eye on {focus} and stay well-rested. Confirm with your physician if you "
                f"notice related discomfort.")
    if status == "weak":
        return (f"{area} ({ref}): only faintly present in this scan, well below its balanced "
                f"range. An indicator to give some attention to {focus}. Confirm with your "
                f"physician.")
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
        if status in PRIORITY_STATUSES:
            priority.append({"area": area, "note": note, "status": status})

    balanced = sum(1 for f in findings if f["status"] in BALANCED_STATUSES)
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
