import os
import io
from datetime import datetime, timezone, timedelta, date
from zoneinfo import ZoneInfo
from tempfile import NamedTemporaryFile

from bson import ObjectId
from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, Form

from db import db, fs_bucket
from auth import get_current_user
from voice_analysis import analyze, UnusableRecording

router = APIRouter(prefix="/voice-sessions", tags=["voice-sessions"])

IST = ZoneInfo("Asia/Kolkata")
WINDOW_HOURS = 48


def _ist_midnight(d: date) -> datetime:
    return datetime(d.year, d.month, d.day, 0, 0, 0, tzinfo=IST)


def _purchase_windows(purchase: dict, now: datetime | None = None) -> list[dict]:
    if now is None:
        now = datetime.now(timezone.utc)
    checkin_days = purchase.get("checkin_days") or []
    if not checkin_days:
        return []
    starts_on = datetime.fromisoformat(purchase["starts_on"])
    start_date_ist = starts_on.astimezone(IST).date()
    windows = []
    for day_n in checkin_days:
        opens_at = _ist_midnight(start_date_ist + timedelta(days=day_n))
        closes_at = opens_at + timedelta(hours=WINDOW_HOURS)
        state = "upcoming" if now < opens_at else ("open" if now <= closes_at else "missed")
        windows.append({
            "day": day_n,
            "opens_at": opens_at.isoformat(),
            "closes_at": closes_at.isoformat(),
            "state": state,
        })
    return windows


def _plan_status(purchase: dict, now: datetime | None = None) -> dict:
    if now is None:
        now = datetime.now(timezone.utc)
    if purchase.get("plan_days", 0) == 0:
        return {"status": "report", "windows": [], "open_window": None, "next_window": None}
    expires_on = purchase.get("expires_on")
    if expires_on and datetime.fromisoformat(expires_on) < now:
        return {"status": "expired", "windows": [], "open_window": None, "next_window": None}
    windows = _purchase_windows(purchase, now)
    open_w = next((w for w in windows if w["state"] == "open"), None)
    next_w = next((w for w in windows if w["state"] == "upcoming"), None)
    status = "window-open" if open_w else ("between-windows" if next_w else "all-windows-done")
    return {"status": status, "windows": windows, "open_window": open_w, "next_window": next_w}


@router.get("/me")
async def my_plans(user: dict = Depends(get_current_user)):
    cursor = db.purchases.find({"user_id": str(user["_id"]), "status": "active"}).sort("created_at", -1)
    purchases = await cursor.to_list(length=20)
    now = datetime.now(timezone.utc)
    plans = []
    for p in purchases:
        status = _plan_status(p, now)
        rec_count = await db.recordings.count_documents({"purchase_id": p["_id"]})
        plans.append({
            "purchase_id": str(p["_id"]),
            "product_id": p["product_id"],
            "category": p["category"],
            "tier": p["tier"],
            "plan_days": p["plan_days"],
            "max_minutes": p.get("max_minutes", 0),
            "starts_on": p["starts_on"],
            "expires_on": p.get("expires_on"),
            "recordings_count": rec_count,
            **status,
        })
    return {"plans": plans}


@router.post("/upload")
async def upload_recording(
    purchase_id: str = Form(...),
    audio: UploadFile = File(...),
    user: dict = Depends(get_current_user),
):
    try:
        pid = ObjectId(purchase_id)
    except Exception:
        raise HTTPException(status_code=400, detail="Invalid purchase id.")

    purchase = await db.purchases.find_one({"_id": pid, "user_id": str(user["_id"])})
    if not purchase:
        raise HTTPException(status_code=404, detail="Purchase not found.")
    if purchase.get("plan_days", 0) == 0:
        raise HTTPException(status_code=400, detail="This product does not have recording windows.")
    if purchase.get("status") != "active":
        raise HTTPException(status_code=403, detail="Plan is not active.")

    now = datetime.now(timezone.utc)
    status = _plan_status(purchase, now)
    if status["status"] != "window-open":
        raise HTTPException(
            status_code=403,
            detail=f"Recording window is not open. Status: {status['status']}. Next: {status.get('next_window')}",
        )
    window_day = status["open_window"]["day"]

    already = await db.recordings.find_one({"purchase_id": pid, "window_day": window_day})
    if already:
        raise HTTPException(status_code=409, detail="Already recorded for this window.")

    contents = await audio.read()
    if not contents:
        raise HTTPException(status_code=400, detail="Empty upload.")

    filename = f"{user['_id']}_{purchase['product_id']}_d{window_day}_{int(now.timestamp())}"
    file_id = await fs_bucket.upload_from_stream(filename, io.BytesIO(contents))

    with NamedTemporaryFile(suffix=".audio", delete=False) as tmp:
        tmp.write(contents)
        tmp_path = tmp.name

    try:
        analysis = analyze(tmp_path)
    except UnusableRecording as e:
        await fs_bucket.delete(file_id)
        os.unlink(tmp_path)
        raise HTTPException(status_code=422, detail=str(e))
    except Exception as e:
        await fs_bucket.delete(file_id)
        os.unlink(tmp_path)
        raise HTTPException(status_code=500, detail=f"Analysis failed: {e}")
    finally:
        if os.path.exists(tmp_path):
            os.unlink(tmp_path)

    result = await db.recordings.insert_one({
        "user_id": str(user["_id"]),
        "purchase_id": pid,
        "product_id": purchase["product_id"],
        "window_day": window_day,
        "gridfs_id": file_id,
        "filename": filename,
        "duration_seconds": analysis["duration"],
        "analysis": analysis,
        "created_at": now.isoformat(),
    })

    return {
        "ok": True,
        "recording_id": str(result.inserted_id),
        "window_day": window_day,
        "analysis": analysis,
    }


@router.get("/by-purchase/{purchase_id}")
async def recordings_for_purchase(purchase_id: str, user: dict = Depends(get_current_user)):
    try:
        pid = ObjectId(purchase_id)
    except Exception:
        raise HTTPException(status_code=400, detail="Invalid purchase id.")
    cursor = db.recordings.find({"purchase_id": pid, "user_id": str(user["_id"])}).sort("window_day", 1)
    rows = await cursor.to_list(length=10)
    return {"recordings": [
        {"id": str(r["_id"]), "window_day": r["window_day"],
         "duration_seconds": r["duration_seconds"], "created_at": r["created_at"]}
        for r in rows
    ]}