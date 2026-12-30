"""MatrixLive compatibility facade over the existing entitlement and delivery service."""

from fastapi import APIRouter, Depends, HTTPException

from auth import get_current_user
from .delivery import DeliveryError, PlaybackError, RateLimitError
from .delivery_api import get_delivery
from .delivery_models import ListeningEventInput, PlaybackGrantInput

router = APIRouter(prefix="/matrixlive", tags=["matrixlive"])


def _error(exc):
    if isinstance(exc, RateLimitError):
        return HTTPException(status_code=429, detail=str(exc))
    if isinstance(exc, PlaybackError):
        return HTTPException(status_code=401, detail=str(exc))
    return HTTPException(status_code=400, detail=str(exc))


@router.get("/programmes")
async def matrixlive_programmes(user=Depends(get_current_user), service=Depends(get_delivery)):
    return {
        "items": await service.customer_list(user),
        "source": "voicematrix_approved_programmes", "independent_audio_selection": False,
    }


@router.get("/programmes/{programme_id}")
async def matrixlive_programme(programme_id: str, user=Depends(get_current_user), service=Depends(get_delivery)):
    try:
        result = await service.customer_detail(user, programme_id)
        return {**result, "source": "voicematrix_approved_programmes", "independent_audio_selection": False}
    except (DeliveryError, PlaybackError, RateLimitError) as exc:
        raise _error(exc) from exc


@router.post("/programmes/{programme_id}/playback-grants")
async def matrixlive_playback(programme_id: str, payload: PlaybackGrantInput,
                              user=Depends(get_current_user), service=Depends(get_delivery)):
    try:
        return await service.issue_playback(user, programme_id, payload)
    except (DeliveryError, PlaybackError, RateLimitError) as exc:
        raise _error(exc) from exc


@router.post("/programmes/{programme_id}/listening-events")
async def matrixlive_listening(programme_id: str, payload: ListeningEventInput,
                               user=Depends(get_current_user), service=Depends(get_delivery)):
    try:
        return await service.record_event(user, programme_id, payload)
    except (DeliveryError, PlaybackError, RateLimitError) as exc:
        raise _error(exc) from exc
