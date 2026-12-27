# backend/report_generator/full_nakshatra.py
# FULL NAKSHATRA FREQUENCY ANALYSIS – Complete template implementation

from .data_loader import (
    load_nakshatra_map, load_nakshatra_traits, load_note_emotions,
    bar_from_score, get_status_and_score, DEFAULT_CHAKRA, DEFAULT_ELEMENT
)
from collections import defaultdict
from datetime import datetime

# Calibration: top score ~92.6% instead of 100%
DENOMINATOR_FACTOR = 1.08

def full_nakshatra(hit_counts_octave4, client_info=None):
    """
    Generates detailed nakshatra report following COMPLETE LOCKED TEMPLATE.
    Returns a dictionary with all sections needed for the multi‑page frontend.
    """
    naks_map = load_nakshatra_map()
    traits = load_nakshatra_traits()
    note_emotions = load_note_emotions()

    if client_info is None:
        client_info = {
            "client_name": "Client Name",
            "age_gender": "Age / Gender",
            "scan_date": datetime.now().strftime("%Y-%m-%d %H:%M"),
            "report_id": f"NS{datetime.now().strftime('%y%m%d%H%M%S')}RAND"
        }

    # ---------- Static data from template ----------
    nakshatras_order = [
        "Ashwini", "Bharani", "Krittika", "Rohini", "Mrigashirsha", "Ardra",
        "Punarvasu", "Pushya", "Ashlesha", "Magha", "Purva Phalguni", "Uttara Phalguni",
        "Hasta", "Chitra", "Swati", "Vishakha", "Anuradha", "Jyeshtha",
        "Mula", "Purva Ashadha", "Uttara Ashadha", "Shravana", "Dhanishta",
        "Shatabhisha", "Purva Bhadrapada", "Uttara Bhadrapada", "Revati"
    ]

    # Archetypes
    archetypes = {
        "Ashwini": "The Pioneer", "Bharani": "The Sustainer", "Krittika": "The Burning Ambition",
        "Rohini": "The Creative Magnate", "Mrigashirsha": "The Seeker", "Ardra": "The Emotional Transformer",
        "Punarvasu": "The Renewer", "Pushya": "The Nurturer", "Ashlesha": "The Strategist",
        "Magha": "The Royal Authority", "Purva Phalguni": "The Romantic", "Uttara Phalguni": "The Leader",
        "Hasta": "The Artisan", "Chitra": "The Visionary", "Swati": "The Independent",
        "Vishakha": "The Purposeful", "Anuradha": "The Devoted", "Jyeshtha": "The Senior",
        "Mula": "The Root", "Purva Ashadha": "The Victor", "Uttara Ashadha": "The Achiever",
        "Shravana": "The Listener", "Dhanishta": "The Famous", "Shatabhisha": "The Healer",
        "Purva Bhadrapada": "The Transformer", "Uttara Bhadrapada": "The Anchor", "Revati": "The Completer"
    }

    # Descriptions
    descriptions = {
        "Ashwini": "Ashwini is the first nakshatra, ruled by the Ashwini Kumaras, the divine physicians. It represents swiftness, healing, and new beginnings. Those born under Ashwini are natural pioneers, always ready to explore new territories and initiate fresh starts.",
        "Bharani": "Bharani is ruled by Yama, the god of death and transformation. It symbolizes the cycle of life, death, and rebirth. This nakshatra grants the strength to endure, transform, and carry heavy responsibilities with grace.",
        "Krittika": "Krittika is ruled by Agni, the fire god. It represents sharpness, purification, and the cutting edge of ambition. This nakshatra burns away what is no longer needed, leaving only what is essential and true.",
        "Rohini": "Rohini is ruled by Prajapati (Brahma) and is the star of creation, fertility, and material abundance. It bestows creativity, sensuality, and the ability to manifest dreams into physical reality.",
        "Mrigashirsha": "Mrigashirsha is ruled by Soma, the moon god, and represents searching, curiosity, and gentle exploration. Like a deer in the forest, those influenced by this nakshatra are constantly seeking new experiences and knowledge.",
        "Ardra": "Ardra is ruled by Rudra, the storm god, and brings emotional intensity, transformation, and tears. This nakshatra cleanses through emotional release, making way for profound renewal.",
        "Punarvasu": "Punarvasu is ruled by Aditi, the mother goddess, and represents renewal, return, and expansiveness. It brings the energy of coming home to oneself and starting again with wisdom.",
        "Pushya": "Pushya is the most auspicious nakshatra, ruled by Brihaspati (Jupiter). It symbolizes nourishment, strength, and spiritual growth. This is the star of blessing, protection, and sacred nourishment.",
        "Ashlesha": "Ashlesha is ruled by the Nagas (serpents) and represents cunning, intensity, and healing through transformation. It holds the power to shed old skin and emerge renewed.",
        "Magha": "Magha is ruled by the Pitris (ancestors) and represents royalty, authority, and ancestral legacy. It carries the weight of lineage and the responsibility of those who came before.",
        "Purva Phalguni": "Purva Phalguni is ruled by Bhaga, the god of enjoyment, and symbolizes romance, pleasure, and creativity. It governs the pleasures of life, creative expression, and joyful celebration.",
        "Uttara Phalguni": "Uttara Phalguni is ruled by Aryaman, the god of contracts, and represents marriage, partnerships, and lasting bonds. It brings the energy of commitment, loyalty, and shared prosperity.",
        "Hasta": "Hasta is ruled by Savitar, the sun god, and represents skill, dexterity, and craftsmanship. It blesses the hands with the ability to create, heal, and manifest.",
        "Chitra": "Chitra is ruled by Vishvakarma, the divine architect, and represents creativity, design, and materialization. It holds the blueprint of how to bring beauty and structure into the world.",
        "Swati": "Swati is ruled by Vayu, the wind god, and represents independence, movement, and flexibility. Like the wind, it cannot be confined and moves freely through all boundaries.",
        "Vishakha": "Vishakha is ruled by Indra and Agni, and represents purpose, focus, and achievement through effort. It is the star of determined action and goal-oriented striving.",
        "Anuradha": "Anuradha is ruled by Mitra, the god of friendship, and represents devotion, loyalty, and partnership. It governs the ability to form deep, meaningful connections and work in harmony with others.",
        "Jyeshtha": "Jyeshtha is ruled by Indra, and represents seniority, protection, and responsibility. It carries the energy of leadership, guardianship, and the weight of being the eldest.",
        "Mula": "Mula is ruled by Nirriti, the goddess of destruction, and represents roots, foundations, and deep transformation. It goes to the very root of any matter, unearthing what is hidden.",
        "Purva Ashadha": "Purva Ashadha is ruled by Apas (water gods) and represents victory, invincibility, and purification. It carries the energy of triumph and the power to overcome any obstacle.",
        "Uttara Ashadha": "Uttara Ashadha is ruled by the Vishvadevas and represents expansion, achievement, and universal reach. It brings lasting success that benefits the many, not just the few.",
        "Shravana": "Shravana is ruled by Vishnu and represents listening, learning, and accumulation of knowledge. It is the star of deep listening, both to others and to the divine within.",
        "Dhanishta": "Dhanishta is ruled by the Vasus (deities of abundance) and represents fame, rhythm, and prosperity. It brings recognition, wealth, and the rhythm of success.",
        "Shatabhisha": "Shatabhisha is ruled by Varuna, the god of cosmic waters, and represents healing, mystery, and hidden knowledge. It holds the keys to the unseen realms and the power of healing.",
        "Purva Bhadrapada": "Purva Bhadrapada is ruled by Aja Ekapada and represents transformation, asceticism, and spiritual fire. It burns through illusion, revealing the truth beneath.",
        "Uttara Bhadrapada": "Uttara Bhadrapada is ruled by Ahir Budhnya and represents depth, spirituality, and the cosmic serpent. It grounds spiritual wisdom into practical reality.",
        "Revati": "Revati is ruled by Pushan, the nourisher, and represents completion, nurturing, and compassionate guidance. It brings cycles to a close with grace and guides others home."
    }

    # ---------- Compute hits and average ----------
    total_hits = 0
    naks_hits = {}
    for nak in nakshatras_order:
        if nak in naks_map:
            note = naks_map[nak]['note']
            hits = hit_counts_octave4.get(note, 0)
            naks_hits[nak] = hits
            total_hits += hits
        else:
            naks_hits[nak] = 0

    avg_hits = total_hits / 27 if total_hits else 0

    # ---------- Build detailed nakshatra data ----------
    results = []
    exalted_count = normal_count = malefic_count = inactive_count = 0

    for nak in nakshatras_order:
        hits = naks_hits[nak]
        if hits == 0:
            status = "INACTIVE"
            base_score = 0.0
            inactive_count += 1
        elif hits < avg_hits:
            status = "MALEFIC"
            base_score = 0.5
            malefic_count += 1
        elif hits < 1.5 * avg_hits:
            status = "NORMAL"
            base_score = 1.0
            normal_count += 1
        else:
            status = "EXALTED"
            base_score = 1.0
            exalted_count += 1

        max_hits = max(naks_hits.values()) if naks_hits.values() else 1
        score_pct = round((hits / (max_hits * DENOMINATOR_FACTOR)) * 100, 1) if max_hits else 0

        data = naks_map.get(nak, {})
        nak_traits = traits.get(nak, {'positive': [], 'negative': []})
        note = data.get('note', '')
        emotions = note_emotions.get(note, {'positive': [], 'negative': []})

        positive_traits = nak_traits['positive'] if status in ["EXALTED", "NORMAL"] else []
        negative_traits = nak_traits['negative'] if status in ["MALEFIC", "INACTIVE"] else []

        # Personalized interpretation
        if status == "EXALTED":
            interpretation = f"Your {nak} energy is EXALTED. You naturally excel at {positive_traits[0] if positive_traits else 'your gifts'}. This gives you a superpower in your life journey."
        elif status == "NORMAL":
            interpretation = f"Your {nak} energy is NORMAL. You have balanced access to the {archetypes.get(nak, '')} qualities within you."
        elif status == "MALEFIC":
            interpretation = f"Your {nak} energy is MALEFIC. You may struggle with {negative_traits[0] if negative_traits else 'certain patterns'}. This is a key area for growth and activation."
        else:
            interpretation = f"Your {nak} energy is INACTIVE. The gift of {archetypes.get(nak, '')} is dormant, waiting to be awakened within you."

        results.append({
            "nakshatra": nak,
            "planet": data.get('planet', ''),
            "note": note,
            "hits": hits,
            "status": status,
            "score": score_pct,
            "bar": bar_from_score(score_pct),
            "base_score": base_score,
            "archetype": archetypes.get(nak, ''),
            "description": descriptions.get(nak, f"{nak} is a powerful nakshatra influencing your life."),
            "positive_traits": positive_traits,
            "negative_traits": negative_traits,
            "chakra": data.get('chakra', '') or DEFAULT_CHAKRA.get(nak, ''),
            "element": data.get('element', '') or DEFAULT_ELEMENT.get(nak, ''),
            "deity": data.get('deity', ''),
            "symbol": data.get('symbol', ''),
            "bija_mantra": data.get('bija_mantra', ''),
            "name_mantra": data.get('name_mantra', ''),
            "emotional_positive": emotions['positive'],
            "emotional_negative": emotions['negative'],
            "interpretation": interpretation
        })

    # ---------- Derived summaries ----------
    total_base = sum(r['base_score'] for r in results)
    overall_score = round((total_base / 27) * 100, 1)

    # Planetary summary (average of 3 nakshatras per planet)
    planet_scores = defaultdict(list)
    for r in results:
        planet_scores[r['planet']].append(r['score'])

    planet_summary = []
    for planet in ["Sun", "Moon", "Mars", "Mercury", "Jupiter", "Venus", "Saturn", "Rahu", "Ketu"]:
        scores = planet_scores.get(planet, [])
        avg = sum(scores) / len(scores) if scores else 0
        planet_summary.append({
            "planet": planet,
            "avg_score": round(avg, 1),
            "individual_nakshatras": [{"nakshatra": r['nakshatra'], "score": r['score']} for r in results if r['planet'] == planet]
        })

    # Emotional frequency mapping
    emotional_map = {}
    for r in results:
        if r['status'] in ['MALEFIC', 'INACTIVE']:
            note = r['note']
            if note not in emotional_map:
                emotional_map[note] = {
                    "nakshatras": [],
                    "negative_emotions": r['emotional_negative'],
                    "positive_to_cultivate": r['emotional_positive']
                }
            emotional_map[note]['nakshatras'].append(r['nakshatra'])

    emotional_summary_paragraph = "Your emotional frequency map reveals that "
    if emotional_map:
        notes = list(emotional_map.keys())
        emotional_summary_paragraph += f"the missing frequencies in {', '.join(notes)} may bring challenges like {emotional_map[notes[0]]['negative_emotions'][0] if emotional_map[notes[0]]['negative_emotions'] else 'emotional patterns'}. "
    else:
        emotional_summary_paragraph += "your emotional frequencies are well-balanced."

    # Chakra balance
    chakra_scores = defaultdict(list)
    for r in results:
        chakra_scores[r['chakra']].append(r['score'])

    chakra_order = ["Root", "Sacral", "Solar Plexus", "Heart", "Throat", "Third Eye", "Crown"]
    chakra_balance = []
    for chakra in chakra_order:
        scores = chakra_scores.get(chakra, [])
        if scores:
            avg = sum(scores) / len(scores)
            if avg >= 70:
                status = "Strong"
            elif avg >= 40:
                status = "Moderate"
            else:
                status = "Weak"
        else:
            avg = 0
            status = "Unknown"
        chakra_balance.append({
            "chakra": chakra,
            "score": round(avg, 1),
            "status": status,
            "interpretation": f"{chakra} chakra is {status.lower()}."
        })

    # Elements balance
    element_scores = defaultdict(list)
    element_list = ["Fire", "Earth", "Air", "Water", "Space"]
    for r in results:
        element_scores[r['element']].append(r['score'])

    elements_balance = []
    for elem in element_list:
        scores = element_scores.get(elem, [])
        avg = sum(scores) / len(scores) if scores else 0
        elements_balance.append({
            "element": elem,
            "score": round(avg, 1)
        })

    element_interpretation = "Your elemental balance: "
    for e in elements_balance:
        if e['score'] >= 70:
            element_interpretation += f"Strong {e['element']}, "
        elif e['score'] >= 40:
            element_interpretation += f"Moderate {e['element']}, "
        else:
            element_interpretation += f"Weak {e['element']}, "
    element_interpretation = element_interpretation.rstrip(', ') + "."

    # Areas of concern
    areas_of_concern = [r for r in results if r['status'] in ['INACTIVE', 'MALEFIC']]
    areas_of_concern.sort(key=lambda x: 0 if x['status'] == 'INACTIVE' else 1)
    for i, a in enumerate(areas_of_concern[:4], 1):
        a['impact'] = f"You may feel {a['negative_traits'][0] if a['negative_traits'] else 'challenged'} in areas related to {a['nakshatra']}."

    combined_impact = "Together, these Malefic and Inactive Nakshatras create a pattern where "
    if len(areas_of_concern) > 0:
        combined_impact += f"you may experience {areas_of_concern[0]['negative_traits'][0] if areas_of_concern[0]['negative_traits'] else 'blocks'} and need to focus on {areas_of_concern[0]['nakshatra']}."
    else:
        combined_impact += "you are well-aligned."

    # Soundscape for top 3 concerns
    priority = areas_of_concern[:3]
    soundscape = {
        "layer1_frequency": [{"nakshatra": p['nakshatra'], "mp3": f"/static/sounds/nakshatra/{p['nakshatra']}.mp3", "instruction": "Listen 15 minutes daily"} for p in priority],
        "layer2_name_mantra": [{"nakshatra": p['nakshatra'], "mantra": p['name_mantra'], "instruction": "Chant 108 times daily"} for p in priority if p['name_mantra']],
        "layer3_note_music": [],
        "layer4_deity_mantra": [{"nakshatra": p['nakshatra'], "mantra": f"Om {p['deity']}ya Namah" if p['deity'] else '', "instruction": "Chant 108 times daily"} for p in priority],
        "layer5_bija_mantra": [{"nakshatra": p['nakshatra'], "mantra": p['bija_mantra'], "instruction": "Chant 108 times daily"} for p in priority if p['bija_mantra']],
        "additional": {
            "dietary": "Eat foods corresponding to the elements of weak nakshatras",
            "crystals": "Use crystals associated with the ruling planets",
            "aroma": "Diffuse essential oils matching the chakras",
            "rudraksha": "Consider wearing appropriate Rudraksha beads"
        }
    }
    notes = set(p['note'] for p in priority if p['note'])
    for note in notes:
        soundscape["layer3_note_music"].append({
            "note": note,
            "mp3": f"/static/sounds/notes/{note}_music.mp3",
            "instruction": "Listen 30 minutes daily"
        })

    # 3-month activation plan
    activation_plan = {
        "month1": {
            "goal": "Foundation – Raising Low Frequencies to Normal",
            "focus": [p['nakshatra'] for p in priority[:2]] if priority else [],
            "daily_protocol": {
                "morning": f"Frequency Sounds for {', '.join([p['nakshatra'] for p in priority[:2]]) if priority else 'your priority nakshatras'} – 20 minutes",
                "midday": "Name Mantras chanting – 108 repetitions each",
                "evening": "Reflection journal: 'What shifts am I noticing today?'",
                "dietary": "Incorporate grounding foods, avoid processed sugars"
            }
        },
        "month2": {
            "goal": "Deepening – Stabilizing Normal frequencies",
            "focus": [p['nakshatra'] for p in priority[2:4]] if len(priority) > 2 else priority,
            "daily_protocol": {
                "morning": "Continue Month 1 frequencies, add Note Music – 10 minutes",
                "midday": "Deity Mantras chanting – 108 repetitions each",
                "crystal": "Wear crystals associated with ruling planets"
            }
        },
        "month3": {
            "goal": "Integration – Elevating to High Frequencies",
            "focus": "All priority Nakshatras",
            "daily_protocol": {
                "morning": "All previous layers + Bija Mantras – 108x each",
                "rudraksha": "Wear appropriate Rudraksha beads",
                "aroma": "Diffuse essential oils matching the chakras",
                "integration": "Practice all remedies combined"
            }
        }
    }

    # Transformation roadmap
    transformation_roadmap = [
        {"timeline": "Week 1-2", "expectation": "AWARENESS – You begin to notice your patterns without judgment."},
        {"timeline": "Week 3-4", "expectation": "CLARITY – The reasons behind your life challenges become clear."},
        {"timeline": "Week 5-6", "expectation": "FIRST SHIFTS – Small synchronicities appear."},
        {"timeline": "Week 7-8", "expectation": "MOMENTUM – Life starts to flow more easily."},
        {"timeline": "Week 9-10", "expectation": "BREAKTHROUGH – A major shift or opportunity emerges."},
        {"timeline": "Week 11-12", "expectation": "ALIGNMENT – New frequencies become your norm."},
        {"timeline": "Month 4-6", "expectation": "MASTERY – You embody your cosmic blueprint."}
    ]

    success_indicators = [
        "I notice my emotional patterns more clearly",
        "I feel more grounded and centered",
        "Synchronicities and 'coincidences' are increasing",
        "Old challenges feel less overwhelming",
        "I am attracting better opportunities",
        "People respond to me differently",
        "I feel more aligned with my purpose"
    ]

    # Top strengths and weaknesses
    top_strengths = sorted(results, key=lambda x: x['score'], reverse=True)[:3]
    top_weaknesses = areas_of_concern[:3]

    # Conclusion
    conclusion = {
        "key_strengths": [{"nakshatra": s['nakshatra'], "explanation": s['positive_traits'][0] if s['positive_traits'] else "Strength"} for s in top_strengths],
        "growth_edge": top_weaknesses[0]['nakshatra'] if top_weaknesses else "",
        "growth_explanation": top_weaknesses[0]['negative_traits'][0] if top_weaknesses and top_weaknesses[0]['negative_traits'] else "Area for growth",
        "immediate_actions": [
            "BEGIN MONTH 1 PROTOCOL TOMORROW MORNING – start with frequency sounds",
            "PREPARE YOUR SPACE – create a quiet corner for daily practice",
            "JOURNAL DAILY – track synchronicities, emotional shifts, and changes",
            "SCHEDULE FOLLOW-UP – book a progress review in 30 days"
        ],
        "quote": "\"The cosmos speaks through your voice. Nakshatra Mitra translates. Your destiny isn't something you find – it's something you sound out.\""
    }

    # Appendix
    complete_nakshatra_mapping = []
    for r in results:
        complete_nakshatra_mapping.append({
            "nakshatra": r['nakshatra'],
            "planet": r['planet'],
            "element": r['element'],
            "chakra": r['chakra'],
            "deity": r['deity'],
            "symbol": r['symbol']
        })

    glossary = [
        {"term": "NAKSHATRA", "definition": "Lunar mansion; one of 27 divisions of the sky used in Vedic astrology"},
        {"term": "EXALTED", "definition": "Peak frequency (≥ 1.5× average) – your superpowers are active"},
        {"term": "NORMAL", "definition": "Balanced frequency (average to 1.5× average) – steady support"},
        {"term": "MALEFIC", "definition": "Weak frequency (>0 but < average) – active obstacle"},
        {"term": "INACTIVE", "definition": "Missing frequency (0 hits) – dormant gift waiting to awaken"},
        {"term": "FREQUENCY SOUND", "definition": "Pure tone matching a Nakshatra's frequency for healing"},
        {"term": "MANTRA", "definition": "Sacred sound vibration for healing and alignment"},
        {"term": "BIJA MANTRA", "definition": "Seed mantra – the core sound of a Nakshatra"},
        {"term": "DEITY MANTRA", "definition": "Mantra to invoke the presiding deity of the Nakshatra"},
        {"term": "CHAKRA", "definition": "Energy center in the subtle body associated with specific Nakshatras"}
    ]

    calculation_method = (
        "1. Your voice is analyzed for frequency hits per Nakshatra range.\n"
        "2. Average hits = Total hits across all 27 Nakshatras ÷ 27\n"
        "3. Status is determined by comparing each Nakshatra's hits to average:\n"
        "   • 0 hits → Inactive (Score 0.0)\n"
        "   • >0 but < average → Malefic (Score 0.5)\n"
        "   • average to < 1.5×average → Normal (Score 1.0)\n"
        "   • ≥ 1.5×average → Exalted (Score 1.0)\n"
        "4. Overall Score = (Sum of all scores ÷ 27) × 100%"
    )

    # ---------- Final report dictionary ----------
    return {
        "report_title": "FULL NAKSHATRA FREQUENCY ANALYSIS",
        "subtitle": "Your Complete Cosmic Blueprint – 27 Nakshatras",
        "cover": client_info,
        "introduction": {
            "what_are_nakshatras": "The 27 Nakshatras (lunar mansions) are the most precise tool in Vedic astrology for understanding your soul's blueprint. Each Nakshatra represents a specific cosmic energy that influences your personality, life path, relationships, and destiny. Unlike the 12 zodiac signs that provide a broad overview, the 27 Nakshatras offer surgical precision – each representing a specific frequency, archetype, and life domain.",
            "how_nakshatra_mitra_works": "Unlike traditional astrology that only reads your birth chart, Nakshatra Mitra analyzes your VOICE – the living expression of your current energetic state. Through advanced spectral analysis, we measure which Nakshatra frequencies are: ACTIVE (Normal), WEAK (Malefic), PEAK (Exalted), or DORMANT (Inactive). This is the world's first technology to provide real-time, actionable insights into your cosmic alignment.",
            "science_behind": "Every Nakshatra has a specific frequency range within the fundamental human vocal range. When you speak, your voice emits these frequencies. Nakshatra Mitra's proprietary algorithms map your vocal patterns against the 27 Nakshatra frequencies to create your personalized cosmic blueprint. Your birth chart shows your POTENTIAL. Your voice shows your CURRENT REALITY. This report bridges the two."
        },
        "voice_reveals": {
            "key_aspects": [
                "1. PITCH & RESONANCE – reveals planetary strengths and Nakshatra activation levels",
                "2. VOCAL TEXTURE – indicates elemental balance and constitution",
                "3. SPEECH RHYTHM – reflects Nakshatra qualities and life patterns",
                "4. EMOTIONAL TONE – uncovers hidden emotional patterns and blocks"
            ],
            "four_states": [
                {"status": "EXALTED", "condition": "≥ 1.5 × Average Hits", "meaning": "Peak performance – your superpowers are active and available"},
                {"status": "NORMAL", "condition": "Average to < 1.5× Average", "meaning": "Balanced energy – steady support in your life"},
                {"status": "MALEFIC", "condition": "> 0 but < Average", "meaning": "Weak frequency – active obstacle needing attention"},
                {"status": "INACTIVE", "condition": "0 hits", "meaning": "Completely missing – dormant gift waiting to be awakened"}
            ],
            "avg_hits_calculation": "*Average Hits = Total hits across all 27 Nakshatras ÷ 27"
        },
        "executive_summary": {
            "overall_score": overall_score,
            "overall_score_bar": bar_from_score(overall_score),
            "breakdown": {
                "exalted": exalted_count,
                "normal": normal_count,
                "malefic": malefic_count,
                "inactive": inactive_count
            },
            "top_strengths": [
                {"nakshatra": s['nakshatra'], "score": s['score'], "key_trait": s['positive_traits'][0] if s['positive_traits'] else ""} for s in top_strengths
            ],
            "top_growth_areas": [
                {"nakshatra": w['nakshatra'], "score": w['score'], "key_challenge": w['negative_traits'][0] if w['negative_traits'] else ""} for w in top_weaknesses
            ]
        },
        "profile_at_a_glance": [
            {
                "nakshatra": r['nakshatra'],
                "planet": r['planet'],
                "status": r['status'],
                "score": r['score'],
                "key_trait": r['archetype']
            } for r in results
        ],
        "detailed_nakshatras": results,
        "planetary_summary": {
            "planet_scores": planet_summary,
            "interpretation_guide": [
                "• 70% and above: The planet's energy is STRONG and supportive. You naturally express these qualities.",
                "• 40% – 69%: The planet's energy is MODERATE. It provides some support but needs strengthening.",
                "• Below 40%: The planet's energy is WEAK. It represents an area of life where you face active challenges."
            ]
        },
        "emotional_mapping": {
            "missing_frequencies": emotional_map,
            "emotional_summary": emotional_summary_paragraph
        },
        "chakra_balance": chakra_balance,
        "elements_balance": {
            "elements": elements_balance,
            "interpretation": element_interpretation
        },
        "areas_of_concern": {
            "list": areas_of_concern[:4],
            "combined_impact": combined_impact
        },
        "soundscape": soundscape,
        "activation_plan": activation_plan,
        "transformation_roadmap": {
            "roadmap": transformation_roadmap,
            "success_indicators": success_indicators
        },
        "conclusion": conclusion,
        "appendix": {
            "complete_mapping": complete_nakshatra_mapping,
            "glossary": glossary,
            "calculation_method": calculation_method
        }
    }