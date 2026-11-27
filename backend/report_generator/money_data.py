# backend/report_generator/money_data.py
# Static data for Money Nakshatra reports - Following the COMPLETE OUTLINE

# The 8 Primary Money Nakshatras
MONEY_NAKSHATRAS = [
    "Pushya",
    "Rohini", 
    "Hasta",
    "Purva Phalguni",
    "Uttara Phalguni",
    "Chitra",
    "Revati",
    "Dhanishta"
]

# Ruling Planets
RULING_PLANETS = {
    "Pushya": "Jupiter",
    "Rohini": "Moon",
    "Hasta": "Mercury",
    "Purva Phalguni": "Venus",
    "Uttara Phalguni": "Sun",
    "Chitra": "Mars",
    "Revati": "Mercury",
    "Dhanishta": "Mars"
}

# Elements
ELEMENTS = {
    "Pushya": "Water",
    "Rohini": "Earth",
    "Hasta": "Earth",
    "Purva Phalguni": "Earth",
    "Uttara Phalguni": "Earth",
    "Chitra": "Fire",
    "Revati": "Earth",
    "Dhanishta": "Air"
}

# Chakras
CHAKRAS = {
    "Pushya": "Sacral",
    "Rohini": "Heart",
    "Hasta": "Throat",
    "Purva Phalguni": "Sacral",
    "Uttara Phalguni": "Heart",
    "Chitra": "Solar Plexus",
    "Revati": "Crown",
    "Dhanishta": "Third Eye"
}

# Deities
DEITIES = {
    "Pushya": "Brihaspati",
    "Rohini": "Brahma",
    "Hasta": "Savitar",
    "Purva Phalguni": "Bhaga",
    "Uttara Phalguni": "Aryaman",
    "Chitra": "Vishvakarma",
    "Revati": "Pushan",
    "Dhanishta": "Vasus"
}

# Symbols
SYMBOLS = {
    "Pushya": "Circle",
    "Rohini": "Chariot",
    "Hasta": "Hand",
    "Purva Phalguni": "Swing",
    "Uttara Phalguni": "Four legs",
    "Chitra": "Bright",
    "Revati": "Fish",
    "Dhanishta": "Drum"
}

# Wealth Archetypes
WEALTH_ARCHETYPES = {
    "Pushya": "The Nurturing Banker",
    "Rohini": "The Creative Magnate",
    "Hasta": "The Skilled Artisan",
    "Purva Phalguni": "The Partnership Beneficiary",
    "Uttara Phalguni": "The Legacy Builder",
    "Chitra": "The Strategic Visionary",
    "Revati": "The Adaptive Networker",
    "Dhanishta": "The Fame-Based Accumulator"
}

# Golden Rules (Core Requirements)
GOLDEN_RULES = {
    "Pushya": "Nurture wealth patiently; build systems; protect resources",
    "Rohini": "Create beauty and tangible value; enjoy luxury deservedly",
    "Hasta": "Develop genuine skill; trade fairly; serve with excellence",
    "Purva Phalguni": "Form genuine partnerships; share joy and pleasure",
    "Uttara Phalguni": "Lead responsibly; build legacy; serve the greater good",
    "Chitra": "Design strategically; innovate boldly; execute vision",
    "Revati": "Network authentically; serve compassionately; stay adaptable",
    "Dhanishta": "Share credit; build communities; earn through recognition"
}

# When Honored - How wealth manifests
WHEN_HONORED = {
    "Pushya": "Steady growth, lasting prosperity, protected assets",
    "Rohini": "Abundance flows through creativity, luxury manifests naturally",
    "Hasta": "Skill commands premium price, opportunities multiply",
    "Purva Phalguni": "Wealth through relationships, social grace attracts abundance",
    "Uttara Phalguni": "Recognition, authority, lasting impact and legacy",
    "Chitra": "Success through unique offerings, spectacular achievements",
    "Revati": "Opportunities through connections, wealth follows service",
    "Dhanishta": "Fame, collective success, abundance through recognition"
}

# When Violated - Consequences
WHEN_VIOLATED = {
    "Pushya": "Quick schemes, gambling, neglect → sudden losses, instability",
    "Rohini": "Hoarding, copying others, undervaluing beauty → creative blocks, stagnation",
    "Hasta": "Cutting corners, dishonesty, laziness → underearning, missed opportunities",
    "Purva Phalguni": "Using people, transactional connections → partnership failures, isolation",
    "Uttara Phalguni": "Ego-driven decisions, selfish leadership → loss of respect, reputation damage",
    "Chitra": "Copying, lack of planning, impulsiveness → failed ventures, wasted effort",
    "Revati": "Isolation, distrust, rigid thinking → missed chances, loneliness",
    "Dhanishta": "Taking all credit, ego, competing destructively → public failure, isolation"
}

# Anti-Patterns (What NOT to Do) - Detailed
ANTI_PATTERNS = {
    "Pushya": [
        "DO NOT: Engage in quick schemes or gambling",
        "DO NOT: Neglect your existing resources",
        "DO NOT: Be impatient with wealth growth"
    ],
    "Rohini": [
        "DO NOT: Hoard wealth without enjoying it",
        "DO NOT: Copy others instead of creating original value",
        "DO NOT: Undervalue your creative contributions"
    ],
    "Hasta": [
        "DO NOT: Cut corners in your work",
        "DO NOT: Be dishonest in trade or transactions",
        "DO NOT: Let laziness prevent skill development"
    ],
    "Purva Phalguni": [
        "DO NOT: Use people for personal gain",
        "DO NOT: Keep relationships purely transactional",
        "DO NOT: Isolate yourself from social connections"
    ],
    "Uttara Phalguni": [
        "DO NOT: Make ego-driven decisions",
        "DO NOT: Lead selfishly without serving others",
        "DO NOT: Ignore the legacy you're building"
    ],
    "Chitra": [
        "DO NOT: Copy others instead of innovating",
        "DO NOT: Act without proper planning",
        "DO NOT: Be impulsive in strategic matters"
    ],
    "Revati": [
        "DO NOT: Isolate yourself from networks",
        "DO NOT: Distrust genuine connections",
        "DO NOT: Hold rigidly to outdated thinking"
    ],
    "Dhanishta": [
        "DO NOT: Take all credit for collective success",
        "DO NOT: Let ego drive your actions",
        "DO NOT: Compete destructively with others"
    ]
}

# Status definitions (for SECTION 2)
STATUS_DEFINITIONS = {
    "EXALTED": {
        "description": "Peak vibration where wealth flows effortlessly",
        "meaning": "Your natural wealth superpower",
        "threshold": 70,
        "color": "#2e7d32",
        "icon": "✨"
    },
    "NORMAL": {
        "description": "Balanced, positive vibration supporting natural wealth accumulation",
        "meaning": "Your wealth energy is flowing steadily",
        "threshold": 50,
        "color": "#1976d2",
        "icon": "✅"
    },
    "WEAK": {
        "description": "Diminished frequency requiring conscious activation",
        "meaning": "This area needs attention and practice",
        "threshold": 20,
        "color": "#ed6c02",
        "icon": "⚠️"
    },
    "MALEFIC": {
        "description": "Low energy creating significant financial blocks (Nakshatra Dosha)",
        "meaning": "Critical area requiring focused remediation",
        "threshold": 0,
        "color": "#c62828",
        "icon": "🔴"
    },
    "INACTIVE": {
        "description": "Zero frequency - completely missing energy",
        "meaning": "Dormant gift waiting to be awakened",
        "threshold": 0,
        "color": "#6a1b9a",
        "icon": "⚫"
    }
}

# Score thresholds
SCORE_THRESHOLDS = {
    "EXALTED": {"min": 70, "max": 100},
    "NORMAL": {"min": 50, "max": 69},
    "WEAK": {"min": 20, "max": 49},
    "MALEFIC": {"min": 1, "max": 19},
    "INACTIVE": {"min": 0, "max": 0}
}

# Glossary terms (for APPENDIX)
GLOSSARY = [
    {
        "term": "Nakshatra",
        "definition": "Lunar mansion; one of 27 divisions of the sky in Vedic astrology"
    },
    {
        "term": "Money Nakshatra",
        "definition": "Specific Nakshatras with potent energy for wealth and abundance"
    },
    {
        "term": "Nakshatra Dosha",
        "definition": "Affliction in the Nakshatra creating financial blocks"
    },
    {
        "term": "Malefic Nakshatra",
        "definition": "Negative influence causing obstacles in wealth flow"
    },
    {
        "term": "Inactive Nakshatra",
        "definition": "Zero or very low vibrational energy"
    },
    {
        "term": "Golden Rule",
        "definition": "The core requirement each Nakshatra demands to function beneficially"
    },
    {
        "term": "Anti-Pattern",
        "definition": "Actions that violate a Nakshatra's Golden Rule, making it malefic"
    }
]

# Complete Money Nakshatra Mapping (for APPENDIX table)
COMPLETE_MAPPING = []
for nak in MONEY_NAKSHATRAS:
    COMPLETE_MAPPING.append({
        "nakshatra": nak,
        "planet": RULING_PLANETS[nak],
        "element": ELEMENTS[nak],
        "chakra": CHAKRAS[nak],
        "deity": DEITIES[nak],
        "symbol": SYMBOLS[nak],
        "wealth_archetype": WEALTH_ARCHETYPES[nak],
        "golden_rule": GOLDEN_RULES[nak]
    })

# Calculation method (for APPENDIX)
CALCULATION_METHOD = """
How Your Money Nakshatra Score is Calculated:

1. Your voice is analyzed for activation levels in all 8 Money Nakshatra ranges
2. Each Nakshatra receives an individual score from 0-100%
3. Status is determined by score thresholds:
   • 70% and above: EXALTED - Peak wealth energy
   • 50% - 69%: NORMAL - Balanced, supportive wealth energy
   • 20% - 49%: WEAK - Needs activation
   • Below 20%: MALEFIC/INACTIVE - Critical blocks
4. Overall Money Nakshatra Score = (Sum of all 8 scores ÷ 8)
   This is your complete wealth vibration index

Why Scores Below 50% Require Immediate Behavioral Correction:
When a Money Nakshatra scores below 50%, it means you have been actively violating its Golden Rule. No amount of mantra or crystal work will fully restore it until you correct the underlying behavior. This is why each low score comes with specific "DO NOT" instructions—these are non-negotiable.
"""

# Remediation protocol structure (for SECTION 8)
REMEDIATION_PROTOCOL = {
    "month1": {
        "title": "MONTH 1: FOUNDATION",
        "goal": "Raising Low Frequencies to Normal",
        "focus_areas": [
            {"area": "Sacred Sound", "protocol": "Listen to prescribed sound tracks", "commitment": "15 minutes morning"},
            {"area": "Sacred Chanting", "protocol": "Chant name mantras", "commitment": "108 times daily"},
            {"area": "Nutritional Alignment", "protocol": "Follow dietary recommendations", "commitment": "All meals"},
            {"area": "Crystal Support", "protocol": "Wear recommended gems", "commitment": "Waking hours"},
            {"area": "Behavioral Correction", "protocol": "Practice the Golden Rule of these Nakshatras", "commitment": "Conscious daily effort"}
        ]
    },
    "month2": {
        "title": "MONTH 2: DEEPENING",
        "goal": "Stabilizing Normal Frequencies",
        "focus_areas": [
            {"area": "Healing Melodies", "protocol": "Listen to note-based music", "commitment": "30 minutes during work"},
            {"area": "Deity Invocation", "protocol": "Chant deity mantras", "commitment": "108 times daily"},
            {"area": "Elemental Practice", "protocol": "Daily element balancing exercises", "commitment": "15 minutes"},
            {"area": "Aroma Integration", "protocol": "Diffuse essential oils", "commitment": "2 hours in workspace"},
            {"area": "Behavioral Mastery", "protocol": "Golden Rules become automatic", "commitment": "Integrated into all decisions"}
        ]
    },
    "month3": {
        "title": "MONTH 3: MASTERY",
        "goal": "Elevating to High Frequencies",
        "focus_areas": [
            {"area": "Seed Mantras", "protocol": "Chant bija mantras", "commitment": "15 minutes evening"},
            {"area": "Sacred Beads", "protocol": "Wear prescribed Rudraksha beads", "commitment": "All day"},
            {"area": "Flower Essences", "protocol": "Take Bach Flower Remedies", "commitment": "4 drops, 4x daily"},
            {"area": "Complete Integration", "protocol": "Combine all previous practices", "commitment": "Shortened form"},
            {"area": "Teaching Others", "protocol": "Share the wisdom you've learned", "commitment": "Weekly"}
        ]
    }
}

# Transformation timeline (for SECTION 10)
TRANSFORMATION_TIMELINE = [
    {"timeline": "Day 1-7", "expectation": "AWARENESS - You begin noticing when you violate your Nakshatras", "milestone": "First awareness of anti-patterns"},
    {"timeline": "Day 8-15", "expectation": "CLARITY - Understanding why previous challenges occurred", "milestone": "Root cause identified"},
    {"timeline": "Day 16-30", "expectation": "FIRST SHIFTS - Small financial opportunities appear", "milestone": "First synchronicity"},
    {"timeline": "Day 31-45", "expectation": "MOMENTUM - Improved cash flow, completed tasks", "milestone": "One project fully completed"},
    {"timeline": "Day 46-60", "expectation": "STABILITY - Consistent financial patterns emerging", "milestone": "7 days of financial calm"},
    {"timeline": "Day 61-75", "expectation": "EXPANSION - New opportunities and connections", "milestone": "Unexpected opportunity"},
    {"timeline": "Day 76-90", "expectation": "INTEGRATION - New frequencies become natural", "milestone": "Natural financial confidence"}
]

# Success indicators (for SECTION 11)
SUCCESS_INDICATORS = {
    "baseline": [
        "Overall Money Nakshatra Score: [XX]%",
        "Priority #1 Score: [XX]%",
        "Priority #2 Score: [XX]%"
    ],
    "month1": [
        "Overall Score improved by 10%+",
        "Priority #1 moved from Malefic to Weak",
        "I notice my financial thought patterns more clearly",
        "I catch myself before violating Golden Rules",
        "I remember to do my daily practices consistently"
    ],
    "month2": [
        "Overall Score improved by 20%+ from baseline",
        "Priority #1 moved from Weak to Normal",
        "Priority #2 moved to Normal",
        "Golden Rule violations are rare",
        "My income feels more stable",
        "I complete projects I previously postponed"
    ],
    "month3": [
        "Overall Score improved by 30%+ from baseline",
        "At least one Nakshatra moved to Exalted",
        "Golden Rules are now intuitive",
        "I am attracting better financial opportunities",
        "Financial decisions come more naturally",
        "I feel aligned with my wealth potential"
    ]
}