"""Phase 6 real-MP3 validation gate with explicit fixture/real evidence separation."""

import hashlib
import io
import uuid
from datetime import datetime, timezone

import soundfile as sf
from bson import ObjectId

from .delivery import ProgrammeDeliveryService
from .delivery_models import PlaybackGrantInput
from .drive import GoogleDriveAssetService
from .registry import AssetRegistryService, clean

FIXTURE_VERIFIED = "FIXTURE VERIFIED"
REAL_ASSET_VERIFIED = "REAL ASSET VERIFIED"
PLAYBACK_VERIFIED = "PLAYBACK VERIFIED"
MAPPING_MISMATCH = "MAPPING_MISMATCH"
NOT_YET_VALIDATED = "NOT YET VALIDATED"
STATUSES = {FIXTURE_VERIFIED, REAL_ASSET_VERIFIED, PLAYBACK_VERIFIED, MAPPING_MISMATCH, NOT_YET_VALIDATED}


def utcnow() -> str:
    return datetime.now(timezone.utc).isoformat()


class AudioValidationError(ValueError):
    pass


class AudioAssetValidationService:
    """Validates approved pinned items; fixtures can never produce real verification."""

    def __init__(self, db, drive=None, *, fixture_mode: bool = False):
        self.db = db
        self.fixture_mode = fixture_mode
        self.drive = drive or GoogleDriveAssetService.from_env()
        self.registry = AssetRegistryService(db)
        self.delivery = (ProgrammeDeliveryService(db, drive=self.drive) if fixture_mode
                         else ProgrammeDeliveryService(db))
        self.real_driver = isinstance(self.drive, GoogleDriveAssetService) and not fixture_mode

    @staticmethod
    def _checksum(content: bytes) -> str:
        return hashlib.md5(content, usedforsecurity=False).hexdigest()

    @staticmethod
    def _decode_mp3(content: bytes) -> float:
        with sf.SoundFile(io.BytesIO(content)) as audio:
            if audio.format != "MP3" or audio.frames <= 0 or audio.samplerate <= 0:
                raise AudioValidationError("The selected file is not a readable MP3 recording.")
            return round(audio.frames / audio.samplerate, 3)

    async def _mapping_check(self, package: dict, item: dict, asset: dict | None) -> tuple[list[str], dict]:
        mismatches = []
        mapping = {"planetary": "Not verified", "programme_session": "Not verified", "approved_mapping": False}
        if not asset:
            return ["The approved selected registry asset is missing."], mapping
        if asset.get("filename") != item.get("audio_title"):
            mismatches.append("The selected registry filename differs from the approved playlist MP3.")
        if not str(asset.get("filename", "")).lower().endswith(".mp3") or asset.get("mime_type") != "audio/mpeg" or item.get("file_format") != "mp3":
            mismatches.append("The expected and selected files must both be MP3 audio/mpeg assets.")
        if asset.get("version") != item.get("asset_version"):
            mismatches.append("The current asset version differs from the approved pinned playlist version.")
        if not asset.get("active") or asset.get("verification_status") != "verified" or asset.get("is_duplicate"):
            mismatches.append("The selected asset is not currently active, verified, and non-duplicate.")
        expected_duration = float(item.get("duration_seconds") or 0)
        if expected_duration <= 0 or float(asset.get("duration_seconds") or 0) != expected_duration:
            mismatches.append("The registry duration differs from the approved playlist duration.")
        mappings = asset.get("mappings") or []
        expected_ids = set(item.get("mapping_ids") or [])
        approved = [row for row in mappings if row.get("mapping_id") in expected_ids and row.get("approval_status") == "approved"]
        if {row.get("mapping_id") for row in approved} != expected_ids or not expected_ids:
            mismatches.append("One or more approved playlist mappings are missing or no longer approved.")
        for row in approved:
            if row.get("programme") != package["programme"]["code"]:
                mismatches.append("A selected mapping belongs to a different programme.")
            if row.get("category") not in (item.get("categories") or [item.get("category")]):
                mismatches.append("A selected mapping category differs from the approved playlist category.")
            if row.get("planet") and row.get("planet") not in (item.get("planets") or [item.get("planet")]):
                mismatches.append("A selected planetary mapping differs from the approved playlist planet.")
            if row.get("session_number") is not None and row.get("session_number") != item.get("session_number"):
                mismatches.append("A selected core-session mapping differs from the approved session number.")
            if row.get("nakshatra") and row.get("nakshatra") != item.get("nakshatra"):
                mismatches.append("A selected Nakshatra mapping differs from the approved playlist assignment.")
        mapping = {
            "planetary": ", ".join(item.get("planets") or ([item["planet"]] if item.get("planet") else [])) or "Not planet-specific",
            "programme_session": (
                f"{package['programme']['name']} · Core session {item['session_number']}"
                if item.get("session_number") else
                f"{package['programme']['name']} · {', '.join(item.get('categories') or [item.get('category')])}"
                + (f" · {item['nakshatra']}" if item.get("nakshatra") else "")
            ),
            "approved_mapping": not mismatches,
        }
        others = await self.db.audio_assets.find({
            "tenant_id": package["tenant_id"], "asset_id": {"$ne": asset["asset_id"]},
        }).to_list(10000)
        for other in others:
            same_identity = asset.get("google_drive_file_id") and other.get("google_drive_file_id") == asset.get("google_drive_file_id")
            same_content = asset.get("content_checksum") and other.get("content_checksum") == asset.get("content_checksum")
            if same_identity or same_content:
                mismatches.append("Another registry recording has the same Drive identity or content checksum.")
                break
        return list(dict.fromkeys(mismatches)), mapping

    async def _playback_check(self, package: dict, item: dict, expected_content: bytes, now: datetime | None) -> tuple[bool, str]:
        user = await self.db.users.find_one({"_id": ObjectId(package["customer_id"])})
        if not user:
            return False, "Playback is not yet validated: the programme customer is unavailable."
        actor = {"_id": user["_id"], "tenant_id": package["tenant_id"], "role": "user"}
        try:
            detail = await self.delivery.customer_detail(actor, package["programme_id"], now)
            sessions = [row for row in detail["todays_sessions"] if row["item_id"] == item["item_id"]]
            if not sessions:
                return False, "Playback is not yet validated: this item is not in today’s active scheduled sessions."
            grant = await self.delivery.issue_playback(
                actor, package["programme_id"], PlaybackGrantInput(session_id=sessions[0]["session_id"]), now,
            )
            token = grant["playback_url"].rsplit("/", 1)[-1]
            content, _, _ = await self.delivery.playback_content(token, now)
        except Exception:
            return False, "Playback is not yet validated through an active Phase 5 grant for this item."
        if content != expected_content:
            return False, "Playback bytes did not match the validated approved recording."
        return True, "The exact approved pinned recording passed the Phase 5 grant and playback-content path."

    async def validate(self, tenant_id: str, programme_id: str, admin: dict,
                       now: datetime | None = None) -> dict:
        package = await self.db.personalised_programmes.find_one({"tenant_id": tenant_id, "programme_id": programme_id})
        if not package:
            raise AudioValidationError("Personalised programme not found.")
        if package.get("status") != "approved" or package.get("review_status") != "approved":
            raise AudioValidationError("Audio validation requires an administrator-approved Phase 4 programme.")
        items = await self.db.programme_playlist_items.find({
            "tenant_id": tenant_id, "programme_id": programme_id,
        }).sort("sequence", 1).to_list(2000)
        folder_ids = await self.registry.get_folders(tenant_id)
        provider_ready = self.fixture_mode
        if self.real_driver:
            try:
                provider_ready = bool(folder_ids and self.drive.status(folder_ids).get("ready"))
            except Exception:
                provider_ready = False
        report_id = str(uuid.uuid4())
        stored_rows = []
        for item in items:
            asset = await self.registry.get_asset(tenant_id, item["asset_id"])
            mismatches, mapping = await self._mapping_check(package, item, asset)
            notes = []
            file_status = NOT_YET_VALIDATED
            playback_status = NOT_YET_VALIDATED
            actual_name = asset.get("filename") if asset else "No selected MP3"
            actual_duration = None
            provider_attempted = False
            playback_match = True
            if not mismatches and provider_ready:
                provider_attempted = True
                try:
                    metadata = await self.drive.verify(asset["google_drive_file_id"])
                    actual_name = metadata.get("name") or actual_name
                    if metadata.get("id") != asset["google_drive_file_id"] or metadata.get("trashed"):
                        mismatches.append("Actual Drive file identity does not match the approved private registry asset.")
                    if metadata.get("name") != item["audio_title"] or metadata.get("mimeType") != "audio/mpeg":
                        mismatches.append("Actual Drive filename or MP3 metadata differs from the approved playlist item.")
                    if self.real_driver:
                        if asset.get("root_folder_id") not in folder_ids:
                            mismatches.append("The registry asset is not assigned to an authorised validation repository root.")
                        if asset.get("folder_id") and asset.get("folder_id") not in (metadata.get("parents") or []):
                            mismatches.append("The actual Drive parent differs from the authorised registry folder.")
                    expected_checksum = asset.get("content_checksum")
                    if not expected_checksum or not metadata.get("md5Checksum"):
                        mismatches.append("Registry and Drive MD5 checksums are required for file-integrity validation.")
                    content, _, _ = await self.drive.download_for_delivery(asset["google_drive_file_id"])
                    actual_checksum = self._checksum(content)
                    if actual_checksum != expected_checksum or actual_checksum != metadata.get("md5Checksum"):
                        mismatches.append("Downloaded MP3 integrity does not match the registry and Drive checksums.")
                    if int(metadata.get("size") or 0) != len(content):
                        mismatches.append("Downloaded MP3 size differs from actual Drive metadata.")
                    if asset.get("file_size_bytes") and int(asset["file_size_bytes"]) != len(content):
                        mismatches.append("Downloaded MP3 size differs from the registry file size.")
                    actual_duration = self._decode_mp3(content)
                    tolerance = max(1.0, float(item["duration_seconds"]) * 0.02)
                    if abs(actual_duration - float(item["duration_seconds"])) > tolerance:
                        mismatches.append("Decoded MP3 duration differs from the approved pinned duration.")
                    if not mismatches:
                        file_status = FIXTURE_VERIFIED if self.fixture_mode else REAL_ASSET_VERIFIED
                        if self.fixture_mode:
                            playback_status = FIXTURE_VERIFIED
                            notes.append("Fixture metadata, bytes, integrity, and MP3 decode passed; this is not real repository evidence.")
                        else:
                            playback_match, playback_note = await self._playback_check(package, item, content, now)
                            notes.append(playback_note)
                            if playback_match:
                                playback_status = PLAYBACK_VERIFIED
                            elif playback_note.startswith("Playback bytes"):
                                mismatches.append(playback_note)
                except Exception:
                    mismatches.append("Authorised provider identity, integrity, MP3 decode, or duration validation could not be completed.")
            elif not mismatches:
                notes.append("Authorised Google Drive repository and final MP3 mappings have not been validated.")
            if mismatches:
                status = MAPPING_MISMATCH
            elif self.fixture_mode and file_status == FIXTURE_VERIFIED:
                status = FIXTURE_VERIFIED
            elif playback_status == PLAYBACK_VERIFIED:
                status = PLAYBACK_VERIFIED
            elif file_status == REAL_ASSET_VERIFIED:
                status = REAL_ASSET_VERIFIED
            else:
                status = NOT_YET_VALIDATED
            stored_rows.append({
                "validation_result_id": str(uuid.uuid4()), "validation_report_id": report_id,
                "tenant_id": tenant_id, "programme_id": programme_id, "sequence": item["sequence"],
                "asset_id": item["asset_id"], "pinned_asset_version": item["asset_version"],
                "expected_mp3": item["audio_title"], "actual_selected_mp3": actual_name,
                "planetary_mapping": mapping["planetary"], "programme_session_mapping": mapping["programme_session"],
                "expected_duration_seconds": item["duration_seconds"], "actual_duration_seconds": actual_duration,
                "file_verification_status": file_status, "playback_verification_status": playback_status,
                "status": status, "mismatches": list(dict.fromkeys(mismatches)), "notes": notes,
                "provider_attempted": provider_attempted, "created_at": utcnow(),
            })
        for row in stored_rows:
            await self.db.audio_asset_validation_results.insert_one(row)
        statuses = [row["status"] for row in stored_rows]
        if not statuses or any(status == MAPPING_MISMATCH for status in statuses):
            overall = MAPPING_MISMATCH
        elif self.fixture_mode and all(status == FIXTURE_VERIFIED for status in statuses):
            overall = FIXTURE_VERIFIED
        elif all(status == PLAYBACK_VERIFIED for status in statuses):
            overall = PLAYBACK_VERIFIED
        elif all(status in {REAL_ASSET_VERIFIED, PLAYBACK_VERIFIED} for status in statuses):
            overall = REAL_ASSET_VERIFIED
        else:
            overall = NOT_YET_VALIDATED
        report = {
            "validation_report_id": report_id, "tenant_id": tenant_id, "programme_id": programme_id,
            "validation_mode": "fixture" if self.fixture_mode else "authorised_google_drive",
            "overall_status": overall, "expected_mp3_count": len(stored_rows),
            "mismatch_count": sum(status == MAPPING_MISMATCH for status in statuses),
            "not_validated_count": sum(status == NOT_YET_VALIDATED for status in statuses),
            "real_repository_tested": bool(self.real_driver and any(row["provider_attempted"] for row in stored_rows)),
            "real_assets_verified": bool(not self.fixture_mode and overall in {REAL_ASSET_VERIFIED, PLAYBACK_VERIFIED}),
            "playback_verified": bool(not self.fixture_mode and overall == PLAYBACK_VERIFIED),
            "gate_message": (
                "Fixture checks passed only; real Google Drive assets and playback remain unverified."
                if overall == FIXTURE_VERIFIED else
                "All approved MP3 assets and exact-file Phase 5 playback passed authorised repository validation."
                if overall == PLAYBACK_VERIFIED else
                "Real MP3 file checks passed, but exact-file playback is not verified for every item."
                if overall == REAL_ASSET_VERIFIED else
                "One or more identity, integrity, duration, duplicate, mapping, version, or playback mismatches require correction."
                if overall == MAPPING_MISMATCH else
                "Real asset validation is blocked until the authorised Google Drive repository and final mappings are supplied."
            ),
            "created_by": str(admin.get("_id") or admin.get("id") or ""), "created_at": utcnow(),
        }
        await self.db.audio_asset_validation_reports.insert_one(report)
        return await self.detail(tenant_id, programme_id, report_id)

    @staticmethod
    def _public_row(row: dict) -> dict:
        return {key: value for key, value in clean(row).items() if key not in {
            "asset_id", "tenant_id", "programme_id", "validation_report_id", "provider_attempted",
        }}

    async def detail(self, tenant_id: str, programme_id: str, report_id: str | None = None) -> dict:
        query = {"tenant_id": tenant_id, "programme_id": programme_id}
        if report_id:
            query["validation_report_id"] = report_id
        reports = await self.db.audio_asset_validation_reports.find(query).sort("created_at", -1).limit(1).to_list(1)
        if not reports:
            return {
                "programme_id": programme_id, "overall_status": NOT_YET_VALIDATED,
                "validation_mode": "authorised_google_drive", "expected_mp3_count": 0,
                "mismatch_count": 0, "not_validated_count": 0, "real_repository_tested": False,
                "real_assets_verified": False, "playback_verified": False,
                "gate_message": "No real audio validation has run. Fixture tests are not production-audio evidence.",
                "items": [],
            }
        report = clean(reports[0])
        rows = await self.db.audio_asset_validation_results.find({
            "tenant_id": tenant_id, "validation_report_id": report["validation_report_id"],
        }).sort("sequence", 1).to_list(2000)
        report.pop("tenant_id", None)
        report.pop("created_by", None)
        return {**report, "items": [self._public_row(row) for row in rows]}

    async def list_reports(self, tenant_id: str, limit: int = 50) -> list[dict]:
        rows = await self.db.audio_asset_validation_reports.find({"tenant_id": tenant_id}).sort(
            "created_at", -1
        ).limit(limit).to_list(limit)
        return [{key: value for key, value in clean(row).items() if key not in {"tenant_id", "created_by"}} for row in rows]
