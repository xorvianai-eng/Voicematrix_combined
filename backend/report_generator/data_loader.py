# backend/report_generator/data_loader.py
def bar_from_score(score):
    """Convert score to visual bar"""
    if score >= 90:
        return "██████████"
    elif score >= 80:
        return "█████████░"
    elif score >= 70:
        return "████████░░"
    elif score >= 60:
        return "███████░░░"
    elif score >= 50:
        return "██████░░░░"
    elif score >= 40:
        return "█████░░░░░"
    elif score >= 30:
        return "████░░░░░░"
    elif score >= 20:
        return "███░░░░░░░"
    elif score >= 10:
        return "██░░░░░░░░"
    else:
        return "█░░░░░░░░░"

def load_nakshatra_map():
    """Load mapping of Nakshatras to notes and planets"""
    return {
        "Ashwini": {"note": "C", "planet": "Ketu", "chakra": "Third Eye", "element": "Earth", "deity": "Ashwini Kumaras", "symbol": "Horse head", "bija_mantra": "Om Ashwini", "name_mantra": "Om Ashwiniya Namah"},
        "Bharani": {"note": "C#", "planet": "Venus", "chakra": "Sacral", "element": "Earth", "deity": "Yama", "symbol": "Yoni", "bija_mantra": "Om Bharani", "name_mantra": "Om Bharanya Namah"},
        "Krittika": {"note": "D", "planet": "Sun", "chakra": "Solar Plexus", "element": "Fire", "deity": "Agni", "symbol": "Razor", "bija_mantra": "Om Krittika", "name_mantra": "Om Krittikaya Namah"},
        "Rohini": {"note": "D#", "planet": "Moon", "chakra": "Heart", "element": "Earth", "deity": "Brahma", "symbol": "Chariot", "bija_mantra": "Om Rohini", "name_mantra": "Om Rohinya Namah"},
        "Mrigashirsha": {"note": "E", "planet": "Mars", "chakra": "Throat", "element": "Earth", "deity": "Soma", "symbol": "Deer head", "bija_mantra": "Om Mrigashirsha", "name_mantra": "Om Mrigashirshaya Namah"},
        "Ardra": {"note": "F", "planet": "Rahu", "chakra": "Third Eye", "element": "Water", "deity": "Rudra", "symbol": "Teardrop", "bija_mantra": "Om Ardra", "name_mantra": "Om Ardraya Namah"},
        "Punarvasu": {"note": "F#", "planet": "Jupiter", "chakra": "Heart", "element": "Air", "deity": "Aditi", "symbol": "Quiver", "bija_mantra": "Om Punarvasu", "name_mantra": "Om Punarvasave Namah"},
        "Pushya": {"note": "G", "planet": "Saturn", "chakra": "Sacral", "element": "Water", "deity": "Brihaspati", "symbol": "Circle", "bija_mantra": "Om Pushya", "name_mantra": "Om Pushyaya Namah"},
        "Ashlesha": {"note": "G#", "planet": "Mercury", "chakra": "Solar Plexus", "element": "Water", "deity": "Nagas", "symbol": "Serpent", "bija_mantra": "Om Ashlesha", "name_mantra": "Om Ashleshaya Namah"},
        "Magha": {"note": "A", "planet": "Ketu", "chakra": "Root", "element": "Water", "deity": "Pitris", "symbol": "Throne", "bija_mantra": "Om Magha", "name_mantra": "Om Maghaya Namah"},
        "Purva Phalguni": {"note": "A#", "planet": "Venus", "chakra": "Sacral", "element": "Earth", "deity": "Bhaga", "symbol": "Swing", "bija_mantra": "Om Purva Phalguni", "name_mantra": "Om Purva Phalgunya Namah"},
        "Uttara Phalguni": {"note": "B", "planet": "Sun", "chakra": "Heart", "element": "Earth", "deity": "Aryaman", "symbol": "Four legs", "bija_mantra": "Om Uttara Phalguni", "name_mantra": "Om Uttara Phalgunya Namah"},
        "Hasta": {"note": "C", "planet": "Moon", "chakra": "Throat", "element": "Earth", "deity": "Savitar", "symbol": "Hand", "bija_mantra": "Om Hasta", "name_mantra": "Om Hastaya Namah"},
        "Chitra": {"note": "C#", "planet": "Mars", "chakra": "Solar Plexus", "element": "Fire", "deity": "Vishvakarma", "symbol": "Bright", "bija_mantra": "Om Chitra", "name_mantra": "Om Chitraya Namah"},
        "Swati": {"note": "D", "planet": "Rahu", "chakra": "Throat", "element": "Air", "deity": "Vayu", "symbol": "Coral", "bija_mantra": "Om Swati", "name_mantra": "Om Swataya Namah"},
        "Vishakha": {"note": "D#", "planet": "Jupiter", "chakra": "Solar Plexus", "element": "Fire", "deity": "Indra & Agni", "symbol": "Archway", "bija_mantra": "Om Vishakha", "name_mantra": "Om Vishakhaya Namah"},
        "Anuradha": {"note": "E", "planet": "Saturn", "chakra": "Heart", "element": "Fire", "deity": "Mitra", "symbol": "Lotus", "bija_mantra": "Om Anuradha", "name_mantra": "Om Anuradhaya Namah"},
        "Jyeshtha": {"note": "F", "planet": "Mercury", "chakra": "Root", "element": "Water", "deity": "Indra", "symbol": "Earring", "bija_mantra": "Om Jyeshtha", "name_mantra": "Om Jyeshthaya Namah"},
        "Mula": {"note": "F#", "planet": "Ketu", "chakra": "Root", "element": "Water", "deity": "Nirriti", "symbol": "Roots", "bija_mantra": "Om Mula", "name_mantra": "Om Mulaya Namah"},
        "Purva Ashadha": {"note": "G", "planet": "Venus", "chakra": "Sacral", "element": "Water", "deity": "Apas", "symbol": "Elephant tusk", "bija_mantra": "Om Purva Ashadha", "name_mantra": "Om Purva Ashadhaya Namah"},
        "Uttara Ashadha": {"note": "G#", "planet": "Sun", "chakra": "Solar Plexus", "element": "Water", "deity": "Vishvadevas", "symbol": "Plank", "bija_mantra": "Om Uttara Ashadha", "name_mantra": "Om Uttara Ashadhaya Namah"},
        "Shravana": {"note": "A", "planet": "Moon", "chakra": "Throat", "element": "Air", "deity": "Vishnu", "symbol": "Ear", "bija_mantra": "Om Shravana", "name_mantra": "Om Shravanaya Namah"},
        "Dhanishta": {"note": "A#", "planet": "Mars", "chakra": "Third Eye", "element": "Air", "deity": "Vasus", "symbol": "Drum", "bija_mantra": "Om Dhanishta", "name_mantra": "Om Dhanishtaya Namah"},
        "Shatabhisha": {"note": "B", "planet": "Rahu", "chakra": "Third Eye", "element": "Air", "deity": "Varuna", "symbol": "Circle", "bija_mantra": "Om Shatabhisha", "name_mantra": "Om Shatabhishaya Namah"},
        "Purva Bhadrapada": {"note": "C", "planet": "Jupiter", "chakra": "Crown", "element": "Fire", "deity": "Aja Ekapada", "symbol": "Sword", "bija_mantra": "Om Purva Bhadrapada", "name_mantra": "Om Purva Bhadrapadaya Namah"},
        "Uttara Bhadrapada": {"note": "C#", "planet": "Saturn", "chakra": "Crown", "element": "Fire", "deity": "Ahir Budhnya", "symbol": "Serpent", "bija_mantra": "Om Uttara Bhadrapada", "name_mantra": "Om Uttara Bhadrapadaya Namah"},
        "Revati": {"note": "D", "planet": "Mercury", "chakra": "Crown", "element": "Earth", "deity": "Pushan", "symbol": "Fish", "bija_mantra": "Om Revati", "name_mantra": "Om Revataya Namah"}
    }

def load_nakshatra_traits():
    """Load positive and negative traits for each Nakshatra"""
    return {
        "Ashwini": {"positive": ["Swift", "Healing", "Pioneering", "Energetic", "Independent"], "negative": ["Impulsive", "Restless", "Reckless", "Impatient", "Unstable"]},
        "Bharani": {"positive": ["Transforming", "Sustaining", "Patient", "Committed", "Strong"], "negative": ["Possessive", "Secretive", "Intense", "Dramatic", "Controlling"]},
        "Krittika": {"positive": ["Sharp", "Ambitious", "Courageous", "Determined", "Cutting-edge"], "negative": ["Aggressive", "Critical", "Harsh", "Competitive", "Stubborn"]},
        "Rohini": {"positive": ["Creative", "Nurturing", "Abundant", "Magnetic", "Sensual"], "negative": ["Indulgent", "Materialistic", "Possessive", "Stubborn", "Complacent"]},
        "Mrigashirsha": {"positive": ["Curious", "Seeking", "Gentle", "Playful", "Explorative"], "negative": ["Indecisive", "Scattered", "Restless", "Superficial", "Elusive"]},
        "Ardra": {"positive": ["Intense", "Transformative", "Profound", "Determined", "Honest"], "negative": ["Destructive", "Volatile", "Hurtful", "Emotional", "Unstable"]},
        "Punarvasu": {"positive": ["Renewing", "Optimistic", "Expansive", "Wise", "Nurturing"], "negative": ["Over-optimistic", "Unfocused", "Restless", "Indulgent", "Naive"]},
        "Pushya": {"positive": ["Nurturing", "Strong", "Spiritual", "Supportive", "Stable"], "negative": ["Overprotective", "Clingy", "Possessive", "Rigid", "Self-righteous"]},
        "Ashlesha": {"positive": ["Intense", "Strategic", "Wise", "Protective", "Charismatic"], "negative": ["Manipulative", "Deceptive", "Cunning", "Jealous", "Secretive"]},
        "Magha": {"positive": ["Royal", "Authoritative", "Proud", "Honorable", "Dignified"], "negative": ["Arrogant", "Elitist", "Domineering", "Status-obsessed", "Entitled"]},
        "Purva Phalguni": {"positive": ["Romantic", "Creative", "Enjoying", "Charming", "Artistic"], "negative": ["Indulgent", "Superficial", "Self-centered", "Lazy", "Promiscuous"]},
        "Uttara Phalguni": {"positive": ["Leader", "Ambitious", "Generous", "Responsible", "Steady"], "negative": ["Controlling", "Workaholic", "Inflexible", "Demanding", "Rigid"]},
        "Hasta": {"positive": ["Skilled", "Clever", "Resourceful", "Adaptable", "Artful"], "negative": ["Tricky", "Dishonest", "Restless", "Superficial", "Gossipy"]},
        "Chitra": {"positive": ["Visionary", "Creative", "Designer", "Beautiful", "Inspiring"], "negative": ["Perfectionist", "Vain", "Showy", "Illusory", "Prideful"]},
        "Swati": {"positive": ["Independent", "Flexible", "Adaptable", "Balanced", "Diplomatic"], "negative": ["Unstable", "Indecisive", "Rootless", "Scattered", "Avoidant"]},
        "Vishakha": {"positive": ["Focused", "Determined", "Purposeful", "Ambitious", "Goal-oriented"], "negative": ["Obsessive", "Fixated", "Competitive", "Aggressive", "Uncompromising"]},
        "Anuradha": {"positive": ["Devoted", "Loyal", "Strategic", "Supportive", "Focused"], "negative": ["Possessive", "Controlling", "Dependent", "Jealous", "Secretive"]},
        "Jyeshtha": {"positive": ["Protective", "Responsible", "Senior", "Wise", "Authoritative"], "negative": ["Domineering", "Controlling", "Jealous", "Suspicious", "Possessive"]},
        "Mula": {"positive": ["Rooted", "Foundational", "Deep", "Investigative", "Grounded"], "negative": ["Destructive", "Extreme", "Nihilistic", "Skeptical", "Harsh"]},
        "Purva Ashadha": {"positive": ["Victorious", "Invincible", "Courageous", "Assertive", "Winning"], "negative": ["Arrogant", "Conceited", "Aggressive", "Overconfident", "Domineering"]},
        "Uttara Ashadha": {"positive": ["Achiever", "Expansive", "Leader", "Wise", "Persistent"], "negative": ["Overambitious", "Workaholic", "Rigid", "Proud", "Uncompromising"]},
        "Shravana": {"positive": ["Listener", "Learner", "Wise", "Communicative", "Intuitive"], "negative": ["Scattered", "Overly-dependent", "Restless", "Unfocused", "Gullible"]},
        "Dhanishta": {"positive": ["Famous", "Rhythmic", "Prosperous", "Musical", "Generous"], "negative": ["Showy", "Materialistic", "Loud", "Competitive", "Reckless"]},
        "Shatabhisha": {"positive": ["Healer", "Mysterious", "Researcher", "Deep", "Intuitive"], "negative": ["Secretive", "Isolated", "Paranoid", "Withdrawn", "Unconventional"]},
        "Purva Bhadrapada": {"positive": ["Transformative", "Ascetic", "Spiritual", "Intense", "Wise"], "negative": ["Fanatic", "Extreme", "Angry", "Judgmental", "Scary"]},
        "Uttara Bhadrapada": {"positive": ["Spiritual", "Grounded", "Deep", "Stable", "Compassionate"], "negative": ["Lazy", "Slow", "Withdrawn", "Resistant", "Pessimistic"]},
        "Revati": {"positive": ["Completer", "Nurturing", "Compassionate", "Gentle", "Guiding"], "negative": ["Overgiving", "Boundary-less", "Weak", "Dependent", "Naive"]}
    }

def load_note_emotions():
    """Load emotional associations for each note"""
    return {
        "C": {"positive": ["Grounded", "Stable", "Rooted", "Secure"], "negative": ["Insecure", "Unstable", "Fearful"]},
        "C#": {"positive": ["Intense", "Passionate", "Transforming"], "negative": ["Destructive", "Volatile", "Angry"]},
        "D": {"positive": ["Balanced", "Harmonious", "Centered"], "negative": ["Unbalanced", "Disharmonious", "Indecisive"]},
        "D#": {"positive": ["Creative", "Abundant", "Nurturing"], "negative": ["Indulgent", "Possessive", "Greedy"]},
        "E": {"positive": ["Curious", "Exploring", "Open"], "negative": ["Restless", "Scattered", "Superficial"]},
        "F": {"positive": ["Intense", "Profound", "Transformative"], "negative": ["Destructive", "Hurtful", "Volatile"]},
        "F#": {"positive": ["Renewing", "Optimistic", "Expanding"], "negative": ["Unfocused", "Restless", "Naive"]},
        "G": {"positive": ["Nurturing", "Strong", "Supportive"], "negative": ["Overprotective", "Possessive", "Rigid"]},
        "G#": {"positive": ["Strategic", "Intense", "Wise"], "negative": ["Manipulative", "Deceptive", "Cunning"]},
        "A": {"positive": ["Proud", "Dignified", "Authoritative"], "negative": ["Arrogant", "Domineering", "Elitist"]},
        "A#": {"positive": ["Romantic", "Creative", "Enjoying"], "negative": ["Indulgent", "Superficial", "Self-centered"]},
        "B": {"positive": ["Leader", "Ambitious", "Generous"], "negative": ["Controlling", "Workaholic", "Rigid"]}
    }

# Default chakra mappings for Nakshatras (if not in main map)
DEFAULT_CHAKRA = {
    "Ashwini": "Third Eye", "Bharani": "Sacral", "Krittika": "Solar Plexus",
    "Rohini": "Heart", "Mrigashirsha": "Throat", "Ardra": "Third Eye",
    "Punarvasu": "Heart", "Pushya": "Sacral", "Ashlesha": "Solar Plexus",
    "Magha": "Root", "Purva Phalguni": "Sacral", "Uttara Phalguni": "Heart",
    "Hasta": "Throat", "Chitra": "Solar Plexus", "Swati": "Throat",
    "Vishakha": "Solar Plexus", "Anuradha": "Heart", "Jyeshtha": "Root",
    "Mula": "Root", "Purva Ashadha": "Sacral", "Uttara Ashadha": "Solar Plexus",
    "Shravana": "Throat", "Dhanishta": "Third Eye", "Shatabhisha": "Third Eye",
    "Purva Bhadrapada": "Crown", "Uttara Bhadrapada": "Crown", "Revati": "Crown"
}

# Default element mappings for Nakshatras (if not in main map)
DEFAULT_ELEMENT = {
    "Ashwini": "Earth", "Bharani": "Earth", "Krittika": "Fire",
    "Rohini": "Earth", "Mrigashirsha": "Earth", "Ardra": "Water",
    "Punarvasu": "Air", "Pushya": "Water", "Ashlesha": "Water",
    "Magha": "Water", "Purva Phalguni": "Earth", "Uttara Phalguni": "Earth",
    "Hasta": "Earth", "Chitra": "Fire", "Swati": "Air",
    "Vishakha": "Fire", "Anuradha": "Fire", "Jyeshtha": "Water",
    "Mula": "Water", "Purva Ashadha": "Water", "Uttara Ashadha": "Water",
    "Shravana": "Air", "Dhanishta": "Air", "Shatabhisha": "Air",
    "Purva Bhadrapada": "Fire", "Uttara Bhadrapada": "Fire", "Revati": "Earth"
}

def get_status_and_score(hits, avg_hits):
    """Determine status and base score based on hits compared to average"""
    if hits == 0:
        return "INACTIVE", 0.0
    elif hits < avg_hits:
        return "MALEFIC", 0.5
    elif hits < 1.5 * avg_hits:
        return "NORMAL", 1.0
    else:
        return "EXALTED", 1.0