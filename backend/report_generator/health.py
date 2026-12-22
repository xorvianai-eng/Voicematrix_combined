from .physical import generate_physical_report
from .emotional import generate_emotional_report
from .biomarker import generate_biomarker_report


def generate_health_reports(scan: dict, client_info: dict = None) -> dict:
    """Generate all three V3 health reports from a V3 scan result."""
    return {
        "physical": generate_physical_report(scan, client_info),
        "emotional": generate_emotional_report(scan, client_info),
        "blood": generate_biomarker_report(scan, client_info),
    }


__all__ = [
    "generate_physical_report",
    "generate_emotional_report",
    "generate_biomarker_report",
    "generate_health_reports",
]