"""Offline Phase 3 acceptance tests using real report generation and fake persistence."""

import asyncio
import copy
import sys
from pathlib import Path

from bson import ObjectId
from fastapi import FastAPI
from fastapi.testclient import TestClient

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from astro import _planet_hits  # noqa: E402
from report_generator.full_planet import full_planet  # noqa: E402
from sound_therapy.migrations import apply_sound_therapy_migrations  # noqa: E402
from sound_therapy.recommendation import ProgrammeRecommendationService, RecommendationError  # noqa: E402
from sound_therapy.recommendation_migrations import apply_programme_recommendation_migrations  # noqa: E402
from sound_therapy.recommendation_models import EligibilityRuleSetInput, ReviewInput  # noqa: E402
from sound_therapy.report_analysis import ReportAnalysisError, ReportNotFound  # noqa: E402
from tests.test_sound_therapy_phase2 import FakeDB  # noqa: E402

NOTES = ["C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B"]
PLANET_ORDER = ["sun", "moon", "mars", "mercury", "jupiter", "venus", "saturn"]
NOTE_FOR = {"sun": "C", "moon": "G#", "mars": "D", "mercury": "G", "jupiter": "F", "venus": "A", "saturn": "D#", "rahu": "C#", "ketu": "C#"}


def run(coro):
    return asyncio.run(coro)


def make_case(count=3):
    db = FakeDB()
    run(apply_sound_therapy_migrations(db))
    run(apply_programme_recommendation_migrations(db))
    user_id = ObjectId()
    run(db.users.insert_one({"_id": user_id, "email": "report-owner@example.test", "name": "Report Owner", "tenant_id": "default"}))
    note_hits = {note: 10 for note in NOTES}
    for index, planet in enumerate(PLANET_ORDER[:count]):
        note_hits[NOTE_FOR[planet]] = 0 if index % 2 == 0 else 5
    grid = {"4": [{"note": note, "hits": 10} for note in NOTES],
            "5": [{"note": note, "hits": note_hits[note]} for note in NOTES],
            "6": [{"note": note, "hits": 10} for note in NOTES]}
    scan_id = ObjectId()
    run(db.scans.insert_one({"_id": scan_id, "user_id": str(user_id), "grid": grid, "created_at": "2026-12-27T10:00:00Z"}))
    hits = _planet_hits(grid)
    report = full_planet(hits, {"client_name": "Report Owner", "report_id": "VMREALTEST01", "scan_date": "2026-12-27 10:00"})
    report_id = ObjectId()
    run(db.astro_reports.insert_one({
        "_id": report_id, "user_id": str(user_id), "scan_id": str(scan_id), "type": "planetary",
        "report": report, "created_at": "2026-12-27T10:00:00Z",
    }))
    actor = {"_id": user_id, "email": "report-owner@example.test", "tenant_id": "default", "role": "user"}
    admin = {"_id": ObjectId(), "email": "admin@example.test", "tenant_id": "default", "role": "admin"}
    return db, ProgrammeRecommendationService(db), str(report_id), actor, admin


def process_for(count):
    db, service, report_id, actor, admin = make_case(count)
    result = run(service.process(report_id=report_id, scan_id=None, actor=actor))
    return db, service, result, actor, admin, report_id


def test_three_qualifying_planets_prarambh():
    _, _, result, _, _, _ = process_for(3)
    assert result["qualifying_count"] == 3
    assert result["programme_code"] == "prarambh"
    assert result["rule"]["rule_key"] == "count_3"
    assert result["status"] == "incomplete"  # no registry assets in this fixture


def test_five_qualifying_planets_shakti():
    _, _, result, _, _, _ = process_for(5)
    assert result["qualifying_count"] == 5
    assert result["programme_code"] == "shakti"
    assert result["rule"]["rule_key"] == "count_5"


def test_six_qualifying_planets_manual_overlap_review():
    _, _, result, _, _, _ = process_for(6)
    assert result["qualifying_count"] == 6
    assert result["programme_code"] is None
    assert result["status"] == "manual_review"
    assert "overlap" in result["rule"]["review_reason"].lower()


def test_seven_qualifying_planets_siddhi():
    _, _, result, _, _, _ = process_for(7)
    assert result["qualifying_count"] == 7
    assert result["programme_code"] == "siddhi"
    assert result["rule"]["rule_key"] == "count_7_9"


def test_one_qualifying_planet_requires_review():
    _, _, result, _, _, _ = process_for(1)
    assert result["qualifying_count"] == 1 and result["status"] == "manual_review"
    assert result["programme_code"] is None


def test_two_qualifying_planets_require_review():
    _, _, result, _, _, _ = process_for(2)
    assert result["qualifying_count"] == 2 and result["status"] == "manual_review"


def test_four_qualifying_planets_require_review():
    _, _, result, _, _, _ = process_for(4)
    assert result["qualifying_count"] == 4 and result["status"] == "manual_review"


def test_zero_qualifying_planets_no_recommendation():
    _, _, result, _, _, _ = process_for(0)
    assert result["qualifying_count"] == 0
    assert result["status"] == "no_recommendation"
    assert result["programme_code"] is None


def test_missing_audio_mapping_marks_recommendation_incomplete():
    _, _, result, _, _, _ = process_for(3)
    assert result["validation_status"] == "incomplete"
    assert len(result["missing_mappings"]) > 0
    assert any(row["status"] == "missing_mapping" for row in result["missing_mappings"])


def r2_fixture_fields(asset_id):
    """Storage-shaped fixtures only; these are not real R2 verification evidence."""
    return {
        "audio_validation_status": "valid", "storage_provider": "r2",
        "storage_bucket": "fixture-private-bucket", "storage_status": "verified",
        "storage_object_key": f"fixtures/{asset_id}/audio.mp3",
        "sha256_checksum": f"fixture-sha256-{asset_id}", "duration_seconds": 60,
    }


def add_raw_asset(db, planet, category, programme, state):
    asset_id = f"asset-{state}-{planet}-{category}"
    run(db.audio_assets.insert_one({
        "asset_id": asset_id, "tenant_id": "default", "filename": f"{state}-{planet}.mp3",
        "verification_status": "unverified" if state == "unverified" else "verified",
        "active": state == "active", "is_duplicate": False, "version": 3,
        **r2_fixture_fields(asset_id),
    }))
    run(db.audio_asset_mappings.insert_one({
        "mapping_id": f"mapping-{asset_id}", "asset_id": asset_id, "tenant_id": "default",
        "category": category, "planet": planet, "programme": programme,
        "approval_status": "approved", "created_at": "2026-12-27T10:00:00Z",
    }))
    return asset_id


def test_inactive_audio_asset_is_itemised():
    db, service, report_id, actor, _ = make_case(3)
    asset_id = add_raw_asset(db, "sun", "planetary_sound", "prarambh", "inactive")
    result = run(service.process(report_id=report_id, scan_id=None, actor=actor))
    assert any(i["status"] == "inactive_asset" and i["asset_id"] == asset_id for i in result["validation_issues"])


def test_unverified_audio_asset_is_itemised():
    db, service, report_id, actor, _ = make_case(3)
    asset_id = add_raw_asset(db, "sun", "planetary_sound", "prarambh", "unverified")
    result = run(service.process(report_id=report_id, scan_id=None, actor=actor))
    assert any(i["status"] == "unverified_asset" and i["asset_id"] == asset_id for i in result["validation_issues"])


def test_invalid_report_is_not_processed():
    _, service, _, actor, _ = make_case(3)
    try:
        run(service.process(report_id=str(ObjectId()), scan_id=None, actor=actor))
        assert False
    except ReportNotFound:
        pass


def test_incomplete_report_is_rejected():
    db, service, report_id, actor, _ = make_case(3)
    report = db.astro_reports.rows[0]
    report["report"]["detailed_planets"] = []
    try:
        run(service.process(report_id=report_id, scan_id=None, actor=actor))
        assert False
    except ReportAnalysisError as exc:
        assert "incomplete" in str(exc)


def test_duplicate_processing_is_idempotent_and_report_unchanged():
    db, service, report_id, actor, _ = make_case(3)
    before = copy.deepcopy(db.astro_reports.rows[0])
    first = run(service.process(report_id=report_id, scan_id=None, actor=actor))
    second = run(service.process(report_id=report_id, scan_id=None, actor=actor))
    assert first["recommendation_id"] == second["recommendation_id"]
    assert second["deduplicated"] is True
    assert len(db.programme_recommendations.rows) == 1
    assert db.astro_reports.rows[0] == before


def test_cross_customer_processing_and_reading_are_denied():
    db, service, result, _, _, _ = process_for(3)
    other = {"_id": ObjectId(), "email": "other@example.test", "tenant_id": "default", "role": "user"}
    run(db.users.insert_one({"_id": other["_id"], "email": other["email"], "tenant_id": "default"}))
    try:
        run(service.process(report_id=result["source_report_id"], scan_id=None, actor=other))
        assert False
    except ReportNotFound:
        pass
    try:
        run(service.customer_view(other, result["recommendation_id"]))
        assert False
    except ReportNotFound:
        pass


def test_admin_manual_override_requires_reason_and_reevaluation():
    db, service, result, _, admin, _ = process_for(3)
    changed = run(service.review("default", result["recommendation_id"], ReviewInput(
        action="override", programme_code="shakti", reason="Approved programme correction",
    ), admin))
    assert changed["programme_code"] == "shakti"
    assert changed["review_status"] == "overridden"
    assert changed["status"] == "incomplete"
    assert changed["validation_status"] == "requires_re_evaluation"
    history = run(service.history("default", result["recommendation_id"]))
    assert history[0]["reason"] == "Approved programme correction"
    assert db.recommendation_audit_logs.rows[-1]["action"] == "review_override"


def test_reevaluation_after_mapping_correction_creates_revision():
    db, service, result, _, admin, _ = process_for(3)
    before = len(result["missing_mappings"])
    add_raw_asset(db, "sun", "planetary_sound", "prarambh", "active")
    revised = run(service.reevaluate("default", result["recommendation_id"], admin))
    assert revised["revision"] == 2
    assert revised["previous_recommendation_id"] == result["recommendation_id"]
    assert len(revised["missing_mappings"]) == before - 1
    old = run(service.detail("default", result["recommendation_id"]))
    assert old["status"] == "superseded"
    assert old["superseded_by"] == revised["recommendation_id"]


def add_core_asset(db, session):
    asset_id = f"core-session-{session}"
    run(db.audio_assets.insert_one({
        "asset_id": asset_id, "tenant_id": "default", "filename": f"core-{session}.mp3",
        "verification_status": "verified", "active": True, "is_duplicate": False, "version": 1,
        **r2_fixture_fields(asset_id),
    }))
    run(db.audio_asset_mappings.insert_one({
        "mapping_id": f"mapping-{asset_id}", "asset_id": asset_id, "tenant_id": "default",
        "category": "core_session", "programme": "prarambh", "session_number": session,
        "approval_status": "approved", "created_at": "2026-12-27T10:00:00Z",
    }))


def test_complete_assets_admin_approval_and_customer_preview():
    db, service, report_id, actor, admin = make_case(3)
    for planet in ("sun", "moon", "mars"):
        for category in ("planetary_sound", "diet_plan", "beej_mantra"):
            add_raw_asset(db, planet, category, "prarambh", "active")
    add_core_asset(db, 1)
    add_core_asset(db, 2)
    result = run(service.process(report_id=report_id, scan_id=None, actor=actor))
    assert result["status"] == "ready"
    assert result["validation_status"] == "complete"
    assert result["matched_count"] == 11
    approved = run(service.review("default", result["recommendation_id"], ReviewInput(action="approve"), admin))
    assert approved["status"] == "approved" and approved["review_status"] == "approved"
    preview = run(service.customer_view(actor, result["recommendation_id"]))
    assert preview["programme"]["name"] == "Prarambh"
    assert preview["programme"]["duration_days"] == 30
    assert preview["pricing"]["available"] is False
    assert preview["checkout_enabled"] is False and preview["programme_active"] is False
    assert all("hits" not in finding for finding in preview["findings"])


def test_incomplete_asset_validation_cannot_be_admin_approved():
    db, service, result, _, admin, _ = process_for(3)
    try:
        run(service.review("default", result["recommendation_id"], ReviewInput(action="approve"), admin))
        assert False
    except RecommendationError as exc:
        assert "complete" in str(exc)


def test_admin_can_explicitly_configure_overlap_rule_with_audit():
    db, service, report_id, actor, admin = make_case(6)
    rules = run(service.active_rules("default"))
    for rule in rules:
        if rule["rule_key"] == "count_6_overlap":
            rule.update({"outcome": "programme", "programme_code": "shakti", "review_reason": None})
    updated = run(service.update_rules("default", EligibilityRuleSetInput(
        rules=rules, reason="Administrator resolved six-planet overlap as Shakti",
    ), admin))
    assert all(rule["version"] == 2 for rule in updated)
    result = run(service.process(report_id=report_id, scan_id=None, actor=actor))
    assert result["programme_code"] == "shakti"
    assert result["rule"]["version"] == 2
    assert any(row["action"] == "eligibility_rules_updated" for row in db.recommendation_audit_logs.rows)


def test_rule_overlap_or_coverage_gap_is_rejected():
    _, service, _, _, admin = make_case(3)
    rules = run(service.active_rules("default"))
    rules.append({**rules[2], "rule_key": "accidental_overlap"})
    try:
        EligibilityRuleSetInput(rules=rules, reason="Invalid overlap test")
        assert False
    except ValueError as exc:
        assert "overlap" in str(exc)


def test_phase_3_has_no_forbidden_later_phase_routes():
    from sound_therapy.recommendation_api import router
    paths = [route.path for route in router.routes]
    forbidden = ("playlist", "streaming", "checkout", "notification", "activation", "checkin")
    assert all(not any(word in path for word in forbidden) for path in paths)


def test_phase_3_migration_is_repeatable_without_duplicate_defaults():
    db = FakeDB()
    first = run(apply_programme_recommendation_migrations(db))
    second = run(apply_programme_recommendation_migrations(db))
    assert len(first["created_collections"]) == 7
    assert second["created_collections"] == []
    assert len(db.programme_definitions.rows) == 3
    assert len(db.programme_eligibility_rules.rows) == 7
    assert len(db.schema_migrations.rows) == 1


def test_recommendation_admin_api_rejects_non_admin():
    from auth import get_current_user
    from sound_therapy.recommendation_api import get_recommendations, router
    db, service, _, _, _ = make_case(3)
    current = {"_id": ObjectId(), "email": "user@example.test", "tenant_id": "default", "role": "user"}
    app = FastAPI()
    app.include_router(router)
    app.dependency_overrides[get_current_user] = lambda: current
    app.dependency_overrides[get_recommendations] = lambda: service
    client = TestClient(app)
    assert client.get("/admin/sound-therapy/recommendations").status_code == 403
    current["role"] = "admin"
    allowed = client.get("/admin/sound-therapy/eligibility-rules")
    assert allowed.status_code == 200 and len(allowed.json()["items"]) == 7


def test_correction_request_and_rejection_are_recorded():
    db, service, result, _, admin, _ = process_for(3)
    correction = run(service.review("default", result["recommendation_id"], ReviewInput(
        action="request_correction", reason="Confirm the planetary asset mapping",
    ), admin))
    assert correction["status"] == "correction_requested"
    rejected = run(service.review("default", result["recommendation_id"], ReviewInput(
        action="reject", reason="Report is not eligible for this programme cycle",
    ), admin))
    assert rejected["status"] == "rejected" and rejected["review_status"] == "rejected"
    assert len(run(service.history("default", result["recommendation_id"]))) == 2
