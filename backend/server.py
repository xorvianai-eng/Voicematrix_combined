import logging
import os
from datetime import datetime, timezone
from analyze_v2 import router as analyze_v2_router

from fastapi import APIRouter, FastAPI
from starlette.middleware.cors import CORSMiddleware
from pydantic import BaseModel, EmailStr, Field

from db import db
from auth import router as auth_router, seed_admin
from reports import router as reports_router
from content import router as content_router, seed_content, seed_remedies, init_storage
from payments import router as payments_router
from settings_api import router as settings_router, seed_settings
from astro import router as astro_router
from remedies import router as remedies_router
from public_scan import router as public_scan_router
from razorpay_gateway import router as razorpay_router
from voice_sessions import router as voice_sessions_router
from sound_therapy.api import router as sound_therapy_router
from sound_therapy.migrations import apply_sound_therapy_migrations
from sound_therapy.recommendation_migrations import apply_programme_recommendation_migrations
from sound_therapy.recommendation_api import router as sound_therapy_recommendation_router
from sound_therapy.assembly_migrations import apply_programme_assembly_migrations
from sound_therapy.assembly_api import router as sound_therapy_assembly_router
from sound_therapy.delivery_migrations import apply_programme_delivery_migrations
from sound_therapy.delivery_api import router as sound_therapy_delivery_router
from sound_therapy.outcome_migrations import apply_programme_outcome_migrations
from sound_therapy.outcome_api import router as sound_therapy_outcome_router
from sound_therapy.audio_migrations import apply_unified_audio_migrations
from sound_therapy.audio_api import router as unified_audio_router
from sound_therapy.matrixlive_api import router as matrixlive_router

logging.basicConfig(level=logging.INFO,
                    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s")
logger = logging.getLogger(__name__)

app = FastAPI(title="VoiceMatrix AI API")
api_router = APIRouter(prefix="/api")


@api_router.get("/")
async def root():
    return {"message": "VoiceMatrix AI API"}


class ContactInput(BaseModel):
    name: str = Field(min_length=1, max_length=120)
    email: EmailStr
    subject: str = Field(min_length=1, max_length=160)
    message: str = Field(min_length=1, max_length=4000)


@api_router.post("/contact")
async def contact(input: ContactInput):
    await db.contact_messages.insert_one({
        "name": input.name, "email": input.email.lower(),
        "subject": input.subject, "message": input.message,
        "created_at": datetime.now(timezone.utc).isoformat(),
    })
    return {"success": True, "message": "Thanks â€” we've received your message."}


@api_router.get("/pricing")
async def pricing():
    return {
        "currency": "INR",
        "plans": [
            {"id": "free", "name": "Free Scan", "price": 0, "period": "one-time",
             "features": ["One voice scan", "Physical Health Mapping report", "Text Â· PDF Â· audio"]},
            {"id": "plan_30", "name": "30 Days", "price": 0, "period": "30 days",
             "features": ["All health reports", "11-day scan cycle", "Sound frequency prescription"]},
            {"id": "plan_60", "name": "60 Days", "price": 0, "period": "60 days",
             "features": ["Everything in 30 days", "Extended prescriptions", "Inner Genie meditations"]},
            {"id": "plan_90", "name": "90 Days", "price": 0, "period": "90 days",
             "features": ["Everything in 60 days", "20-minute prescriptions", "Priority support"]},
        ],
        "workshops_price": 0,
    }


api_router.include_router(auth_router)
api_router.include_router(reports_router)
api_router.include_router(content_router)
api_router.include_router(payments_router)
api_router.include_router(settings_router)
api_router.include_router(astro_router)
api_router.include_router(remedies_router)
api_router.include_router(public_scan_router)
api_router.include_router(razorpay_router)
api_router.include_router(voice_sessions_router)
api_router.include_router(sound_therapy_router)
api_router.include_router(sound_therapy_recommendation_router)
api_router.include_router(sound_therapy_assembly_router)
api_router.include_router(sound_therapy_delivery_router)
api_router.include_router(sound_therapy_outcome_router)
api_router.include_router(unified_audio_router)
api_router.include_router(matrixlive_router)

# --- ADDED: Register the live 3D scan route ---
api_router.include_router(analyze_v2_router)

app.include_router(api_router)

_cors_raw = os.environ.get("CORS_ORIGINS", "")
_default_origins = [
    "https://voicematrix.in",
    "https://www.voicematrix.in",
    "https://voicematrix-combined.pages.dev",
    "http://localhost:3000",
    "http://localhost:8001",
]
_cors_origins = [
    o.strip().rstrip("/")
    for o in _cors_raw.split(",")
    if o.strip() and o.strip() != "*"
]
if not _cors_origins:
    _cors_origins = _default_origins

app.add_middleware(
    CORSMiddleware,
    allow_credentials=True,
    allow_origins=_cors_origins,
    allow_origin_regex=r"https://([a-z0-9-]+\.)?voicematrix-combined\.pages\.dev",
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.on_event("startup")
async def on_startup():
    await db.users.create_index("email", unique=True)
    await db.email_tokens.create_index("expires_at", expireAfterSeconds=0)
    await db.password_reset_tokens.create_index("expires_at", expireAfterSeconds=0)
    await db.login_attempts.create_index("identifier")
    await db.scans.create_index("user_id")
    await db.reports.create_index([("scan_id", 1), ("type", 1)])
    await db.free_scans.create_index("email", unique=True)
    await db.public_scan_requests.create_index([("ip", 1), ("created_at", 1)])
    await db.razorpay_orders.create_index("order_id", unique=True)
    await db.purchases.create_index("razorpay_order_id", unique=True)
    await db.purchases.create_index([("user_id", 1), ("status", 1)])
    await db.recordings.create_index([("purchase_id", 1), ("window_day", 1)], unique=True)
    await seed_admin()
    await seed_content()
    await seed_remedies()
    await seed_settings()
    try:
        init_storage()
        logger.info("Object storage initialized.")
    except Exception as e:
        logger.error(f"Storage init failed: {e}")
    logger.info("VoiceMatrix AI API started.")



    await apply_sound_therapy_migrations(db)
    await apply_programme_recommendation_migrations(db)
    await apply_programme_assembly_migrations(db)
    await apply_programme_delivery_migrations(db)
    await apply_programme_outcome_migrations(db)

from sound_therapy.audio_migrations import apply_unified_audio_migrations
await apply_unified_audio_migrations(db)
@app.on_event("shutdown")
async def on_shutdown():
    from db import client
    client.close()