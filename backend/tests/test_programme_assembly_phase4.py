"""Offline Phase 4 tests using real report generation and registry-shaped fixtures."""

import sys
from pathlib import Path

import pytest
from bson import ObjectId
from fastapi import FastAPI
from fastapi.testclient import TestClient

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from sound_therapy.assembly import AssemblyError, ProgrammeAssemblyService  # noqa: E402
from sound_therapy.assembly_migrations import COLLECTIONS, apply_programme_assembly_migrations  # noqa: E402
from sound_therapy.assembly_models import (  # noqa: E402
    ListeningRuleInput, ListeningRuleSetInput, ProgrammeReviewInput,
)
from sound_therapy.constants import NAKSHATRAS  # noqa: E402
from sound_therapy.recommendation import ProgrammeRecommendationService  # noqa: E402
from sound_therapy.recommendation_constants import PROGRAMME_BY_CODE  # noqa: E402
from sound_therapy.recommendation_models import ReviewInput  # noqa: E402
from tests.test_programme_recommendation_phase3 import (  # noqa: E402
    PLANET_ORDER, add_core_asset, add_raw_asset, make_case, r2_fixture_fields, run,
)
from tests.test_sound_therapy_phase2 import FakeDB  # noqa: E402

PROGRAMME_FOR_COUNT = {3: "prarambh", 5: "shakti", 7: "siddhi"}
DURATIONS = {
    "planetary_sound": 60, "diet_plan": 120, "beej_mantra": 180,
    "bach_flower": 200, "aroma_oil": 220, "gayatri_mantra": 240,
    "crystal": 260, "rudraksha": 280, "nakshatra_deity": 300,
}


def add_nakshatra_asset(db, nakshatra):
    asset_id = f"asset-active-{nakshatra}-nakshatra_deity"
    run(db.audio_assets.insert_one({
        "asset_id": asset_id, "tenant_id": "default", "filename": f"{nakshatra}-deity.mp3",
        "verification_status": "verified", "active": True, "is_duplicate": False, "version": 2,
        **r2_fixture_fields(asset_id),
    }))
    run(db.audio_asset_mappings.insert_one({
        "mapping_id": f"mapping-{asset_id}", "asset_id": asset_id, "tenant_id": "default",
        "category": "nakshatra_deity", "nakshatra": nakshatra, "programme": "siddhi",
        "approval_status": "approved", "created_at": "2026-12-27T10:00:00Z",
    }))


def prepare_programme(count=3):
    db, recommendations, report_id, actor, admin = make_case(count)
    programme_code = PROGRAMME_FOR_COUNT[count]
    programme = PROGRAMME_BY_CODE[programme_code]
    planets = PLANET_ORDER[:count]
    for planet in planets:
        for category in programme["required_planet_categories"]:
            add_raw_asset(db, planet, category, programme_code, "active")
    for session in range(1, programme["core_sessions"] + 1):
        add_core_asset(db, session) if programme_code == "prarambh" else run(db.audio_assets.insert_one({
            "asset_id": f"core-session-{session}", "tenant_id": "default",
            "filename": f"core-{session}.mp3", "verification_status": "verified",
            "active": True, "is_duplicate": False, "version": 1,
            **r2_fixture_fields(f"core-session-{session}"),
        }))
    if programme_code != "prarambh":
        for session in range(1, programme["core_sessions"] + 1):
            run(db.audio_asset_mappings.insert_one({
                "mapping_id": f"mapping-core-session-{session}", "asset_id": f"core-session-{session}",
                "tenant_id": "default", "category": "core_session", "programme": programme_code,
                "session_number": session, "approval_status": "approved",
                "created_at": "2026-12-27T10:00:00Z",
            }))
    if programme["requires_nakshatra_collection"]:
        for nakshatra in NAKSHATRAS:
            add_nakshatra_asset(db, nakshatra)
    for asset in db.audio_assets.rows:
        mapping = next(row for row in db.audio_asset_mappings.rows if row["asset_id"] == asset["asset_id"])
        category = mapping["category"]
        asset.update({
            "google_drive_file_id": f"private-fixture-{asset['asset_id']}",
            "mime_type": "audio/mpeg", "file_extension": "mp3",
            "duration_seconds": 300 + 60 * ((mapping.get("session_number") or 1) - 1)
            if category == "core_session" else DURATIONS[category],
        })
    recommendation = run(recommendations.process(report_id=report_id, scan_id=None, actor=actor))
    assert recommendation["status"] == "ready"
    run(recommendations.review("default", recommendation["recommendation_id"], ReviewInput(action="approve"), admin))
    assembly = ProgrammeAssemblyService(db)
    return db, assembly, recommendation["recommendation_id"], actor, admin


def configure_rules(service, admin, programme_code="prarambh"):
    programme = PROGRAMME_BY_CODE[programme_code]
    rules = []
    categories = list(programme["required_planet_categories"])
    if programme["requires_nakshatra_collection"]:
        categories.append("nakshatra_deity")
    for category in categories:
        rules.append(ListeningRuleInput(
            category=category, start_day=1, end_day=programme["duration_days"], repeat_every_days=7,
            listening_period="Configured fixture period",
            instructions=f"Administrator-configured fixture instruction for {category}.",
        ))
    for session in range(1, programme["core_sessions"] + 1):
        rules.append(ListeningRuleInput(
            category="core_session", session_number=session, start_day=session, end_day=session,
            repeat_every_days=1, listening_period="Configured core period",
            instructions=f"Administrator-configured fixture instruction for core session {session}.",
        ))
    return run(service.save_rules("default", ListeningRuleSetInput(
        programme_code=programme_code, rules=rules, reason="Configure authorised fixture listening rules",
    ), admin))


def configure_prarambh_rules(service, admin):
    rules = [
        ListeningRuleInput(category="planetary_sound", start_day=1, end_day=30, repeat_every_days=1,
                           listening_period="Morning", instructions="Configured planetary fixture instruction."),
        ListeningRuleInput(category="diet_plan", start_day=1, end_day=30, repeat_every_days=3,
                           listening_period="Midday", instructions="Configured diet fixture instruction."),
        ListeningRuleInput(category="beej_mantra", start_day=1, end_day=30, repeat_every_days=2,
                           listening_period="Evening", instructions="Configured mantra fixture instruction."),
        ListeningRuleInput(category="core_session", session_number=1, start_day=1, end_day=1, repeat_every_days=1,
                           listening_period="Day 1", instructions="Configured first core fixture instruction."),
        ListeningRuleInput(category="core_session", session_number=2, start_day=15, end_day=15, repeat_every_days=1,
                           listening_period="Day 15", instructions="Configured second core fixture instruction."),
    ]
    return run(service.save_rules("default", ListeningRuleSetInput(
        programme_code="prarambh", rules=rules, reason="Fixture administrator schedule configuration",
    ), admin))


def ready_prarambh():
    db, service, recommendation_id, actor, admin = prepare_programme(3)
    configure_prarambh_rules(service, admin)
    result = run(service.assemble("default", recommendation_id, admin))
    assert result["status"] == "ready"
    return db, service, result, actor, admin


def test_correct_planets_core_sessions_sequence_and_duration():
    _, _, result, _, _ = ready_prarambh()
    assert result["track_count"] == 11
    assert [item["category"] for item in result["items"][:3]] == ["planetary_sound"] * 3
    assert [item["planet"] for item in result["items"][:3]] == ["sun", "moon", "mars"]
    assert [item["session_number"] for item in result["items"][3:5]] == [1, 2]
    assert {item["planet"] for item in result["items"] if item["planet"]} == {"sun", "moon", "mars"}
    assert all(item["planet"] not in {"mercury", "jupiter", "venus", "saturn"} for item in result["items"])
    assert result["total_audio_seconds"] == 1740
    assert len(result["source_report"]["sha256"]) == 64
    assert all(item["asset_version"] >= 1 for item in result["items"])


def test_listening_schedule_uses_only_explicit_admin_configuration():
    db, service, result, _, _ = ready_prarambh()
    assert len(result["schedule"]) == 167
    assert result["schedule_day_count"] == 30
    assert result["scheduled_listening_seconds"] > result["total_audio_seconds"]
    first_core = [row for row in result["schedule"] if row["session_number"] == 1]
    second_core = [row for row in result["schedule"] if row["session_number"] == 2]
    assert [row["day"] for row in first_core] == [1]
    assert [row["day"] for row in second_core] == [15]
    assert all(row["instructions"] for row in result["schedule"])
    assert any(row["action"] == "listening_rules_updated" for row in db.programme_assembly_audit_logs.rows)


def test_missing_listening_rules_block_without_assuming_schedule():
    db, service, recommendation_id, _, admin = prepare_programme(3)
    result = run(service.assemble("default", recommendation_id, admin))
    assert result["status"] == "incomplete"
    assert result["track_count"] == 11 and result["schedule"] == []
    missing = [row for row in result["validation_results"] if row["status"] == "missing_listening_rule"]
    assert len(missing) == 5
    assert all("no schedule was assumed" in row["message"] for row in missing)
    with pytest.raises(AssemblyError, match="complete"):
        run(service.review("default", result["programme_id"], ProgrammeReviewInput(action="approve"), admin))


def test_missing_asset_identifies_exact_requirement_and_blocks_approval():
    db, service, recommendation_id, _, admin = prepare_programme(3)
    configure_rules(service, admin)
    removed = next(row for row in db.audio_assets.rows if row["asset_id"] == "asset-active-sun-planetary_sound")
    db.audio_assets.rows.remove(removed)
    result = run(service.assemble("default", recommendation_id, admin))
    assert result["status"] == "incomplete"
    issue = next(row for row in result["validation_results"] if row["status"] == "missing_asset")
    assert issue["asset_id"] == removed["asset_id"]
    assert "sun" in issue["requirement_key"]
    assert all(item["asset_id"] != removed["asset_id"] for item in result["items"])


def test_duplicate_asset_is_never_selected():
    db, service, recommendation_id, _, admin = prepare_programme(3)
    configure_rules(service, admin)
    asset = next(row for row in db.audio_assets.rows if row["asset_id"] == "asset-active-sun-planetary_sound")
    asset["is_duplicate"] = True
    result = run(service.assemble("default", recommendation_id, admin))
    assert result["status"] == "incomplete"
    assert any(row["status"] == "duplicate_asset" for row in result["validation_results"])
    assert all(item["asset_id"] != asset["asset_id"] for item in result["items"])


def test_inactive_unverified_missing_duration_and_invalid_format_are_blocked():
    for field, value, expected in (
        ("active", False, "inactive_asset"),
        ("verification_status", "unverified", "unverified_asset"),
        ("duration_seconds", None, "missing_duration"),
        ("filename", "invalid.txt", "invalid_asset"),
    ):
        db, service, recommendation_id, _, admin = prepare_programme(3)
        configure_rules(service, admin)
        asset = next(row for row in db.audio_assets.rows if row["asset_id"] == "asset-active-sun-planetary_sound")
        asset[field] = value
        if expected == "invalid_asset":
            asset["mime_type"] = "text/plain"
            asset["file_extension"] = ""
        result = run(service.assemble("default", recommendation_id, admin))
        assert result["status"] == "incomplete", expected
        assert any(row["status"] == expected for row in result["validation_results"]), expected


def test_unapproved_and_six_planet_recommendations_cannot_assemble():
    db, recommendations, report_id, actor, admin = make_case(3)
    recommendation = run(recommendations.process(report_id=report_id, scan_id=None, actor=actor))
    service = ProgrammeAssemblyService(db)
    with pytest.raises(AssemblyError, match="approved"):
        run(service.assemble("default", recommendation["recommendation_id"], admin))
    db6, recommendations6, report_id6, actor6, admin6 = make_case(6)
    six = run(recommendations6.process(report_id=report_id6, scan_id=None, actor=actor6))
    assert six["status"] == "manual_review"
    with pytest.raises(AssemblyError, match="approved"):
        run(ProgrammeAssemblyService(db6).assemble("default", six["recommendation_id"], admin6))


def test_idempotent_generation_prevents_duplicate_package_items_and_schedules():
    db, service, result, _, admin = ready_prarambh()
    counts = (len(db.personalised_programmes.rows), len(db.programme_playlist_items.rows), len(db.programme_listening_schedules.rows))
    duplicate = run(service.assemble("default", result["recommendation_id"], admin))
    assert duplicate["deduplicated"] is True
    assert duplicate["programme_id"] == result["programme_id"]
    assert counts == (len(db.personalised_programmes.rows), len(db.programme_playlist_items.rows), len(db.programme_listening_schedules.rows))


def test_regeneration_creates_revision_and_supersedes_previous():
    db, service, first, _, admin = ready_prarambh()
    second = run(service.regenerate("default", first["programme_id"], admin))
    assert second["revision"] == 2 and second["previous_programme_id"] == first["programme_id"]
    assert second["programme_id"] != first["programme_id"]
    old = run(service.detail("default", first["programme_id"]))
    assert old["status"] == "superseded" and old["superseded_by"] == second["programme_id"]
    assert len(db.personalised_programmes.rows) == 2
    assert len(db.programme_generation_history.rows) == 2


def test_administrator_approval_and_audited_rejection():
    db, service, result, _, admin = ready_prarambh()
    approved = run(service.review("default", result["programme_id"], ProgrammeReviewInput(action="approve"), admin))
    assert approved["status"] == "approved" and approved["review_status"] == "approved"
    history = run(service.history("default", result["programme_id"]))
    assert any(row["action"] == "programme_review_approve" for row in history["audits"])
    db2, service2, result2, _, admin2 = ready_prarambh()
    rejected = run(service2.review("default", result2["programme_id"], ProgrammeReviewInput(
        action="reject", reason="Fixture rejection for administrator verification",
    ), admin2))
    assert rejected["status"] == "rejected"
    assert rejected["review_reason"] == "Fixture rejection for administrator verification"


def test_customer_sees_no_unapproved_assets_and_approved_view_is_sanitised():
    _, service, result, actor, admin = ready_prarambh()
    preparing = run(service.customer_view(actor, result["programme_id"]))
    assert preparing["status"] == "preparing" and preparing["items"] == [] and preparing["schedule"] == []
    assert preparing["track_count"] is None
    run(service.review("default", result["programme_id"], ProgrammeReviewInput(action="approve"), admin))
    approved = run(service.customer_view(actor, result["programme_id"]))
    assert approved["status"] == "approved" and len(approved["items"]) == 11
    assert len(approved["schedule"]) == 167
    assert approved["playback_enabled"] is False and approved["programme_active"] is False
    assert approved["progress"]["status"] == "not_tracked"
    rendered = str(approved)
    assert "google_drive" not in rendered and "private-fixture" not in rendered
    assert all("hits" not in item for item in approved["items"])


def test_tenant_and_cross_customer_isolation():
    _, service, result, actor, admin = ready_prarambh()
    other = {"_id": ObjectId(), "email": "other@example.test", "tenant_id": "default", "role": "user"}
    with pytest.raises(AssemblyError, match="not found"):
        run(service.customer_view(other, result["programme_id"]))
    other_admin = {"_id": ObjectId(), "email": "other-admin@example.test", "tenant_id": "tenant-b", "role": "admin"}
    with pytest.raises(AssemblyError, match="not found"):
        run(service.assemble("tenant-b", result["recommendation_id"], other_admin))
    assert run(service.customer_list(other)) == []


def test_asset_version_change_requires_regeneration_before_approval():
    db, service, result, _, admin = ready_prarambh()
    asset = next(row for row in db.audio_assets.rows if row["asset_id"] == result["items"][0]["asset_id"])
    asset["version"] += 1
    with pytest.raises(AssemblyError, match="changed"):
        run(service.review("default", result["programme_id"], ProgrammeReviewInput(action="approve"), admin))
    regenerated = run(service.regenerate("default", result["programme_id"], admin))
    approved = run(service.review("default", regenerated["programme_id"], ProgrammeReviewInput(action="approve"), admin))
    assert approved["status"] == "approved"


def test_listening_ruleset_change_requires_regeneration():
    db, service, result, _, admin = ready_prarambh()
    configure_prarambh_rules(service, admin)
    with pytest.raises(AssemblyError, match="Listening rules changed"):
        run(service.review("default", result["programme_id"], ProgrammeReviewInput(action="approve"), admin))


def test_shakti_and_siddhi_collections_and_core_sessions():
    for count, programme_code, tracks, sessions in ((5, "shakti", 24, 4), (7, "siddhi", 54, 6)):
        db, service, recommendation_id, _, admin = prepare_programme(count)
        configure_rules(service, admin, programme_code)
        result = run(service.assemble("default", recommendation_id, admin))
        assert result["status"] == "ready"
        assert result["programme_code"] == programme_code
        assert result["track_count"] == tracks
        core = [item for item in result["items"] if item["category"] == "core_session"]
        assert [item["session_number"] for item in core] == list(range(1, sessions + 1))
        if programme_code == "shakti":
            assert {item["category"] for item in result["items"]} >= {"bach_flower", "aroma_oil", "gayatri_mantra"}
        else:
            nakshatra = [item for item in result["items"] if item["category"] == "nakshatra_deity"]
            assert len(nakshatra) == 27
            assert {item["nakshatra"] for item in nakshatra} == set(NAKSHATRAS)


def test_listening_rule_validation_rejects_duplicates_and_out_of_range_days():
    with pytest.raises(ValueError, match="own listening rule"):
        ListeningRuleInput(category="core_session", start_day=1, end_day=1, repeat_every_days=1,
                           listening_period="Morning", instructions="Missing session fixture.")
    core = ListeningRuleInput(category="core_session", session_number=1, start_day=1, end_day=1,
                              repeat_every_days=1, listening_period="Morning", instructions="Core fixture.")
    with pytest.raises(ValueError, match="Duplicate"):
        ListeningRuleSetInput(programme_code="prarambh", rules=[core, core], reason="Duplicate fixture")
    with pytest.raises(ValueError, match="30-day"):
        ListeningRuleSetInput(programme_code="prarambh", rules=[ListeningRuleInput(
            category="planetary_sound", start_day=1, end_day=31, repeat_every_days=1,
            listening_period="Morning", instructions="Out-of-range fixture.",
        )], reason="Out-of-range fixture")


def test_phase4_migration_is_repeatable_and_seeds_no_listening_rules():
    db = FakeDB()
    first = run(apply_programme_assembly_migrations(db))
    second = run(apply_programme_assembly_migrations(db))
    assert set(first["created_collections"]) == set(COLLECTIONS)
    assert second["created_collections"] == []
    assert first["listening_rules_seeded"] == 0
    assert db.programme_listening_rules.rows == []
    assert len(db.schema_migrations.rows) == 1


def test_phase4_api_denies_non_admin_and_excludes_later_phase_routes():
    from auth import get_current_user
    from sound_therapy.assembly_api import get_assembly, router
    db = FakeDB()
    service = ProgrammeAssemblyService(db)
    current = {"_id": ObjectId(), "email": "user@example.test", "tenant_id": "default", "role": "user"}
    app = FastAPI()
    app.include_router(router)
    app.dependency_overrides[get_current_user] = lambda: current
    app.dependency_overrides[get_assembly] = lambda: service
    client = TestClient(app)
    assert client.get("/admin/sound-therapy/programme-studio/options").status_code == 403
    current["role"] = "admin"
    assert client.get("/admin/sound-therapy/programme-studio/options").status_code == 200
    paths = [route.path for route in router.routes]
    forbidden = ("playback", "stream", "activation", "checkout", "notification", "checkin", "check-in")
    assert all(not any(word in path for word in forbidden) for path in paths)
