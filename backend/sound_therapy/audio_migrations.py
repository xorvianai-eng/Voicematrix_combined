"""Additive MongoDB migrations for unified Drive/R2 audio infrastructure."""

from .registry import utcnow

MIGRATION_ID = "voicematrix_unified_audio_infrastructure_v1"
COLLECTIONS = ("audio_ingestion_runs", "audio_ingestion_logs")


async def apply_unified_audio_migrations(db) -> dict:
    existing = set(await db.list_collection_names())
    created = []
    for name in COLLECTIONS:
        if name not in existing:
            await db.create_collection(name)
            created.append(name)
    await db.audio_assets.create_index(
        [("tenant_id", 1), ("sha256_checksum", 1)], name="tenant_audio_sha256",
    )
    await db.audio_assets.create_index(
        [("tenant_id", 1), ("storage_status", 1), ("active", 1)], name="tenant_storage_active",
    )
    await db.audio_assets.create_index(
        [("tenant_id", 1), ("storage_object_key", 1)], name="tenant_storage_object",
    )
    await db.audio_ingestion_runs.create_index("run_id", unique=True, name="uq_audio_ingestion_run")
    await db.audio_ingestion_runs.create_index(
        [("tenant_id", 1), ("started_at", -1)], name="tenant_audio_ingestion_started",
    )
    await db.audio_ingestion_logs.create_index("ingestion_id", unique=True, name="uq_audio_ingestion_log")
    await db.audio_ingestion_logs.create_index(
        [("tenant_id", 1), ("source_drive_file_id", 1), ("ingested_at", -1)],
        name="tenant_audio_ingestion_source",
    )
    await db.audio_ingestion_logs.create_index(
        [("tenant_id", 1), ("transfer_status", 1), ("ingested_at", -1)],
        name="tenant_audio_ingestion_status",
    )
    await db.schema_migrations.update_one(
        {"migration_id": MIGRATION_ID},
        {"$set": {"last_applied_at": utcnow()},
         "$setOnInsert": {"migration_id": MIGRATION_ID, "created_at": utcnow()}}, upsert=True,
    )
    return {"migration_id": MIGRATION_ID, "created_collections": created, "repeatable": True}
