"""Phase 3 programme definitions and explicitly instructed default eligibility."""

DEFAULT_RULESET_VERSION = 1
DEFAULT_RULES = (
    {"rule_key": "count_0", "min_count": 0, "max_count": 0, "outcome": "no_recommendation", "programme_code": None},
    {"rule_key": "count_1_2", "min_count": 1, "max_count": 2, "outcome": "manual_review", "programme_code": None},
    {"rule_key": "count_3", "min_count": 3, "max_count": 3, "outcome": "programme", "programme_code": "prarambh"},
    {"rule_key": "count_4", "min_count": 4, "max_count": 4, "outcome": "manual_review", "programme_code": None},
    {"rule_key": "count_5", "min_count": 5, "max_count": 5, "outcome": "programme", "programme_code": "shakti"},
    {"rule_key": "count_6_overlap", "min_count": 6, "max_count": 6, "outcome": "manual_review", "programme_code": None,
     "review_reason": "Shakti/Siddhi eligibility overlap requires administrator review."},
    {"rule_key": "count_7_9", "min_count": 7, "max_count": 9, "outcome": "programme", "programme_code": "siddhi"},
)

PROGRAMME_DEFINITIONS = (
    {
        "code": "prarambh", "name": "Prarambh", "duration_days": 30, "core_sessions": 2,
        "positioning": "The Foundation & Sound Healing",
        "inclusions": [
            "Personalised sound therapy collection for the three identified weak planets",
            "Two core sound therapy sessions", "Planetary diet plan for the three weak planets",
            "Planet Beej Mantra chanting guide", "Day 15 voice-recording check-in",
            "Progress assessment and frequency-shift tracking",
        ],
        "required_planet_categories": ["planetary_sound", "diet_plan", "beej_mantra"],
        "requires_nakshatra_collection": False,
    },
    {
        "code": "shakti", "name": "Shakti", "duration_days": 60, "core_sessions": 4,
        "positioning": "The Lifestyle & Aroma Reset",
        "inclusions": [
            "Personalised sound therapy collection for the identified weak planets",
            "Four core sound therapy sessions", "Planetary Bach Flower recommendations",
            "Aroma oil prescriptions for emotional balance", "Planet Gayatri Mantra advanced audio collection",
            "Day 15 and Day 45 voice-recording check-ins", "Mid-course correction",
            "Personalised lifestyle recommendations",
        ],
        "required_planet_categories": ["planetary_sound", "bach_flower", "aroma_oil", "gayatri_mantra"],
        "requires_nakshatra_collection": False,
    },
    {
        "code": "siddhi", "name": "Siddhi", "duration_days": 90, "core_sessions": 6,
        "positioning": "The Complete 360° Cosmic Alignment",
        "inclusions": [
            "Personalised sound therapy collection for all identified weak planets",
            "Six core sound therapy sessions", "Planetary crystal recommendations",
            "Rudraksha recommendations based on approved rules", "27 Nakshatra deity mantra collection",
            "Day 15, Day 45 and Day 75 voice-recording check-ins", "Final Cosmic Alignment Report",
            "Personalised progress tracking",
        ],
        "required_planet_categories": ["planetary_sound", "crystal", "rudraksha"],
        "requires_nakshatra_collection": True,
    },
)

PROGRAMME_BY_CODE = {item["code"]: item for item in PROGRAMME_DEFINITIONS}
OUTCOMES = {"programme", "manual_review", "no_recommendation"}
