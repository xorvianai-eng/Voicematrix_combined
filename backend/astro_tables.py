"""Astro interpretation tables + scoring. Reuses the same octave grid as Health.

  display octave 5 -> 9 Planets (Navagraha)
  display octave 4 -> 27 Nakshatras
  octave 6 -> ignored for astro

Scoring is deterministic and duration-independent (grid hits are already
normalised per 30s upstream). Mapping is a documented default and can be
replaced with the real Nakshatra Scan tables/CSVs when supplied.

Status bands by score%:  >=75 Exalted · 45-74 Normal · 15-44 Afflicted · <15 Depleted
"""

NOTE_ORDER = ["C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B"]

# 9 planets. `notes` = which of the 12 note positions feed this planet.
PLANETS = [
    {"name": "Sun", "element": "Fire", "archetype": "The Soul's Radiance",
     "positive": ["Confidence", "Leadership", "Vitality"], "negative": ["Ego", "Pride"],
     "body": ["Heart", "Spine", "Eyes"], "gemstone": "Ruby",
     "diet": ["Whole grains", "Leafy greens", "Citrus"], "colour": "Red / Orange",
     "mantra": "Om Suryaya Namah", "hz": 528.88, "notes": [0]},
    {"name": "Moon", "element": "Water", "archetype": "The Mind's Tide",
     "positive": ["Calm", "Intuition", "Nurture"], "negative": ["Mood swings", "Anxiety"],
     "body": ["Mind", "Fluids", "Chest"], "gemstone": "Pearl",
     "diet": ["Milk", "Rice", "Melons"], "colour": "White / Silver",
     "mantra": "Om Chandraya Namah", "hz": 841.68, "notes": [8]},
    {"name": "Mars", "element": "Fire", "archetype": "The Warrior's Drive",
     "positive": ["Courage", "Energy", "Focus"], "negative": ["Anger", "Impulsiveness"],
     "body": ["Muscles", "Blood", "Marrow"], "gemstone": "Red Coral",
     "diet": ["Lentils", "Beets", "Ginger"], "colour": "Red",
     "mantra": "Om Mangalaya Namah", "hz": 587.32, "notes": [2]},
    {"name": "Mercury", "element": "Earth", "archetype": "The Messenger's Wit",
     "positive": ["Intellect", "Communication", "Adaptability"], "negative": ["Overthinking", "Restlessness"],
     "body": ["Skin", "Nervous system", "Hands"], "gemstone": "Emerald",
     "diet": ["Green vegetables", "Nuts", "Sprouts"], "colour": "Green",
     "mantra": "Om Budhaya Namah", "hz": 792.00, "notes": [7]},
    {"name": "Jupiter", "element": "Ether", "archetype": "The Guru's Wisdom",
     "positive": ["Wisdom", "Growth", "Optimism"], "negative": ["Excess", "Complacency"],
     "body": ["Liver", "Fat", "Thighs"], "gemstone": "Yellow Sapphire",
     "diet": ["Turmeric", "Yellow fruits", "Ghee"], "colour": "Yellow",
     "mantra": "Om Gurave Namah", "hz": 734.32, "notes": [5]},
    {"name": "Venus", "element": "Water", "archetype": "The Artist's Grace",
     "positive": ["Love", "Beauty", "Harmony"], "negative": ["Indulgence", "Attachment"],
     "body": ["Reproductive", "Kidneys", "Face"], "gemstone": "Diamond",
     "diet": ["Fruits", "Dairy", "Saffron"], "colour": "White / Pastel",
     "mantra": "Om Shukraya Namah", "hz": 884.92, "notes": [9]},
    {"name": "Saturn", "element": "Air", "archetype": "The Teacher of Time",
     "positive": ["Discipline", "Patience", "Endurance"], "negative": ["Fear", "Rigidity"],
     "body": ["Bones", "Joints", "Nerves"], "gemstone": "Blue Sapphire",
     "diet": ["Black sesame", "Dark greens", "Legumes"], "colour": "Blue / Black",
     "mantra": "Om Shanaye Namah", "hz": 636.88, "notes": [3]},
    {"name": "Rahu", "element": "Air", "archetype": "The Shadow of Desire",
     "positive": ["Ambition", "Innovation", "Intensity"], "negative": ["Illusion", "Obsession"],
     "body": ["Nervous system", "Skin"], "gemstone": "Hessonite",
     "diet": ["Whole grains", "Coconut", "Dark greens"], "colour": "Smoky / Grey",
     "mantra": "Om Rahave Namah", "hz": 569.12, "notes": [1]},
    {"name": "Ketu", "element": "Ether", "archetype": "The Mystic's Release",
     "positive": ["Detachment", "Insight", "Spirituality"], "negative": ["Confusion", "Isolation"],
     "body": ["Immune", "Feet"], "gemstone": "Cat's Eye",
     "diet": ["Root vegetables", "Barley", "Herbs"], "colour": "Multi / Grey",
     "mantra": "Om Ketave Namah", "hz": 565.08, "notes": [1]},
]

# 27 Nakshatras with ruling planet + keyword; each mapped to a note position (index % 12).
_NAK = [
    ("Ashwini", "Ketu", "Healing & swift starts"), ("Bharani", "Venus", "Discipline & bearing"),
    ("Krittika", "Sun", "Purifying fire"), ("Rohini", "Moon", "Growth & beauty"),
    ("Mrigashira", "Mars", "Seeking & curiosity"), ("Ardra", "Rahu", "Transformation"),
    ("Punarvasu", "Jupiter", "Renewal & return"), ("Pushya", "Saturn", "Nourishment"),
    ("Ashlesha", "Mercury", "Insight & cunning"), ("Magha", "Ketu", "Legacy & authority"),
    ("Purva Phalguni", "Venus", "Pleasure & rest"), ("Uttara Phalguni", "Sun", "Service & union"),
    ("Hasta", "Moon", "Skill & craft"), ("Chitra", "Mars", "Brilliance & design"),
    ("Swati", "Rahu", "Independence"), ("Vishakha", "Jupiter", "Purpose & focus"),
    ("Anuradha", "Saturn", "Friendship & devotion"), ("Jyeshtha", "Mercury", "Seniority & courage"),
    ("Mula", "Ketu", "Roots & inquiry"), ("Purva Ashadha", "Venus", "Invincibility"),
    ("Uttara Ashadha", "Sun", "Lasting victory"), ("Shravana", "Moon", "Listening & learning"),
    ("Dhanishta", "Mars", "Rhythm & wealth"), ("Shatabhisha", "Rahu", "Healing & secrecy"),
    ("Purva Bhadrapada", "Jupiter", "Vision & intensity"), ("Uttara Bhadrapada", "Saturn", "Depth & calm"),
    ("Revati", "Mercury", "Completion & flow"),
]

# --- REAL MAPPING (from Nakshatra Scan) ------------------------------------
# Nakshatra -> octave-4 note position, ordered to match _NAK above.
# KNOWN GAPS (intentionally NOT auto-resolved):
#  - Planets: Rahu and Ketu both map to C# -> identical planet score until a
#    disambiguation rule is supplied.
#  - Nakshatras: several share a note (C & C# carry 5 each, etc.) -> those
#    Nakshatras receive the same score until sub-note disambiguation is supplied.
# Swap these tables when the finer mapping is available.
NAKSHATRA_NOTE_INDEX = [9, 1, 1, 1, 1, 7, 1, 5, 10, 3, 5, 4, 4, 10, 3, 2, 6, 8, 8, 2, 9, 0, 0, 6, 0, 0, 0]


def _band(score: float):
    if score >= 75:
        return "exalted"
    if score >= 45:
        return "normal"
    if score >= 15:
        return "afflicted"
    return "depleted"


def _cells_by_index(cells):
    out = {}
    for c in cells:
        try:
            out[NOTE_ORDER.index(c["note"])] = c.get("hits", 0)
        except ValueError:
            pass
    return out


def build_astro(grid: dict) -> dict:
    planet_hits = _cells_by_index(grid.get("5", []))
    nak_hits = _cells_by_index(grid.get("4", []))

    raw_planets = []
    for p in PLANETS:
        raw_planets.append((p, sum(planet_hits.get(i, 0) for i in p["notes"])))
    max_p = max((h for _, h in raw_planets), default=0) or 1

    planets = []
    for p, h in raw_planets:
        score = round(100 * h / max_p)
        planets.append({
            "name": p["name"], "hz": p.get("hz"), "score": score, "status": _band(score),
            "element": p["element"], "archetype": p["archetype"],
            "positive": p["positive"], "negative": p["negative"], "body": p["body"],
            "gemstone": p["gemstone"], "diet": p["diet"], "colour": p["colour"],
            "mantra": p["mantra"],
        })

    raw_naks = []
    for i, (name, ruler, kw) in enumerate(_NAK):
        raw_naks.append(((name, ruler, kw), nak_hits.get(NAKSHATRA_NOTE_INDEX[i], 0)))
    max_n = max((h for _, h in raw_naks), default=0) or 1
    nakshatras = []
    for (name, ruler, kw), h in raw_naks:
        score = round(100 * h / max_n)
        nakshatras.append({"name": name, "ruler": ruler, "keyword": kw,
                           "score": score, "status": _band(score)})
    nakshatras.sort(key=lambda x: x["score"], reverse=True)

    elements = {}
    for p in planets:
        elements[p["element"]] = elements.get(p["element"], 0) + p["score"]
    element_counts = {}
    for p in PLANETS:
        element_counts[p["element"]] = element_counts.get(p["element"], 0) + 1
    element_radar = [{"element": e, "score": round(elements.get(e, 0) / element_counts[e])}
                     for e in ["Fire", "Earth", "Air", "Water", "Ether"]]

    overall = round(sum(p["score"] for p in planets) / len(planets)) if planets else 0
    breakdown = {"exalted": 0, "normal": 0, "afflicted": 0, "depleted": 0}
    for p in planets:
        breakdown[p["status"]] += 1

    ranked = sorted(planets, key=lambda x: x["score"], reverse=True)
    return {
        "overall_score": overall,
        "planets": planets,
        "nakshatras": nakshatras,
        "elements": element_radar,
        "breakdown": breakdown,
        "strongest": [{"name": p["name"], "score": p["score"]} for p in ranked[:3]],
        "weakest": [{"name": p["name"], "score": p["score"]} for p in ranked[-3:]],
        "mapping_status": "provisional",
        "mapping_note": ("Scoring uses the Nakshatra Scan note mapping. Two known shared-note "
                         "cases remain flagged (not auto-resolved): Rahu & Ketu both sit on C#, "
                         "and several Nakshatras share a note (e.g. C and C# each carry five). "
                         "Entities on the same note currently receive the same score until a "
                         "sub-note disambiguation rule is supplied."),
        "disclaimer": ("This is a voice-frequency astro wellness insight for reflection and "
                       "self-care — not a prediction, medical diagnosis, or professional "
                       "astrological consultation."),
    }
