# backend/report_generator/full_planet.py
# FULL ASTRO PLANETARY FREQUENCY ANALYSIS – Corrected with percentage normalization

from datetime import datetime
from .data_loader import bar_from_score

# Calibration: top score ~92.6% instead of 100%
DENOMINATOR_FACTOR = 1.08

def full_planet(hit_counts, client_info=None):
    """
    Generate complete 9‑planet astro analysis report.
    Now normalizes raw hits to percentages (like career nakshatra reports).
    """
    if client_info is None:
        client_info = {
            "client_name": "Client Name",
            "age_gender": "Age / Gender",
            "birth_details": "Not provided",
            "scan_date": datetime.now().strftime("%Y-%m-%d %H:%M"),
            "report_id": f"NS{datetime.now().strftime('%y%m%d%H%M%S')}RAND"
        }

    # Raw hits (no fake defaults)
    planets_raw = {
        'Sun': hit_counts.get('sun', 0),
        'Moon': hit_counts.get('moon', 0),
        'Mars': hit_counts.get('mars', 0),
        'Mercury': hit_counts.get('mercury', 0),
        'Jupiter': hit_counts.get('jupiter', 0),
        'Venus': hit_counts.get('venus', 0),
        'Saturn': hit_counts.get('saturn', 0),
        'Rahu': hit_counts.get('rahu', 0),
        'Ketu': hit_counts.get('ketu', 0)
    }

    # Find maximum hit count among planets (avoid division by zero)
    max_hit = max(planets_raw.values()) if any(planets_raw.values()) else 1

    # Convert to percentages (0–100 scale) with 1.08 calibration
    planet_scores = {}
    for planet, hits in planets_raw.items():
        pct = round((hits / (max_hit * DENOMINATOR_FACTOR)) * 100, 1) if hits > 0 else 0.0
        planet_scores[planet] = pct

    # Status thresholds (same as career nakshatra report)
    def get_status(pct):
        if pct >= 85:
            return "EXALTED"
        elif pct >= 70:
            return "NORMAL"
        elif pct >= 50:
            return "AFFLICTED"
        elif pct > 0:
            return "WEAK"
        else:
            return "DEPLETED"

    planet_status = {p: get_status(pct) for p, pct in planet_scores.items()}

    # Identify strongest and weakest (by percentage)
    non_zero = [(p, pct) for p, pct in planet_scores.items() if pct > 0]
    sorted_planets = sorted(non_zero, key=lambda x: x[1], reverse=True) if non_zero else []

    if sorted_planets:
        strongest = sorted_planets[:3] if len(sorted_planets) >= 3 else sorted_planets + [("None", 0)] * (3 - len(sorted_planets))
        weakest = sorted_planets[-3:] if len(sorted_planets) >= 3 else [("None", 0)] * 3
    else:
        strongest = [("None", 0)] * 3
        weakest = [("None", 0)] * 3

    # Overall vitality = average of percentages
    pct_values = [pct for pct in planet_scores.values() if pct > 0]
    overall_vitality = round(sum(pct_values) / len(pct_values), 1) if pct_values else 0

    # Status counts
    status_counts = {
        'EXALTED': sum(1 for s in planet_status.values() if s == 'EXALTED'),
        'NORMAL': sum(1 for s in planet_status.values() if s == 'NORMAL'),
        'AFFLICTED': sum(1 for s in planet_status.values() if s == 'AFFLICTED'),
        'WEAK': sum(1 for s in planet_status.values() if s == 'WEAK'),
        'DEPLETED': sum(1 for s in planet_status.values() if s == 'DEPLETED')
    }

    # Afflicted planets for remedies (include AFFLICTED, WEAK, DEPLETED)
    afflicted_planets = [p for p, s in planet_status.items() if s in ["AFFLICTED", "WEAK", "DEPLETED"] and planets_raw[p] > 0]

    # ------------------------------------------------------------------
    # The rest of the file (planetary_data, body_systems, etc.) is UNCHANGED
    # ------------------------------------------------------------------

    planetary_data = {
        'Sun': {
            'archetype': 'THE SOUL\'S RADIANCE ARCHETYPE',
            'description': 'The Sun represents the soul, vitality, and leadership. In Vedic astrology, it is the king of the planetary court, governing authority, fatherhood, and self‑expression. Its influence on physical health is profound, ruling the heart, spine, and overall vitality.',
            'positive': ['Warm-hearted', 'Confident', 'Authoritative', 'Vital', 'Generous'],
            'negative': ['Egoistic', 'Domineering', 'Arrogant', 'Overbearing', 'Self-centered'],
            'nakshatras': [
                {'name': 'Krittika', 'note': 'Sharpness, ambition'},
                {'name': 'Uttara Phalguni', 'note': 'Leadership, legacy'},
                {'name': 'Uttara Ashadha', 'note': 'Expansion, achievement'}
            ],
            'element': 'Fire',
            'temperament': 'Hot & Dry',
            'body_parts': [
                'Heart', 'Spine', 'Eyes', 'Head', 'General vitality', 'Bones',
                'Immune system', 'Circulation', 'Body temperature', 'Overall energy levels',
                'Right eye', 'Upper back', 'Aorta', 'Blood pressure', 'Metabolism'
            ],
            'diseases': [
                'Heart disease', 'Weak eyesight', 'Bone disorders', 'Headaches', 'Fever',
                'Low immunity', 'Chronic fatigue', 'Circulatory issues', 'Spinal problems', 'Anemia',
                'Migraines', 'Cataracts', 'Osteoporosis', 'Hypertension', 'Thyroid disorders'
            ],
            'remedies': {
                'gemstone': 'Ruby – Wear in gold ring on ring finger after consultation',
                'gemstone_benefits': 'Strengthens Sun energy, boosts vitality, enhances leadership qualities',
                'diet_favor': ['Whole grains', 'Leafy greens', 'Fresh fruits', 'Coconut water', 'Pomegranate', 'Wheat', 'Saffron', 'Dates', 'Almonds', 'Honey', 'Ghee'],
                'diet_avoid': ['Spicy foods', 'Red meat', 'Processed foods', 'Alcohol', 'Caffeine', 'Fried foods', 'Excess salt', 'Canned foods', 'Leftovers', 'Frozen meals'],
                'yoga': ['Surya Namaskar', 'Bhujangasana', 'Virabhadrasana', 'Tadasana', 'Ardhachandrasana'],
                'routine': 'Wake up before sunrise, practice grounding exercises, wear gold or orange on Sundays, offer water to rising sun',
                'meditation': '10 minutes daily focusing on solar plexus, visualize golden light radiating from heart',
                'color': 'Gold, Orange, Red',
                'aroma': 'Sandalwood, Frankincense, Cinnamon, Camphor, Saffron'
            }
        },
        'Moon': {
            'archetype': 'THE MIND\'S REFLECTOR ARCHETYPE',
            'description': 'The Moon governs the mind, emotions, and fluids. It reflects our subconscious patterns and intuitive nature. In the body, it rules the mind, breasts, blood, and lymphatic system.',
            'positive': ['Nurturing', 'Emotional', 'Intuitive', 'Adaptable', 'Caring'],
            'negative': ['Moody', 'Over-sensitive', 'Indecisive', 'Emotionally unstable', 'Clingy'],
            'nakshatras': [
                {'name': 'Rohini', 'note': 'Creativity, abundance'},
                {'name': 'Hasta', 'note': 'Skill, dexterity'},
                {'name': 'Shravana', 'note': 'Learning, listening'}
            ],
            'element': 'Water',
            'temperament': 'Cold & Moist',
            'body_parts': [
                'Mind', 'Breasts', 'Blood', 'Lymphatic system', 'Fluids', 'Digestion',
                'Emotional balance', 'Hormonal cycles', 'Memory', 'Intuition',
                'Cerebrospinal fluid', 'Plasma', 'Menstrual cycle', 'Saliva', 'Mucous membranes'
            ],
            'diseases': [
                'Mental illness', 'Anemia', 'Breast cancer', 'Water retention', 'Insomnia',
                'Digestive disorders', 'Hormonal imbalances', 'Mood disorders', 'Fluid imbalance', 'Memory issues',
                'Depression', 'Anxiety', 'PMS', 'Edema', 'Lymphatic congestion'
            ],
            'remedies': {
                'gemstone': 'Pearl – Wear in silver ring on little finger after consultation',
                'gemstone_benefits': 'Calms the mind, enhances emotional balance, improves intuition',
                'diet_favor': ['Rice', 'Dairy products', 'Cucumbers', 'Coconut water', 'Milk', 'Yogurt', 'Barley', 'Lettuce', 'Melons', 'Almonds', 'Fennel'],
                'diet_avoid': ['Spicy foods', 'Processed salt', 'Alcohol', 'Caffeine', 'Sour foods', 'Fermented foods', 'Frozen foods', 'Carbonated drinks', 'Artificial sweeteners', 'Excess sugar'],
                'yoga': ['Chandrasana', 'Shashankasana', 'Balasana', 'Ardha Chandrasana', 'Shavasana'],
                'routine': 'Practice moon salutations, wear white on Mondays, spend time near water, maintain regular sleep schedule',
                'meditation': '15 minutes focusing on emotional calm, visualize cooling silver light flowing through body',
                'color': 'White, Silver, Pearl',
                'aroma': 'Jasmine, Sandalwood, Camphor, Lotus, Rose'
            }
        },
        'Mars': {
            'archetype': 'THE COSMIC WARRIOR ARCHETYPE',
            'description': 'Mars is the cosmic warrior, representing energy, action, and courage. It governs muscles, marrow, blood, and injuries. A strong Mars gives drive and determination.',
            'positive': ['Courageous', 'Energetic', 'Assertive', 'Passionate', 'Protective'],
            'negative': ['Aggressive', 'Impulsive', 'Reckless', 'Violent', 'Argumentative'],
            'nakshatras': [
                {'name': 'Mrigashirsha', 'note': 'Seeking, curiosity'},
                {'name': 'Chitra', 'note': 'Vision, design'},
                {'name': 'Dhanishta', 'note': 'Fame, rhythm'}
            ],
            'element': 'Fire',
            'temperament': 'Hot & Dry',
            'body_parts': [
                'Muscles', 'Marrow', 'Injuries', 'Bile', 'Red blood cells', 'Bone marrow production',
                'Physical strength', 'Metabolism', 'Inflammatory response', 'Testosterone production',
                'Hemoglobin', 'Adrenal glands', 'Gallbladder', 'Bile ducts', 'Blood clotting factors'
            ],
            'diseases': [
                'Inflammations', 'Headaches', 'Accidents', 'Muscle strain', 'High blood pressure',
                'Blood disorders', 'Metabolic issues', 'Hormonal imbalances', 'Weakness', 'Fever',
                'Arthritis', 'Bursitis', 'Tendonitis', 'Gallstones', 'Acid reflux'
            ],
            'remedies': {
                'gemstone': 'Red Coral – Wear in gold ring on ring finger after consultation',
                'gemstone_benefits': 'Strengthens Mars energy, boosts vitality, protects from injuries',
                'diet_favor': ['Whole grains', 'Leafy greens', 'Fresh fruits', 'Coconut water', 'Pomegranate', 'Buckwheat', 'Spinach', 'Apples', 'Coriander', 'Aloe vera'],
                'diet_avoid': ['Spicy foods', 'Red meat', 'Alcohol', 'Caffeine', 'Fried foods', 'Sour citrus', 'Fermented foods', 'Garlic', 'Pickled foods', 'Excess protein'],
                'yoga': ['Bhujangasana', 'Virabhadrasana', 'Adho Mukha Svanasana', 'Simhasana', 'Mayurasana'],
                'routine': 'Practice grounding exercises, wear red on Tuesdays, avoid overexertion, channel energy through sports',
                'meditation': '10 minutes daily focusing on calm, centered energy, visualize red light cooling to pink',
                'color': 'Red, Coral, Orange',
                'aroma': 'Sandalwood, Patchouli, Vetiver, Cedar, Pine'
            }
        },
        'Mercury': {
            'archetype': 'THE DIVINE MESSENGER ARCHETYPE',
            'description': 'Mercury is the divine messenger, ruling communication, intellect, and logic. It governs the nervous system, skin, and speech. Balanced Mercury brings clarity and adaptability.',
            'positive': ['Intelligent', 'Communicative', 'Adaptable', 'Witty', 'Analytical'],
            'negative': ['Over-Analytical', 'Indecisive', 'Nervous', 'Deceitful', 'Superficial'],
            'nakshatras': [
                {'name': 'Ashlesha', 'note': 'Intensity, strategy'},
                {'name': 'Jyeshtha', 'note': 'Protection, seniority'},
                {'name': 'Revati', 'note': 'Completion, nurturing'}
            ],
            'element': 'Space',
            'temperament': 'Cold & Dry',
            'body_parts': [
                'Skin', 'Nervous system', 'Speech', 'Communication pathways', 'Cognitive function',
                'Coordination', 'Sensory organs', 'Reflexes', 'Neural plasticity', 'Intellect',
                'Cerebellum', 'Peripheral nerves', 'Vocal cords', 'Tongue', 'Cerebral cortex'
            ],
            'diseases': [
                'Nervous system disorders', 'Speech problems', 'Skin issues', 'Anxiety', 'Learning difficulties',
                'Cognitive decline', 'Neuropathy', 'Dermatitis', 'Eczema', 'Communication disorders',
                'Stuttering', 'Dyslexia', 'ADHD', 'Insomnia', 'Tinnitus'
            ],
            'remedies': {
                'gemstone': 'Emerald – Wear in gold ring on little finger after consultation',
                'gemstone_benefits': 'Enhances intellect, communication, and nervous system health',
                'diet_favor': ['Fresh fruits', 'Green vegetables', 'Nuts', 'Seeds', 'Whole grains', 'Herbal teas', 'Leafy greens', 'Lentils', 'Cucumber', 'Almonds'],
                'diet_avoid': ['Processed foods', 'Junk food', 'Excess sugar', 'Caffeine', 'Cold drinks', 'Ice cream', 'Heavy foods', 'Stale food', 'Leftovers', 'Fried snacks'],
                'yoga': ['Sarvangasana', 'Matsyasana', 'Vrikshasana', 'Halasana', 'Sirsasana'],
                'routine': 'Practice mindfulness, wear green on Wednesdays, engage in creative activities, read regularly',
                'meditation': '10 minutes daily focusing on clarity and calm communication, visualize green light at throat',
                'color': 'Green, Emerald, Light Blue',
                'aroma': 'Lavender, Peppermint, Rosemary, Lemon, Lemongrass'
            }
        },
        'Jupiter': {
            'archetype': 'THE GURU\'S WISDOM ARCHETYPE',
            'description': 'Jupiter is the guru\'s wisdom, representing expansion, knowledge, and abundance. It rules the liver, thighs, fat, and growth. A benefic Jupiter brings optimism and good fortune.',
            'positive': ['Wise', 'Optimistic', 'Generous', 'Philosophical', 'Expansive'],
            'negative': ['Dogmatic', 'Excessive', 'Overindulgent', 'Judgmental', 'Wasteful'],
            'nakshatras': [
                {'name': 'Punarvasu', 'note': 'Renewal, return'},
                {'name': 'Vishakha', 'note': 'Purpose, focus'},
                {'name': 'Purva Bhadrapada', 'note': 'Transformation'}
            ],
            'element': 'Water',
            'temperament': 'Cold & Moist',
            'body_parts': [
                'Liver', 'Thighs', 'Fat', 'Growth', 'Metabolism', 'Nutrient absorption',
                'Glycogen storage', 'Cholesterol regulation', 'Cellular regeneration', 'Expansion',
                'Pancreas', 'Gallbladder', 'Hepatic artery', 'Bile production', 'Insulin regulation'
            ],
            'diseases': [
                'Liver congestion', 'Blood sugar fluctuations', 'Weight gain', 'Jaundice', 'Metabolic syndrome',
                'Fatty liver', 'Diabetes', 'Obesity', 'Growth disorders', 'Nutritional deficiencies',
                'Hepatitis', 'Cirrhosis', 'Hypoglycemia', 'High cholesterol', 'Thyroid disorders'
            ],
            'remedies': {
                'gemstone': 'Yellow Sapphire – Wear in gold ring on index finger after consultation',
                'gemstone_benefits': 'Enhances wisdom, prosperity, and liver function',
                'diet_favor': ['Yellow foods', 'Ghee', 'Dairy', 'Whole grains', 'Lentils', 'Sweet fruits', 'Honey', 'Chickpeas', 'Turmeric', 'Mangoes', 'Almonds'],
                'diet_avoid': ['Excess salt', 'Spicy foods', 'Fried foods', 'Processed foods', 'Alcohol', 'Tobacco', 'Heavy meals', 'Sour fruits', 'Fermented foods', 'Canned vegetables'],
                'yoga': ['Padmasana', 'Vajrasana', 'Tadasana', 'Trikonasana', 'Gomukhasana'],
                'routine': 'Practice gratitude, wear yellow on Thursdays, study sacred texts, teach others',
                'meditation': '15 minutes focusing on wisdom and expansion, visualize golden yellow light at navel',
                'color': 'Yellow, Gold, Saffron',
                'aroma': 'Saffron, Sandalwood, Musk, Frankincense, Amber'
            }
        },
        'Venus': {
            'archetype': 'THE COSMIC LOVER ARCHETYPE',
            'description': 'Venus is the cosmic lover, governing love, beauty, and relationships. It rules the kidneys, reproductive system, and throat. Strong Venus brings harmony and creativity.',
            'positive': ['Loving', 'Artistic', 'Harmonious', 'Creative', 'Diplomatic'],
            'negative': ['Overindulgent', 'Lazy', 'Possessive', 'Vain', 'Promiscuous'],
            'nakshatras': [
                {'name': 'Bharani', 'note': 'Sustenance, bearing'},
                {'name': 'Purva Phalguni', 'note': 'Romance, enjoyment'},
                {'name': 'Purva Ashadha', 'note': 'Victory, invincibility'}
            ],
            'element': 'Water',
            'temperament': 'Cold & Moist',
            'body_parts': [
                'Kidneys', 'Reproductive system', 'Throat', 'Hormonal balance', 'Renal function',
                'Endocrine regulation', 'Fluid balance', 'Skin elasticity', 'Beauty', 'Sensuality',
                'Ovaries', 'Uterus', 'Prostate', 'Bladder', 'Parathyroid'
            ],
            'diseases': [
                'Reproductive imbalances', 'Skin problems', 'Kidney weakness', 'Diabetes', 'Hormonal disorders',
                'Thyroid issues', 'Infertility', 'Urinary tract infections', 'Sexual dysfunction', 'Adrenal fatigue',
                'PCOS', 'Endometriosis', 'Kidney stones', 'Cystitis', 'Impotence'
            ],
            'remedies': {
                'gemstone': 'Diamond or White Sapphire – Wear in gold or silver on ring finger after consultation',
                'gemstone_benefits': 'Enhances love, creativity, and reproductive health',
                'diet_favor': ['Fresh fruits', 'Berries', 'Dairy', 'Ghee', 'Almonds', 'Walnuts', 'Honey', 'Strawberries', 'Cucumber', 'Fennel', 'Rosewater'],
                'diet_avoid': ['Bitter foods', 'Sour foods', 'Processed sugar', 'Caffeine', 'Stale food', 'Fermented foods', 'Pungent spices', 'Excess salt', 'Canned foods', 'Vinegar'],
                'yoga': ['Ushtrasana', 'Gomukhasana', 'Baddha Konasana', 'Shalabhasana', 'Matsyasana'],
                'routine': 'Cultivate beauty in surroundings, wear white or pink on Fridays, practice self-love, creative expression',
                'meditation': '15 minutes focusing on love and harmony, visualize pink light at heart and throat',
                'color': 'White, Pink, Silver',
                'aroma': 'Rose, Jasmine, Ylang Ylang, Vanilla, Lily'
            }
        },
        'Saturn': {
            'archetype': 'THE COSMIC JUDGE ARCHETYPE',
            'description': 'Saturn is the cosmic judge, representing discipline, structure, and karma. It rules bones, joints, teeth, and chronic conditions. A strong Saturn gives endurance and responsibility.',
            'positive': ['Disciplined', 'Responsible', 'Patient', 'Persistent', 'Wise'],
            'negative': ['Pessimistic', 'Rigid', 'Depressed', 'Withdrawn', 'Fearful'],
            'nakshatras': [
                {'name': 'Pushya', 'note': 'Nourishment, stability'},
                {'name': 'Anuradha', 'note': 'Devotion, strategy'},
                {'name': 'Uttara Bhadrapada', 'note': 'Spiritual anchor'}
            ],
            'element': 'Earth',
            'temperament': 'Cold & Dry',
            'body_parts': [
                'Bones', 'Joints', 'Teeth', 'Chronic conditions', 'Skeletal structure', 'Connective tissues',
                'Aging process', 'Cellular regeneration', 'Mineral absorption', 'Durability',
                'Knees', 'Spinal column', 'Ligaments', 'Tendons', 'Cartilage'
            ],
            'diseases': [
                'Arthritis', 'Osteoporosis', 'Chronic pain', 'Tooth decay', 'Depression',
                'Joint disorders', 'Bone density loss', 'Dental issues', 'Autoimmune conditions', 'Degenerative diseases',
                'Rheumatism', 'Scoliosis', 'Periodontitis', 'Fibromyalgia', 'Chronic fatigue syndrome'
            ],
            'remedies': {
                'gemstone': 'Blue Sapphire – Wear in silver ring on middle finger after consultation',
                'gemstone_benefits': 'Strengthens Saturn energy, brings discipline, protects from chronic issues',
                'diet_favor': ['Black gram', 'Sesame seeds', 'Iron-rich foods', 'Leafy greens', 'Warm cooked meals', 'Root vegetables', 'Lentils', 'Dates', 'Almonds', 'Barley'],
                'diet_avoid': ['Processed foods', 'Canned foods', 'Excess salt', 'Cold raw foods', 'Heavy oily foods', 'Frozen meals', 'Artificial additives', 'Excess sweets', 'Leftovers', 'Carbonated drinks'],
                'yoga': ['Tadasana', 'Vajrasana', 'Paschimottanasana', 'Shavasana', 'Dhanurasana'],
                'routine': 'Practice consistency, wear black or dark blue on Saturdays, avoid procrastination, serve the elderly',
                'meditation': '15 minutes daily focusing on patience and grounding, visualize deep blue light at root',
                'color': 'Blue, Black, Dark Purple',
                'aroma': 'Myrrh, Frankincense, Cedarwood, Patchouli, Vetiver'
            }
        },
        'Rahu': {
            'archetype': 'THE SHADOW SEEKER ARCHETYPE',
            'description': 'Rahu is the shadow seeker, representing obsession, illusion, and worldly desires. It governs toxins, mysterious illnesses, stress, and sudden ailments.',
            'positive': ['Ambitious', 'Intense', 'Innovative', 'Perceptive', 'Strategic'],
            'negative': ['Obsessive', 'Confused', 'Unconventional', 'Manipulative', 'Restless'],
            'nakshatras': [
                {'name': 'Ardra', 'note': 'Emotional depth, storm'},
                {'name': 'Swati', 'note': 'Independence, movement'},
                {'name': 'Shatabhisha', 'note': 'Healing, mystery'}
            ],
            'element': 'Air',
            'temperament': 'Variable',
            'body_parts': [
                'Toxins', 'Mysterious illnesses', 'Stress', 'Sudden ailments', 'Autoimmune responses',
                'Psychosomatic conditions', 'Environmental sensitivities', 'Addiction', 'Unexplained symptoms', 'Karmic imbalances',
                'Lymph nodes', 'Interstitial fluid', 'Cellular waste', 'Detoxification pathways', 'Nerve endings'
            ],
            'diseases': [
                'Mysterious illnesses', 'Toxicity', 'Autoimmune disorders', 'Addiction', 'Stress-related disorders',
                'Chronic fatigue', 'Fibromyalgia', 'Lyme disease', 'Chemical sensitivities', 'Unexplained conditions',
                'Lupus', 'MS', 'Chronic infections', 'Environmental allergies', 'Leaky gut syndrome'
            ],
            'remedies': {
                'gemstone': 'Gomedh (Hessonite) – Wear in silver or gold on middle finger after consultation',
                'gemstone_benefits': 'Protects from negative energies, clears confusion, grounds ambition',
                'diet_favor': ['Mixed grains', 'Millet', 'Coconut', 'Dates', 'Warm spiced foods', 'Herbal teas', 'Ginger', 'Moong dal', 'Bottle gourd', 'Pomegranate'],
                'diet_avoid': ['Processed foods', 'Chemical-laden foods', 'Excess meat', 'Alcohol', 'Stale food', 'Leftovers', 'Artificial colors', 'Frozen meals', 'Canned vegetables', 'Refined sugar'],
                'yoga': ['Shavasana', 'Yoga Nidra', 'Nadi Shodhana', 'Bhramari', 'Dhyana'],
                'routine': 'Avoid overstimulation, limit screen time, spend time in nature, practice grounding',
                'meditation': '20 minutes focusing on grounding and clarity, visualize smoky gray light dissolving confusion',
                'color': 'Gray, Smoky, Mixed colors',
                'aroma': 'Nag Champa, Frankincense, Myrrh, Sage, Palo Santo'
            }
        },
        'Ketu': {
            'archetype': 'THE SPIRITUAL LIBERATOR ARCHETYPE',
            'description': 'Ketu is the spiritual liberator, representing detachment, spirituality, and past karma. It rules the digestive system, subtle body, and healing crises.',
            'positive': ['Spiritual', 'Insightful', 'Detached', 'Mystical', 'Healing'],
            'negative': ['Confused', 'Detached', 'Unpredictable', 'Reclusive', 'Unsettled'],
            'nakshatras': [
                {'name': 'Ashwini', 'note': 'Speed, healing'},
                {'name': 'Magha', 'note': 'Royalty, authority'},
                {'name': 'Mula', 'note': 'Root, foundation'}
            ],
            'element': 'Fire',
            'temperament': 'Hot & Dry',
            'body_parts': [
                'Digestive system', 'Subtle body', 'Healing crises', 'Gut microbiome', 'Nutrient assimilation',
                'Digestive enzymes', 'Intestinal flora', 'Spiritual wellness', 'Detoxification', 'Regeneration',
                'Small intestine', 'Large intestine', 'Stomach lining', 'Digestive acids', 'Peristalsis'
            ],
            'diseases': [
                'Digestive disorders', 'Spiritual crises', 'Healing challenges', 'Confusion', 'IBS',
                'Leaky gut', 'Malabsorption', 'Chronic digestive issues', 'Spiritual disconnection', 'Healing stagnation',
                'Crohn\'s disease', 'Colitis', 'Celiac disease', 'Food sensitivities', 'Indigestion'
            ],
            'remedies': {
                'gemstone': 'Cat\'s Eye (Lehsunia) – Wear in silver or gold on middle finger after consultation',
                'gemstone_benefits': 'Enhances spiritual growth, protects from negativity, aids digestion',
                'diet_favor': ['Light foods', 'Easily digestible foods', 'Fresh fruits', 'Vegetables', 'Warm soups', 'Khichdi', 'Ginger', 'Rice', 'Moong dal', 'Papaya', 'Coconut water'],
                'diet_avoid': ['Heavy foods', 'Oily foods', 'Processed foods', 'Packaged foods', 'Cold foods', 'Refrigerated foods', 'Leftovers', 'Fried foods', 'Excess meat', 'Frozen meals'],
                'yoga': ['Padmasana', 'Siddhasana', 'Pranayama', 'Shavasana', 'Meditation'],
                'routine': 'Practice silence, meditate regularly, spend time in spiritual study, serve others selflessly',
                'meditation': '20 minutes focusing on spiritual connection, visualize multi-colored light at third eye',
                'color': 'Mixed, Tie-dye, Brown',
                'aroma': 'Sandalwood, Lotus, Frankincense, Sage, Copal'
            }
        }
    }

    # Physical health mapping - Body systems
    body_systems = [
        {"system": "CARDIOVASCULAR", "planets": ["Sun", "Moon"], "score": round((planet_scores["Sun"] + planet_scores["Moon"])/2, 1)},
        {"system": "RESPIRATORY", "planets": ["Mercury", "Venus"], "score": round((planet_scores["Mercury"] + planet_scores["Venus"])/2, 1)},
        {"system": "DIGESTIVE", "planets": ["Jupiter", "Ketu", "Mars"], "score": round((planet_scores["Jupiter"] + planet_scores["Ketu"] + planet_scores["Mars"])/3, 1)},
        {"system": "NERVOUS", "planets": ["Mercury", "Moon"], "score": round((planet_scores["Mercury"] + planet_scores["Moon"])/2, 1)},
        {"system": "MUSCULOSKELETAL", "planets": ["Mars", "Saturn"], "score": round((planet_scores["Mars"] + planet_scores["Saturn"])/2, 1)},
        {"system": "REPRODUCTIVE", "planets": ["Venus", "Jupiter"], "score": round((planet_scores["Venus"] + planet_scores["Jupiter"])/2, 1)},
        {"system": "URINARY", "planets": ["Venus", "Saturn"], "score": round((planet_scores["Venus"] + planet_scores["Saturn"])/2, 1)},
        {"system": "ENDOCRINE", "planets": ["Moon", "Jupiter"], "score": round((planet_scores["Moon"] + planet_scores["Jupiter"])/2, 1)},
        {"system": "IMMUNE", "planets": ["Moon", "Ketu"], "score": round((planet_scores["Moon"] + planet_scores["Ketu"])/2, 1)},
        {"system": "SKELETAL", "planets": ["Sun", "Saturn"], "score": round((planet_scores["Sun"] + planet_scores["Saturn"])/2, 1)},
        {"system": "LYMPHATIC", "planets": ["Moon", "Rahu"], "score": round((planet_scores["Moon"] + planet_scores["Rahu"])/2, 1)}
    ]

    # Strength areas and vulnerability areas
    strength_areas = [s["system"] for s in body_systems if s["score"] >= 70]
    vulnerability_areas = [s["system"] for s in body_systems if s["score"] < 50]

    # Disease predispositions
    high_priority = []
    moderate_priority = []
    for planet in afflicted_planets[:3]:
        if planet in planetary_data:
            high_priority.append({
                "planet": planet,
                "risk_areas": ", ".join(planetary_data[planet]['body_parts'][:5]),
                "preventive_actions": [
                    f"Practice {planet} remedies",
                    "Regular check-ups with specialist",
                    "Follow dietary guidelines"
                ]
            })

    # Karmic doshas
    dosha_analysis = []
    for planet in afflicted_planets[:2]:
        if planet in planetary_data:
            dosha_analysis.append({
                "dosha_type": "AFFLICTED",
                "affected_planets": [planet],
                "karmic_implication": f"Challenges with {planetary_data[planet]['negative'][0].lower()} - requires conscious growth"
            })

    # Karmic life lessons
    karmic_lessons = []
    for planet in afflicted_planets[:3]:
        if planet in planetary_data:
            karmic_lessons.append({
                "lesson": f"Learn to balance {planet} energy: {planetary_data[planet]['negative'][0]}",
                "planet": planet
            })

    # Remedies for afflicted planets
    remedies = []
    for planet in afflicted_planets:
        if planet in planetary_data:
            data = planetary_data[planet]
            remedies.append({
                "planet": planet,
                "status": planet_status[planet],
                "sound_therapy": {
                    "frequency_sound": f"/static/sounds/planets/{planet.lower()}.mp3",
                    "beej_mantra": f"Om {planet[:3].upper()}",
                    "planetary_mantra": f"Om {planet}aya Namah"
                },
                "gemstone_therapy": {
                    "gemstone": data['remedies']['gemstone'].split(' – ')[0],
                    "usage": data['remedies']['gemstone'].split(' – ')[1] if ' – ' in data['remedies']['gemstone'] else "Wear after consultation"
                },
                "dietary": {
                    "foods_to_favor": data['remedies']['diet_favor'][:5],
                    "foods_to_avoid": data['remedies']['diet_avoid'][:5]
                },
                "lifestyle": {
                    "yoga_asanas": ", ".join(data['remedies']['yoga'][:3]),
                    "daily_routine": data['remedies']['routine'][:100] + "..."
                },
                "color_aroma": {
                    "color": data['remedies']['color'],
                    "essential_oil": data['remedies']['aroma'].split(', ')[0]
                }
            })

    # 3-month balancing plan
    balancing_plan = {
        "month1": {
            "goal": "Foundation – Stabilizing Core Planets",
            "focus_planets": afflicted_planets[:2] if len(afflicted_planets) >= 2 else afflicted_planets,
            "daily_protocol": {
                "morning": f"Frequency Sounds for {', '.join(afflicted_planets[:2]) if len(afflicted_planets) >= 2 else 'afflicted planets'} – 20 minutes",
                "midday": "Beej Mantra chanting – 108 repetitions each",
                "evening": "Wear recommended gemstones. Follow dietary guidelines strictly"
            }
        },
        "month2": {
            "goal": "Deepening – Strengthening Secondary Planets",
            "focus_planets": afflicted_planets[2:4] if len(afflicted_planets) > 2 else afflicted_planets,
            "daily_protocol": {
                "morning": "Continue Month 1 frequencies",
                "midday": f"Planetary Mantras for {afflicted_planets[2] if len(afflicted_planets) >= 3 else 'secondary planets'} – 108x each",
                "lifestyle": "Incorporate recommended yoga asanas. Color therapy: wear focus planet's color"
            }
        },
        "month3": {
            "goal": "Integration – Holistic Balance",
            "focus": "All planets, with emphasis on weakest",
            "daily_protocol": {
                "morning": "Continue all frequencies",
                "ongoing": "All previous remedies integrated. Monthly check‑in with yourself"
            }
        }
    }

    # Conclusion
    conclusion = {
        "strongest_planets": [
            {"planet": strongest[0][0], "body_areas": ", ".join(planetary_data[strongest[0][0]]['body_parts'][:3]) if strongest[0][0] in planetary_data else ""},
            {"planet": strongest[1][0], "body_areas": ", ".join(planetary_data[strongest[1][0]]['body_parts'][:3]) if strongest[1][0] in planetary_data else ""},
            {"planet": strongest[2][0], "body_areas": ", ".join(planetary_data[strongest[2][0]]['body_parts'][:3]) if strongest[2][0] in planetary_data else ""}
        ],
        "weakest_planets": [
            {"planet": weakest[0][0], "body_areas": ", ".join(planetary_data[weakest[0][0]]['body_parts'][:2]) if weakest[0][0] in planetary_data else "", "key_practice": f"Practice for {weakest[0][0]}" if weakest[0][0] != "None" else ""},
            {"planet": weakest[1][0], "body_areas": ", ".join(planetary_data[weakest[1][0]]['body_parts'][:2]) if weakest[1][0] in planetary_data else "", "key_practice": f"Practice for {weakest[1][0]}" if weakest[1][0] != "None" else ""},
            {"planet": weakest[2][0], "body_areas": ", ".join(planetary_data[weakest[2][0]]['body_parts'][:2]) if weakest[2][0] in planetary_data else "", "key_practice": f"Practice for {weakest[2][0]}" if weakest[2][0] != "None" else ""}
        ],
        "karmic_focus": f"Learn to balance {weakest[0][0]} energy: {planetary_data[weakest[0][0]]['negative'][0] if weakest and weakest[0][0] in planetary_data else ''}",
        "invitation": "Your body is not just flesh and bone – it is frequency made manifest. The imbalances revealed in this report are not punishments; they are invitations. Invitations to listen deeper, to heal older, to become more fully yourself.",
        "quote": "\"The stars write the script. Your voice speaks the lines. Nakshatra Mitra helps you perform your destiny in perfect health.\""
    }

    # Complete health mapping for appendix
    complete_health_mapping = []
    for planet in planets_raw.keys():
        if planet in planetary_data:
            complete_health_mapping.append({
                "planet": planet,
                "body_parts": ", ".join(planetary_data[planet]['body_parts'][:8]) + "...",
                "diseases": ", ".join(planetary_data[planet]['diseases'][:5]) + "..."
            })

    # Glossary
    glossary = [
        {"term": "EXALTED", "definition": "Peak planetary energy – exceptional vitality (score ≥ 85%)"},
        {"term": "NORMAL", "definition": "Balanced planetary energy – healthy systems (score 70-84%)"},
        {"term": "AFFLICTED", "definition": "Diminished planetary energy – health vulnerabilities (score 50-69%)"},
        {"term": "WEAK", "definition": "Low planetary energy – needs attention (score 1-49%)"},
        {"term": "DEPLETED", "definition": "Severely weak – critical attention needed (score 0%)"},
        {"term": "KARMIC DOSHA", "definition": "Planetary imbalance with karmic roots affecting health"},
        {"term": "PLANETARY MANTRA", "definition": "Sacred sound vibration for a specific planet"},
        {"term": "BIJA MANTRA", "definition": "Seed mantra – core sound of a planet's energy"},
        {"term": "GEMSTONE THERAPY", "definition": "Wearing specific gems to strengthen planetary energies"}
    ]

    calculation_method = (
        "1. Your voice is analyzed for frequency hits per planet.\n"
        "2. The planet with the highest hit count becomes the 100% reference.\n"
        "3. All other planets' scores are percentages of that maximum.\n"
        "4. Status thresholds:\n"
        "   • EXALTED: 85% and above – Peak vitality, superpowers active\n"
        "   • NORMAL: 70% – 84% – Balanced, healthy systems\n"
        "   • AFFLICTED: 50% – 69% – Diminished energy, needs attention\n"
        "   • WEAK: 1% – 49% – Low energy, requires activation\n"
        "   • DEPLETED: 0% – Critical, immediate attention needed\n"
        "5. Overall Vitality Score = Average of all planet percentages"
    )

    # ---------- Final report dictionary ----------
    return {
        "report_title": "ASTRO PLANETARY FREQUENCY ANALYSIS",
        "subtitle": "Your Complete Physical & Karmic Blueprint – 9 Planets",
        "cover": client_info,
        "introduction": {
            "planet_health_examples": [
                {"planet": "SUN", "body_areas": "Bones, heart, eyes, vitality, head, spine, immune system, circulation, body temperature, energy levels"},
                {"planet": "MOON", "body_areas": "Mind, blood, breasts, fluids, lymphatic system, digestion, hormonal cycles, memory, intuition, emotional balance"},
                {"planet": "MARS", "body_areas": "Muscles, marrow, blood, injuries, bile, red blood cells, metabolism, inflammatory response, physical strength, testosterone"},
                {"planet": "MERCURY", "body_areas": "Skin, nervous system, speech, cognitive function, coordination, sensory organs, reflexes, neural plasticity, intellect"},
                {"planet": "JUPITER", "body_areas": "Liver, thighs, fat, growth, metabolism, nutrient absorption, glycogen storage, cholesterol, cellular regeneration"},
                {"planet": "VENUS", "body_areas": "Reproductive system, kidneys, throat, hormonal balance, renal function, endocrine regulation, fluid balance, skin elasticity"},
                {"planet": "SATURN", "body_areas": "Bones, joints, teeth, chronic conditions, skeletal structure, connective tissues, aging, mineral absorption"},
                {"planet": "RAHU", "body_areas": "Mysterious illnesses, toxins, sudden ailments, autoimmune responses, stress disorders, psychosomatic conditions"},
                {"planet": "KETU", "body_areas": "Digestive system, subtle body, healing crises, gut microbiome, nutrient assimilation, digestive enzymes, spiritual wellness"}
            ]
        },
        "voice_reveals": {
            "planet_frequencies": [
                {"planet": "Sun", "base_frequency": "–", "ruled_body_areas": "Heart, spine, eyes, head, vitality, bones, immune system"},
                {"planet": "Moon", "base_frequency": "–", "ruled_body_areas": "Mind, breasts, blood, fluids, lymphatic system, digestion"},
                {"planet": "Mars", "base_frequency": "–", "ruled_body_areas": "Muscles, marrow, injuries, bile, red blood cells, metabolism"},
                {"planet": "Mercury", "base_frequency": "–", "ruled_body_areas": "Skin, nervous system, speech, cognitive function, coordination"},
                {"planet": "Jupiter", "base_frequency": "–", "ruled_body_areas": "Liver, thighs, fat, growth, metabolism, nutrient absorption"},
                {"planet": "Venus", "base_frequency": "–", "ruled_body_areas": "Reproductive system, kidneys, throat, hormonal balance"},
                {"planet": "Saturn", "base_frequency": "–", "ruled_body_areas": "Bones, joints, teeth, chronic conditions, skeletal structure"},
                {"planet": "Rahu", "base_frequency": "–", "ruled_body_areas": "Toxins, mysterious illnesses, stress, sudden ailments"},
                {"planet": "Ketu", "base_frequency": "–", "ruled_body_areas": "Digestive system, subtle body, healing crises, gut microbiome"}
            ],
            "frequency_states": [
                {"status": "EXALTED", "condition": "≥ 85%", "meaning": "Peak planetary energy – exceptional vitality"},
                {"status": "NORMAL", "condition": "70-84%", "meaning": "Balanced, healthy systems"},
                {"status": "AFFLICTED", "condition": "50-69%", "meaning": "Diminished – potential vulnerabilities"},
                {"status": "WEAK", "condition": "1-49%", "meaning": "Low energy – needs activation"},
                {"status": "DEPLETED", "condition": "0%", "meaning": "Severely weak – critical attention needed"}
            ],
            "avg_hits_calculation": "Scores are normalized to 0-100% based on the strongest planet's hit count."
        },
        "executive_summary": {
            "overall_score": overall_vitality,
            "planetary_health_summary": {
                "exalted": status_counts['EXALTED'],
                "normal": status_counts['NORMAL'],
                "afflicted": status_counts['AFFLICTED'],
                "weak": status_counts['WEAK'],
                "depleted": status_counts['DEPLETED']
            },
            "strongest_planets": [
                {"planet": strongest[0][0], "score": strongest[0][1], "body_areas": ", ".join(planetary_data[strongest[0][0]]['body_parts'][:2]) if strongest[0][0] in planetary_data else ""},
                {"planet": strongest[1][0], "score": strongest[1][1], "body_areas": ", ".join(planetary_data[strongest[1][0]]['body_parts'][:2]) if strongest[1][0] in planetary_data else ""},
                {"planet": strongest[2][0], "score": strongest[2][1], "body_areas": ", ".join(planetary_data[strongest[2][0]]['body_parts'][:2]) if strongest[2][0] in planetary_data else ""}
            ],
            "most_afflicted_planets": [
                {"planet": weakest[0][0], "score": weakest[0][1], "body_areas": ", ".join(planetary_data[weakest[0][0]]['body_parts'][:2]) if weakest[0][0] in planetary_data else "", "key_risk": planetary_data[weakest[0][0]]['diseases'][0] if weakest[0][0] in planetary_data else ""},
                {"planet": weakest[1][0], "score": weakest[1][1], "body_areas": ", ".join(planetary_data[weakest[1][0]]['body_parts'][:2]) if weakest[1][0] in planetary_data else "", "key_risk": planetary_data[weakest[1][0]]['diseases'][0] if weakest[1][0] in planetary_data else ""},
                {"planet": weakest[2][0], "score": weakest[2][1], "body_areas": ", ".join(planetary_data[weakest[2][0]]['body_parts'][:2]) if weakest[2][0] in planetary_data else "", "key_risk": planetary_data[weakest[2][0]]['diseases'][0] if weakest[2][0] in planetary_data else ""}
            ]
        },
        "profile_at_a_glance": [
            {
                "planet": planet,
                "frequency_range": "–",
                "status": planet_status[planet],
                "score": planet_scores[planet],
                "key_body_areas": ", ".join(planetary_data[planet]['body_parts'][:7]) if planet in planetary_data else ""
            } for planet in planets_raw.keys()
        ],
        "detailed_planets": [
            {
                "planet": planet,
                "status": planet_status[planet],
                "score": planet_scores[planet],
                "archetype": planetary_data[planet]['archetype'] if planet in planetary_data else "",
                "description": planetary_data[planet]['description'] if planet in planetary_data else "",
                "positive_traits": planetary_data[planet]['positive'] if planet in planetary_data else [],
                "negative_traits": planetary_data[planet]['negative'] if planet in planetary_data else [],
                "ruled_nakshatras": planetary_data[planet]['nakshatras'] if planet in planetary_data else [],
                "element": planetary_data[planet]['element'] if planet in planetary_data else "",
                "temperament": planetary_data[planet]['temperament'] if planet in planetary_data else "",
                "body_parts_governed": planetary_data[planet]['body_parts'] if planet in planetary_data else [],
                "diseases_weak": planetary_data[planet]['diseases'] if planet in planetary_data else [],
                "interpretation": f"Your {planet} is {planet_status[planet]}. You have {planet_status[planet].lower()} health in the areas governed by {planet}. Your {planetary_data[planet]['positive'][0] if planet in planetary_data and planet_status[planet] in ['EXALTED', 'NORMAL'] else (planetary_data[planet]['negative'][0] if planet in planetary_data else '')} are {'accessible and supportive' if planet_status[planet] in ['EXALTED', 'NORMAL'] else 'areas needing attention'}.",
                "preventive_recommendations": [
                    f"Practice for {planet}",
                    f"Eat {', '.join(planetary_data[planet]['remedies']['diet_favor'][:3]) if planet in planetary_data else ''}",
                    f"Wear {planetary_data[planet]['remedies']['gemstone'].split(' – ')[0] if planet in planetary_data else ''}"
                ]
            } for planet in planets_raw.keys()
        ],
        "strength_summary": {
            "energy_distribution": [{"planet": p, "score": s} for p, s in planet_scores.items()],
            "strongest_planets": [
                {"planet": strongest[0][0], "score": strongest[0][1], "key_strength": planetary_data[strongest[0][0]]['positive'][0] if strongest[0][0] in planetary_data else ""},
                {"planet": strongest[1][0], "score": strongest[1][1], "key_strength": planetary_data[strongest[1][0]]['positive'][1] if strongest[1][0] in planetary_data else ""},
                {"planet": strongest[2][0], "score": strongest[2][1], "key_strength": planetary_data[strongest[2][0]]['positive'][2] if strongest[2][0] in planetary_data else ""}
            ],
            "weakest_planets": [
                {"planet": weakest[0][0], "score": weakest[0][1], "key_vulnerability": planetary_data[weakest[0][0]]['negative'][0] if weakest[0][0] in planetary_data else ""},
                {"planet": weakest[1][0], "score": weakest[1][1], "key_vulnerability": planetary_data[weakest[1][0]]['negative'][1] if weakest[1][0] in planetary_data else ""},
                {"planet": weakest[2][0], "score": weakest[2][1], "key_vulnerability": planetary_data[weakest[2][0]]['negative'][2] if weakest[2][0] in planetary_data else ""}
            ]
        },
        "health_mapping": {
            "body_systems": body_systems,
            "body_blueprint": {
                "strength_areas": strength_areas,
                "vulnerability_areas": vulnerability_areas
            }
        },
        "disease_predispositions": {
            "high_priority": high_priority,
            "moderate_priority": moderate_priority,
            "recommended_checkups": [
                {"checkup": "Complete Blood Count", "frequency": "Every 6 months"},
                {"checkup": "Lipid Profile", "frequency": "Annual"},
                {"checkup": "Liver Function Test", "frequency": "Annual"},
                {"checkup": "Bone Density Scan", "frequency": "Every 2 years (if over 50)"}
            ]
        },
        "karmic_patterns": {
            "dosha_analysis": dosha_analysis,
            "karmic_life_lessons": karmic_lessons
        },
        "remedies": remedies,
        "balancing_plan": balancing_plan,
        "conclusion": conclusion,
        "appendix": {
            "complete_health_mapping": complete_health_mapping,
            "glossary": glossary,
            "calculation_method": calculation_method
        }
    }