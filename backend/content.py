import os
import uuid
import asyncio
import logging
from datetime import datetime, timezone

import requests
from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, Response

from db import db
from auth import require_admin

logger = logging.getLogger(__name__)
router = APIRouter(tags=["content"])

STORAGE_BASE = (os.environ.get("INTEGRATION_PROXY_URL") or "").strip() or "https://integrations.emergentagent.com"
STORAGE_URL = STORAGE_BASE.rstrip("/") + "/objstore/api/v1/storage"
EMERGENT_KEY = os.environ.get("EMERGENT_LLM_KEY")
APP_NAME = "voicematrix"
MIME_TYPES = {"jpg": "image/jpeg", "jpeg": "image/jpeg", "png": "image/png",
              "gif": "image/gif", "webp": "image/webp"}
AUDIO_MIME = {"mp3": "audio/mpeg", "m4a": "audio/mp4", "wav": "audio/wav",
              "ogg": "audio/ogg", "aac": "audio/aac", "webm": "audio/webm", "flac": "audio/flac"}
ALL_MIME = {**MIME_TYPES, **AUDIO_MIME}

_storage_key = None


def init_storage(force: bool = False):
    global _storage_key
    if _storage_key and not force:
        return _storage_key
    resp = requests.post(f"{STORAGE_URL}/init", json={"emergent_key": EMERGENT_KEY}, timeout=30)
    resp.raise_for_status()
    _storage_key = resp.json()["storage_key"]
    return _storage_key


def _put_object(path: str, data: bytes, content_type: str) -> dict:
    key = init_storage()
    resp = requests.put(f"{STORAGE_URL}/objects/{path}",
                        headers={"X-Storage-Key": key, "Content-Type": content_type},
                        data=data, timeout=120)
    if resp.status_code == 404:
        key = init_storage(force=True)
        resp = requests.put(f"{STORAGE_URL}/objects/{path}",
                            headers={"X-Storage-Key": key, "Content-Type": content_type},
                            data=data, timeout=120)
    resp.raise_for_status()
    return resp.json()


def _get_object(path: str):
    key = init_storage()
    resp = requests.get(f"{STORAGE_URL}/objects/{path}", headers={"X-Storage-Key": key}, timeout=60)
    if resp.status_code == 404:
        key = init_storage(force=True)
        resp = requests.get(f"{STORAGE_URL}/objects/{path}", headers={"X-Storage-Key": key}, timeout=60)
    resp.raise_for_status()
    return resp.content, resp.headers.get("Content-Type", "application/octet-stream")


KINDS = {
    "products": {"coll": "content_products",
                 "fields": ["title", "description", "image_url", "order", "active"],
                 "required": ["title", "description"]},
    "workshops": {"coll": "content_workshops",
                  "fields": ["title", "description", "price", "image_url", "order", "active"],
                  "required": ["title", "description"]},
    "testimonials": {"coll": "content_testimonials",
                     "fields": ["name", "text", "plan", "image_url", "order", "active"],
                     "required": ["name", "text"]},
    "team": {"coll": "content_team",
             "fields": ["name", "role", "bio", "image_url", "order", "active"],
             "required": ["name", "role"]},
    "meditations": {"coll": "content_meditations",
                    "fields": ["title", "description", "tags", "image_url", "audio_url", "order", "active"],
                    "required": ["title", "audio_url"]},
    "healings": {"coll": "content_healings",
                 "fields": ["title", "description", "tags", "image_url", "audio_url", "order", "active"],
                 "required": ["title", "audio_url"]},
    "remedies": {"coll": "content_remedies",
                 "fields": ["title", "description", "category", "format", "regular_price",
                            "offer_price", "buy_link", "drive_link", "image_url", "order", "active"],
                 "required": ["title"]},
}


def _clean(doc: dict) -> dict:
    doc = dict(doc)
    doc.pop("_id", None)
    return doc


def _whitelist(kind: str, body: dict) -> dict:
    spec = KINDS[kind]
    return {k: body[k] for k in spec["fields"] if k in body}


# ---------- Public read endpoints ----------
@router.get("/content/{kind}")
async def list_public(kind: str):
    if kind not in KINDS:
        raise HTTPException(status_code=404, detail="Unknown content type")
    coll = db[KINDS[kind]["coll"]]
    items = await coll.find({"active": {"$ne": False}}).sort("order", 1).to_list(500)
    result = [_clean(i) for i in items]
    if kind == "remedies":
        for r in result:
            r.pop("drive_link", None)  # content link is delivered post-payment, not public
    return result


# ---------- Image upload + serve ----------
@router.post("/admin/upload")
async def upload_image(file: UploadFile = File(...), admin: dict = Depends(require_admin)):
    ext = (file.filename or "img.png").rsplit(".", 1)[-1].lower()
    if ext not in ALL_MIME:
        raise HTTPException(status_code=400, detail="Unsupported file type. Use an image (JPG/PNG/GIF/WEBP) or audio (MP3/WAV/M4A/OGG/AAC) file.")
    is_audio = ext in AUDIO_MIME
    data = await file.read()
    limit = 40 * 1024 * 1024 if is_audio else 6 * 1024 * 1024
    if len(data) > limit:
        raise HTTPException(status_code=400, detail=f"File must be under {limit // (1024 * 1024)} MB.")
    path = f"{APP_NAME}/content/{uuid.uuid4()}.{ext}"
    content_type = ALL_MIME[ext]
    try:
        result = await asyncio.to_thread(_put_object, path, data, content_type)
    except Exception as e:
        logger.error(f"Upload failed: {e}")
        raise HTTPException(status_code=502, detail="Image upload failed. Please try again.")
    stored = result.get("path", path)
    await db.files.insert_one({
        "storage_path": stored, "content_type": content_type,
        "original_filename": file.filename, "size": result.get("size", len(data)),
        "is_deleted": False, "created_at": datetime.now(timezone.utc).isoformat(),
    })
    return {"url": f"/api/files/{stored}"}


@router.get("/files/{path:path}")
async def serve_file(path: str):
    record = await db.files.find_one({"storage_path": path, "is_deleted": False})
    if not record:
        raise HTTPException(status_code=404, detail="File not found")
    try:
        data, content_type = await asyncio.to_thread(_get_object, path)
    except Exception:
        raise HTTPException(status_code=404, detail="File not found")
    return Response(content=data, media_type=record.get("content_type", content_type),
                    headers={"Cache-Control": "public, max-age=31536000"})


# ---------- Admin CRUD ----------
@router.get("/admin/{kind}")
async def admin_list(kind: str, admin: dict = Depends(require_admin)):
    if kind not in KINDS:
        raise HTTPException(status_code=404, detail="Unknown content type")
    coll = db[KINDS[kind]["coll"]]
    items = await coll.find({}).sort("order", 1).to_list(500)
    return [_clean(i) for i in items]


@router.post("/admin/{kind}")
async def admin_create(kind: str, body: dict, admin: dict = Depends(require_admin)):
    if kind not in KINDS:
        raise HTTPException(status_code=404, detail="Unknown content type")
    spec = KINDS[kind]
    data = _whitelist(kind, body)
    for req in spec["required"]:
        if not data.get(req):
            raise HTTPException(status_code=422, detail=f"'{req}' is required.")
    data["id"] = str(uuid.uuid4())
    data.setdefault("order", 0)
    data.setdefault("active", True)
    data["created_at"] = datetime.now(timezone.utc).isoformat()
    await db[spec["coll"]].insert_one(data)
    return _clean(data)


@router.put("/admin/{kind}/{item_id}")
async def admin_update(kind: str, item_id: str, body: dict, admin: dict = Depends(require_admin)):
    if kind not in KINDS:
        raise HTTPException(status_code=404, detail="Unknown content type")
    coll = db[KINDS[kind]["coll"]]
    data = _whitelist(kind, body)
    if not data:
        raise HTTPException(status_code=422, detail="No valid fields to update.")
    result = await coll.update_one({"id": item_id}, {"$set": data})
    if result.matched_count == 0:
        raise HTTPException(status_code=404, detail="Item not found")
    updated = await coll.find_one({"id": item_id})
    return _clean(updated)


@router.delete("/admin/{kind}/{item_id}")
async def admin_delete(kind: str, item_id: str, admin: dict = Depends(require_admin)):
    if kind not in KINDS:
        raise HTTPException(status_code=404, detail="Unknown content type")
    result = await db[KINDS[kind]["coll"]].delete_one({"id": item_id})
    if result.deleted_count == 0:
        raise HTTPException(status_code=404, detail="Item not found")
    return {"success": True}


# ---------- Seed defaults ----------
DEFAULTS = {
    "products": [
        {"title": "Voice Analysis for Health Insights", "description": "A 30-second recording mapped into a clear frequency profile across octaves 4-6.", "image_url": "https://images.unsplash.com/photo-1724185773486-0b39642e607e?crop=entropy&cs=srgb&fm=jpg&q=85&w=1200"},
        {"title": "Body Frequency Mapping", "description": "See which body-system frequencies resonate strongly, softly or not at all.", "image_url": "https://images.unsplash.com/photo-1617994452722-4145e196248b?crop=entropy&cs=srgb&fm=jpg&q=85&w=1200"},
        {"title": "Identify Health Risks", "description": "Wellness risk indicators to observe and confirm with your physician - never a diagnosis.", "image_url": "https://images.unsplash.com/photo-1704643770744-154e115d454d?crop=entropy&cs=srgb&fm=jpg&q=85&w=1200"},
        {"title": "Precision Sound Frequency Prescriptions", "description": "Personalised sound-therapy sessions tuned to the frequencies your scan suggests.", "image_url": "https://images.unsplash.com/photo-1593810451410-8fbb422cc15e?crop=entropy&cs=srgb&fm=jpg&q=85&w=1200"},
        {"title": "Digital Healings", "description": "Guided digital sound experiences designed around your frequency map.", "image_url": "https://images.unsplash.com/photo-1593811167562-9cef47bfc4d7?crop=entropy&cs=srgb&fm=jpg&q=85&w=1200"},
        {"title": "Inner Genie Meditations", "description": "A streamed library of meditations tagged by the area you want to nurture.", "image_url": "https://images.unsplash.com/photo-1506126613408-eca07ce68773?crop=entropy&cs=srgb&fm=jpg&q=85&w=1200"},
        {"title": "Health Memberships", "description": "30, 60 and 90-day plans unlocking every report, the 11-day cycle and prescriptions.", "image_url": "https://images.unsplash.com/photo-1522075782449-e45a34f1ddfb?crop=entropy&cs=srgb&fm=jpg&q=85&w=1200"},
    ],
    "workshops": [
        {"title": "VoiceMatrix Practitioner", "description": "Become a certified VoiceMatrix AI practitioner and learn to read voice-frequency maps.", "price": 79000, "image_url": "https://images.unsplash.com/photo-1593811167562-9cef47bfc4d7?crop=entropy&cs=srgb&fm=jpg&q=85&w=1200"},
        {"title": "Our Health Memberships", "description": "A guided onboarding into the membership journey and the 11-day scan cycle.", "price": 79000, "image_url": "https://images.unsplash.com/photo-1522075782449-e45a34f1ddfb?crop=entropy&cs=srgb&fm=jpg&q=85&w=1200"},
        {"title": "Hertz Harmonica Mentorship", "description": "Mentorship in sound-frequency therapy and prescription design.", "price": 79000, "image_url": "https://images.unsplash.com/photo-1593810451410-8fbb422cc15e?crop=entropy&cs=srgb&fm=jpg&q=85&w=1200"},
        {"title": "Becoming a Self Healing Genie", "description": "A transformational program in self-directed sound healing.", "price": 79000, "image_url": "https://images.unsplash.com/photo-1506126613408-eca07ce68773?crop=entropy&cs=srgb&fm=jpg&q=85&w=1200"},
        {"title": "The Sickness Freedom Challenge", "description": "A cohort-based challenge to build lasting frequency-wellness habits.", "price": 79000, "image_url": "https://images.unsplash.com/photo-1617994452722-4145e196248b?crop=entropy&cs=srgb&fm=jpg&q=85&w=1200"},
    ],
    "testimonials": [
        {"name": "Priya S.", "text": "The scan was effortless and the report was surprisingly clear. It gave me gentle nudges I later discussed with my doctor.", "plan": "60-day member"},
        {"name": "Rahul M.", "text": "I love the audio narration - listening to my report feels far more personal than reading a PDF.", "plan": "Free scan"},
        {"name": "Ananya K.", "text": "The sound-frequency prescriptions became part of my daily ritual. The streak tracking keeps me consistent.", "plan": "90-day member"},
        {"name": "Vikram D.", "text": "As a practitioner, the octave grid is a beautiful, honest way to show clients their frequency profile.", "plan": "Practitioner"},
        {"name": "Meera J.", "text": "What I appreciate most is the responsible tone - it never claims to diagnose, just to guide.", "plan": "30-day member"},
        {"name": "Arjun P.", "text": "Comparing scans over time helped me see real change. The 11-day cycle keeps it structured.", "plan": "90-day member"},
    ],
    "team": [
        {"name": "Dr. Mahesh Hukmani", "role": "Founder - Voice-Frequency Wellness", "bio": "Pioneer of the VoiceMatrix method, mapping the human voice to wellness insight through sound-frequency analysis."},
        {"name": "Aditi Rao", "role": "Head of Sound Therapy", "bio": "Designs the precision sound-frequency prescriptions and the Inner Genie meditation library."},
        {"name": "Kabir Menon", "role": "Lead Practitioner", "bio": "Guides members through their frequency maps and the 11-day scan cycle."},
        {"name": "Sara Iyer", "role": "Wellness Research", "bio": "Curates the rule tables and keeps every report grounded in responsible, physician-first language."},
    ],
}


async def seed_content():
    for kind, items in DEFAULTS.items():
        coll = db[KINDS[kind]["coll"]]
        if await coll.count_documents({}) == 0:
            docs = []
            for i, item in enumerate(items):
                docs.append({**item, "id": str(uuid.uuid4()), "order": i, "active": True,
                             "created_at": datetime.now(timezone.utc).isoformat()})
            await coll.insert_many(docs)


REMEDY_CATEGORY = {
    "VS-END": "Full Frequency Analyses",
    "VS-PRA-P": "Navagraha · 9-Planet Packages",
    "VS-PRA-N": "27-Nakshatra Packages",
    "VS-BUN": "Value Bundles",
}


def _remedy_category(code: str) -> str:
    for prefix, name in REMEDY_CATEGORY.items():
        if code.startswith(prefix):
            return name
    return "Other"


def _price(v: str) -> float:
    v = (v or "").replace(",", "").strip()
    try:
        return float(v)
    except ValueError:
        return 0.0


async def seed_remedies():
    import csv
    coll = db["content_remedies"]
    if await coll.count_documents({}) > 0:
        return
    path = os.path.join(os.path.dirname(__file__), "remedies_catalogue.csv")
    if not os.path.exists(path):
        return
    docs = []
    with open(path, newline="", encoding="utf-8", errors="replace") as f:
        for i, row in enumerate(csv.DictReader(f)):
            code = (row.get("id") or "").strip()
            title = (row.get("Title") or "").strip()
            if not code.startswith("VS-") or not title:
                continue
            docs.append({
                "id": str(uuid.uuid4()),
                "product_code": code,
                "title": title,
                "description": (row.get("Description") or "").strip(),
                "category": _remedy_category(code),
                "format": "",
                "regular_price": _price(row.get("Regular Price (INR)")),
                "offer_price": _price(row.get("Offer Price (INR)")),
                "buy_link": (row.get("Link") or "").strip(),
                "drive_link": (row.get("Image Link") or "").strip(),
                "image_url": "",
                "order": i,
                "active": True,
                "created_at": datetime.now(timezone.utc).isoformat(),
            })
    if docs:
        await coll.insert_many(docs)
