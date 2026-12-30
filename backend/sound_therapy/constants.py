"""Approved Phase 2 vocabularies and mapping validation rules."""

ASSET_CATEGORIES = {
    "planetary_sound": "Planetary Sound Music",
    "core_session": "Core Sound Therapy Sessions",
    "beej_mantra": "Beej Mantras",
    "gayatri_mantra": "Gayatri Mantras",
    "diet_plan": "Planetary Diet Plans",
    "bach_flower": "Bach Flower Recommendations",
    "aroma_oil": "Aroma Oil Prescriptions",
    "crystal": "Crystal Recommendations",
    "rudraksha": "Rudraksha Recommendations",
    "nakshatra_deity": "Nakshatra Deity Mantras",
    "guided_instructions": "Guided Instructions",
    "other": "Other Approved Assets",
}

PLANETS = (
    "sun", "moon", "mars", "mercury", "jupiter", "venus", "saturn", "rahu", "ketu",
)
PROGRAMMES = ("prarambh", "shakti", "siddhi")
ACTIVATION_FAMILIES = ("planetary", "nakshatra", "wealth", "career", "relationship")
NAKSHATRAS = (
    "ashwini", "bharani", "krittika", "rohini", "mrigashira", "ardra",
    "punarvasu", "pushya", "ashlesha", "magha", "purva_phalguni",
    "uttara_phalguni", "hasta", "chitra", "swati", "vishakha",
    "anuradha", "jyeshtha", "mula", "purva_ashadha", "uttara_ashadha",
    "shravana", "dhanishta", "shatabhisha", "purva_bhadrapada",
    "uttara_bhadrapada", "revati",
)
PLANET_CATEGORIES = {
    "planetary_sound", "beej_mantra", "gayatri_mantra", "diet_plan",
    "bach_flower", "aroma_oil", "crystal", "rudraksha",
}
SUPPORTED_EXTENSIONS = {"mp3", "wav"}
SUPPORTED_MIME_TYPES = {
    "audio/mpeg", "audio/mp3", "audio/wav", "audio/x-wav", "audio/wave",
}


def extension_for(filename: str, mime_type: str = "") -> str:
    """Return a supported lowercase extension without inferring any mapping."""
    name = (filename or "").lower().strip()
    if name.endswith(".mp3"):
        return "mp3"
    if name.endswith(".wav"):
        return "wav"
    if (mime_type or "").lower() in {"audio/mpeg", "audio/mp3"}:
        return "mp3"
    if (mime_type or "").lower() in {"audio/wav", "audio/x-wav", "audio/wave"}:
        return "wav"
    return ""


def validate_mapping(
    *, category: str, planet: str | None = None, programme: str | None = None,
    nakshatra: str | None = None, session_number: int | None = None,
    activation_family: str | None = None,
) -> dict:
    """Validate a mapping without using a filename as evidence."""
    if category not in ASSET_CATEGORIES:
        raise ValueError("Unknown asset category.")
    if planet and planet not in PLANETS:
        raise ValueError("Unknown planet.")
    if programme and programme not in PROGRAMMES:
        raise ValueError("Unknown programme.")
    if activation_family and activation_family not in ACTIVATION_FAMILIES:
        raise ValueError("Unknown activation family.")
    if nakshatra and nakshatra not in NAKSHATRAS:
        raise ValueError("Unknown Nakshatra.")
    if category in PLANET_CATEGORIES and not planet:
        raise ValueError("This category requires an explicitly approved planet mapping.")
    if category == "nakshatra_deity" and not nakshatra:
        raise ValueError("Nakshatra deity assets require an explicit Nakshatra mapping.")
    if category == "core_session":
        if not programme or session_number is None:
            raise ValueError("Core sessions require a programme and session number.")
    if session_number is not None and not 1 <= session_number <= 100:
        raise ValueError("Session number must be between 1 and 100.")
    if category in {"guided_instructions", "other"} and not (programme or planet or nakshatra):
        raise ValueError("This asset needs at least one explicit programme, planet, or Nakshatra mapping.")
    return {
        "category": category,
        "planet": planet or None,
        "programme": programme or None,
        "nakshatra": nakshatra or None,
        "session_number": session_number,
        "activation_family": activation_family or None,
    }


def production_ready(asset: dict, mappings: list[dict]) -> bool:
    """Legacy registry-active state retained for Phase 2 compatibility."""
    return bool(
        asset.get("active")
        and asset.get("verification_status") == "verified"
        and not asset.get("is_duplicate")
        and any(m.get("approval_status") == "approved" for m in mappings)
    )


def programme_assembly_ready(asset: dict, mappings: list[dict]) -> bool:
    """Ready means validated audio in verified private R2 plus an approved mapping."""
    return bool(
        production_ready(asset, mappings)
        and asset.get("audio_validation_status") == "valid"
        and asset.get("storage_provider") == "r2"
        and asset.get("storage_status") == "verified"
        and asset.get("storage_object_key")
        and asset.get("storage_bucket")
        and asset.get("sha256_checksum")
        and isinstance(asset.get("duration_seconds"), (int, float))
        and not isinstance(asset.get("duration_seconds"), bool)
        and asset.get("duration_seconds") > 0
    )
