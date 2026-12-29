"""Phase 6 outcome, completion, renewal, comparison, and audio-validation APIs."""

from fastapi import APIRouter, Depends, HTTPException

from auth import get_current_user, require_admin
from db import db
from .audio_validation import AudioAssetValidationService, AudioValidationError
from .outcome import OutcomeError, ProgrammeOutcomeService
from .outcome_models import CompletionReviewInput, FollowUpReportInput, RenewalConsentInput, RenewalReviewInput
from .recommendation import RecommendationError
from .registry import tenant_for
from .report_analysis import ReportAnalysisError

router = APIRouter(tags=["sound-therapy-outcomes"])
outcome_service = ProgrammeOutcomeService(db)
audio_validation_service = AudioAssetValidationService(db)


def get_outcome():
    return outcome_service


def get_audio_validation():
    return audio_validation_service


def _error(exc: Exception):
    return HTTPException(status_code=400, detail=str(exc))


@router.get("/admin/sound-therapy/outcomes")
async def admin_outcomes(admin: dict = Depends(require_admin), service=Depends(get_outcome)):
    return await service.admin_list(tenant_for(admin))


@router.get("/admin/sound-therapy/outcomes/{programme_id}")
async def admin_outcome_detail(programme_id: str, admin: dict = Depends(require_admin), service=Depends(get_outcome)):
    try:
        return await service.detail(tenant_for(admin), programme_id, admin=True)
    except (OutcomeError, ReportAnalysisError, RecommendationError) as exc:
        raise _error(exc) from exc


@router.post("/admin/sound-therapy/outcomes/{programme_id}/review")
async def review_completion(programme_id: str, payload: CompletionReviewInput,
                            admin: dict = Depends(require_admin), service=Depends(get_outcome)):
    try:
        return await service.review_completion(tenant_for(admin), programme_id, payload, admin)
    except (OutcomeError, ReportAnalysisError, RecommendationError) as exc:
        raise _error(exc) from exc


@router.post("/admin/sound-therapy/outcomes/{programme_id}/follow-up")
async def admin_follow_up(programme_id: str, payload: FollowUpReportInput,
                          admin: dict = Depends(require_admin), service=Depends(get_outcome)):
    try:
        return await service.link_follow_up(tenant_for(admin), programme_id, payload, admin, admin=True)
    except (OutcomeError, ReportAnalysisError, RecommendationError) as exc:
        raise _error(exc) from exc


@router.post("/admin/sound-therapy/outcomes/{programme_id}/renewal/assess")
async def assess_renewal(programme_id: str, admin: dict = Depends(require_admin), service=Depends(get_outcome)):
    try:
        return await service.assess_renewal(tenant_for(admin), programme_id, admin)
    except (OutcomeError, ReportAnalysisError, RecommendationError) as exc:
        raise _error(exc) from exc


@router.post("/admin/sound-therapy/outcomes/{programme_id}/renewal/review")
async def review_renewal(programme_id: str, payload: RenewalReviewInput,
                         admin: dict = Depends(require_admin), service=Depends(get_outcome)):
    try:
        return await service.review_renewal(tenant_for(admin), programme_id, payload, admin)
    except (OutcomeError, ReportAnalysisError, RecommendationError) as exc:
        raise _error(exc) from exc


@router.post("/admin/sound-therapy/audio-validation/{programme_id}")
async def run_audio_validation(programme_id: str, admin: dict = Depends(require_admin),
                               service=Depends(get_audio_validation)):
    try:
        return await service.validate(tenant_for(admin), programme_id, admin)
    except (AudioValidationError, ValueError) as exc:
        raise _error(exc) from exc


@router.get("/admin/sound-therapy/audio-validation/{programme_id}")
async def audio_validation_detail(programme_id: str, admin: dict = Depends(require_admin),
                                  service=Depends(get_audio_validation)):
    return await service.detail(tenant_for(admin), programme_id)


@router.get("/admin/sound-therapy/audio-validation")
async def audio_validation_history(admin: dict = Depends(require_admin), service=Depends(get_audio_validation)):
    return {"items": await service.list_reports(tenant_for(admin))}


@router.get("/sound-therapy/outcomes")
async def customer_outcomes(user: dict = Depends(get_current_user), service=Depends(get_outcome)):
    return {"items": await service.customer_list(user)}


@router.get("/sound-therapy/outcomes/{programme_id}")
async def customer_outcome_detail(programme_id: str, user: dict = Depends(get_current_user),
                                  service=Depends(get_outcome)):
    try:
        return await service.detail(tenant_for(user), programme_id, customer_id=str(user["_id"]))
    except (OutcomeError, ReportAnalysisError, RecommendationError) as exc:
        raise _error(exc) from exc


@router.post("/sound-therapy/outcomes/{programme_id}/follow-up")
async def customer_follow_up(programme_id: str, payload: FollowUpReportInput,
                             user: dict = Depends(get_current_user), service=Depends(get_outcome)):
    try:
        return await service.link_follow_up(tenant_for(user), programme_id, payload, user)
    except (OutcomeError, ReportAnalysisError, RecommendationError) as exc:
        raise _error(exc) from exc


@router.post("/sound-therapy/outcomes/{programme_id}/renewal/consent")
async def customer_renewal_consent(programme_id: str, payload: RenewalConsentInput,
                                   user: dict = Depends(get_current_user), service=Depends(get_outcome)):
    try:
        return await service.customer_consent(user, programme_id, payload)
    except (OutcomeError, ReportAnalysisError, RecommendationError) as exc:
        raise _error(exc) from exc
