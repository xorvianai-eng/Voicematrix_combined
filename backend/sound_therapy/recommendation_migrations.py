"""Repeatable additive Phase 3 recommendation collections and instructed defaults."""

import uuid
from datetime import datetime, timezone

from .recommendation_constants import DEFAULT_RULES, DEFAULT_RULESET_VERSION, PROGRAMME_DEFINITIONS

MIGRATION_ID = "sound_therapy_phase_3_v1"
COLLECTIONS = (
    "programme_definitions", "programme_eligibility_rules", "programme_recommendations",
    "recommendation_findings", "recommendation_asset_mappings",
    "recommendation_review_history", "recommendation_audit_logs",
)


def utcnow() -> str:
    return datetime.now(timezone.utc).isoformat()


async def apply_programme_recommendation_migrations(db) -> dict:
    existing = set(await db.list_collection_names())
    created = []
    for name in COLLECTIONS:
        if name not in existing:
            await db.create_collection(name)
            created.append(name)

    await db.programme_definitions.create_index(
        [("tenant_id", 1), ("code", 1), ("content_version", 1)],
        unique=True, name="uq_programme_definition_version",
    )
    await db.programme_eligibility_rules.create_index(
        [("tenant_id", 1), ("version", 1), ("rule_key", 1)],
        unique=True, name="uq_tenant_rule_version_key",
    )
    await db.programme_eligibility_rules.create_index(
        [("tenant_id", 1), ("status", 1), ("version", -1)], name="tenant_active_rules",
    )
    await db.programme_recommendations.create_index(
        "recommendation_id", unique=True, name="uq_recommendation_id",
    )
    await db.programme_recommendations.create_index(
        [("tenant_id", 1), ("idempotency_key", 1), ("revision", 1)],
        unique=True, name="uq_recommendation_revision",
    )
    await db.programme_recommendations.create_index(
        [("tenant_id", 1), ("customer_id", 1), ("created_at", -1)], name="tenant_customer_recommendations",
    )
    await db.programme_recommendations.create_index(
        [("tenant_id", 1), ("review_status", 1), ("status", 1)], name="tenant_review_status",
    )
    await db.recommendation_findings.create_index(
        [("tenant_id", 1), ("recommendation_id", 1), ("planet", 1)],
        unique=True, name="uq_recommendation_planet",
    )
    await db.recommendation_asset_mappings.create_index(
        [("tenant_id", 1), ("recommendation_id", 1), ("requirement_key", 1), ("asset_id", 1)],
        name="recommendation_requirement_asset",
    )
    await db.recommendation_review_history.create_index(
        [("tenant_id", 1), ("recommendation_id", 1), ("created_at", -1)], name="recommendation_review_history",
    )
    await db.recommendation_audit_logs.create_index(
        [("tenant_id", 1), ("recommendation_id", 1), ("created_at", -1)], name="recommendation_audit",
    )

    for definition in PROGRAMME_DEFINITIONS:
        await db.programme_definitions.update_one(
            {"tenant_id": "default", "code": definition["code"], "content_version": 1},
            {"$setOnInsert": {
                **definition, "definition_id": str(uuid.uuid4()), "tenant_id": "default",
                "content_version": 1, "status": "active", "approval_source": "Phase 3 instruction",
                "pricing": {"verified": False, "amount": None, "currency": "INR",
                            "reason": "Existing ₹0 catalogue values are not approved prices."},
                "created_at": utcnow(),
            }}, upsert=True,
        )
    for rule in DEFAULT_RULES:
        await db.programme_eligibility_rules.update_one(
            {"tenant_id": "default", "version": DEFAULT_RULESET_VERSION, "rule_key": rule["rule_key"]},
            {"$setOnInsert": {
                **rule, "rule_id": str(uuid.uuid4()), "tenant_id": "default",
                "ruleset_id": "phase3-default-v1", "version": DEFAULT_RULESET_VERSION,
                "status": "active", "approval_source": "Phase 3 instruction",
                "created_at": utcnow(),
            }}, upsert=True,
        )
    await db.schema_migrations.update_one(
        {"migration_id": MIGRATION_ID},
        {"$set": {"last_applied_at": utcnow()},
         "$setOnInsert": {"migration_id": MIGRATION_ID, "created_at": utcnow()}},
        upsert=True,
    )
    return {"migration_id": MIGRATION_ID, "created_collections": created,
            "default_rules": len(DEFAULT_RULES), "programmes": len(PROGRAMME_DEFINITIONS), "repeatable": True}


if __name__ == "__main__":
    import asyncio
    from db import db

    async def main():
        print(await apply_programme_recommendation_migrations(db))

    asyncio.run(main())
