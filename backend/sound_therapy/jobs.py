"""Durable Drive-sync job records and a small recoverable worker.

The API enqueues work and FastAPI runs it in the background. Pending records can
also be drained after restart with `python3 -m sound_therapy.jobs --once`.
"""

import argparse
import asyncio
import uuid
from datetime import datetime, timezone

from .drive import GoogleDriveAssetService, safe_error
from .registry import AssetRegistryService


def utcnow() -> str:
    return datetime.now(timezone.utc).isoformat()


async def enqueue_drive_sync(db, tenant_id: str, admin: dict) -> dict:
    existing = await db.automation_jobs.find_one({
        "tenant_id": tenant_id, "type": "google_drive_sync",
        "status": {"$in": ["pending", "running"]},
    })
    if existing:
        return {"job_id": existing["job_id"], "status": existing["status"], "deduplicated": True}
    job = {
        "job_id": str(uuid.uuid4()), "tenant_id": tenant_id, "type": "google_drive_sync",
        "status": "pending", "attempts": 0, "created_at": utcnow(), "updated_at": utcnow(),
        "requested_by": str(admin.get("_id") or admin.get("id") or ""),
        "requested_by_email": admin.get("email", ""), "last_error": None,
    }
    await db.automation_jobs.insert_one(job)
    return {"job_id": job["job_id"], "status": "pending", "deduplicated": False}


async def run_drive_sync_job(job_id: str) -> None:
    from db import db

    job = await db.automation_jobs.find_one({"job_id": job_id, "type": "google_drive_sync"})
    if not job or job.get("status") not in {"pending", "running"}:
        return
    tenant_id = job["tenant_id"]
    admin = {"_id": job.get("requested_by"), "email": job.get("requested_by_email", "")}
    registry = AssetRegistryService(db)
    drive = GoogleDriveAssetService.from_env()
    sync = None
    await db.automation_jobs.update_one(
        {"job_id": job_id},
        {"$set": {"status": "running", "updated_at": utcnow()}, "$inc": {"attempts": 1}},
    )
    try:
        folder_ids = await registry.get_folders(tenant_id)
        if not folder_ids:
            raise RuntimeError("No authorised Drive folders are selected.")
        sync = await registry.start_sync(tenant_id, admin, folder_ids)
        discovered = await drive.discover(folder_ids)
        created = updated = 0
        seen = set()
        for metadata in discovered:
            outcome = await registry.upsert_discovered(tenant_id, metadata, sync["sync_id"])
            created += int(outcome == "created")
            updated += int(outcome == "updated")
            seen.add(metadata["id"])
        missing = await registry.mark_missing_unseen(tenant_id, folder_ids, seen, sync["sync_id"])
        duplicates = await registry.refresh_duplicates(tenant_id)
        counts = {"discovered": len(discovered), "created": created, "updated": updated,
                  "missing": missing, "duplicates": duplicates}
        await registry.finish_sync(tenant_id, sync["sync_id"], status="completed", counts=counts)
        await db.automation_jobs.update_one(
            {"job_id": job_id}, {"$set": {"status": "completed", "updated_at": utcnow(),
                                          "sync_id": sync["sync_id"], "last_error": None}},
        )
    except Exception as exc:
        error = safe_error(exc)
        if sync:
            await registry.finish_sync(tenant_id, sync["sync_id"], status="failed", errors=[error])
        await db.automation_jobs.update_one(
            {"job_id": job_id}, {"$set": {"status": "failed", "updated_at": utcnow(), "last_error": error}},
        )


async def process_pending_jobs() -> int:
    from db import db

    jobs = await db.automation_jobs.find({"type": "google_drive_sync", "status": "pending"}).sort(
        "created_at", 1
    ).limit(20).to_list(20)
    for job in jobs:
        await run_drive_sync_job(job["job_id"])
    return len(jobs)


async def worker(once: bool = False) -> None:
    while True:
        await process_pending_jobs()
        if once:
            return
        await asyncio.sleep(5)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Process pending VoiceMatrix Drive sync jobs")
    parser.add_argument("--once", action="store_true")
    args = parser.parse_args()
    asyncio.run(worker(args.once))
