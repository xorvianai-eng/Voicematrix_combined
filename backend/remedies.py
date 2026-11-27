import re
from datetime import datetime, timezone
from urllib.parse import urlparse, parse_qs

import httpx
from fastapi import APIRouter, Depends, HTTPException, Request
from fastapi.responses import StreamingResponse
from pydantic import BaseModel
from emergentintegrations.payments.stripe.checkout import CheckoutSessionRequest

from db import db
from auth import get_current_user
from payments import _client, _activate  # noqa: F401 (re-exported for callers)

router = APIRouter(tags=["remedies"])


class RemedyCheckout(BaseModel):
    product_id: str
    origin_url: str


@router.post("/remedies/checkout")
async def remedy_checkout(body: RemedyCheckout, request: Request, user: dict = Depends(get_current_user)):
    prod = await db.content_remedies.find_one({"id": body.product_id, "active": {"$ne": False}})
    if not prod:
        raise HTTPException(status_code=404, detail="Product not found")
    amount = float(prod.get("offer_price") or prod.get("regular_price") or 0)
    if amount <= 0:
        raise HTTPException(status_code=400, detail="This product is not purchasable yet.")
    sc = _client(request)
    req = CheckoutSessionRequest(
        amount=amount, currency="inr",
        success_url=f"{body.origin_url}/payment/success?session_id={{CHECKOUT_SESSION_ID}}&type=remedy",
        cancel_url=f"{body.origin_url}/remedies",
        metadata={"user_id": str(user["_id"]), "product_id": body.product_id, "kind": "remedy"},
    )
    session = await sc.create_checkout_session(req)
    await db.payment_transactions.insert_one({
        "session_id": session.session_id, "user_id": str(user["_id"]),
        "kind": "remedy", "product_id": body.product_id,
        "amount": amount, "currency": "inr",
        "status": "initiated", "payment_status": "pending", "membership_activated": False,
        "created_at": datetime.now(timezone.utc).isoformat(),
    })
    return {"checkout_url": session.url, "session_id": session.session_id}


@router.get("/remedies/my")
async def my_purchases(user: dict = Depends(get_current_user)):
    docs = await db.remedy_purchases.find({"user_id": str(user["_id"])}).to_list(1000)
    return {"product_ids": [d["product_id"] for d in docs if d.get("product_id")]}


@router.get("/remedies/purchases")
async def my_purchase_details(user: dict = Depends(get_current_user)):
    docs = await db.remedy_purchases.find({"user_id": str(user["_id"])}).sort("created_at", -1).to_list(1000)
    out = []
    for d in docs:
        prod = await db.content_remedies.find_one({"id": d.get("product_id")})
        if not prod:
            continue
        out.append({
            "product_id": d["product_id"], "title": prod.get("title", ""),
            "category": prod.get("category", ""),
            # Never expose drive_link to the client. Signal availability only.
            "has_content": bool(prod.get("drive_link")),
            "amount": d.get("amount"), "purchased_at": d.get("created_at"),
        })
    return out


@router.get("/remedies/access/{product_id}")
async def remedy_access(product_id: str, user: dict = Depends(get_current_user)):
    pur = await db.remedy_purchases.find_one({"user_id": str(user["_id"]), "product_id": product_id})
    if not pur:
        raise HTTPException(status_code=403, detail="Purchase required")
    prod = await db.content_remedies.find_one({"id": product_id})
    if not prod:
        raise HTTPException(status_code=404, detail="Product not found")
    if not prod.get("drive_link"):
        return {"configuration_required": True, "title": prod.get("title", "")}
    # Return the internal proxied endpoint. Frontend must hit this to trigger the download.
    return {"download_url": f"/remedies/download/{product_id}", "title": prod.get("title", "")}


# ---------- Proxied download ----------

_FILENAME_STAR_RE = re.compile(r"filename\*=(?:UTF-8''|)([^;]+)", re.IGNORECASE)
_FILENAME_RE = re.compile(r'filename="?([^";]+)"?', re.IGNORECASE)


def _extract_drive_id(url: str) -> str | None:
    """Extract Google Drive file id from any of the common share URL formats.

    Supported inputs (all treated case-insensitively for host):
    - https://drive.google.com/file/d/FILE_ID/view?usp=sharing
    - https://drive.google.com/open?id=FILE_ID
    - https://drive.google.com/uc?id=FILE_ID&export=download
    - https://docs.google.com/uc?export=download&id=FILE_ID
    Returns FILE_ID or None if the URL is not recognisable as a Drive link.
    """
    if not url:
        return None
    try:
        parsed = urlparse(url)
    except Exception:
        return None
    host = (parsed.netloc or "").lower()
    if "drive.google.com" not in host and "docs.google.com" not in host:
        return None
    m = re.search(r"/file/d/([^/]+)", parsed.path or "")
    if m:
        return m.group(1)
    qs = parse_qs(parsed.query or "")
    if "id" in qs and qs["id"]:
        return qs["id"][0]
    return None


def _build_drive_download_url(file_id: str) -> str:
    # Direct download endpoint that works for publicly-shared files without API credentials.
    return f"https://drive.google.com/uc?export=download&id={file_id}"


def _sanitise_filename(name: str) -> str:
    name = re.sub(r"[\r\n\t\"\\/]", "", name or "").strip()
    return name[:120] or "download"


@router.get("/remedies/download/{product_id}")
async def remedy_download(product_id: str, user: dict = Depends(get_current_user)):
    pur = await db.remedy_purchases.find_one({"user_id": str(user["_id"]), "product_id": product_id})
    if not pur:
        raise HTTPException(status_code=403, detail="Purchase required")
    prod = await db.content_remedies.find_one({"id": product_id})
    if not prod:
        raise HTTPException(status_code=404, detail="Product not found")
    drive_link = prod.get("drive_link") or ""
    if not drive_link:
        raise HTTPException(status_code=503, detail="Content not configured for this product yet.")

    file_id = _extract_drive_id(drive_link)
    if file_id:
        upstream_url = _build_drive_download_url(file_id)
    else:
        # Not a Drive share URL — proxy the raw URL as-is.
        upstream_url = drive_link

    title = _sanitise_filename(prod.get("title", "download"))

    client = httpx.AsyncClient(follow_redirects=True, timeout=httpx.Timeout(30.0, read=None))
    try:
        req = client.build_request("GET", upstream_url)
        upstream = await client.send(req, stream=True)
    except Exception:
        await client.aclose()
        raise HTTPException(status_code=502, detail="Content is temporarily unavailable.")
    if upstream.status_code >= 400:
        await upstream.aclose()
        await client.aclose()
        raise HTTPException(status_code=502, detail="Content is temporarily unavailable.")

    # Determine content type and filename from upstream where possible.
    content_type = upstream.headers.get("content-type", "application/octet-stream")
    upstream_cd = upstream.headers.get("content-disposition", "")
    filename = title
    star_m = _FILENAME_STAR_RE.search(upstream_cd or "")
    plain_m = _FILENAME_RE.search(upstream_cd or "")
    if star_m:
        filename = _sanitise_filename(star_m.group(1))
    elif plain_m:
        filename = _sanitise_filename(plain_m.group(1))

    async def _iter():
        try:
            async for chunk in upstream.aiter_raw():
                if chunk:
                    yield chunk
        finally:
            await upstream.aclose()
            await client.aclose()

    headers = {
        "Content-Disposition": f'attachment; filename="{filename}"',
        "Cache-Control": "private, no-store",
    }
    content_length = upstream.headers.get("content-length")
    if content_length:
        headers["Content-Length"] = content_length
    return StreamingResponse(_iter(), media_type=content_type, headers=headers)