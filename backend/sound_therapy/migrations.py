"""Repeatable, additive MongoDB initialisation for Phase 2.

Run from the backend directory with:
    python3 -m sound_therapy.migrations
No existing collection is deleted, renamed, or rewritten.
"""

from datetime import datetime, timezone

MIGRATION_ID = "sound_therapy_phase_2_v1"
COLLECTIONS = (
    "audio_assets",
    "audio_asset_mappings",
    "drive_connections",
    "google_drive_sync_logs",
    "programme_audit_logs",
    "automation_jobs",
)


def utcnow() -> str:
    return datetime.now(timezone.utc).isoformat()


async def apply_sound_therapy_migrations(db) -> dict:
    existing = set(await db.list_collection_names())
    created = []
    for name in COLLECTIONS:
        if name not in existing:
            await db.create_collection(name)
            created.append(name)

    assets = db.audio_assets
    await assets.create_index("asset_id", unique=True, name="uq_asset_id")
    await assets.create_index(
        [("tenant_id", 1), ("google_drive_file_id", 1)],
        name="tenant_drive_file",
    )
    await assets.create_index(
        [("tenant_id", 1), ("content_checksum", 1)],
        name="tenant_content_checksum",
    )
    await assets.create_index(
        [("tenant_id", 1), ("verification_status", 1), ("active", 1)],
        name="tenant_verification_active",
    )
    await assets.create_index(
        [("tenant_id", 1), ("mapping_status", 1)],
        name="tenant_mapping_status",
    )
    await assets.create_index(
        [("tenant_id", 1), ("filename", 1)],
        name="tenant_filename",
    )

    mappings = db.audio_asset_mappings
    await mappings.create_index("mapping_id", unique=True, name="uq_mapping_id")
    await mappings.create_index(
        [("tenant_id", 1), ("asset_id", 1), ("approval_status", 1)],
        name="tenant_asset_approval",
    )
    await mappings.create_index(
        [("tenant_id", 1), ("planet", 1), ("programme", 1), ("category", 1)],
        name="tenant_mapping_lookup",
    )

    await db.drive_connections.create_index("tenant_id", unique=True, name="uq_drive_tenant")
    await db.google_drive_sync_logs.create_index(
        [("tenant_id", 1), ("started_at", -1)], name="tenant_sync_started",
    )
    await db.google_drive_sync_logs.create_index(
        "sync_id", unique=True, name="uq_sync_id",
    )
    await db.programme_audit_logs.create_index(
        [("tenant_id", 1), ("entity_type", 1), ("entity_id", 1), ("created_at", -1)],
        name="tenant_entity_audit",
    )
    await db.programme_audit_logs.create_index(
        [("tenant_id", 1), ("created_at", -1)], name="tenant_audit_created",
    )
    await db.automation_jobs.create_index("job_id", unique=True, name="uq_job_id")
    await db.automation_jobs.create_index(
        [("status", 1), ("created_at", 1)], name="job_status_created",
    )

    await db.schema_migrations.update_one(
        {"migration_id": MIGRATION_ID},
        {"$set": {"last_applied_at": utcnow()},
         "$setOnInsert": {"migration_id": MIGRATION_ID, "created_at": utcnow()}},
        upsert=True,
    )
    return {"migration_id": MIGRATION_ID, "created_collections": created, "repeatable": True}


if __name__ == "__main__":
    import asyncio
    from db import db

    async def main():
        result = await apply_sound_therapy_migrations(db)
        print(result)

    asyncio.run(main())
