"""Private Google Drive provider using the official Google Drive API.

Credentials are read lazily from backend environment configuration only. No
credential value, OAuth token, or service-account payload is returned by this module.
"""

import asyncio
import io
import json
import os
import re
from pathlib import Path

from google.oauth2 import service_account
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError
from googleapiclient.http import MediaIoBaseDownload

from .constants import extension_for

SCOPES = ("https://www.googleapis.com/auth/drive.readonly",)
FOLDER_MIME = "application/vnd.google-apps.folder"
FILE_FIELDS = (
    "id,name,mimeType,parents,size,md5Checksum,version,modifiedTime,createdTime,trashed,"
    "capabilities{canDownload}"
)
MAX_PREVIEW_BYTES = 40 * 1024 * 1024
MAX_DELIVERY_BYTES = 200 * 1024 * 1024


class DriveNotConfigured(RuntimeError):
    pass


class DriveFileMissing(RuntimeError):
    pass


class DriveRequestError(RuntimeError):
    pass


def safe_error(exc: Exception) -> str:
    """Keep useful provider errors while removing common credential material."""
    text = str(exc)
    key = r"(?:access_token|authorization|refresh_token|private_key|client_secret)"
    # Redact both quoted JSON values and unquoted key=value/provider messages.
    text = re.sub(rf"(?i)([\"']?{key}[\"']?\s*[:=]\s*)([\"'])(.*?)\2",
                  r"\1\2<redacted>\2", text)
    text = re.sub(rf"(?i)([\"']?{key}[\"']?\s*[:=]\s*)[^\s,}}]+",
                  r"\1<redacted>", text)
    text = re.sub(r"(?i)Bearer\s+[A-Za-z0-9._~+/-]+", "Bearer <redacted>", text)
    return text[:500] or exc.__class__.__name__


class GoogleDriveAssetService:
    def __init__(self, *, service_account_file: str | None = None,
                 service_account_json: str | None = None):
        self.service_account_file = service_account_file or os.environ.get("GOOGLE_DRIVE_SERVICE_ACCOUNT_FILE")
        self.service_account_json = service_account_json or os.environ.get("GOOGLE_DRIVE_SERVICE_ACCOUNT_JSON")
        self._client = None

    @classmethod
    def from_env(cls):
        return cls()

    def status(self, folder_ids: list[str]) -> dict:
        credentials_configured = bool(self.service_account_file or self.service_account_json)
        return {
            "provider": "google_drive", "authentication": "service_account",
            "credentials_configured": credentials_configured,
            "folders_configured": bool(folder_ids), "folder_count": len(folder_ids),
            "ready": credentials_configured and bool(folder_ids),
            "read_only": True, "real_sync_tested": False,
        }

    def _credentials(self):
        if self.service_account_file:
            path = Path(self.service_account_file)
            if not path.is_file():
                raise DriveNotConfigured("The configured Drive credential file is unavailable.")
            return service_account.Credentials.from_service_account_file(str(path), scopes=SCOPES)
        if self.service_account_json:
            try:
                info = json.loads(self.service_account_json)
            except json.JSONDecodeError as exc:
                raise DriveNotConfigured("Drive credential JSON is invalid.") from exc
            return service_account.Credentials.from_service_account_info(info, scopes=SCOPES)
        raise DriveNotConfigured("Drive service-account credentials are not configured.")

    def _get_client(self):
        if self._client is None:
            self._client = build("drive", "v3", credentials=self._credentials(), cache_discovery=False)
        return self._client

    async def _execute(self, request):
        try:
            return await asyncio.to_thread(request.execute)
        except HttpError as exc:
            if getattr(exc.resp, "status", None) == 404:
                raise DriveFileMissing("The Drive file or folder was not found or is not authorised.") from exc
            raise DriveRequestError(safe_error(exc)) from exc
        except Exception as exc:
            raise DriveRequestError(safe_error(exc)) from exc

    async def validate_folder(self, folder_id: str) -> dict:
        request = self._get_client().files().get(
            fileId=folder_id, fields="id,name,mimeType,trashed", supportsAllDrives=True,
        )
        folder = await self._execute(request)
        if folder.get("trashed") or folder.get("mimeType") != FOLDER_MIME:
            raise DriveRequestError("The selected Drive location is not an available folder.")
        return folder

    async def _list_page(self, folder_id: str, page_token: str | None = None):
        request = self._get_client().files().list(
            q=f"'{folder_id}' in parents and trashed = false",
            fields=f"nextPageToken,files({FILE_FIELDS})",
            pageSize=100, pageToken=page_token,
            supportsAllDrives=True, includeItemsFromAllDrives=True,
        )
        return await self._execute(request)

    async def discover(self, folder_ids: list[str]) -> list[dict]:
        """Recursively discover MP3/WAV files with no filename-based mapping."""
        if not folder_ids:
            raise DriveNotConfigured("Select at least one authorised Drive folder.")
        discovered = []
        for root_id in folder_ids:
            root = await self.validate_folder(root_id)
            queue = [(root_id, root.get("name") or "Drive")]
            visited = set()
            while queue:
                folder_id, path = queue.pop(0)
                if folder_id in visited:
                    continue
                visited.add(folder_id)
                if len(visited) > 500 or len(discovered) > 5000:
                    raise DriveRequestError("Drive discovery safety limit reached; narrow the selected folders.")
                token = None
                while True:
                    page = await self._list_page(folder_id, token)
                    for item in page.get("files", []):
                        if item.get("mimeType") == FOLDER_MIME:
                            queue.append((item["id"], f"{path}/{item.get('name', 'Folder')}"))
                            continue
                        extension = extension_for(item.get("name", ""), item.get("mimeType", ""))
                        if not extension:
                            continue
                        discovered.append({
                            **item, "file_extension": extension,
                            "folder_id": folder_id, "folder_path": path,
                            "root_folder_id": root_id,
                        })
                    token = page.get("nextPageToken")
                    if not token:
                        break
        return discovered

    async def verify(self, file_id: str) -> dict:
        request = self._get_client().files().get(
            fileId=file_id, fields=FILE_FIELDS, supportsAllDrives=True,
        )
        metadata = await self._execute(request)
        if metadata.get("trashed"):
            raise DriveFileMissing("The Drive file is in trash.")
        if metadata.get("capabilities", {}).get("canDownload") is False:
            raise DriveRequestError("The authorised Drive identity is not permitted to download this file.")
        if not extension_for(metadata.get("name", ""), metadata.get("mimeType", "")):
            raise DriveRequestError("The Drive file is not a supported MP3/WAV asset.")
        return metadata

    async def download_to_path(self, file_id: str, destination, *, max_bytes: int = MAX_DELIVERY_BYTES,
                               attempts: int = 3) -> dict:
        """Download through the official resumable media client with retry-safe .part recovery."""
        metadata = await self.verify(file_id)
        expected_size = int(metadata.get("size") or 0)
        if expected_size > max_bytes:
            raise DriveRequestError("The Drive audio exceeds the configured ingestion size limit.")
        destination = Path(destination)
        destination.parent.mkdir(parents=True, exist_ok=True)
        partial = destination.with_name(destination.name + ".part")
        last_error = None
        for attempt in range(max(1, attempts)):
            offset = partial.stat().st_size if partial.exists() else 0
            if expected_size and offset > expected_size:
                partial.unlink()
                offset = 0
            request = self._get_client().files().get_media(fileId=file_id, supportsAllDrives=True)
            if offset:
                request.headers["Range"] = f"bytes={offset}-"
            try:
                def download():
                    mode = "ab" if offset else "wb"
                    with partial.open(mode) as handle:
                        downloader = MediaIoBaseDownload(handle, request, chunksize=1024 * 1024)
                        done = False
                        while not done:
                            _, done = downloader.next_chunk()
                await asyncio.to_thread(download)
            except Exception as exc:
                last_error = exc
                continue
            actual_size = partial.stat().st_size if partial.exists() else 0
            if actual_size and (not expected_size or actual_size == expected_size):
                partial.replace(destination)
                return metadata
            # A provider may ignore a Range request. Discard that response and retry cleanly.
            if expected_size and actual_size > expected_size and partial.exists():
                partial.unlink()
        if partial.exists() and expected_size and partial.stat().st_size > expected_size:
            partial.unlink()
        raise DriveRequestError(
            "The Drive audio download was incomplete after retry handling."
            if last_error is None else f"Drive audio download failed safely: {safe_error(last_error)}"
        )

    async def preview(self, file_id: str) -> tuple[bytes, str, str]:
        """Admin-only audio preview; this is not customer delivery."""
        metadata = await self.verify(file_id)
        size = int(metadata.get("size") or 0)
        if size > MAX_PREVIEW_BYTES:
            raise DriveRequestError("Preview is limited to files under 40 MB.")
        request = self._get_client().files().get_media(fileId=file_id, supportsAllDrives=True)
        buffer = io.BytesIO()
        downloader = MediaIoBaseDownload(buffer, request, chunksize=1024 * 1024)

        def download():
            done = False
            while not done:
                _, done = downloader.next_chunk()
            return buffer.getvalue()

        try:
            content = await asyncio.to_thread(download)
        except Exception as exc:
            raise DriveRequestError(safe_error(exc)) from exc
        if len(content) > MAX_PREVIEW_BYTES:
            raise DriveRequestError("Preview exceeded the 40 MB safety limit.")
        return content, metadata.get("mimeType") or "application/octet-stream", metadata.get("name") or "audio"

    async def download_for_delivery(self, file_id: str) -> tuple[bytes, str, str]:
        """Backend-only authorised delivery; callers must validate a playback grant first."""
        metadata = await self.verify(file_id)
        size = int(metadata.get("size") or 0)
        if size > MAX_DELIVERY_BYTES:
            raise DriveRequestError("Delivery is limited to files under 200 MB in this phase.")
        request = self._get_client().files().get_media(fileId=file_id, supportsAllDrives=True)
        buffer = io.BytesIO()
        downloader = MediaIoBaseDownload(buffer, request, chunksize=1024 * 1024)

        def download():
            done = False
            while not done:
                _, done = downloader.next_chunk()
            return buffer.getvalue()

        try:
            content = await asyncio.to_thread(download)
        except Exception as exc:
            raise DriveRequestError(safe_error(exc)) from exc
        if len(content) > MAX_DELIVERY_BYTES:
            raise DriveRequestError("Delivery exceeded the 200 MB safety limit.")
        return content, metadata.get("mimeType") or "application/octet-stream", metadata.get("name") or "audio"
