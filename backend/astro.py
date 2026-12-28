import io
from datetime import datetime, timezone

from bson import ObjectId
from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import StreamingResponse
from pydantic import BaseModel

from db import db
from auth import require_verified, get_current_user
from report_generator.money_nakshatra import money_nakshatra
from report_generator.career_nakshatra import career_nakshatra
from report_generator.relationship_nakshatra import relationship_nakshatra
from report_generator.full_planet import full_planet
from report_generator.full_nakshatra import full_nakshatra
from astro_pdf import build_report_pdf
import sys
from pathlib import Path
_RG_DIR = str(Path(__file__).resolve().parent / "report_generator")
if _RG_DIR not in sys.path:
    sys.path.insert(0, _RG_DIR)
import tempfile
from report_generator.render_career_reportlab import render as render_career_pdf
from report_generator.render_career_charts import make_career_charts
from report_generator.render_money_charts import make_money_charts
from report_generator.render_money_reportlab import render as render_money_pdf
from report_generator.render_planetary_charts import make_planetary_charts
from report_generator.render_planetary_reportlab import render as render_planetary_pdf
from report_generator.render_nakshatra_charts import make_nakshatra_charts
from report_generator.render_nakshatra_reportlab import render as render_nakshatra_pdf


from report_generator.render_premium_charts import make_premium_charts
from report_generator.render_premium_reportlab import render as render_premium_pdf

router = APIRouter(tags=["astro"])

# display octave 5 note position for each planet -> used to derive planet hit counts
PLANET_NOTE = {
    "sun": "C", "moon": "G#", "mars": "D", "mercury": "G", "jupiter": "F",
    "venus": "A", "saturn": "D#", "rahu": "C#", "ketu": "C#",
}

REPORT_TYPES = ("planetary", "money", "career", "relationship", "nakshatra")


class GenBody(BaseModel):
    scan_id: str


def _oid(v: str) -> ObjectId:
    try:
        return ObjectId(v)
    except Exception:
        raise HTTPException(status_code=404, detail="Not found")


def _octave4_hits(grid: dict) -> dict:
    return {c["note"]: c.get("hits", 0) for c in grid.get("4", [])}


def _planet_hits(grid: dict) -> dict:
    note_hits = {c["note"]: c.get("hits", 0) for c in grid.get("5", [])}
    return {planet: note_hits.get(note, 0) for planet, note in PLANET_NOTE.items()}


def _client_info(user: dict, scan: dict) -> dict:
    created = scan.get("created_at") or datetime.now(timezone.utc).isoformat()
    return {
        "client_name": user.get("name") or user.get("email", "Client"),
        "age_gender": "—",
        "email": user.get("email", ""),
        "scan_date": str(created)[:16].replace("T", " "),
        "report_id": f"VM{str(scan['_id'])[-8:].upper()}",
    }


def _build(report_type: str, grid: dict, client_info: dict) -> dict:
    if report_type == "planetary":
        return full_planet(_planet_hits(grid), client_info)
    o4 = _octave4_hits(grid)
    if report_type == "money":
        return money_nakshatra(o4, client_info)
    if report_type == "career":
        return career_nakshatra(o4, client_info)
    if report_type == "relationship":
        return relationship_nakshatra(o4, client_info)
    if report_type == "nakshatra":
        return full_nakshatra(o4, client_info)
    raise HTTPException(status_code=400, detail="Unknown report type")


async def _get_scan(scan_id: str, user: dict) -> dict:
    scan = await db.scans.find_one({"_id": _oid(scan_id), "user_id": str(user["_id"])})
    if not scan:
        raise HTTPException(status_code=404, detail="Scan not found")
    return scan


@router.post("/astro/generate")
async def generate_astro(body: GenBody, user: dict = Depends(require_verified)):
    """Generate all four astro reports from a single scan."""
    scan = await _get_scan(body.scan_id, user)
    grid = scan.get("grid", {})
    client_info = _client_info(user, scan)
    out = {"scan_id": body.scan_id, "grid": grid}
    for rt in REPORT_TYPES:
        report = _build(rt, grid, client_info)
        doc = {
            "user_id": str(user["_id"]), "scan_id": body.scan_id, "type": rt,
            "report": report, "client_info": client_info,
            "created_at": datetime.now(timezone.utc).isoformat(),
        }
        await db.astro_reports.update_one(
            {"scan_id": body.scan_id, "user_id": str(user["_id"]), "type": rt},
            {"$set": doc}, upsert=True)
        out[rt] = report
    return out


@router.get("/astro/report/{scan_id}")
async def get_astro(scan_id: str, user: dict = Depends(get_current_user)):
    docs = await db.astro_reports.find(
        {"scan_id": scan_id, "user_id": str(user["_id"])}).to_list(length=10)
    if not docs:
        raise HTTPException(status_code=404, detail="Astro reports not found")
    scan = await db.scans.find_one({"_id": _oid(scan_id), "user_id": str(user["_id"])})
    out = {"scan_id": scan_id, "grid": (scan or {}).get("grid", {})}
    for d in docs:
        out[d["type"]] = d["report"]
    return out


@router.get("/astro/report/{scan_id}/{report_type}/pdf")
async def astro_pdf(scan_id: str, report_type: str, user: dict = Depends(get_current_user)):
    if report_type not in REPORT_TYPES:
        raise HTTPException(status_code=404, detail="Unknown report type")
    doc = await db.astro_reports.find_one(
        {"scan_id": scan_id, "user_id": str(user["_id"]), "type": report_type})
    if not doc:
        raise HTTPException(status_code=404, detail="Astro report not found")

    buf = io.BytesIO()

    if report_type == "career":
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            report = dict(doc["report"])
            report.setdefault("cover_page", {})
            ci = doc.get("client_info", {}) or {}
            report["cover_page"].setdefault("client_name", ci.get("client_name", "Client"))
            report["cover_page"].setdefault("scan_date", ci.get("scan_date", ""))
            report["cover_page"].setdefault("report_id", ci.get("report_id", str(scan_id)[-8:].upper()))
            report["cover_page"].setdefault("title", "CAREER NAKSHATRA FREQUENCY ANALYSIS")
            report["cover_page"].setdefault("subtitle", "Your Professional Destiny Blueprint")
            charts = make_career_charts(report, tmp_path)
            out = tmp_path / "career.pdf"
            render_career_pdf(report, charts, out)
            buf.write(out.read_bytes())
    elif report_type == "money":
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            report = dict(doc["report"])
            if not report.get("cover") and not report.get("cover_page"):
                ci = doc.get("client_info", {}) or {}
                report["cover"] = {
                    "client_name": ci.get("client_name", "Client"),
                    "age_gender": ci.get("age_gender", "—"),
                    "scan_date": ci.get("scan_date", ""),
                    "report_id": ci.get("report_id", str(scan_id)[-8:].upper()),
                }
            charts = make_money_charts(report, tmp_path)
            out = tmp_path / "money.pdf"
            render_money_pdf(report, charts, out)
            buf.write(out.read_bytes())
    elif report_type == "planetary":
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            report = dict(doc["report"])
            if not report.get("cover") and not report.get("cover_page"):
                ci = doc.get("client_info", {}) or {}
                report["cover"] = {
                    "client_name": ci.get("client_name", "Client"),
                    "age_gender": ci.get("age_gender", "—"),
                    "scan_date": ci.get("scan_date", ""),
                    "report_id": ci.get("report_id", str(scan_id)[-8:].upper()),
                }
            charts = make_planetary_charts(report, tmp_path)
            out = tmp_path / "planetary.pdf"
            render_planetary_pdf(report, charts, out)
            buf.write(out.read_bytes())
    elif report_type == "nakshatra":
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            report = dict(doc["report"])
            if not report.get("cover") and not report.get("cover_page"):
                ci = doc.get("client_info", {}) or {}
                report["cover"] = {
                    "client_name": ci.get("client_name", "Client"),
                    "age_gender": ci.get("age_gender", "—"),
                    "scan_date": ci.get("scan_date", ""),
                    "report_id": ci.get("report_id", str(scan_id)[-8:].upper()),
                }
            charts = make_nakshatra_charts(report, tmp_path)
            out = tmp_path / "nakshatra.pdf"
            render_nakshatra_pdf(report, charts, out)
            buf.write(out.read_bytes())
    else:
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            report = dict(doc["report"])
            if "cover" not in report:
                ci = doc.get("client_info", {}) or {}
                report["cover"] = {
                    "client_name": ci.get("client_name", "Client"),
                    "age_gender": ci.get("age_gender", "—"),
                    "scan_date": ci.get("scan_date", ""),
                    "report_id": ci.get("report_id", str(scan_id)[-8:].upper()),
                }
            charts = make_premium_charts(report, report_type, tmp_path)
            out = tmp_path / f"{report_type}.pdf"
            render_premium_pdf(report, report_type, charts, out)
            buf.write(out.read_bytes())

    buf.seek(0)
    return StreamingResponse(buf, media_type="application/pdf", headers={
        "Content-Disposition": f'attachment; filename="voicematrix-{report_type}-report.pdf"'})
