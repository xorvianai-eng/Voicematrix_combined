"""Repeatable additive Phase 6 outcome, renewal, and audio-validation persistence."""

from datetime import datetime, timezone

MIGRATION_ID = "sound_therapy_phase_6_v1"
COLLECTIONS = (
    "programme_outcomes",
    "programme_completion_reviews",
    "programme_report_comparisons",
    "programme_renewals",
    "programme_outcome_audit_logs",
    "audio_asset_validation_reports",
    "audio_asset_validation_results",
)


def utcnow() -> str:
    return datetime.now(timezone.utc).isoformat()


async def apply_programme_outcome_migrations(db) -> dict:
    existing = set(await db.list_collection_names())
    created = []
    for name in COLLECTIONS:
        if name not in existing:
            await db.create_collection(name)
            created.append(name)

    await db.programme_outcomes.create_index(
        "programme_id", unique=True, name="uq_outcome_programme_id",
    )
    await db.programme_outcomes.create_index(
        [("tenant_id", 1), ("customer_id", 1), ("completion_status", 1)],
        name="tenant_customer_outcomes",
    )
    await db.programme_completion_reviews.create_index(
        [("tenant_id", 1), ("programme_id", 1), ("created_at", -1)],
        name="programme_completion_review_history",
    )
    await db.programme_report_comparisons.create_index(
        [("tenant_id", 1), ("customer_id", 1), ("follow_up_report_id", 1)],
        unique=True, name="uq_customer_follow_up_report",
    )
    await db.programme_report_comparisons.create_index(
        [("tenant_id", 1), ("programme_id", 1), ("created_at", -1)],
        name="programme_comparison_history",
    )
    await db.programme_renewals.create_index(
        [("tenant_id", 1), ("source_programme_id", 1), ("follow_up_report_id", 1)],
        unique=True, name="uq_programme_renewal_assessment",
    )
    await db.programme_renewals.create_index(
        [("tenant_id", 1), ("customer_id", 1), ("status", 1)],
        name="customer_renewal_status",
    )
    await db.programme_outcome_audit_logs.create_index(
        [("tenant_id", 1), ("programme_id", 1), ("created_at", -1)],
        name="programme_outcome_audit_history",
    )
    await db.audio_asset_validation_reports.create_index(
        "validation_report_id", unique=True, name="uq_audio_validation_report_id",
    )
    await db.audio_asset_validation_reports.create_index(
        [("tenant_id", 1), ("programme_id", 1), ("created_at", -1)],
        name="programme_audio_validation_history",
    )
    await db.audio_asset_validation_results.create_index(
        [("validation_report_id", 1), ("sequence", 1)],
        unique=True, name="uq_audio_validation_report_sequence",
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
        print(await apply_programme_outcome_migrations(db))

    asyncio.run(main())
