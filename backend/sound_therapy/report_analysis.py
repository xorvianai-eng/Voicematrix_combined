"""Authenticated Planetary report validation and raw JVSCAN finding extraction."""

import hashlib
import json

from bson import ObjectId

from astro import _planet_hits
from .constants import PLANETS


class ReportAnalysisError(ValueError):
    pass


class ReportNotFound(ReportAnalysisError):
    pass


def object_id(value: str) -> ObjectId:
    try:
        return ObjectId(value)
    except Exception as exc:
        raise ReportNotFound("Planetary report or source scan not found.") from exc


def classify_hits(hits: int) -> str:
    """The approved Phase 3 facade over the existing JVSCAN hit rules."""
    if hits < 0:
        raise ReportAnalysisError("Negative hit counts are invalid.")
    if hits == 0:
        return "missing"
    if hits <= 9:
        return "weak"
    return "normal"


class ReportAnalysisService:
    def __init__(self, db):
        self.db = db

    async def analyse(self, *, report_id: str | None, scan_id: str | None,
                      actor: dict, admin: bool = False) -> dict:
        query = {"type": "planetary"}
        if report_id:
            query["_id"] = object_id(report_id)
        elif scan_id:
            query["scan_id"] = scan_id
        else:
            # Latest completed owned Planetary report; never a static sample.
            pass
        if not admin:
            query["user_id"] = str(actor["_id"])
        report_doc = await self.db.astro_reports.find(query).sort("created_at", -1).limit(1).to_list(1)
        if not report_doc:
            raise ReportNotFound("No authenticated completed Planetary report was found for this customer.")
        report_doc = report_doc[0]
        customer_id = report_doc.get("user_id")
        if not customer_id:
            raise ReportAnalysisError("Public/unclaimed reports cannot enter programme recommendation.")
        customer = await self.db.users.find_one({"_id": object_id(customer_id)})
        if not customer:
            raise ReportAnalysisError("The report customer no longer exists.")
        tenant_id = str(customer.get("tenant_id") or "default")
        actor_tenant = str(actor.get("tenant_id") or "default")
        if tenant_id != actor_tenant:
            raise ReportNotFound("Planetary report not found in this tenant.")
        if not admin and customer_id != str(actor["_id"]):
            raise ReportNotFound("Planetary report not found.")

        scan_id_value = report_doc.get("scan_id")
        if not scan_id_value:
            raise ReportAnalysisError("The Planetary report has no source scan.")
        scan = await self.db.scans.find_one({"_id": object_id(scan_id_value), "user_id": customer_id})
        if not scan:
            raise ReportAnalysisError("The owned source scan is missing or invalid.")
        report = report_doc.get("report")
        if not isinstance(report, dict):
            raise ReportAnalysisError("The Planetary report payload is missing.")
        cover = report.get("cover")
        detailed = report.get("detailed_planets")
        if not isinstance(cover, dict) or not cover.get("report_id"):
            raise ReportAnalysisError("The Planetary report lacks a valid report ID.")
        if not isinstance(detailed, list) or len(detailed) != 9:
            raise ReportAnalysisError("The Planetary report is incomplete: nine detailed planets are required.")
        detailed_names = {str(item.get("planet", "")).lower() for item in detailed if isinstance(item, dict)}
        if detailed_names != set(PLANETS):
            raise ReportAnalysisError("The Planetary report's planetary findings are incomplete.")
        grid = scan.get("grid")
        if not isinstance(grid, dict) or not isinstance(grid.get("5"), list) or len(grid["5"]) != 12:
            raise ReportAnalysisError("The source scan's twelve-note classification grid is incomplete.")
        note_names = set()
        for cell in grid["5"]:
            if not isinstance(cell, dict) or not cell.get("note") or not isinstance(cell.get("hits"), int):
                raise ReportAnalysisError("The source scan contains invalid hit-count cells.")
            note_names.add(cell["note"])
        if len(note_names) != 12:
            raise ReportAnalysisError("The source scan's note grid is incomplete.")

        # Raw source hits only. Normalized report scores/statuses are intentionally ignored.
        raw_hits = _planet_hits(grid)
        findings = []
        for planet in PLANETS:
            hits = raw_hits[planet]
            classification = classify_hits(hits)
            findings.append({
                "planet": planet, "planet_name": planet.title(), "hits": hits,
                "classification": classification,
                "qualifying": classification in {"missing", "weak"},
            })
        report_json = json.dumps(report, sort_keys=True, default=str, separators=(",", ":"))
        return {
            "tenant_id": tenant_id, "customer_id": customer_id,
            "customer_name": customer.get("name") or customer.get("email") or "Customer",
            "source_report_id": str(report_doc["_id"]),
            "public_report_id": cover["report_id"], "source_scan_id": scan_id_value,
            "report_created_at": report_doc.get("created_at") or cover.get("scan_date"),
            "report_hash": hashlib.sha256(report_json.encode()).hexdigest(),
            "report_validity": "valid", "completion_status": "complete",
            "validation_checks": [
                "authenticated ownership", "tenant match", "source scan ownership",
                "report identifier", "nine detailed planets", "twelve-note source grid",
                "raw hit-count classification",
            ],
            "findings": findings,
            "qualifying_count": sum(1 for item in findings if item["qualifying"]),
        }
