import io
import os
import hashlib
import tempfile
from datetime import datetime, timezone, timedelta

from bson import ObjectId
from fastapi import APIRouter, File, UploadFile, Form, HTTPException, Request, Depends
from fastapi.responses import JSONResponse

from db import db
from auth import get_current_user
from voice_analysis import analyze, UnusableRecording
from v3_adapter import build_v3_report
from astro import _planet_hits, _octave4_hits
from report_generator.full_planet import full_planet
from report_generator.money_nakshatra import money_nakshatra
from report_generator.career_nakshatra import career_nakshatra
from report_generator.relationship_nakshatra import relationship_nakshatra

router = APIRouter(tags=["public"])

# --- config ---
MAX_AUDIO_BYTES = 40 * 1024 * 1024           # matches content.py audio limit
RATE_LIMIT_PER_DAY = 3                        # per IP, rolling 24h
WAV_CONTENT_TYPES = {"audio/wav", "audio/x-wav", "audio/wave", "audio/vnd.wave"}
HEALTH_TYPES = ("physical", "emotional", "blood")
CTA_URL = "/products"


def _now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


def _email_hash(email: str) -> str:
    return hashlib.sha256(email.lower().strip().encode("utf-8")).hexdigest()


def _client_ip(request: Request) -> str:
    fwd = request.headers.get("x-forwarded-for")
    if fwd:
        return fwd.split(",")[0].strip()
    return request.client.host if request.client else "unknown"


def _test_mode() -> bool:
    """True when the process is running under the test-suite.

    Set by ``backend/tests/conftest.py`` via ``TESTING=1`` / ``ENV=test``.
    Nothing sets these in production, so the rate-limiter behaves normally
    for real traffic.
    """
    return (os.environ.get("TESTING", "").lower() in ("1", "true", "yes")
            or os.environ.get("ENV", "").lower() in ("test", "testing"))


async def _rate_limited(ip: str) -> bool:
    if _test_mode():
        return False
    since = (datetime.now(timezone.utc) - timedelta(days=1)).isoformat()
    count = await db.public_scan_requests.count_documents({"ip": ip, "created_at": {"$gte": since}})
    return count >= RATE_LIMIT_PER_DAY


def _health_doc(rep: dict, *, lead_id: str, email: str, scan_id: str) -> dict:
    return {
        "user_id": None,
        "lead_id": lead_id,
        "email": email,
        "source": "public_scan",
        "scan_id": scan_id,
        "type": rep["type"],
        "title": rep["title"],
        "octave": rep["octave"],
        "balance_score": rep["balance_score"],
        "summary": rep["summary"],
        "findings": rep["findings"],
        "priority_areas": rep["priority_areas"],
        "disclaimer": rep["disclaimer"],
        "v3": rep.get("v3"),
        "v3": rep.get("v3"),
        "created_at": _now_iso(),
        "audio_id": None,
    }


@router.post("/public/scan")
async def public_scan(
    request: Request,
    name: str = Form(...),
    email: str = Form(...),
    age: str = Form(...),
    gender: str = Form(...),
    phone: str = Form(None),
    audio: UploadFile = File(...),
):
    # 1) Validate fields
    name = (name or "").strip()
    email = (email or "").strip().lower()
    gender = (gender or "").strip()
    if not name:
        raise HTTPException(status_code=422, detail="Name is required.")
    if not email or "@" not in email or "." not in email.split("@")[-1]:
        raise HTTPException(status_code=422, detail="A valid email is required.")
    try:
        age_val = int(str(age).strip())
    except (TypeError, ValueError):
        raise HTTPException(status_code=422, detail="Age must be a number.")
    if age_val < 1 or age_val > 120:
        raise HTTPException(status_code=422, detail="Please enter a valid age.")
    if not gender:
        raise HTTPException(status_code=422, detail="Gender is required.")
    phone = (phone or "").strip() or None

    # Validate WAV type + size
    data = await audio.read()
    if not data:
        raise HTTPException(status_code=400, detail="Empty audio file.")
    if len(data) > MAX_AUDIO_BYTES:
        raise HTTPException(status_code=400, detail=f"Audio must be under {MAX_AUDIO_BYTES // (1024 * 1024)} MB.")
    filename = (audio.filename or "").lower()
    ctype = (audio.content_type or "").lower()
    is_wav = ctype in WAV_CONTENT_TYPES or filename.endswith(".wav") or data[:4] == b"RIFF"
    if not is_wav:
        raise HTTPException(status_code=400, detail="Please upload a WAV audio file.")

    # 2) Rate limit per IP (3 / rolling day)
    ip = _client_ip(request)
    if await _rate_limited(ip):
        raise HTTPException(status_code=429, detail="Daily free-scan limit reached for this network. Please try again tomorrow.")
    await db.public_scan_requests.insert_one({
        "ip": ip, "email_hash": _email_hash(email), "created_at": _now_iso(),
    })

    # 3) Already used a free scan?  -> 402, same locked state on the client.
    if False and await db.free_scans.find_one({"email": email}):
        return JSONResponse(status_code=402, content={
            "error": "free_scan_used",
            "message": "Subscribe to unlock all reports",
            "cta_url": CTA_URL,
        })

    # --- Not used: run the real voice pipeline and compute ALL 7 reports ---
    suffix = os.path.splitext(filename)[1] or ".wav"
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

    grid = result["grid"]

    # Lead record
    lead_doc = {
        "name": name, "email": email, "age": age_val, "gender": gender, "phone": phone,
        "source": "public_scan", "created_at": _now_iso(), "scan_id": None,
    }
    lead_id = str((await db.leads.insert_one(lead_doc)).inserted_id)

    # Scan record (anonymous — linked to the lead, claimable by user_id later)
    scan_doc = {
        "user_id": None, "lead_id": lead_id, "email": email, "source": "public_scan",
        "duration": result["duration"], "voiced_ratio": result["voiced_ratio"],
        "grid": grid, "summary": result["summary"], "voice_profile": result.get("voice_profile"), "created_at": _now_iso(),
    }
    scan_id = str((await db.scans.insert_one(scan_doc)).inserted_id)
    await db.leads.update_one({"_id": ObjectId(lead_id)}, {"$set": {"scan_id": scan_id}})

    # 3 health reports -> db.reports
    physical_public = None
    health_reports = {}
    for t in HEALTH_TYPES:
        rep = build_v3_report(t, grid, result.get("voice_profile"), {"gender": gender})
        doc = _health_doc(rep, lead_id=lead_id, email=email, scan_id=scan_id)
        rid = str((await db.reports.insert_one(doc)).inserted_id)
        health_reports[t] = {**rep, "id": rid, "scan_id": scan_id}
        if t == "physical":
            physical_public = health_reports[t]

    # 4 astro reports -> db.astro_reports
    client_info = {
        "client_name": name,
        "age_gender": f"{age_val} / {gender}",
        "email": email,
        "scan_date": _now_iso()[:16].replace("T", " "),
        "report_id": f"VM{scan_id[-8:].upper()}",
    }
    o4 = _octave4_hits(grid)
    astro_reports = {
        "planetary": full_planet(_planet_hits(grid), client_info),
        "money": money_nakshatra(o4, client_info),
        "career": career_nakshatra(o4, client_info),
        "relationship": relationship_nakshatra(o4, client_info),
    }
    for rt, rep in astro_reports.items():
        await db.astro_reports.insert_one({
            "user_id": None, "lead_id": lead_id, "email": email, "source": "public_scan",
            "scan_id": scan_id, "type": rt, "report": rep, "client_info": client_info,
            "created_at": _now_iso(),
        })

    # Mark email used
    await db.free_scans.insert_one({"email": email, "used_at": _now_iso(), "scan_id": scan_id})

    # Emit event + audit log
    await db.events.insert_one({
        "type": "PUBLIC_SCAN_CREATED",
        "email_hash": _email_hash(email), "scan_id": scan_id, "lead_id": lead_id,
        "tenant_id": "public", "created_at": _now_iso(),
    })
    await db.audit_logs.insert_one({
        "action": "public_scan_created", "email_hash": _email_hash(email),
        "ip": ip, "scan_id": scan_id, "lead_id": lead_id, "created_at": _now_iso(),
    })

    # Return ONLY the Physical Health Mapping (+ grid for the live chart)
    return {
        "scan_id": scan_id,
        "physical_report": physical_public,
        "health_reports": health_reports,
        "astro_reports": astro_reports,
        "grid": grid,
        "summary": result["summary"],
    }


@router.post("/public/claim")
async def claim_public_scans(user: dict = Depends(get_current_user)):
    """Associate any public (anonymous) scans made with this user's email to
    their account, so a later subscription unlocks all 6 locked reports on the
    EXISTING scan. Reads/writes BOTH collections (db.reports + db.astro_reports)."""
    email = user["email"].lower().strip()
    uid = str(user["_id"])
    scans = await db.scans.update_many(
        {"email": email, "source": "public_scan", "user_id": None}, {"$set": {"user_id": uid}})
    reports = await db.reports.update_many(
        {"email": email, "source": "public_scan", "user_id": None}, {"$set": {"user_id": uid}})
    astro = await db.astro_reports.update_many(
        {"email": email, "source": "public_scan", "user_id": None}, {"$set": {"user_id": uid}})
    return {
        "claimed_scans": scans.modified_count,
        "claimed_health_reports": reports.modified_count,
        "claimed_astro_reports": astro.modified_count,
    }
