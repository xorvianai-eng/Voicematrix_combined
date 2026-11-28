import os
import hmac
import hashlib
import uuid
import json
from datetime import datetime, timezone, timedelta

import razorpay
from fastapi import APIRouter, Depends, HTTPException, Request
from pydantic import BaseModel

from db import db
from auth import get_current_user

router = APIRouter(prefix="/razorpay", tags=["razorpay"])

# SERVER-SIDE price catalog. NEVER trust amount from frontend.
# amount is in paise (₹4999 = 499900)
PRODUCT_CATALOG = {
    # Astro Planet Activation
    "astro-planet-prarambh": {"name": "Astro Planet — Prarambh", "amount": 499900, "currency": "INR", "category": "astro-planet", "tier": "prarambh", "plan_days": 30, "checkin_days": [15], "max_minutes": 10},
    "astro-planet-shakti":   {"name": "Astro Planet — Shakti",   "amount": 899900, "currency": "INR", "category": "astro-planet", "tier": "shakti",   "plan_days": 60, "checkin_days": [15, 45], "max_minutes": 15},
    "astro-planet-siddhi":   {"name": "Astro Planet — Siddhi",   "amount": 1299900,"currency": "INR", "category": "astro-planet", "tier": "siddhi",   "plan_days": 90, "checkin_days": [15, 45, 75], "max_minutes": 20},
    # Nakshatra Prime
    "nakshatra-prarambh": {"name": "Nakshatra Prime — Prarambh", "amount": 599900, "currency": "INR", "category": "nakshatra", "tier": "prarambh", "plan_days": 30, "checkin_days": [15], "max_minutes": 10},
    "nakshatra-shakti":   {"name": "Nakshatra Prime — Shakti",   "amount": 1099900,"currency": "INR", "category": "nakshatra", "tier": "shakti",   "plan_days": 60, "checkin_days": [15, 45], "max_minutes": 15},
    "nakshatra-siddhi":   {"name": "Nakshatra Prime — Siddhi",   "amount": 1499900,"currency": "INR", "category": "nakshatra", "tier": "siddhi",   "plan_days": 90, "checkin_days": [15, 45, 75], "max_minutes": 20},
    # Wealth Flow
    "wealth-prarambh": {"name": "Wealth Flow — Prarambh", "amount": 499900, "currency": "INR", "category": "wealth", "tier": "prarambh", "plan_days": 30, "checkin_days": [15], "max_minutes": 10},
    "wealth-shakti":   {"name": "Wealth Flow — Shakti",   "amount": 899900, "currency": "INR", "category": "wealth", "tier": "shakti",   "plan_days": 60, "checkin_days": [15, 45], "max_minutes": 15},
    "wealth-siddhi":   {"name": "Wealth Flow — Siddhi",   "amount": 1299900,"currency": "INR", "category": "wealth", "tier": "siddhi",   "plan_days": 90, "checkin_days": [15, 45, 75], "max_minutes": 20},
    # Career Acceleration
    "career-prarambh": {"name": "Career Acceleration — Prarambh", "amount": 499900, "currency": "INR", "category": "career", "tier": "prarambh", "plan_days": 30, "checkin_days": [15], "max_minutes": 10},
    "career-shakti":   {"name": "Career Acceleration — Shakti",   "amount": 899900, "currency": "INR", "category": "career", "tier": "shakti",   "plan_days": 60, "checkin_days": [15, 45], "max_minutes": 15},
    "career-siddhi":   {"name": "Career Acceleration — Siddhi",   "amount": 1299900,"currency": "INR", "category": "career", "tier": "siddhi",   "plan_days": 90, "checkin_days": [15, 45, 75], "max_minutes": 20},
    # Relationship Harmony
    "relationship-prarambh": {"name": "Relationship Harmony — Prarambh", "amount": 499900, "currency": "INR", "category": "relationship", "tier": "prarambh", "plan_days": 30, "checkin_days": [15], "max_minutes": 10},
    "relationship-shakti":   {"name": "Relationship Harmony — Shakti",   "amount": 899900, "currency": "INR", "category": "relationship", "tier": "shakti",   "plan_days": 60, "checkin_days": [15, 45], "max_minutes": 15},
    "relationship-siddhi":   {"name": "Relationship Harmony — Siddhi",   "amount": 1299900,"currency": "INR", "category": "relationship", "tier": "siddhi",   "plan_days": 90, "checkin_days": [15, 45, 75], "max_minutes": 20},
    # Individual Reports — one-off, no windows
    "report-planetary":    {"name": "Planetary Report",              "amount": 159900, "currency": "INR", "category": "report", "tier": "planetary",    "plan_days": 0, "checkin_days": [], "max_minutes": 0},
    "report-money":        {"name": "Money Nakshatra Report",        "amount": 249900, "currency": "INR", "category": "report", "tier": "money",        "plan_days": 0, "checkin_days": [], "max_minutes": 0},
    "report-career":       {"name": "Career Nakshatra Report",       "amount": 209900, "currency": "INR", "category": "report", "tier": "career",       "plan_days": 0, "checkin_days": [], "max_minutes": 0},
    "report-relationship": {"name": "Relationship Nakshatra Report", "amount": 249900, "currency": "INR", "category": "report", "tier": "relationship", "plan_days": 0, "checkin_days": [], "max_minutes": 0},
}


def _client():
    return razorpay.Client(auth=(
        os.environ["RAZORPAY_KEY_ID"],
        os.environ["RAZORPAY_KEY_SECRET"],
    ))


class OrderBody(BaseModel):
    product_id: str


class VerifyBody(BaseModel):
    razorpay_order_id: str
    razorpay_payment_id: str
    razorpay_signature: str


@router.get("/catalog")
async def get_catalog():
    return {"products": [
        {"id": pid, "name": p["name"], "amount": p["amount"], "currency": p["currency"],
         "category": p["category"], "tier": p["tier"], "plan_days": p["plan_days"]}
        for pid, p in PRODUCT_CATALOG.items()
    ]}


@router.post("/order")
async def create_order(body: OrderBody, user: dict = Depends(get_current_user)):
    product = PRODUCT_CATALOG.get(body.product_id)
    if not product:
        raise HTTPException(status_code=400, detail="Unknown product.")

    receipt = f"vm_{uuid.uuid4().hex[:20]}"
    order = _client().order.create({
        "amount": product["amount"],
        "currency": product["currency"],
        "receipt": receipt,
        "notes": {"product_id": body.product_id, "user_id": str(user["_id"])},
    })

    await db.razorpay_orders.insert_one({
        "order_id": order["id"], "user_id": str(user["_id"]),
        "product_id": body.product_id, "amount": product["amount"],
        "currency": product["currency"], "status": "created",
        "created_at": datetime.now(timezone.utc).isoformat(),
    })

    return {
        "order_id": order["id"], "amount": product["amount"],
        "currency": product["currency"], "key_id": os.environ["RAZORPAY_KEY_ID"],
        "product_id": body.product_id, "product_name": product["name"],
        "user_name": user.get("name", ""), "user_email": user["email"],
    }


@router.post("/verify")
async def verify_payment(body: VerifyBody, user: dict = Depends(get_current_user)):
    try:
        _client().utility.verify_payment_signature({
            "razorpay_order_id": body.razorpay_order_id,
            "razorpay_payment_id": body.razorpay_payment_id,
            "razorpay_signature": body.razorpay_signature,
        })
    except Exception:
        raise HTTPException(status_code=400, detail="Payment signature verification failed.")

    order_row = await db.razorpay_orders.find_one({"order_id": body.razorpay_order_id})
    if not order_row:
        raise HTTPException(status_code=404, detail="Order not found.")
    if order_row["user_id"] != str(user["_id"]):
        raise HTTPException(status_code=403, detail="Order does not belong to this user.")

    await _activate_purchase(
        order_id=body.razorpay_order_id,
        payment_id=body.razorpay_payment_id,
        user_id=str(user["_id"]),
        product_id=order_row["product_id"],
        amount=order_row["amount"],
    )
    return {"ok": True, "redirect": "/voice-analysis", "product_id": order_row["product_id"]}


async def _activate_purchase(order_id: str, payment_id: str, user_id: str, product_id: str, amount: int):
    product = PRODUCT_CATALOG[product_id]
    now = datetime.now(timezone.utc)
    expires_on = (now + timedelta(days=product["plan_days"])).isoformat() if product["plan_days"] > 0 else None

    await db.razorpay_orders.update_one(
        {"order_id": order_id},
        {"$set": {"status": "paid", "payment_id": payment_id, "paid_at": now.isoformat()}},
    )

    await db.purchases.update_one(
        {"razorpay_order_id": order_id},
        {"$setOnInsert": {
            "razorpay_order_id": order_id,
            "razorpay_payment_id": payment_id,
            "user_id": user_id,
            "product_id": product_id,
            "category": product["category"],
            "tier": product["tier"],
            "amount": amount,
            "plan_days": product["plan_days"],
            "checkin_days": product["checkin_days"],
            "max_minutes": product["max_minutes"],
            "starts_on": now.isoformat(),
            "expires_on": expires_on,
            "status": "active",
            "created_at": now.isoformat(),
        }},
        upsert=True,
    )


@router.post("/webhook")
async def webhook(request: Request):
    body = await request.body()
    signature = request.headers.get("X-Razorpay-Signature", "")
    secret = os.environ.get("RAZORPAY_WEBHOOK_SECRET", "")
    if not secret:
        raise HTTPException(status_code=500, detail="Webhook secret not configured.")

    expected = hmac.new(secret.encode(), body, hashlib.sha256).hexdigest()
    if not hmac.compare_digest(expected, signature):
        raise HTTPException(status_code=400, detail="Invalid webhook signature.")

    try:
        payload = json.loads(body)
    except Exception:
        return {"status": "ignored"}

    event = payload.get("event")
    if event in ("payment.captured", "order.paid"):
        entity = payload.get("payload", {}).get("payment", {}).get("entity", {})
        order_id = entity.get("order_id")
        payment_id = entity.get("id")
        notes = entity.get("notes") or {}
        product_id = notes.get("product_id")
        user_id = notes.get("user_id")
        amount = entity.get("amount", 0)
        if order_id and product_id and user_id and product_id in PRODUCT_CATALOG:
            try:
                await _activate_purchase(order_id, payment_id, user_id, product_id, amount)
            except Exception:
                pass
    return {"status": "ok"}