import io
import os
import hashlib
import tempfile
from datetime import datetime, timezone

from bson import ObjectId
from fastapi import APIRouter, Depends, HTTPException, UploadFile, File
from fastapi.responses import StreamingResponse
from pydantic import BaseModel
from dotenv import load_dotenv

from db import db, fs_bucket
from auth import get_current_user, require_verified
from voice_analysis import analyze, UnusableRecording
from report_tables import REPORT_META, report_to_text
from v3_adapter import build_v3_report
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import mm
from reportlab.lib import colors
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer

load_dotenv()
router = APIRouter(tags=["scan"])


def _oid(v: str) -> ObjectId:
    try:
        return ObjectId(v)
    except Exception:
        raise HTTPException(status_code=404, detail="Not found")


async def _require_consent(user: dict):
    if not user.get("consent_accepted"):
        raise HTTPException(status_code=403, detail="Please accept the consent agreement first.")


async def _generate_and_store_report(user_id: str, scan: dict, report_type: str, client_info: dict = None) -> dict:
    report = build_v3_report(report_type, scan.get("grid", {}), scan.get("voice_profile"), client_info)
    doc = {
        "user_id": user_id,
        "scan_id": str(scan["_id"]),
        "type": report_type,
        "title": report["title"],
        "octave": report["octave"],
        "balance_score": report["balance_score"],
        "summary": report["summary"],
        "findings": report["findings"],
        "priority_areas": report["priority_areas"],
        "disclaimer": report["disclaimer"],
        "v3": report.get("v3"),
        "created_at": datetime.now(timezone.utc).isoformat(),
        "audio_id": None,
    }
    result = await db.reports.insert_one(doc)
    doc["id"] = str(result.inserted_id)
    doc.pop("_id", None)
    return doc


@router.post("/scan")
async def create_scan(file: UploadFile = File(...), user: dict = Depends(require_verified)):
    await _require_consent(user)
    data = await file.read()
    if not data:
        raise HTTPException(status_code=400, detail="Empty audio file.")
    suffix = os.path.splitext(file.filename or "audio.webm")[1] or ".webm"
    with tempfile.NamedTemporaryFile(suffix=suffix, delete=False) as tmp:
        tmp.write(data)
        tmp_path = tmp.name
    try:
        result = analyze(tmp_path)
    except UnusableRecording as e:
        raise HTTPException(status_code=422, detail=str(e))
    except Exception:
        raise HTTPException(status_code=422, detail=(
            "Recording unusable — we could not process this audio. Please re-record and try again."))
    finally:
        try:
            os.unlink(tmp_path)
        except OSError:
            pass

    scan_doc = {
        "user_id": str(user["_id"]),
        "voice_profile": result.get("voice_profile"),
        "duration": result["duration"],
        "voiced_ratio": result["voiced_ratio"],
        "grid": result["grid"],
        "summary": result["summary"],
        "created_at": datetime.now(timezone.utc).isoformat(),
    }
    inserted = await db.scans.insert_one(scan_doc)
    scan_doc["_id"] = inserted.inserted_id

    physical = await _generate_and_store_report(str(user["_id"]), scan_doc, "physical", {"gender": user.get("gender") or ""})
    return {
        "scan_id": str(inserted.inserted_id),
        "duration": result["duration"],
        "grid": result["grid"],
        "summary": result["summary"],
        "physical_report": physical,
    }


@router.get("/scans")
async def list_scans(user: dict = Depends(get_current_user)):
    cursor = db.scans.find({"user_id": str(user["_id"])}).sort("created_at", -1)
    out = []
    async for s in cursor:
        out.append({
            "id": str(s["_id"]), "duration": s.get("duration"),
            "summary": s.get("summary"), "created_at": s.get("created_at"),
        })
    return out


@router.get("/scans/{scan_id}")
async def get_scan(scan_id: str, user: dict = Depends(get_current_user)):
    scan = await db.scans.find_one({"_id": _oid(scan_id), "user_id": str(user["_id"])})
    if not scan:
        raise HTTPException(status_code=404, detail="Scan not found")
    reports = []
    async for r in db.reports.find({"scan_id": scan_id, "user_id": str(user["_id"])}):
        reports.append({"id": str(r["_id"]), "type": r["type"], "title": r["title"],
                        "balance_score": r.get("balance_score")})
    return {
        "id": str(scan["_id"]), "duration": scan.get("duration"),
        "grid": scan.get("grid"), "summary": scan.get("summary"),
        "created_at": scan.get("created_at"), "reports": reports,
    }


class GenerateReportInput(BaseModel):
    scan_id: str
    type: str


@router.post("/reports/generate")
async def generate_report(payload: GenerateReportInput, user: dict = Depends(require_verified)):
    scan_id = payload.scan_id
    report_type = payload.type
    if report_type not in REPORT_META:
        raise HTTPException(status_code=400, detail="Unknown report type.")
    scan = await db.scans.find_one({"_id": _oid(scan_id), "user_id": str(user["_id"])})
    if not scan:
        raise HTTPException(status_code=404, detail="Scan not found")

    if False and not REPORT_META[report_type]["free"]:
        membership = await db.memberships.find_one({
            "user_id": str(user["_id"]), "status": "active"})
        if not membership:
            raise HTTPException(
                status_code=402,
                detail="This report is part of a paid membership. Upgrade to unlock it.")

    existing = await db.reports.find_one({"scan_id": scan_id, "type": report_type,
                                          "user_id": str(user["_id"])})
    if existing:
        existing["id"] = str(existing.pop("_id"))
        return existing
    return await _generate_and_store_report(str(user["_id"]), scan, report_type, {"gender": user.get("gender") or ""})


@router.get("/reports/{report_id}")
async def get_report(report_id: str, user: dict = Depends(get_current_user)):
    report = await db.reports.find_one({"_id": _oid(report_id), "user_id": str(user["_id"])})
    if not report:
        raise HTTPException(status_code=404, detail="Report not found")
    report["id"] = str(report.pop("_id"))
    report["has_audio"] = report.get("audio_id") is not None
    report.pop("audio_id", None)
    return report


@router.get("/reports/{report_id}/audio")
async def report_audio(report_id: str, user: dict = Depends(get_current_user)):
    report = await db.reports.find_one({"_id": _oid(report_id), "user_id": str(user["_id"])})
    if not report:
        raise HTTPException(status_code=404, detail="Report not found")

    if report.get("audio_id"):
        stream = await fs_bucket.open_download_stream(ObjectId(report["audio_id"]))
        data = await stream.read()
        return StreamingResponse(io.BytesIO(data), media_type="audio/mpeg")

    text = report_to_text({
        "title": report["title"], "summary": report["summary"],
        "balance_score": report["balance_score"], "findings": report["findings"],
        "disclaimer": report["disclaimer"],
    })
    audio = await _synthesize(text)
    audio_id = await fs_bucket.upload_from_stream(f"report-{report_id}.mp3", io.BytesIO(audio))
    await db.reports.update_one({"_id": report["_id"]}, {"$set": {"audio_id": str(audio_id)}})
    return StreamingResponse(io.BytesIO(audio), media_type="audio/mpeg")


async def _synthesize(text: str) -> bytes:
    from emergentintegrations.llm.openai import OpenAITextToSpeech
    import re
    try:
        import emoji
        text = emoji.replace_emoji(text, replace="")
    except Exception:
        pass
    text = re.sub(r"https?://\S+", "", text)
    text = re.sub(r"[*_#>~|`]", "", text)
    text = re.sub(r"\s+", " ", text).strip()

    tts = OpenAITextToSpeech(api_key=os.environ["EMERGENT_LLM_KEY"])
    chunks = []
    while text:
        chunks.append(text[:3800])
        text = text[3800:]
    out = b""
    for chunk in chunks:
        out += await tts.generate_speech(text=chunk, model="tts-1", voice="nova")
    return out


@router.get("/reports/{report_id}/pdf")
async def report_pdf(report_id: str, user: dict = Depends(get_current_user)):
    report = await db.reports.find_one({"_id": _oid(report_id), "user_id": str(user["_id"])})
    if not report:
        raise HTTPException(status_code=404, detail="Report not found")

    buf = io.BytesIO()
    doc = SimpleDocTemplate(buf, pagesize=A4, topMargin=24 * mm, bottomMargin=20 * mm)
    styles = getSampleStyleSheet()
    styles.add(ParagraphStyle("Brand", parent=styles["Normal"], fontSize=10,
                              textColor=colors.HexColor("#8A7320"), spaceAfter=2))
    styles.add(ParagraphStyle("H", parent=styles["Title"], fontSize=22,
                              textColor=colors.HexColor("#1E2620"), spaceAfter=10))
    styles.add(ParagraphStyle("Body2", parent=styles["Normal"], fontSize=11, leading=17))
    styles.add(ParagraphStyle("Finding", parent=styles["Normal"], fontSize=10.5,
                              leading=16, spaceAfter=6))
    styles.add(ParagraphStyle("Disc", parent=styles["Italic"], fontSize=9,
                              leading=13, textColor=colors.HexColor("#6E7B72")))

    flow = [Paragraph("VoiceMatrix AI", styles["Brand"]),
            Paragraph(report["title"], styles["H"]),
            Paragraph(f"Balance score: {report['balance_score']} / 100", styles["Body2"]),
            Spacer(1, 6),
            Paragraph(report["summary"], styles["Body2"]),
            Spacer(1, 12)]
    try:
        from astro_charts import gauge, spectrum
        _val = {"strong": 100, "normal": 72, "weak": 35, "missing": 0, "high": 100, "low": 50, "hyperactive": 80, "not_reached": 0, "supported": 100, "monitor": 50}
        g = gauge(report["balance_score"]); g.hAlign = "CENTER"
        flow.append(g); flow.append(Spacer(1, 6))
        labels = [f.get("area", f.get("note", "")) for f in report["findings"]]
        scores = [_val.get(f.get("status"), 0) for f in report["findings"]]
        flow.append(spectrum(labels, scores, "#22D3EE")); flow.append(Spacer(1, 12))
    except Exception:
        pass
    flow += [Paragraph("Detailed findings", styles["Body2"]), Spacer(1, 4)]
    for f in report["findings"]:
        flow.append(Paragraph(f"• {f['text']}", styles["Finding"]))
    flow += [Spacer(1, 16), Paragraph(report["disclaimer"], styles["Disc"])]
    doc.build(flow)
    buf.seek(0)
    return StreamingResponse(buf, media_type="application/pdf", headers={
        "Content-Disposition": f'attachment; filename="jvscan-{report["type"]}-report.pdf"'})
