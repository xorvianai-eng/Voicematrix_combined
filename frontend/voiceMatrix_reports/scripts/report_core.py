#!/usr/bin/env python3
"""VoiceMatrix common report contract and source-output adapters.

The adapters preserve generator outputs. They do not rescore, repair statuses, or
reconcile source discrepancies. Visualization percentages are explicitly separate
from source scores and raw hits. No customer data is included in this module.
"""
from __future__ import annotations

import copy
import re
from typing import Any, Iterable

SCHEMA_VERSION = 2
REPORT_TYPES = ("career", "money", "relationship", "planetary", "emotional", "physical", "biomarker")
ASTRO_STATUSES = ("EXALTED", "NORMAL", "WEAK", "MALEFIC", "INACTIVE")
PLANET_STATUSES = ("EXALTED", "NORMAL", "AFFLICTED", "WEAK", "DEPLETED")
WELLNESS_STATUSES = ("hyperactive", "high", "normal", "low", "weak", "missing", "not_reached")
ASTRO_COLORS = {"EXALTED": "#82c8a0", "NORMAL": "#78b9d0", "WEAK": "#e6bd58", "MALEFIC": "#df8b78", "INACTIVE": "#68716d"}
PLANET_COLORS = {**ASTRO_COLORS, "AFFLICTED": "#d9a05b", "DEPLETED": "#68716d"}
WELLNESS_COLORS = {
    "hyperactive": "#df8b78", "high": "#82c8a0", "normal": "#78b9d0", "low": "#e6bd58",
    "weak": "#d9a05b", "missing": "#9c91c7", "not_reached": "#68716d",
}
STATUS_NAMES = {
    "hyperactive": "Over-engaged", "high": "Strong", "normal": "Balanced", "low": "Monitor",
    "weak": "Needs support", "missing": "Not detected", "not_reached": "Not reached",
    "EXALTED": "Exalted", "NORMAL": "Normal", "WEAK": "Weak", "MALEFIC": "Malefic",
    "INACTIVE": "Inactive", "AFFLICTED": "Afflicted", "DEPLETED": "Depleted",
}


class ReportContractError(ValueError):
    """Raised when a source output cannot be represented safely."""


def _required(mapping: dict, key: str, path: str = "source") -> Any:
    if not isinstance(mapping, dict) or key not in mapping:
        raise ReportContractError(f"{path}.{key} is required")
    return mapping[key]


def _number(value: Any, path: str, allow_none: bool = False) -> float | int | None:
    if value is None and allow_none:
        return None
    if isinstance(value, bool) or not isinstance(value, (int, float)) or not 0 <= value <= 100:
        raise ReportContractError(f"{path} must be a number from 0 to 100" + (" or null" if allow_none else ""))
    return value


def _percent_text(value: float | int | None) -> str:
    return "N/A" if value is None else f"{value:g}%"


def _slug(value: str) -> str:
    # Preserve note identity: C and C# must not both collapse to "c".
    normalized = value.lower().replace("#", "-sharp")
    return re.sub(r"[^a-z0-9]+", "-", normalized).strip("-")


def _visual_percent(value: float | int, maximum: float | int) -> float:
    return round(100 * value / maximum, 1) if maximum else 0


def relative_hit_metrics(hit_counts: dict[str, int], keys: Iterable[str]) -> dict[str, Any]:
    """Reproduce the shared relative-hit arithmetic without assigning statuses.

    This utility is available for generator refactors. The adapters below never call
    it to overwrite an existing report. Hits must be non-negative integers.
    """
    keys = list(keys)
    if not keys:
        raise ReportContractError("relative_hit_metrics requires at least one key")
    hits = {}
    for key in keys:
        value = hit_counts.get(key, 0)
        if isinstance(value, bool) or not isinstance(value, int) or value < 0:
            raise ReportContractError(f"hits for {key} must be a non-negative integer")
        hits[key] = value
    maximum = max(hits.values(), default=0)
    average = sum(hits.values()) / len(keys) if sum(hits.values()) else 0
    return {
        "hits": hits,
        "maxHits": maximum,
        "averageHits": average,
        "scores": {key: _visual_percent(value, maximum) for key, value in hits.items()},
    }


def legacy_hit_status(hits: int, average_hits: float) -> str:
    """Document the supplied Career/Money/Relationship branch exactly (no WEAK branch)."""
    if hits == 0:
        return "INACTIVE"
    if hits < average_hits:
        return "MALEFIC"
    if hits < 1.5 * average_hits:
        return "NORMAL"
    return "EXALTED"


def threshold_status(score: float, thresholds: dict[str, dict[str, float]]) -> str:
    """Apply an explicit source threshold map; no implicit cross-report thresholds."""
    for status, limits in thresholds.items():
        if limits["min"] <= score <= limits["max"]:
            return status
    raise ReportContractError(f"score {score} is outside the supplied threshold map")


def _profile(profile: dict) -> dict:
    for key in ("reportId", "name", "ageGender"):
        if not isinstance(profile.get(key), str) or not profile[key].strip():
            raise ReportContractError(f"profile.{key} is required")
    if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_-]{5,63}", profile["reportId"]):
        raise ReportContractError("profile.reportId has an invalid format")
    return {"reportId": profile["reportId"], "name": profile["name"], "ageGender": profile["ageGender"]}


def _presentation(report_type: str) -> dict:
    common = {
        "heroTitle": "Frequency patterns,", "heroAccent": "made visible.",
        "frequencyEyebrow": "THE FREQUENCY FIELD", "frequencyTitle": "Mapped signals.",
        "frequencyAccent": "One source-aware pattern.", "signalColumn": "Signal / interpretation",
        "groupColumn": "Group", "strengthTitle": "Strengths to work with",
        "opportunityTitle": "Opportunities for reflection", "strengthLabel": "SOURCE INTERPRETATION",
        "opportunityLabel": "SOURCE INTERPRETATION", "rankingEyebrow": "RANKED SIGNALS",
        "rankingTitle": "Source rankings,", "rankingAccent": "made comparable.",
        "rankingIntro": "Rankings are reproduced from the source output.",
        "rankingNote": "Interpretive suggestions, not guaranteed outcomes.",
        "timelineEyebrow": "SUGGESTED TIMELINE", "timelineTitle": "From awareness",
        "timelineAccent": "to integration.", "timelineIntro": "A suggested reflection plan, not a prediction or record of completed progress.",
        "milestoneLabel": "SUGGESTED MILESTONE", "sourceDetail": "GENERATOR OUTPUT",
    }
    presentations = {
        "career": {"eyebrow": "CAREER NAKSHATRA · FREQUENCY ANALYSIS", "heroIntro": "Explore professional patterns as an interactive field of frequencies, categories and career alignments.", "overallLabel": "OVERALL SCORE", "signalName": "Nakshatra", "signalPlural": "Nakshatras", "groupName": "category", "groupPlural": "professional categories", "frequencyIntro": "Source scores and statuses remain distinct from visualization controls.", "frameworkLabel": "ASTROLOGICAL INTERPRETATION"},
        "money": {"eyebrow": "MONEY NAKSHATRA · FREQUENCY ANALYSIS", "heroIntro": "Explore the source report's wealth-related frequencies without treating interpretive scores as financial predictions.", "overallLabel": "MONEY SCORE", "signalName": "Nakshatra", "signalPlural": "Nakshatras", "groupName": "category", "groupPlural": "categories", "frequencyIntro": "Money Nakshatra values are interpretive report outputs, not income or investment forecasts.", "frameworkLabel": "ASTROLOGICAL INTERPRETATION"},
        "relationship": {"eyebrow": "RELATIONSHIP NAKSHATRA · FREQUENCY ANALYSIS", "heroIntro": "Explore relationship frequencies and categories while keeping source interpretations separate from personal decisions.", "overallLabel": "RELATIONSHIP SCORE", "signalName": "Nakshatra", "signalPlural": "Nakshatras", "groupName": "category", "groupPlural": "relationship categories", "frequencyIntro": "Relationship values are reflective interpretations, not predictions about any person or relationship.", "frameworkLabel": "ASTROLOGICAL INTERPRETATION"},
        "planetary": {"eyebrow": "PLANETARY · FREQUENCY ANALYSIS", "heroIntro": "Explore nine planetary source scores and statuses in a common three-dimensional report field.", "overallLabel": "OVERALL VITALITY", "signalName": "Planet", "signalPlural": "Planets", "groupName": "system", "groupPlural": "body systems", "frequencyIntro": "Planetary percentages are relative to the strongest source hit count; wellness language is not medical diagnosis.", "frameworkLabel": "ASTROLOGICAL / WELLNESS INTERPRETATION"},
        "emotional": {"eyebrow": "EMOTIONAL WELLNESS · OCTAVE 4", "heroIntro": "Explore raw note hits and V3 voice-engine statuses. Bar heights are visual normalization, not new emotional scores.", "overallLabel": "BALANCED NOTES", "signalName": "Note", "signalPlural": "Notes", "groupName": "chakra", "groupPlural": "chakras", "frequencyIntro": "Each row preserves raw hits and the V3 status. This wellness view is not a psychological assessment or diagnosis.", "frameworkLabel": "WELLNESS INTERPRETATION"},
        "physical": {"eyebrow": "PHYSICAL WELLNESS · OCTAVE 5", "heroIntro": "Explore raw note hits, vocal-range reach and V3 statuses without turning wellness indicators into medical claims.", "overallLabel": "BALANCED NOTES", "signalName": "Note", "signalPlural": "Notes", "groupName": "area", "groupPlural": "support areas", "frequencyIntro": "Physical indicators are for general wellness reflection and do not diagnose disease or measure organ health.", "frameworkLabel": "WELLNESS INTERPRETATION"},
        "biomarker": {"eyebrow": "BIOMARKER INDICATORS · OCTAVE 6", "heroIntro": "Explore category support percentages and note-level source statuses. No single overall biomarker score is invented.", "overallLabel": "CATEGORY REVIEW", "signalName": "Note", "signalPlural": "Notes", "groupName": "category", "groupPlural": "biomarker categories", "frequencyIntro": "Category percentages use supported divided by evaluated markers; unreachable markers are excluded by the source generator.", "frameworkLabel": "WELLNESS INDICATORS"},
    }
    return {**common, **presentations[report_type]}


def _base(report_type: str, generated: dict, profile: dict, source: str, date: str, scan_date: str,
          overall: float | int | None, overall_basis: str, signals: list, groups: list, statuses: list,
          rankings: list | None = None, timeline: list | None = None, strengths: list | None = None,
          opportunities: list | None = None, integrity_issues: list | None = None) -> dict:
    titles = {
        "career": "Career Nakshatra Frequency Analysis", "money": "Money Nakshatra Frequency Analysis",
        "relationship": "Relationship Nakshatra Frequency Analysis", "planetary": "Astro Planetary Frequency Analysis",
        "emotional": "Emotional Wellness Frequency Analysis", "physical": "Physical Wellness Frequency Analysis",
        "biomarker": "Blood Biomarker Wellness Indicators",
    }
    disclaimer = generated.get("disclaimer") or (
        "Astrological and frequency interpretations are provided for reflection, not as scientific measurements or guaranteed outcomes."
        if report_type in {"career", "money", "relationship", "planetary"}
        else "This is a voice-based wellness indicator, not a medical test or diagnosis. For any health concern, speak with a qualified doctor."
    )
    return {
        "schemaVersion": SCHEMA_VERSION, "reportType": report_type,
        "meta": {"title": generated.get("report_title") or generated.get("title") or titles[report_type], "date": date,
                 "scanDate": scan_date, "overall": overall, "overallBasis": overall_basis, "source": source,
                 "mapped": len(signals), "octave": generated.get("octave"), "disclaimer": disclaimer},
        "profile": _profile(profile), "presentation": _presentation(report_type),
        "statusColors": dict(PLANET_COLORS if report_type == "planetary" else WELLNESS_COLORS if report_type in {"emotional", "physical", "biomarker"} else ASTRO_COLORS),
        "signals": signals, "groups": groups, "statuses": statuses, "rankings": rankings or [],
        "timeline": timeline or [], "strengths": strengths or [], "opportunities": opportunities or [],
        "integrityIssues": copy.deepcopy(integrity_issues or []),
        "disclosures": [disclaimer, "Static report values are not live measurements. Visual bar scaling does not create a new source score."],
    }


def _status_rows(counts: dict, order: Iterable[str], mapped: int) -> list:
    rows = [{"key": key, "name": STATUS_NAMES.get(key, key.replace("_", " ").title()), "count": int(counts.get(key, 0))} for key in order]
    if sum(row["count"] for row in rows) != mapped:
        raise ReportContractError("source status counts do not sum to the mapped signal count")
    return rows


def _signal(item: dict, name_key: str, maximum_hits: float | int = 0) -> dict:
    name = str(_required(item, name_key, "signal"))
    source_score = item.get("score")
    hits = item.get("hits")
    if source_score is not None:
        _number(source_score, f"signal {name} score")
        visual = float(source_score)
        display = _percent_text(source_score)
    elif hits is not None:
        if isinstance(hits, bool) or not isinstance(hits, (int, float)) or hits < 0:
            raise ReportContractError(f"signal {name} hits must be non-negative")
        visual = _visual_percent(hits, maximum_hits)
        display = f"{hits:g} hits"
    else:
        visual = 0
        display = str(item.get("label") or item.get("status") or "Qualitative")
    status = str(_required(item, "status", f"signal {name}"))
    group = str(item.get("category") or "")
    return {
        "id": _slug(name), "name": name, "category": group.lower(), "categoryLabel": group or "Ungrouped",
        "planet": str(item.get("planet") or (f"{name}{item.get('octave', '')}" if hits is not None else "")),
        "score": visual, "sourceScore": source_score, "rawHits": hits, "displayValue": display,
        "status": status, "archetype": str(item.get("archetype") or item.get("label") or "Source signal"),
        "expression": str(item.get("interpretation") or item.get("text") or item.get("golden_rule") or item.get("label") or "See the source report for this signal's interpretation."),
    }


def _group(name: str, short: str, score: float | int | None, interpretation: str, display: str | None = None,
           visual: float | int | None = None, color: str = "#e6bd58") -> dict:
    _number(score, f"group {name} score", allow_none=True)
    return {"id": _slug(short or name), "name": name, "short": short.lower(), "score": visual if visual is not None else (score or 0),
            "sourceScore": score, "displayValue": display or _percent_text(score), "color": color,
            "interpretation": interpretation or "Source category; see the original report for its definition."}


def _insight(item: dict, name: str, source: str, text: str, score: float | int | None = None,
             status: str = "normal", display: str | None = None) -> dict:
    return {"name": name, "score": score, "status": status, "text": text, "source": source,
            "displayValue": display or _percent_text(score)}


def _timeline(rows: list, source: str) -> list:
    output = []
    for index, row in enumerate(rows):
        range_text = row.get("timeline") or row.get("range")
        match = re.search(r"(\d+)\s*[-–]\s*(\d+)", str(range_text))
        if not match:
            raise ReportContractError(f"{source}[{index}] has no parseable day range")
        expectation = str(row.get("expectation") or "")
        title = expectation.split(" - ", 1)[0].title() if expectation else f"Phase {index + 1}"
        expectation_text = expectation.split(" - ", 1)[1] if " - " in expectation else expectation
        output.append({"range": f"Days {match.group(1)}–{match.group(2)}", "start": int(match.group(1)),
                       "end": int(match.group(2)), "title": title, "expectation": expectation_text,
                       "milestone": str(row.get("milestone") or "Suggested reflection milestone")})
    return output


def _astro_groups(analysis: dict, definitions: list) -> list:
    groups = []
    breakdown = analysis.get("category_breakdown") or {}
    for index, (key, value) in enumerate(breakdown.items()):
        definition = definitions[index] if index < len(definitions) else {}
        name = definition.get("name") or key.replace("_", " ").title()
        interpretation = definition.get("description") or definition.get("function") or "Source category score."
        groups.append(_group(name, key, value.get("score"), interpretation,
                             color=("#e6bd58", "#c9a64a", "#78b9d0", "#9c91c7", "#82c8a0")[index % 5]))
    return groups


def _astro_strengths(rows: list, source: str) -> list:
    return [_insight(row, str(row.get("nakshatra") or row.get("planet")), source,
                     str(row.get("interpretation") or row.get("golden_rule") or "Source-identified strength."),
                     row.get("score"), str(row.get("status") or "EXALTED")) for row in rows[:3]]


def _astro_opportunities(rows: list, source: str) -> list:
    return [_insight(row, str(row.get("nakshatra") or row.get("planet")), source,
                     str(row.get("impact") or row.get("when_violated") or "Source-identified area for reflection."),
                     row.get("current_score", row.get("score")), str(row.get("status") or "WEAK")) for row in rows[:3]]


def _adapt_nakshatra(report_type: str, generated: dict, profile: dict, source: str, date: str, scan_date: str,
                     integrity_issues: list | None) -> dict:
    if report_type == "money":
        analysis = _required(generated, "section3_analysis")
        definitions, timeline_rows = [], generated.get("section10_transformation_timeline") or []
        strength_rows = (analysis.get("classification") or {}).get("exalted") or []
        concern_rows = (generated.get("section4_areas_of_concern") or {}).get("priority_list") or []
        overall_basis = "Mean of the source Money Nakshatra scores"
        strengths_source = "section3_analysis.classification.exalted"
        concerns_source = "section4_areas_of_concern.priority_list"
    else:
        analysis = _required(generated, "section4_analysis")
        definitions = generated.get("section2_categories") or []
        if report_type == "career":
            timeline_rows = generated.get("section14_transformation_timeline") or []
            strength_rows = (generated.get("section8_superpowers") or {}).get("list") or []
            concern_rows = (generated.get("section5_areas_of_concern") or {}).get("priority_list") or []
            overall_basis = "Overall value supplied by the Career generator"
            strengths_source = "section8_superpowers.list"
            concerns_source = "section5_areas_of_concern.priority_list"
        else:
            timeline_rows = generated.get("section12_transformation_timeline") or []
            strength_rows = (generated.get("section9_superpowers") or {}).get("list") or []
            concern_rows = (generated.get("section5_areas_of_concern") or {}).get("priority_list") or []
            overall_basis = "Mean of the source Relationship Nakshatra scores"
            strengths_source = "section9_superpowers.list"
            concerns_source = "section5_areas_of_concern.priority_list"
    source_rows = _required(analysis, "status_map", "analysis")
    signals = [_signal(row, "nakshatra") for row in source_rows]
    groups = [] if report_type == "money" else _astro_groups(analysis, definitions)
    statuses = _status_rows(_required(analysis, "status_breakdown", "analysis"), ASTRO_STATUSES, len(signals))
    overall = _number(_required(analysis, "overall_score", "analysis"), "analysis.overall_score")
    rankings = []
    if report_type == "career":
        recommendation = generated.get("section9_career_recommendations") or {}
        for row in recommendation.get("top_5_careers") or []:
            value = row.get("match", row.get("score"))
            if value is not None:
                rankings.append({"name": str(row.get("name") or row.get("career")), "field": str(row.get("field") or "Source recommendation"),
                                 "score": value, "displayValue": _percent_text(value)})
    return _base(report_type, generated, profile, source, date, scan_date, overall, overall_basis, signals, groups,
                 statuses, rankings, _timeline(timeline_rows, "transformation_timeline"),
                 _astro_strengths(strength_rows, strengths_source), _astro_opportunities(concern_rows, concerns_source),
                 integrity_issues)


def _adapt_planetary(generated: dict, profile: dict, source: str, date: str, scan_date: str,
                     integrity_issues: list | None) -> dict:
    summary = _required(generated, "executive_summary")
    rows = _required(generated, "profile_at_a_glance")
    signals = [_signal({**row, "planet": row.get("planet"), "archetype": "Planetary frequency",
                        "interpretation": f"Source body-area reference: {row.get('key_body_areas', 'See detailed source output.')}"}, "planet") for row in rows]
    raw_counts = _required(summary, "planetary_health_summary", "executive_summary")
    counts = {key.upper(): value for key, value in raw_counts.items()}
    statuses = _status_rows(counts, PLANET_STATUSES, len(signals))
    strongest = summary.get("strongest_planets") or []
    weakest = summary.get("most_afflicted_planets") or []
    by_name = {row["planet"]: row for row in rows}
    strengths = [_insight(row, row["planet"], "executive_summary.strongest_planets",
                          f"Source strength reference: {row.get('body_areas', 'See source output.')}", row.get("score"),
                          by_name.get(row["planet"], {}).get("status", "EXALTED")) for row in strongest[:3] if row.get("planet") in by_name]
    opportunities = [_insight(row, row["planet"], "executive_summary.most_afflicted_planets",
                              f"Source area for wellness reflection: {row.get('body_areas', 'See source output.')}", row.get("score"),
                              by_name.get(row["planet"], {}).get("status", "WEAK")) for row in weakest[:3] if row.get("planet") in by_name]
    return _base("planetary", generated, profile, source, date, scan_date,
                 _number(_required(summary, "overall_score", "executive_summary"), "executive_summary.overall_score"),
                 "Mean of nonzero planetary percentages in the supplied generator", signals, [], statuses,
                 strengths=strengths, opportunities=opportunities, integrity_issues=integrity_issues)


def _wellness_signals(generated: dict) -> list:
    notes = _required(generated, "notes")
    maximum = max((row.get("hits", 0) for row in notes), default=0)
    return [_signal({**row, "octave": generated.get("octave", "")}, "note", maximum) for row in notes]


def _note_insight(row: dict, name: str, source: str, text: str, notes: dict) -> dict:
    note = row.get("note")
    source_note = notes.get(note, {})
    return _insight(row, name, source, text, None, source_note.get("status", "normal"),
                    f"{source_note.get('hits', 'N/A')} hits" if source_note else "N/A")


def _adapt_wellness(report_type: str, generated: dict, profile: dict, source: str, date: str, scan_date: str,
                    integrity_issues: list | None) -> dict:
    signals = _wellness_signals(generated)
    notes = {row["note"]: row for row in generated["notes"]}
    statuses = _status_rows(_required(generated, "status_counts"), WELLNESS_STATUSES, len(signals))
    groups, strengths, opportunities = [], [], []
    if report_type == "emotional":
        overall = generated.get("overall", {}).get("balance_percent")
        overall_basis = "Balanced normal/high notes divided by 12, as supplied"
        for row in generated.get("chakras", {}).get("chakras", []):
            groups.append(_group(row["chakra"], row["chakra"], None,
                                 f"{row['chakra']} · {row['note']}{generated.get('octave', '')} · {row['label']}. Source display percentage is not a diagnosis.",
                                 row["label"], row.get("percent", 0), "#9c91c7"))
            signal = next((s for s in signals if s["name"] == row["note"]), None)
            if signal:
                signal["category"] = row["chakra"].lower()
                signal["categoryLabel"] = row["chakra"]
        strengths = [_note_insight(row, row["note"], "positive_traits.by_note", "; ".join(row.get("traits") or []) or "Source positive traits.", notes)
                     for row in generated.get("positive_traits", {}).get("by_note", [])[:3]]
        opportunities = [_note_insight(row, row["note"], row.get("source") or "patterns_to_work_on.by_note",
                                       "; ".join(row.get("patterns") or []) or "Source patterns for reflection.", notes)
                         for row in generated.get("patterns_to_work_on", {}).get("by_note", [])[:3]]
    elif report_type == "physical":
        overall = generated.get("overall", {}).get("balance_percent")
        overall_basis = "Balanced normal/high notes divided by reached notes, as supplied"
        immune = generated.get("immunity_support", {}).get("areas", [])
        strengths = [_note_insight(row, row["area"], "immunity_support.areas", f"Source state: {row['state']}; {row['label']}.", notes)
                     for row in immune if row.get("state") == "supported"][:3]
        opportunities = [_note_insight(row, row["note"], "areas_to_support.by_note", "; ".join(row.get("body_areas") or []) or row.get("label", "Area to support"), notes)
                         for row in generated.get("areas_to_support", {}).get("by_note", [])[:3]]
    else:
        overall = None
        overall_basis = "No overall biomarker score supplied; category percentages are shown separately"
        for row in generated.get("categories", []):
            groups.append(_group(row["category"], row["category"], row.get("percent"), row.get("suggestion") or "Source biomarker category.",
                                 _percent_text(row.get("percent")), row.get("percent") or 0,
                                 "#78b9d0" if (row.get("percent") or 0) >= 50 else "#e6bd58"))
        supported = sorted((row for row in generated.get("categories", []) if row.get("percent") is not None),
                           key=lambda row: row["percent"], reverse=True)
        strengths = [_insight(row, row["category"], "categories", row.get("suggestion") or "Supported source category.",
                              row["percent"], "normal", f"{row['supported']} supported · {row['monitor']} monitor") for row in supported[:3]]
        attention = [row for row in generated.get("categories", []) if row.get("markers_to_monitor")]
        opportunities = [_insight(row, row["category"], "categories.markers_to_monitor",
                                  "; ".join(row["markers_to_monitor"][:5]), row.get("percent"), "low",
                                  f"{row['monitor']} to monitor · {row['not_reached']} not reached") for row in attention[:3]]
    return _base(report_type, generated, profile, source, date, scan_date,
                 _number(overall, "overall.balance_percent", allow_none=True), overall_basis,
                 signals, groups, statuses, strengths=strengths, opportunities=opportunities,
                 integrity_issues=integrity_issues)


def arithmetic_audit(document: dict) -> list:
    """Return visible issues only; never change the source overall or signal values."""
    overall = document["meta"]["overall"]
    source_scores = [row["sourceScore"] for row in document["signals"] if row.get("sourceScore") is not None]
    if overall is None or len(source_scores) != len(document["signals"]) or not source_scores:
        return []
    mean = round(sum(source_scores) / len(source_scores), 2)
    if abs(mean - overall) <= 0.11:
        return []
    return [{
        "item": "Overall score arithmetic", "original": _percent_text(overall),
        "source": "meta.overall and signals[].sourceScore in the supplied generator output",
        "conflict": f"The {len(source_scores)} source signal scores average {mean:g}% ({round(mean, 1):g}% to one decimal), not {_percent_text(overall)}.",
        "clarification": "Confirm the intended source inputs and generator version. The adapter has not replaced either value.",
    }]


def validate_common_report(document: dict) -> dict:
    """Validate the portable v2 contract without imposing Career cardinalities."""
    if document.get("schemaVersion") != SCHEMA_VERSION or document.get("reportType") not in REPORT_TYPES:
        raise ReportContractError("unsupported common report schema or reportType")
    meta, profile = document.get("meta"), document.get("profile")
    if not isinstance(meta, dict) or not isinstance(profile, dict):
        raise ReportContractError("meta and profile are required")
    _profile(profile)
    for key in ("title", "date", "scanDate", "source", "overallBasis", "disclaimer"):
        if not isinstance(meta.get(key), str) or not meta[key].strip():
            raise ReportContractError(f"meta.{key} is required")
    _number(meta.get("overall"), "meta.overall", allow_none=True)
    signals = document.get("signals")
    if not isinstance(signals, list) or not 1 <= len(signals) <= 100 or meta.get("mapped") != len(signals):
        raise ReportContractError("signals must contain 1–100 rows and match meta.mapped")
    ids = set()
    for row in signals:
        if row["id"] in ids:
            raise ReportContractError(f"duplicate signal id: {row['id']}")
        ids.add(row["id"])
        _number(row["score"], f"signal {row['id']} visualization score")
        _number(row.get("sourceScore"), f"signal {row['id']} sourceScore", allow_none=True)
        if row["status"] not in document["statusColors"]:
            raise ReportContractError(f"signal {row['id']} has no status color")
        if not isinstance(row.get("displayValue"), str) or not row["displayValue"]:
            raise ReportContractError(f"signal {row['id']} displayValue is required")
    statuses = document.get("statuses") or []
    if sum(row.get("count", -1) for row in statuses) != len(signals):
        raise ReportContractError("status counts must sum to meta.mapped")
    status_keys = {row["key"] for row in statuses}
    if any(row["status"] not in status_keys for row in signals):
        raise ReportContractError("every signal status must have a status row")
    group_ids = set()
    for row in document.get("groups") or []:
        if row["short"] in group_ids:
            raise ReportContractError(f"duplicate group short name: {row['short']}")
        group_ids.add(row["short"])
        _number(row["score"], f"group {row['short']} visualization score")
        _number(row.get("sourceScore"), f"group {row['short']} sourceScore", allow_none=True)
    previous_end = 0
    for row in document.get("timeline") or []:
        if row["start"] != previous_end + 1 or row["end"] < row["start"]:
            raise ReportContractError("timeline phases must be contiguous from day 1")
        previous_end = row["end"]
    return document


def adapt_report(report_type: str, generated: dict, *, profile: dict, source: str, date: str, scan_date: str,
                 integrity_issues: list | None = None, include_arithmetic_audit: bool = True) -> dict:
    """Convert one supplied generator result into the common visualization contract.

    `profile`, `source`, `date`, and `scan_date` are explicit because several source
    generators do not include cover metadata in their returned dictionaries.
    """
    if report_type not in REPORT_TYPES:
        raise ReportContractError(f"unsupported reportType: {report_type}")
    if not isinstance(generated, dict):
        raise ReportContractError("generated report must be a dictionary")
    if report_type in {"career", "money", "relationship"}:
        document = _adapt_nakshatra(report_type, generated, profile, source, date, scan_date, integrity_issues)
    elif report_type == "planetary":
        document = _adapt_planetary(generated, profile, source, date, scan_date, integrity_issues)
    else:
        document = _adapt_wellness(report_type, generated, profile, source, date, scan_date, integrity_issues)
    if include_arithmetic_audit:
        document["integrityIssues"].extend(arithmetic_audit(document))
    return validate_common_report(document)
