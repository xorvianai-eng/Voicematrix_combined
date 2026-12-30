"""Private Cloudflare R2 storage through its S3-compatible API.

Only backend environment credentials are accepted. Object keys are permanent and
Asset-ID based; this module never creates buckets or public URLs.
"""

import base64
import hashlib
import os
import re

import boto3
from botocore.config import Config
from botocore.exceptions import BotoCoreError, ClientError


class StorageError(RuntimeError):
    pass


class StorageNotConfigured(StorageError):
    pass


class StorageVerificationError(StorageError):
    pass


def _safe_error(exc: Exception) -> str:
    text = str(exc)
    text = re.sub(r"(?i)(aws_secret_access_key|authorization|token|secret|credential)(\s*[:=]\s*)\S+", r"\1\2<redacted>", text)
    return text[:400] or exc.__class__.__name__


def sha256_file(path) -> str:
    digest = hashlib.sha256()
    with open(path, "rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


class CloudflareR2Storage:
    def __init__(self, *, account_id=None, access_key_id=None, secret_access_key=None,
                 bucket=None, endpoint_url=None, prefix=None, client=None):
        self.account_id = account_id or os.environ.get("R2_ACCOUNT_ID")
        self.access_key_id = access_key_id or os.environ.get("R2_ACCESS_KEY_ID")
        self.secret_access_key = secret_access_key or os.environ.get("R2_SECRET_ACCESS_KEY")
        self.bucket = bucket or os.environ.get("R2_BUCKET_NAME")
        self.endpoint_url = endpoint_url or os.environ.get("R2_ENDPOINT_URL") or (
            f"https://{self.account_id}.r2.cloudflarestorage.com" if self.account_id else None
        )
        self.prefix = (prefix or os.environ.get("R2_OBJECT_PREFIX") or "voicematrix/master-assets").strip("/")
        self._client = client

    @classmethod
    def from_env(cls):
        return cls()

    def status(self) -> dict:
        credentials = bool(self.account_id and self.access_key_id and self.secret_access_key and self.endpoint_url)
        return {
            "provider": "cloudflare_r2", "credentials_configured": credentials,
            "bucket_configured": bool(self.bucket), "bucket": self.bucket or None,
            "ready": credentials and bool(self.bucket),
            "bucket_creation_enabled": False, "public_urls_enabled": False,
            "bucket_public_access_verified": False,
            "health_check_performed": False,
        }

    def _client_or_error(self):
        if not self.status()["ready"] and self._client is None:
            raise StorageNotConfigured(
                "R2 requires R2_ACCOUNT_ID, R2_ACCESS_KEY_ID, R2_SECRET_ACCESS_KEY, and R2_BUCKET_NAME."
            )
        if self._client is None:
            self._client = boto3.client(
                "s3", endpoint_url=self.endpoint_url,
                aws_access_key_id=self.access_key_id, aws_secret_access_key=self.secret_access_key,
                config=Config(signature_version="s3v4", retries={"max_attempts": 4, "mode": "adaptive"}),
            )
        return self._client

    async def health_check(self) -> dict:
        import asyncio
        if not self.status()["ready"]:
            raise StorageNotConfigured("R2 health check is blocked by missing backend configuration.")
        try:
            await asyncio.to_thread(self._client_or_error().head_bucket, Bucket=self.bucket)
        except (ClientError, BotoCoreError) as exc:
            raise StorageError(_safe_error(exc)) from exc
        return {
            **self.status(), "health_check_performed": True, "healthy": True,
            "note": "S3 access succeeded. Public bucket policy still requires Cloudflare-dashboard review.",
        }

    def object_key(self, asset_id: str, version: int, extension: str) -> str:
        if not re.fullmatch(r"[A-Za-z0-9-]{8,80}", asset_id or ""):
            raise StorageError("A valid permanent Asset ID is required for an R2 object key.")
        if not isinstance(version, int) or version < 1 or extension not in {"mp3", "wav"}:
            raise StorageError("A valid asset version and audio format are required.")
        return f"{self.prefix}/{asset_id}/v{version}/audio.{extension}"

    def _head(self, key: str) -> dict | None:
        try:
            return self._client_or_error().head_object(Bucket=self.bucket, Key=key)
        except ClientError as exc:
            code = str(exc.response.get("Error", {}).get("Code", ""))
            if code in {"404", "NoSuchKey", "NotFound"} or exc.response.get("ResponseMetadata", {}).get("HTTPStatusCode") == 404:
                return None
            raise StorageError(_safe_error(exc)) from exc
        except BotoCoreError as exc:
            raise StorageError(_safe_error(exc)) from exc

    async def upload(self, *, key: str, content: bytes, content_type: str,
                     sha256: str, asset_id: str, version: int) -> dict:
        import asyncio
        if not content or content_type not in {"audio/mpeg", "audio/mp3", "audio/wav", "audio/x-wav", "audio/wave"}:
            raise StorageVerificationError("A non-empty supported audio object and content type are required.")
        existing = await asyncio.to_thread(self._head, key)
        if existing:
            if existing.get("Metadata", {}).get("sha256") == sha256 and existing.get("ContentLength") == len(content):
                return {**await self.verify(key=key, expected_sha256=sha256, expected_size=len(content),
                                            expected_content_type=content_type), "deduplicated": True}
            raise StorageVerificationError("The permanent object key already contains different content; ingest a new asset version.")
        metadata = {"sha256": sha256, "asset-id": asset_id, "asset-version": str(version)}
        try:
            await asyncio.to_thread(
                self._client_or_error().put_object,
                Bucket=self.bucket, Key=key, Body=content, ContentType=content_type,
                Metadata=metadata, ChecksumAlgorithm="SHA256",
                ChecksumSHA256=base64.b64encode(bytes.fromhex(sha256)).decode(),
            )
        except (ClientError, BotoCoreError, ValueError) as exc:
            raise StorageError(_safe_error(exc)) from exc
        result = await self.verify(key=key, expected_sha256=sha256, expected_size=len(content),
                                   expected_content_type=content_type, download=True)
        return {**result, "deduplicated": False}

    async def verify(self, *, key: str, expected_sha256: str, expected_size: int,
                     expected_content_type: str, download: bool = False) -> dict:
        import asyncio
        head = await asyncio.to_thread(self._head, key)
        if not head:
            raise StorageVerificationError("The R2 object does not exist.")
        valid = (
            head.get("ContentLength") == expected_size
            and head.get("Metadata", {}).get("sha256") == expected_sha256
            and head.get("ContentType") == expected_content_type
        )
        if not valid:
            raise StorageVerificationError("R2 object size, content type, or checksum metadata does not match the verified source.")
        if download:
            content, _, _ = await self.download(key, expected_sha256=expected_sha256)
            if len(content) != expected_size:
                raise StorageVerificationError("Downloaded R2 object size does not match the verified source.")
        return {
            "bucket": self.bucket, "object_key": key, "size_bytes": expected_size,
            "sha256_checksum": expected_sha256, "content_type": expected_content_type,
            "verified": True, "byte_verification": bool(download), "deduplicated": False,
        }

    async def download(self, key: str, *, expected_sha256: str | None = None) -> tuple[bytes, str, str]:
        import asyncio
        try:
            response = await asyncio.to_thread(self._client_or_error().get_object, Bucket=self.bucket, Key=key)
            content = await asyncio.to_thread(response["Body"].read)
        except (ClientError, BotoCoreError) as exc:
            raise StorageError(_safe_error(exc)) from exc
        checksum = hashlib.sha256(content).hexdigest()
        if expected_sha256 and checksum != expected_sha256:
            raise StorageVerificationError("R2 playback bytes failed SHA-256 verification.")
        return content, response.get("ContentType") or "application/octet-stream", key.rsplit("/", 1)[-1]
