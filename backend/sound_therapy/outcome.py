"""Deterministic Phase 6 adherence, closure, comparison, and renewal intelligence."""

import uuid
from collections import defaultdict
from datetime import date, datetime, timedelta, timezone
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

from pymongo.errors import DuplicateKeyError

from .recommendation import ProgrammeRecommendationService, RecommendationError
from .registry import clean, tenant_for
from .report_analysis import ReportAnalysisService

CLASSIFICATION_RANK = {"missing": 0, "weak": 1, "normal": 2}
CLOSED_STATES = {"completed", "incomplete_reviewed"}


def utcnow() -> datetime:
    return datetime.now(timezone.utc)


def iso(value: datetime | None = None) -> str:
    return (value or utcnow()).isoformat()


def parse_time(value) -> datetime:
    if isinstance(value, datetime):
        parsed = value
    else:
        parsed = datetime.fromisoformat(str(value).replace("Z", "+00:00"))
    return parsed.replace(tzinfo=timezone.utc) if parsed.tzinfo is None else parsed


class OutcomeError(ValueError):
    pass


class ProgrammeOutcomeService:
    def __init__(self, db):
        self.db = db
        self.reports = ReportAnalysisService(db)
        self.recommendations = ProgrammeRecommendationService(db)

    async def _package(self, tenant_id: str, programme_id: str, customer_id: str | None = None) -> dict:
        query = {"tenant_id": tenant_id, "programme_id": programme_id}
        if customer_id is not None:
            query["customer_id"] = customer_id
        package = await self.db.personalised_programmes.find_one(query)
        if not package:
            raise OutcomeError("Programme outcome not found.")
        return package

    @staticmethod
    def _today(delivery: dict, now: datetime | None) -> date:
        current = now or utcnow()
        if current.tzinfo is None:
            current = current.replace(tzinfo=timezone.utc)
        try:
            zone = ZoneInfo(delivery.get("timezone") or "UTC")
        except (ZoneInfoNotFoundError, ValueError) as exc:
            raise OutcomeError("The programme timezone is invalid.") from exc
        return current.astimezone(zone).date()

    @staticmethod
    def _valid_completion(session: dict, events: list[dict]) -> bool:
        duration = float(session.get("duration_seconds") or 0)
        # Use the accepted completion event itself. A later replay may reset the
        # session's current position, but must not erase or duplicate completion.
        evidence = any(
            event.get("completion_accepted") and event.get("completion_status") == "completed"
            and event.get("event_type") in {"complete", "admin_correction"}
            and float(event.get("actual_listening_seconds") or 0) >= duration * 0.90
            and float(event.get("position_seconds") or 0) >= duration * 0.90
            for event in events
        )
        return bool(session.get("completion_status") == "completed" and duration > 0 and evidence)

    @staticmethod
    def _period_groups(sessions: list[dict], valid_ids: set[str], events_by_session: dict) -> tuple[list, list]:
        days = defaultdict(lambda: {
            "scheduled": 0, "completed": 0, "missed": 0, "interrupted": 0,
            "replayed": 0, "listening_seconds": 0.0,
        })
        for session in sessions:
            row = days[(session["programme_day"], session["scheduled_date"])]
            row["programme_day"] = session["programme_day"]
            row["scheduled_date"] = session["scheduled_date"]
            row["scheduled"] += 1
            row["completed"] += session["session_id"] in valid_ids
            row["missed"] += session.get("completion_status") == "missed"
            events = events_by_session.get(session["session_id"], [])
            row["interrupted"] += bool(session.get("interruption_count")) or any(e.get("event_type") == "interrupted" for e in events)
            row["replayed"] += sum(e.get("event_type") == "start" for e in events) > 1 or any(e.get("ignored_repeated_completion") for e in events)
            row["listening_seconds"] += float(session.get("actual_listening_seconds") or 0)
        daily = []
        for row in sorted(days.values(), key=lambda item: item["programme_day"]):
            row["adherence_percent"] = round(row["completed"] * 100 / row["scheduled"], 2) if row["scheduled"] else 0
            row["listening_seconds"] = round(row["listening_seconds"], 3)
            daily.append(row)
        weeks = defaultdict(lambda: {"scheduled": 0, "completed": 0, "missed": 0, "interrupted": 0, "replayed": 0, "listening_seconds": 0.0})
        for row in daily:
            week_number = (row["programme_day"] - 1) // 7 + 1
            week = weeks[week_number]
            week["programme_week"] = week_number
            for key in ("scheduled", "completed", "missed", "interrupted", "replayed", "listening_seconds"):
                week[key] += row[key]
        weekly = []
        for row in sorted(weeks.values(), key=lambda item: item["programme_week"]):
            row["adherence_percent"] = round(row["completed"] * 100 / row["scheduled"], 2) if row["scheduled"] else 0
            row["listening_seconds"] = round(row["listening_seconds"], 3)
            weekly.append(row)
        return daily, weekly

    @staticmethod
    def _consistent_misses(sessions: list[dict]) -> list[dict]:
        grouped = defaultdict(list)
        for session in sessions:
            grouped[session["item_id"]].append(session)
        results = []
        for rows in grouped.values():
            missed = [row for row in rows if row.get("completion_status") == "missed"]
            completed = [row for row in rows if row.get("completion_status") == "completed"]
            if len(missed) >= 2 and len(missed) >= len(completed):
                results.append({
                    "audio_title": rows[0]["audio_title"], "category": rows[0]["category"],
                    "scheduled_count": len(rows), "missed_count": len(missed),
                    "programme_days": sorted(row["programme_day"] for row in missed),
                })
        return sorted(results, key=lambda row: (-row["missed_count"], row["audio_title"]))

    async def _refresh(self, package: dict, now: datetime | None = None) -> dict:
        tenant_id = package["tenant_id"]
        programme_id = package["programme_id"]
        delivery = await self.db.programme_deliveries.find_one({"tenant_id": tenant_id, "programme_id": programme_id})
        sessions = await self.db.listening_sessions.find({"tenant_id": tenant_id, "programme_id": programme_id}).sort(
            [("programme_day", 1), ("sequence", 1)]
        ).to_list(20000)
        events = await self.db.listening_events.find({"tenant_id": tenant_id, "programme_id": programme_id}).sort(
            "created_at", 1
        ).to_list(100000)
        events_by_session = defaultdict(list)
        for event in events:
            events_by_session[event["session_id"]].append(event)
        valid_ids = {
            session["session_id"] for session in sessions
            if self._valid_completion(session, events_by_session.get(session["session_id"], []))
        }
        total = len(sessions)
        valid_completed = len(valid_ids)
        recorded_completed = sum(row.get("completion_status") == "completed" for row in sessions)
        missed = sum(row.get("completion_status") == "missed" for row in sessions)
        interrupted = sum(
            bool(row.get("interruption_count")) or any(e.get("event_type") == "interrupted" for e in events_by_session.get(row["session_id"], []))
            for row in sessions
        )
        replayed = sum(
            sum(e.get("event_type") == "start" for e in events_by_session.get(row["session_id"], [])) > 1
            or any(e.get("ignored_repeated_completion") for e in events_by_session.get(row["session_id"], []))
            for row in sessions
        )
        listening_seconds = round(sum(float(row.get("actual_listening_seconds") or 0) for row in sessions), 3)
        daily, weekly = self._period_groups(sessions, valid_ids, events_by_session)
        today = self._today(delivery, now) if delivery else (now or utcnow()).date()
        start = date.fromisoformat(delivery["start_date"]) if delivery and delivery.get("start_date") else None
        duration_days = int(package["programme"]["duration_days"])
        end = start + timedelta(days=duration_days - 1) if start else None
        period_ended = bool(end and today > end)
        reviews = await self.db.programme_completion_reviews.find({
            "tenant_id": tenant_id, "programme_id": programme_id,
        }).sort("created_at", -1).limit(1).to_list(1)
        latest_review = reviews[0] if reviews else None
        if not delivery or not start or not total:
            completion_status = "not_activated"
        elif valid_completed == total:
            completion_status = "completed"
        elif period_ended and latest_review and latest_review["action"] == "confirm_incomplete":
            completion_status = "incomplete_reviewed"
        elif period_ended:
            completion_status = "incomplete_pending_review"
        else:
            completion_status = "in_progress"
        adherence = round(valid_completed * 100 / total, 2) if total else 0
        analytics = {
            "scheduled_sessions": total, "completed_sessions": valid_completed,
            "recorded_completed_sessions": recorded_completed,
            "pending_sessions": total - recorded_completed - missed,
            "missed_sessions": missed, "interrupted_sessions": interrupted,
            "replayed_sessions": replayed, "listening_seconds": listening_seconds,
            "listening_minutes": round(listening_seconds / 60, 2),
            "completion_percent": adherence, "adherence_score": adherence,
            "daily_adherence": daily, "weekly_adherence": weekly,
            "consistently_missed_sessions": self._consistent_misses(sessions),
        }
        comparison = await self.db.programme_report_comparisons.find({
            "tenant_id": tenant_id, "programme_id": programme_id,
        }).sort("created_at", -1).limit(1).to_list(1)
        renewal = await self.db.programme_renewals.find({
            "tenant_id": tenant_id, "source_programme_id": programme_id,
        }).sort("created_at", -1).limit(1).to_list(1)
        comparison = comparison[0] if comparison else None
        renewal = renewal[0] if renewal else None
        observations = [f"{valid_completed} of {total} scheduled sessions have valid completion evidence."]
        if missed:
            observations.append(f"{missed} scheduled sessions are recorded as missed; they are not counted as completed.")
        if interrupted:
            observations.append(f"{interrupted} sessions include an interruption record; actual listening time remains separately recorded.")
        if comparison:
            observations.append(
                f"Follow-up classifications: {comparison['improved_count']} improved, {comparison['unchanged_count']} unchanged, "
                f"{comparison['deteriorated_count']} deteriorated under the existing raw-hit rules. This is not a clinical assessment."
            )
        else:
            observations.append("No authenticated follow-up Planetary report comparison is available.")
        if renewal and renewal.get("review_status") == "approved":
            next_step = (
                "The administrator has approved a next-step option. Customer consent is recorded; no new programme is automatically activated."
                if renewal["status"] == "approved_consented" else
                "The administrator has approved a next-step option for customer consent. No new programme is prescribed or activated automatically."
            )
        elif completion_status == "incomplete_pending_review":
            next_step = "Administrator completion review is required. Elapsed calendar days alone do not complete this programme."
        elif completion_status == "completed":
            next_step = "Review the neutral outcome observations with an administrator. No renewal is automatic."
        else:
            next_step = "Continue only the existing approved schedule; no new programme is prescribed."
        report = {
            "programme_name": package["programme"]["name"], "programme_duration_days": duration_days,
            "start_date": delivery.get("start_date") if delivery else None, "end_date": end.isoformat() if end else None,
            "sessions_scheduled": total, "sessions_completed": valid_completed,
            "listening_adherence_percent": adherence, "missed_sessions": missed,
            "comparison_available": bool(comparison), "completion_status": completion_status,
            "neutral_observations": observations, "next_step_recommendation": next_step,
            "clinical_claim": False, "generated_at": iso(now),
        }
        outcome = {
            "tenant_id": tenant_id, "customer_id": package["customer_id"], "programme_id": programme_id,
            "programme": package["programme"], "customer_name": package.get("customer_name"),
            "delivery_status": delivery.get("lifecycle_status") if delivery else "not_created",
            "start_date": delivery.get("start_date") if delivery else None,
            "end_date": end.isoformat() if end else None, "timezone": delivery.get("timezone") if delivery else "UTC",
            "period_ended": period_ended, "completion_status": completion_status,
            "latest_completion_review_id": latest_review.get("review_id") if latest_review else None,
            "analytics": analytics, "outcome_report": report, "updated_at": iso(now),
        }
        await self.db.programme_outcomes.update_one(
            {"tenant_id": tenant_id, "programme_id": programme_id},
            {"$set": outcome, "$setOnInsert": {"outcome_id": str(uuid.uuid4()), "created_at": iso(now)}},
            upsert=True,
        )
        return outcome

    @staticmethod
    def _customer_comparison(comparison: dict | None) -> dict | None:
        if not comparison:
            return None
        return {
            "comparison_id": comparison["comparison_id"],
            "before_report_public_id": comparison["before_report"]["public_report_id"],
            "after_report_public_id": comparison["after_report"]["public_report_id"],
            "before_report_created_at": comparison["before_report"]["created_at"],
            "after_report_created_at": comparison["after_report"]["created_at"],
            "findings": [{
                "planet": row["planet"], "planet_name": row["planet_name"],
                "before_classification": row["before_classification"], "after_classification": row["after_classification"],
                "change": row["change"],
            } for row in comparison["findings"]],
            "improved_count": comparison["improved_count"], "unchanged_count": comparison["unchanged_count"],
            "deteriorated_count": comparison["deteriorated_count"],
            "clinical_claim": False, "created_at": comparison["created_at"],
        }

    @staticmethod
    def _customer_renewal(renewal: dict | None) -> dict | None:
        if not renewal or renewal.get("review_status") != "approved":
            return None
        programme = renewal.get("programme")
        return {
            "renewal_id": renewal["renewal_id"], "status": renewal["status"],
            "programme": {key: programme.get(key) for key in (
                "code", "name", "duration_days", "positioning", "inclusions",
            )} if programme else None,
            "rule": renewal.get("rule"), "reviewed_at": renewal.get("reviewed_at"),
            "customer_consent_at": renewal.get("customer_consent_at"),
            "activation_allowed": False, "automatic_prescription": False,
        }

    async def detail(self, tenant_id: str, programme_id: str, *, customer_id: str | None = None,
                     admin: bool = False, now: datetime | None = None) -> dict:
        package = await self._package(tenant_id, programme_id, customer_id)
        outcome = await self._refresh(package, now)
        comparison = await self.db.programme_report_comparisons.find({
            "tenant_id": tenant_id, "programme_id": programme_id,
        }).sort("created_at", -1).limit(1).to_list(1)
        renewals = await self.db.programme_renewals.find({
            "tenant_id": tenant_id, "source_programme_id": programme_id,
        }).sort("created_at", -1).limit(1).to_list(1)
        comparison = clean(comparison[0]) if comparison else None
        renewal = clean(renewals[0]) if renewals else None
        result = {
            "programme_id": programme_id, "programme": package["programme"],
            "customer_id": package["customer_id"], "customer_name": package.get("customer_name"),
            "source_report": package["source_report"], "planetary_findings": package.get("planetary_findings", []),
            **outcome, "comparison": comparison if admin else self._customer_comparison(comparison),
            "renewal": renewal if admin else self._customer_renewal(renewal),
        }
        if admin:
            audits = await self.db.programme_outcome_audit_logs.find({
                "tenant_id": tenant_id, "programme_id": programme_id,
            }).sort("created_at", -1).to_list(200)
            reviews = await self.db.programme_completion_reviews.find({
                "tenant_id": tenant_id, "programme_id": programme_id,
            }).sort("created_at", -1).to_list(100)
            result["audits"] = [clean(row) for row in audits]
            result["completion_reviews"] = [clean(row) for row in reviews]
        else:
            result.pop("customer_id", None)
            result.pop("planetary_findings", None)
            result["source_report"] = {"public_report_id": package["source_report"]["public_report_id"]}
        return result

    @staticmethod
    def _summary(detail: dict) -> dict:
        return {
            "programme_id": detail["programme_id"], "customer_id": detail.get("customer_id"),
            "customer_name": detail.get("customer_name"), "programme": detail["programme"],
            "delivery_status": detail["delivery_status"], "completion_status": detail["completion_status"],
            "start_date": detail["start_date"], "end_date": detail["end_date"], "period_ended": detail["period_ended"],
            "adherence_score": detail["analytics"]["adherence_score"],
            "scheduled_sessions": detail["analytics"]["scheduled_sessions"],
            "completed_sessions": detail["analytics"]["completed_sessions"],
            "missed_sessions": detail["analytics"]["missed_sessions"],
            "renewal_status": (detail.get("renewal") or {}).get("status"),
        }

    async def admin_list(self, tenant_id: str, now: datetime | None = None) -> dict:
        packages = await self.db.personalised_programmes.find({
            "tenant_id": tenant_id, "status": {"$ne": "superseded"},
        }).sort("created_at", -1).limit(100).to_list(100)
        details = [await self.detail(tenant_id, row["programme_id"], admin=True, now=now) for row in packages]
        items = [self._summary(row) for row in details]
        distribution = {"0–24": 0, "25–49": 0, "50–74": 0, "75–99": 0, "100": 0}
        trends = defaultdict(lambda: {"completed": 0, "incomplete": 0})
        for row in items:
            score = row["adherence_score"]
            bucket = "100" if score == 100 else "75–99" if score >= 75 else "50–74" if score >= 50 else "25–49" if score >= 25 else "0–24"
            distribution[bucket] += 1
            month = (row["end_date"] or "not-scheduled")[:7]
            if row["completion_status"] == "completed":
                trends[month]["completed"] += 1
            elif row["completion_status"].startswith("incomplete"):
                trends[month]["incomplete"] += 1
        return {
            "summary": {
                "active_programmes": sum(row["delivery_status"] == "active" for row in items),
                "completed_programmes": sum(row["completion_status"] == "completed" for row in items),
                "incomplete_programmes": sum(row["completion_status"].startswith("incomplete") for row in items),
                "renewal_eligibility": sum(row["renewal_status"] in {"pending_admin_review", "manual_review_required", "approved_pending_consent", "approved_consented"} for row in items),
            },
            "adherence_distribution": [{"bucket": key, "count": value} for key, value in distribution.items()],
            "completion_trends": [{"month": key, **value} for key, value in sorted(trends.items())],
            "items": items,
        }

    async def customer_list(self, actor: dict, now: datetime | None = None) -> list[dict]:
        tenant_id = tenant_for(actor)
        packages = await self.db.personalised_programmes.find({
            "tenant_id": tenant_id, "customer_id": str(actor["_id"]), "status": {"$ne": "superseded"},
        }).sort("created_at", -1).limit(50).to_list(50)
        rows = []
        for package in packages:
            detail = await self.detail(tenant_id, package["programme_id"], customer_id=str(actor["_id"]), now=now)
            summary = self._summary(detail)
            summary.pop("customer_id", None)
            rows.append(summary)
        return rows

    async def link_follow_up(self, tenant_id: str, programme_id: str, payload, actor: dict,
                             *, admin: bool = False, now: datetime | None = None) -> dict:
        customer_id = None if admin else str(actor["_id"])
        package = await self._package(tenant_id, programme_id, customer_id)
        before = await self.reports.analyse(
            report_id=package["source_report"]["report_id"], scan_id=None, actor=actor, admin=admin,
        )
        after = await self.reports.analyse(report_id=payload.report_id, scan_id=None, actor=actor, admin=admin)
        if before["customer_id"] != package["customer_id"] or after["customer_id"] != package["customer_id"]:
            raise OutcomeError("The follow-up report does not belong to this programme customer.")
        if before["source_report_id"] == after["source_report_id"]:
            raise OutcomeError("The follow-up report must differ from the original source report.")
        if parse_time(after["report_created_at"]) <= parse_time(before["report_created_at"]):
            raise OutcomeError("The follow-up report must be newer than the original report.")
        existing = await self.db.programme_report_comparisons.find_one({
            "tenant_id": tenant_id, "customer_id": package["customer_id"],
            "follow_up_report_id": after["source_report_id"],
        })
        if existing:
            if existing["programme_id"] != programme_id:
                raise OutcomeError("This follow-up report is already linked to another programme.")
            result = await self.detail(tenant_id, programme_id, customer_id=customer_id, admin=admin, now=now)
            result["deduplicated"] = True
            return result
        before_by_planet = {row["planet"]: row for row in before["findings"]}
        findings = []
        for after_finding in after["findings"]:
            before_finding = before_by_planet[after_finding["planet"]]
            before_rank = CLASSIFICATION_RANK[before_finding["classification"]]
            after_rank = CLASSIFICATION_RANK[after_finding["classification"]]
            change = "improved" if after_rank > before_rank else "deteriorated" if after_rank < before_rank else "unchanged"
            findings.append({
                "planet": after_finding["planet"], "planet_name": after_finding["planet_name"],
                "before_hits": before_finding["hits"], "after_hits": after_finding["hits"],
                "before_classification": before_finding["classification"],
                "after_classification": after_finding["classification"], "change": change,
            })
        doc = {
            "comparison_id": str(uuid.uuid4()), "tenant_id": tenant_id, "programme_id": programme_id,
            "customer_id": package["customer_id"], "follow_up_report_id": after["source_report_id"],
            "before_report": {key: before[key] for key in ("source_report_id", "public_report_id", "report_created_at", "report_hash")},
            "after_report": {key: after[key] for key in ("source_report_id", "public_report_id", "report_created_at", "report_hash")},
            "before_qualifying_count": before["qualifying_count"], "after_qualifying_count": after["qualifying_count"],
            "findings": findings, "improved_count": sum(row["change"] == "improved" for row in findings),
            "unchanged_count": sum(row["change"] == "unchanged" for row in findings),
            "deteriorated_count": sum(row["change"] == "deteriorated" for row in findings),
            "classification_rules": "0=missing;1-9=weak;10+=normal", "clinical_claim": False,
            "created_at": iso(now), "created_by": str(actor.get("_id") or actor.get("id") or ""),
        }
        # Normalise public timestamp keys without changing either historical report.
        for key, analysis in (("before_report", before), ("after_report", after)):
            doc[key] = {
                "report_id": analysis["source_report_id"], "public_report_id": analysis["public_report_id"],
                "created_at": analysis["report_created_at"], "sha256": analysis["report_hash"],
            }
        try:
            await self.db.programme_report_comparisons.insert_one(doc)
        except DuplicateKeyError:
            result = await self.detail(tenant_id, programme_id, customer_id=customer_id, admin=admin, now=now)
            result["deduplicated"] = True
            return result
        await self._audit(tenant_id, programme_id, actor, "follow_up_report_linked",
                          "Authenticated newer Planetary report linked without modifying historical reports",
                          after={"comparison_id": doc["comparison_id"], "follow_up_report_id": after["source_report_id"]})
        result = await self.detail(tenant_id, programme_id, customer_id=customer_id, admin=admin, now=now)
        result["deduplicated"] = False
        return result

    async def review_completion(self, tenant_id: str, programme_id: str, payload, admin: dict,
                                now: datetime | None = None) -> dict:
        package = await self._package(tenant_id, programme_id)
        outcome = await self._refresh(package, now)
        analytics = outcome["analytics"]
        if payload.action == "confirm_completed":
            if not analytics["scheduled_sessions"] or analytics["completed_sessions"] != analytics["scheduled_sessions"]:
                raise OutcomeError("Every scheduled session needs valid listening evidence before completion can be confirmed.")
            status = "completed"
        else:
            if not outcome["period_ended"] or outcome["completion_status"] == "completed":
                raise OutcomeError("Only a period-ended programme with insufficient valid completion evidence can be confirmed incomplete.")
            status = "incomplete_reviewed"
        review = {
            "review_id": str(uuid.uuid4()), "tenant_id": tenant_id, "programme_id": programme_id,
            "action": payload.action, "completion_status": status, "reason": payload.reason.strip(),
            "admin_id": str(admin.get("_id") or admin.get("id") or ""), "admin_email": admin.get("email", ""),
            "analytics_snapshot": {key: analytics[key] for key in (
                "scheduled_sessions", "completed_sessions", "missed_sessions", "interrupted_sessions", "adherence_score"
            )}, "created_at": iso(now),
        }
        await self.db.programme_completion_reviews.insert_one(review)
        await self._audit(tenant_id, programme_id, admin, f"completion_{payload.action}", payload.reason,
                          before={"completion_status": outcome["completion_status"]}, after={"completion_status": status})
        return await self.detail(tenant_id, programme_id, admin=True, now=now)

    async def _conflicting_programme(self, tenant_id: str, customer_id: str, source_programme_id: str) -> dict | None:
        return await self.db.programme_deliveries.find_one({
            "tenant_id": tenant_id, "customer_id": customer_id, "programme_id": {"$ne": source_programme_id},
            "lifecycle_status": {"$in": ["ready_for_activation", "active", "paused"]},
        })

    async def assess_renewal(self, tenant_id: str, programme_id: str, admin: dict,
                             now: datetime | None = None) -> dict:
        package = await self._package(tenant_id, programme_id)
        outcome = await self._refresh(package, now)
        if outcome["completion_status"] not in CLOSED_STATES:
            raise OutcomeError("Renewal assessment requires a completed programme or a documented incomplete review.")
        comparisons = await self.db.programme_report_comparisons.find({
            "tenant_id": tenant_id, "programme_id": programme_id,
        }).sort("created_at", -1).limit(1).to_list(1)
        if not comparisons:
            raise OutcomeError("A newer authenticated follow-up Planetary report is required before renewal assessment.")
        comparison = comparisons[0]
        analysis = await self.reports.analyse(
            report_id=comparison["follow_up_report_id"], scan_id=None, actor=admin, admin=True,
        )
        if analysis["report_hash"] != comparison["after_report"]["sha256"]:
            raise OutcomeError("The follow-up report hash changed; administrator comparison review is required.")
        existing = await self.db.programme_renewals.find_one({
            "tenant_id": tenant_id, "source_programme_id": programme_id,
            "follow_up_report_id": comparison["follow_up_report_id"],
        })
        rules = await self.recommendations.active_rules(tenant_id)
        rule = next((row for row in rules if row["min_count"] <= analysis["qualifying_count"] <= row["max_count"]), None)
        if not rule:
            raise OutcomeError("No active eligibility rule covers the follow-up qualifying-planet count.")
        conflict = await self._conflicting_programme(tenant_id, package["customer_id"], programme_id)
        programme = None
        if rule["outcome"] == "programme":
            programme = await self.recommendations.programme(tenant_id, rule["programme_code"])
        if conflict:
            status = "blocked_conflict"
        elif rule["outcome"] == "no_recommendation":
            status = "not_eligible"
        elif rule["outcome"] == "manual_review":
            status = "manual_review_required"
        else:
            status = "pending_admin_review"
        if existing:
            if existing.get("review_status") == "pending" and existing.get("status") == "blocked_conflict" and status != "blocked_conflict":
                await self.db.programme_renewals.update_one(
                    {"tenant_id": tenant_id, "renewal_id": existing["renewal_id"]},
                    {"$set": {"status": status, "rule": rule, "programme": programme,
                              "qualifying_count": analysis["qualifying_count"],
                              "conflicting_programme_id": None, "updated_at": iso(now)}},
                )
                await self._audit(tenant_id, programme_id, admin, "renewal_reassessed",
                                  "Previous programme conflict was resolved; eligibility was recalculated without activation",
                                  before={"status": "blocked_conflict"}, after={"status": status})
                result = await self.detail(tenant_id, programme_id, admin=True, now=now)
                result.update({"deduplicated": False, "reassessed": True})
                return result
            result = await self.detail(tenant_id, programme_id, admin=True, now=now)
            result["deduplicated"] = True
            return result
        doc = {
            "renewal_id": str(uuid.uuid4()), "tenant_id": tenant_id, "customer_id": package["customer_id"],
            "source_programme_id": programme_id, "follow_up_report_id": comparison["follow_up_report_id"],
            "follow_up_report_hash": analysis["report_hash"], "qualifying_count": analysis["qualifying_count"],
            "rule": rule, "programme": programme, "status": status, "review_status": "pending",
            "conflicting_programme_id": conflict["programme_id"] if conflict else None,
            "reviewed_at": None, "customer_consent_at": None, "created_at": iso(now), "updated_at": iso(now),
        }
        await self.db.programme_renewals.insert_one(doc)
        await self._audit(tenant_id, programme_id, admin, "renewal_assessed",
                          "Existing eligibility rules applied to the authenticated follow-up report; no programme activated",
                          after={"status": status, "rule_key": rule["rule_key"], "programme_code": (programme or {}).get("code")})
        result = await self.detail(tenant_id, programme_id, admin=True, now=now)
        result["deduplicated"] = False
        return result

    async def review_renewal(self, tenant_id: str, programme_id: str, payload, admin: dict,
                             now: datetime | None = None) -> dict:
        package = await self._package(tenant_id, programme_id)
        renewals = await self.db.programme_renewals.find({
            "tenant_id": tenant_id, "source_programme_id": programme_id,
        }).sort("created_at", -1).limit(1).to_list(1)
        if not renewals:
            raise OutcomeError("Assess renewal eligibility before administrator review.")
        renewal = renewals[0]
        if renewal.get("review_status") != "pending":
            raise OutcomeError("This renewal assessment has already been reviewed.")
        before = {"status": renewal["status"], "review_status": renewal["review_status"]}
        updates = {"updated_at": iso(now), "review_reason": payload.reason.strip(),
                   "reviewed_by": str(admin.get("_id") or admin.get("id") or ""), "reviewed_at": iso(now)}
        if payload.action == "reject":
            updates.update({"status": "rejected", "review_status": "rejected"})
        else:
            if renewal["status"] in {"not_eligible", "blocked_conflict"}:
                raise OutcomeError("A not-eligible or conflicting renewal cannot be approved.")
            if await self._conflicting_programme(tenant_id, package["customer_id"], programme_id):
                raise OutcomeError("Resolve the conflicting active programme before renewal approval.")
            code = payload.programme_code or (renewal.get("programme") or {}).get("code")
            if not code:
                raise OutcomeError("Manual renewal approval requires an explicit programme selection.")
            if renewal["rule"]["outcome"] == "programme" and code != renewal["rule"]["programme_code"]:
                raise OutcomeError("A rule-based renewal cannot be silently switched to another programme.")
            programme = await self.recommendations.programme(tenant_id, code)
            updates.update({"status": "approved_pending_consent", "review_status": "approved", "programme": programme})
        await self.db.programme_renewals.update_one(
            {"tenant_id": tenant_id, "renewal_id": renewal["renewal_id"]}, {"$set": updates},
        )
        await self._audit(tenant_id, programme_id, admin, f"renewal_{payload.action}d", payload.reason,
                          before=before, after={"status": updates["status"], "review_status": updates["review_status"],
                                                "programme_code": (updates.get("programme") or {}).get("code")})
        return await self.detail(tenant_id, programme_id, admin=True, now=now)

    async def customer_consent(self, actor: dict, programme_id: str, payload, now: datetime | None = None) -> dict:
        tenant_id = tenant_for(actor)
        customer_id = str(actor["_id"])
        await self._package(tenant_id, programme_id, customer_id)
        renewals = await self.db.programme_renewals.find({
            "tenant_id": tenant_id, "source_programme_id": programme_id, "customer_id": customer_id,
        }).sort("created_at", -1).limit(1).to_list(1)
        if not renewals or renewals[0].get("status") != "approved_pending_consent":
            raise OutcomeError("No administrator-approved renewal is awaiting customer consent.")
        renewal = renewals[0]
        status = "approved_consented" if payload.decision == "accept" else "consent_declined"
        await self.db.programme_renewals.update_one(
            {"tenant_id": tenant_id, "renewal_id": renewal["renewal_id"]},
            {"$set": {"status": status, "customer_consent_at": iso(now), "updated_at": iso(now)}},
        )
        consent_action = "accepted" if payload.decision == "accept" else "declined"
        await self._audit(tenant_id, programme_id, actor, f"renewal_consent_{consent_action}",
                          "Explicit customer decision; no programme prescribed, activated, or charged",
                          before={"status": renewal["status"]}, after={"status": status})
        return await self.detail(tenant_id, programme_id, customer_id=customer_id, now=now)

    async def _audit(self, tenant_id: str, programme_id: str, actor: dict, action: str,
                     reason: str, before: dict | None = None, after: dict | None = None) -> None:
        await self.db.programme_outcome_audit_logs.insert_one({
            "audit_id": str(uuid.uuid4()), "tenant_id": tenant_id, "programme_id": programme_id,
            "actor_id": str(actor.get("_id") or actor.get("id") or ""), "actor_email": actor.get("email", ""),
            "action": action, "reason": reason.strip(), "before": before or {}, "after": after or {},
            "created_at": iso(),
        })
