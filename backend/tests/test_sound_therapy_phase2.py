"""Offline Phase 2 tests: no live MongoDB, Drive, credentials, or customer data."""

import asyncio
import copy
import sys
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

from bson import ObjectId
from fastapi import FastAPI
from fastapi.testclient import TestClient

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from auth import get_current_user  # noqa: E402
from sound_therapy.api import get_drive, get_registry, router  # noqa: E402
from sound_therapy.constants import production_ready, validate_mapping  # noqa: E402
from sound_therapy.drive import GoogleDriveAssetService, safe_error  # noqa: E402
from sound_therapy.migrations import COLLECTIONS, apply_sound_therapy_migrations  # noqa: E402
from sound_therapy.jobs import enqueue_drive_sync, run_drive_sync_job  # noqa: E402
from sound_therapy.models import AssetCreateInput, AssetUpdateInput, MappingInput  # noqa: E402
from sound_therapy.registry import AssetRegistryService, RegistryError  # noqa: E402


def run(coro):
    return asyncio.run(coro)


def matches(doc, query):
    for key, expected in (query or {}).items():
        actual = doc.get(key)
        if isinstance(expected, dict):
            for op, value in expected.items():
                if op == "$in" and actual not in value:
                    return False
                if op == "$nin" and actual in value:
                    return False
                if op == "$ne" and actual == value:
                    return False
                if op == "$regex":
                    import re
                    if not re.search(value, actual or "", re.I if expected.get("$options") == "i" else 0):
                        return False
        elif actual != expected:
            return False
    return True


class Cursor:
    def __init__(self, rows):
        self.rows = copy.deepcopy(rows)
        self._limit = None
        self._skip = 0

    def sort(self, key, direction=1):
        keys = key if isinstance(key, list) else [(key, direction)]
        for field, order in reversed(keys):
            self.rows.sort(key=lambda row: row.get(field) if row.get(field) is not None else "", reverse=order < 0)
        return self

    def skip(self, count):
        self._skip = count
        return self

    def limit(self, count):
        self._limit = count
        return self

    async def to_list(self, length=None):
        end = self._skip + (self._limit if self._limit is not None else length or len(self.rows))
        return copy.deepcopy(self.rows[self._skip:end])


class Collection:
    def __init__(self):
        self.rows = []
        self.indexes = []

    async def create_index(self, keys, **kwargs):
        self.indexes.append((keys, kwargs))
        return kwargs.get("name")

    async def insert_one(self, doc):
        doc = copy.deepcopy(doc)
        doc.setdefault("_id", ObjectId())
        self.rows.append(doc)
        return type("Result", (), {"inserted_id": doc["_id"]})()

    async def find_one(self, query=None):
        return next((copy.deepcopy(row) for row in self.rows if matches(row, query)), None)

    def find(self, query=None):
        return Cursor([row for row in self.rows if matches(row, query)])

    async def update_one(self, query, update, upsert=False):
        row = next((row for row in self.rows if matches(row, query)), None)
        if row is None and upsert:
            row = {**copy.deepcopy(query), "_id": ObjectId()}
            row.update(copy.deepcopy(update.get("$setOnInsert", {})))
            self.rows.append(row)
        if row is None:
            return type("Result", (), {"modified_count": 0, "matched_count": 0})()
        for key, value in update.get("$set", {}).items():
            row[key] = copy.deepcopy(value)
        for key, value in update.get("$inc", {}).items():
            row[key] = row.get(key, 0) + value
        for key, value in update.get("$push", {}).items():
            row.setdefault(key, []).append(copy.deepcopy(value))
        return type("Result", (), {"modified_count": 1, "matched_count": 1})()

    async def update_many(self, query, update):
        count = 0
        for row in self.rows:
            if matches(row, query):
                for key, value in update.get("$set", {}).items():
                    row[key] = copy.deepcopy(value)
                count += 1
        return type("Result", (), {"modified_count": count})()

    async def count_documents(self, query=None):
        return sum(1 for row in self.rows if matches(row, query))

    async def distinct(self, key, query=None):
        return list({row.get(key) for row in self.rows if matches(row, query) and row.get(key) is not None})


class FakeDB:
    def __init__(self):
        self.collections = {}
        self.existing_collections = set()

    def __getattr__(self, name):
        self.collections.setdefault(name, Collection())
        return self.collections[name]

    async def list_collection_names(self):
        return list(self.existing_collections)

    async def create_collection(self, name):
        self.existing_collections.add(name)
        self.__getattr__(name)


ADMIN = {"_id": ObjectId(), "email": "admin@example.test", "role": "admin", "tenant_id": "tenant-a"}
OTHER_ADMIN = {"_id": ObjectId(), "email": "other@example.test", "role": "admin", "tenant_id": "tenant-b"}


def payload(filename="sun-foundation.mp3", file_id="drive-file-123456", folder="folder-a"):
    return AssetCreateInput(
        google_drive_file_id=file_id, filename=filename, folder_id=folder,
        folder_path="Test/Sound", mime_type="audio/mpeg", file_size_bytes=1024,
    )


def approved_mapping(approve=True):
    return MappingInput(category="planetary_sound", planet="sun", programme="prarambh",
                        approve=approve, reason="Approved test mapping")


def verified_asset(service, admin=ADMIN, **kwargs):
    asset = run(service.create_asset(payload(**kwargs), admin))
    return run(service.apply_verification(admin["tenant_id"], asset["asset_id"], admin, metadata={
        "name": asset["filename"], "size": 1024, "md5Checksum": "checksum-1",
    }))


def test_repeatable_migrations_create_only_missing_collections():
    db = FakeDB()
    first = run(apply_sound_therapy_migrations(db))
    second = run(apply_sound_therapy_migrations(db))
    assert set(first["created_collections"]) == set(COLLECTIONS)
    assert second["created_collections"] == []
    assert len(db.schema_migrations.rows) == 1
    assert len(db.audio_assets.indexes) == 12  # six indexes per run; repeated safely


def test_create_verify_map_search_activate_and_deactivate():
    db = FakeDB()
    service = AssetRegistryService(db)
    asset = verified_asset(service)
    assert asset["verification_status"] == "verified"
    assert not asset["production_ready"]
    mapped = run(service.save_mapping("tenant-a", asset["asset_id"], approved_mapping(), ADMIN))
    assert mapped["mapping_status"] == "approved"
    active = run(service.update_asset("tenant-a", asset["asset_id"], AssetUpdateInput(active=True), ADMIN))
    assert active["production_ready"] is True
    found = run(service.list_assets("tenant-a", search="foundation", category="planetary_sound", planet="sun"))
    assert len(found) == 1
    inactive = run(service.update_asset("tenant-a", asset["asset_id"], AssetUpdateInput(active=False), ADMIN))
    assert inactive["active"] is False and inactive["production_ready"] is False
    assert len(db.programme_audit_logs.rows) == 5  # create, verify, map, activate, deactivate


def test_unverified_or_unmapped_assets_cannot_become_ready():
    db = FakeDB()
    service = AssetRegistryService(db)
    asset = run(service.create_asset(payload(), ADMIN))
    try:
        run(service.save_mapping("tenant-a", asset["asset_id"], approved_mapping(), ADMIN))
        assert False, "unverified mapping approval should fail"
    except RegistryError as exc:
        assert "verified" in str(exc)
    assert production_ready(asset, []) is False
    assert production_ready({**asset, "active": True, "verification_status": "verified"}, []) is False


def test_duplicate_drive_ids_are_flagged_without_deletion():
    db = FakeDB()
    service = AssetRegistryService(db)
    one = run(service.create_asset(payload(folder="one"), ADMIN))
    two = run(service.create_asset(payload(filename="copy.wav", folder="two"), ADMIN))
    assert run(service.refresh_duplicates("tenant-a")) == 2
    assert run(service.get_asset("tenant-a", one["asset_id"]))["is_duplicate"] is True
    assert run(service.get_asset("tenant-a", two["asset_id"]))["is_duplicate"] is True
    assert len(db.audio_assets.rows) == 2


def test_tenant_isolation_for_assets_and_mappings():
    db = FakeDB()
    service = AssetRegistryService(db)
    verified_asset(service)
    verified_asset(service, OTHER_ADMIN, filename="other.wav", file_id="other-file-123456")
    assert len(run(service.list_assets("tenant-a"))) == 1
    assert len(run(service.list_assets("tenant-b"))) == 1
    other_id = db.audio_assets.rows[1]["asset_id"]
    assert run(service.get_asset("tenant-a", other_id)) is None


def test_missing_file_is_flagged_and_deactivated():
    db = FakeDB()
    service = AssetRegistryService(db)
    asset = verified_asset(service)
    run(service.save_mapping("tenant-a", asset["asset_id"], approved_mapping(), ADMIN))
    run(service.update_asset("tenant-a", asset["asset_id"], AssetUpdateInput(active=True), ADMIN))
    missing = run(service.apply_verification("tenant-a", asset["asset_id"], ADMIN, missing=True))
    assert missing["verification_status"] == "missing"
    assert missing["active"] is False and missing["production_ready"] is False


def test_mapping_validation_requires_explicit_associations():
    assert validate_mapping(category="core_session", programme="shakti", session_number=2)["session_number"] == 2
    for kwargs in (
        {"category": "planetary_sound"},
        {"category": "core_session", "programme": "shakti"},
        {"category": "nakshatra_deity"},
        {"category": "other"},
    ):
        try:
            validate_mapping(**kwargs)
            assert False, kwargs
        except ValueError:
            pass


def test_non_admin_is_denied_and_admin_api_is_tenant_scoped():
    db = FakeDB()
    service = AssetRegistryService(db)
    verified_asset(service)
    current = {**ADMIN, "role": "user"}
    app = FastAPI()
    app.include_router(router)
    app.dependency_overrides[get_current_user] = lambda: current
    app.dependency_overrides[get_registry] = lambda: service
    app.dependency_overrides[get_drive] = lambda: GoogleDriveAssetService()
    client = TestClient(app)
    denied = client.get("/admin/sound-therapy/assets")
    assert denied.status_code == 403
    current["role"] = "admin"
    allowed = client.get("/admin/sound-therapy/assets")
    assert allowed.status_code == 200
    assert len(allowed.json()["items"]) == 1
    assert allowed.json()["items"][0]["tenant_id"] == "tenant-a"


def test_drive_status_and_errors_do_not_expose_credentials():
    drive = GoogleDriveAssetService(service_account_json='{"private_key":"not-a-real-key"}')
    status = drive.status(["authorised-folder"])
    assert status["ready"] is True
    assert "private_key" not in str(status)
    assert "not-a-real-key" not in str(status)
    redacted = safe_error(Exception("access_token=secret-value Bearer abc.def.ghi"))
    assert "secret-value" not in redacted and "abc.def.ghi" not in redacted
    json_error = safe_error(Exception('{"private_key":"not-a-real-key","client_secret":"hidden"}'))
    assert "not-a-real-key" not in json_error and "hidden" not in json_error


class Request:
    def __init__(self, value):
        self.value = value

    def execute(self):
        if isinstance(self.value, Exception):
            raise self.value
        return copy.deepcopy(self.value)


class Files:
    def get(self, fileId, **kwargs):
        return Request({"id": fileId, "name": "Test Root", "mimeType": "application/vnd.google-apps.folder", "trashed": False})

    def list(self, q, **kwargs):
        if "'root' in parents" in q:
            return Request({"files": [
                {"id": "sub", "name": "Planets", "mimeType": "application/vnd.google-apps.folder", "parents": ["root"]},
                {"id": "audio-1", "name": "approved-test.wav", "mimeType": "audio/wav", "size": "100", "parents": ["root"]},
                {"id": "note-1", "name": "ignore.txt", "mimeType": "text/plain", "parents": ["root"]},
            ]})
        return Request({"files": []})


class DriveClient:
    def files(self):
        return Files()


def test_recursive_drive_discovery_filters_audio_without_inferring_mapping():
    drive = GoogleDriveAssetService()
    drive._client = DriveClient()
    items = run(drive.discover(["root"]))
    assert len(items) == 1
    assert items[0]["id"] == "audio-1"
    assert items[0]["root_folder_id"] == "root"
    assert items[0]["folder_path"] == "Test Root"
    assert "planet" not in items[0] and "category" not in items[0]


def test_phase_2_exposes_no_later_phase_endpoints():
    paths = [route.path for route in router.routes]
    forbidden = ("recommend", "playlist", "customer", "notification", "activation", "programme-generation")
    assert all(not any(word in path for word in forbidden) for path in paths)


class SyncDrive:
    items = [{"id": "sync-audio-1", "name": "sync-test.mp3", "mimeType": "audio/mpeg",
              "size": "200", "folder_id": "folder-a", "root_folder_id": "folder-a",
              "folder_path": "Test", "md5Checksum": "sync-checksum"}]

    async def discover(self, folder_ids):
        return copy.deepcopy(self.items)


def test_sync_job_is_repeatable_and_marks_disappeared_files_missing():
    db = FakeDB()
    registry = AssetRegistryService(db)
    run(registry.set_folders("tenant-a", ["folder-a"], ADMIN))
    drive = SyncDrive()
    with patch.dict(sys.modules, {"db": SimpleNamespace(db=db)}), \
         patch.object(GoogleDriveAssetService, "from_env", return_value=drive):
        first = run(enqueue_drive_sync(db, "tenant-a", ADMIN))
        run(run_drive_sync_job(first["job_id"]))
        assert db.automation_jobs.rows[0]["status"] == "completed"
        assert db.google_drive_sync_logs.rows[0]["created"] == 1
        assert db.audio_assets.rows[0]["verification_status"] == "verified"
        assert db.audio_assets.rows[0]["mapping_status"] == "unmapped"
        drive.items = []
        second = run(enqueue_drive_sync(db, "tenant-a", ADMIN))
        run(run_drive_sync_job(second["job_id"]))
        assert second["job_id"] != first["job_id"]
        assert db.google_drive_sync_logs.rows[1]["missing"] == 1
        assert db.audio_assets.rows[0]["verification_status"] == "missing"
        assert db.audio_assets.rows[0]["active"] is False


def test_revoking_mapping_approval_deactivates_asset():
    db = FakeDB()
    service = AssetRegistryService(db)
    asset = verified_asset(service)
    run(service.save_mapping("tenant-a", asset["asset_id"], approved_mapping(), ADMIN))
    run(service.update_asset("tenant-a", asset["asset_id"], AssetUpdateInput(active=True), ADMIN))
    revoked = run(service.save_mapping("tenant-a", asset["asset_id"], approved_mapping(False), ADMIN))
    assert revoked["mapping_status"] == "needs_review"
    assert revoked["active"] is False and revoked["production_ready"] is False


def test_mapping_correction_replaces_selected_mapping_and_preserves_audit():
    db = FakeDB()
    service = AssetRegistryService(db)
    asset = verified_asset(service)
    mapped = run(service.save_mapping("tenant-a", asset["asset_id"], approved_mapping(), ADMIN))
    mapping_id = mapped["mappings"][0]["mapping_id"]
    corrected = run(service.save_mapping("tenant-a", asset["asset_id"], MappingInput(
        mapping_id=mapping_id, category="planetary_sound", planet="sun", programme="shakti",
        approve=True, reason="Corrected programme assignment",
    ), ADMIN))
    assert len(corrected["mappings"]) == 1
    assert corrected["mappings"][0]["mapping_id"] == mapping_id
    assert corrected["mappings"][0]["programme"] == "shakti"
    audit = db.programme_audit_logs.rows[-1]
    assert audit["before"]["programme"] == "prarambh"
    assert audit["after"]["programme"] == "shakti"
    assert audit["reason"] == "Corrected programme assignment"
