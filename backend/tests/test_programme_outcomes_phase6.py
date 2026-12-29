"""Offline Phase 6 outcome and real-MP3-gate tests using explicit local fixtures."""

import copy
import hashlib
import io
from datetime import date, datetime, timezone
import sys
from pathlib import Path

import numpy as np
import pytest
import soundfile as sf
from bson import ObjectId
from fastapi import FastAPI
from fastapi.testclient import TestClient

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from astro import _planet_hits  # noqa: E402
from auth import get_current_user  # noqa: E402
from report_generator.full_planet import full_planet  # noqa: E402
from sound_therapy.audio_validation import (  # noqa: E402
    FIXTURE_VERIFIED, MAPPING_MISMATCH, NOT_YET_VALIDATED, AudioAssetValidationService,
)
from sound_therapy.drive import GoogleDriveAssetService  # noqa: E402
from sound_therapy.outcome import OutcomeError, ProgrammeOutcomeService  # noqa: E402
from sound_therapy.outcome_api import get_audio_validation, get_outcome, router  # noqa: E402
from sound_therapy.outcome_migrations import COLLECTIONS, apply_programme_outcome_migrations  # noqa: E402
from sound_therapy.outcome_models import (  # noqa: E402
    CompletionReviewInput, FollowUpReportInput, RenewalConsentInput, RenewalReviewInput,
)
from tests.test_programme_delivery_phase5 import active_programme, event_input  # noqa: E402
from tests.test_programme_recommendation_phase3 import run  # noqa: E402
from tests.test_sound_therapy_phase2 import FakeDB  # noqa: E402

NOW = datetime(2026, 12, 27, 9, 0, tzinfo=timezone.utc)
START = date(2026, 12, 27)


def outcome_case(start=START, activation_now=NOW, now=NOW):
    db, delivery, programme, actor, admin, drive = active_programme(start=start, now=activation_now)
    package = next(row for row in db.personalised_programmes.rows if row["programme_id"] == programme["programme_id"])
    programme["source_report"] = copy.deepcopy(package["source_report"])
    programme["customer_id"] = package["customer_id"]
    service = ProgrammeOutcomeService(db)
    return db, delivery, service, programme, actor, admin, drive, now


def complete_all(db, programme_id):
    for session in db.listening_sessions.rows:
        duration = float(session["duration_seconds"])
        session.update({
            "completion_status": "completed", "actual_listening_seconds": duration,
            "playback_position_seconds": duration,
        })
        run(db.listening_events.insert_one({
            "event_record_id": f"record-{session['session_id']}", "event_id": f"complete-{session['session_id']}",
            "tenant_id": session["tenant_id"], "customer_id": session["customer_id"],
            "programme_id": programme_id, "session_id": session["session_id"], "item_id": session["item_id"],
            "track_id": session["track_id"], "session_date": session["scheduled_date"],
            "event_type": "complete", "position_seconds": duration, "listened_delta_seconds": duration,
            "actual_listening_seconds": duration, "before_status": "in_progress", "completion_status": "completed",
            "completion_accepted": True, "interrupted": False, "ignored_repeated_completion": False,
            "created_at": iso_date(session["scheduled_date"]),
        }))


def iso_date(value):
    return f"{value}T12:00:00+00:00"


def add_follow_up(db, actor, source_report_id, mode="changes"):
    source = next(row for row in db.astro_reports.rows if str(row["_id"]) == source_report_id)
    original_scan = next(row for row in db.scans.rows if str(row["_id"]) == source["scan_id"])
    grid = copy.deepcopy(original_scan["grid"])
    hits = {row["note"]: row["hits"] for row in grid["5"]}
    if mode == "changes":
        hits["C"] = 10   # Sun: missing -> normal.
        hits["G#"] = 0  # Moon: weak -> missing.
        hits["D"] = 0   # Mars: unchanged missing.
    for row in grid["5"]:
        row["hits"] = hits[row["note"]]
    scan_id = ObjectId()
    run(db.scans.insert_one({
        "_id": scan_id, "user_id": str(actor["_id"]), "grid": grid,
        "created_at": "2026-12-28T10:00:00+00:00",
    }))
    report = full_planet(_planet_hits(grid), {
        "client_name": "Report Owner", "report_id": "VMFOLLOWUP01", "scan_date": "2026-12-28 10:00",
    })
    report_id = ObjectId()
    run(db.astro_reports.insert_one({
        "_id": report_id, "user_id": str(actor["_id"]), "scan_id": str(scan_id), "type": "planetary",
        "report": report, "created_at": "2026-12-28T10:00:00+00:00",
    }))
    return str(report_id)


def linked_completed(mode="same"):
    db, delivery, service, programme, actor, admin, _, now = outcome_case()
    complete_all(db, programme["programme_id"])
    db.original_report_snapshot = copy.deepcopy(db.astro_reports.rows[0])
    db.original_scan_snapshot = copy.deepcopy(db.scans.rows[0])
    follow_up = add_follow_up(db, actor, programme["source_report"]["report_id"], mode)
    linked = run(service.link_follow_up(
        "default", programme["programme_id"], FollowUpReportInput(report_id=follow_up), admin, admin=True,
    ))
    return db, service, programme, actor, admin, follow_up, linked


def mp3_bytes(seconds, marker=0):
    buffer = io.BytesIO()
    # Distinct low-amplitude fixture signals prevent identical checksums for
    # different recordings that happen to have the same duration.
    samples = np.full(max(1, int(8000 * seconds)), 0.0001 * (marker + 1), dtype=np.float32)
    sf.write(buffer, samples, 8000, format="MP3")
    return buffer.getvalue()


class FixtureDrive:
    def __init__(self, assets):
        self.files = {}
        for marker, asset in enumerate(assets):
            content = mp3_bytes(float(asset["duration_seconds"]), marker)
            digest = hashlib.md5(content, usedforsecurity=False).hexdigest()
            asset.update({
                "content_checksum": digest, "file_size_bytes": len(content),
                "root_folder_id": "authorised-fixture-root", "folder_id": "fixture-parent",
            })
            self.files[asset["google_drive_file_id"]] = {
                "content": content, "name": asset["filename"], "md5": digest,
            }

    async def verify(self, file_id):
        row = self.files[file_id]
        return {
            "id": file_id, "name": row["name"], "mimeType": "audio/mpeg", "trashed": False,
            "size": str(len(row["content"])), "md5Checksum": row["md5"], "parents": ["fixture-parent"],
        }

    async def download_for_delivery(self, file_id):
        row = self.files[file_id]
        return row["content"], "audio/mpeg", row["name"]


def audio_case():
    db, delivery, service, programme, actor, admin, _, _ = outcome_case()
    drive = FixtureDrive(db.audio_assets.rows)
    service = AudioAssetValidationService(db, drive=drive, fixture_mode=True)
    return db, programme, actor, admin, drive, service


def test_fully_completed_programme_requires_valid_listening_evidence():
    db, _, service, programme, _, _, _, _ = outcome_case()
    run(db.listening_sessions.update_many({"programme_id": programme["programme_id"]}, {"$set": {
        "completion_status": "completed", "actual_listening_seconds": 60, "playback_position_seconds": 60,
    }}))
    insufficient = run(service.detail("default", programme["programme_id"], admin=True))
    assert insufficient["completion_status"] == "in_progress"
    complete_all(db, programme["programme_id"])
    result = run(service.detail("default", programme["programme_id"], admin=True))
    assert result["completion_status"] == "completed"
    assert result["analytics"]["adherence_score"] == 100
    assert result["outcome_report"]["sessions_completed"] == 167


def test_programme_with_missed_sessions_has_day_and_week_adherence():
    db, delivery, service, programme, actor, _, _, _ = outcome_case(start=date(2026, 11, 1), activation_now=datetime(2026, 11, 1, tzinfo=timezone.utc))
    run(delivery.customer_detail(actor, programme["programme_id"], NOW))
    result = run(service.detail("default", programme["programme_id"], admin=True, now=NOW))
    assert result["period_ended"] is True and result["completion_status"] == "incomplete_pending_review"
    assert result["analytics"]["missed_sessions"] == 167
    assert len(result["analytics"]["daily_adherence"]) == 30
    assert len(result["analytics"]["weekly_adherence"]) == 5
    assert result["analytics"]["consistently_missed_sessions"]


def test_interrupted_and_replayed_sessions_are_counted_without_progress_inflation():
    db, delivery, service, programme, actor, _, _, _ = outcome_case()
    session = next(row for row in programme["todays_sessions"] if row["duration_seconds"] == 60)
    run(delivery.record_event(actor, programme["programme_id"], event_input(session, "start", 0, 0, "p6-start-1"), NOW))
    run(delivery.record_event(actor, programme["programme_id"], event_input(session, "interrupted", 20, 20, "p6-interrupt"), NOW))
    run(delivery.record_event(actor, programme["programme_id"], event_input(session, "start", 20, 0, "p6-resume-1"), NOW))
    run(delivery.record_event(actor, programme["programme_id"], event_input(session, "complete", 60, 40, "p6-complete"), NOW))
    run(delivery.record_event(actor, programme["programme_id"], event_input(session, "start", 0, 60, "p6-replay-1"), NOW))
    result = run(service.detail("default", programme["programme_id"], admin=True))
    assert result["analytics"]["interrupted_sessions"] == 1
    assert result["analytics"]["replayed_sessions"] == 1
    assert result["analytics"]["completed_sessions"] == 1
    assert result["analytics"]["listening_seconds"] == 60


def test_period_end_without_sufficient_sessions_cannot_be_admin_completed():
    db, delivery, service, programme, actor, admin, _, _ = outcome_case(start=date(2026, 11, 1), activation_now=datetime(2026, 11, 1, tzinfo=timezone.utc))
    run(delivery.customer_detail(actor, programme["programme_id"], NOW))
    with pytest.raises(OutcomeError, match="valid listening evidence"):
        run(service.review_completion("default", programme["programme_id"], CompletionReviewInput(
            action="confirm_completed", reason="Attempted false completion",
        ), admin, NOW))
    reviewed = run(service.review_completion("default", programme["programme_id"], CompletionReviewInput(
        action="confirm_incomplete", reason="Documented incomplete closure after full period",
    ), admin, NOW))
    assert reviewed["completion_status"] == "incomplete_reviewed"
    assert reviewed["completion_reviews"][0]["reason"].startswith("Documented")


def test_missing_follow_up_report_blocks_renewal_assessment():
    db, _, service, programme, _, admin, _, _ = outcome_case()
    complete_all(db, programme["programme_id"])
    with pytest.raises(OutcomeError, match="follow-up"):
        run(service.assess_renewal("default", programme["programme_id"], admin, NOW))


def test_before_after_comparison_uses_raw_rules_and_preserves_reports():
    db, service, programme, actor, _, _, linked = linked_completed("changes")
    comparison = linked["comparison"]
    assert comparison["improved_count"] == 1 and comparison["deteriorated_count"] == 1
    assert comparison["unchanged_count"] == 7
    by_planet = {row["planet"]: row for row in comparison["findings"]}
    assert by_planet["sun"]["before_classification"] == "missing" and by_planet["sun"]["after_classification"] == "normal"
    assert by_planet["moon"]["before_hits"] == 5 and by_planet["moon"]["after_hits"] == 0
    customer = run(service.customer_list(actor))
    customer_detail = run(service.detail("default", programme["programme_id"], customer_id=str(actor["_id"])))
    assert "before_hits" not in customer_detail["comparison"]["findings"][0]
    assert "asset_id" not in str(customer_detail) and "google_drive_file_id" not in str(customer_detail)
    assert len(customer) == 1
    assert db.astro_reports.rows[0] == db.original_report_snapshot
    assert db.scans.rows[0] == db.original_scan_snapshot
    assert all(row["created_at"] in {"2026-12-27T10:00:00Z", "2026-12-28T10:00:00+00:00"} for row in db.astro_reports.rows)


def test_duplicate_follow_up_submission_is_idempotent():
    db, service, programme, actor, _, follow_up, _ = linked_completed()
    count = len(db.programme_report_comparisons.rows)
    duplicate = run(service.link_follow_up(
        "default", programme["programme_id"], FollowUpReportInput(report_id=follow_up), actor,
    ))
    assert duplicate["deduplicated"] is True and len(db.programme_report_comparisons.rows) == count


def test_multiple_programme_history_is_customer_scoped():
    db, _, service, programme, actor, _, _, _ = outcome_case()
    historical = copy.deepcopy(next(row for row in db.personalised_programmes.rows))
    historical["programme_id"] = str(ObjectId())
    historical["playlist_id"] = str(ObjectId())
    historical["created_at"] = "2026-11-01T09:00:00+00:00"
    run(db.personalised_programmes.insert_one(historical))
    rows = run(service.customer_list(actor))
    assert len(rows) == 2 and {row["programme_id"] for row in rows} == {programme["programme_id"], historical["programme_id"]}


def test_tenant_and_customer_isolation_for_outcomes_and_comparisons():
    db, service, programme, actor, _, follow_up, _ = linked_completed()
    other = {"_id": ObjectId(), "tenant_id": "default", "role": "user"}
    with pytest.raises(OutcomeError, match="not found"):
        run(service.detail("default", programme["programme_id"], customer_id=str(other["_id"])))
    with pytest.raises(OutcomeError, match="not found"):
        run(service.detail("tenant-b", programme["programme_id"], admin=True))
    with pytest.raises(Exception):
        run(service.link_follow_up("default", programme["programme_id"], FollowUpReportInput(
            report_id=follow_up,
        ), other))


def test_rule_based_renewal_requires_admin_approval_and_customer_consent():
    db, service, programme, actor, admin, _, _ = linked_completed("same")
    assessed = run(service.assess_renewal("default", programme["programme_id"], admin, NOW))
    assert assessed["renewal"]["status"] == "pending_admin_review"
    assert assessed["renewal"]["rule"]["rule_key"] == "count_3"
    with pytest.raises(OutcomeError, match="awaiting customer consent"):
        run(service.customer_consent(actor, programme["programme_id"], RenewalConsentInput(decision="accept"), NOW))
    reviewed = run(service.review_renewal("default", programme["programme_id"], RenewalReviewInput(
        action="approve", reason="Reviewed follow-up and existing eligibility rules",
    ), admin, NOW))
    assert reviewed["renewal"]["status"] == "approved_pending_consent"
    consented = run(service.customer_consent(actor, programme["programme_id"], RenewalConsentInput(decision="accept"), NOW))
    assert consented["renewal"]["status"] == "approved_consented"
    assert consented["renewal"]["activation_allowed"] is False
    assert len(db.programme_recommendations.rows) == 1 and len(db.programme_deliveries.rows) == 1


def test_manual_renewal_requires_explicit_programme_selection():
    db, service, programme, _, admin, _, _ = linked_completed("changes")
    assessed = run(service.assess_renewal("default", programme["programme_id"], admin, NOW))
    assert assessed["renewal"]["status"] == "manual_review_required"
    with pytest.raises(OutcomeError, match="explicit programme"):
        run(service.review_renewal("default", programme["programme_id"], RenewalReviewInput(
            action="approve", reason="Manual review without required selection",
        ), admin, NOW))


def test_conflicting_active_programme_blocks_renewal():
    db, service, programme, _, admin, _, _ = linked_completed("same")
    run(db.programme_deliveries.insert_one({
        "tenant_id": "default", "customer_id": programme["customer_id"], "programme_id": "conflicting-programme",
        "lifecycle_status": "active",
    }))
    result = run(service.assess_renewal("default", programme["programme_id"], admin, NOW))
    assert result["renewal"]["status"] == "blocked_conflict"
    with pytest.raises(OutcomeError, match="cannot be approved"):
        run(service.review_renewal("default", programme["programme_id"], RenewalReviewInput(
            action="approve", reason="Attempted conflicting approval",
        ), admin, NOW))
    db.programme_deliveries.rows = [row for row in db.programme_deliveries.rows if row["programme_id"] != "conflicting-programme"]
    reassessed = run(service.assess_renewal("default", programme["programme_id"], admin, NOW))
    assert reassessed["reassessed"] is True and reassessed["renewal"]["status"] == "pending_admin_review"


def test_fixture_audio_validation_is_never_real_or_playback_verified():
    db, programme, _, admin, drive, service = audio_case()
    result = run(service.validate("default", programme["programme_id"], admin, NOW))
    assert result["overall_status"] == FIXTURE_VERIFIED
    assert result["expected_mp3_count"] == 11 and result["mismatch_count"] == 0
    assert result["real_repository_tested"] is False and result["real_assets_verified"] is False
    assert result["playback_verified"] is False
    assert all(row["file_verification_status"] == FIXTURE_VERIFIED for row in result["items"])
    assert all(row["actual_duration_seconds"] > 0 for row in result["items"])
    assert "asset_id" not in result["items"][0] and "private-fixture" not in str(result)


def test_unconfigured_real_repository_remains_not_yet_validated():
    db, _, _, programme, _, admin, _, _ = outcome_case()
    service = AudioAssetValidationService(db, drive=GoogleDriveAssetService(), fixture_mode=False)
    result = run(service.validate("default", programme["programme_id"], admin, NOW))
    assert result["overall_status"] == NOT_YET_VALIDATED
    assert result["real_repository_tested"] is False and result["real_assets_verified"] is False
    assert all(row["status"] == NOT_YET_VALIDATED for row in result["items"])


def test_mapping_mismatch_and_version_pinning_are_itemised():
    db, programme, _, admin, _, service = audio_case()
    asset = db.audio_assets.rows[0]
    mapping = next(row for row in db.audio_asset_mappings.rows if row["asset_id"] == asset["asset_id"])
    mapping["programme"] = "shakti"
    asset["version"] += 1
    result = run(service.validate("default", programme["programme_id"], admin, NOW))
    assert result["overall_status"] == MAPPING_MISMATCH
    row = result["items"][0]
    assert row["status"] == MAPPING_MISMATCH
    assert any("programme" in message for message in row["mismatches"])
    assert any("pinned" in message for message in row["mismatches"])


def test_duplicate_recording_and_incorrect_mp3_integrity_are_blocked():
    db, programme, _, admin, drive, service = audio_case()
    first, second = db.audio_assets.rows[:2]
    second["content_checksum"] = first["content_checksum"]
    result = run(service.validate("default", programme["programme_id"], admin, NOW))
    assert result["overall_status"] == MAPPING_MISMATCH
    assert any("same Drive identity or content checksum" in message for row in result["items"][:2] for message in row["mismatches"])

    db2, programme2, _, admin2, drive2, service2 = audio_case()
    file_id = db2.audio_assets.rows[0]["google_drive_file_id"]
    drive2.files[file_id]["content"] = b"not-valid-mp3"
    invalid = run(service2.validate("default", programme2["programme_id"], admin2, NOW))
    assert invalid["overall_status"] == MAPPING_MISMATCH
    assert invalid["items"][0]["file_verification_status"] == NOT_YET_VALIDATED


def test_phase6_migration_api_authorization_and_strict_route_boundary():
    db = FakeDB()
    first = run(apply_programme_outcome_migrations(db))
    second = run(apply_programme_outcome_migrations(db))
    assert set(first["created_collections"]) == set(COLLECTIONS) and second["created_collections"] == []
    app = FastAPI(); app.include_router(router)
    current = {"_id": ObjectId(), "tenant_id": "default", "role": "user"}
    app.dependency_overrides[get_current_user] = lambda: current
    app.dependency_overrides[get_outcome] = lambda: ProgrammeOutcomeService(FakeDB())
    app.dependency_overrides[get_audio_validation] = lambda: AudioAssetValidationService(FakeDB(), fixture_mode=True)
    client = TestClient(app)
    assert client.get("/admin/sound-therapy/outcomes").status_code == 403
    current["role"] = "admin"
    assert client.get("/admin/sound-therapy/outcomes").status_code == 200
    assert len(router.routes) == 13
    forbidden = ("phase7", "whatsapp", "send-email", "payment", "public-share")
    assert all(not any(word in route.path for word in forbidden) for route in router.routes)
