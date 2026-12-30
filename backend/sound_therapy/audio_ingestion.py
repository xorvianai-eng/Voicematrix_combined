"""Resumable Drive-to-R2 ingestion into the existing VoiceMatrix Asset Registry."""

import hashlib
import os
import re
import tempfile
import uuid
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import parse_qs, urlparse

import soundfile as sf

from .audio_storage import CloudflareR2Storage, StorageError, sha256_file
from .constants import extension_for
from .drive import DriveFileMissing, DriveRequestError, GoogleDriveAssetService, safe_error
from .registry import AssetRegistryService, clean, tenant_for, utcnow


class IngestionError(ValueError):
    pass


def parse_drive_source(value: str) -> dict:
    """Extract a file/folder ID without treating a share link as proof of access."""
    text = (value or "").strip()
    if len(text) > 2048 or not text:
        raise IngestionError("A valid Google Drive file or folder link is required.")
    parsed = urlparse(text)
    if parsed.scheme not in {"http", "https"} or (parsed.hostname or "").lower() != "drive.google.com":
        raise IngestionError("Only drive.google.com HTTP(S) links are accepted.")
    kind = "folder" if "/folders/" in parsed.path else "file"
    match = re.search(r"/(?:file/d|folders|d)/([A-Za-z0-9_-]{8,160})", parsed.path)
    file_id = match.group(1) if match else (parse_qs(parsed.query).get("id") or [None])[0]
    if not file_id or not re.fullmatch(r"[A-Za-z0-9_-]{8,160}", file_id):
        raise IngestionError("The Google Drive link does not contain a valid file or folder ID.")
    return {"id": file_id, "kind": kind, "source_link": text}


def validate_audio_file(path, extension: str) -> dict:
    """Decode the actual bytes; extension or MIME metadata alone is insufficient."""
    try:
        with sf.SoundFile(str(path)) as audio:
            actual = (audio.format or "").upper()
            expected = "MP3" if extension == "mp3" else "WAV"
            if actual != expected or audio.frames <= 0 or audio.samplerate <= 0 or audio.channels <= 0:
                raise IngestionError("The downloaded file is not a readable non-empty MP3/WAV recording.")
            return {
                "duration_seconds": round(audio.frames / audio.samplerate, 3),
                "sample_rate": int(audio.samplerate), "channels": int(audio.channels),
                "decoded_format": actual,
            }
    except IngestionError:
        raise
    except Exception as exc:
        raise IngestionError("The downloaded audio is corrupt, unsupported, or cannot be decoded.") from exc


class AudioIngestionService:
    def __init__(self, db, drive=None, storage=None, *, evidence_mode="live"):
        self.db = db
        self.drive = drive or GoogleDriveAssetService.from_env()
        self.storage = storage or CloudflareR2Storage.from_env()
        self.registry = AssetRegistryService(db)
        self.evidence_mode = evidence_mode

    async def _log(self, tenant_id: str, run_id: str, source: dict, **values) -> dict:
        row = {
            "ingestion_id": str(uuid.uuid4()), "run_id": run_id, "tenant_id": tenant_id,
            "source_drive_file_id": source.get("id"), "original_share_link": source.get("source_link"),
            "asset_id": values.get("asset_id"), "filename": values.get("filename"),
            "file_size_bytes": values.get("file_size_bytes"), "duration_seconds": values.get("duration_seconds"),
            "format": values.get("format"), "sha256_checksum": values.get("sha256_checksum"),
            "ingested_at": utcnow(), "transfer_status": values.get("transfer_status", "pending"),
            "verification_status": values.get("verification_status", "pending"),
            "error": (values.get("error") or "")[:400], "evidence_mode": self.evidence_mode,
        }
        await self.db.audio_ingestion_logs.insert_one(row)
        return clean(row)

    @staticmethod
    def _source_metadata(metadata: dict) -> dict:
        return {key: metadata.get(key) for key in (
            "id", "name", "mimeType", "parents", "size", "md5Checksum", "version",
            "modifiedTime", "createdTime", "trashed",
        ) if metadata.get(key) is not None}

    async def _register_source(self, tenant_id: str, metadata: dict, source_link: str, admin: dict) -> tuple[dict, bool]:
        existing = await self.db.audio_assets.find_one({
            "tenant_id": tenant_id, "google_drive_file_id": metadata["id"],
        })
        now = utcnow()
        if not existing:
            asset_id = str(uuid.uuid4())
            asset = {
                "asset_id": asset_id, "tenant_id": tenant_id,
                "google_drive_file_id": metadata["id"], "source_share_link": source_link,
                "filename": metadata.get("name") or "Untitled audio",
                "folder_path": metadata.get("folder_path") or "", "folder_id": metadata.get("folder_id") or "",
                "root_folder_id": metadata.get("root_folder_id"), "mime_type": metadata.get("mimeType") or "",
                "file_extension": extension_for(metadata.get("name", ""), metadata.get("mimeType", "")),
                "duration_seconds": None, "file_size_bytes": int(metadata.get("size") or 0) or None,
                "version": 1, "drive_version": str(metadata.get("version") or ""),
                "content_checksum": metadata.get("md5Checksum"), "sha256_checksum": None,
                "source_metadata": self._source_metadata(metadata),
                "drive_modified_at": metadata.get("modifiedTime"), "drive_access_status": "verified",
                "active": False, "verification_status": "verified", "mapping_status": "unmapped",
                "audio_validation_status": "pending", "storage_provider": "r2", "storage_bucket": None,
                "storage_object_key": None, "storage_status": "pending", "storage_verified_at": None,
                "availability_status": "pending", "ingestion_status": "downloaded",
                "activation_family": None, "is_duplicate": False, "duplicate_of": None,
                "version_history": [], "last_sync_at": now, "last_verified_at": now,
                "last_ingestion_at": now, "created_at": now, "updated_at": now,
                "created_by": str(admin.get("_id") or admin.get("id") or "audio_ingestion"),
            }
            await self.db.audio_assets.insert_one(asset)
            return asset, True
        changed = bool(
            existing.get("content_checksum") and metadata.get("md5Checksum")
            and existing["content_checksum"] != metadata["md5Checksum"]
        )
        version = int(existing.get("version") or 1) + (1 if changed else 0)
        updates = {
            "filename": metadata.get("name") or existing.get("filename"),
            "source_share_link": source_link or existing.get("source_share_link"),
            "source_metadata": self._source_metadata(metadata),
            "file_size_bytes": int(metadata.get("size") or 0) or existing.get("file_size_bytes"),
            "mime_type": metadata.get("mimeType") or existing.get("mime_type"),
            "file_extension": extension_for(metadata.get("name", ""), metadata.get("mimeType", "")),
            "content_checksum": metadata.get("md5Checksum") or existing.get("content_checksum"),
            "drive_modified_at": metadata.get("modifiedTime"), "drive_version": str(metadata.get("version") or ""),
            "verification_status": "verified", "drive_access_status": "verified",
            "last_verified_at": now, "last_ingestion_at": now, "updated_at": now, "version": version,
        }
        if changed:
            history = {key: existing.get(key) for key in (
                "version", "content_checksum", "sha256_checksum", "storage_object_key",
                "storage_bucket", "file_size_bytes", "filename", "drive_modified_at",
            )}
            history["archived_at"] = now
            await self.db.audio_assets.update_one({"_id": existing["_id"]}, {"$push": {"version_history": history}})
            updates.update({
                "active": False, "audio_validation_status": "pending", "storage_status": "pending",
                "storage_object_key": None, "storage_bucket": None, "storage_verified_at": None,
                "availability_status": "pending", "ingestion_status": "downloaded",
            })
        await self.db.audio_assets.update_one({"_id": existing["_id"]}, {"$set": updates})
        return {**existing, **updates}, changed

    async def ingest_one(self, tenant_id: str, source_link: str, admin: dict, run_id: str,
                         *, metadata: dict | None = None, force: bool = False) -> dict:
        source = {"id": metadata.get("id") if metadata else None, "source_link": source_link}
        asset = None
        try:
            if not source["id"]:
                source = parse_drive_source(source_link)
                if source["kind"] != "file":
                    raise IngestionError("A folder link must be scanned as a folder, not ingested as audio.")
            metadata = metadata or await self.drive.verify(source["id"])
            source["id"] = metadata["id"]
            asset, changed = await self._register_source(tenant_id, metadata, source_link, admin)
            if not force and not changed and asset.get("storage_status") == "verified" and asset.get("audio_validation_status") == "valid":
                verification = await self.storage.verify(
                    key=asset["storage_object_key"], expected_sha256=asset["sha256_checksum"],
                    expected_size=asset["file_size_bytes"], expected_content_type=asset["mime_type"],
                )
                await self.db.audio_assets.update_one(
                    {"tenant_id": tenant_id, "asset_id": asset["asset_id"]},
                    {"$set": {"ingestion_status": "ready", "availability_status": "available",
                              "storage_verified_at": utcnow(), "updated_at": utcnow()}},
                )
                return await self._log(tenant_id, run_id, source, asset_id=asset["asset_id"],
                    filename=asset["filename"], file_size_bytes=asset["file_size_bytes"],
                    duration_seconds=asset.get("duration_seconds"), format=asset.get("file_extension"),
                    sha256_checksum=asset.get("sha256_checksum"), transfer_status="deduplicated",
                    verification_status=verification["verified"] and "ready" or "pending")
            with tempfile.TemporaryDirectory(prefix="vm-audio-ingest-") as folder:
                extension = extension_for(metadata.get("name", ""), metadata.get("mimeType", ""))
                if extension not in {"mp3", "wav"}:
                    raise IngestionError("The source is not a supported MP3/WAV audio file.")
                path = Path(folder) / f"source.{extension}"
                await self.drive.download_to_path(source["id"], path)
                if not path.is_file() or path.stat().st_size == 0:
                    raise IngestionError("The Drive download was empty or incomplete.")
                checksum = sha256_file(path)
                audio = validate_audio_file(path, extension)
                content = path.read_bytes()
            canonical = await self.db.audio_assets.find_one({
                "tenant_id": tenant_id, "sha256_checksum": checksum,
                "asset_id": {"$ne": asset["asset_id"]},
            })
            if canonical:
                await self.db.audio_assets.update_one(
                    {"tenant_id": tenant_id, "asset_id": asset["asset_id"]},
                    {"$set": {"sha256_checksum": checksum, "is_duplicate": True,
                              "duplicate_of": canonical["asset_id"], "active": False,
                              "ingestion_status": "duplicate", "availability_status": "duplicate",
                              "updated_at": utcnow()}},
                )
                return await self._log(tenant_id, run_id, source, asset_id=asset["asset_id"],
                    filename=asset["filename"], file_size_bytes=len(content), format=extension,
                    duration_seconds=audio["duration_seconds"], sha256_checksum=checksum,
                    transfer_status="duplicate", verification_status="duplicate", error="Duplicate content was not uploaded.")
            key = self.storage.object_key(asset["asset_id"], int(asset["version"]), extension)
            content_type = "audio/mpeg" if extension == "mp3" else "audio/wav"
            stored = await self.storage.upload(key=key, content=content, content_type=content_type,
                sha256=checksum, asset_id=asset["asset_id"], version=int(asset["version"]))
            now = utcnow()
            updates = {
                "sha256_checksum": checksum, "duration_seconds": audio["duration_seconds"],
                "audio_sample_rate": audio["sample_rate"], "audio_channels": audio["channels"],
                "audio_validation_status": "valid", "file_size_bytes": len(content),
                "mime_type": content_type, "file_extension": extension,
                "storage_provider": "r2", "storage_bucket": stored["bucket"],
                "storage_object_key": key, "storage_status": "verified",
                "storage_verified_at": now, "availability_status": "available",
                "ingestion_status": "ready", "last_ingestion_at": now, "updated_at": now,
            }
            await self.db.audio_assets.update_one(
                {"tenant_id": tenant_id, "asset_id": asset["asset_id"]}, {"$set": updates},
            )
            await self.registry.refresh_duplicates(tenant_id)
            await self.registry.audit(tenant_id, admin, "audio_ingested_to_r2", "audio_asset", asset["asset_id"],
                after={"version": asset["version"], "sha256_checksum": checksum,
                       "storage_verified": True, "deduplicated": stored["deduplicated"]})
            return await self._log(tenant_id, run_id, source, asset_id=asset["asset_id"],
                filename=asset["filename"], file_size_bytes=len(content), format=extension,
                duration_seconds=audio["duration_seconds"], sha256_checksum=checksum,
                transfer_status="deduplicated" if stored["deduplicated"] else "transferred",
                verification_status="ready")
        except Exception as exc:
            message = safe_error(exc)
            if asset:
                updates = {"ingestion_status": "failed", "availability_status": "unavailable", "updated_at": utcnow()}
                if isinstance(exc, DriveFileMissing):
                    updates.update({"verification_status": "missing", "drive_access_status": "missing", "active": False})
                elif isinstance(exc, DriveRequestError):
                    updates["drive_access_status"] = "inaccessible"
                elif isinstance(exc, StorageError):
                    updates["storage_status"] = "failed"
                await self.db.audio_assets.update_one(
                    {"tenant_id": tenant_id, "asset_id": asset["asset_id"]}, {"$set": updates},
                )
            return await self._log(tenant_id, run_id, source, asset_id=(asset or {}).get("asset_id"),
                filename=(metadata or {}).get("name"), transfer_status="failed",
                verification_status="missing" if isinstance(exc, DriveFileMissing) else "failed", error=message)

    async def reverify_asset(self, tenant_id: str, asset: dict) -> str:
        try:
            await self.storage.verify(
                key=asset["storage_object_key"], expected_sha256=asset["sha256_checksum"],
                expected_size=asset["file_size_bytes"], expected_content_type=asset["mime_type"], download=True,
            )
            await self.db.audio_assets.update_one(
                {"tenant_id": tenant_id, "asset_id": asset["asset_id"]},
                {"$set": {"storage_status": "verified", "storage_verified_at": utcnow(),
                          "ingestion_status": "ready", "availability_status": "available", "updated_at": utcnow()}},
            )
            return "verified"
        except Exception:
            await self.db.audio_assets.update_one(
                {"tenant_id": tenant_id, "asset_id": asset["asset_id"]},
                {"$set": {"storage_status": "failed", "availability_status": "unavailable",
                          "active": False, "updated_at": utcnow()}},
            )
            return "failed"

    async def run(self, tenant_id: str, admin: dict, *, source_links: list[str] | None = None,
                  mode: str = "incremental", force: bool = False) -> dict:
        run_id = str(uuid.uuid4())
        source_links = source_links or []
        run = {
            "run_id": run_id, "tenant_id": tenant_id, "mode": mode, "status": "running",
            "evidence_mode": self.evidence_mode, "started_at": utcnow(), "completed_at": None,
            "discovered": 0, "accessible": 0, "valid_audio": 0, "transferred": 0,
            "failed": 0, "duplicates": 0, "deduplicated": 0, "errors": [],
            "requested_by": str(admin.get("_id") or admin.get("id") or ""),
        }
        await self.db.audio_ingestion_runs.insert_one(run)
        results = []
        try:
            if mode == "reverify":
                assets = await self.db.audio_assets.find({
                    "tenant_id": tenant_id, "storage_object_key": {"$ne": None},
                }).to_list(10000)
                run["discovered"] = len(assets)
                for asset in assets:
                    outcome = await self.reverify_asset(tenant_id, asset)
                    run["transferred" if outcome == "verified" else "failed"] += 1
            else:
                work = []
                if mode == "retry_failed":
                    logs = await self.db.audio_ingestion_logs.find({
                        "tenant_id": tenant_id, "transfer_status": "failed",
                    }).sort("ingested_at", -1).to_list(1000)
                    seen = set()
                    for row in logs:
                        if row.get("original_share_link") and row["original_share_link"] not in seen:
                            seen.add(row["original_share_link"]); work.append(row["original_share_link"])
                else:
                    work.extend(source_links)
                if not work:
                    folder_ids = await self.registry.get_folders(tenant_id)
                    discovered = await self.drive.discover(folder_ids)
                    for metadata in discovered:
                        link = f"https://drive.google.com/file/d/{metadata['id']}/view"
                        results.append(await self.ingest_one(tenant_id, link, admin, run_id, metadata=metadata, force=force))
                    if mode == "full":
                        await self.registry.mark_missing_unseen(tenant_id, folder_ids, {row["id"] for row in discovered}, run_id)
                for link in work:
                    source = parse_drive_source(link)
                    if source["kind"] == "folder":
                        discovered = await self.drive.discover([source["id"]])
                        for metadata in discovered:
                            item_link = f"https://drive.google.com/file/d/{metadata['id']}/view"
                            results.append(await self.ingest_one(tenant_id, item_link, admin, run_id, metadata=metadata, force=force))
                    else:
                        results.append(await self.ingest_one(tenant_id, link, admin, run_id, force=force))
                run["discovered"] = len(results)
                run["accessible"] = sum(row["verification_status"] != "missing" for row in results)
                run["valid_audio"] = sum(bool(row.get("duration_seconds")) for row in results)
                run["transferred"] = sum(row["transfer_status"] == "transferred" for row in results)
                run["failed"] = sum(row["transfer_status"] == "failed" for row in results)
                run["duplicates"] = sum(row["transfer_status"] == "duplicate" for row in results)
                run["deduplicated"] = sum(row["transfer_status"] == "deduplicated" for row in results)
            run["status"] = "completed_with_errors" if run["failed"] else "completed"
        except Exception as exc:
            run["status"] = "failed"
            run["errors"] = [safe_error(exc)]
        run["completed_at"] = utcnow()
        await self.db.audio_ingestion_runs.update_one(
            {"tenant_id": tenant_id, "run_id": run_id}, {"$set": run},
        )
        return {**clean(run), "results": results}

    async def overview(self, tenant_id: str) -> dict:
        assets = await self.db.audio_assets.find({"tenant_id": tenant_id}).to_list(10000)
        logs = await self.db.audio_ingestion_logs.find({"tenant_id": tenant_id}).to_list(10000)
        ready = [row for row in assets if row.get("storage_status") == "verified"]
        assembly_ready = 0
        for row in assets:
            decorated = await self.registry.get_asset(tenant_id, row["asset_id"])
            assembly_ready += bool(decorated and decorated.get("programme_assembly_ready"))
        return {
            "total_links_discovered": len({row.get("google_drive_file_id") for row in assets if row.get("google_drive_file_id")}),
            "accessible_files": sum(row.get("verification_status") == "verified" for row in assets),
            "valid_audio_files": sum(row.get("audio_validation_status") == "valid" for row in assets),
            "successfully_transferred_assets": len(ready),
            "failed_transfers": sum(row.get("transfer_status") == "failed" for row in logs),
            "duplicates": sum(bool(row.get("is_duplicate")) for row in assets),
            "assets_pending_verification": len(assets) - assembly_ready,
            "total_storage_bytes": sum(int(row.get("file_size_bytes") or 0) for row in ready),
            "real_infrastructure_verified": any(row.get("evidence_mode") == "live" and row.get("verification_status") == "ready" for row in logs),
        }

    async def inventory(self, tenant_id: str) -> list[dict]:
        rows = await self.db.audio_assets.find({
            "tenant_id": tenant_id, "storage_object_key": {"$ne": None},
        }).sort("updated_at", -1).to_list(10000)
        return [{key: row.get(key) for key in (
            "asset_id", "filename", "version", "storage_bucket", "storage_object_key",
            "mime_type", "duration_seconds", "file_size_bytes", "sha256_checksum",
            "storage_status", "storage_verified_at", "ingestion_status", "availability_status",
        )} for row in rows]

    async def list_runs(self, tenant_id: str) -> list[dict]:
        rows = await self.db.audio_ingestion_runs.find({"tenant_id": tenant_id}).sort("started_at", -1).limit(50).to_list(50)
        return [clean(row) for row in rows]

    async def list_logs(self, tenant_id: str) -> list[dict]:
        rows = await self.db.audio_ingestion_logs.find({"tenant_id": tenant_id}).sort("ingested_at", -1).limit(100).to_list(100)
        return [clean(row) for row in rows]
