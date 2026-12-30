"""Offline fixture tests for unified Drive/R2 ingestion and MatrixLive delivery.

No test in this module is evidence of real Google Drive or Cloudflare R2 access.
"""

import asyncio
import hashlib
import io
import sys
from pathlib import Path

import pytest
import soundfile as sf
from bson import ObjectId
from botocore.exceptions import ClientError
from fastapi import FastAPI
from fastapi.testclient import TestClient

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from auth import get_current_user  # noqa: E402
from sound_therapy.asset_validation import AssetValidationService  # noqa: E402
from sound_therapy.audio_ingestion import (  # noqa: E402
    AudioIngestionService, IngestionError, parse_drive_source, validate_audio_file,
)
from sound_therapy.audio_migrations import (  # noqa: E402
    COLLECTIONS, apply_unified_audio_migrations,
)
from sound_therapy.audio_storage import (  # noqa: E402
    CloudflareR2Storage, StorageVerificationError,
)
from sound_therapy.delivery import ProgrammeDeliveryService  # noqa: E402
from sound_therapy.delivery_api import get_delivery  # noqa: E402
from sound_therapy.delivery_models import PlaybackGrantInput  # noqa: E402
from sound_therapy.drive import DriveFileMissing  # noqa: E402
from sound_therapy.matrixlive_api import router as matrixlive_router  # noqa: E402
from tests.test_programme_delivery_phase5 import NOW, active_programme  # noqa: E402
from tests.test_programme_recommendation_phase3 import run  # noqa: E402
from tests.test_sound_therapy_phase2 import FakeDB  # noqa: E402

ADMIN = {"_id": ObjectId(), "email": "admin@example.test", "role": "admin", "tenant_id": "default"}


def wav_bytes(seconds=0.05):
    buffer = io.BytesIO()
    sf.write(buffer, [0.0] * int(44100 * seconds), 44100, format="WAV", subtype="PCM_16")
    return buffer.getvalue()


class FixtureDrive:
    def __init__(self, rows):
        self.rows = rows

    def status(self, folders):
        return {"ready": True, "credentials_configured": True}

    async def verify(self, file_id):
        row = self.rows.get(file_id)
        if not row:
            raise DriveFileMissing("Fixture file is unavailable.")
        if row.get("inaccessible"):
            from sound_therapy.drive import DriveRequestError
            raise DriveRequestError("Fixture download permission denied.")
        return {key: value for key, value in row.items() if key not in {"content", "inaccessible"}}

    async def download_to_path(self, file_id, destination):
        row = self.rows.get(file_id)
        Path(destination).write_bytes(row["content"])

    async def discover(self, folder_ids):
        return [await self.verify(file_id) for file_id in self.rows]


class FixtureS3:
    def __init__(self):
        self.objects = {}
        self.put_count = 0
        self.fail_put = False
        self.healthy = False

    def put_object(self, **kwargs):
        if self.fail_put:
            raise ClientError({"Error": {"Code": "InternalError", "Message": "fixture upload failure"}}, "PutObject")
        self.put_count += 1
        self.objects[kwargs["Key"]] = {
            "ContentLength": len(kwargs["Body"]), "ContentType": kwargs["ContentType"],
            "Metadata": kwargs["Metadata"], "content": kwargs["Body"],
        }

    def head_object(self, **kwargs):
        if kwargs["Key"] not in self.objects:
            raise ClientError({"Error": {"Code": "404", "Message": "not found"},
                               "ResponseMetadata": {"HTTPStatusCode": 404}}, "HeadObject")
        return dict(self.objects[kwargs["Key"]])

    def get_object(self, **kwargs):
        row = self.objects[kwargs["Key"]]
        return {**row, "Body": io.BytesIO(row["content"])}

    def head_bucket(self, **kwargs):
        self.healthy = True


def fixture_case():
    content = wav_bytes()
    file_id = "drive-file-000001"
    metadata = {
        "id": file_id, "name": "approved-fixture.wav", "mimeType": "audio/wav",
        "size": len(content), "md5Checksum": hashlib.md5(content, usedforsecurity=False).hexdigest(),
        "version": "1", "modifiedTime": "2026-12-29T00:00:00Z", "trashed": False,
        "capabilities": {"canDownload": True},
    }
    db = FakeDB()
    s3 = FixtureS3()
    storage = CloudflareR2Storage(
        account_id="fixture-account", access_key_id="fixture-key", secret_access_key="fixture-secret",
        bucket="fixture-private-bucket", client=s3,
    )
    drive = FixtureDrive({file_id: {**metadata, "content": content}})
    service = AudioIngestionService(db, drive=drive, storage=storage, evidence_mode="fixture")
    link = f"https://drive.google.com/file/d/{file_id}/view"
    return db, service, storage, s3, drive, metadata, link, content


def test_drive_link_parsing_and_invalid_sources():
    file_id = "drive-file-000001"
    for link in (
        f"https://drive.google.com/file/d/{file_id}/view?usp=sharing",
        f"https://drive.google.com/open?id={file_id}",
        f"https://drive.google.com/uc?id={file_id}&export=download",
    ):
        assert parse_drive_source(link)["id"] == file_id
    assert parse_drive_source(f"https://drive.google.com/drive/folders/{file_id}")["kind"] == "folder"
    for link in (
        "not a link", "https://example.com/file/d/abcdefgh", "https://drive.google.com/file/d/!/view",
        f"https://drive.google.com.attacker.test/file/d/{file_id}/view",
        f"https://attacker.test@drive.google.com.evil.test/file/d/{file_id}/view",
        f"https://www.google.com/file/d/{file_id}/view",
    ):
        with pytest.raises(IngestionError):
            parse_drive_source(link)


def test_repeatable_audio_migrations():
    db = FakeDB()
    first = run(apply_unified_audio_migrations(db))
    second = run(apply_unified_audio_migrations(db))
    assert set(first["created_collections"]) == set(COLLECTIONS)
    assert second["created_collections"] == []


def test_valid_audio_ingestion_registers_asset_and_private_r2_object():
    db, service, _, s3, _, _, link, content = fixture_case()
    result = run(service.ingest_one("default", link, ADMIN, "run-1"))
    assert result["verification_status"] == "ready" and result["evidence_mode"] == "fixture"
    asset = db.audio_assets.rows[0]
    assert asset["asset_id"] and asset["audio_validation_status"] == "valid"
    assert asset["storage_status"] == "verified" and asset["duration_seconds"] > 0
    assert asset["sha256_checksum"] == hashlib.sha256(content).hexdigest()
    assert asset["asset_id"] in asset["storage_object_key"]
    assert s3.put_count == 1 and len(s3.objects) == 1
    assert "https://" not in asset["storage_object_key"]


def test_repeated_ingestion_is_idempotent_and_duplicate_content_is_not_uploaded():
    db, service, _, s3, drive, metadata, link, content = fixture_case()
    first = run(service.ingest_one("default", link, ADMIN, "run-1"))
    second = run(service.ingest_one("default", link, ADMIN, "run-1"))
    assert second["transfer_status"] == "deduplicated"
    assert len(db.audio_assets.rows) == 1 and s3.put_count == 1
    other_id = "drive-file-000002"
    drive.rows[other_id] = {**metadata, "id": other_id, "name": "duplicate.wav", "content": content}
    other_link = f"https://drive.google.com/open?id={other_id}"
    duplicate = run(service.ingest_one("default", other_link, ADMIN, "run-1"))
    assert duplicate["transfer_status"] == "duplicate"
    assert len(db.audio_assets.rows) == 2 and s3.put_count == 1
    assert db.audio_assets.rows[1]["duplicate_of"] == db.audio_assets.rows[0]["asset_id"]
    assert first["asset_id"] == db.audio_assets.rows[0]["asset_id"]


def test_changed_source_creates_new_version_without_deleting_old_object():
    db, service, _, s3, drive, metadata, link, _ = fixture_case()
    run(service.ingest_one("default", link, ADMIN, "run-1"))
    old_key = db.audio_assets.rows[0]["storage_object_key"]
    new_content = wav_bytes(0.08)
    drive.rows[metadata["id"]].update({
        "content": new_content, "size": len(new_content),
        "md5Checksum": hashlib.md5(new_content, usedforsecurity=False).hexdigest(), "version": "2",
    })
    run(service.ingest_one("default", link, ADMIN, "run-2"))
    asset = db.audio_assets.rows[0]
    assert asset["version"] == 2 and asset["storage_object_key"] != old_key
    assert old_key in s3.objects and asset["storage_object_key"] in s3.objects
    assert asset["active"] is False and asset["version_history"]


def test_failed_upload_recovers_without_duplicate_asset():
    db, service, _, s3, _, _, link, _ = fixture_case()
    s3.fail_put = True
    failed = run(service.ingest_one("default", link, ADMIN, "run-1"))
    assert failed["transfer_status"] == "failed"
    assert db.audio_assets.rows[0]["storage_status"] == "failed"
    s3.fail_put = False
    recovered = run(service.ingest_one("default", link, ADMIN, "run-2"))
    assert recovered["verification_status"] == "ready"
    assert len(db.audio_assets.rows) == 1 and s3.put_count == 1


def test_invalid_audio_and_inaccessible_drive_fail_safely():
    db, service, _, s3, drive, metadata, link, _ = fixture_case()
    drive.rows[metadata["id"]]["content"] = b"not audio"
    result = run(service.ingest_one("default", link, ADMIN, "run-1"))
    assert result["transfer_status"] == "failed" and not s3.objects
    drive.rows[metadata["id"]]["inaccessible"] = True
    inaccessible = run(service.ingest_one("default", link, ADMIN, "run-2"))
    assert inaccessible["transfer_status"] == "failed"


def test_r2_byte_verification_detects_corruption_and_health_is_explicit():
    _, service, storage, s3, _, _, link, _ = fixture_case()
    run(service.ingest_one("default", link, ADMIN, "run-1"))
    key = next(iter(s3.objects))
    s3.objects[key]["content"] = b"corrupted"
    with pytest.raises(StorageVerificationError):
        run(storage.verify(key=key, expected_sha256=s3.objects[key]["Metadata"]["sha256"],
                           expected_size=s3.objects[key]["ContentLength"],
                           expected_content_type="audio/wav", download=True))
    health = run(storage.health_check())
    assert health["healthy"] is True and health["health_check_performed"] is True
    assert health["bucket_public_access_verified"] is False


def test_programme_validation_rejects_missing_r2_verification():
    db = FakeDB()
    run(db.audio_assets.insert_one({
        "asset_id": "asset-no-r2", "tenant_id": "default", "filename": "sun.mp3",
        "verification_status": "verified", "active": True, "is_duplicate": False,
    }))
    run(db.audio_asset_mappings.insert_one({
        "mapping_id": "mapping-no-r2", "asset_id": "asset-no-r2", "tenant_id": "default",
        "category": "planetary_sound", "planet": "sun", "programme": "prarambh",
        "approval_status": "approved",
    }))
    programme = {
        "code": "prarambh", "name": "Prarambh", "core_sessions": 0,
        "required_planet_categories": ["planetary_sound"], "requires_nakshatra_collection": False,
    }
    result = run(AssetValidationService(db).validate("default", programme, ["sun"]))
    assert result["status"] == "incomplete"
    assert result["issues"][0]["status"] == "audio_not_validated"


def test_matrixlive_uses_same_entitlement_and_r2_playback_service():
    db, _, programme, actor, _, _ = active_programme()
    s3 = FixtureS3()
    storage = CloudflareR2Storage(bucket="fixture-private-bucket", client=s3)
    expected = wav_bytes()
    checksum = hashlib.sha256(expected).hexdigest()
    for asset in db.audio_assets.rows:
        asset["storage_object_key"] = f"fixtures/{asset['asset_id']}/audio.wav"
        asset["sha256_checksum"] = checksum
        asset["mime_type"] = "audio/wav"
        run(storage.upload(key=asset["storage_object_key"], content=expected,
                           content_type="audio/wav", sha256=checksum,
                           asset_id=asset["asset_id"], version=asset["version"]))
    service = ProgrammeDeliveryService(db, storage=storage)
    app = FastAPI()
    app.include_router(matrixlive_router)
    app.dependency_overrides[get_current_user] = lambda: actor
    app.dependency_overrides[get_delivery] = lambda: service
    client = TestClient(app)
    listing = client.get("/matrixlive/programmes")
    assert listing.status_code == 200 and listing.json()["independent_audio_selection"] is False
    detail = client.get(f"/matrixlive/programmes/{programme['programme_id']}")
    assert detail.status_code == 200 and detail.json()["source"] == "voicematrix_approved_programmes"
    grant = client.post(f"/matrixlive/programmes/{programme['programme_id']}/playback-grants",
                        json={"session_id": programme["todays_sessions"][0]["session_id"]})
    assert grant.status_code == 200
    token = grant.json()["playback_url"].rsplit("/", 1)[-1]
    content, _, _ = run(service.playback_content(token))
    assert content == expected
    other = dict(actor, _id=ObjectId())
    app.dependency_overrides[get_current_user] = lambda: other
    denied = client.get(f"/matrixlive/programmes/{programme['programme_id']}")
    assert denied.status_code == 400
