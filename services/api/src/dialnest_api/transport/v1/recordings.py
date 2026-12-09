"""Call metadata, device authorization, recording upload, playback, and webhook routes."""

from __future__ import annotations

import uuid
from datetime import datetime
from typing import Any, Literal

from fastapi import APIRouter, Depends, Header, Query, Request, Response, status
from pydantic import BaseModel, Field
from sqlalchemy import select
from sqlalchemy.orm import Session

from dialnest_api.application.auth_dependencies import get_db, require_permission
from dialnest_api.application.recording_service import (
    create_call_record,
    finalize_recording_upload,
    get_recording_playback_url,
    init_upload_session,
    list_recordings_scoped,
    record_telephony_webhook_event,
    resolve_recording_match,
    set_device_recording_authorization,
)
from dialnest_api.core.config import Settings
from dialnest_api.core.errors import ForbiddenError, NotFoundError
from dialnest_api.domain.rbac_catalogue import Permission
from dialnest_api.infrastructure.models_recordings import Recording
from dialnest_api.infrastructure.storage import (
    LocalStorageAdapter,
    StorageAdapter,
    build_storage_adapter,
)
from dialnest_api.infrastructure.tenancy import TenantContext

router = APIRouter(tags=["Calls & Recordings"])


def _get_storage(request: Request) -> StorageAdapter:
    override: StorageAdapter | None = getattr(request.app.state, "storage_adapter", None)
    if override is not None:
        return override
    settings: Settings = request.app.state.settings
    return build_storage_adapter(settings)


class DeviceAuthorizationRequest(BaseModel):
    status: Literal["authorized", "revoked"]
    supported_exposure: bool = False
    device_brand: str | None = None
    device_model: str | None = None
    android_sdk: int | None = None
    app_version: str | None = None


class CreateCallRequest(BaseModel):
    direction: Literal["incoming", "outgoing", "missed", "rejected", "blocked"]
    phone_number: str = Field(min_length=4, max_length=32)
    sim_slot: str | None = None
    device_model: str | None = None
    duration_seconds: int | None = Field(default=None, ge=0)
    occurred_at: datetime | None = None
    source: Literal["sim_metadata", "cloud_telephony", "manual"] = "sim_metadata"
    unavailable_fields: list[str] = Field(default_factory=list)
    contact_id: uuid.UUID | None = None
    lead_id: uuid.UUID | None = None
    opportunity_id: uuid.UUID | None = None


class InitUploadRequest(BaseModel):
    filename: str = Field(min_length=1, max_length=255)
    mime_type: str = Field(min_length=3, max_length=64)
    declared_bytes: int = Field(gt=0)
    source: Literal["manual_import", "device_sync", "cloud_telephony"] = "manual_import"
    call_id: uuid.UUID | None = None


class FinalizeUploadRequest(BaseModel):
    duration_seconds: int | None = Field(default=None, ge=0)
    sha256_hint: str | None = Field(default=None, min_length=64, max_length=64)


class ResolveMatchRequest(BaseModel):
    call_id: uuid.UUID


class TelephonyWebhookRequest(BaseModel):
    external_event_id: str = Field(min_length=2, max_length=160)
    event_type: str = Field(min_length=2, max_length=64)
    payload: dict[str, Any] = Field(default_factory=dict)


@router.put("/recordings/device-authorization")
def put_device_authorization(
    body: DeviceAuthorizationRequest,
    ctx: TenantContext = Depends(require_permission(Permission.RECORDING_UPLOAD.value)),
    session: Session = Depends(get_db),
) -> dict[str, Any]:
    row = set_device_recording_authorization(
        session,
        ctx=ctx,
        status=body.status,
        supported_exposure=body.supported_exposure,
        device_brand=body.device_brand,
        device_model=body.device_model,
        android_sdk=body.android_sdk,
        app_version=body.app_version,
    )
    return {
        "id": str(row.id),
        "status": row.status,
        "supported_exposure": row.supported_exposure,
        "revoked_at": row.revoked_at.isoformat() if row.revoked_at else None,
    }


@router.post("/calls", status_code=status.HTTP_201_CREATED)
def post_call(
    body: CreateCallRequest,
    ctx: TenantContext = Depends(require_permission(Permission.CRM_WRITE.value)),
    session: Session = Depends(get_db),
) -> dict[str, Any]:
    call = create_call_record(
        session,
        ctx=ctx,
        direction=body.direction,
        phone_number=body.phone_number,
        sim_slot=body.sim_slot,
        device_model=body.device_model,
        duration_seconds=body.duration_seconds,
        occurred_at=body.occurred_at,
        source=body.source,
        unavailable_fields=body.unavailable_fields,
        contact_id=body.contact_id,
        lead_id=body.lead_id,
        opportunity_id=body.opportunity_id,
    )
    return {
        "id": str(call.id),
        "direction": call.direction,
        "normalized_phone": call.normalized_phone,
        "unavailable_fields": call.unavailable_fields,
    }


@router.post("/recordings/upload-sessions", status_code=status.HTTP_201_CREATED)
def post_upload_session(
    body: InitUploadRequest,
    request: Request,
    idempotency_key: str = Header(..., alias="Idempotency-Key", min_length=4, max_length=128),
    ctx: TenantContext = Depends(require_permission(Permission.RECORDING_UPLOAD.value)),
    session: Session = Depends(get_db),
) -> dict[str, Any]:
    settings: Settings = request.app.state.settings
    storage = _get_storage(request)
    rec, upload_url, deduplicated = init_upload_session(
        session,
        ctx=ctx,
        settings=settings,
        storage=storage,
        idempotency_key=idempotency_key,
        filename=body.filename,
        mime_type=body.mime_type,
        declared_bytes=body.declared_bytes,
        source=body.source,
        call_id=body.call_id,
    )
    return {
        "recording_id": str(rec.id),
        "storage_key": rec.storage_key,
        "upload_url": upload_url,
        "upload_state": rec.upload_state,
        "deduplicated": deduplicated,
    }


@router.put("/recordings/local-upload/{storage_key:path}")
async def put_local_upload(
    storage_key: str,
    request: Request,
    expires: int = Query(...),
    sig: str = Query(...),
) -> dict[str, str]:
    settings: Settings = request.app.state.settings
    if settings.is_deployed_env or settings.STORAGE_PROVIDER != "local":
        raise NotFoundError("Local upload endpoint is disabled.")
    storage = _get_storage(request)
    if not isinstance(storage, LocalStorageAdapter):
        raise NotFoundError("Local storage adapter is not active.")
    if not storage.verify_signature(storage_key, expires, sig):
        raise ForbiddenError("Invalid or expired upload signature.")
    body = await request.body()
    storage.put_bytes(storage_key, body, request.headers.get("content-type", "audio/wav"))
    return {"status": "uploaded"}


@router.get("/recordings/local-playback/{storage_key:path}")
def get_local_playback(
    storage_key: str,
    request: Request,
    expires: int = Query(...),
    sig: str = Query(...),
) -> Response:
    settings: Settings = request.app.state.settings
    if settings.is_deployed_env or settings.STORAGE_PROVIDER != "local":
        raise NotFoundError("Local playback endpoint is disabled.")
    storage = _get_storage(request)
    if not isinstance(storage, LocalStorageAdapter):
        raise NotFoundError("Local storage adapter is not active.")
    if not storage.verify_signature(storage_key, expires, sig):
        raise ForbiddenError("Invalid or expired playback signature.")
    data = storage.read_bytes(storage_key)
    return Response(content=data, media_type="application/octet-stream")


@router.post("/recordings/{recording_id}/finalize")
def post_finalize_recording(
    recording_id: uuid.UUID,
    body: FinalizeUploadRequest,
    request: Request,
    ctx: TenantContext = Depends(require_permission(Permission.RECORDING_UPLOAD.value)),
    session: Session = Depends(get_db),
) -> dict[str, Any]:
    settings: Settings = request.app.state.settings
    storage = _get_storage(request)
    rec, job, deduplicated = finalize_recording_upload(
        session,
        ctx=ctx,
        settings=settings,
        storage=storage,
        recording_id=recording_id,
        duration_seconds=body.duration_seconds,
        sha256_hint=body.sha256_hint,
    )
    return {
        "recording_id": str(rec.id),
        "upload_state": rec.upload_state,
        "processing_state": rec.processing_state,
        "match_status": rec.match_status,
        "job_id": str(job.id) if job else None,
        "deduplicated": deduplicated,
    }


@router.post("/recordings/{recording_id}/match")
def post_resolve_match(
    recording_id: uuid.UUID,
    body: ResolveMatchRequest,
    ctx: TenantContext = Depends(require_permission(Permission.RECORDING_UPLOAD.value)),
    session: Session = Depends(get_db),
) -> dict[str, Any]:
    rec = resolve_recording_match(session, ctx=ctx, recording_id=recording_id, call_id=body.call_id)
    return {
        "recording_id": str(rec.id),
        "call_id": str(rec.call_id),
        "match_status": rec.match_status,
    }


@router.get("/recordings/{recording_id}/playback-url")
def get_playback_url(
    recording_id: uuid.UUID,
    request: Request,
    ctx: TenantContext = Depends(require_permission(Permission.RECORDING_READ.value)),
    session: Session = Depends(get_db),
) -> dict[str, Any]:
    settings: Settings = request.app.state.settings
    storage = _get_storage(request)
    url, ttl = get_recording_playback_url(
        session, ctx=ctx, settings=settings, storage=storage, recording_id=recording_id
    )
    return {"recording_id": str(recording_id), "playback_url": url, "expires_in_seconds": ttl}


@router.get("/recordings")
def get_recordings(
    processing_state: str | None = Query(default=None),
    limit: int = Query(default=50, ge=1, le=200),
    offset: int = Query(default=0, ge=0),
    ctx: TenantContext = Depends(require_permission(Permission.RECORDING_READ.value)),
    session: Session = Depends(get_db),
) -> dict[str, Any]:
    rows, total = list_recordings_scoped(
        session, ctx=ctx, processing_state=processing_state, limit=limit, offset=offset
    )
    return {
        "items": [
            {
                "id": str(r.id),
                "source": r.source,
                "upload_state": r.upload_state,
                "processing_state": r.processing_state,
                "review_state": r.review_state,
                "match_status": r.match_status,
                "duration_seconds": r.duration_seconds,
                "failure_category": r.failure_category,
                "failure_reason": r.failure_reason,
                "created_at": r.created_at.isoformat(),
            }
            for r in rows
        ],
        "total": total,
        "limit": limit,
        "offset": offset,
    }


@router.post("/integrations/telephony/{provider}/webhook")
def post_telephony_webhook(
    provider: str,
    body: TelephonyWebhookRequest,
    ctx: TenantContext = Depends(require_permission(Permission.INTEGRATION_MANAGE.value)),
    session: Session = Depends(get_db),
) -> dict[str, Any]:
    """Pilot-gated idempotent cloud-telephony event receiver."""
    evt, duplicate = record_telephony_webhook_event(
        session,
        organization_id=ctx.organization_id,
        provider=provider,
        external_event_id=body.external_event_id,
        event_type=body.event_type,
        payload=body.payload,
    )
    return {"event_id": str(evt.id), "status": evt.status, "duplicate": duplicate}


@router.get("/recordings/{recording_id}")
def get_recording_detail(
    recording_id: uuid.UUID,
    ctx: TenantContext = Depends(require_permission(Permission.RECORDING_READ.value)),
    session: Session = Depends(get_db),
) -> dict[str, Any]:
    rec = session.scalar(
        select(Recording).where(
            Recording.id == recording_id,
            Recording.organization_id == ctx.organization_id,
        )
    )
    if rec is None or rec.retention_state == "deleted":
        raise NotFoundError("Recording not found.")
    return {
        "id": str(rec.id),
        "call_id": str(rec.call_id) if rec.call_id else None,
        "source": rec.source,
        "upload_state": rec.upload_state,
        "processing_state": rec.processing_state,
        "review_state": rec.review_state,
        "match_status": rec.match_status,
        "byte_size": rec.byte_size,
        "duration_seconds": rec.duration_seconds,
        "failure_category": rec.failure_category,
        "failure_reason": rec.failure_reason,
    }
