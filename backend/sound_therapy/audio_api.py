"""Administrator APIs for Drive/R2 ingestion, verification, and inventory."""

from fastapi import APIRouter, BackgroundTasks, Depends, HTTPException

from auth import require_admin
from db import db

from .audio_ingestion import AudioIngestionService
from .audio_models import AudioIngestionInput
from .audio_storage import CloudflareR2Storage, StorageError, StorageNotConfigured
from .drive import GoogleDriveAssetService
from .registry import tenant_for

router = APIRouter(prefix="/admin/sound-therapy/audio", tags=["unified-audio-infrastructure"])


def get_storage():
    return CloudflareR2Storage.from_env()


def get_ingestion():
    return AudioIngestionService(db)


@router.get("/storage/status")
async def storage_status(admin: dict = Depends(require_admin), storage=Depends(get_storage)):
    return storage.status()


@router.post("/storage/health")
async def storage_health(admin: dict = Depends(require_admin), storage=Depends(get_storage)):
    try:
        return await storage.health_check()
    except StorageNotConfigured as exc:
        raise HTTPException(status_code=409, detail=str(exc)) from exc
    except StorageError as exc:
        raise HTTPException(status_code=502, detail=str(exc)) from exc


@router.get("/storage/inventory")
async def storage_inventory(admin: dict = Depends(require_admin), service=Depends(get_ingestion)):
    return {"items": await service.inventory(tenant_for(admin)), "source": "existing_asset_registry"}


@router.get("/ingestion/overview")
async def ingestion_overview(admin: dict = Depends(require_admin), service=Depends(get_ingestion)):
    return await service.overview(tenant_for(admin))


@router.get("/ingestion/runs")
async def ingestion_runs(admin: dict = Depends(require_admin), service=Depends(get_ingestion)):
    return {"items": await service.list_runs(tenant_for(admin))}


@router.get("/ingestion/logs")
async def ingestion_logs(admin: dict = Depends(require_admin), service=Depends(get_ingestion)):
    return {"items": await service.list_logs(tenant_for(admin))}


@router.post("/ingestion", status_code=202)
async def ingest_audio(payload: AudioIngestionInput, background_tasks: BackgroundTasks,
                       admin: dict = Depends(require_admin), service=Depends(get_ingestion)):
    tenant_id = tenant_for(admin)
    folders = await service.registry.get_folders(tenant_id)
    drive_status = service.drive.status(folders)
    storage_status = service.storage.status()
    if not storage_status["ready"]:
        raise HTTPException(status_code=409, detail="R2 ingestion is blocked until backend R2 credentials and an existing bucket are configured.")
    if payload.mode != "reverify" and not drive_status["credentials_configured"]:
        raise HTTPException(status_code=409, detail="Drive ingestion is blocked until backend Drive credentials are configured.")
    if not payload.source_links and payload.mode in {"full", "incremental"} and not drive_status["ready"]:
        raise HTTPException(status_code=409, detail="Select at least one authorised Drive folder before folder ingestion.")
    background_tasks.add_task(
        service.run, tenant_id, admin, source_links=payload.source_links,
        mode=payload.mode, force=payload.force,
    )
    return {
        "status": "queued", "mode": payload.mode, "source_link_count": len(payload.source_links),
        "evidence_mode": "live", "message": "Ingestion queued; inspect the run log for actual per-file outcomes.",
    }
