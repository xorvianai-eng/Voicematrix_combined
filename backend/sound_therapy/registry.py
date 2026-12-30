"""Tenant-scoped audio asset registry, mappings, sync history, and audit writes."""

import re
import uuid
from datetime import datetime, timezone

from .constants import ASSET_CATEGORIES, extension_for, production_ready, programme_assembly_ready, validate_mapping


def utcnow() -> str:
    return datetime.now(timezone.utc).isoformat()


def tenant_for(user: dict) -> str:
    return str(user.get("tenant_id") or "default")


def actor_for(user: dict) -> dict:
    return {"actor_id": str(user.get("_id") or user.get("id") or ""),
            "actor_email": user.get("email", "")}


def clean(doc: dict | None) -> dict | None:
    if not doc:
        return None
    out = dict(doc)
    out.pop("_id", None)
    return out


class RegistryError(ValueError):
    pass


class AssetRegistryService:
    def __init__(self, db):
        self.db = db

    async def audit(self, tenant_id: str, admin: dict, action: str,
                    entity_type: str, entity_id: str, *, reason: str = "",
                    before: dict | None = None, after: dict | None = None) -> None:
        # Only deliberate business fields are audited; request bodies and secrets are not.
        await self.db.programme_audit_logs.insert_one({
            "audit_id": str(uuid.uuid4()), "tenant_id": tenant_id,
            **actor_for(admin), "action": action, "entity_type": entity_type,
            "entity_id": entity_id, "reason": (reason or "")[:500],
            "before": before or {}, "after": after or {}, "created_at": utcnow(),
        })

    async def mappings_for(self, tenant_id: str, asset_id: str) -> list[dict]:
        rows = await self.db.audio_asset_mappings.find(
            {"tenant_id": tenant_id, "asset_id": asset_id}
        ).sort("created_at", 1).to_list(100)
        return [clean(row) for row in rows]

    async def decorate(self, asset: dict) -> dict:
        asset = clean(asset)
        mappings = await self.mappings_for(asset["tenant_id"], asset["asset_id"])
        asset["mappings"] = mappings
        asset["categories"] = sorted({m["category"] for m in mappings})
        asset["planets"] = sorted({m["planet"] for m in mappings if m.get("planet")})
        asset["programmes"] = sorted({m["programme"] for m in mappings if m.get("programme")})
        asset["nakshatras"] = sorted({m["nakshatra"] for m in mappings if m.get("nakshatra")})
        asset["activation_families"] = sorted({m.get("activation_family") for m in mappings if m.get("activation_family")})
        asset["production_ready"] = production_ready(asset, mappings)
        asset["programme_assembly_ready"] = programme_assembly_ready(asset, mappings)
        asset["category_labels"] = [ASSET_CATEGORIES[c] for c in asset["categories"] if c in ASSET_CATEGORIES]
        return asset

    async def get_asset(self, tenant_id: str, asset_id: str) -> dict | None:
        asset = await self.db.audio_assets.find_one({"tenant_id": tenant_id, "asset_id": asset_id})
        return await self.decorate(asset) if asset else None

    async def create_asset(self, payload, admin: dict) -> dict:
        tenant_id = tenant_for(admin)
        data = payload.model_dump()
        now = utcnow()
        asset = {
            **data, "asset_id": str(uuid.uuid4()), "tenant_id": tenant_id,
            "file_extension": extension_for(data["filename"], data.get("mime_type", "")),
            "root_folder_id": data.get("folder_id") or None,
            "content_checksum": None, "sha256_checksum": None, "drive_modified_at": None,
            "drive_access_status": "discovered", "audio_validation_status": "pending",
            "storage_provider": "r2", "storage_bucket": None, "storage_object_key": None,
            "storage_status": "pending", "storage_verified_at": None,
            "ingestion_status": "drive_link_discovered", "availability_status": "pending",
            "activation_family": None,
            "active": False, "verification_status": "unverified",
            "mapping_status": "unmapped", "production_ready": False, "programme_assembly_ready": False,
            "is_duplicate": False, "duplicate_of": None,
            "last_sync_at": None, "last_verified_at": None,
            "version_history": [], "created_at": now, "updated_at": now,
            "created_by": actor_for(admin)["actor_id"],
        }
        await self.db.audio_assets.insert_one(asset)
        await self.refresh_duplicates(tenant_id)
        await self.audit(tenant_id, admin, "asset_created", "audio_asset", asset["asset_id"],
                         after={"filename": asset["filename"], "version": asset["version"]})
        return await self.get_asset(tenant_id, asset["asset_id"])

    async def list_assets(self, tenant_id: str, *, search: str = "", category: str | None = None,
                          planet: str | None = None, programme: str | None = None,
                          verification_status: str | None = None, active: bool | None = None,
                          limit: int = 50, skip: int = 0) -> list[dict]:
        query = {"tenant_id": tenant_id}
        if search:
            query["filename"] = {"$regex": re.escape(search), "$options": "i"}
        if verification_status:
            query["verification_status"] = verification_status
        if active is not None:
            query["active"] = active
        mapping_query = {"tenant_id": tenant_id}
        for key, value in (("category", category), ("planet", planet), ("programme", programme)):
            if value:
                mapping_query[key] = value
        if len(mapping_query) > 1:
            ids = await self.db.audio_asset_mappings.distinct("asset_id", mapping_query)
            query["asset_id"] = {"$in": ids or ["__no_matching_asset__"]}
        rows = await self.db.audio_assets.find(query).sort("created_at", -1).skip(skip).limit(limit).to_list(limit)
        return [await self.decorate(row) for row in rows]

    async def update_asset(self, tenant_id: str, asset_id: str, payload, admin: dict) -> dict:
        asset = await self.db.audio_assets.find_one({"tenant_id": tenant_id, "asset_id": asset_id})
        if not asset:
            raise RegistryError("Asset not found.")
        updates = {k: v for k, v in payload.model_dump(exclude_unset=True).items() if v is not None}
        if not updates:
            raise RegistryError("No valid changes supplied.")
        if updates.get("active") is True:
            mappings = await self.mappings_for(tenant_id, asset_id)
            if asset.get("verification_status") != "verified":
                raise RegistryError("Verify the Drive file before activating this asset.")
            if asset.get("is_duplicate"):
                raise RegistryError("Resolve the duplicate before activating this asset.")
            if not any(m.get("approval_status") == "approved" for m in mappings):
                raise RegistryError("An approved mapping is required before activation.")
        updates["updated_at"] = utcnow()
        await self.db.audio_assets.update_one(
            {"tenant_id": tenant_id, "asset_id": asset_id}, {"$set": updates}
        )
        await self.audit(tenant_id, admin,
                         "asset_activated" if updates.get("active") is True else
                         "asset_deactivated" if updates.get("active") is False else "asset_updated",
                         "audio_asset", asset_id,
                         before={"active": asset.get("active")},
                         after={k: updates[k] for k in updates if k != "updated_at"})
        return await self.get_asset(tenant_id, asset_id)

    async def save_mapping(self, tenant_id: str, asset_id: str, payload, admin: dict) -> dict:
        asset = await self.db.audio_assets.find_one({"tenant_id": tenant_id, "asset_id": asset_id})
        if not asset:
            raise RegistryError("Asset not found.")
        try:
            data = validate_mapping(**payload.model_dump(include={
                "category", "planet", "programme", "nakshatra", "session_number", "activation_family"
            }))
        except ValueError as exc:
            raise RegistryError(str(exc)) from exc
        if payload.approve and asset.get("verification_status") != "verified":
            raise RegistryError("Only verified assets can receive an approved mapping.")
        now = utcnow()
        previous = None
        if payload.mapping_id:
            previous = await self.db.audio_asset_mappings.find_one({
                "tenant_id": tenant_id, "asset_id": asset_id, "mapping_id": payload.mapping_id,
            })
            if not previous:
                raise RegistryError("Mapping not found.")
            lookup = {"_id": previous["_id"]}
            mapping_id = previous["mapping_id"]
        else:
            lookup = {"tenant_id": tenant_id, "asset_id": asset_id, **data}
            mapping_id = str(uuid.uuid4())
        await self.db.audio_asset_mappings.update_one(
            lookup,
            {"$set": {
                **data, "approval_status": "approved" if payload.approve else "needs_review",
                "approved_by": actor_for(admin)["actor_id"] if payload.approve else None,
                "approved_at": now if payload.approve else None, "updated_at": now,
            }, "$setOnInsert": {
                "mapping_id": mapping_id, "tenant_id": tenant_id, "asset_id": asset_id,
                "created_at": now, "created_by": actor_for(admin)["actor_id"],
            }},
            upsert=True,
        )
        mapping = await self.db.audio_asset_mappings.find_one(lookup)
        await self._refresh_mapping_status(tenant_id, asset_id)
        await self.audit(tenant_id, admin, "mapping_saved", "audio_asset", asset_id,
                         reason=payload.reason,
                         before=clean(previous) or {},
                         after={**data, "mapping_id": mapping["mapping_id"],
                                "approval_status": mapping["approval_status"]})
        return await self.get_asset(tenant_id, asset_id)

    async def _refresh_mapping_status(self, tenant_id: str, asset_id: str) -> None:
        mappings = await self.mappings_for(tenant_id, asset_id)
        status = ("approved" if any(m.get("approval_status") == "approved" for m in mappings)
                  else "needs_review" if mappings else "unmapped")
        updates = {"mapping_status": status, "updated_at": utcnow()}
        if status != "approved":
            updates["active"] = False
        await self.db.audio_assets.update_one(
            {"tenant_id": tenant_id, "asset_id": asset_id}, {"$set": updates},
        )

    async def apply_verification(self, tenant_id: str, asset_id: str, admin: dict,
                                 metadata: dict | None = None, missing: bool = False) -> dict:
        asset = await self.db.audio_assets.find_one({"tenant_id": tenant_id, "asset_id": asset_id})
        if not asset:
            raise RegistryError("Asset not found.")
        now = utcnow()
        if missing:
            updates = {"verification_status": "missing", "active": False,
                       "last_verified_at": now, "updated_at": now}
        else:
            metadata = metadata or {}
            updates = {
                "verification_status": "verified", "last_verified_at": now, "updated_at": now,
                "filename": metadata.get("name") or asset["filename"],
                "file_size_bytes": _integer(metadata.get("size"), asset.get("file_size_bytes")),
                "content_checksum": metadata.get("md5Checksum") or asset.get("content_checksum"),
                "drive_modified_at": metadata.get("modifiedTime") or asset.get("drive_modified_at"),
            }
        await self.db.audio_assets.update_one(
            {"tenant_id": tenant_id, "asset_id": asset_id}, {"$set": updates}
        )
        await self.refresh_duplicates(tenant_id)
        await self.audit(tenant_id, admin,
                         "asset_marked_missing" if missing else "asset_verified",
                         "audio_asset", asset_id,
                         after={"verification_status": updates["verification_status"]})
        return await self.get_asset(tenant_id, asset_id)

    async def overview(self, tenant_id: str) -> dict:
        assets = self.db.audio_assets
        total = await assets.count_documents({"tenant_id": tenant_id})
        verified = await assets.count_documents({"tenant_id": tenant_id, "verification_status": "verified"})
        unmapped = await assets.count_documents({"tenant_id": tenant_id, "mapping_status": {"$ne": "approved"}})
        missing = await assets.count_documents({"tenant_id": tenant_id, "verification_status": "missing"})
        duplicates = await assets.count_documents({"tenant_id": tenant_id, "is_duplicate": True})
        active = await assets.count_documents({"tenant_id": tenant_id, "active": True})
        storage_verified = await assets.count_documents({"tenant_id": tenant_id, "storage_status": "verified"})
        audio_valid = await assets.count_documents({"tenant_id": tenant_id, "audio_validation_status": "valid"})
        last = await self.db.google_drive_sync_logs.find({"tenant_id": tenant_id}).sort("started_at", -1).limit(1).to_list(1)
        return {
            "total_assets": total, "verified_assets": verified, "unmapped_assets": unmapped,
            "missing_files": missing, "duplicate_assets": duplicates, "active_assets": active,
            "audio_valid_assets": audio_valid, "r2_verified_assets": storage_verified,
            "last_sync": clean(last[0]) if last else None,
        }

    async def set_folders(self, tenant_id: str, folder_ids: list[str], admin: dict) -> dict:
        existing = await self.db.drive_connections.find_one({"tenant_id": tenant_id})
        doc = {
            "tenant_id": tenant_id, "folder_ids": folder_ids, "updated_at": utcnow(),
            "updated_by": actor_for(admin)["actor_id"],
        }
        await self.db.drive_connections.update_one(
            {"tenant_id": tenant_id}, {"$set": doc,
             "$setOnInsert": {"created_at": utcnow()}}, upsert=True,
        )
        await self.audit(tenant_id, admin, "drive_folders_updated", "drive_connection", tenant_id,
                         before={"folder_count": len((existing or {}).get("folder_ids", []))},
                         after={"folder_count": len(folder_ids)})
        return {"tenant_id": tenant_id, "folder_ids": folder_ids, "updated_at": doc["updated_at"]}

    async def get_folders(self, tenant_id: str) -> list[str]:
        doc = await self.db.drive_connections.find_one({"tenant_id": tenant_id})
        return (doc or {}).get("folder_ids", [])

    async def start_sync(self, tenant_id: str, admin: dict, folder_ids: list[str]) -> dict:
        sync = {
            "sync_id": str(uuid.uuid4()), "tenant_id": tenant_id,
            "folder_count": len(folder_ids), "status": "running", "started_at": utcnow(),
            "completed_at": None, "discovered": 0, "created": 0, "updated": 0,
            "missing": 0, "duplicates": 0, "errors": [],
            "requested_by": actor_for(admin)["actor_id"],
        }
        await self.db.google_drive_sync_logs.insert_one(sync)
        return clean(sync)

    async def finish_sync(self, tenant_id: str, sync_id: str, *, status: str,
                          counts: dict | None = None, errors: list[str] | None = None) -> None:
        updates = {"status": status, "completed_at": utcnow(),
                   **(counts or {}), "errors": (errors or [])[:20]}
        await self.db.google_drive_sync_logs.update_one(
            {"tenant_id": tenant_id, "sync_id": sync_id}, {"$set": updates}
        )

    async def list_syncs(self, tenant_id: str, limit: int = 20) -> list[dict]:
        rows = await self.db.google_drive_sync_logs.find(
            {"tenant_id": tenant_id}
        ).sort("started_at", -1).limit(limit).to_list(limit)
        return [clean(row) for row in rows]

    async def list_audit(self, tenant_id: str, limit: int = 50) -> list[dict]:
        rows = await self.db.programme_audit_logs.find(
            {"tenant_id": tenant_id}
        ).sort("created_at", -1).limit(limit).to_list(limit)
        return [clean(row) for row in rows]

    async def upsert_discovered(self, tenant_id: str, metadata: dict, sync_id: str) -> str:
        """Sync only Drive metadata; category, planet, and programme stay unmapped."""
        now = utcnow()
        file_id = metadata["id"]
        folder_id = metadata.get("folder_id") or ""
        query = {"tenant_id": tenant_id, "google_drive_file_id": file_id, "folder_id": folder_id}
        existing = await self.db.audio_assets.find_one(query)
        checksum = metadata.get("md5Checksum")
        if existing:
            changed = bool(checksum and checksum != existing.get("content_checksum"))
            version = int(existing.get("version") or 1) + (1 if changed else 0)
            history_entry = None
            if changed:
                history_entry = {k: existing.get(k) for k in (
                    "version", "content_checksum", "file_size_bytes", "filename", "drive_modified_at"
                )}
                history_entry["archived_at"] = now
            updates = {
                "drive_access_status": "verified",
                "filename": metadata.get("name") or existing["filename"],
                "folder_path": metadata.get("folder_path") or existing.get("folder_path", ""),
                "root_folder_id": metadata.get("root_folder_id") or existing.get("root_folder_id"),
                "mime_type": metadata.get("mimeType") or existing.get("mime_type", ""),
                "file_extension": extension_for(metadata.get("name", ""), metadata.get("mimeType", "")),
                "file_size_bytes": _integer(metadata.get("size"), existing.get("file_size_bytes")),
                "content_checksum": checksum or existing.get("content_checksum"),
                "drive_version": str(metadata.get("version") or ""),
                "drive_modified_at": metadata.get("modifiedTime"),
                "verification_status": "verified", "last_verified_at": now,
                "last_sync_at": now, "last_sync_id": sync_id, "version": version,
                "updated_at": now,
            }
            if changed:
                updates.update({
                    "active": False, "audio_validation_status": "pending",
                    "storage_status": "pending", "storage_object_key": None,
                    "storage_bucket": None, "storage_verified_at": None,
                    "availability_status": "pending", "ingestion_status": "drive_access_verified",
                })
            update = {"$set": updates}
            if history_entry:
                update["$push"] = {"version_history": history_entry}
            await self.db.audio_assets.update_one({"_id": existing["_id"]}, update)
            return "updated"
        asset = {
            "asset_id": str(uuid.uuid4()), "tenant_id": tenant_id,
            "google_drive_file_id": file_id, "filename": metadata.get("name") or "Untitled audio",
            "folder_path": metadata.get("folder_path") or "", "folder_id": folder_id,
            "root_folder_id": metadata.get("root_folder_id"),
            "mime_type": metadata.get("mimeType") or "",
            "file_extension": extension_for(metadata.get("name", ""), metadata.get("mimeType", "")),
            "duration_seconds": None, "file_size_bytes": _integer(metadata.get("size")),
            "version": 1, "drive_version": str(metadata.get("version") or ""),
            "content_checksum": checksum, "sha256_checksum": None,
            "drive_modified_at": metadata.get("modifiedTime"), "drive_access_status": "verified",
            "audio_validation_status": "pending", "storage_provider": "r2",
            "storage_bucket": None, "storage_object_key": None, "storage_status": "pending",
            "storage_verified_at": None, "ingestion_status": "drive_access_verified",
            "availability_status": "pending", "activation_family": None,
            "active": False, "verification_status": "verified", "mapping_status": "unmapped",
            "is_duplicate": False, "duplicate_of": None, "version_history": [],
            "last_sync_at": now, "last_sync_id": sync_id, "last_verified_at": now,
            "created_at": now, "updated_at": now, "created_by": "google_drive_sync",
        }
        await self.db.audio_assets.insert_one(asset)
        return "created"

    async def mark_missing_unseen(self, tenant_id: str, folder_ids: list[str],
                                  seen_file_ids: set[str], sync_id: str) -> int:
        result = await self.db.audio_assets.update_many(
            {"tenant_id": tenant_id, "root_folder_id": {"$in": folder_ids},
             "google_drive_file_id": {"$nin": list(seen_file_ids)},
             "verification_status": {"$ne": "missing"}},
            {"$set": {"verification_status": "missing", "active": False,
                      "last_sync_id": sync_id, "updated_at": utcnow()}},
        )
        return result.modified_count

    async def refresh_duplicates(self, tenant_id: str) -> int:
        """Flag repeated Drive IDs and content checksums; never merge or delete them."""
        rows = await self.db.audio_assets.find({"tenant_id": tenant_id}).to_list(10000)
        groups: dict[tuple[str, str], list[dict]] = {}
        for row in rows:
            if row.get("google_drive_file_id"):
                groups.setdefault(("drive", row["google_drive_file_id"]), []).append(row)
            if row.get("content_checksum"):
                groups.setdefault(("content", row["content_checksum"]), []).append(row)
            if row.get("sha256_checksum"):
                groups.setdefault(("sha256", row["sha256_checksum"]), []).append(row)
        duplicate_ids = set()
        duplicate_of = {}
        for members in groups.values():
            if len(members) < 2:
                continue
            canonical = members[0]["asset_id"]
            for member in members:
                duplicate_ids.add(member["asset_id"])
                duplicate_of[member["asset_id"]] = next(
                    (m["asset_id"] for m in members if m["asset_id"] != member["asset_id"]), canonical
                )
        for row in rows:
            asset_id = row["asset_id"]
            is_duplicate = asset_id in duplicate_ids
            if (bool(row.get("is_duplicate")) != is_duplicate
                    or row.get("duplicate_of") != duplicate_of.get(asset_id)
                    or (is_duplicate and row.get("active"))):
                await self.db.audio_assets.update_one(
                    {"_id": row["_id"]},
                    {"$set": {"is_duplicate": is_duplicate,
                              "duplicate_of": duplicate_of.get(asset_id),
                              "active": False if is_duplicate else row.get("active", False),
                              "updated_at": utcnow()}},
                )
        return len(duplicate_ids)


def _integer(value, default=None):
    try:
        return int(value)
    except (TypeError, ValueError):
        return default
