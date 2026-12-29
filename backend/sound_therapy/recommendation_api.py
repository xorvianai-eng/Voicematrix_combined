"""Phase 3 admin review and read-only customer recommendation endpoints."""

from fastapi import APIRouter, Depends, HTTPException, Query

from auth import get_current_user, require_admin, require_verified
from db import db
from .recommendation import ProgrammeRecommendationService, RecommendationError
from .recommendation_models import EligibilityRuleSetInput, RecommendationProcessInput, ReviewInput
from .registry import clean, tenant_for
from .report_analysis import ReportAnalysisError, ReportNotFound

router = APIRouter(tags=["sound-therapy-recommendations"])


def get_recommendations():
    return ProgrammeRecommendationService(db)


def _error(exc: Exception):
    if isinstance(exc, ReportNotFound):
        return HTTPException(status_code=404, detail=str(exc))
    if isinstance(exc, ReportAnalysisError):
        return HTTPException(status_code=422, detail=str(exc))
    return HTTPException(status_code=400, detail=str(exc))


@router.post("/admin/sound-therapy/recommendations/process")
async def admin_process(payload: RecommendationProcessInput, admin: dict = Depends(require_admin),
                        service=Depends(get_recommendations)):
    try:
        return await service.process(report_id=payload.report_id, scan_id=payload.scan_id, actor=admin, admin=True)
    except Exception as exc:
        if isinstance(exc, (ReportAnalysisError, RecommendationError)):
            raise _error(exc) from exc
        raise


@router.get("/admin/sound-therapy/recommendations")
async def admin_list(status: str | None = None, review_status: str | None = None,
                     limit: int = Query(default=50, ge=1, le=100),
                     admin: dict = Depends(require_admin), service=Depends(get_recommendations)):
    return {"items": await service.list_recommendations(
        tenant_for(admin), status=status, review_status=review_status, limit=limit,
    )}


@router.get("/admin/sound-therapy/recommendation-audit-logs")
async def recommendation_audit_logs(limit: int = Query(default=100, ge=1, le=200),
                                    admin: dict = Depends(require_admin)):
    rows = await db.recommendation_audit_logs.find({"tenant_id": tenant_for(admin)}).sort(
        "created_at", -1
    ).limit(limit).to_list(limit)
    return {"items": [clean(row) for row in rows]}


@router.get("/admin/sound-therapy/eligibility-rules")
async def eligibility_rules(admin: dict = Depends(require_admin), service=Depends(get_recommendations)):
    return {"items": await service.active_rules(tenant_for(admin))}


@router.put("/admin/sound-therapy/eligibility-rules")
async def update_eligibility_rules(payload: EligibilityRuleSetInput,
                                   admin: dict = Depends(require_admin), service=Depends(get_recommendations)):
    try:
        return {"items": await service.update_rules(tenant_for(admin), payload, admin)}
    except Exception as exc:
        if isinstance(exc, (RecommendationError, ValueError)):
            raise _error(exc) from exc
        raise


@router.get("/admin/sound-therapy/programme-definitions")
async def programme_definitions(admin: dict = Depends(require_admin), service=Depends(get_recommendations)):
    return {"items": [await service.programme(tenant_for(admin), code) for code in ("prarambh", "shakti", "siddhi")]}


@router.get("/admin/sound-therapy/recommendations/{recommendation_id}/history")
async def review_history(recommendation_id: str, admin: dict = Depends(require_admin),
                         service=Depends(get_recommendations)):
    return {"items": await service.history(tenant_for(admin), recommendation_id)}


@router.post("/admin/sound-therapy/recommendations/{recommendation_id}/reevaluate")
async def reevaluate(recommendation_id: str, admin: dict = Depends(require_admin),
                     service=Depends(get_recommendations)):
    try:
        return await service.reevaluate(tenant_for(admin), recommendation_id, admin)
    except Exception as exc:
        if isinstance(exc, (ReportAnalysisError, RecommendationError)):
            raise _error(exc) from exc
        raise


@router.post("/admin/sound-therapy/recommendations/{recommendation_id}/review")
async def review(recommendation_id: str, payload: ReviewInput,
                 admin: dict = Depends(require_admin), service=Depends(get_recommendations)):
    try:
        return await service.review(tenant_for(admin), recommendation_id, payload, admin)
    except Exception as exc:
        if isinstance(exc, RecommendationError):
            raise _error(exc) from exc
        raise


@router.get("/admin/sound-therapy/recommendations/{recommendation_id}")
async def admin_detail(recommendation_id: str, admin: dict = Depends(require_admin),
                       service=Depends(get_recommendations)):
    detail = await service.detail(tenant_for(admin), recommendation_id)
    if not detail:
        raise HTTPException(status_code=404, detail="Recommendation not found.")
    return detail


@router.post("/sound-therapy/recommendations")
async def customer_process(payload: RecommendationProcessInput, user: dict = Depends(require_verified),
                           service=Depends(get_recommendations)):
    try:
        detail = await service.process(report_id=payload.report_id, scan_id=payload.scan_id, actor=user)
        return service._customer_detail(detail)
    except Exception as exc:
        if isinstance(exc, (ReportAnalysisError, RecommendationError)):
            raise _error(exc) from exc
        raise


@router.get("/sound-therapy/recommendations")
async def customer_list(user: dict = Depends(get_current_user), service=Depends(get_recommendations)):
    return {"items": await service.customer_list(user)}


@router.get("/sound-therapy/recommendations/{recommendation_id}")
async def customer_detail(recommendation_id: str, user: dict = Depends(get_current_user),
                          service=Depends(get_recommendations)):
    try:
        return await service.customer_view(user, recommendation_id)
    except Exception as exc:
        if isinstance(exc, (ReportAnalysisError, RecommendationError)):
            raise _error(exc) from exc
        raise
