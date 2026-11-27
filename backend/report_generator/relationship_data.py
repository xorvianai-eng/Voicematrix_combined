# backend/report_generator/relationship_data.py
# Static data for Relationship Nakshatra reports

# The 12 Relationship Nakshatras by Category
RELATIONSHIP_NAKSHATRAS = {
    "INITIATION": ["Ashwini", "Rohini", "Purva Phalguni"],
    "COMMUNICATION": ["Mrigashirsha", "Shravana", "Ardra"],
    "COMMITMENT": ["Bharani", "Uttara Phalguni", "Purva Ashadha"],
    "HEALING": ["Punarvasu", "Revati", "Uttara Ashadha"]
}

# Flat list for iteration
ALL_NAKSHATRAS = []
for category, naks in RELATIONSHIP_NAKSHATRAS.items():
    ALL_NAKSHATRAS.extend(naks)

# Category definitions for Section 2
CATEGORY_DEFINITIONS = [
    {
        "name": "INITIATION & CONNECTION",
        "nakshatras": ["Ashwini", "Rohini", "Purva Phalguni"],
        "function": "Creating attraction, spark, and initial bonding",
        "optimal_range": "70-100%",
        "description": "This category governs how you start relationships, create chemistry, and establish initial connection. Strong initiation energy makes you magnetic and approachable."
    },
    {
        "name": "COMMUNICATION & EMOTIONAL RESONANCE",
        "nakshatras": ["Mrigashirsha", "Shravana", "Ardra"],
        "function": "Clear emotional expression, deep listening, empathy",
        "optimal_range": "75-100%",
        "description": "This category governs how you express feelings, listen to your partner, and create emotional intimacy. Strong communication energy makes partners feel truly understood."
    },
    {
        "name": "COMMITMENT & STABILITY",
        "nakshatras": ["Bharani", "Uttara Phalguni", "Purva Ashadha"],
        "function": "Loyalty, reliability, long-term partnership",
        "optimal_range": "80-100%",
        "description": "This category governs your capacity for lasting commitment, loyalty through challenges, and partnership stability. Strong commitment energy creates trust and security."
    },
    {
        "name": "HEALING & TRANSFORMATION",
        "nakshatras": ["Punarvasu", "Revati", "Uttara Ashadha"],
        "function": "Forgiveness, emotional repair, growth through challenges",
        "optimal_range": "65-100%",
        "description": "This category governs how you heal after conflict, forgive, and grow together through challenges. Strong healing energy allows relationships to deepen over time."
    }
]

# Ruling Planets
RULING_PLANETS = {
    "Ashwini": "Ketu",
    "Rohini": "Moon",
    "Purva Phalguni": "Venus",
    "Mrigashirsha": "Mars",
    "Shravana": "Moon",
    "Ardra": "Rahu",
    "Bharani": "Venus",
    "Uttara Phalguni": "Sun",
    "Purva Ashadha": "Venus",
    "Punarvasu": "Jupiter",
    "Revati": "Mercury",
    "Uttara Ashadha": "Sun"
}

# Elements
ELEMENTS = {
    "Ashwini": "Earth",
    "Rohini": "Earth",
    "Purva Phalguni": "Earth",
    "Mrigashirsha": "Earth",
    "Shravana": "Air",
    "Ardra": "Water",
    "Bharani": "Earth",
    "Uttara Phalguni": "Earth",
    "Purva Ashadha": "Water",
    "Punarvasu": "Air",
    "Revati": "Earth",
    "Uttara Ashadha": "Water"
}

# Chakras
CHAKRAS = {
    "Ashwini": "Third Eye",
    "Rohini": "Heart",
    "Purva Phalguni": "Sacral",
    "Mrigashirsha": "Throat",
    "Shravana": "Throat",
    "Ardra": "Third Eye",
    "Bharani": "Sacral",
    "Uttara Phalguni": "Heart",
    "Purva Ashadha": "Sacral",
    "Punarvasu": "Heart",
    "Revati": "Crown",
    "Uttara Ashadha": "Solar Plexus"
}

# Deities
DEITIES = {
    "Ashwini": "Ashwini Kumaras",
    "Rohini": "Brahma",
    "Purva Phalguni": "Bhaga",
    "Mrigashirsha": "Soma",
    "Shravana": "Vishnu",
    "Ardra": "Rudra",
    "Bharani": "Yama",
    "Uttara Phalguni": "Aryaman",
    "Purva Ashadha": "Apas",
    "Punarvasu": "Aditi",
    "Revati": "Pushan",
    "Uttara Ashadha": "Vishvadevas"
}

# Symbols
SYMBOLS = {
    "Ashwini": "Horse head",
    "Rohini": "Chariot",
    "Purva Phalguni": "Swing",
    "Mrigashirsha": "Deer head",
    "Shravana": "Ear",
    "Ardra": "Teardrop",
    "Bharani": "Yoni",
    "Uttara Phalguni": "Four legs",
    "Purva Ashadha": "Elephant tusk",
    "Punarvasu": "Quiver",
    "Revati": "Fish",
    "Uttara Ashadha": "Plank"
}

# Relationship Archetypes
RELATIONSHIP_ARCHETYPES = {
    "Ashwini": "The Swift Initiator",
    "Rohini": "The Magnetic Nurturer",
    "Purva Phalguni": "The Romantic Celebrant",
    "Mrigashirsha": "The Gentle Seeker",
    "Shravana": "The Deep Listener",
    "Ardra": "The Emotional Transformer",
    "Bharani": "The Committed Sustainer",
    "Uttara Phalguni": "The Equal Partner",
    "Purva Ashadha": "The Victorious Protector",
    "Punarvasu": "The Renewer",
    "Revati": "The Compassionate Completer",
    "Uttara Ashadha": "The Expansive Healer"
}

# Golden Rules (Core Requirements)
GOLDEN_RULES = {
    "Ashwini": "Initiate connection swiftly and playfully",
    "Rohini": "Nurture love with stability and sensuality",
    "Purva Phalguni": "Celebrate romance with joy and creativity",
    "Mrigashirsha": "Communicate with gentle curiosity",
    "Shravana": "Listen deeply and learn from your partner",
    "Ardra": "Transform through emotional honesty",
    "Bharani": "Sustain commitment through challenges",
    "Uttara Phalguni": "Partner as equal; build balanced partnership",
    "Purva Ashadha": "Protect and champion your partner's success",
    "Punarvasu": "Renew love after conflict; return to connection",
    "Revati": "Complete the emotional cycle with compassion",
    "Uttara Ashadha": "Expand love through shared growth"
}

# When Honored - Healthy relationship expression
WHEN_HONORED = {
    "Ashwini": "Quick, natural rapport; exciting new relationships",
    "Rohini": "Deep, secure, physically harmonious bonds",
    "Purva Phalguni": "Romantic, fun, aesthetically pleasing partnerships",
    "Mrigashirsha": "Playful, exploratory conversations; genuine interest",
    "Shravana": "Partners feel truly understood and valued",
    "Ardra": "Healing through tears; emotional breakthroughs",
    "Bharani": "Loyalty that endures; bonds strengthened by trials",
    "Uttara Phalguni": "Harmonious, fair, mutually supportive unions",
    "Purva Ashadha": "Partners feel supported and victorious together",
    "Punarvasu": "Ability to reset after fights; resilient bonds",
    "Revati": "Deep forgiveness; spiritual connection; safe harbor",
    "Uttara Ashadha": "Relationships that evolve and deepen over time"
}

# When Violated - Relationship blocks (<50%)
WHEN_VIOLATED = {
    "Ashwini": "Difficulty starting relationships; always 'friend-zoned'",
    "Rohini": "Feeling unsupportive; partners feel emotionally starved",
    "Purva Phalguni": "Relationships lack joy; become dull and routine",
    "Mrigashirsha": "Conversations feel forced; partners feel unheard",
    "Shravana": "Chronic misunderstandings; emotional loneliness",
    "Ardra": "Unresolved conflicts; emotional volatility",
    "Bharani": "Commitment phobia; infidelity; abandonment fears",
    "Uttara Phalguni": "Feeling unequal; resentment; partnership instability",
    "Purva Ashadha": "Competition with partner; lack of support",
    "Punarvasu": "Grudges; inability to move past hurts",
    "Revati": "Unfinished emotional business; lingering resentments",
    "Uttara Ashadha": "Relationship stagnation; growing apart"
}

# Anti-Patterns (What NOT to Do when score is low)
ANTI_PATTERNS = {
    "Ashwini": [
        "DO NOT: Hesitate when romantic opportunities arise",
        "DO NOT: Overthink instead of acting on chemistry",
        "DO NOT: Wait for the 'perfect' moment that never comes"
    ],
    "Rohini": [
        "DO NOT: Withhold affection or emotional warmth",
        "DO NOT: Neglect physical intimacy and sensuality",
        "DO NOT: Make partners feel emotionally starved"
    ],
    "Purva Phalguni": [
        "DO NOT: Let relationships become dull and routine",
        "DO NOT: Forget to celebrate special moments",
        "DO NOT: Neglect romance and creative expression"
    ],
    "Mrigashirsha": [
        "DO NOT: Interrogate instead of inquire",
        "DO NOT: Force conversations that don't flow naturally",
        "DO NOT: Miss opportunities for gentle discovery"
    ],
    "Shravana": [
        "DO NOT: Listen only to respond, not to understand",
        "DO NOT: Dismiss your partner's feelings",
        "DO NOT: Assume you know what they mean"
    ],
    "Ardra": [
        "DO NOT: Suppress difficult emotions",
        "DO NOT: Avoid necessary confrontations",
        "DO NOT: Let conflicts remain unresolved"
    ],
    "Bharani": [
        "DO NOT: Withdraw when relationships face challenges",
        "DO NOT: Abandon partners during difficult times",
        "DO NOT: Let commitment fears drive your decisions"
    ],
    "Uttara Phalguni": [
        "DO NOT: Dominate or control your partner",
        "DO NOT: Accept unequal treatment",
        "DO NOT: Lose yourself in the relationship"
    ],
    "Purva Ashadha": [
        "DO NOT: Compete with your partner",
        "DO NOT: Feel threatened by their success",
        "DO NOT: Withhold support and encouragement"
    ],
    "Punarvasu": [
        "DO NOT: Hold onto grudges",
        "DO NOT: Reopen healed wounds",
        "DO NOT: Stay distant after conflicts"
    ],
    "Revati": [
        "DO NOT: Leave conversations unfinished",
        "DO NOT: Abandon partners mid-conflict",
        "DO NOT: Let resentments accumulate"
    ],
    "Uttara Ashadha": [
        "DO NOT: Let relationships plateau",
        "DO NOT: Resist growth and change",
        "DO NOT: Settle for stagnation"
    ]
}

# Status definitions (for Section 3)
STATUS_DEFINITIONS = {
    "EXALTED": {
        "description": "Peak vibration where relating flows effortlessly",
        "meaning": "Your natural relationship superpower",
        "threshold": 70,
        "color": "#2e7d32",
        "icon": "✨"
    },
    "NORMAL": {
        "description": "Balanced, supportive energy for healthy connection",
        "meaning": "Your relational energy is flowing steadily",
        "threshold": 50,
        "color": "#1976d2",
        "icon": "✅"
    },
    "WEAK": {
        "description": "Diminished frequency causing challenges in connection",
        "meaning": "This area needs conscious activation",
        "threshold": 20,
        "color": "#ed6c02",
        "icon": "⚠️"
    },
    "MALEFIC": {
        "description": "Low frequency creating significant relationship blocks",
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

# Pattern descriptions for root cause analysis (Section 8)
PATTERN_DESCRIPTIONS = {
    "Ashwini": {
        "deficient": "You hesitate when you should act. The moment of opportunity passes while you analyze.",
        "shows_up": "Relationships that never properly ignite or quickly lose passion"
    },
    "Rohini": {
        "deficient": "You struggle to create the nurturing, stable warmth that makes partners feel safe to stay.",
        "shows_up": "Partners report feeling emotionally starved or unsupported"
    },
    "Purva Phalguni": {
        "deficient": "Relationships with you lack joy and celebration. They become dull and routine.",
        "shows_up": "Partners lose interest; relationships become boring"
    },
    "Mrigashirsha": {
        "deficient": "Your conversations lack genuine curiosity. You don't ask the questions that reveal your partner's inner world.",
        "shows_up": "Conversations feel forced; partners feel unheard"
    },
    "Shravana": {
        "deficient": "You hear words but miss meaning. Partners don't feel truly listened to.",
        "shows_up": "Chronic misunderstandings; emotional loneliness"
    },
    "Ardra": {
        "deficient": "You avoid emotional depth. When feelings arise, you deflect or shut down.",
        "shows_up": "Unresolved conflicts; emotional volatility"
    },
    "Bharani": {
        "deficient": "When relationships face challenges, you withdraw rather than sustain. Loyalty doesn't come naturally.",
        "shows_up": "Commitment phobia; infidelity; abandonment fears"
    },
    "Uttara Phalguni": {
        "deficient": "You struggle with equal partnership. You either dominate or submit, but cannot find balance.",
        "shows_up": "Feeling unequal; resentment; partnership instability"
    },
    "Purva Ashadha": {
        "deficient": "You compete with your partner rather than champion them. Their success feels like your failure.",
        "shows_up": "Competition with partner; lack of support"
    },
    "Punarvasu": {
        "deficient": "You struggle to return to connection after conflict. The distance remains.",
        "shows_up": "Grudges; inability to move past hurts"
    },
    "Revati": {
        "deficient": "You leave emotional conversations unfinished. Partners feel abandoned mid-dialogue.",
        "shows_up": "Unfinished emotional business; lingering resentments"
    },
    "Uttara Ashadha": {
        "deficient": "Your relationships stop growing. They plateau and then decline rather than evolving.",
        "shows_up": "Relationship stagnation; growing apart"
    }
}

# Category pattern summaries
CATEGORY_PATTERNS = {
    "INITIATION": {
        "pattern": "You struggle to create attraction and initial connection. Relationships either don't start or quickly lose passion.",
        "shows_up": "Multiple short-term connections that fail to progress; 'friend-zoned' pattern"
    },
    "COMMUNICATION": {
        "pattern": "You struggle with emotional expression and deep listening. Partners feel misunderstood and emotionally lonely.",
        "shows_up": "Chronic misunderstandings; conversations feel like work"
    },
    "COMMITMENT": {
        "pattern": "You struggle with lasting partnership. Commitment fears, withdrawal, or inequality undermine relationships.",
        "shows_up": "Fear of depth; unreliability; withdrawal when things get serious"
    },
    "HEALING": {
        "pattern": "You struggle with emotional repair after conflict. Resentments accumulate and relationships end over unresolved issues.",
        "shows_up": "Unresolved conflicts; grudges; repeated fights about same issues"
    }
}

# Complete cycle flow descriptions
COMPLETE_CYCLE_DESCRIPTIONS = {
    "cycle1": "The Initiation Deficiency → Wrong partners or no spark",
    "cycle2": "The Communication Deficiency → Misunderstood; Emotional loneliness",
    "cycle3": "The Commitment Deficiency → Fear of depth; Unreliability; Withdrawal",
    "cycle4": "The Healing Deficiency → Unresolved conflicts; Accumulated resentment",
    "final": "RELATIONSHIP COLLAPSE"
}

# Transformation timeline (Section 12)
TRANSFORMATION_TIMELINE = [
    {"timeline": "Day 1-7", "expectation": "AWARENESS - Notice when you violate your relationship nakshatras", "milestone": "First awareness of patterns"},
    {"timeline": "Day 8-15", "expectation": "CLARITY - Understanding why previous relationships failed", "milestone": "Root cause identified"},
    {"timeline": "Day 16-30", "expectation": "FIRST SHIFTS - Communication feels slightly easier", "milestone": "One difficult conversation handled better"},
    {"timeline": "Day 31-45", "expectation": "MOMENTUM - Others respond differently to you", "milestone": "Someone notices you seem 'different'"},
    {"timeline": "Day 46-60", "expectation": "STABILITY - New patterns becoming natural", "milestone": "7 days of relational calm"},
    {"timeline": "Day 61-75", "expectation": "DEEPER CONNECTION - More meaningful interactions", "milestone": "Unexpected emotional intimacy"},
    {"timeline": "Day 76-90", "expectation": "INTEGRATION - New frequencies feel like YOU", "milestone": "Natural relational confidence"}
]

# Daily practices (Section 11)
DAILY_PRACTICES = {
    "morning_ritual": [
        "Frequency listening for your lowest category",
        "Intention setting: \"Today I will honor [Nakshatra] by...\""
    ],
    "throughout_day": [
        "Pause before important conversations: \"Am I honoring or violating my relationship nakshatras?\"",
        "Conscious listening practice (Shravana activation)",
        "Gentle curiosity in conversations (Mrigashirsha activation)"
    ],
    "evening_reflection": [
        "Where did I connect well today?",
        "Where did I struggle in communication?",
        "What would I do differently?",
        "What am I learning about my patterns?"
    ],
    "weekly_review": [
        "Track relationship synchronicities",
        "Note communication patterns",
        "Identify any Golden Rule violations",
        "Adjust practice for coming week"
    ]
}

# Success indicators for tracker (Section 13)
SUCCESS_INDICATORS = {
    "baseline": [
        "Overall Relationship Score: [XX]%",
        "Initiation Category: [XX]%",
        "Communication Category: [XX]%",
        "Commitment Category: [XX]%",
        "Healing Category: [XX]%"
    ],
    "month1": [
        "All categories now above 50%",
        "I notice my relationship patterns more clearly",
        "I catch myself before violating Golden Rules",
        "I remember to do daily practices"
    ],
    "month2": [
        "Overall Score improved by 20%+ from baseline",
        "Golden Rule violations are rare",
        "Communication feels more natural",
        "I feel more confident in relationships"
    ],
    "month3": [
        "Overall Score improved by 30%+ from baseline",
        "At least one category approaching Exalted (70%+)",
        "Relationship patterns feel transformed",
        "I attract/experience healthier connections"
    ]
}

# Consequences of inaction (Section 15)
INACTION_CONSEQUENCES = {
    "Initiation": "Continued difficulty starting relationships; pattern of short-term connections",
    "Communication": "Persistent misunderstandings; emotional loneliness even in relationships",
    "Commitment": "Repeating commitment fears; partners who question your reliability",
    "Healing": "Accumulated resentments; relationships ending over unresolved issues"
}

# Glossary terms (for Appendix)
GLOSSARY = [
    {"term": "Relationship Nakshatra", "definition": "Nakshatras governing love, connection, and partnership"},
    {"term": "Initiation Frequency", "definition": "Energy for creating attraction and initial bonding"},
    {"term": "Communication Frequency", "definition": "Energy for emotional expression and deep listening"},
    {"term": "Commitment Frequency", "definition": "Energy for loyalty, reliability, and partnership stability"},
    {"term": "Healing Frequency", "definition": "Energy for forgiveness, repair, and growth through challenges"},
    {"term": "Deficiency Threshold", "definition": "Score below 50% indicating critical attention needed"}
]

# Calculation method (for Appendix)
CALCULATION_METHOD = """
How Your Relationship Score is Calculated:

1. Your voice is analyzed for activation levels in all 12 Relationship Nakshatra ranges
2. Each Nakshatra receives an individual score from 0-100%
3. Status is determined by score thresholds:
   • 70% and above: EXALTED - Peak vibration, exceptional relating
   • 50% - 69%: NORMAL - Balanced, supportive energy
   • 20% - 49%: WEAK - Diminished frequency causing challenges
   • Below 20%: MALEFIC/INACTIVE - Critical blocks requiring immediate attention
4. Category scores are averages of their 3 constituent nakshatras
5. Overall Relationship Score = (Sum of all 12 scores ÷ 12)

DEFICIENCY THRESHOLD: Any score below 50% requires immediate attention and indicates a specific relationship pattern that will continue until addressed.
"""

# Complete mapping for Appendix table
COMPLETE_MAPPING = []
for nak in ALL_NAKSHATRAS:
    # Find category
    category = "Other"
    for cat_name, naks_list in RELATIONSHIP_NAKSHATRAS.items():
        if nak in naks_list:
            category = cat_name.replace("_", " ").title()
            break
    
    COMPLETE_MAPPING.append({
        "nakshatra": nak,
        "category": category,
        "planet": RULING_PLANETS[nak],
        "element": ELEMENTS[nak],
        "chakra": CHAKRAS[nak],
        "deity": DEITIES[nak],
        "symbol": SYMBOLS[nak],
        "archetype": RELATIONSHIP_ARCHETYPES[nak],
        "golden_rule": GOLDEN_RULES[nak]
    })