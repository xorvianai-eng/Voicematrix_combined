"""Repeatable additive Phase 4 personalised-programme persistence."""

from datetime import datetime, timezone

MIGRATION_ID = "sound_therapy_phase_4_v1"
COLLECTIONS = (
    "personalised_programmes",
    "programme_playlists",
    "programme_playlist_items",
    "programme_listening_schedules",
    "programme_listening_rules",
    "programme_validation_results",
    "programme_generation_history",
    "programme_assembly_audit_logs",
)


def utcnow() -> str:
    return datetime.now(timezone.utc).isoformat()


async def apply_programme_assembly_migrations(db) -> dict:
    existing = set(await db.list_collection_names())
    created = []
    for name in COLLECTIONS:
        if name not in existing:
            await db.create_collection(name)
            created.append(name)

    await db.personalised_programmes.create_index(
        "programme_id", unique=True, name="uq_personalised_programme_id",
    )
    await db.personalised_programmes.create_index(
        [("tenant_id", 1), ("recommendation_id", 1), ("revision", 1)],
        unique=True, name="uq_programme_recommendation_revision",
    )
    await db.personalised_programmes.create_index(
        [("tenant_id", 1), ("customer_id", 1), ("created_at", -1)],
        name="tenant_customer_programmes",
    )
    await db.personalised_programmes.create_index(
        [("tenant_id", 1), ("status", 1), ("review_status", 1)],
        name="tenant_programme_review",
    )
    await db.programme_playlists.create_index(
        "playlist_id", unique=True, name="uq_programme_playlist_id",
    )
    await db.programme_playlists.create_index(
        [("tenant_id", 1), ("programme_id", 1)], unique=True, name="uq_programme_playlist",
    )
    await db.programme_playlist_items.create_index(
        [("tenant_id", 1), ("programme_id", 1), ("sequence", 1)],
        unique=True, name="uq_programme_item_sequence",
    )
    await db.programme_playlist_items.create_index(
        [("tenant_id", 1), ("programme_id", 1), ("asset_id", 1)],
        name="programme_item_asset_versions",
    )
    await db.programme_listening_schedules.create_index(
        [("tenant_id", 1), ("programme_id", 1), ("day", 1), ("sequence", 1)],
        name="programme_schedule_day_sequence",
    )
    await db.programme_listening_rules.create_index(
        [("tenant_id", 1), ("programme_code", 1), ("version", 1), ("category", 1), ("session_number", 1)],
        unique=True, name="uq_listening_rule_version",
    )
    await db.programme_listening_rules.create_index(
        [("tenant_id", 1), ("programme_code", 1), ("status", 1), ("version", -1)],
        name="tenant_active_listening_rules",
    )
    await db.programme_validation_results.create_index(
        [("tenant_id", 1), ("programme_id", 1), ("status", 1)],
        name="programme_validation_status",
    )
    await db.programme_generation_history.create_index(
        [("tenant_id", 1), ("recommendation_id", 1), ("revision", 1)],
        unique=True, name="uq_programme_generation_revision",
    )
    await db.programme_assembly_audit_logs.create_index(
        [("tenant_id", 1), ("programme_id", 1), ("created_at", -1)],
        name="programme_assembly_audit",
    )
    await db.schema_migrations.update_one(
        {"migration_id": MIGRATION_ID},
        {"$set": {"last_applied_at": utcnow()},
         "$setOnInsert": {"migration_id": MIGRATION_ID, "created_at": utcnow()}},
        upsert=True,
    )
    return {
        "migration_id": MIGRATION_ID, "created_collections": created,
        "listening_rules_seeded": 0, "repeatable": True,
    }


if __name__ == "__main__":
    import asyncio
    from db import db

    async def main():
        print(await apply_programme_assembly_migrations(db))

    asyncio.run(main())
