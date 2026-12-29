"""Repeatable additive Phase 5 customer delivery and listening persistence."""

from datetime import datetime, timezone

MIGRATION_ID = "sound_therapy_phase_5_v1"
COLLECTIONS = (
    "programme_deliveries",
    "listening_sessions",
    "listening_events",
    "playback_grants",
    "programme_notifications",
    "notification_preferences",
    "delivery_rate_limits",
    "delivery_audit_logs",
)


def utcnow() -> str:
    return datetime.now(timezone.utc).isoformat()


async def apply_programme_delivery_migrations(db) -> dict:
    existing = set(await db.list_collection_names())
    created = []
    for name in COLLECTIONS:
        if name not in existing:
            await db.create_collection(name)
            created.append(name)

    await db.programme_deliveries.create_index(
        "programme_id", unique=True, name="uq_delivery_programme_id",
    )
    await db.programme_deliveries.create_index(
        [("tenant_id", 1), ("customer_id", 1), ("lifecycle_status", 1)],
        name="tenant_customer_delivery",
    )
    await db.listening_sessions.create_index(
        [("tenant_id", 1), ("customer_id", 1), ("schedule_id", 1)],
        unique=True, name="uq_customer_scheduled_session",
    )
    await db.listening_sessions.create_index(
        [("tenant_id", 1), ("programme_id", 1), ("scheduled_date", 1)],
        name="programme_sessions_by_date",
    )
    await db.listening_sessions.create_index(
        [("tenant_id", 1), ("programme_id", 1), ("completion_status", 1)],
        name="programme_session_completion",
    )
    await db.listening_events.create_index(
        [("tenant_id", 1), ("customer_id", 1), ("event_id", 1)],
        unique=True, name="uq_customer_listening_event",
    )
    await db.listening_events.create_index(
        [("tenant_id", 1), ("session_id", 1), ("created_at", 1)],
        name="session_listening_history",
    )
    await db.playback_grants.create_index(
        "token_hash", unique=True, name="uq_playback_token_hash",
    )
    await db.playback_grants.create_index(
        "expires_at", expireAfterSeconds=0, name="playback_grant_expiry",
    )
    await db.programme_notifications.create_index(
        [("tenant_id", 1), ("customer_id", 1), ("notification_key", 1)],
        unique=True, name="uq_customer_notification",
    )
    await db.programme_notifications.create_index(
        [("tenant_id", 1), ("customer_id", 1), ("created_at", -1)],
        name="customer_notification_history",
    )
    await db.notification_preferences.create_index(
        [("tenant_id", 1), ("customer_id", 1)], unique=True, name="uq_notification_preferences",
    )
    await db.delivery_rate_limits.create_index(
        "rate_key", unique=True, name="uq_delivery_rate_key",
    )
    await db.delivery_rate_limits.create_index(
        "expires_at", expireAfterSeconds=0, name="delivery_rate_expiry",
    )
    await db.delivery_audit_logs.create_index(
        [("tenant_id", 1), ("programme_id", 1), ("created_at", -1)],
        name="delivery_programme_audit",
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
        print(await apply_programme_delivery_migrations(db))

    asyncio.run(main())
