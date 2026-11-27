# backend/report_generator/career_data.py
# Static data for Career Nakshatra reports

# The 12 Career Nakshatras
CAREER_NAKSHATRAS = [
    "Ashwini",
    "Bharani",
    "Krittika",
    "Rohini",
    "Magha",
    "Uttara Phalguni",
    "Pushya",
    "Ashlesha",
    "Dhanishta",
    "Shravana",
    "Uttara Bhadrapada",
    "Revati"
]

# Categories mapping
CATEGORIES = {
    "PIONEER": ["Ashwini"],
    "CREATOR": ["Bharani", "Rohini", "Pushya"],
    "LEADER": ["Krittika", "Magha", "Uttara Phalguni", "Ashlesha"],
    "COMMUNICATOR": ["Shravana"],
    "HEALER": ["Uttara Bhadrapada", "Revati"],
    "ACHIEVER": ["Dhanishta"],
    "TECHNOLOGY": ["Ashwini", "Hasta", "Chitra"],  # Note: Hasta & Chitra not in main 12 but for career mapping
    "LAW": ["Krittika", "Vishakha", "Anuradha"],
    "MEDICINE": ["Revati", "Uttara Bhadrapada", "Pushya", "Ashwini"],
    "SOCIAL_WORK": ["Revati", "Uttara Bhadrapada", "Shravana", "Purva Ashadha"],
    "ENTREPRENEURSHIP": ["Ashwini", "Bharani", "Rohini", "Pushya", "Magha", "Dhanishta"]
}

# Category definitions for Section 2
CATEGORY_DEFINITIONS = [
    {
        "name": "PIONEER & INNOVATOR",
        "core_energy": "Speed, Initiative, New Beginnings",
        "nakshatras": ["Ashwini"],
        "best_for": "Startups, Innovation, First-mover roles",
        "description": "You are a natural initiator. You thrive on being first, moving quickly, and breaking new ground."
    },
    {
        "name": "CREATOR & BUILDER",
        "core_energy": "Creation, Nurturing, Tangible Value",
        "nakshatras": ["Bharani", "Rohini", "Pushya"],
        "best_for": "Arts, Real Estate, Education, Finance",
        "description": "You bring ideas into physical form. You excel at building, nurturing, and creating lasting value."
    },
    {
        "name": "LEADER & STRATEGIST",
        "core_energy": "Authority, Strategy, Legacy",
        "nakshatras": ["Krittika", "Magha", "Uttara Phalguni", "Ashlesha"],
        "best_for": "Leadership, Management, Consulting, Research",
        "description": "You are wired for leadership. You see the big picture, plan strategically, and build legacies."
    },
    {
        "name": "COMMUNICATOR & HEALER",
        "core_energy": "Communication, Listening, Healing",
        "nakshatras": ["Shravana", "Revati", "Uttara Bhadrapada"],
        "best_for": "Media, Counseling, Healing Arts, Service",
        "description": "You connect deeply with others. You listen, heal, and communicate with profound impact."
    },
    {
        "name": "ACHIEVER & CELEBRITY",
        "core_energy": "Fame, Achievement, Recognition",
        "nakshatras": ["Dhanishta", "Uttara Ashadha"],
        "best_for": "Entertainment, Sports, Public Figures",
        "description": "You are meant to be seen. You thrive on recognition, achievement, and public success."
    }
]

# Ruling Planets
RULING_PLANETS = {
    "Ashwini": "Ketu",
    "Bharani": "Venus",
    "Krittika": "Sun",
    "Rohini": "Moon",
    "Magha": "Ketu",
    "Uttara Phalguni": "Sun",
    "Pushya": "Saturn",
    "Ashlesha": "Mercury",
    "Dhanishta": "Mars",
    "Shravana": "Moon",
    "Uttara Bhadrapada": "Saturn",
    "Revati": "Mercury"
}

# Elements
ELEMENTS = {
    "Ashwini": "Earth",
    "Bharani": "Earth",
    "Krittika": "Fire",
    "Rohini": "Earth",
    "Magha": "Water",
    "Uttara Phalguni": "Earth",
    "Pushya": "Water",
    "Ashlesha": "Water",
    "Dhanishta": "Air",
    "Shravana": "Air",
    "Uttara Bhadrapada": "Fire",
    "Revati": "Earth"
}

# Chakras
CHAKRAS = {
    "Ashwini": "Third Eye",
    "Bharani": "Sacral",
    "Krittika": "Solar Plexus",
    "Rohini": "Heart",
    "Magha": "Root",
    "Uttara Phalguni": "Heart",
    "Pushya": "Sacral",
    "Ashlesha": "Solar Plexus",
    "Dhanishta": "Third Eye",
    "Shravana": "Throat",
    "Uttara Bhadrapada": "Crown",
    "Revati": "Crown"
}

# Deities
DEITIES = {
    "Ashwini": "Ashwini Kumaras",
    "Bharani": "Yama",
    "Krittika": "Agni",
    "Rohini": "Brahma",
    "Magha": "Pitris",
    "Uttara Phalguni": "Aryaman",
    "Pushya": "Brihaspati",
    "Ashlesha": "Nagas",
    "Dhanishta": "Vasus",
    "Shravana": "Vishnu",
    "Uttara Bhadrapada": "Ahir Budhnya",
    "Revati": "Pushan"
}

# Career Archetypes
CAREER_ARCHETYPES = {
    "Ashwini": "The Pioneer",
    "Bharani": "The Sustainer",
    "Krittika": "The Burning Ambition",
    "Rohini": "The Creative Magnate",
    "Magha": "The Royal Authority",
    "Uttara Phalguni": "The Legacy Leader",
    "Pushya": "The Nurturing Guide",
    "Ashlesha": "The Strategic Mind",
    "Dhanishta": "The Fame Achiever",
    "Shravana": "The Strategic Listener",
    "Uttara Bhadrapada": "The Spiritual Anchor",
    "Revati": "The Nurturing Completer"
}

# Golden Rules (Core Requirements)
GOLDEN_RULES = {
    "Ashwini": "Initiate boldly, move quickly",
    "Bharani": "Sustain through challenges",
    "Krittika": "Cut through confusion with clarity",
    "Rohini": "Create tangible value and beauty",
    "Magha": "Lead with dignity and legacy",
    "Uttara Phalguni": "Build lasting impact through service",
    "Pushya": "Nurture growth in others",
    "Ashlesha": "Strategize and research deeply",
    "Dhanishta": "Seek recognition through collective success",
    "Shravana": "Listen and learn continuously",
    "Uttara Bhadrapada": "Serve and heal with compassion",
    "Revati": "Complete and nurture with care"
}

# When Honored - Career success
WHEN_HONORED = {
    "Ashwini": "First-mover success, innovation, quick wins",
    "Bharani": "Project completion, reliability, sustained growth",
    "Krittika": "Leadership, decisive action, career advancement",
    "Rohini": "Abundance through creativity, recognition for value",
    "Magha": "Respect, authority, promotion, legacy building",
    "Uttara Phalguni": "Philanthropic success, lasting impact",
    "Pushya": "Teaching, mentoring, advising success",
    "Ashlesha": "Strategic success, insights, hidden opportunities",
    "Dhanishta": "Fame, public recognition, collective success",
    "Shravana": "Deep understanding, wisdom, informed decisions",
    "Uttara Bhadrapada": "Fulfilling service work, purpose-driven career",
    "Revati": "Finished projects, client loyalty, completion"
}

# When Violated - Career blocks (<50%)
WHEN_VIOLATED = {
    "Ashwini": "Procrastination, missed opportunities",
    "Bharani": "Abandoning projects, lack of follow-through",
    "Krittika": "Indecision, being overlooked",
    "Rohini": "Creative blocks, undervaluing work",
    "Magha": "Lack of recognition, feeling invisible",
    "Uttara Phalguni": "Short-term thinking, no lasting impact",
    "Pushya": "Feeling unsupported, inability to guide",
    "Ashlesha": "Surface thinking, missing hidden factors",
    "Dhanishta": "Working in shadows, no recognition",
    "Shravana": "Missing information, poor decisions",
    "Uttara Bhadrapada": "Burnout, lack of purpose",
    "Revati": "Unfinished work, poor follow-through"
}

# Anti-Patterns (What NOT to Do)
ANTI_PATTERNS = {
    "Ashwini": [
        "DO NOT: Hesitate when opportunities arise",
        "DO NOT: Overthink instead of acting",
        "DO NOT: Wait for perfect conditions"
    ],
    "Bharani": [
        "DO NOT: Abandon projects halfway",
        "DO NOT: Give up when challenges appear",
        "DO NOT: Lack follow-through"
    ],
    "Krittika": [
        "DO NOT: Waver in your decisions",
        "DO NOT: Let confusion paralyze you",
        "DO NOT: Avoid difficult conversations"
    ],
    "Rohini": [
        "DO NOT: Undervalue your creative work",
        "DO NOT: Cut corners on quality",
        "DO NOT: Copy others instead of creating"
    ],
    "Magha": [
        "DO NOT: Compromise your integrity",
        "DO NOT: Seek recognition unearned",
        "DO NOT: Neglect your legacy"
    ],
    "Uttara Phalguni": [
        "DO NOT: Think only short-term",
        "DO NOT: Lead with ego instead of service",
        "DO NOT: Ignore your impact on others"
    ],
    "Pushya": [
        "DO NOT: Rush growth processes",
        "DO NOT: Neglect to nurture others",
        "DO NOT: Withhold support"
    ],
    "Ashlesha": [
        "DO NOT: Stay at surface level",
        "DO NOT: Ignore hidden dynamics",
        "DO NOT: Act without strategy"
    ],
    "Dhanishta": [
        "DO NOT: Take all credit for yourself",
        "DO NOT: Work in isolation",
        "DO NOT: Avoid public visibility"
    ],
    "Shravana": [
        "DO NOT: Assume without listening",
        "DO NOT: Dismiss others' input",
        "DO NOT: Stop learning"
    ],
    "Uttara Bhadrapada": [
        "DO NOT: Neglect self-care",
        "DO NOT: Work without purpose",
        "DO NOT: Ignore spiritual dimensions"
    ],
    "Revati": [
        "DO NOT: Leave things unfinished",
        "DO NOT: Neglect final details",
        "DO NOT: Fail to follow through"
    ]
}

# Status definitions (for Section 3)
STATUS_DEFINITIONS = {
    "EXALTED": {
        "description": "Peak vibration, exceptional gifts",
        "meaning": "Your natural career superpower",
        "threshold": 85,
        "color": "#2e7d32",
        "icon": "✨"
    },
    "NORMAL": {
        "description": "Balanced, supportive energy",
        "meaning": "Your career energy flows steadily",
        "threshold": 70,
        "color": "#1976d2",
        "icon": "✅"
    },
    "WEAK": {
        "description": "Diminished frequency needing activation",
        "meaning": "This area needs conscious practice",
        "threshold": 50,
        "color": "#ed6c02",
        "icon": "⚠️"
    },
    "MALEFIC": {
        "description": "Deficient frequency creating blocks",
        "meaning": "Immediate attention required",
        "threshold": 0,
        "color": "#c62828",
        "icon": "🔴"
    },
    "INACTIVE": {
        "description": "Missing energy - dormant gift",
        "meaning": "Waiting to be awakened",
        "threshold": 0,
        "color": "#6a1b9a",
        "icon": "⚫"
    }
}

# Score thresholds
SCORE_THRESHOLDS = {
    "EXALTED": {"min": 85, "max": 100},
    "NORMAL": {"min": 70, "max": 84},
    "WEAK": {"min": 50, "max": 69},
    "MALEFIC": {"min": 1, "max": 49},
    "INACTIVE": {"min": 0, "max": 0}
}

# Expanded profession lists by category
PROFESSIONS = {
    "PIONEER": [
        {"title": "Tech Startup Founder", "description": "Launch innovative companies, disrupt industries"},
        {"title": "AI/ML Researcher", "description": "Pioneer new algorithms and artificial intelligence"},
        {"title": "Innovation Consultant", "description": "Help organizations embrace new ideas"},
        {"title": "R&D Director", "description": "Lead research and development initiatives"},
        {"title": "Product Developer", "description": "Create new products from concept to market"},
        {"title": "Venture Capitalist", "description": "Identify and fund groundbreaking startups"},
        {"title": "Entrepreneur", "description": "Build businesses from the ground up"}
    ],
    "CREATOR": [
        {"title": "Architect", "description": "Design buildings and physical spaces"},
        {"title": "Real Estate Developer", "description": "Create communities and properties"},
        {"title": "Artist / Painter / Sculptor", "description": "Express through visual creation"},
        {"title": "Luxury Brand Manager", "description": "Build premium products and experiences"},
        {"title": "Financial Planner", "description": "Help others build wealth"},
        {"title": "Teacher / Professor", "description": "Educate and inspire students"},
        {"title": "Mentor / Coach", "description": "Guide others to their potential"},
        {"title": "Curriculum Designer", "description": "Create educational programs"},
        {"title": "Interior Designer", "description": "Create beautiful spaces"},
        {"title": "Chef / Restaurateur", "description": "Create culinary experiences"},
        {"title": "Craftsman / Artisan", "description": "Create handcrafted goods"}
    ],
    "LEADER": [
        {"title": "CEO / Executive Director", "description": "Lead organizations to success"},
        {"title": "Management Consultant", "description": "Solve complex business problems"},
        {"title": "Corporate Strategist", "description": "Plan long-term organizational direction"},
        {"title": "Lawyer / Judge", "description": "Uphold justice and rule of law"},
        {"title": "Politician / Diplomat", "description": "Lead communities and nations"},
        {"title": "University Dean", "description": "Lead academic institutions"},
        {"title": "Research Scientist", "description": "Discover new knowledge"},
        {"title": "Psychologist / Therapist", "description": "Heal minds and emotions"},
        {"title": "Intelligence Analyst", "description": "Uncover hidden patterns"},
        {"title": "Military Leader", "description": "Lead and protect"},
        {"title": "Non-Profit Director", "description": "Lead mission-driven organizations"},
        {"title": "Policy Maker", "description": "Shape laws and regulations"}
    ],
    "COMMUNICATOR": [
        {"title": "Journalist / Reporter", "description": "Uncover and share truth"},
        {"title": "Author / Writer", "description": "Create through words"},
        {"title": "Editor / Publisher", "description": "Shape what the world reads"},
        {"title": "Translator / Interpreter", "description": "Bridge languages and cultures"},
        {"title": "Podcaster / Content Creator", "description": "Create digital media"},
        {"title": "Social Media Manager", "description": "Build online communities"},
        {"title": "Public Relations Specialist", "description": "Shape public perception"}
    ],
    "HEALER": [
        {"title": "Physician / Surgeon", "description": "Diagnose and treat medical conditions"},
        {"title": "Holistic Healer", "description": "Treat the whole person"},
        {"title": "Nurse / Caregiver", "description": "Provide compassionate care"},
        {"title": "Physical Therapist", "description": "Restore physical function"},
        {"title": "Mental Health Counselor", "description": "Support emotional wellness"},
        {"title": "Psychiatrist", "description": "Treat mental illness"},
        {"title": "Ayurvedic Doctor", "description": "Practice traditional healing"},
        {"title": "Acupuncturist", "description": "Balance energy through points"}
    ],
    "ACHIEVER": [
        {"title": "Musician / Singer", "description": "Create and perform music"},
        {"title": "Actor / Performer", "description": "Bring stories to life"},
        {"title": "Film Director", "description": "Lead creative vision"},
        {"title": "Producer", "description": "Make creative projects happen"},
        {"title": "Dancer / Choreographer", "description": "Express through movement"},
        {"title": "Comedian", "description": "Bring joy through humor"},
        {"title": "Athlete / Sportsperson", "description": "Excel in physical competition"},
        {"title": "Sports Coach", "description": "Develop athletic talent"},
        {"title": "Team Captain", "description": "Lead teams to victory"},
        {"title": "Motivational Speaker", "description": "Inspire audiences"},
        {"title": "Celebrity Influencer", "description": "Shape culture through presence"}
    ],
    "TECHNOLOGY": [
        {"title": "Software Developer / Engineer", "description": "Build digital solutions"},
        {"title": "AI / Machine Learning Specialist", "description": "Create intelligent systems"},
        {"title": "Data Scientist", "description": "Extract insights from data"},
        {"title": "Cybersecurity Expert", "description": "Protect digital assets"},
        {"title": "Cloud Architect", "description": "Design scalable infrastructure"},
        {"title": "Blockchain Developer", "description": "Build decentralized systems"},
        {"title": "Game Developer", "description": "Create interactive experiences"},
        {"title": "UI/UX Designer", "description": "Design user-centered interfaces"},
        {"title": "IT Project Manager", "description": "Lead technology initiatives"},
        {"title": "DevOps Engineer", "description": "Bridge development and operations"},
        {"title": "Robotics Engineer", "description": "Create intelligent machines"}
    ],
    "LAW": [
        {"title": "Lawyer / Attorney", "description": "Advocate for clients"},
        {"title": "Judge / Magistrate", "description": "Uphold justice impartially"},
        {"title": "Legal Consultant", "description": "Advise on legal matters"},
        {"title": "Corporate Counsel", "description": "Guide business legally"},
        {"title": "Human Rights Advocate", "description": "Defend fundamental rights"},
        {"title": "Public Prosecutor", "description": "Represent the people"},
        {"title": "Defense Attorney", "description": "Defend the accused"},
        {"title": "Legal Researcher", "description": "Uncover legal precedents"},
        {"title": "Policy Analyst", "description": "Analyze laws and policies"},
        {"title": "Law Professor", "description": "Teach future lawyers"},
        {"title": "Mediator / Arbitrator", "description": "Resolve disputes peacefully"}
    ],
    "MEDICINE": [
        {"title": "General Physician", "description": "Provide primary care"},
        {"title": "Surgeon", "description": "Perform operations"},
        {"title": "Cardiologist", "description": "Treat heart conditions"},
        {"title": "Neurologist", "description": "Treat nervous system"},
        {"title": "Pediatrician", "description": "Care for children"},
        {"title": "Gynecologist", "description": "Women's health specialist"},
        {"title": "Oncologist", "description": "Treat cancer"},
        {"title": "Dentist", "description": "Oral health specialist"},
        {"title": "Ophthalmologist", "description": "Eye care specialist"},
        {"title": "Dermatologist", "description": "Skin health specialist"},
        {"title": "Psychiatrist", "description": "Mental health specialist"},
        {"title": "Radiologist", "description": "Medical imaging specialist"},
        {"title": "Ayurvedic Doctor", "description": "Traditional medicine"},
        {"title": "Homeopath", "description": "Natural healing"},
        {"title": "Naturopath", "description": "Holistic wellness"},
        {"title": "Pharmacist", "description": "Medication expert"},
        {"title": "Nutritionist / Dietitian", "description": "Food and health"},
        {"title": "Medical Researcher", "description": "Advance medical knowledge"}
    ],
    "SOCIAL_WORK": [
        {"title": "Social Worker", "description": "Support vulnerable populations"},
        {"title": "NGO Founder / Director", "description": "Lead mission-driven organizations"},
        {"title": "Humanitarian Aid Worker", "description": "Help in crisis situations"},
        {"title": "Community Organizer", "description": "Build community power"},
        {"title": "Child Protection Officer", "description": "Protect children"},
        {"title": "Elder Care Specialist", "description": "Support seniors"},
        {"title": "Disability Rights Advocate", "description": "Champion accessibility"},
        {"title": "Refugee Support Worker", "description": "Help displaced people"},
        {"title": "Crisis Intervention Specialist", "description": "Respond to emergencies"},
        {"title": "Rehabilitation Counselor", "description": "Support recovery"},
        {"title": "Domestic Violence Counselor", "description": "Support survivors"},
        {"title": "Substance Abuse Counselor", "description": "Help with addiction"},
        {"title": "International Development Worker", "description": "Global improvement"},
        {"title": "Human Rights Advocate", "description": "Defend universal rights"}
    ],
    "ENTREPRENEURSHIP": [
        {"title": "Startup Founder", "description": "Build new ventures"},
        {"title": "Small Business Owner", "description": "Own and operate business"},
        {"title": "Social Entrepreneur", "description": "Business for social good"},
        {"title": "Franchise Owner", "description": "Operate proven business model"},
        {"title": "E-commerce Entrepreneur", "description": "Build online business"},
        {"title": "Tech Entrepreneur", "description": "Technology-based business"},
        {"title": "Serial Entrepreneur", "description": "Start multiple ventures"},
        {"title": "Venture Capitalist", "description": "Fund growing businesses"},
        {"title": "Business Angel", "description": "Invest in startups"},
        {"title": "Incubator Director", "description": "Nurture new businesses"},
        {"title": "Product Creator", "description": "Bring products to market"},
        {"title": "Brand Founder", "description": "Build brands from scratch"}
    ]
}

# Category match explanations
CATEGORY_MATCH_EXPLANATIONS = {
    "PIONEER": "You have the energy to start new things, take risks, and move quickly. You thrive in environments that reward innovation and first-mover advantage.",
    "CREATOR": "You have the gift of bringing ideas into physical form. You excel at building, nurturing, and creating lasting value that others can see and touch.",
    "LEADER": "You are wired for leadership. You see the big picture, think strategically, and have the presence to guide others toward shared goals.",
    "COMMUNICATOR": "You connect deeply through words and listening. Your ability to understand and be understood makes you effective in roles requiring empathy and clarity.",
    "HEALER": "You have a natural gift for making things whole. Whether healing bodies, minds, or communities, your presence restores and nurtures.",
    "ACHIEVER": "You are meant to be seen. You thrive on recognition, achievement, and the energy of public success.",
    "TECHNOLOGY": "You think in systems and logic. Your mind naturally grasps complex technical concepts and enjoys building with code and structure.",
    "LAW": "You have a strong sense of justice and fairness. You excel at understanding rules, arguing cases, and upholding what is right.",
    "MEDICINE": "You are called to heal. Your compassion combined with precision makes you effective in healthcare and medical fields.",
    "SOCIAL_WORK": "You are driven by service. Your deepest fulfillment comes from helping others and making the world more just and compassionate.",
    "ENTREPRENEURSHIP": "You have the vision and drive to build something of your own. You thrive on the freedom and responsibility of creating value independently."
}

# Success indicators by category
SUCCESS_INDICATORS = {
    "PIONEER": {
        "excel_at": ["Spotting opportunities", "Moving quickly", "Taking calculated risks"],
        "feel_fulfilled_when": ["Launching something new", "Being first to market", "Seeing your vision become real"],
        "recognized_for": ["Innovation", "Speed", "Courage to try new things"]
    },
    "CREATOR": {
        "excel_at": ["Building tangible things", "Nurturing growth", "Creating beauty"],
        "feel_fulfilled_when": ["Seeing your creation used", "Watching things grow", "Making something beautiful"],
        "recognized_for": ["Quality of work", "Attention to detail", "Creative vision"]
    },
    "LEADER": {
        "excel_at": ["Making decisions", "Strategic planning", "Inspiring others"],
        "feel_fulfilled_when": ["Team succeeds", "Vision becomes reality", "Mentoring others"],
        "recognized_for": ["Wisdom", "Decisiveness", "Integrity"]
    },
    "COMMUNICATOR": {
        "excel_at": ["Listening deeply", "Expressing ideas clearly", "Connecting with others"],
        "feel_fulfilled_when": ["Someone feels understood", "Message lands perfectly", "Bridging differences"],
        "recognized_for": ["Empathy", "Clarity", "Wisdom"]
    },
    "HEALER": {
        "excel_at": ["Making people feel better", "Understanding root causes", "Providing comfort"],
        "feel_fulfilled_when": ["Someone heals", "Pain reduces", "Wholeness restored"],
        "recognized_for": ["Compassion", "Effectiveness", "Presence"]
    },
    "ACHIEVER": {
        "excel_at": ["Performing under pressure", "Being seen", "Inspiring audiences"],
        "feel_fulfilled_when": ["Recognized for excellence", "Audience responds", "Records broken"],
        "recognized_for": ["Talent", "Achievement", "Star quality"]
    },
    "TECHNOLOGY": {
        "excel_at": ["Logical thinking", "System design", "Problem-solving"],
        "feel_fulfilled_when": ["Code works perfectly", "Complex problem solved", "Users love your creation"],
        "recognized_for": ["Technical skill", "Innovation", "Elegant solutions"]
    },
    "LAW": {
        "excel_at": ["Analysis", "Argument", "Understanding rules"],
        "feel_fulfilled_when": ["Justice served", "Winning case", "Fair outcome achieved"],
        "recognized_for": ["Sharp mind", "Integrity", "Advocacy"]
    },
    "MEDICINE": {
        "excel_at": ["Diagnosis", "Precision", "Patient care"],
        "feel_fulfilled_when": ["Patient heals", "Lives saved", "Health restored"],
        "recognized_for": ["Skill", "Compassion", "Dedication"]
    },
    "SOCIAL_WORK": {
        "excel_at": ["Empathy", "Advocacy", "Systems thinking"],
        "feel_fulfilled_when": ["Community improves", "Lives changed", "Justice advanced"],
        "recognized_for": ["Dedication", "Compassion", "Effectiveness"]
    },
    "ENTREPRENEURSHIP": {
        "excel_at": ["Vision", "Risk-taking", "Persistence"],
        "feel_fulfilled_when": ["Business grows", "Team succeeds", "Customers happy"],
        "recognized_for": ["Drive", "Success", "Innovation"]
    }
}

# Transformation timeline (Section 14)
TRANSFORMATION_TIMELINE = [
    {"timeline": "Day 1-7", "expectation": "AWARENESS - Notice your career patterns", "milestone": "First awareness of professional blocks"},
    {"timeline": "Day 8-15", "expectation": "CLARITY - Understand past career challenges", "milestone": "Root cause identified"},
    {"timeline": "Day 16-30", "expectation": "FIRST SHIFTS - Small opportunities appear", "milestone": "First lead or inquiry"},
    {"timeline": "Day 31-45", "expectation": "MOMENTUM - Increased confidence at work", "milestone": "Project completed successfully"},
    {"timeline": "Day 46-60", "expectation": "STABILITY - Consistent progress", "milestone": "Recognition from others"},
    {"timeline": "Day 61-75", "expectation": "EXPANSION - New opportunities", "milestone": "Unexpected career opportunity"},
    {"timeline": "Day 76-90", "expectation": "INTEGRATION - New frequencies feel natural", "milestone": "Career clarity and confidence"}
]

# Daily practices (Section 13)
DAILY_PRACTICES = {
    "morning_ritual": [
        "Frequency listening for your lowest category",
        "Intention setting: \"Today I will embody [Nakshatra] by...\""
    ],
    "workday_integration": [
        "Conscious application of your strongest nakshatra energies",
        "Pause before key decisions: \"Am I honoring or violating my career nakshatras?\"",
        "Crystal wearing during work hours"
    ],
    "evening_review": [
        "Where did I use my natural strengths today?",
        "Where did I struggle? Which nakshatra was weak?",
        "What opportunities appeared?",
        "Tomorrow I will focus on..."
    ],
    "weekly_review": [
        "Track career synchronicities and opportunities",
        "Review progress on your 90-day plan",
        "Identify any Golden Rule violations",
        "Plan upcoming week aligned with your strengths"
    ]
}

# Success indicators for tracker (Section 15)
SUCCESS_INDICATORS_TRACKER = {
    "baseline": [
        "Overall Career Score: [XX]%",
        "Pioneer Category: [XX]%",
        "Creator Category: [XX]%",
        "Leader Category: [XX]%",
        "Communicator Category: [XX]%",
        "Achiever Category: [XX]%"
    ],
    "month1": [
        "All categories now above 50%",
        "I notice my career patterns more clearly",
        "I catch myself before violating Golden Rules",
        "I remember to do daily practices"
    ],
    "month2": [
        "Overall Score improved by 20%+ from baseline",
        "Golden Rule violations are rare at work",
        "I feel more confident professionally",
        "Others have noticed positive changes"
    ],
    "month3": [
        "Overall Score improved by 30%+ from baseline",
        "At least one category approaching Exalted (85%+)",
        "Career path feels clear and aligned",
        "New opportunities are appearing",
        "I have taken action toward my recommended career path"
    ]
}

# Glossary terms (for Appendix)
GLOSSARY = [
    {"term": "Nakshatra", "definition": "Lunar mansion; one of 27 divisions of the sky in Vedic astrology"},
    {"term": "Career Nakshatra", "definition": "Specific Nakshatras with potent energy for professional success"},
    {"term": "Career Category", "definition": "Grouping of Nakshatras with similar professional energies"},
    {"term": "Exalted", "definition": "Peak vibration (85%+) indicating exceptional career gifts"},
    {"term": "Normal", "definition": "Balanced vibration (70-84%) supporting steady career progress"},
    {"term": "Weak", "definition": "Diminished frequency (50-69%) needing conscious activation"},
    {"term": "Malefic/Inactive", "definition": "Deficient frequency (0-49%) creating career blocks"},
    {"term": "Golden Rule", "definition": "The core requirement each Nakshatra demands to function beneficially"},
    {"term": "Anti-Pattern", "definition": "Actions that violate a Nakshatra's Golden Rule, creating obstacles"}
]

# Calculation method (for Appendix)
CALCULATION_METHOD = """
How Your Career Score is Calculated:

1. Your voice is analyzed for activation levels in all 12 Career Nakshatra ranges
2. Each Nakshatra receives an individual score from 0-100%
3. Status is determined by score thresholds:
   • 85% and above: EXALTED - Peak vibration, exceptional gifts
   • 70% - 84%: NORMAL - Balanced, supportive energy
   • 50% - 69%: WEAK - Diminished frequency needing activation
   • Below 50%: MALEFIC/INACTIVE - Deficient frequency creating blocks
4. Category scores are averages of their constituent nakshatras
5. Overall Career Score = (Sum of all 12 scores ÷ 12)

Why Scores Below 50% Require Immediate Attention:
When a Career Nakshatra scores below 50%, it means you have been actively violating its Golden Rule. This creates specific blocks in your professional life that must be addressed through behavioral correction.
"""

# Complete mapping for Appendix table
COMPLETE_MAPPING = []
for nak in CAREER_NAKSHATRAS:
    # Find which category this nakshatra belongs to
    category = "Other"
    for cat_name, naks_list in CATEGORIES.items():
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
        "archetype": CAREER_ARCHETYPES[nak],
        "golden_rule": GOLDEN_RULES[nak]
    })