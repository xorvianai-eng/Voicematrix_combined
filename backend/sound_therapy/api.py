"""Administrator-only Phase 2 REST endpoints."""

import re

from fastapi import APIRouter, BackgroundTasks, Depends, HTTPException, Query, Response, status

from auth import require_admin
from db import db

from .drive import (
    DriveFileMissing, DriveNotConfigured, DriveRequestError,
    GoogleDriveAssetService, safe_error,
)
from .jobs import enqueue_drive_sync, run_drive_sync_job
from .models import AssetCreateInput, AssetUpdateInput, FolderSelectionInput, MappingInput
from .registry import AssetRegistryService, RegistryError, tenant_for

router = APIRouter(prefix="/admin/sound-therapy", tags=["sound-therapy-admin"])


def get_registry():
    return AssetRegistryService(db)


def get_drive():
    return GoogleDriveAssetService.from_env()


def _not_found_if_missing(message: str):
    code = 404 if "not found" in message.lower() else 400
    return HTTPException(status_code=code, detail=message)


@router.get("/overview")
async def overview(admin: dict = Depends(require_admin), registry=Depends(get_registry)):
    return await registry.overview(tenant_for(admin))


@router.get("/assets")
async def list_assets(
    search: str = Query(default="", max_length=120),
    category: str | None = None, planet: str | None = None, programme: str | None = None,
    verification_status: str | None = None, active: bool | None = None,
    limit: int = Query(default=50, ge=1, le=100), skip: int = Query(default=0, ge=0),
    admin: dict = Depends(require_admin), registry=Depends(get_registry),
):
    return {"items": await registry.list_assets(
        tenant_for(admin), search=search, category=category, planet=planet, programme=programme,
        verification_status=verification_status, active=active, limit=limit, skip=skip,
    )}


@router.post("/assets", status_code=status.HTTP_201_CREATED)
async def create_asset(payload: AssetCreateInput, admin: dict = Depends(require_admin),
                       registry=Depends(get_registry)):
    try:
        return await registry.create_asset(payload, admin)
    except RegistryError as exc:
        raise _not_found_if_missing(str(exc)) from exc


@router.get("/assets/{asset_id}")
async def get_asset(asset_id: str, admin: dict = Depends(require_admin), registry=Depends(get_registry)):
    asset = await registry.get_asset(tenant_for(admin), asset_id)
    if not asset:
        raise HTTPException(status_code=404, detail="Asset not found.")
    return asset


@router.patch("/assets/{asset_id}")
async def update_asset(asset_id: str, payload: AssetUpdateInput,
                       admin: dict = Depends(require_admin), registry=Depends(get_registry)):
    try:
        return await registry.update_asset(tenant_for(admin), asset_id, payload, admin)
    except RegistryError as exc:
        raise _not_found_if_missing(str(exc)) from exc


@router.post("/assets/{asset_id}/mapping")
async def save_mapping(asset_id: str, payload: MappingInput,
                       admin: dict = Depends(require_admin), registry=Depends(get_registry)):
    try:
        return await registry.save_mapping(tenant_for(admin), asset_id, payload, admin)
    except RegistryError as exc:
        raise _not_found_if_missing(str(exc)) from exc


@router.post("/assets/{asset_id}/verify")
async def verify_asset(asset_id: str, admin: dict = Depends(require_admin),
                       registry=Depends(get_registry), drive=Depends(get_drive)):
    tenant_id = tenant_for(admin)
    asset = await registry.get_asset(tenant_id, asset_id)
    if not asset:
        raise HTTPException(status_code=404, detail="Asset not found.")
    try:
        metadata = await drive.verify(asset["google_drive_file_id"])
        return await registry.apply_verification(tenant_id, asset_id, admin, metadata=metadata)
    except DriveFileMissing:
        return await registry.apply_verification(tenant_id, asset_id, admin, missing=True)
    except DriveNotConfigured as exc:
        raise HTTPException(status_code=409, detail=str(exc)) from exc
    except DriveRequestError as exc:
        raise HTTPException(status_code=502, detail=safe_error(exc)) from exc


@router.get("/assets/{asset_id}/preview")
async def preview_asset(asset_id: str, admin: dict = Depends(require_admin),
                        registry=Depends(get_registry), drive=Depends(get_drive)):
    asset = await registry.get_asset(tenant_for(admin), asset_id)
    if not asset:
        raise HTTPException(status_code=404, detail="Asset not found.")
    try:
        content, mime_type, filename = await drive.preview(asset["google_drive_file_id"])
    except DriveNotConfigured as exc:
        raise HTTPException(status_code=409, detail=str(exc)) from exc
    except DriveFileMissing as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except DriveRequestError as exc:
        raise HTTPException(status_code=502, detail=safe_error(exc)) from exc
    safe_name = re.sub(r"[^A-Za-z0-9_. -]", "_", filename)[:160]
    return Response(content=content, media_type=mime_type, headers={
        "Cache-Control": "private, no-store",
        "Content-Disposition": f'inline; filename="{safe_name}"',
        "X-Content-Type-Options": "nosniff",
    })


@router.get("/drive/status")
async def drive_status(admin: dict = Depends(require_admin), registry=Depends(get_registry),
                       drive=Depends(get_drive)):
    tenant_id = tenant_for(admin)
    folder_ids = await registry.get_folders(tenant_id)
    result = drive.status(folder_ids)
    result["folder_ids"] = folder_ids  # Administrator-only folder selection, never credentials.
    syncs = await registry.list_syncs(tenant_id, limit=20)
    result["real_sync_tested"] = any(sync.get("status") == "completed" for sync in syncs)
    result["last_sync"] = syncs[0] if syncs else None
    return result


@router.put("/drive/folders")
async def set_drive_folders(payload: FolderSelectionInput, admin: dict = Depends(require_admin),
                            registry=Depends(get_registry)):
    return await registry.set_folders(tenant_for(admin), payload.folder_ids, admin)


@router.post("/drive/sync", status_code=status.HTTP_202_ACCEPTED)
async def sync_drive(background_tasks: BackgroundTasks, admin: dict = Depends(require_admin),
                     registry=Depends(get_registry), drive=Depends(get_drive)):
    tenant_id = tenant_for(admin)
    folder_ids = await registry.get_folders(tenant_id)
    if not drive.status(folder_ids)["ready"]:
        raise HTTPException(status_code=409, detail=(
            "Drive sync is not configured. Add backend service-account credentials and authorised folders first."
        ))
    job = await enqueue_drive_sync(db, tenant_id, admin)
    if not job["deduplicated"]:
        background_tasks.add_task(run_drive_sync_job, job["job_id"])
    return job


@router.get("/drive/syncs")
async def sync_history(admin: dict = Depends(require_admin), registry=Depends(get_registry)):
    return {"items": await registry.list_syncs(tenant_for(admin))}


@router.get("/audit-logs")
async def audit_logs(admin: dict = Depends(require_admin), registry=Depends(get_registry)):
    return {"items": await registry.list_audit(tenant_for(admin))}
