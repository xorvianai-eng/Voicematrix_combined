"""Deterministic Phase 4 personalised playlist and listening-schedule assembly."""

import uuid
from datetime import datetime, timezone

from pymongo.errors import DuplicateKeyError

from .asset_validation import AssetValidationService
from .constants import NAKSHATRAS, PLANETS, SUPPORTED_EXTENSIONS, extension_for
from .recommendation_constants import PROGRAMME_BY_CODE
from .registry import AssetRegistryService, clean
from .report_analysis import ReportAnalysisService


def utcnow() -> str:
    return datetime.now(timezone.utc).isoformat()


class AssemblyError(ValueError):
    pass


def _issue(status: str, message: str, requirement_key: str, **extra) -> dict:
    return {
        "status": status, "message": message, "requirement_key": requirement_key,
        **extra,
    }


def _deduplicate_issues(issues: list[dict]) -> list[dict]:
    unique = {}
    for issue in issues:
        key = (
            issue.get("requirement_key"), issue.get("status"), issue.get("asset_id"),
            issue.get("category"), issue.get("session_number"),
        )
        unique[key] = issue
    return list(unique.values())


class ProgrammeAssemblyService:
    def __init__(self, db):
        self.db = db
        self.reports = ReportAnalysisService(db)
        self.validator = AssetValidationService(db)
        self.registry = AssetRegistryService(db)

    async def approved_options(self, tenant_id: str) -> list[dict]:
        rows = await self.db.programme_recommendations.find({
            "tenant_id": tenant_id, "status": "approved", "review_status": "approved",
        }).sort("created_at", -1).limit(100).to_list(100)
        return [{
            "recommendation_id": row["recommendation_id"],
            "customer_id": row["customer_id"], "customer_name": row["customer_name"],
            "source_report_id": row["source_report_id"],
            "public_report_id": row["public_report_id"],
            "source_report_hash": row["source_report_hash"],
            "programme_code": row["programme_code"],
            "programme": {
                "name": row["programme"]["name"],
                "duration_days": row["programme"]["duration_days"],
            },
            "qualifying_planets": row["qualifying_planets"],
            "qualifying_count": row["qualifying_count"],
            "recommendation_revision": row["revision"],
        } for row in rows]

    async def _approved_source(self, tenant_id: str, recommendation_id: str, admin: dict):
        recommendation = await self.db.programme_recommendations.find_one({
            "tenant_id": tenant_id, "recommendation_id": recommendation_id,
        })
        if not recommendation:
            raise AssemblyError("Phase 3 recommendation not found.")
        if recommendation.get("status") != "approved" or recommendation.get("review_status") != "approved":
            raise AssemblyError("Only an administrator-approved Phase 3 recommendation can be assembled.")
        if not recommendation.get("programme_code") or recommendation.get("validation_status") != "complete":
            raise AssemblyError("The approved recommendation does not have complete programme validation.")
        analysis = await self.reports.analyse(
            report_id=recommendation["source_report_id"],
            scan_id=recommendation["source_scan_id"], actor=admin, admin=True,
        )
        if analysis["report_hash"] != recommendation["source_report_hash"]:
            raise AssemblyError("The source report changed after Phase 3 approval; recommendation review is required.")
        approved_planets = list(recommendation.get("qualifying_planets") or [])
        current_planets = [f["planet"] for f in analysis["findings"] if f["qualifying"]]
        if approved_planets != current_planets:
            raise AssemblyError("The source scan findings changed; Phase 3 re-evaluation is required.")
        return recommendation, analysis

    async def _select_assets(self, tenant_id: str, validation: dict):
        grouped = {}
        issues = []
        for record in validation["records"]:
            if record.get("status") != "matched" or not record.get("asset"):
                continue
            requirement_key = record["requirement_key"]
            asset_id = record["asset_id"]
            asset = await self.registry.get_asset(tenant_id, asset_id)
            if not asset:
                issues.append(_issue(
                    "missing_asset", "The selected registry asset no longer exists.",
                    requirement_key, asset_id=asset_id,
                ))
                continue
            file_format = extension_for(asset.get("filename", ""), asset.get("mime_type", ""))
            if not asset.get("google_drive_file_id"):
                issues.append(_issue(
                    "invalid_asset", "The selected asset has no private Drive file identifier.",
                    requirement_key, asset_id=asset_id,
                ))
                continue
            if file_format not in SUPPORTED_EXTENSIONS:
                issues.append(_issue(
                    "invalid_asset", "Only MP3 and WAV assets can be assembled.",
                    requirement_key, asset_id=asset_id,
                ))
                continue
            duration = asset.get("duration_seconds")
            if not isinstance(duration, (int, float)) or isinstance(duration, bool) or duration <= 0:
                issues.append(_issue(
                    "missing_duration", "The selected asset needs a verified positive audio duration.",
                    requirement_key, asset_id=asset_id,
                ))
                continue
            version = asset.get("version")
            if not isinstance(version, int) or version < 1:
                issues.append(_issue(
                    "invalid_asset", "The selected asset has no valid pinned version.",
                    requirement_key, asset_id=asset_id,
                ))
                continue
            item = grouped.setdefault(asset_id, {
                "asset_id": asset_id, "asset_version": version,
                "audio_title": asset["filename"], "file_format": file_format,
                "duration_seconds": float(duration), "mapping_ids": set(),
                "requirement_keys": set(), "categories": set(), "planets": set(),
                "nakshatras": set(), "session_numbers": set(),
            })
            if item["asset_version"] != version:
                issues.append(_issue(
                    "asset_version_conflict", "One asset returned conflicting pinned versions.",
                    requirement_key, asset_id=asset_id,
                ))
                continue
            item["mapping_ids"].add(record["asset"]["mapping_id"])
            item["requirement_keys"].add(requirement_key)
            item["categories"].add(record["category"])
            if record.get("planet"):
                item["planets"].add(record["planet"])
            if record.get("nakshatra"):
                item["nakshatras"].add(record["nakshatra"])
            if record.get("session_number") is not None:
                item["session_numbers"].add(record["session_number"])
        return list(grouped.values()), issues

    @staticmethod
    def _sequence(items: list[dict], programme: dict) -> list[dict]:
        categories = ["planetary_sound", "core_session"]
        categories += [c for c in programme["required_planet_categories"] if c != "planetary_sound"]
        if programme.get("requires_nakshatra_collection"):
            categories.append("nakshatra_deity")
        order = {category: index for index, category in enumerate(categories)}
        planet_order = {planet: index for index, planet in enumerate(PLANETS)}
        nakshatra_order = {name: index for index, name in enumerate(NAKSHATRAS)}
        prepared = []
        for item in items:
            item["categories"] = sorted(item["categories"], key=lambda c: order.get(c, 999))
            item["category"] = item["categories"][0]
            item["planets"] = sorted(item["planets"], key=lambda p: planet_order.get(p, 999))
            item["planet"] = item["planets"][0] if item["planets"] else None
            item["nakshatras"] = sorted(item["nakshatras"], key=lambda n: nakshatra_order.get(n, 999))
            item["nakshatra"] = item["nakshatras"][0] if item["nakshatras"] else None
            item["session_numbers"] = sorted(item["session_numbers"])
            item["session_number"] = item["session_numbers"][0] if item["session_numbers"] else None
            item["mapping_ids"] = sorted(item["mapping_ids"])
            item["requirement_keys"] = sorted(item["requirement_keys"])
            prepared.append(item)
        prepared.sort(key=lambda item: (
            order.get(item["category"], 999),
            planet_order.get(item["planet"], 999) if item["planet"] else 999,
            item["session_number"] or 999,
            nakshatra_order.get(item["nakshatra"], 999) if item["nakshatra"] else 999,
            item["audio_title"], item["asset_id"],
        ))
        for sequence, item in enumerate(prepared, start=1):
            item["sequence"] = sequence
            item["item_id"] = str(uuid.uuid4())
        return prepared

    async def active_rules(self, tenant_id: str, programme_code: str) -> list[dict]:
        rows = await self.db.programme_listening_rules.find({
            "tenant_id": tenant_id, "programme_code": programme_code, "status": "active",
        }).sort("version", -1).to_list(300)
        if not rows and tenant_id != "default":
            rows = await self.db.programme_listening_rules.find({
                "tenant_id": "default", "programme_code": programme_code, "status": "active",
            }).sort("version", -1).to_list(300)
        return [clean(row) for row in rows]

    def _apply_listening_rules(self, items: list[dict], validation: dict, rules: list[dict]):
        rule_map = {(r["category"], r.get("session_number")): r for r in rules}
        required = {
            (record["category"], record.get("session_number"))
            for record in validation["records"]
        }
        issues = []
        for category, session_number in sorted(required, key=lambda v: (v[0], v[1] or 0)):
            if (category, session_number) not in rule_map:
                suffix = f" session {session_number}" if session_number else ""
                issues.append(_issue(
                    "missing_listening_rule",
                    f"Administrator listening rules are required for {category}{suffix}; no schedule was assumed.",
                    f"listening:{category}:{session_number or 'collection'}",
                    category=category, session_number=session_number,
                ))
        schedule = []
        for item in items:
            item_rules = []
            for category in item["categories"]:
                key = (category, item.get("session_number") if category == "core_session" else None)
                rule = rule_map.get(key)
                if rule:
                    item_rules.append(rule)
                    for day in range(rule["start_day"], rule["end_day"] + 1, rule["repeat_every_days"]):
                        schedule.append({
                            "schedule_id": str(uuid.uuid4()), "day": day,
                            "sequence": item["sequence"], "item_id": item["item_id"],
                            "audio_title": item["audio_title"], "category": category,
                            "planet": item.get("planet"), "session_number": item.get("session_number"),
                            "listening_period": rule["listening_period"],
                            "instructions": rule["instructions"], "rule_id": rule["rule_id"],
                            "duration_seconds": item["duration_seconds"],
                        })
            item["listening_instructions"] = "\n".join(dict.fromkeys(r["instructions"] for r in item_rules))
            item["scheduled_listening_periods"] = [
                f"Days {r['start_day']}–{r['end_day']}; every {r['repeat_every_days']} day(s); {r['listening_period']}"
                for r in item_rules
            ]
        schedule.sort(key=lambda row: (row["day"], row["listening_period"], row["sequence"], row["schedule_id"]))
        return schedule, issues

    async def assemble(self, tenant_id: str, recommendation_id: str, admin: dict,
                       regenerate_of: dict | None = None) -> dict:
        if regenerate_of is None:
            existing = await self.db.personalised_programmes.find({
                "tenant_id": tenant_id, "recommendation_id": recommendation_id,
                "status": {"$ne": "superseded"},
            }).sort("revision", -1).limit(1).to_list(1)
            if existing:
                result = await self.detail(tenant_id, existing[0]["programme_id"])
                result["deduplicated"] = True
                return result

        recommendation, analysis = await self._approved_source(tenant_id, recommendation_id, admin)
        programme = recommendation["programme"]
        qualifying_planets = list(recommendation["qualifying_planets"])
        validation = await self.validator.validate(tenant_id, programme, qualifying_planets)
        items, asset_issues = await self._select_assets(tenant_id, validation)
        items = self._sequence(items, programme)
        rules = await self.active_rules(tenant_id, programme["code"])
        schedule, listening_issues = self._apply_listening_rules(items, validation, rules)
        issues = _deduplicate_issues(validation["issues"] + asset_issues + listening_issues)
        complete = bool(items) and validation["status"] == "complete" and not issues
        status = "ready" if complete else "incomplete"
        revision = int(regenerate_of.get("revision") or 0) + 1 if regenerate_of else 1
        programme_id = str(uuid.uuid4())
        playlist_id = str(uuid.uuid4())
        now = utcnow()
        findings = await self.db.recommendation_findings.find({
            "tenant_id": tenant_id, "recommendation_id": recommendation_id, "qualifying": True,
        }).sort("planet", 1).to_list(20)
        ruleset = ({
            "ruleset_id": rules[0]["ruleset_id"], "version": rules[0]["version"],
        } if rules else None)
        total_audio_seconds = round(sum(item["duration_seconds"] for item in items), 3)
        asset_versions = {item["asset_id"]: item["asset_version"] for item in items}
        package = {
            "programme_id": programme_id, "playlist_id": playlist_id, "tenant_id": tenant_id,
            "customer_id": recommendation["customer_id"], "customer_name": recommendation["customer_name"],
            "recommendation_id": recommendation_id, "recommendation_revision": recommendation["revision"],
            "idempotency_key": recommendation_id, "revision": revision,
            "previous_programme_id": regenerate_of.get("programme_id") if regenerate_of else None,
            "programme_code": programme["code"],
            "programme": {
                "code": programme["code"], "name": programme["name"],
                "duration_days": programme["duration_days"], "positioning": programme["positioning"],
            },
            "source_report": {
                "report_id": recommendation["source_report_id"],
                "public_report_id": recommendation["public_report_id"],
                "scan_id": recommendation["source_scan_id"],
                "created_at": recommendation.get("report_created_at"),
                "sha256": recommendation["source_report_hash"],
            },
            "planetary_findings": [{
                "planet": row["planet"], "planet_name": row["planet_name"],
                "hits": row["hits"], "classification": row["classification"],
            } for row in findings],
            "status": status, "review_status": "pending", "validation_status": "complete" if complete else "incomplete",
            "track_count": len(items), "total_audio_seconds": total_audio_seconds,
            "scheduled_listening_seconds": round(sum(row["duration_seconds"] for row in schedule), 3),
            "schedule_day_count": len({row["day"] for row in schedule}),
            "listening_ruleset": ruleset, "asset_versions": asset_versions,
            "playback_enabled": False, "programme_active": False,
            "created_at": now, "updated_at": now, "created_by": str(admin.get("_id") or admin.get("id") or ""),
        }
        try:
            await self.db.personalised_programmes.insert_one(package)
        except DuplicateKeyError:
            if regenerate_of is not None:
                raise AssemblyError("This personalised programme revision already exists.")
            existing = await self.db.personalised_programmes.find_one({
                "tenant_id": tenant_id, "recommendation_id": recommendation_id, "revision": 1,
            })
            result = await self.detail(tenant_id, existing["programme_id"])
            result["deduplicated"] = True
            return result
        await self.db.programme_playlists.insert_one({
            "playlist_id": playlist_id, "programme_id": programme_id, "tenant_id": tenant_id,
            "revision": revision, "sequence_policy": "programme_category_order_v1",
            "track_count": len(items), "total_audio_seconds": total_audio_seconds,
            "status": status, "created_at": now,
        })
        for item in items:
            await self.db.programme_playlist_items.insert_one({
                **item, "programme_id": programme_id, "playlist_id": playlist_id,
                "tenant_id": tenant_id, "created_at": now,
            })
        for row in schedule:
            await self.db.programme_listening_schedules.insert_one({
                **row, "programme_id": programme_id, "playlist_id": playlist_id,
                "tenant_id": tenant_id, "created_at": now,
            })
        for issue in issues:
            await self.db.programme_validation_results.insert_one({
                **issue, "validation_id": str(uuid.uuid4()), "programme_id": programme_id,
                "tenant_id": tenant_id, "created_at": now,
            })
        await self.db.programme_generation_history.insert_one({
            "generation_id": str(uuid.uuid4()), "tenant_id": tenant_id, "programme_id": programme_id,
            "recommendation_id": recommendation_id, "revision": revision,
            "action": "regenerated" if regenerate_of else "assembled",
            "source_report_hash": recommendation["source_report_hash"],
            "asset_versions": asset_versions, "listening_ruleset": ruleset,
            "status": status, "issue_count": len(issues),
            "actor_id": str(admin.get("_id") or admin.get("id") or ""),
            "actor_email": admin.get("email", ""), "created_at": now,
        })
        if regenerate_of is not None:
            await self.db.personalised_programmes.update_one(
                {"tenant_id": tenant_id, "programme_id": regenerate_of["programme_id"]},
                {"$set": {"status": "superseded", "superseded_by": programme_id, "updated_at": now}},
            )
        await self._audit(
            tenant_id, programme_id, admin, "programme_regenerated" if regenerate_of else "programme_assembled",
            "Regeneration after administrator request" if regenerate_of else "Approved Phase 3 recommendation assembled",
            after={"revision": revision, "status": status, "track_count": len(items), "issues": len(issues)},
        )
        result = await self.detail(tenant_id, programme_id)
        result["deduplicated"] = False
        return result

    async def detail(self, tenant_id: str, programme_id: str) -> dict | None:
        package = await self.db.personalised_programmes.find_one({
            "tenant_id": tenant_id, "programme_id": programme_id,
        })
        if not package:
            return None
        playlist = await self.db.programme_playlists.find_one({
            "tenant_id": tenant_id, "programme_id": programme_id,
        })
        items = await self.db.programme_playlist_items.find({
            "tenant_id": tenant_id, "programme_id": programme_id,
        }).sort("sequence", 1).to_list(2000)
        schedule = await self.db.programme_listening_schedules.find({
            "tenant_id": tenant_id, "programme_id": programme_id,
        }).sort([("day", 1), ("sequence", 1)]).to_list(20000)
        issues = await self.db.programme_validation_results.find({
            "tenant_id": tenant_id, "programme_id": programme_id,
        }).to_list(2000)
        return {
            **clean(package), "playlist": clean(playlist),
            "items": [clean(row) for row in items],
            "schedule": [clean(row) for row in schedule],
            "validation_results": [clean(row) for row in issues],
        }

    async def list_programmes(self, tenant_id: str, customer_id: str | None = None,
                              recommendation_id: str | None = None) -> list[dict]:
        query = {"tenant_id": tenant_id}
        if customer_id:
            query["customer_id"] = customer_id
        if recommendation_id:
            query["recommendation_id"] = recommendation_id
        rows = await self.db.personalised_programmes.find(query).sort("created_at", -1).limit(100).to_list(100)
        return [clean(row) for row in rows]

    async def history(self, tenant_id: str, programme_id: str) -> dict:
        package = await self.db.personalised_programmes.find_one({
            "tenant_id": tenant_id, "programme_id": programme_id,
        })
        if not package:
            raise AssemblyError("Personalised programme not found.")
        generations = await self.db.programme_generation_history.find({
            "tenant_id": tenant_id, "recommendation_id": package["recommendation_id"],
        }).sort("created_at", -1).to_list(100)
        audits = await self.db.programme_assembly_audit_logs.find({
            "tenant_id": tenant_id, "recommendation_id": package["recommendation_id"],
        }).sort("created_at", -1).to_list(200)
        return {"generations": [clean(row) for row in generations], "audits": [clean(row) for row in audits]}

    @staticmethod
    def _asset_signature(items: list[dict]) -> list[dict]:
        return sorted([{
            "asset_id": item["asset_id"], "asset_version": item["asset_version"],
            "audio_title": item["audio_title"], "duration_seconds": item["duration_seconds"],
            "categories": item["categories"], "requirement_keys": item["requirement_keys"],
            "session_number": item.get("session_number"),
        } for item in items], key=lambda item: (item["asset_id"], item["requirement_keys"]))

    async def _assert_approval_ready(self, tenant_id: str, package: dict, admin: dict) -> None:
        if package.get("status") != "ready" or package.get("validation_status") != "complete":
            raise AssemblyError("Only a complete personalised programme can be approved.")
        recommendation, _ = await self._approved_source(tenant_id, package["recommendation_id"], admin)
        validation = await self.validator.validate(
            tenant_id, recommendation["programme"], recommendation["qualifying_planets"],
        )
        items, asset_issues = await self._select_assets(tenant_id, validation)
        items = self._sequence(items, recommendation["programme"])
        rules = await self.active_rules(tenant_id, recommendation["programme_code"])
        _, listening_issues = self._apply_listening_rules(items, validation, rules)
        if validation["status"] != "complete" or asset_issues or listening_issues:
            raise AssemblyError("Registry or listening-rule validation is incomplete; regenerate after correction.")
        current_ruleset = (rules[0]["ruleset_id"], rules[0]["version"]) if rules else None
        pinned = package.get("listening_ruleset") or {}
        if current_ruleset != (pinned.get("ruleset_id"), pinned.get("version")):
            raise AssemblyError("Listening rules changed after assembly; regenerate before approval.")
        current_signature = self._asset_signature(items)
        pinned_items = await self.db.programme_playlist_items.find({
            "tenant_id": tenant_id, "programme_id": package["programme_id"],
        }).to_list(2000)
        if current_signature != self._asset_signature(pinned_items):
            raise AssemblyError("Asset content, versions, durations, or mappings changed; regenerate before approval.")

    async def review(self, tenant_id: str, programme_id: str, payload, admin: dict) -> dict:
        package = await self.db.personalised_programmes.find_one({
            "tenant_id": tenant_id, "programme_id": programme_id,
        })
        if not package:
            raise AssemblyError("Personalised programme not found.")
        if package.get("status") == "superseded":
            raise AssemblyError("A superseded programme cannot be reviewed.")
        if payload.action == "approve":
            await self._assert_approval_ready(tenant_id, package, admin)
        now = utcnow()
        updates = {
            "review_status": "approved" if payload.action == "approve" else "rejected",
            "status": "approved" if payload.action == "approve" else "rejected",
            "reviewed_by": str(admin.get("_id") or admin.get("id") or ""),
            "reviewed_at": now, "review_reason": payload.reason.strip(), "updated_at": now,
        }
        await self.db.personalised_programmes.update_one(
            {"tenant_id": tenant_id, "programme_id": programme_id}, {"$set": updates},
        )
        await self.db.programme_playlists.update_one(
            {"tenant_id": tenant_id, "programme_id": programme_id},
            {"$set": {"status": updates["status"]}},
        )
        await self._audit(
            tenant_id, programme_id, admin, f"programme_review_{payload.action}",
            payload.reason.strip() or "Administrator approved the complete personalised programme",
            before={"status": package["status"], "review_status": package["review_status"]},
            after={"status": updates["status"], "review_status": updates["review_status"]},
        )
        return await self.detail(tenant_id, programme_id)

    async def regenerate(self, tenant_id: str, programme_id: str, admin: dict) -> dict:
        package = await self.db.personalised_programmes.find_one({
            "tenant_id": tenant_id, "programme_id": programme_id,
        })
        if not package:
            raise AssemblyError("Personalised programme not found.")
        if package.get("status") == "superseded":
            raise AssemblyError("Regenerate the latest personalised programme revision.")
        return await self.assemble(
            tenant_id, package["recommendation_id"], admin, regenerate_of=package,
        )

    async def save_rules(self, tenant_id: str, payload, admin: dict) -> list[dict]:
        existing = await self.db.programme_listening_rules.find({
            "tenant_id": tenant_id, "programme_code": payload.programme_code,
        }).sort("version", -1).to_list(2000)
        inherited = []
        if not existing and tenant_id != "default":
            inherited = await self.db.programme_listening_rules.find({
                "tenant_id": "default", "programme_code": payload.programme_code,
            }).sort("version", -1).to_list(2000)
        version = max([row.get("version", 0) for row in existing + inherited] or [0]) + 1
        ruleset_id = str(uuid.uuid4())
        now = utcnow()
        for rule in payload.rules:
            await self.db.programme_listening_rules.insert_one({
                **rule.model_dump(), "rule_id": str(uuid.uuid4()), "tenant_id": tenant_id,
                "programme_code": payload.programme_code, "ruleset_id": ruleset_id,
                "version": version, "status": "active", "approved_by": str(admin.get("_id") or ""),
                "created_at": now,
            })
        await self.db.programme_listening_rules.update_many(
            {"tenant_id": tenant_id, "programme_code": payload.programme_code,
             "status": "active", "version": {"$ne": version}},
            {"$set": {"status": "retired", "retired_at": now}},
        )
        await self._audit(
            tenant_id, None, admin, "listening_rules_updated", payload.reason,
            after={"programme_code": payload.programme_code, "ruleset_id": ruleset_id,
                   "version": version, "rule_count": len(payload.rules)},
        )
        return await self.active_rules(tenant_id, payload.programme_code)

    async def audit_logs(self, tenant_id: str, limit: int = 100) -> list[dict]:
        rows = await self.db.programme_assembly_audit_logs.find({
            "tenant_id": tenant_id,
        }).sort("created_at", -1).limit(limit).to_list(limit)
        return [clean(row) for row in rows]

    async def customer_list(self, actor: dict) -> list[dict]:
        tenant_id = str(actor.get("tenant_id") or "default")
        rows = await self.db.personalised_programmes.find({
            "tenant_id": tenant_id, "customer_id": str(actor["_id"]),
        }).sort("created_at", -1).limit(20).to_list(20)
        return [self._customer_summary(row) for row in rows]

    async def customer_view(self, actor: dict, programme_id: str) -> dict:
        tenant_id = str(actor.get("tenant_id") or "default")
        package = await self.db.personalised_programmes.find_one({
            "tenant_id": tenant_id, "customer_id": str(actor["_id"]), "programme_id": programme_id,
        })
        if not package:
            raise AssemblyError("Personalised programme not found.")
        detail = await self.detail(tenant_id, programme_id)
        return self._customer_detail(detail)

    @staticmethod
    def _customer_status(status: str) -> str:
        if status == "approved":
            return "approved"
        if status == "superseded":
            return "superseded"
        return "preparing"

    def _customer_summary(self, row: dict) -> dict:
        approved = row["status"] == "approved" and row["review_status"] == "approved"
        return {
            "programme_id": row["programme_id"], "revision": row["revision"],
            "status": self._customer_status(row["status"]),
            "programme": row["programme"],
            "track_count": row["track_count"] if approved else None,
            "total_audio_seconds": row["total_audio_seconds"] if approved else None,
            "created_at": row["created_at"],
        }

    def _customer_detail(self, detail: dict) -> dict:
        base = self._customer_summary(detail)
        if detail["status"] != "approved" or detail["review_status"] != "approved":
            return {
                **base, "message": "Your personalised programme is being prepared and reviewed. No assets are visible before final approval.",
                "items": [], "schedule": [], "playback_enabled": False, "programme_active": False,
                "progress": {"status": "not_tracked", "message": "Listening progress is not recorded in Phase 4."},
            }
        return {
            **base,
            "message": "Your administrator-approved personalised programme is ready for the later delivery phase.",
            "items": [{
                "sequence": row["sequence"], "audio_title": row["audio_title"],
                "asset_id": row["asset_id"], "asset_version": row["asset_version"],
                "category": row["category"], "planet": row.get("planet"),
                "session_number": row.get("session_number"), "duration_seconds": row["duration_seconds"],
                "file_format": row["file_format"], "listening_instructions": row["listening_instructions"],
                "scheduled_listening_periods": row["scheduled_listening_periods"],
            } for row in detail["items"]],
            "schedule": [{
                "day": row["day"], "sequence": row["sequence"], "audio_title": row["audio_title"],
                "category": row["category"], "planet": row.get("planet"),
                "session_number": row.get("session_number"), "listening_period": row["listening_period"],
                "instructions": row["instructions"], "duration_seconds": row["duration_seconds"],
            } for row in detail["schedule"]],
            "playback_enabled": False, "programme_active": False,
            "progress": {"status": "not_tracked", "message": "Listening progress is not recorded in Phase 4."},
        }

    async def _audit(self, tenant_id: str, programme_id: str | None, admin: dict,
                     action: str, reason: str, before: dict | None = None, after: dict | None = None) -> None:
        recommendation_id = None
        if programme_id:
            package = await self.db.personalised_programmes.find_one({
                "tenant_id": tenant_id, "programme_id": programme_id,
            })
            recommendation_id = package.get("recommendation_id") if package else None
        await self.db.programme_assembly_audit_logs.insert_one({
            "audit_id": str(uuid.uuid4()), "tenant_id": tenant_id,
            "programme_id": programme_id, "recommendation_id": recommendation_id,
            "action": action, "reason": reason,
            "actor_id": str(admin.get("_id") or admin.get("id") or ""),
            "actor_email": admin.get("email", ""), "before": before or {}, "after": after or {},
            "created_at": utcnow(),
        })
