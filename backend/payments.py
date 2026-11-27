import os
from datetime import datetime, timezone, timedelta

from fastapi import APIRouter, Depends, HTTPException, Request
from pydantic import BaseModel
from emergentintegrations.payments.stripe.checkout import StripeCheckout, CheckoutSessionRequest

from db import db
from auth import get_current_user

router = APIRouter(tags=["payments"])
STRIPE_API_KEY = os.environ.get("STRIPE_API_KEY", "sk_test_emergent")

# Server-defined pricing (INR). NEVER trust an amount from the frontend.
PACKAGES = {
    "membership_30": {"amount": 5555.0, "days": 30, "name": "30-Day Membership"},
    "membership_60": {"amount": 9999.0, "days": 60, "name": "60-Day Membership"},
    "membership_90": {"amount": 12999.0, "days": 90, "name": "90-Day Membership"},
}


class CheckoutBody(BaseModel):
    lookup_key: str
    origin_url: str


def _client(request: Request) -> StripeCheckout:
    webhook_url = f"{str(request.base_url)}api/webhook/stripe"
    return StripeCheckout(api_key=STRIPE_API_KEY, webhook_url=webhook_url)


async def _activate(session_id: str):
    txn = await db.payment_transactions.find_one({"session_id": session_id})
    if not txn or txn.get("membership_activated"):
        return
    if txn.get("kind") == "remedy":
        await db.remedy_purchases.update_one(
            {"session_id": session_id},
            {"$set": {"user_id": txn["user_id"], "product_id": txn.get("product_id"),
                      "session_id": session_id, "amount": txn.get("amount"),
                      "created_at": datetime.now(timezone.utc).isoformat()}},
            upsert=True)
        await db.payment_transactions.update_one({"session_id": session_id},
                                                 {"$set": {"membership_activated": True}})
        try:
            from bson import ObjectId
            from email_service import send_receipt_email
            user = await db.users.find_one({"_id": ObjectId(txn["user_id"])})
            prod = await db.content_remedies.find_one({"id": txn.get("product_id")})
            if user and prod:
                await send_receipt_email(
                    to=user["email"], name=user.get("name") or "there",
                    title=prod.get("title", "Your purchase"), amount=txn.get("amount"),
                    link=prod.get("drive_link", ""))
        except Exception:
            pass
        return
    pkg = PACKAGES.get(txn.get("lookup_key"))
    if not pkg:
        return
    now = datetime.now(timezone.utc)
    await db.memberships.update_one(
        {"user_id": txn["user_id"]},
        {"$set": {"user_id": txn["user_id"], "plan": txn["lookup_key"], "status": "active",
                  "started_at": now.isoformat(),
                  "expires_at": (now + timedelta(days=pkg["days"])).isoformat(),
                  "session_id": session_id}},
        upsert=True,
    )
    await db.payment_transactions.update_one({"session_id": session_id},
                                             {"$set": {"membership_activated": True}})


@router.post("/payments/checkout")
async def create_checkout(body: CheckoutBody, request: Request, user: dict = Depends(get_current_user)):
    pkg = PACKAGES.get(body.lookup_key)
    if not pkg:
        raise HTTPException(status_code=400, detail="Unknown plan.")
    sc = _client(request)
    req = CheckoutSessionRequest(
        amount=float(pkg["amount"]), currency="inr",
        success_url=f"{body.origin_url}/payment/success?session_id={{CHECKOUT_SESSION_ID}}",
        cancel_url=f"{body.origin_url}/payment/cancel",
        metadata={"user_id": str(user["_id"]), "lookup_key": body.lookup_key},
    )
    session = await sc.create_checkout_session(req)
    await db.payment_transactions.insert_one({
        "session_id": session.session_id, "user_id": str(user["_id"]),
        "lookup_key": body.lookup_key, "amount": pkg["amount"], "currency": "inr",
        "status": "initiated", "payment_status": "pending", "membership_activated": False,
        "created_at": datetime.now(timezone.utc).isoformat(),
    })
    return {"checkout_url": session.url, "session_id": session.session_id}


@router.get("/payments/status/{session_id}")
async def payment_status(session_id: str, request: Request):
    txn = await db.payment_transactions.find_one({"session_id": session_id})
    if not txn:
        raise HTTPException(status_code=404, detail="Transaction not found")
    if txn.get("payment_status") != "paid":
        try:
            st = await _client(request).get_checkout_status(session_id)
            if st.payment_status == "paid" or st.status == "complete":
                await db.payment_transactions.update_one(
                    {"session_id": session_id, "payment_status": {"$ne": "paid"}},
                    {"$set": {"status": "completed", "payment_status": "paid",
                              "updated_at": datetime.now(timezone.utc).isoformat()}})
                await _activate(session_id)
                txn = await db.payment_transactions.find_one({"session_id": session_id})
        except Exception:
            pass
    return {"session_id": session_id, "status": txn["status"], "payment_status": txn["payment_status"],
            "kind": txn.get("kind", "membership"), "product_id": txn.get("product_id")}


@router.post("/webhook/stripe")
async def stripe_webhook(request: Request):
    body = await request.body()
    sig = request.headers.get("Stripe-Signature")
    try:
        resp = await _client(request).handle_webhook(body, sig)
    except Exception:
        raise HTTPException(status_code=400, detail="Invalid webhook")
    if getattr(resp, "payment_status", None) == "paid" and getattr(resp, "session_id", None):
        await db.payment_transactions.update_one(
            {"session_id": resp.session_id, "payment_status": {"$ne": "paid"}},
            {"$set": {"status": "completed", "payment_status": "paid",
                      "updated_at": datetime.now(timezone.utc).isoformat()}})
        await _activate(resp.session_id)
    return {"status": "ok"}


@router.get("/membership")
async def get_membership(user: dict = Depends(get_current_user)):
    m = await db.memberships.find_one({"user_id": str(user["_id"]), "status": "active"})
    if not m:
        return {"active": False}
    exp = m.get("expires_at")
    if exp:
        try:
            if datetime.fromisoformat(exp) < datetime.now(timezone.utc):
                await db.memberships.update_one({"_id": m["_id"]}, {"$set": {"status": "expired"}})
                return {"active": False}
        except Exception:
            pass
    return {"active": True, "plan": m.get("plan"), "expires_at": exp}
