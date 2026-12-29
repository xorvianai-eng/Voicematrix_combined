"""Phase 4 administrator programme assembly and read-only customer playlist APIs."""

from fastapi import APIRouter, Depends, HTTPException, Query

from auth import get_current_user, require_admin
from db import db
from .assembly import AssemblyError, ProgrammeAssemblyService
from .assembly_models import AssembleProgrammeInput, ListeningRuleSetInput, ProgrammeReviewInput
from .registry import tenant_for
from .report_analysis import ReportAnalysisError, ReportNotFound

router = APIRouter(tags=["sound-therapy-programme-assembly"])


def get_assembly():
    return ProgrammeAssemblyService(db)


def _error(exc: Exception):
    if isinstance(exc, ReportNotFound):
        return HTTPException(status_code=404, detail=str(exc))
    if isinstance(exc, ReportAnalysisError):
        return HTTPException(status_code=422, detail=str(exc))
    return HTTPException(status_code=400, detail=str(exc))


@router.get("/admin/sound-therapy/programme-studio/options")
async def programme_options(admin: dict = Depends(require_admin), service=Depends(get_assembly)):
    return {"items": await service.approved_options(tenant_for(admin))}


@router.get("/admin/sound-therapy/programmes")
async def programme_list(
    customer_id: str | None = Query(default=None, max_length=80),
    recommendation_id: str | None = Query(default=None, max_length=80),
    admin: dict = Depends(require_admin), service=Depends(get_assembly),
):
    return {"items": await service.list_programmes(tenant_for(admin), customer_id, recommendation_id)}


@router.post("/admin/sound-therapy/programmes/assemble")
async def assemble_programme(payload: AssembleProgrammeInput, admin: dict = Depends(require_admin),
                             service=Depends(get_assembly)):
    try:
        return await service.assemble(tenant_for(admin), payload.recommendation_id, admin)
    except Exception as exc:
        if isinstance(exc, (ReportAnalysisError, AssemblyError)):
            raise _error(exc) from exc
        raise


@router.get("/admin/sound-therapy/programme-assembly-audit-logs")
async def assembly_audit_logs(limit: int = Query(default=100, ge=1, le=200),
                              admin: dict = Depends(require_admin), service=Depends(get_assembly)):
    return {"items": await service.audit_logs(tenant_for(admin), limit)}


@router.get("/admin/sound-therapy/listening-rules")
async def listening_rules(programme_code: str = Query(default="prarambh"),
                          admin: dict = Depends(require_admin), service=Depends(get_assembly)):
    if programme_code not in {"prarambh", "shakti", "siddhi"}:
        raise HTTPException(status_code=422, detail="Unknown programme.")
    return {"items": await service.active_rules(tenant_for(admin), programme_code)}


@router.put("/admin/sound-therapy/listening-rules")
async def save_listening_rules(payload: ListeningRuleSetInput, admin: dict = Depends(require_admin),
                               service=Depends(get_assembly)):
    try:
        return {"items": await service.save_rules(tenant_for(admin), payload, admin)}
    except Exception as exc:
        if isinstance(exc, (AssemblyError, ValueError)):
            raise _error(exc) from exc
        raise


@router.get("/admin/sound-therapy/programmes/{programme_id}/history")
async def programme_history(programme_id: str, admin: dict = Depends(require_admin),
                            service=Depends(get_assembly)):
    try:
        return await service.history(tenant_for(admin), programme_id)
    except AssemblyError as exc:
        raise _error(exc) from exc


@router.post("/admin/sound-therapy/programmes/{programme_id}/regenerate")
async def regenerate_programme(programme_id: str, admin: dict = Depends(require_admin),
                               service=Depends(get_assembly)):
    try:
        return await service.regenerate(tenant_for(admin), programme_id, admin)
    except Exception as exc:
        if isinstance(exc, (ReportAnalysisError, AssemblyError)):
            raise _error(exc) from exc
        raise


@router.post("/admin/sound-therapy/programmes/{programme_id}/review")
async def review_programme(programme_id: str, payload: ProgrammeReviewInput,
                           admin: dict = Depends(require_admin), service=Depends(get_assembly)):
    try:
        return await service.review(tenant_for(admin), programme_id, payload, admin)
    except Exception as exc:
        if isinstance(exc, (ReportAnalysisError, AssemblyError)):
            raise _error(exc) from exc
        raise


@router.get("/admin/sound-therapy/programmes/{programme_id}")
async def programme_detail(programme_id: str, admin: dict = Depends(require_admin),
                           service=Depends(get_assembly)):
    detail = await service.detail(tenant_for(admin), programme_id)
    if not detail:
        raise HTTPException(status_code=404, detail="Personalised programme not found.")
    return detail


@router.get("/sound-therapy/personalised-programmes")
async def customer_programmes(user: dict = Depends(get_current_user), service=Depends(get_assembly)):
    return {"items": await service.customer_list(user)}


@router.get("/sound-therapy/personalised-programmes/{programme_id}")
async def customer_programme(programme_id: str, user: dict = Depends(get_current_user),
                             service=Depends(get_assembly)):
    try:
        return await service.customer_view(user, programme_id)
    except AssemblyError as exc:
        raise _error(exc) from exc
