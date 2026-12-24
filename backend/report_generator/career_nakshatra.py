# backend/report_generator/career_nakshatra.py
# CAREER NAKSHATRA FREQUENCY ANALYSIS — OLD 17-SECTION REPORT FORMAT
# VBS scoring + full category analysis + career counselling

from datetime import datetime
from collections import defaultdict


try:
    from .career_data import (
        CAREER_NAKSHATRAS,
        CATEGORIES,
        CATEGORY_DEFINITIONS,
        RULING_PLANETS,
        CAREER_ARCHETYPES,
        GOLDEN_RULES,
        WHEN_HONORED,
        WHEN_VIOLATED,
        ANTI_PATTERNS,
        STATUS_DEFINITIONS,
        SCORE_THRESHOLDS,
        PROFESSIONS,
        CATEGORY_MATCH_EXPLANATIONS,
        SUCCESS_INDICATORS,
        TRANSFORMATION_TIMELINE,
        DAILY_PRACTICES,
        SUCCESS_INDICATORS_TRACKER,
        GLOSSARY,
        CALCULATION_METHOD,
        COMPLETE_MAPPING,
    )
except ImportError:
    from career_data import (
        CAREER_NAKSHATRAS,
        CATEGORIES,
        CATEGORY_DEFINITIONS,
        RULING_PLANETS,
        CAREER_ARCHETYPES,
        GOLDEN_RULES,
        WHEN_HONORED,
        WHEN_VIOLATED,
        ANTI_PATTERNS,
        STATUS_DEFINITIONS,
        SCORE_THRESHOLDS,
        PROFESSIONS,
        CATEGORY_MATCH_EXPLANATIONS,
        SUCCESS_INDICATORS,
        TRANSFORMATION_TIMELINE,
        DAILY_PRACTICES,
        SUCCESS_INDICATORS_TRACKER,
        GLOSSARY,
        CALCULATION_METHOD,
        COMPLETE_MAPPING,
    )

# Optional data — won't crash if absent in career_data.py
try:
    from .career_data import CAREER_EXPRESSIONS
except Exception:
    try:
        from career_data import CAREER_EXPRESSIONS
    except Exception:
        CAREER_EXPRESSIONS = {}


# ==================== CALIBRATION (tune to match old PDF) ====================
# Old PDF overall score was 72.4% while mean of nakshatra scores was 66.75%.
# If the scan engine provides an absolute scale, set SCORE_MODE = "absolute"
# and MAX_HITS_REFERENCE to the hits value that should equal 100%.
SCORE_MODE = "relative"          # "relative" or "absolute"
MAX_HITS_REFERENCE = None        # e.g. 12 -> hits/12*100 when absolute
DENOMINATOR_FACTOR = 1.08        # relative mode: top nakshatra maps to ~92.6% (old PDF top = 92%)
CONCERN_WEAK_CUTOFF = 60         # WEAK nakshatras below this also enter Areas of Concern

# ==================== NAKSHATRA -> NOTE MAPPING ====================
# NOTE: if the old voicematrixlive engine used a 1:1 nakshatra->note map or
# per-nakshatra weights, replace this map / set NAKSHATRA_WEIGHTS accordingly.
NAKSHATRA_NOTE_MAP = {
    "Ashwini": "A",
    "Bharani": "C#",
    "Krittika": "C#",
    "Rohini": "C#",
    "Magha": "D#",
    "Uttara Phalguni": "E",
    "Pushya": "F",
    "Ashlesha": "A#",
    "Dhanishta": "C",
    "Shravana": "C",
    "Uttara Bhadrapada": "C",
    "Revati": "C",
    "Uttara Ashadha": "C",
}

# Per-nakshatra weight (default 1.0). Use to differentiate nakshatras that share a note.
NAKSHATRA_WEIGHTS = {}

# ==================== CANONICAL 5 CATEGORIES ====================
CATEGORY_ORDER = [
    ("PIONEER",      "PIONEER & INNOVATOR",   "Speed, Initiative, New Beginnings",
     "Startups, Innovation, First-mover roles",
     "You are a natural initiator. You thrive on being first, moving quickly, and breaking new ground."),
    ("CREATOR",      "CREATOR & BUILDER",     "Creation, Nurturing, Tangible Value",
     "Arts, Real Estate, Education, Finance",
     "You bring ideas into physical form. You excel at building, nurturing, and creating lasting value."),
    ("LEADER",       "LEADER & STRATEGIST",   "Authority, Strategy, Legacy",
     "Leadership, Management, Consulting, Research, Legal, Armed Forces, Government",
     "You are wired for leadership. You see the big picture, plan strategically, and build legacies."),
    ("COMMUNICATOR", "COMMUNICATOR & HEALER", "Communication, Listening, Healing",
     "Media, Counseling, Healing Arts, Service, Medicine, Social Work",
     "You connect deeply with others. You listen, heal, and communicate with profound impact."),
    ("ACHIEVER",     "ACHIEVER & CELEBRITY",  "Fame, Achievement, Recognition",
     "Entertainment, Sports, Public Figures, Entrepreneurship",
     "You are meant to be seen. You thrive on recognition, achievement, and public success."),
]

# Fallback membership (from old PDF Section 2) used if CATEGORIES is incomplete
FALLBACK_CATEGORY_MAP = {
    "Ashwini": "PIONEER",
    "Bharani": "CREATOR", "Rohini": "CREATOR", "Pushya": "CREATOR",
    "Krittika": "LEADER", "Magha": "LEADER", "Uttara Phalguni": "LEADER", "Ashlesha": "LEADER",
    "Shravana": "COMMUNICATOR", "Revati": "COMMUNICATOR", "Uttara Bhadrapada": "COMMUNICATOR",
    "Dhanishta": "ACHIEVER", "Uttara Ashadha": "ACHIEVER",
}

# Old PDF status-map sub-label (Shravana = Communicator, Revati/UB = Healer)
SUBLABEL_OVERRIDE = {
    "Shravana": "Communicator",
    "Revati": "Healer",
    "Uttara Bhadrapada": "Healer",
}

# Fallback career expressions (old PDF Section 5)
FALLBACK_CAREER_EXPRESSIONS = {
    "Ashwini": "Startups, innovation, first-mover advantages",
    "Bharani": "Project management, manufacturing, long-term development",
    "Rohini": "Arts, luxury brands, real estate, creative direction",
    "Pushya": "Education, financial advising, mentoring, counseling",
    "Krittika": "Leadership, cutting through confusion, ambitious goals",
    "Magha": "Executive roles, management, legacy building",
    "Uttara Phalguni": "Philanthropy, humanitarian leadership, institution building",
    "Ashlesha": "Research, psychology, strategy consulting, investigation",
    "Shravana": "Journalism, education, counseling, diplomacy",
    "Revati": "Nursing, hospice care, artistic finishing, holistic care",
    "Uttara Bhadrapada": "Holistic health, spiritual guidance, non-profit service",
    "Dhanishta": "Music, entertainment, sports, team-based success",
    "Uttara Ashadha": "Achievement, expansion, lasting success",
}

# Fallback professions (old PDF Section 5) — used if PROFESSIONS is missing/empty
FALLBACK_PROFESSIONS = {
    "PIONEER": [
        ("Tech Startup Founder", "Launch innovative companies"),
        ("Innovation Consultant", "Help organizations innovate"),
        ("Venture Capitalist", "Fund groundbreaking startups"),
        ("AI/ML Researcher", "Pioneer new algorithms"),
        ("R&D Director", "Lead research initiatives"),
        ("Entrepreneur", "Build businesses from ground up"),
    ],
    "CREATOR": [
        ("Architect", "Design buildings and spaces"),
        ("Financial Planner", "Help others build wealth"),
        ("Luxury Brand Manager", "Build premium products"),
        ("Real Estate Developer", "Create communities"),
        ("Creative Director", "Lead artistic vision"),
        ("Professor/Teacher", "Educate and inspire"),
    ],
    "LEADER": [
        ("CEO / Executive Director", "Lead organizations"),
        ("Management Consultant", "Solve business problems"),
        ("Military Strategist", "Defense and strategy"),
        ("Constitutional Lawyer", "Complex legal arguments"),
        ("Government Administrator", "Public service leadership"),
        ("University Dean", "Lead academic institutions"),
    ],
    "COMMUNICATOR": [
        ("Physician / Surgeon", "Medical practice"),
        ("Chief Medical Officer", "Healthcare leadership"),
        ("Social Worker", "Community service"),
        ("Counselor / Therapist", "Mental health"),
        ("Journalist", "Media and communication"),
        ("NGO Founder", "Humanitarian work"),
    ],
    "ACHIEVER": [
        ("Musician / Performer", "Entertainment"),
        ("Athlete / Sportsperson", "Sports"),
        ("Social Entrepreneur", "Mission-driven business"),
        ("Motivational Speaker", "Public speaking"),
        ("Public Figure", "Brand ambassador"),
        ("Philanthropist", "Legacy building"),
    ],
}

DEFAULT_THRESHOLDS = {"EXALTED": 85, "NORMAL": 70, "WEAK": 50, "MALEFIC": 0}

TOC_GROUPS = [
    {"label": "Sections 1-5", "items": [
        {"num": "Cover", "title": "Cover Page"},
        {"num": "TOC", "title": "Table of Contents"},
        {"num": 1, "title": "Introduction"},
        {"num": 2, "title": "Five Career Categories"},
        {"num": 3, "title": "Career Nakshatra States"},
    ]},
    {"label": "Sections 6-10", "items": [
        {"num": 4, "title": "Your Career Nakshatra Frequency Analysis"},
        {"num": 5, "title": "Career Category Analysis"},
        {"num": 6, "title": "Areas of Concern"},
        {"num": 7, "title": "Career Superpowers"},
        {"num": 8, "title": "Golden Rules"},
    ]},
    {"label": "Sections 11-15", "items": [
        {"num": 9, "title": "Career Recommendations"},
        {"num": 10, "title": "Dos and Don'ts"},
        {"num": 11, "title": "Root Cause Analysis"},
        {"num": 12, "title": "Activation Protocol"},
        {"num": 13, "title": "Daily Practices"},
    ]},
    {"label": "Sections 16-19", "items": [
        {"num": 14, "title": "Transformation Timeline"},
        {"num": 15, "title": "Success Indicators"},
        {"num": 16, "title": "Conclusion"},
        {"num": 17, "title": "Appendix"},
    ]},
]


# ==================== HELPERS ====================
def _threshold_num(v):
    if isinstance(v, (tuple, list)):
        return v[0] if v else 0
    if isinstance(v, dict):
        return v.get("min", v.get("min_score", 0))
    try:
        return float(v)
    except Exception:
        return 0


def _get_thresholds():
    th = dict(DEFAULT_THRESHOLDS)
    if isinstance(SCORE_THRESHOLDS, dict):
        for k in ("EXALTED", "NORMAL", "WEAK", "MALEFIC"):
            if k in SCORE_THRESHOLDS:
                th[k] = _threshold_num(SCORE_THRESHOLDS[k])
    return th


def _status_for(score, hits, thresholds):
    if hits == 0:
        return "INACTIVE"
    for status in ("EXALTED", "NORMAL", "WEAK"):
        if score >= thresholds.get(status, DEFAULT_THRESHOLDS[status]):
            return status
    return "MALEFIC"


def _score_from_hits(hits, max_hits):
    if SCORE_MODE == "absolute" and MAX_HITS_REFERENCE:
        return round(min(100.0, (hits / MAX_HITS_REFERENCE) * 100.0), 1)
    if not max_hits:
        return 0.0
    denom = max_hits * DENOMINATOR_FACTOR
    return round(min(100.0, (hits / denom) * 100.0), 1)


def _canonical_category(nak):
    """Resolve nakshatra -> canonical category key (PIONEER/CREATOR/LEADER/COMMUNICATOR/ACHIEVER)."""
    if isinstance(CATEGORIES, dict):
        for cat_name, naks_list in CATEGORIES.items():
            try:
                if nak in naks_list:
                    key = str(cat_name).upper()
                    if "PIONEER" in key:
                        return "PIONEER"
                    if "CREATOR" in key or "BUILDER" in key:
                        return "CREATOR"
                    if "LEADER" in key or "STRATEG" in key:
                        return "LEADER"
                    if "COMMUNICAT" in key or "HEAL" in key:
                        return "COMMUNICATOR"
                    if "ACHIEV" in key or "CELEB" in key:
                        return "ACHIEVER"
            except TypeError:
                continue
    return FALLBACK_CATEGORY_MAP.get(nak, "COMMUNICATOR")


def _category_meta(cat_key):
    for key, full, energy, best_for, narrative in CATEGORY_ORDER:
        if key == cat_key:
            return {
                "key": key,
                "name": full,
                "core_energy": energy,
                "best_for": best_for,
                "narrative": narrative,
            }
    return {"key": cat_key, "name": cat_key, "core_energy": "", "best_for": "", "narrative": ""}


def _category_definition_override(cat_key, meta):
    """If CATEGORY_DEFINITIONS supplies richer text for this category, merge it."""
    if not isinstance(CATEGORY_DEFINITIONS, dict):
        return meta
    for k, v in CATEGORY_DEFINITIONS.items():
        key = str(k).upper()
        if cat_key == "PIONEER" and "PIONEER" in key:
            pass
        elif cat_key == "CREATOR" and ("CREATOR" in key or "BUILDER" in key):
            pass
        elif cat_key == "LEADER" and ("LEADER" in key or "STRATEG" in key):
            pass
        elif cat_key == "COMMUNICATOR" and ("COMMUNICAT" in key or "HEAL" in key):
            pass
        elif cat_key == "ACHIEVER" and ("ACHIEV" in key or "CELEB" in key):
            pass
        else:
            continue
        if isinstance(v, dict):
            for src, dst in (("core_energy", "core_energy"), ("best_for", "best_for"),
                             ("narrative", "narrative"), ("description", "narrative")):
                if v.get(src) and not meta.get(dst):
                    meta[dst] = v[src]
            if v.get("name"):
                meta["name"] = v["name"]
    return meta


def _career_expression(nak):
    if CAREER_EXPRESSIONS and CAREER_EXPRESSIONS.get(nak):
        return CAREER_EXPRESSIONS[nak]
    if FALLBACK_CAREER_EXPRESSIONS.get(nak):
        return FALLBACK_CAREER_EXPRESSIONS[nak]
    if WHEN_HONORED.get(nak):
        return WHEN_HONORED[nak]
    return CAREER_ARCHETYPES.get(nak, "")


def _normalize_professions(raw, cat_key):
    """Return list of {'title','description'} from any of several possible shapes."""
    out = []
    if raw:
        if isinstance(raw, dict):
            # dict of title -> description, or dict with 'careers'
            if "careers" in raw and isinstance(raw["careers"], (list, dict)):
                return _normalize_professions(raw["careers"], cat_key)
            for t, d in raw.items():
                out.append({"title": str(t), "description": str(d) if not isinstance(d, dict) else d.get("description", "")})
        elif isinstance(raw, list):
            for item in raw:
                if isinstance(item, str):
                    out.append({"title": item, "description": ""})
                elif isinstance(item, dict):
                    out.append({
                        "title": item.get("title") or item.get("name") or item.get("career") or "",
                        "description": item.get("description") or item.get("desc") or "",
                    })
                elif isinstance(item, (tuple, list)) and len(item) >= 2:
                    out.append({"title": str(item[0]), "description": str(item[1])})
    if not out:
        for t, d in FALLBACK_PROFESSIONS.get(cat_key, []):
            out.append({"title": t, "description": d})
    return out


def _get_professions(cat_key, meta):
    raw = None
    if isinstance(PROFESSIONS, dict):
        for k, v in PROFESSIONS.items():
            key = str(k).upper()
            if cat_key == "PIONEER" and "PIONEER" in key:
                raw = v; break
            if cat_key == "CREATOR" and ("CREATOR" in key or "BUILDER" in key):
                raw = v; break
            if cat_key == "LEADER" and ("LEADER" in key or "STRATEG" in key):
                raw = v; break
            if cat_key == "COMMUNICATOR" and ("COMMUNICAT" in key or "HEAL" in key):
                raw = v; break
            if cat_key == "ACHIEVER" and ("ACHIEV" in key or "CELEB" in key):
                raw = v; break
    elif isinstance(PROFESSIONS, list):
        raw = PROFESSIONS
    return _normalize_professions(raw, cat_key)


def _match_explanation(cat_key):
    if isinstance(CATEGORY_MATCH_EXPLANATIONS, dict):
        for k, v in CATEGORY_MATCH_EXPLANATIONS.items():
            key = str(k).upper()
            if cat_key in key or (
                (cat_key == "COMMUNICATOR" and "HEAL" in key) or
                (cat_key == "ACHIEVER" and "CELEB" in key)
            ):
                return v if isinstance(v, str) else v.get("explanation", str(v))
    return ""


def _category_narrative(cat_key, rows, meta):
    """Dynamic 'What This Means' narrative based on member statuses."""
    strong = [r for r in rows if r["status"] == "EXALTED"]
    normal = [r for r in rows if r["status"] == "NORMAL"]
    weak = [r for r in rows if r["status"] == "WEAK"]
    blocked = [r for r in rows if r["status"] in ("MALEFIC", "INACTIVE")]

    parts = []
    if strong:
        parts.append(f"You have exceptional {cat_key.lower()} energy. "
                     f"{strong[0]['nakshatra']} is EXALTED, giving you a superpower in this category.")
    elif normal:
        parts.append(f"You have balanced {cat_key.lower()} energy with "
                     f"{', '.join(r['nakshatra'] for r in normal)} in NORMAL range.")
    elif not weak and not blocked:
        parts.append(meta.get("narrative", ""))

    if weak:
        names = ", ".join(r["nakshatra"] for r in weak)
        parts.append(f"However, {names} is WEAK, indicating challenges that need conscious activation.")
    if blocked:
        names = ", ".join(r["nakshatra"] for r in blocked)
        parts.append(f"{names} is MALEFIC, creating significant blocks in this area.")
    if not parts:
        parts.append(meta.get("narrative", ""))
    return " ".join(parts)


# ==================== MAIN FUNCTION ====================
def career_nakshatra(hit_counts_octave4, client_info=None):
    """
    Generates Career Nakshatra Frequency Analysis report in the OLD 17-section format.
    """

    # Debug logging removed for production report generation.
    # Input hit counts remain internal to report generation.
    # Scan values are not written to standard output.

    if client_info is None:
        client_info = {}
    client_info = dict(client_info)
    client_info.setdefault("client_name", "Client Name")
    client_info.setdefault("age_gender", "Age / Gender")
    client_info.setdefault("email", "")
    client_info.setdefault("phone", "")
    client_info.setdefault("scan_date", datetime.now().strftime("%Y-%m-%d %H:%M"))
    client_info.setdefault("report_id", f"NS{datetime.now().strftime('%y%m%d%H%M%S')}B")

    # ---------- Flatten nakshatra list ----------
    all_career_naks = []
    if isinstance(CAREER_NAKSHATRAS, dict):
        for cat_naks in CAREER_NAKSHATRAS.values():
            all_career_naks.extend(cat_naks)
    else:
        all_career_naks = list(CAREER_NAKSHATRAS)

    # ---------- Hits ----------
    naks_hits = {}
    total_hits = 0
    for nak in all_career_naks:
        note = NAKSHATRA_NOTE_MAP.get(nak, "C")
        hits = hit_counts_octave4.get(note, 0) if isinstance(hit_counts_octave4, dict) else 0
        weight = NAKSHATRA_WEIGHTS.get(nak, 1.0)
        weighted_hits = hits * weight
        naks_hits[nak] = weighted_hits
        total_hits += weighted_hits

    max_hits = max(naks_hits.values()) if naks_hits else 1
    thresholds = _get_thresholds()

    # ---------- Build per-nakshatra results ----------
    nakshatra_results = []
    status_counts = {"EXALTED": 0, "NORMAL": 0, "WEAK": 0, "MALEFIC": 0, "INACTIVE": 0}

    for nak in all_career_naks:
        hits = naks_hits[nak]
        score = _score_from_hits(hits, max_hits)
        status = _status_for(score, hits, thresholds)
        status_counts[status] += 1

        cat_key = _canonical_category(nak)
        meta = _category_meta(cat_key)
        sublabel = SUBLABEL_OVERRIDE.get(nak, meta["name"].split("&")[0].strip().title())

        nakshatra_results.append({
            "nakshatra": nak,
            "planet": RULING_PLANETS.get(nak, ""),
            "score": score,
            "status": status,
            "category": sublabel,
            "category_key": cat_key,
            "archetype": CAREER_ARCHETYPES.get(nak, ""),
            "golden_rule": GOLDEN_RULES.get(nak, ""),
            "when_honored": WHEN_HONORED.get(nak, ""),
            "when_violated": WHEN_VIOLATED.get(nak, ""),
            "anti_patterns": ANTI_PATTERNS.get(nak, []),
            "career_expression": _career_expression(nak),
            "interpretation": f"Your {nak} energy is {status}. {GOLDEN_RULES.get(nak, '')}".strip(),
        })

    # ---------- Overall + category scores ----------
    overall_score = round(sum(n["score"] for n in nakshatra_results) / len(nakshatra_results), 1) if nakshatra_results else 0.0

    category_scores = {}
    category_members = {}
    for cat_key, *_ in CATEGORY_ORDER:
        members = [n for n in nakshatra_results if n["category_key"] == cat_key]
        category_members[cat_key] = members
        category_scores[cat_key] = round(sum(m["score"] for m in members) / len(members), 1) if members else 0.0

    sorted_cats = sorted(category_scores.items(), key=lambda kv: kv[1], reverse=True)
    natural_cat = sorted_cats[0][0] if sorted_cats else ""
    growth_cat = sorted_cats[-1][0] if sorted_cats else ""

    # ---------- Areas of concern ----------
    concerns = []
    for n in nakshatra_results:
        if n["status"] in ("MALEFIC", "INACTIVE"):
            concerns.append(n)
        elif n["status"] == "WEAK" and n["score"] < CONCERN_WEAK_CUTOFF:
            concerns.append(n)
    concerns.sort(key=lambda x: x["score"])  # most critical first

    areas_of_concern = []
    for i, n in enumerate(concerns[:5]):
        profs = _get_professions(n["category_key"], _category_meta(n["category_key"]))
        affected = ", ".join(p["title"] for p in profs[:3])
        verb = "is creating career blocks" if n["status"] in ("MALEFIC", "INACTIVE") else "needs activation"
        impact = f"{n['when_violated']} - affects {affected}" if affected else n["when_violated"]
        areas_of_concern.append({
            "priority": i + 1,
            "nakshatra": n["nakshatra"],
            "category": n["category"],
            "category_key": n["category_key"],
            "status": n["status"],
            "current_score": n["score"],
            "target_score": 50 if n["status"] in ("MALEFIC", "INACTIVE") else 70,
            "impact": impact,
        })

    if len(areas_of_concern) >= 2:
        a0, a1 = areas_of_concern[0], areas_of_concern[1]
        combined_impact = (
            f"Your {a0['status']} {a0['nakshatra']} ({a0['current_score']}%) and "
            f"{a1['status']} {a1['nakshatra']} ({a1['current_score']}%) energies combine "
            f"to create a pattern where {a0['impact'].lower()}."
        )
        if len(areas_of_concern) > 2:
            extra = ", ".join(f"{a['status']} {a['nakshatra']} ({a['current_score']}%)"
                              for a in areas_of_concern[2:])
            combined_impact = combined_impact.rstrip(".") + f", together with {extra}."
    elif areas_of_concern:
        a0 = areas_of_concern[0]
        combined_impact = f"Your {a0['status']} {a0['nakshatra']} ({a0['current_score']}%) is the primary career block: {a0['impact']}."
    else:
        combined_impact = "Your Career Nakshatras are well-balanced with no immediate areas of concern."

    # ---------- Superpowers ----------
    superpowers = [n for n in nakshatra_results if n["status"] == "EXALTED"]
    if not superpowers:
        superpowers = [n for n in nakshatra_results if n["score"] >= 70]
    superpowers.sort(key=lambda x: x["score"], reverse=True)

    if superpowers:
        names = ", ".join(f"{n['nakshatra']} ({n['score']}%)" for n in superpowers[:3])
        how_to_leverage = (
            f"Focus your career on roles that amplify your {superpowers[0]['nakshatra']} energy. "
            f"Your strongest frequencies are {names}. Combine these by leading projects that "
            f"use {superpowers[0]['nakshatra']} ({_career_expression(superpowers[0]['nakshatra'])}) "
            f"with the recognition power of {superpowers[-1]['nakshatra']}."
        )
    else:
        how_to_leverage = "Activate your nakshatras with daily frequency practice to build superpowers over time."

    # ---------- Category analysis (Section 5) ----------
    category_analysis = []
    for cat_key, full, energy, best_for, narrative in CATEGORY_ORDER:
        meta = _category_definition_override(cat_key, _category_meta(cat_key))
        members = category_members.get(cat_key, [])
        rows = [{
            "nakshatra": m["nakshatra"],
            "score": m["score"],
            "status": m["status"],
            "career_expression": m["career_expression"],
        } for m in members]
        category_analysis.append({
            "category_key": cat_key,
            "category_name": meta["name"],
            "score": category_scores.get(cat_key, 0.0),
            "nakshatra_rows": rows,
            "what_this_means": _category_narrative(cat_key, rows, meta),
            "ideal_careers": _get_professions(cat_key, meta),
        })

    # ---------- Career recommendations (Section 9) ----------
    primary_key = natural_cat
    secondary_key = sorted_cats[1][0] if len(sorted_cats) > 1 else None
    primary_meta = _category_meta(primary_key)
    primary_members = sorted(category_members.get(primary_key, []), key=lambda x: x["score"], reverse=True)
    primary_why = _match_explanation(primary_key) or (
        f"{primary_meta['name']} is your strongest career category with a score of {category_scores.get(primary_key, 0)}%. "
        f"Your top nakshatras in this category are "
        f"{', '.join(m['nakshatra'] for m in primary_members[:2])}."
    )

    def _career_block(key):
        if not key:
            return None
        meta = _category_meta(key)
        members = sorted(category_members.get(key, []), key=lambda x: x["score"], reverse=True)
        return {
            "category": meta["name"],
            "category_key": key,
            "score": category_scores.get(key, 0.0),
            "why_fits": _match_explanation(key) or f"Second strongest category — {meta['name']}.",
            "top_nakshatras": [{"nakshatra": m["nakshatra"], "score": m["score"], "status": m["status"]}
                               for m in members[:3]],
            "careers": _get_professions(key, meta),
        }

    caution_categories = []
    for key, sc in sorted_cats:
        if sc < 60 or key == growth_cat:
            caution_categories.append({
                "category": _category_meta(key)["name"],
                "category_key": key,
                "score": sc,
                "reason": f"Low category score ({sc}%) — requires conscious activation.",
            })

    # Top 5 careers: take top profession from each category sorted by category score
    top_5_careers = []
    for key, sc in sorted_cats:
        profs = _get_professions(key, _category_meta(key))
        if profs:
            top_5_careers.append({
                "career": profs[0]["title"],
                "description": profs[0]["description"],
                "from_category": _category_meta(key)["name"],
                "category_score": sc,
            })
    top_5_careers = top_5_careers[:5]

    # ---------- Dos / Don'ts (Section 10) ----------
    dos = []
    for n in superpowers[:3]:
        if n["when_honored"]:
            dos.append(f"HONOR {n['nakshatra']}: {n['when_honored']}")
    for n in nakshatra_results:
        if n["status"] in ("NORMAL",) and len(dos) < 6 and n["when_honored"]:
            dos.append(f"PRACTICE {n['nakshatra']}: {n['when_honored']}")

    donts = []
    for a in areas_of_concern[:4]:
        n = next((x for x in nakshatra_results if x["nakshatra"] == a["nakshatra"]), None)
        if n and n["when_violated"]:
            donts.append(f"AVOID {n['nakshatra']} pattern: {n['when_violated']}")
        if n and n.get("anti_patterns"):
            for ap in n["anti_patterns"][:1]:
                donts.append(f"AVOID: {ap}")

    # ---------- Root cause (Section 11) ----------
    root_category_analysis = []
    for cat_key, full, energy, best_for, narrative in CATEGORY_ORDER:
        sc = category_scores.get(cat_key, 0)
        members = category_members.get(cat_key, [])
        blocked = [m for m in members if m["status"] in ("MALEFIC", "INACTIVE")]
        weak = [m for m in members if m["status"] == "WEAK"]
        if blocked or weak:
            root_category_analysis.append({
                "category": _category_meta(cat_key)["name"],
                "category_score": sc,
                "blocked_nakshatras": [{"nakshatra": m["nakshatra"], "score": m["score"], "status": m["status"]}
                                       for m in blocked],
                "weak_nakshatras": [{"nakshatra": m["nakshatra"], "score": m["score"], "status": m["status"]}
                                    for m in weak],
                "root_cause": (
                    f"{_category_meta(cat_key)['name']} scores {sc}%. "
                    f"{'Blocked: ' + ', '.join(m['nakshatra'] for m in blocked) if blocked else ''} "
                    f"{'Weak: ' + ', '.join(m['nakshatra'] for m in weak) if weak else ''}"
                ).strip(),
            })

    # ---------- Activation plan (Section 12) ----------
    def _protocol_for(keys, label):
        items = []
        for k in keys:
            meta = _category_meta(k)
            members = sorted(category_members.get(k, []), key=lambda x: x["score"])
            for m in members[:2]:
                items.append({
                    "area": f"{m['nakshatra']} ({m['status']})",
                    "protocol": f"Frequency track for {m['nakshatra']} — {m['golden_rule']}",
                    "commitment": "10-15 min daily",
                })
        if not items:
            items.append({"area": label, "protocol": "Listen to prescribed tracks", "commitment": "15 min daily"})
        return items

    activation_plan = {
        "month1": {
            "focus": f"Lowest category: {_category_meta(growth_cat)['name']}" if growth_cat else "Lowest category",
            "focus_nakshatras": [a["nakshatra"] for a in areas_of_concern[:2]],
            "protocol": _protocol_for([growth_cat] if growth_cat else [], "Month 1 activation"),
        },
        "month2": {
            "focus": "Areas of concern stabilization",
            "focus_nakshatras": [a["nakshatra"] for a in areas_of_concern[2:4]],
            "protocol": _protocol_for([a["category_key"] for a in areas_of_concern[:2]], "Month 2 stabilization"),
        },
        "month3": {
            "focus": "Reinforce superpowers",
            "focus_nakshatras": [n["nakshatra"] for n in superpowers[:2]],
            "protocol": _protocol_for([natural_cat], "Month 3 reinforcement"),
        },
    }

    # ---------- Success indicators (Section 15) ----------
    if SUCCESS_INDICATORS_TRACKER:
        success_indicators_section = SUCCESS_INDICATORS_TRACKER
    elif SUCCESS_INDICATORS:
        success_indicators_section = SUCCESS_INDICATORS
    else:
        success_indicators_section = []

    # Populate the baseline tracker with this scan's actual scores.
    baseline_scores = {
        "Overall Career Score": overall_score,
        "Pioneer Category": category_scores.get("PIONEER", 0.0),
        "Creator Category": category_scores.get("CREATOR", 0.0),
        "Leader Category": category_scores.get("LEADER", 0.0),
        "Communicator Category": category_scores.get("COMMUNICATOR", 0.0),
        "Achiever Category": category_scores.get("ACHIEVER", 0.0),
    }

    def _fill_baseline(indicator):
        for label, score in baseline_scores.items():
            if indicator.startswith(f"{label}:"):
                return f"{label}: {score:.1f}%"
        return indicator

    if isinstance(success_indicators_section, dict):
        success_indicators_section = {
            stage: [_fill_baseline(item) for item in items]
            for stage, items in success_indicators_section.items()
        }

    # ---------- Build report ----------
    report = {
        # ---- Cover ----
        "cover_page": {
            "title": "CAREER NAKSHATRA FREQUENCY ANALYSIS",
            "subtitle": "Your Professional Destiny Blueprint",
            "brand": "NAKSHATRA MITRA™",
            "client_name": client_info["client_name"],
            "age_gender": client_info["age_gender"],
            "email": client_info["email"],
            "phone": client_info["phone"],
            "scan_date": client_info["scan_date"],
            "report_id": client_info["report_id"],
            "confidential_note": (
                "CONFIDENTIAL -- This report analyses your vocal frequencies against the "
                "12 Career Nakshatras to reveal your professional destiny blueprint."
            ),
        },

        # ---- TOC ----
        "table_of_contents": {
            "groups": TOC_GROUPS,
            "total_pages": client_info.get("total_pages", 19),
        },

        # ---- Legacy top-level (kept for any renderer expecting it) ----
        "report_title": "CAREER NAKSHATRA FREQUENCY ANALYSIS",
        "subtitle": "Your Professional Destiny Blueprint",

        # ---- Section 1: Introduction ----
        "section1_introduction": {
            "what_are_career_nakshatras": (
                "Career Nakshatras are specific lunar mansions with potent energy for "
                "professional success, leadership, and fulfillment."
            ),
            "voice_as_instrument": "Your voice reveals the activation levels of each Career Nakshatra.",
            "five_categories_table": [
                {"category": full, "core_energy": energy, "nakshatras": ", ".join(
                    [n["nakshatra"] for n in nakshatra_results if n["category_key"] == key]) or ""}
                for key, full, energy, best_for, narrative in CATEGORY_ORDER
            ],
            "five_categories": CATEGORY_DEFINITIONS,
            "how_transforms": "Understanding your career frequencies transforms your professional life.",
        },

        # ---- Section 2: Categories ----
        "section2_categories": [
            {
                **_category_definition_override(key, _category_meta(key)),
                "nakshatras": [n["nakshatra"] for n in nakshatra_results if n["category_key"] == key],
            }
            for key, *_ in CATEGORY_ORDER
        ],

        # ---- Section 3: States + reference table ----
        "section3_status_definitions": {
            "status_definitions": STATUS_DEFINITIONS,
            "score_ranges": thresholds,
            "nakshatra_reference": [
                {
                    "nakshatra": n["nakshatra"],
                    "category": n["category"],
                    "planet": n["planet"],
                    "archetype": n["archetype"],
                } for n in nakshatra_results
            ],
        },

        # ---- Section 4: Frequency Analysis ----
        "section4_analysis": {
            "overall_score": overall_score,
            "status_breakdown": status_counts,
            "status_map": [
                {
                    "nakshatra": n["nakshatra"],
                    "category": n["category"],
                    "planet": n["planet"],
                    "score": n["score"],
                    "status": n["status"],
                    "archetype": n["archetype"],
                } for n in nakshatra_results
            ],
            "category_breakdown": {
                key.lower(): {
                    "score": category_scores.get(key, 0.0),
                    "nakshatras": [m["nakshatra"] for m in category_members.get(key, [])],
                }
                for key, *_ in CATEGORY_ORDER
            },
        },

        # ---- Section 5: Career Category Analysis ----
        "section5_category_analysis": {
            "categories": category_analysis,
        },

        # ---- Section 6: Areas of Concern ----
        "section6_areas_of_concern": {
            "priority_list": areas_of_concern,
            "combined_impact": combined_impact,
        },

        # ---- Section 7: Superpowers ----
        "section7_superpowers": {
            "list": superpowers,
            "how_to_leverage": how_to_leverage,
        },

        # ---- Section 8: Golden Rules ----
        "section8_golden_rules": [
            {
                "nakshatra": nak,
                "core_requirement": GOLDEN_RULES.get(nak, ""),
                "when_honored": WHEN_HONORED.get(nak, ""),
                "when_violated": WHEN_VIOLATED.get(nak, ""),
            } for nak in all_career_naks
        ],

        # ---- Section 9: Career Recommendations ----
        "section9_career_recommendations": {
            "primary": _career_block(primary_key),
            "secondary": _career_block(secondary_key),
            "caution_categories": caution_categories,
            "top_5_careers": top_5_careers,
            "natural_direction": _category_meta(natural_cat)["name"] if natural_cat else "",
            "growth_direction": _category_meta(growth_cat)["name"] if growth_cat else "",
        },

        # ---- Section 10: Dos and Don'ts ----
        "section10_dos_donts": {
            "dos": dos,
            "donts": donts,
        },

        # ---- Section 11: Root Cause ----
        "section11_root_cause": {
            "category_analysis": root_category_analysis,
            "complete_cycle": combined_impact,
        },

        # ---- Section 12: Activation Protocol ----
        "section12_activation_plan": activation_plan,

        # ---- Section 13: Daily Practices ----
        "section13_daily_practices": DAILY_PRACTICES,

        # ---- Section 14: Transformation Timeline ----
        "section14_transformation_timeline": TRANSFORMATION_TIMELINE,

        # ---- Section 15: Success Indicators ----
        "section15_success_indicators": success_indicators_section,

        # ---- Section 16: Conclusion ----
        "section16_conclusion": {
            "overall_score": overall_score,
            "natural_category": _category_meta(natural_cat)["name"] if natural_cat else "",
            "growth_category": _category_meta(growth_cat)["name"] if growth_cat else "",
            "recurring_pattern": combined_impact,
            "immediate_actions": [
                "Download your prescribed frequency tracks",
                "Begin daily 10-minute practice for your lowest category",
                "Start your career journal",
                "Post the Golden Rules of your weak nakshatras",
            ],
            "invitation": "Your career destiny is written in frequencies that YOU can change.",
        },

        # ---- Section 17: Appendix ----
        "section17_appendix": {
            "complete_mapping": COMPLETE_MAPPING,
            "glossary": GLOSSARY,
            "calculation_method": CALCULATION_METHOD,
        },

        # ---- Legacy aliases (safe to ignore in new renderer) ----
        "appendix": {
            "complete_mapping": COMPLETE_MAPPING,
            "glossary": GLOSSARY,
            "calculation_method": CALCULATION_METHOD,
        },
        "detailed_analysis": nakshatra_results,
    }

    # Debug logging removed for production report generation.
    # Report keys are returned without logging internal analysis details.
    # Section coverage is available in the returned report dictionary.
    # Debug logging removed for production report generation.
    return report