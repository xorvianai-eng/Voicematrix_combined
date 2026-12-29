"""Offline Phase 5 delivery tests with registry fixtures and fake private audio bytes."""

from datetime import date, datetime, timedelta, timezone
import sys
from pathlib import Path

import pytest
from bson import ObjectId
from fastapi import FastAPI
from fastapi.testclient import TestClient

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from auth import get_current_user  # noqa: E402
from sound_therapy.assembly_models import ProgrammeReviewInput  # noqa: E402
from sound_therapy.delivery import (  # noqa: E402
    DeliveryError, PlaybackError, ProgrammeDeliveryService, RateLimitError,
)
from sound_therapy.delivery_migrations import COLLECTIONS, apply_programme_delivery_migrations  # noqa: E402
from sound_therapy.delivery_models import (  # noqa: E402
    ActivationInput, DeliveryStatusInput, ListeningEventInput, NotificationPreferencesInput,
    NotificationReadInput, PlaybackGrantInput, SessionCorrectionInput,
)
from sound_therapy.delivery_api import get_delivery, router  # noqa: E402
from tests.test_programme_assembly_phase4 import ready_prarambh  # noqa: E402
from tests.test_programme_recommendation_phase3 import run  # noqa: E402
from tests.test_sound_therapy_phase2 import FakeDB  # noqa: E402

NOW = datetime(2026, 12, 27, 9, 0, tzinfo=timezone.utc)
START = date(2026, 12, 27)


class FakeDrive:
    def __init__(self):
        self.calls = []

    async def download_for_delivery(self, file_id):
        self.calls.append(file_id)
        return b"private-fixture-audio:" + file_id.encode(), "audio/mpeg", "fixture.mp3"


def approved_programme():
    db, assembly, package, actor, admin = ready_prarambh()
    run(assembly.review("default", package["programme_id"], ProgrammeReviewInput(action="approve"), admin))
    drive = FakeDrive()
    service = ProgrammeDeliveryService(db, drive=drive)
    return db, service, package["programme_id"], actor, admin, drive


def active_programme(start=START, now=NOW):
    db, service, programme_id, actor, admin, drive = approved_programme()
    ready = run(service.customer_detail(actor, programme_id, now))
    assert ready["lifecycle_status"] == "ready_for_activation"
    result = run(service.activate(actor, programme_id, ActivationInput(
        start_date=start, timezone="Asia/Kolkata",
    ), now))
    return db, service, result, actor, admin, drive


def event_input(session, event_type, position, delta, event_id):
    return ListeningEventInput(
        session_id=session["session_id"], event_id=event_id, event_type=event_type,
        position_seconds=position, listened_delta_seconds=delta,
    )


def test_only_approved_complete_phase4_programme_can_activate():
    db, assembly, package, actor, admin = ready_prarambh()
    service = ProgrammeDeliveryService(db, drive=FakeDrive())
    pending = run(service.customer_detail(actor, package["programme_id"], NOW))
    assert pending["lifecycle_status"] == "pending_approval" and pending["items"] == []
    with pytest.raises(DeliveryError, match="required"):
        run(service.activate(actor, package["programme_id"], ActivationInput(start_date=START, timezone="UTC"), NOW))
    run(assembly.review("default", package["programme_id"], ProgrammeReviewInput(action="approve"), admin))
    ready = run(service.customer_detail(actor, package["programme_id"], NOW))
    assert ready["lifecycle_status"] == "ready_for_activation" and ready["can_activate"] is True
    assert ready["progress"]["total_sessions"] == 0


def test_incomplete_schedule_blocks_customer_activation():
    db, service, programme_id, actor, _, _ = approved_programme()
    db.programme_listening_schedules.rows = []
    blocked = run(service.customer_detail(actor, programme_id, NOW))
    assert blocked["lifecycle_status"] == "approved"
    assert blocked["activation_blockers"]
    with pytest.raises(DeliveryError, match="required"):
        run(service.activate(actor, programme_id, ActivationInput(start_date=START, timezone="UTC"), NOW))


def test_activation_creates_exact_schedule_sessions_and_is_idempotent():
    db, service, result, actor, _, _ = active_programme()
    assert result["lifecycle_status"] == "active"
    assert result["start_date"] == START.isoformat() and result["timezone"] == "Asia/Kolkata"
    assert result["progress"]["current_programme_day"] == 1
    assert result["progress"]["total_sessions"] == 167
    assert len(result["todays_sessions"]) == 10
    assert len(db.listening_sessions.rows) == 167
    asset_by_item = {row["item_id"]: row["asset_id"] for row in db.programme_playlist_items.rows}
    assert all(row["track_id"] == asset_by_item[row["item_id"]] for row in db.listening_sessions.rows)
    duplicate = run(service.activate(actor, result["programme_id"], ActivationInput(
        start_date=START, timezone="Asia/Kolkata",
    ), NOW))
    assert duplicate["deduplicated"] is True
    assert len(db.listening_sessions.rows) == 167


def test_invalid_timezone_is_rejected():
    _, service, programme_id, actor, _, _ = approved_programme()
    with pytest.raises(DeliveryError, match="IANA"):
        run(service.activate(actor, programme_id, ActivationInput(
            start_date=START, timezone="Invalid/Nowhere",
        ), NOW))


def test_secure_playback_grant_hashes_token_and_delivers_private_bytes():
    db, service, programme, actor, _, drive = active_programme()
    session = programme["todays_sessions"][0]
    grant = run(service.issue_playback(actor, programme["programme_id"], PlaybackGrantInput(
        session_id=session["session_id"],
    ), NOW))
    token = grant["playback_url"].rsplit("/", 1)[-1]
    assert "private-fixture" not in grant["playback_url"] and grant["expires_in_seconds"] == 120
    stored = db.playback_grants.rows[0]
    assert token not in str(stored) and len(stored["token_hash"]) == 64
    content, mime, _ = run(service.playback_content(token, NOW + timedelta(seconds=30)))
    assert content.startswith(b"private-fixture-audio:") and mime == "audio/mpeg"
    assert drive.calls == [db.audio_assets.rows[0]["google_drive_file_id"]]
    with pytest.raises(PlaybackError, match="expired"):
        run(service.playback_content(token, NOW + timedelta(seconds=121)))
    assert len(drive.calls) == 1


def test_cross_customer_and_cross_tenant_access_is_denied():
    _, service, programme, actor, _, _ = active_programme()
    other = {"_id": ObjectId(), "email": "other@example.test", "tenant_id": "default"}
    with pytest.raises(DeliveryError, match="not found"):
        run(service.customer_detail(other, programme["programme_id"], NOW))
    with pytest.raises(PlaybackError, match="not found"):
        run(service.issue_playback(other, programme["programme_id"], PlaybackGrantInput(
            session_id=programme["todays_sessions"][0]["session_id"],
        ), NOW))
    other_tenant = {"_id": ObjectId(), "tenant_id": "tenant-b", "role": "admin"}
    with pytest.raises(DeliveryError, match="not found"):
        run(service.admin_detail("tenant-b", programme["programme_id"]))


def test_pause_blocks_playback_and_resume_restores_it_with_audit():
    db, service, programme, actor, admin, _ = active_programme()
    paused = run(service.change_status("default", programme["programme_id"], DeliveryStatusInput(
        action="pause", reason="Documented fixture pause",
    ), admin, NOW))
    assert paused["lifecycle_status"] == "paused"
    with pytest.raises(PlaybackError, match="not active"):
        run(service.issue_playback(actor, programme["programme_id"], PlaybackGrantInput(
            session_id=programme["todays_sessions"][0]["session_id"],
        ), NOW))
    resumed = run(service.change_status("default", programme["programme_id"], DeliveryStatusInput(
        action="resume", reason="Documented fixture resume",
    ), admin, NOW))
    assert resumed["lifecycle_status"] == "active"
    assert [row["action"] for row in db.delivery_audit_logs.rows][-2:] == ["programme_paused", "programme_resumed"]


def test_play_does_not_complete_and_duplicate_events_do_not_inflate_progress():
    db, service, programme, actor, _, _ = active_programme()
    session = next(row for row in programme["todays_sessions"] if row["duration_seconds"] == 60)
    started = run(service.record_event(actor, programme["programme_id"], event_input(
        session, "start", 0, 0, "event-start-001",
    ), NOW))
    assert started["session"]["completion_status"] == "in_progress"
    assert started["progress"]["completed_sessions"] == 0
    progressed = run(service.record_event(actor, programme["programme_id"], event_input(
        session, "progress", 45, 45, "event-progress-001",
    ), NOW + timedelta(seconds=45)))
    assert progressed["session"]["actual_listening_seconds"] == 45
    duplicate = run(service.record_event(actor, programme["programme_id"], event_input(
        session, "progress", 45, 45, "event-progress-001",
    ), NOW + timedelta(seconds=45)))
    assert duplicate["deduplicated"] is True
    assert duplicate["session"]["actual_listening_seconds"] == 45
    assert len(db.listening_events.rows) == 2
    assert duplicate["progress"]["total_sessions"] == 167
    assert duplicate["progress"]["completed_sessions"] == 0


def test_completion_requires_actual_listening_and_near_end_position():
    db, service, programme, actor, _, _ = active_programme()
    session = next(row for row in programme["todays_sessions"] if row["duration_seconds"] == 60)
    early = run(service.record_event(actor, programme["programme_id"], event_input(
        session, "complete", 59, 10, "event-early-complete",
    ), NOW))
    assert early["completion_accepted"] is False
    assert early["session"]["completion_status"] == "in_progress"
    completed = run(service.record_event(actor, programme["programme_id"], event_input(
        session, "complete", 60, 50, "event-valid-complete",
    ), NOW + timedelta(seconds=60)))
    assert completed["completion_accepted"] is True
    assert completed["session"]["completion_status"] == "completed"
    assert completed["progress"]["completed_sessions"] == 1
    assert completed["progress"]["progress_percent"] == round(100 / 167, 2)
    repeated = run(service.record_event(actor, programme["programme_id"], event_input(
        session, "start", 0, 60, "event-replay-after-complete",
    ), NOW + timedelta(seconds=120)))
    assert repeated["session"]["actual_listening_seconds"] == 60
    assert repeated["progress"]["completed_sessions"] == 1


def test_interruption_resume_position_and_listening_history():
    db, service, programme, actor, _, _ = active_programme()
    session = next(row for row in programme["todays_sessions"] if row["duration_seconds"] == 60)
    run(service.record_event(actor, programme["programme_id"], event_input(
        session, "start", 0, 0, "interrupt-start",
    ), NOW))
    interrupted = run(service.record_event(actor, programme["programme_id"], event_input(
        session, "interrupted", 12, 12, "interrupt-network",
    ), NOW + timedelta(seconds=12)))
    assert interrupted["session"]["interruption_count"] == 1
    assert interrupted["session"]["playback_position_seconds"] == 12
    resumed = run(service.record_event(actor, programme["programme_id"], event_input(
        session, "start", 12, 0, "interrupt-resume",
    ), NOW + timedelta(seconds=20)))
    assert resumed["session"]["actual_listening_seconds"] == 12
    completed = run(service.record_event(actor, programme["programme_id"], event_input(
        session, "complete", 60, 48, "interrupt-complete",
    ), NOW + timedelta(seconds=68)))
    assert completed["completion_accepted"] is True
    events = [row for row in db.listening_events.rows if row["session_id"] == session["session_id"]]
    assert [row["event_type"] for row in events] == ["start", "interrupted", "start", "complete"]
    assert events[-1]["created_at"] and events[-1]["session_date"] == START.isoformat()


def test_schedule_accuracy_day_filtering():
    _, _, programme, _, _, _ = active_programme()
    # Approved programme day maps consistently to the selected start date.
    day15 = [row for row in programme["schedule"] if row["day"] == 15]
    assert len(day15) == 7
    session15 = [row for row in programme["sessions"] if row["programme_day"] == 15]
    assert len(session15) == 7
    assert all(row["scheduled_date"] == "2027-01-10" for row in session15)


def test_missed_sessions_are_date_based_and_notify_in_app():
    db, service, programme, actor, _, _ = active_programme(start=date(2026, 12, 25), now=datetime(2026, 12, 25, 9, 0, tzinfo=timezone.utc))
    detail = run(service.customer_detail(actor, programme["programme_id"], NOW))
    assert detail["progress"]["current_programme_day"] == 3
    assert detail["progress"]["missed_sessions"] > 0
    assert all(row["completion_status"] == "missed" for row in detail["sessions"] if row["scheduled_date"] < "2026-12-27")
    notifications = run(service.notifications(actor))
    assert any(row["type"] == "missed_session" for row in notifications)
    assert all(row.get("external_dispatch") is None for row in db.programme_notifications.rows)


def test_programme_completion_is_based_on_all_scheduled_sessions():
    db, service, programme, actor, _, _ = active_programme()
    run(db.listening_sessions.update_many(
        {"programme_id": programme["programme_id"]},
        {"$set": {"completion_status": "completed", "actual_listening_seconds": 60}},
    ))
    detail = run(service.customer_detail(actor, programme["programme_id"], NOW))
    assert detail["lifecycle_status"] == "completed"
    assert detail["progress"]["progress_percent"] == 100
    assert detail["progress"]["completed_sessions"] == 167
    assert detail["playback_enabled"] is False
    notifications = run(service.notifications(actor))
    assert any(row["type"] == "programme_completed" for row in notifications)
    assert any(row["type"] == "programme_milestone" for row in notifications)


def test_admin_correction_appends_history_and_audit_without_rewriting_events():
    db, service, programme, actor, admin, _ = active_programme()
    session = next(row for row in programme["todays_sessions"] if row["duration_seconds"] == 60)
    run(service.record_event(actor, programme["programme_id"], event_input(
        session, "progress", 10, 10, "original-event-before-correction",
    ), NOW))
    original = db.listening_events.rows[0].copy()
    detail = run(service.correct_session("default", session["session_id"], SessionCorrectionInput(
        completion_status="completed", actual_listening_seconds=60, playback_position_seconds=60,
        reason="Documented fixture correction after administrator review",
    ), admin, NOW + timedelta(minutes=1)))
    corrected = next(row for row in detail["sessions"] if row["session_id"] == session["session_id"])
    assert corrected["revision"] == 2 and corrected["completion_status"] == "completed"
    assert db.listening_events.rows[0]["actual_listening_seconds"] == original["actual_listening_seconds"]
    correction = db.listening_events.rows[-1]
    assert correction["event_type"] == "admin_correction"
    assert correction["before"]["actual_listening_seconds"] == 10
    assert correction["after"]["actual_listening_seconds"] == 60
    assert any(row["action"] == "listening_session_corrected" for row in db.delivery_audit_logs.rows)


def test_cancelled_programme_cannot_use_existing_playback_grant():
    _, service, programme, actor, admin, _ = active_programme()
    grant = run(service.issue_playback(actor, programme["programme_id"], PlaybackGrantInput(
        session_id=programme["todays_sessions"][0]["session_id"],
    ), NOW))
    token = grant["playback_url"].rsplit("/", 1)[-1]
    cancelled = run(service.change_status("default", programme["programme_id"], DeliveryStatusInput(
        action="cancel", reason="Documented fixture cancellation",
    ), admin, NOW))
    assert cancelled["lifecycle_status"] == "cancelled"
    with pytest.raises(PlaybackError, match="not active"):
        run(service.playback_content(token, NOW))


def test_asset_version_change_invalidates_playback_grant():
    db, service, programme, actor, _, _ = active_programme()
    item_id = programme["todays_sessions"][0]["item_id"]
    item = next(row for row in db.programme_playlist_items.rows if row["item_id"] == item_id)
    asset = next(row for row in db.audio_assets.rows if row["asset_id"] == item["asset_id"])
    asset["version"] += 1
    with pytest.raises(PlaybackError, match="version changed"):
        run(service.issue_playback(actor, programme["programme_id"], PlaybackGrantInput(
            session_id=programme["todays_sessions"][0]["session_id"],
        ), NOW))


def test_notification_preferences_and_read_receipts_are_private_and_idempotent():
    db, service, programme_id, actor, _, _ = approved_programme()
    run(service.customer_detail(actor, programme_id, NOW))
    notifications = run(service.notifications(actor))
    assert any(row["type"] == "programme_available" for row in notifications)
    payload = NotificationReadInput(notification_id=notifications[0]["notification_id"])
    first = run(service.mark_notification_read(actor, payload))
    second = run(service.mark_notification_read(actor, payload))
    assert first["deduplicated"] is False and second["deduplicated"] is True
    saved = run(service.save_preferences(actor, NotificationPreferencesInput(
        in_app_enabled=False, daily_reminders=False, missed_sessions=False,
        milestones=False, completion=False,
    )))
    assert saved["external_dispatch_enabled"] is False
    assert "tenant_id" not in saved and "customer_id" not in saved
    run(service.activate(actor, programme_id, ActivationInput(start_date=START, timezone="UTC"), NOW))
    types = [row["type"] for row in db.programme_notifications.rows]
    assert "programme_activated" not in types and "daily_reminder" not in types


def test_delivery_rate_limiter_blocks_excess_requests():
    service = ProgrammeDeliveryService(FakeDB(), drive=FakeDrive())
    run(service.check_rate_limit("default", "customer", "fixture", 1, NOW))
    with pytest.raises(RateLimitError, match="Too many"):
        run(service.check_rate_limit("default", "customer", "fixture", 1, NOW))
    run(service.check_rate_limit("default", "customer", "fixture", 1, NOW + timedelta(seconds=301)))


def test_actual_http_audio_range_response_and_non_admin_boundary():
    db, service, programme, actor, _, _ = active_programme()
    app = FastAPI()
    app.include_router(router)
    current = dict(actor, role="user")
    app.dependency_overrides[get_current_user] = lambda: current
    app.dependency_overrides[get_delivery] = lambda: service
    client = TestClient(app)
    assert client.get("/admin/sound-therapy/delivery").status_code == 403
    grant = client.post(
        f"/sound-therapy/delivery/programmes/{programme['programme_id']}/playback-grants",
        json={"session_id": programme["todays_sessions"][0]["session_id"]},
    )
    assert grant.status_code == 200
    playback_path = grant.json()["playback_url"].removeprefix("/api")
    audio = client.get(playback_path, headers={"Range": "bytes=0-3"})
    assert audio.status_code == 206 and audio.content == b"priv"
    assert audio.headers["Content-Range"].startswith("bytes 0-3/")
    assert audio.headers["Cache-Control"] == "private, no-store, max-age=0"
    assert audio.headers["X-Content-Type-Options"] == "nosniff"
    invalid = client.get(playback_path, headers={"Range": "bytes=999999-"})
    assert invalid.status_code == 416
    current["role"] = "admin"
    assert client.get("/admin/sound-therapy/delivery").status_code == 200


def test_phase5_migration_is_repeatable():
    db = FakeDB()
    first = run(apply_programme_delivery_migrations(db))
    second = run(apply_programme_delivery_migrations(db))
    assert set(first["created_collections"]) == set(COLLECTIONS)
    assert second["created_collections"] == []
    assert len(db.schema_migrations.rows) == 1
    assert db.programme_notifications.rows == []


def test_no_external_notification_or_phase6_routes():
    paths = [route.path for route in router.routes]
    assert len(paths) == 14
    forbidden = ("whatsapp", "sms", "email", "payment", "razorpay", "public-share", "phase6")
    assert all(not any(word in path for word in forbidden) for path in paths)
