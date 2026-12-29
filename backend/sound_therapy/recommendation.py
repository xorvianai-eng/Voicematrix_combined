"""Deterministic, explainable Phase 3 ProgrammeRecommendationService."""

import uuid
from datetime import datetime, timezone

from pymongo.errors import DuplicateKeyError

from .asset_validation import AssetValidationService
from .recommendation_constants import PROGRAMME_BY_CODE
from .registry import clean, tenant_for
from .report_analysis import ReportAnalysisService, ReportNotFound


def utcnow() -> str:
    return datetime.now(timezone.utc).isoformat()


class RecommendationError(ValueError):
    pass


class ProgrammeRecommendationService:
    def __init__(self, db):
        self.db = db
        self.reports = ReportAnalysisService(db)
        self.assets = AssetValidationService(db)

    async def active_rules(self, tenant_id: str) -> list[dict]:
        rows = await self.db.programme_eligibility_rules.find(
            {"tenant_id": tenant_id, "status": "active"}
        ).sort("min_count", 1).to_list(20)
        if not rows and tenant_id != "default":
            rows = await self.db.programme_eligibility_rules.find(
                {"tenant_id": "default", "status": "active"}
            ).sort("min_count", 1).to_list(20)
        if not rows:
            raise RecommendationError("No approved eligibility rules are configured.")
        return [clean(row) for row in rows]

    async def programme(self, tenant_id: str, code: str) -> dict:
        rows = await self.db.programme_definitions.find(
            {"tenant_id": tenant_id, "code": code, "status": "active"}
        ).sort("content_version", -1).limit(1).to_list(1)
        if not rows and tenant_id != "default":
            rows = await self.db.programme_definitions.find(
                {"tenant_id": "default", "code": code, "status": "active"}
            ).sort("content_version", -1).limit(1).to_list(1)
        if not rows:
            raise RecommendationError("The selected programme definition is unavailable.")
        return clean(rows[0])

    async def process(self, *, report_id: str | None, scan_id: str | None,
                      actor: dict, admin: bool = False, reevaluate_of: dict | None = None) -> dict:
        analysis = await self.reports.analyse(report_id=report_id, scan_id=scan_id, actor=actor, admin=admin)
        tenant_id = analysis["tenant_id"]
        idempotency_key = f"{analysis['customer_id']}:{analysis['source_report_id']}"
        if reevaluate_of is None:
            existing = await self.db.programme_recommendations.find({
                "tenant_id": tenant_id, "idempotency_key": idempotency_key,
                "status": {"$ne": "superseded"},
            }).sort("revision", -1).limit(1).to_list(1)
            if existing:
                result = await self.detail(tenant_id, existing[0]["recommendation_id"])
                result["deduplicated"] = True
                return result

        rules = await self.active_rules(tenant_id)
        rule = next((r for r in rules if r["min_count"] <= analysis["qualifying_count"] <= r["max_count"]), None)
        if not rule:
            raise RecommendationError("No explicit eligibility rule covers this qualifying-planet count.")
        programme = None
        validation = {"status": "not_run", "requirement_count": 0, "matched_count": 0,
                      "matched_assets": [], "missing_mappings": [], "issues": [], "records": []}
        if rule["outcome"] == "programme":
            programme = await self.programme(tenant_id, rule["programme_code"])
            validation = await self.assets.validate(
                tenant_id, programme, [f["planet"] for f in analysis["findings"] if f["qualifying"]]
            )
            status = "ready" if validation["status"] == "complete" else "incomplete"
        elif rule["outcome"] == "manual_review":
            status = "manual_review"
        else:
            status = "no_recommendation"

        revision = int(reevaluate_of.get("revision") or 0) + 1 if reevaluate_of else 1
        recommendation_id = str(uuid.uuid4())
        now = utcnow()
        explanation = self._explanation(analysis, rule, programme, validation)
        doc = {
            "recommendation_id": recommendation_id, "tenant_id": tenant_id,
            "customer_id": analysis["customer_id"], "customer_name": analysis["customer_name"],
            "idempotency_key": idempotency_key, "revision": revision,
            "previous_recommendation_id": reevaluate_of.get("recommendation_id") if reevaluate_of else None,
            "source_report_id": analysis["source_report_id"], "public_report_id": analysis["public_report_id"],
            "source_scan_id": analysis["source_scan_id"], "report_created_at": analysis["report_created_at"],
            "source_report_hash": analysis["report_hash"], "report_validity": analysis["report_validity"],
            "completion_status": analysis["completion_status"], "validation_checks": analysis["validation_checks"],
            "qualifying_count": analysis["qualifying_count"],
            "qualifying_planets": [f["planet"] for f in analysis["findings"] if f["qualifying"]],
            "rule": rule, "programme_code": programme["code"] if programme else None,
            "programme": programme, "status": status, "validation_status": validation["status"],
            "review_status": "pending", "requirement_count": validation["requirement_count"],
            "matched_count": validation["matched_count"], "missing_mappings": validation["missing_mappings"],
            "validation_issues": validation["issues"], "explanation": explanation,
            "created_at": now, "updated_at": now,
            "created_by": str(actor.get("_id") or actor.get("id") or ""),
        }
        try:
            await self.db.programme_recommendations.insert_one(doc)
        except DuplicateKeyError:
            if reevaluate_of is not None:
                raise RecommendationError("This recommendation revision was already created.")
            existing = await self.db.programme_recommendations.find_one({
                "tenant_id": tenant_id, "idempotency_key": idempotency_key, "revision": 1,
            })
            result = await self.detail(tenant_id, existing["recommendation_id"])
            result["deduplicated"] = True
            return result

        for finding in analysis["findings"]:
            await self.db.recommendation_findings.insert_one({
                **finding, "finding_id": str(uuid.uuid4()), "tenant_id": tenant_id,
                "recommendation_id": recommendation_id, "created_at": now,
            })
        for record in validation["records"]:
            await self.db.recommendation_asset_mappings.insert_one({
                **record, "record_id": str(uuid.uuid4()), "tenant_id": tenant_id,
                "recommendation_id": recommendation_id, "created_at": now,
            })
        if reevaluate_of is not None:
            await self.db.programme_recommendations.update_one(
                {"tenant_id": tenant_id, "recommendation_id": reevaluate_of["recommendation_id"]},
                {"$set": {"status": "superseded", "superseded_by": recommendation_id, "updated_at": now}},
            )
        await self._audit(tenant_id, recommendation_id, actor,
                          "recommendation_reevaluated" if reevaluate_of else "recommendation_created",
                          "Re-evaluation after administrator request" if reevaluate_of else "Deterministic report processing",
                          after={"rule_key": rule["rule_key"], "programme_code": doc["programme_code"],
                                 "status": status, "revision": revision})
        result = await self.detail(tenant_id, recommendation_id)
        result["deduplicated"] = False
        return result

    @staticmethod
    def _explanation(analysis: dict, rule: dict, programme: dict | None, validation: dict) -> str:
        names = [f["planet_name"] for f in analysis["findings"] if f["qualifying"]]
        count = analysis["qualifying_count"]
        base = f"{count} qualifying weak/missing planet{'s' if count != 1 else ''}: {', '.join(names) if names else 'none'}. "
        base += f"Rule {rule['rule_key']} (ruleset {rule['ruleset_id']}, version {rule['version']}) was applied. "
        if programme:
            base += f"{programme['name']} is the candidate programme for {programme['duration_days']} days. "
            if validation["status"] == "complete":
                base += "All required registry mappings and asset checks are complete."
            else:
                base += f"Registry validation is incomplete with {len(validation['missing_mappings'])} requirement issue(s); administrator review is required."
        elif rule["outcome"] == "manual_review":
            base += rule.get("review_reason") or "This count requires administrator review under the approved rules."
        else:
            base += "No automatic sound-therapy programme is recommended."
        return base

    async def detail(self, tenant_id: str, recommendation_id: str) -> dict | None:
        doc = await self.db.programme_recommendations.find_one({
            "tenant_id": tenant_id, "recommendation_id": recommendation_id,
        })
        if not doc:
            return None
        findings = await self.db.recommendation_findings.find({
            "tenant_id": tenant_id, "recommendation_id": recommendation_id,
        }).sort("planet", 1).to_list(20)
        assets = await self.db.recommendation_asset_mappings.find({
            "tenant_id": tenant_id, "recommendation_id": recommendation_id,
        }).sort("requirement_key", 1).to_list(1000)
        return {**clean(doc), "findings": [clean(row) for row in findings],
                "asset_mappings": [clean(row) for row in assets]}

    async def list_recommendations(self, tenant_id: str, *, customer_id: str | None = None,
                                   status: str | None = None, review_status: str | None = None,
                                   limit: int = 50) -> list[dict]:
        query = {"tenant_id": tenant_id}
        if customer_id:
            query["customer_id"] = customer_id
        if status:
            query["status"] = status
        if review_status:
            query["review_status"] = review_status
        rows = await self.db.programme_recommendations.find(query).sort("created_at", -1).limit(limit).to_list(limit)
        return [clean(row) for row in rows]

    async def review(self, tenant_id: str, recommendation_id: str, payload, admin: dict) -> dict:
        current = await self.db.programme_recommendations.find_one({
            "tenant_id": tenant_id, "recommendation_id": recommendation_id,
        })
        if not current:
            raise RecommendationError("Recommendation not found.")
        if current.get("status") == "superseded":
            raise RecommendationError("A superseded recommendation cannot be reviewed.")
        updates = {"updated_at": utcnow()}
        if payload.action == "approve":
            if current.get("status") != "ready" or current.get("validation_status") != "complete":
                raise RecommendationError("Only recommendations with complete asset validation can be approved.")
            updates.update({"review_status": "approved", "status": "approved"})
        elif payload.action == "reject":
            updates.update({"review_status": "rejected", "status": "rejected"})
        elif payload.action == "request_correction":
            updates.update({"review_status": "correction_requested", "status": "correction_requested"})
        else:
            programme = await self.programme(tenant_id, payload.programme_code)
            updates.update({
                "review_status": "overridden", "programme_code": programme["code"], "programme": programme,
                "status": "incomplete", "validation_status": "requires_re_evaluation",
                "explanation": payload.explanation or (
                    f"Administrator override selected {programme['name']}. Reason: {payload.reason.strip()} "
                    "Registry re-evaluation is required before customer approval."
                ),
            })
        await self.db.programme_recommendations.update_one(
            {"tenant_id": tenant_id, "recommendation_id": recommendation_id}, {"$set": updates}
        )
        history = {
            "review_id": str(uuid.uuid4()), "tenant_id": tenant_id, "recommendation_id": recommendation_id,
            "action": payload.action, "reason": payload.reason.strip(),
            "actor_id": str(admin.get("_id") or admin.get("id") or ""),
            "actor_email": admin.get("email", ""),
            "before": {"status": current.get("status"), "review_status": current.get("review_status"),
                       "programme_code": current.get("programme_code")},
            "after": {"status": updates.get("status", current.get("status")),
                      "review_status": updates.get("review_status", current.get("review_status")),
                      "programme_code": updates.get("programme_code", current.get("programme_code"))},
            "created_at": utcnow(),
        }
        await self.db.recommendation_review_history.insert_one(history)
        await self._audit(tenant_id, recommendation_id, admin, f"review_{payload.action}",
                          payload.reason.strip() or "Administrator approval", history["before"], history["after"])
        return await self.detail(tenant_id, recommendation_id)

    async def reevaluate(self, tenant_id: str, recommendation_id: str, admin: dict) -> dict:
        current = await self.db.programme_recommendations.find_one({
            "tenant_id": tenant_id, "recommendation_id": recommendation_id,
        })
        if not current:
            raise RecommendationError("Recommendation not found.")
        if current.get("status") == "superseded":
            raise RecommendationError("Re-evaluate the latest recommendation revision.")
        return await self.process(
            report_id=current["source_report_id"], scan_id=current["source_scan_id"],
            actor=admin, admin=True, reevaluate_of=current,
        )

    async def history(self, tenant_id: str, recommendation_id: str) -> list[dict]:
        rows = await self.db.recommendation_review_history.find({
            "tenant_id": tenant_id, "recommendation_id": recommendation_id,
        }).sort("created_at", -1).to_list(100)
        return [clean(row) for row in rows]

    async def customer_list(self, actor: dict) -> list[dict]:
        tenant_id = tenant_for(actor)
        rows = await self.list_recommendations(tenant_id, customer_id=str(actor["_id"]), limit=20)
        return [self._customer_summary(row) for row in rows]

    async def customer_view(self, actor: dict, recommendation_id: str) -> dict:
        tenant_id = tenant_for(actor)
        doc = await self.db.programme_recommendations.find_one({
            "tenant_id": tenant_id, "customer_id": str(actor["_id"]),
            "recommendation_id": recommendation_id,
        })
        if not doc:
            raise ReportNotFound("Recommendation not found.")
        detail = await self.detail(tenant_id, recommendation_id)
        return self._customer_detail(detail)

    @staticmethod
    def _customer_summary(doc: dict) -> dict:
        return {
            "recommendation_id": doc["recommendation_id"], "revision": doc["revision"],
            "status": doc["status"], "review_status": doc["review_status"],
            "programme_code": doc.get("programme_code"), "qualifying_count": doc["qualifying_count"],
            "created_at": doc["created_at"],
        }

    def _customer_detail(self, detail: dict) -> dict:
        base = self._customer_summary(detail)
        if detail["status"] == "no_recommendation":
            return {**base, "message": detail["explanation"], "programme": None, "findings": []}
        if detail["status"] != "approved" or detail["review_status"] != "approved":
            return {**base, "status": "under_review" if detail["status"] not in {"rejected", "superseded"} else detail["status"],
                    "message": "This recommendation is awaiting administrator review. No programme is active.", "programme": None}
        programme = detail["programme"]
        return {
            **base, "message": detail["explanation"], "programme": {
                "code": programme["code"], "name": programme["name"],
                "duration_days": programme["duration_days"], "positioning": programme["positioning"],
                "inclusions": programme["inclusions"],
            },
            "findings": [{"planet": row["planet_name"], "classification": row["classification"]}
                         for row in detail["findings"] if row["qualifying"]],
            "pricing": self._verified_pricing(programme),
            "checkout_enabled": False, "programme_active": False,
        }

    @staticmethod
    def _verified_pricing(programme: dict) -> dict:
        """Price is shown only when definition and existing server catalogue agree."""
        from razorpay_gateway import PRODUCT_CATALOG

        pricing = programme.get("pricing") or {}
        product = PRODUCT_CATALOG.get(f"astro-planet-{programme['code']}", {})
        amount = pricing.get("amount")
        verified = bool(
            pricing.get("verified") and amount is not None and amount > 0
            and product.get("amount") == amount and product.get("currency", "INR") == pricing.get("currency", "INR")
        )
        if verified:
            return {"available": True, "amount_paise": amount, "currency": pricing.get("currency", "INR")}
        return {"available": False, "reason": "Programme pricing is not verified. The displayed ₹0 value is not treated as a price."}

    async def update_rules(self, tenant_id: str, payload, admin: dict) -> list[dict]:
        existing = await self.db.programme_eligibility_rules.find({"tenant_id": tenant_id}).sort("version", -1).to_list(1000)
        default_rows = []
        if not existing and tenant_id != "default":
            default_rows = await self.db.programme_eligibility_rules.find({"tenant_id": "default"}).sort("version", -1).to_list(1000)
        latest = max([row.get("version", 1) for row in existing + default_rows] or [0])
        version = latest + 1
        now = utcnow()
        ruleset_id = str(uuid.uuid4())
        for rule in payload.rules:
            data = rule.model_dump()
            await self.db.programme_eligibility_rules.insert_one({
                **data, "rule_id": str(uuid.uuid4()), "tenant_id": tenant_id,
                "ruleset_id": ruleset_id, "version": version, "status": "active",
                "approval_source": "administrator", "approved_by": str(admin.get("_id") or ""),
                "created_at": now,
            })
        await self.db.programme_eligibility_rules.update_many(
            {"tenant_id": tenant_id, "status": "active", "version": {"$ne": version}},
            {"$set": {"status": "retired", "retired_at": now}},
        )
        await self._audit(tenant_id, None, admin, "eligibility_rules_updated", payload.reason,
                          after={"version": version, "ruleset_id": ruleset_id, "rule_count": len(payload.rules)})
        return await self.active_rules(tenant_id)

    async def _audit(self, tenant_id: str, recommendation_id: str | None, actor: dict,
                     action: str, reason: str, before: dict | None = None, after: dict | None = None) -> None:
        await self.db.recommendation_audit_logs.insert_one({
            "audit_id": str(uuid.uuid4()), "tenant_id": tenant_id,
            "recommendation_id": recommendation_id, "action": action, "reason": reason,
            "actor_id": str(actor.get("_id") or actor.get("id") or ""),
            "actor_email": actor.get("email", ""), "before": before or {}, "after": after or {},
            "created_at": utcnow(),
        })
