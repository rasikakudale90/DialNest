"""Private recording object storage adapter (local dev/test + S3/Supabase pre-signed URLs)."""

from __future__ import annotations

import hashlib
import hmac
import time
from pathlib import Path
from typing import Protocol
from urllib.parse import quote

import httpx

from dialnest_api.core.config import Settings
from dialnest_api.core.errors import DialNestError


class StorageAdapter(Protocol):
    def generate_upload_url(self, storage_key: str, mime_type: str, ttl_seconds: int) -> str: ...

    def generate_playback_url(self, storage_key: str, ttl_seconds: int) -> str: ...

    def put_bytes(self, storage_key: str, data: bytes, mime_type: str) -> None: ...

    def read_bytes(self, storage_key: str) -> bytes: ...

    def delete_object(self, storage_key: str) -> None: ...


class LocalStorageAdapter:
    """Filesystem storage adapter strictly restricted to local/test environments."""

    def __init__(self, base_dir: str, api_base_url: str, signing_secret: str) -> None:
        self._root = Path(base_dir).resolve()
        self._root.mkdir(parents=True, exist_ok=True)
        self._api_base_url = api_base_url.rstrip("/")
        self._secret = signing_secret.encode("utf-8")

    def _safe_path(self, storage_key: str) -> Path:
        clean_key = storage_key.lstrip("/").replace("\\", "/")
        target = (self._root / clean_key).resolve()
        if not target.is_relative_to(self._root):
            raise DialNestError("Invalid storage object path.", code="STORAGE_PATH_INVALID")
        return target

    def _sign(self, storage_key: str, expires: int) -> str:
        msg = f"{storage_key}:{expires}".encode()
        return hmac.new(self._secret, msg, hashlib.sha256).hexdigest()

    def verify_signature(self, storage_key: str, expires: int, sig: str) -> bool:
        if int(time.time()) > expires:
            return False
        expected = self._sign(storage_key, expires)
        return hmac.compare_digest(expected, sig)

    def generate_upload_url(self, storage_key: str, mime_type: str, ttl_seconds: int) -> str:
        exp = int(time.time()) + ttl_seconds
        sig = self._sign(storage_key, exp)
        return (
            f"{self._api_base_url}/api/v1/recordings/local-upload/"
            f"{quote(storage_key)}?expires={exp}&sig={sig}"
        )

    def generate_playback_url(self, storage_key: str, ttl_seconds: int) -> str:
        exp = int(time.time()) + ttl_seconds
        sig = self._sign(storage_key, exp)
        return (
            f"{self._api_base_url}/api/v1/recordings/local-playback/"
            f"{quote(storage_key)}?expires={exp}&sig={sig}"
        )

    def put_bytes(self, storage_key: str, data: bytes, mime_type: str) -> None:
        path = self._safe_path(storage_key)
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(data)

    def read_bytes(self, storage_key: str) -> bytes:
        path = self._safe_path(storage_key)
        if not path.exists():
            raise DialNestError("Recording object not found in storage.", status_code=404)
        return path.read_bytes()

    def delete_object(self, storage_key: str) -> None:
        path = self._safe_path(storage_key)
        if path.exists():
            path.unlink()


class S3CompatibleStorageAdapter:
    """Pre-signed SigV4 adapter for S3-compatible / Supabase S3 private buckets."""

    def __init__(self, settings: Settings) -> None:
        self._endpoint = settings.STORAGE_ENDPOINT.rstrip("/")
        self._region = settings.STORAGE_REGION
        self._bucket = settings.STORAGE_BUCKET_PRIVATE
        self._access_key = settings.STORAGE_ACCESS_KEY_ID
        self._secret_key = settings.STORAGE_SECRET_ACCESS_KEY

    def _presign(self, method: str, storage_key: str, ttl_seconds: int) -> str:
        now = time.gmtime()
        amz_date = time.strftime("%Y%m%dT%H%M%SZ", now)
        date_stamp = time.strftime("%Y%m%d", now)
        host = self._endpoint.replace("https://", "").replace("http://", "").split("/")[0]
        canonical_uri = f"/{self._bucket}/{storage_key.lstrip('/')}"
        credential_scope = f"{date_stamp}/{self._region}/s3/aws4_request"
        query = (
            f"X-Amz-Algorithm=AWS4-HMAC-SHA256"
            f"&X-Amz-Credential={quote(f'{self._access_key}/{credential_scope}', safe='')}"
            f"&X-Amz-Date={amz_date}"
            f"&X-Amz-Expires={ttl_seconds}"
            f"&X-Amz-SignedHeaders=host"
        )
        canonical_headers = f"host:{host}\n"
        canonical_request = (
            f"{method}\n{canonical_uri}\n{query}\n{canonical_headers}\nhost\nUNSIGNED-PAYLOAD"
        )
        req_hash = hashlib.sha256(canonical_request.encode("utf-8")).hexdigest()
        string_to_sign = f"AWS4-HMAC-SHA256\n{amz_date}\n{credential_scope}\n{req_hash}"

        def _hmac(key: bytes, msg: str) -> bytes:
            return hmac.new(key, msg.encode("utf-8"), hashlib.sha256).digest()

        k_date = _hmac(f"AWS4{self._secret_key}".encode(), date_stamp)
        k_region = _hmac(k_date, self._region)
        k_service = _hmac(k_region, "s3")
        k_signing = _hmac(k_service, "aws4_request")
        signature = hmac.new(k_signing, string_to_sign.encode("utf-8"), hashlib.sha256).hexdigest()
        return f"{self._endpoint}{canonical_uri}?{query}&X-Amz-Signature={signature}"

    def generate_upload_url(self, storage_key: str, mime_type: str, ttl_seconds: int) -> str:
        return self._presign("PUT", storage_key, ttl_seconds)

    def generate_playback_url(self, storage_key: str, ttl_seconds: int) -> str:
        return self._presign("GET", storage_key, ttl_seconds)

    def put_bytes(self, storage_key: str, data: bytes, mime_type: str) -> None:
        url = self.generate_upload_url(storage_key, mime_type, 300)
        resp = httpx.put(url, content=data, headers={"Content-Type": mime_type}, timeout=30)
        resp.raise_for_status()

    def read_bytes(self, storage_key: str) -> bytes:
        url = self.generate_playback_url(storage_key, 300)
        resp = httpx.get(url, timeout=30)
        resp.raise_for_status()
        return resp.content

    def delete_object(self, storage_key: str) -> None:
        url = self._presign("DELETE", storage_key, 300)
        resp = httpx.delete(url, timeout=30)
        if resp.status_code not in {200, 204, 404}:
            resp.raise_for_status()


def build_storage_adapter(settings: Settings) -> StorageAdapter:
    if settings.STORAGE_PROVIDER == "local":
        secret = settings.AUTH_JWT_SECRET or "dialnest-local-storage-signing-secret"
        return LocalStorageAdapter(settings.STORAGE_LOCAL_DIR, settings.API_BASE_URL, secret)
    return S3CompatibleStorageAdapter(settings)
