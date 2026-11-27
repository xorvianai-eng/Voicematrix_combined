from fastapi import APIRouter, Depends
from db import db
from auth import require_admin

router = APIRouter(tags=["settings"])

DEFAULTS = {
    "price_30_day": "price_test_30",
    "price_60_day": "price_test_60",
    "price_90_day": "price_test_90",
    "calendly_link": "https://calendly.com/your-link",
    "stripe_mode": "test",
}
PUBLIC_KEYS = {"calendly_link", "stripe_mode"}


async def seed_settings():
    await db.app_settings.create_index("setting_key", unique=True)
    for k, v in DEFAULTS.items():
        await db.app_settings.update_one(
            {"setting_key": k}, {"$setOnInsert": {"setting_key": k, "setting_value": v}}, upsert=True)


@router.get("/settings/public")
async def public_settings():
    docs = await db.app_settings.find({"setting_key": {"$in": list(PUBLIC_KEYS)}}).to_list(50)
    return {d["setting_key"]: d["setting_value"] for d in docs}


@router.get("/admin-settings")
async def admin_settings(admin: dict = Depends(require_admin)):
    docs = await db.app_settings.find({}).sort("setting_key", 1).to_list(100)
    return [{"setting_key": d["setting_key"], "setting_value": d.get("setting_value", "")} for d in docs]


@router.put("/admin-settings")
async def update_settings(body: dict, admin: dict = Depends(require_admin)):
    for k, v in body.items():
        await db.app_settings.update_one(
            {"setting_key": k}, {"$set": {"setting_value": str(v)}}, upsert=True)
    return {"success": True}
