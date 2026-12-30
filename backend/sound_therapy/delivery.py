"""Phase 5 secure programme delivery, listening history, and progress."""

import hashlib
import secrets
import uuid
from datetime import date, datetime, time, timedelta, timezone
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

from pymongo.errors import DuplicateKeyError

from .constants import SUPPORTED_EXTENSIONS, extension_for
from .drive import GoogleDriveAssetService
from .audio_storage import CloudflareR2Storage
from .registry import AssetRegistryService, clean

PLAYBACK_TTL_SECONDS = 120
COMPLETION_RATIO = 0.90
RATE_WINDOW_SECONDS = 300
PRE_ACTIVATION_STATES = {"pending_approval", "approved", "ready_for_activation"}


def utcnow() -> datetime:
    return datetime.now(timezone.utc)


def iso(value: datetime | None = None) -> str:
    return (value or utcnow()).isoformat()


def parse_time(value: str) -> datetime:
    parsed = datetime.fromisoformat(str(value).replace("Z", "+00:00"))
    return parsed.replace(tzinfo=timezone.utc) if parsed.tzinfo is None else parsed


class DeliveryError(ValueError):
    pass


class PlaybackError(ValueError):
    pass


class RateLimitError(ValueError):
    pass


class ProgrammeDeliveryService:
    def __init__(self, db, drive=None, storage=None):
        self.db = db
        # An explicitly injected Drive adapter is retained only for legacy fixture tests.
        # Production delivery has no Drive fallback and requires verified private R2 objects.
        self.drive = drive
        self.storage = storage or CloudflareR2Storage.from_env()
        self.registry = AssetRegistryService(db)

    async def _package(self, tenant_id: str, programme_id: str) -> dict:
        package = await self.db.personalised_programmes.find_one({
            "tenant_id": tenant_id, "programme_id": programme_id,
        })
        if not package:
            raise DeliveryError("Personalised programme not found.")
        return package

    async def _delivery(self, tenant_id: str, programme_id: str) -> dict:
        delivery = await self.db.programme_deliveries.find_one({
            "tenant_id": tenant_id, "programme_id": programme_id,
        })
        if not delivery:
            raise DeliveryError("Programme delivery state not found.")
        return delivery

    async def _desired_state(self, package: dict) -> str:
        if package.get("status") != "approved" or package.get("review_status") != "approved":
            return "pending_approval"
        issues = await self.db.programme_validation_results.count_documents({
            "tenant_id": package["tenant_id"], "programme_id": package["programme_id"],
        })
        items = await self.db.programme_playlist_items.count_documents({
            "tenant_id": package["tenant_id"], "programme_id": package["programme_id"],
        })
        schedule = await self.db.programme_listening_schedules.count_documents({
            "tenant_id": package["tenant_id"], "programme_id": package["programme_id"],
        })
        if issues or package.get("validation_status") != "complete":
            return "approved"
        if not items or not schedule or not package.get("listening_ruleset"):
            return "approved"
        if self.drive is None:
            playlist = await self.db.programme_playlist_items.find({
                "tenant_id": package["tenant_id"], "programme_id": package["programme_id"],
            }).to_list(2000)
            for item in playlist:
                asset = await self.db.audio_assets.find_one({
                    "tenant_id": package["tenant_id"], "asset_id": item["asset_id"],
                })
                if not asset or asset.get("version") != item.get("asset_version") or not asset.get("active") or asset.get("verification_status") != "verified" or asset.get("is_duplicate"):
                    return "approved"
                if asset.get("audio_validation_status") != "valid" or asset.get("storage_provider") != "r2" or asset.get("storage_status") != "verified" or not asset.get("storage_object_key") or not asset.get("sha256_checksum"):
                    return "approved"
        return "ready_for_activation"

    async def _ensure_delivery(self, package: dict) -> dict:
        tenant_id = package["tenant_id"]
        programme_id = package["programme_id"]
        desired = await self._desired_state(package)
        existing = await self.db.programme_deliveries.find_one({
            "tenant_id": tenant_id, "programme_id": programme_id,
        })
        if existing:
            if existing["lifecycle_status"] in PRE_ACTIVATION_STATES and existing["lifecycle_status"] != desired:
                await self.db.programme_deliveries.update_one(
                    {"tenant_id": tenant_id, "programme_id": programme_id},
                    {"$set": {"lifecycle_status": desired, "updated_at": iso()}},
                )
                existing["lifecycle_status"] = desired
            return existing
        now = iso()
        delivery = {
            "delivery_id": str(uuid.uuid4()), "tenant_id": tenant_id,
            "programme_id": programme_id, "customer_id": package["customer_id"],
            "lifecycle_status": desired, "start_date": None, "timezone": "UTC",
            "programme_duration_days": package["programme"]["duration_days"],
            "activated_at": None, "paused_at": None, "completed_at": None, "cancelled_at": None,
            "last_progress_percent": 0, "created_at": now, "updated_at": now,
        }
        await self.db.programme_deliveries.insert_one(delivery)
        if desired == "ready_for_activation":
            await self._notify(
                tenant_id, package["customer_id"], programme_id, "programme_available",
                f"available:{programme_id}", "Your personalised sound therapy programme is ready for activation.",
                "Your administrator-approved programme and listening schedule are now available.",
            )
        return delivery

    @staticmethod
    def _summary(package: dict, delivery: dict) -> dict:
        return {
            "programme_id": package["programme_id"], "customer_id": package["customer_id"],
            "customer_name": package["customer_name"], "programme": package["programme"],
            "track_count": package["track_count"], "total_audio_seconds": package["total_audio_seconds"],
            "lifecycle_status": delivery["lifecycle_status"], "start_date": delivery.get("start_date"),
            "timezone": delivery.get("timezone", "UTC"),
            "can_activate": delivery["lifecycle_status"] == "ready_for_activation",
            "playback_enabled": delivery["lifecycle_status"] == "active",
            "updated_at": delivery["updated_at"],
        }

    @staticmethod
    def _zone(name: str) -> ZoneInfo:
        try:
            return ZoneInfo(name)
        except (ZoneInfoNotFoundError, ValueError) as exc:
            raise DeliveryError("A valid IANA timezone is required.") from exc

    def _today(self, delivery: dict, now: datetime | None = None) -> date:
        current = now or utcnow()
        if current.tzinfo is None:
            current = current.replace(tzinfo=timezone.utc)
        return current.astimezone(self._zone(delivery.get("timezone") or "UTC")).date()

    async def _refresh_missed(self, delivery: dict, now: datetime | None = None) -> None:
        if delivery["lifecycle_status"] != "active":
            return
        today = self._today(delivery, now)
        rows = await self.db.listening_sessions.find({
            "tenant_id": delivery["tenant_id"], "programme_id": delivery["programme_id"],
            "completion_status": {"$in": ["pending", "in_progress"]},
            "scheduled_date": {"$lt": today.isoformat()},
        }).to_list(20000)
        # The lightweight test facade does not implement $lt; production MongoDB does.
        rows = [row for row in rows if row["scheduled_date"] < today.isoformat()]
        missed_dates = set()
        for row in rows:
            await self.db.listening_sessions.update_one(
                {"tenant_id": delivery["tenant_id"], "session_id": row["session_id"]},
                {"$set": {"completion_status": "missed", "missed_at": iso(now), "updated_at": iso(now)}},
            )
            missed_dates.add(row["scheduled_date"])
        for missed_date in sorted(missed_dates):
            await self._notify(
                delivery["tenant_id"], delivery["customer_id"], delivery["programme_id"], "missed_session",
                f"missed:{delivery['programme_id']}:{missed_date}", "A scheduled listening session was missed",
                f"Review your pending sessions for {missed_date}. No listening completion was fabricated.",
                now=now,
            )

    async def _progress(self, delivery: dict, now: datetime | None = None, notify: bool = True) -> dict:
        await self._refresh_missed(delivery, now)
        rows = await self.db.listening_sessions.find({
            "tenant_id": delivery["tenant_id"], "programme_id": delivery["programme_id"],
        }).to_list(20000)
        total = len(rows)
        completed = sum(row["completion_status"] == "completed" for row in rows)
        missed = sum(row["completion_status"] == "missed" for row in rows)
        pending = total - completed - missed
        percent = round(completed * 100 / total, 2) if total else 0
        today = self._today(delivery, now) if delivery.get("start_date") else None
        start = date.fromisoformat(delivery["start_date"]) if delivery.get("start_date") else None
        current_day = None
        if start and today:
            duration = int(delivery.get("programme_duration_days") or 0)
            current_day = max(0, (today - start).days + 1)
            if duration:
                current_day = min(current_day, duration)
        if total and completed == total and delivery["lifecycle_status"] == "active":
            await self.db.programme_deliveries.update_one(
                {"tenant_id": delivery["tenant_id"], "programme_id": delivery["programme_id"]},
                {"$set": {"lifecycle_status": "completed", "completed_at": iso(now), "updated_at": iso(now)}},
            )
            delivery["lifecycle_status"] = "completed"
            if notify:
                await self._notify(
                    delivery["tenant_id"], delivery["customer_id"], delivery["programme_id"], "programme_completed",
                    f"completed:{delivery['programme_id']}", "Programme completed",
                    "Every scheduled listening session has been completed.", now=now,
                )
        if notify:
            previous = float(delivery.get("last_progress_percent") or 0)
            for milestone in (25, 50, 75):
                if previous < milestone <= percent:
                    await self._notify(
                        delivery["tenant_id"], delivery["customer_id"], delivery["programme_id"], "programme_milestone",
                        f"milestone:{delivery['programme_id']}:{milestone}", f"{milestone}% programme milestone",
                        f"You have completed {completed} of {total} scheduled listening sessions.", now=now,
                    )
            if percent != previous:
                await self.db.programme_deliveries.update_one(
                    {"tenant_id": delivery["tenant_id"], "programme_id": delivery["programme_id"]},
                    {"$set": {"last_progress_percent": percent, "updated_at": iso(now)}},
                )
                delivery["last_progress_percent"] = percent
        return {
            "total_sessions": total, "completed_sessions": completed, "pending_sessions": pending,
            "missed_sessions": missed, "progress_percent": percent,
            "current_programme_day": current_day, "today": today.isoformat() if today else None,
        }

    async def admin_list(self, tenant_id: str) -> list[dict]:
        packages = await self.db.personalised_programmes.find({
            "tenant_id": tenant_id, "status": {"$ne": "superseded"},
        }).sort("created_at", -1).limit(100).to_list(100)
        output = []
        for package in packages:
            delivery = await self._ensure_delivery(package)
            progress = await self._progress(delivery) if delivery.get("start_date") else {
                "progress_percent": 0, "completed_sessions": 0, "pending_sessions": 0,
                "missed_sessions": 0, "current_programme_day": None,
            }
            output.append({**self._summary(package, delivery), "progress": progress})
        return output

    async def customer_list(self, actor: dict) -> list[dict]:
        tenant_id = str(actor.get("tenant_id") or "default")
        packages = await self.db.personalised_programmes.find({
            "tenant_id": tenant_id, "customer_id": str(actor["_id"]),
            "status": {"$ne": "superseded"},
        }).sort("created_at", -1).limit(20).to_list(20)
        output = []
        for package in packages:
            delivery = await self._ensure_delivery(package)
            summary = self._summary(package, delivery)
            summary.pop("customer_id", None)
            summary.pop("customer_name", None)
            output.append(summary)
        return output

    async def _joined(self, package: dict, delivery: dict) -> dict:
        tenant_id = package["tenant_id"]
        programme_id = package["programme_id"]
        items = await self.db.programme_playlist_items.find({
            "tenant_id": tenant_id, "programme_id": programme_id,
        }).sort("sequence", 1).to_list(2000)
        schedule = await self.db.programme_listening_schedules.find({
            "tenant_id": tenant_id, "programme_id": programme_id,
        }).sort([("day", 1), ("sequence", 1)]).to_list(20000)
        sessions = await self.db.listening_sessions.find({
            "tenant_id": tenant_id, "programme_id": programme_id,
        }).sort([("scheduled_date", 1), ("sequence", 1)]).to_list(20000)
        return package, delivery, items, schedule, sessions

    @staticmethod
    def _public_session(row: dict) -> dict:
        return {
            "session_id": row["session_id"], "schedule_id": row["schedule_id"],
            "programme_day": row["programme_day"], "scheduled_date": row["scheduled_date"],
            "sequence": row["sequence"], "item_id": row["item_id"], "track_id": row["track_id"],
            "audio_title": row["audio_title"], "category": row["category"],
            "duration_seconds": row["duration_seconds"], "instructions": row["instructions"],
            "listening_period": row["listening_period"], "completion_status": row["completion_status"],
            "actual_listening_seconds": row["actual_listening_seconds"],
            "playback_position_seconds": row["playback_position_seconds"],
            "interruption_count": row["interruption_count"], "started_at": row.get("started_at"),
            "ended_at": row.get("ended_at"), "revision": row.get("revision", 1),
        }

    async def customer_detail(self, actor: dict, programme_id: str, now: datetime | None = None) -> dict:
        tenant_id = str(actor.get("tenant_id") or "default")
        package = await self._package(tenant_id, programme_id)
        if package["customer_id"] != str(actor["_id"]):
            raise DeliveryError("Personalised programme not found.")
        delivery = await self._ensure_delivery(package)
        progress = await self._progress(delivery, now)
        package, delivery, items, schedule, sessions = await self._joined(package, delivery)
        approved = package["status"] == "approved" and package["review_status"] == "approved"
        today = progress.get("today")
        today_sessions = [row for row in sessions if row["scheduled_date"] == today]
        if delivery["lifecycle_status"] == "active" and any(row["completion_status"] != "completed" for row in today_sessions):
            await self._notify(
                tenant_id, package["customer_id"], programme_id, "daily_reminder",
                f"daily:{programme_id}:{today}", "Today's listening schedule is available",
                f"You have {len(today_sessions)} scheduled listening session(s) today.", now=now,
            )
        blockers = []
        if delivery["lifecycle_status"] == "approved":
            blockers.append("Administrator review is required: assets, schedule, or listening rules are incomplete.")
        customer_summary = self._summary(package, delivery)
        customer_summary.pop("customer_id", None)
        customer_summary.pop("customer_name", None)
        return {
            **customer_summary, "progress": progress,
            "items": [{
                "sequence": row["sequence"], "item_id": row["item_id"], "audio_title": row["audio_title"],
                "asset_id": row["asset_id"], "asset_version": row["asset_version"],
                "category": row["category"], "planet": row.get("planet"),
                "session_number": row.get("session_number"), "duration_seconds": row["duration_seconds"],
                "file_format": row["file_format"], "listening_instructions": row["listening_instructions"],
                "scheduled_listening_periods": row["scheduled_listening_periods"],
            } for row in items] if approved else [],
            "schedule": [{
                "schedule_id": row["schedule_id"], "day": row["day"], "sequence": row["sequence"],
                "audio_title": row["audio_title"], "category": row["category"],
                "listening_period": row["listening_period"], "instructions": row["instructions"],
                "duration_seconds": row["duration_seconds"],
            } for row in schedule] if approved else [],
            "sessions": [self._public_session(row) for row in sessions],
            "todays_sessions": [self._public_session(row) for row in today_sessions],
            "activation_blockers": blockers,
            "external_notifications_enabled": False,
        }

    async def admin_detail(self, tenant_id: str, programme_id: str) -> dict:
        package = await self._package(tenant_id, programme_id)
        delivery = await self._ensure_delivery(package)
        progress = await self._progress(delivery)
        package, delivery, items, schedule, sessions = await self._joined(package, delivery)
        session_ids = [row["session_id"] for row in sessions]
        events = await self.db.listening_events.find({
            "tenant_id": tenant_id, "session_id": {"$in": session_ids},
        }).sort("created_at", -1).to_list(2000) if session_ids else []
        audits = await self.db.delivery_audit_logs.find({
            "tenant_id": tenant_id, "programme_id": programme_id,
        }).sort("created_at", -1).to_list(500)
        validation = await self.db.programme_validation_results.find({
            "tenant_id": tenant_id, "programme_id": programme_id,
        }).to_list(2000)
        return {
            **self._summary(package, delivery), "source_report": package["source_report"],
            "planetary_findings": package["planetary_findings"], "progress": progress,
            "delivery": clean(delivery), "items": [clean(row) for row in items],
            "schedule": [clean(row) for row in schedule], "sessions": [clean(row) for row in sessions],
            "events": [clean(row) for row in events], "audits": [clean(row) for row in audits],
            "validation_results": [clean(row) for row in validation],
        }

    async def activate(self, actor: dict, programme_id: str, payload, now: datetime | None = None) -> dict:
        tenant_id = str(actor.get("tenant_id") or "default")
        await self.check_rate_limit(tenant_id, str(actor["_id"]), "activation", 10, now)
        package = await self._package(tenant_id, programme_id)
        if package["customer_id"] != str(actor["_id"]):
            raise DeliveryError("Personalised programme not found.")
        delivery = await self._ensure_delivery(package)
        if delivery["lifecycle_status"] == "active":
            result = await self.customer_detail(actor, programme_id, now)
            result["deduplicated"] = True
            return result
        if delivery["lifecycle_status"] == "paused":
            raise DeliveryError("An administrator must resume this paused programme.")
        if delivery["lifecycle_status"] in {"completed", "cancelled"}:
            raise DeliveryError("A completed or cancelled programme cannot be activated again.")
        if delivery["lifecycle_status"] != "ready_for_activation":
            raise DeliveryError("Programme approval, complete assets, and a complete listening schedule are required.")
        zone = self._zone(payload.timezone)
        start = payload.start_date
        schedule = await self.db.programme_listening_schedules.find({
            "tenant_id": tenant_id, "programme_id": programme_id,
        }).sort([("day", 1), ("sequence", 1)]).to_list(20000)
        if not schedule:
            raise DeliveryError("The approved listening schedule is empty.")
        playlist_items = await self.db.programme_playlist_items.find({
            "tenant_id": tenant_id, "programme_id": programme_id,
        }).to_list(2000)
        track_by_item = {row["item_id"]: row["asset_id"] for row in playlist_items}
        now_iso = iso(now)
        for row in schedule:
            scheduled_date = (start + timedelta(days=row["day"] - 1)).isoformat()
            try:
                await self.db.listening_sessions.insert_one({
                    "session_id": str(uuid.uuid4()), "tenant_id": tenant_id,
                    "customer_id": package["customer_id"], "programme_id": programme_id,
                    "schedule_id": row["schedule_id"], "item_id": row["item_id"],
                    "track_id": track_by_item[row["item_id"]],
                    "programme_day": row["day"], "scheduled_date": scheduled_date,
                    "sequence": row["sequence"], "audio_title": row["audio_title"],
                    "category": row["category"], "duration_seconds": row["duration_seconds"],
                    "instructions": row["instructions"], "listening_period": row["listening_period"],
                    "completion_status": "pending", "actual_listening_seconds": 0,
                    "playback_position_seconds": 0, "interruption_count": 0,
                    "started_at": None, "ended_at": None, "missed_at": None,
                    "revision": 1, "created_at": now_iso, "updated_at": now_iso,
                })
            except DuplicateKeyError:
                continue
        await self.db.programme_deliveries.update_one(
            {"tenant_id": tenant_id, "programme_id": programme_id},
            {"$set": {
                "lifecycle_status": "active", "start_date": start.isoformat(),
                "timezone": str(zone.key), "programme_duration_days": package["programme"]["duration_days"],
                "activated_at": now_iso, "updated_at": now_iso,
            }},
        )
        await self._notify(
            tenant_id, package["customer_id"], programme_id, "programme_activated",
            f"activated:{programme_id}", "Your sound therapy programme is active",
            f"Your approved schedule begins on {start.isoformat()} ({zone.key}).", now=now,
        )
        await self._audit(
            tenant_id, programme_id, actor, "programme_activated",
            f"Customer selected start {start.isoformat()} and timezone {zone.key}",
            after={"start_date": start.isoformat(), "timezone": zone.key}, now=now,
        )
        result = await self.customer_detail(actor, programme_id, now)
        result["deduplicated"] = False
        return result

    async def check_rate_limit(self, tenant_id: str, customer_id: str, action: str,
                               limit: int, now: datetime | None = None) -> None:
        current = now or utcnow()
        if current.tzinfo is None:
            current = current.replace(tzinfo=timezone.utc)
        window = int(current.timestamp()) // RATE_WINDOW_SECONDS
        rate_key = f"{tenant_id}:{customer_id}:{action}:{window}"
        row = await self.db.delivery_rate_limits.find_one({"rate_key": rate_key})
        if row and int(row.get("count", 0)) >= limit:
            raise RateLimitError("Too many delivery requests. Please retry shortly.")
        if row:
            await self.db.delivery_rate_limits.update_one(
                {"rate_key": rate_key}, {"$inc": {"count": 1}, "$set": {"updated_at": iso(current)}},
            )
        else:
            try:
                await self.db.delivery_rate_limits.insert_one({
                    "rate_key": rate_key, "tenant_id": tenant_id, "customer_id": customer_id,
                    "action": action, "count": 1,
                    "expires_at": datetime.fromtimestamp((window + 1) * RATE_WINDOW_SECONDS, timezone.utc),
                    "created_at": iso(current), "updated_at": iso(current),
                })
            except DuplicateKeyError:
                await self.db.delivery_rate_limits.update_one(
                    {"rate_key": rate_key}, {"$inc": {"count": 1}, "$set": {"updated_at": iso(current)}},
                )

    async def _playback_parts(self, tenant_id: str, customer_id: str, programme_id: str,
                              session_id: str, now: datetime | None = None):
        delivery = await self._delivery(tenant_id, programme_id)
        if delivery["lifecycle_status"] != "active":
            raise PlaybackError("Programme playback is not active.")
        session = await self.db.listening_sessions.find_one({
            "tenant_id": tenant_id, "customer_id": customer_id,
            "programme_id": programme_id, "session_id": session_id,
        })
        if not session:
            raise PlaybackError("Scheduled listening session not found.")
        if session["scheduled_date"] > self._today(delivery, now).isoformat():
            raise PlaybackError("Future scheduled sessions cannot be played early.")
        item = await self.db.programme_playlist_items.find_one({
            "tenant_id": tenant_id, "programme_id": programme_id, "item_id": session["item_id"],
        })
        if not item:
            raise PlaybackError("The approved playlist item is unavailable.")
        asset = await self.registry.get_asset(tenant_id, item["asset_id"])
        if not asset:
            raise PlaybackError("The approved registry asset is unavailable.")
        if asset.get("version") != item["asset_version"]:
            raise PlaybackError("The asset version changed; administrator regeneration and approval are required.")
        if not asset.get("active") or asset.get("verification_status") != "verified" or asset.get("is_duplicate"):
            raise PlaybackError("The approved asset is not currently available for delivery.")
        if self.drive is None:
            if asset.get("audio_validation_status") != "valid" or asset.get("storage_provider") != "r2" or asset.get("storage_status") != "verified" or not asset.get("storage_object_key") or not asset.get("sha256_checksum"):
                raise PlaybackError("The approved asset has no verified private R2 recording.")
        elif not asset.get("google_drive_file_id"):
            raise PlaybackError("The private asset locator is unavailable.")
        if extension_for(asset.get("filename", ""), asset.get("mime_type", "")) not in SUPPORTED_EXTENSIONS:
            raise PlaybackError("Only approved MP3 and WAV assets are supported.")
        return delivery, session, item, asset

    async def issue_playback(self, actor: dict, programme_id: str, payload,
                             now: datetime | None = None) -> dict:
        tenant_id = str(actor.get("tenant_id") or "default")
        customer_id = str(actor["_id"])
        await self.check_rate_limit(tenant_id, customer_id, "playback_grant", 30, now)
        delivery, session, item, asset = await self._playback_parts(
            tenant_id, customer_id, programme_id, payload.session_id, now,
        )
        token = secrets.token_urlsafe(32)
        token_hash = hashlib.sha256(token.encode()).hexdigest()
        created = now or utcnow()
        expires = created + timedelta(seconds=PLAYBACK_TTL_SECONDS)
        await self.db.playback_grants.insert_one({
            "grant_id": str(uuid.uuid4()), "tenant_id": tenant_id, "customer_id": customer_id,
            "programme_id": programme_id, "session_id": session["session_id"],
            "item_id": item["item_id"], "asset_id": item["asset_id"],
            "asset_version": item["asset_version"], "token_hash": token_hash,
            "created_at": iso(created), "expires_at": iso(expires), "last_used_at": None,
        })
        return {
            "playback_url": f"/api/sound-therapy/playback/{token}",
            "expires_at": iso(expires), "expires_in_seconds": PLAYBACK_TTL_SECONDS,
            "session_id": session["session_id"], "duration_seconds": item["duration_seconds"],
        }

    async def playback_content(self, token: str, now: datetime | None = None) -> tuple[bytes, str, str]:
        if not token or len(token) < 20 or len(token) > 200:
            raise PlaybackError("Invalid or expired playback access.")
        token_hash = hashlib.sha256(token.encode()).hexdigest()
        grant = await self.db.playback_grants.find_one({"token_hash": token_hash})
        current = now or utcnow()
        if not grant or parse_time(grant["expires_at"]) <= current:
            raise PlaybackError("Invalid or expired playback access.")
        await self.check_rate_limit(
            grant["tenant_id"], grant["customer_id"], "audio_delivery", 120, now,
        )
        _, _, _, asset = await self._playback_parts(
            grant["tenant_id"], grant["customer_id"], grant["programme_id"], grant["session_id"], now,
        )
        if asset["asset_id"] != grant["asset_id"] or asset["version"] != grant["asset_version"]:
            raise PlaybackError("The playback grant no longer matches the approved asset.")
        await self.db.playback_grants.update_one(
            {"token_hash": token_hash}, {"$set": {"last_used_at": iso(current)}},
        )
        if self.drive is not None:
            return await self.drive.download_for_delivery(asset["google_drive_file_id"])
        if asset.get("storage_object_key"):
            return await self.storage.download(
                asset["storage_object_key"], expected_sha256=asset.get("sha256_checksum"),
            )
        raise PlaybackError("Verified private R2 playback is unavailable for this asset.")

    async def record_event(self, actor: dict, programme_id: str, payload,
                           now: datetime | None = None) -> dict:
        tenant_id = str(actor.get("tenant_id") or "default")
        customer_id = str(actor["_id"])
        await self.check_rate_limit(tenant_id, customer_id, "listening_event", 240, now)
        delivery = await self._delivery(tenant_id, programme_id)
        if delivery["customer_id"] != customer_id or delivery["lifecycle_status"] != "active":
            raise DeliveryError("Listening events require an active owned programme.")
        duplicate = await self.db.listening_events.find_one({
            "tenant_id": tenant_id, "customer_id": customer_id, "event_id": payload.event_id,
        })
        if duplicate:
            session = await self.db.listening_sessions.find_one({
                "tenant_id": tenant_id, "session_id": duplicate["session_id"],
            })
            progress = await self._progress(delivery, now, notify=False)
            return {
                "session": self._public_session(session), "progress": progress,
                "completion_accepted": duplicate["completion_status"] == "completed",
                "deduplicated": True, "lifecycle_status": delivery["lifecycle_status"],
            }
        session = await self.db.listening_sessions.find_one({
            "tenant_id": tenant_id, "customer_id": customer_id,
            "programme_id": programme_id, "session_id": payload.session_id,
        })
        if not session:
            raise DeliveryError("Scheduled listening session not found.")
        if session["scheduled_date"] > self._today(delivery, now).isoformat():
            raise DeliveryError("Future listening sessions cannot be recorded early.")
        item = await self.db.programme_playlist_items.find_one({
            "tenant_id": tenant_id, "programme_id": programme_id, "item_id": session["item_id"],
        })
        if not item:
            raise DeliveryError("The approved playlist item is unavailable.")
        duration = float(item["duration_seconds"])
        if payload.position_seconds > duration + 0.25:
            raise DeliveryError("Playback position exceeds the approved track duration.")
        already_completed = session["completion_status"] == "completed"
        delta = 0 if already_completed else float(payload.listened_delta_seconds)
        actual = round(float(session.get("actual_listening_seconds") or 0) + delta, 3)
        position = float(payload.position_seconds)
        completion_accepted = bool(
            not already_completed and payload.event_type == "complete"
            and actual >= duration * COMPLETION_RATIO
            and position >= duration * COMPLETION_RATIO
        )
        if already_completed:
            status = "completed"
        elif completion_accepted:
            status = "completed"
        elif payload.event_type in {"start", "progress", "pause", "interrupted", "complete"}:
            status = "in_progress"
        else:
            status = session["completion_status"]
        now_iso = iso(now)
        updates = {
            "completion_status": status, "actual_listening_seconds": actual,
            "playback_position_seconds": position, "updated_at": now_iso,
        }
        if not session.get("started_at"):
            updates["started_at"] = now_iso
        if payload.event_type in {"pause", "interrupted", "complete"}:
            updates["ended_at"] = now_iso
        if payload.event_type == "interrupted" and not already_completed:
            updates["interruption_count"] = int(session.get("interruption_count") or 0) + 1
        event = {
            "event_record_id": str(uuid.uuid4()), "event_id": payload.event_id,
            "tenant_id": tenant_id, "customer_id": customer_id, "programme_id": programme_id,
            "session_id": session["session_id"], "item_id": session["item_id"],
            "track_id": session["track_id"], "session_date": session["scheduled_date"],
            "event_type": payload.event_type, "position_seconds": position,
            "listened_delta_seconds": delta, "actual_listening_seconds": actual,
            "before_status": session["completion_status"], "completion_status": status,
            "completion_accepted": completion_accepted,
            "interrupted": payload.event_type == "interrupted",
            "ignored_repeated_completion": already_completed,
            "created_at": now_iso,
        }
        try:
            await self.db.listening_events.insert_one(event)
        except DuplicateKeyError:
            progress = await self._progress(delivery, now, notify=False)
            return {
                "session": self._public_session(session), "progress": progress,
                "completion_accepted": False, "deduplicated": True,
                "lifecycle_status": delivery["lifecycle_status"],
            }
        await self.db.listening_sessions.update_one(
            {"tenant_id": tenant_id, "session_id": session["session_id"]}, {"$set": updates},
        )
        updated = {**session, **updates}
        progress = await self._progress(delivery, now)
        current_delivery = await self._delivery(tenant_id, programme_id)
        return {
            "session": self._public_session(updated), "progress": progress,
            "completion_accepted": completion_accepted, "deduplicated": False,
            "lifecycle_status": current_delivery["lifecycle_status"],
        }

    async def change_status(self, tenant_id: str, programme_id: str, payload,
                            admin: dict, now: datetime | None = None) -> dict:
        delivery = await self._delivery(tenant_id, programme_id)
        current = delivery["lifecycle_status"]
        expected = {"pause": "active", "resume": "paused"}
        if payload.action in expected and current != expected[payload.action]:
            raise DeliveryError(f"Only {expected[payload.action]} programmes can be {payload.action}d.")
        if payload.action == "cancel" and current in {"completed", "cancelled"}:
            raise DeliveryError("A completed or cancelled programme cannot be cancelled.")
        status = {"pause": "paused", "resume": "active", "cancel": "cancelled"}[payload.action]
        now_iso = iso(now)
        updates = {"lifecycle_status": status, "updated_at": now_iso}
        if payload.action == "pause":
            updates["paused_at"] = now_iso
        elif payload.action == "resume":
            updates["resumed_at"] = now_iso
        else:
            updates["cancelled_at"] = now_iso
        await self.db.programme_deliveries.update_one(
            {"tenant_id": tenant_id, "programme_id": programme_id}, {"$set": updates},
        )
        await self._audit(
            tenant_id, programme_id, admin, f"programme_{payload.action}d", payload.reason,
            before={"lifecycle_status": current}, after={"lifecycle_status": status}, now=now,
        )
        await self._notify(
            tenant_id, delivery["customer_id"], programme_id, "programme_status",
            f"status:{programme_id}:{status}:{now_iso}", f"Programme {status}",
            f"Programme access is now {status}. Reason: {payload.reason.strip()}", now=now,
        )
        return await self.admin_detail(tenant_id, programme_id)

    async def correct_session(self, tenant_id: str, session_id: str, payload,
                              admin: dict, now: datetime | None = None) -> dict:
        session = await self.db.listening_sessions.find_one({
            "tenant_id": tenant_id, "session_id": session_id,
        })
        if not session:
            raise DeliveryError("Listening session not found.")
        if payload.actual_listening_seconds > session["duration_seconds"] * 10:
            raise DeliveryError("Corrected listening duration is outside the permitted documentation range.")
        if payload.playback_position_seconds > session["duration_seconds"] + 0.25:
            raise DeliveryError("Corrected playback position exceeds the track duration.")
        now_iso = iso(now)
        before = {
            "completion_status": session["completion_status"],
            "actual_listening_seconds": session["actual_listening_seconds"],
            "playback_position_seconds": session["playback_position_seconds"],
            "revision": session.get("revision", 1),
        }
        after = {
            "completion_status": payload.completion_status,
            "actual_listening_seconds": payload.actual_listening_seconds,
            "playback_position_seconds": payload.playback_position_seconds,
            "revision": before["revision"] + 1,
        }
        # Append-only correction evidence; historical listening events are never rewritten.
        await self.db.listening_events.insert_one({
            "event_record_id": str(uuid.uuid4()), "event_id": f"admin-{uuid.uuid4()}",
            "tenant_id": tenant_id, "customer_id": session["customer_id"],
            "programme_id": session["programme_id"], "session_id": session_id,
            "item_id": session["item_id"], "track_id": session["track_id"],
            "session_date": session["scheduled_date"], "event_type": "admin_correction",
            "position_seconds": payload.playback_position_seconds,
            "listened_delta_seconds": 0,
            "actual_listening_seconds": payload.actual_listening_seconds,
            "before_status": before["completion_status"], "completion_status": after["completion_status"],
            "completion_accepted": payload.completion_status == "completed",
            "interrupted": False, "admin_id": str(admin.get("_id") or admin.get("id") or ""),
            "reason": payload.reason.strip(), "before": before, "after": after, "created_at": now_iso,
        })
        await self.db.listening_sessions.update_one(
            {"tenant_id": tenant_id, "session_id": session_id},
            {"$set": {
                **after, "corrected_at": now_iso, "correction_reason": payload.reason.strip(),
                "corrected_by": str(admin.get("_id") or admin.get("id") or ""),
                "updated_at": now_iso,
                **({"ended_at": now_iso} if payload.completion_status == "completed" else {}),
            }},
        )
        await self._audit(
            tenant_id, session["programme_id"], admin, "listening_session_corrected", payload.reason,
            before=before, after=after, now=now,
        )
        delivery = await self._delivery(tenant_id, session["programme_id"])
        await self._progress(delivery, now)
        return await self.admin_detail(tenant_id, session["programme_id"])

    @staticmethod
    def _default_preferences() -> dict:
        return {
            "in_app_enabled": True, "daily_reminders": True, "missed_sessions": True,
            "milestones": True, "completion": True, "external_dispatch_enabled": False,
        }

    async def get_preferences(self, actor: dict) -> dict:
        tenant_id = str(actor.get("tenant_id") or "default")
        row = await self.db.notification_preferences.find_one({
            "tenant_id": tenant_id, "customer_id": str(actor["_id"]),
        })
        values = clean(row) if row else {}
        defaults = self._default_preferences()
        return {key: values.get(key, default) for key, default in defaults.items()}

    async def save_preferences(self, actor: dict, payload) -> dict:
        tenant_id = str(actor.get("tenant_id") or "default")
        values = payload.model_dump()
        await self.db.notification_preferences.update_one(
            {"tenant_id": tenant_id, "customer_id": str(actor["_id"])},
            {"$set": {**values, "updated_at": iso()},
             "$setOnInsert": {"preference_id": str(uuid.uuid4()), "created_at": iso()}},
            upsert=True,
        )
        return await self.get_preferences(actor)

    async def _notify(self, tenant_id: str, customer_id: str, programme_id: str,
                      notification_type: str, key: str, title: str, message: str,
                      now: datetime | None = None) -> None:
        preferences = await self.db.notification_preferences.find_one({
            "tenant_id": tenant_id, "customer_id": customer_id,
        }) or self._default_preferences()
        preference_key = {
            "daily_reminder": "daily_reminders", "missed_session": "missed_sessions",
            "programme_milestone": "milestones", "programme_completed": "completion",
        }.get(notification_type)
        if not preferences.get("in_app_enabled", True):
            return
        if preference_key and not preferences.get(preference_key, True):
            return
        existing = await self.db.programme_notifications.find_one({
            "tenant_id": tenant_id, "customer_id": customer_id, "notification_key": key,
        })
        if existing:
            return
        try:
            await self.db.programme_notifications.insert_one({
                "notification_id": str(uuid.uuid4()), "notification_key": key,
                "tenant_id": tenant_id, "customer_id": customer_id, "programme_id": programme_id,
                "type": notification_type, "title": title, "message": message,
                "read_at": None, "created_at": iso(now), "external_dispatch": None,
            })
        except DuplicateKeyError:
            pass

    async def notifications(self, actor: dict) -> list[dict]:
        rows = await self.db.programme_notifications.find({
            "tenant_id": str(actor.get("tenant_id") or "default"),
            "customer_id": str(actor["_id"]),
        }).sort("created_at", -1).limit(100).to_list(100)
        return [{
            "notification_id": row["notification_id"], "programme_id": row["programme_id"],
            "type": row["type"], "title": row["title"], "message": row["message"],
            "read_at": row.get("read_at"), "created_at": row["created_at"],
        } for row in rows]

    async def mark_notification_read(self, actor: dict, payload) -> dict:
        tenant_id = str(actor.get("tenant_id") or "default")
        row = await self.db.programme_notifications.find_one({
            "tenant_id": tenant_id, "customer_id": str(actor["_id"]),
            "notification_id": payload.notification_id,
        })
        if not row:
            raise DeliveryError("Notification not found.")
        deduplicated = bool(row.get("read_at"))
        if not deduplicated:
            await self.db.programme_notifications.update_one(
                {"tenant_id": tenant_id, "notification_id": payload.notification_id},
                {"$set": {"read_at": iso()}},
            )
        return {"notification_id": payload.notification_id, "read": True, "deduplicated": deduplicated}

    async def _audit(self, tenant_id: str, programme_id: str, actor: dict,
                     action: str, reason: str, before: dict | None = None,
                     after: dict | None = None, now: datetime | None = None) -> None:
        await self.db.delivery_audit_logs.insert_one({
            "audit_id": str(uuid.uuid4()), "tenant_id": tenant_id, "programme_id": programme_id,
            "actor_id": str(actor.get("_id") or actor.get("id") or ""),
            "actor_email": actor.get("email", ""), "action": action, "reason": reason,
            "before": before or {}, "after": after or {}, "created_at": iso(now),
        })
