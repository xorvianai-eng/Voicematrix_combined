"""Phase 5 customer delivery, secure playback, notification, and admin APIs."""

import re

from fastapi import APIRouter, Depends, HTTPException, Request, Response

from auth import get_current_user, require_admin
from db import db
from .delivery import DeliveryError, PlaybackError, ProgrammeDeliveryService, RateLimitError
from .delivery_models import (
    ActivationInput, DeliveryStatusInput, ListeningEventInput, NotificationPreferencesInput,
    NotificationReadInput, PlaybackGrantInput, SessionCorrectionInput,
)
from .drive import DriveRequestError
from .audio_storage import StorageError
from .registry import tenant_for

router = APIRouter(tags=["sound-therapy-delivery"])
delivery_service = ProgrammeDeliveryService(db)


def get_delivery():
    return delivery_service


def _error(exc: Exception):
    if isinstance(exc, RateLimitError):
        return HTTPException(status_code=429, detail=str(exc))
    if isinstance(exc, PlaybackError):
        return HTTPException(status_code=401, detail=str(exc))
    if isinstance(exc, (DriveRequestError, StorageError)):
        return HTTPException(status_code=502, detail="The authorised private audio provider could not deliver this asset.")
    return HTTPException(status_code=400, detail=str(exc))


@router.get("/admin/sound-therapy/delivery")
async def admin_delivery_list(admin: dict = Depends(require_admin), service=Depends(get_delivery)):
    return {"items": await service.admin_list(tenant_for(admin))}


@router.get("/admin/sound-therapy/delivery/{programme_id}")
async def admin_delivery_detail(programme_id: str, admin: dict = Depends(require_admin),
                                service=Depends(get_delivery)):
    try:
        return await service.admin_detail(tenant_for(admin), programme_id)
    except Exception as exc:
        if isinstance(exc, (DeliveryError, PlaybackError, RateLimitError)):
            raise _error(exc) from exc
        raise


@router.post("/admin/sound-therapy/delivery/{programme_id}/status")
async def admin_delivery_status(programme_id: str, payload: DeliveryStatusInput,
                                admin: dict = Depends(require_admin), service=Depends(get_delivery)):
    try:
        return await service.change_status(tenant_for(admin), programme_id, payload, admin)
    except Exception as exc:
        if isinstance(exc, (DeliveryError, PlaybackError, RateLimitError)):
            raise _error(exc) from exc
        raise


@router.post("/admin/sound-therapy/listening-sessions/{session_id}/correction")
async def admin_session_correction(session_id: str, payload: SessionCorrectionInput,
                                   admin: dict = Depends(require_admin), service=Depends(get_delivery)):
    try:
        return await service.correct_session(tenant_for(admin), session_id, payload, admin)
    except Exception as exc:
        if isinstance(exc, (DeliveryError, PlaybackError, RateLimitError)):
            raise _error(exc) from exc
        raise


@router.get("/sound-therapy/delivery/programmes")
async def customer_delivery_list(user: dict = Depends(get_current_user), service=Depends(get_delivery)):
    return {"items": await service.customer_list(user)}


@router.get("/sound-therapy/delivery/programmes/{programme_id}")
async def customer_delivery_detail(programme_id: str, user: dict = Depends(get_current_user),
                                   service=Depends(get_delivery)):
    try:
        return await service.customer_detail(user, programme_id)
    except Exception as exc:
        if isinstance(exc, (DeliveryError, PlaybackError, RateLimitError)):
            raise _error(exc) from exc
        raise


@router.post("/sound-therapy/delivery/programmes/{programme_id}/activate")
async def activate_programme(programme_id: str, payload: ActivationInput,
                             user: dict = Depends(get_current_user), service=Depends(get_delivery)):
    try:
        return await service.activate(user, programme_id, payload)
    except Exception as exc:
        if isinstance(exc, (DeliveryError, PlaybackError, RateLimitError)):
            raise _error(exc) from exc
        raise


@router.post("/sound-therapy/delivery/programmes/{programme_id}/playback-grants")
async def playback_grant(programme_id: str, payload: PlaybackGrantInput,
                         user: dict = Depends(get_current_user), service=Depends(get_delivery)):
    try:
        return await service.issue_playback(user, programme_id, payload)
    except Exception as exc:
        if isinstance(exc, (DeliveryError, PlaybackError, RateLimitError, DriveRequestError, StorageError)):
            raise _error(exc) from exc
        raise


@router.post("/sound-therapy/delivery/programmes/{programme_id}/listening-events")
async def listening_event(programme_id: str, payload: ListeningEventInput,
                          user: dict = Depends(get_current_user), service=Depends(get_delivery)):
    try:
        return await service.record_event(user, programme_id, payload)
    except Exception as exc:
        if isinstance(exc, (DeliveryError, PlaybackError, RateLimitError)):
            raise _error(exc) from exc
        raise


@router.get("/sound-therapy/playback/{token}")
async def playback_audio(token: str, request: Request, service=Depends(get_delivery)):
    try:
        content, mime_type, _ = await service.playback_content(token)
    except Exception as exc:
        if isinstance(exc, (DeliveryError, PlaybackError, RateLimitError, DriveRequestError, StorageError)):
            raise _error(exc) from exc
        raise
    headers = {
        "Cache-Control": "private, no-store, max-age=0", "Pragma": "no-cache",
        "X-Content-Type-Options": "nosniff", "Referrer-Policy": "no-referrer",
        "Accept-Ranges": "bytes", "Content-Disposition": "inline",
    }
    status = 200
    body = content
    range_header = request.headers.get("Range")
    if range_header:
        match = re.fullmatch(r"bytes=(\d*)-(\d*)", range_header.strip())
        size = len(content)
        if not match or (not match.group(1) and not match.group(2)):
            raise HTTPException(status_code=416, detail="Invalid playback range.",
                                headers={"Content-Range": f"bytes */{size}"})
        if not match.group(1):
            length = int(match.group(2))
            if length <= 0:
                raise HTTPException(status_code=416, detail="Invalid playback range.",
                                    headers={"Content-Range": f"bytes */{size}"})
            start = max(0, size - length); end = size - 1
        else:
            start = int(match.group(1))
            end = int(match.group(2)) if match.group(2) else size - 1
            end = min(end, size - 1)
        if start >= size or start < 0 or end < start:
            raise HTTPException(status_code=416, detail="Playback range outside the asset.",
                                headers={"Content-Range": f"bytes */{size}"})
        body = content[start:end + 1]
        status = 206
        headers["Content-Range"] = f"bytes {start}-{end}/{size}"
    headers["Content-Length"] = str(len(body))
    return Response(content=body, status_code=status, media_type=mime_type, headers=headers)


@router.get("/sound-therapy/notifications")
async def notifications(user: dict = Depends(get_current_user), service=Depends(get_delivery)):
    return {"items": await service.notifications(user), "external_dispatch_enabled": False}


@router.post("/sound-therapy/notifications/read")
async def notification_read(payload: NotificationReadInput, user: dict = Depends(get_current_user),
                            service=Depends(get_delivery)):
    try:
        return await service.mark_notification_read(user, payload)
    except DeliveryError as exc:
        raise _error(exc) from exc


@router.get("/sound-therapy/notification-preferences")
async def get_notification_preferences(user: dict = Depends(get_current_user), service=Depends(get_delivery)):
    return await service.get_preferences(user)


@router.put("/sound-therapy/notification-preferences")
async def update_notification_preferences(payload: NotificationPreferencesInput,
                                          user: dict = Depends(get_current_user), service=Depends(get_delivery)):
    return await service.save_preferences(user, payload)
