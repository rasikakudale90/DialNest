"""Call metadata, device authorization, recording upload, playback, and webhook routes."""

from __future__ import annotations

import uuid
from datetime import datetime
from typing import Any, Literal

from fastapi import APIRouter, Depends, Header, Query, Request, Response, status
from pydantic import BaseModel, Field
from sqlalchemy import select
from sqlalchemy.orm import Session

from dialnest_api.application.ai_service import retry_recording_processing
from dialnest_api.application.auth_dependencies import (
    get_current_actor,
    get_db,
    get_tenant_context,
    require_permission,
)
from dialnest_api.application.crm_service import get_record_timeline
from dialnest_api.application.integrations_service import (
    check_integration_enabled,
    list_integration_connections,
    upsert_integration_connection,
    verify_webhook_hmac_signature,
)
from dialnest_api.application.recording_service import (
    create_call_record,
    finalize_recording_upload,
    get_call_scoped,
    get_recording_playback_url,
    init_upload_session,
    list_calls_scoped,
    list_recordings_scoped,
    record_telephony_webhook_event,
    resolve_recording_match,
    set_device_recording_authorization,
)
from dialnest_api.core.config import Settings
from dialnest_api.core.errors import ForbiddenError, NotFoundError, UnauthorizedError
from dialnest_api.domain.rbac_catalogue import Permission
from dialnest_api.infrastructure.models import Organization
from dialnest_api.infrastructure.models_recordings import CallRecord, Recording
from dialnest_api.infrastructure.rate_limiter import rate_limit
from dialnest_api.infrastructure.storage import (
    LocalStorageAdapter,
    StorageAdapter,
    build_storage_adapter,
)
from dialnest_api.infrastructure.tenancy import TenantContext, apply_pg_tenant_context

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


def _call_item_dict(session: Session, call: CallRecord) -> dict[str, Any]:
    rec = session.scalar(
        select(Recording).where(
            Recording.organization_id == call.organization_id,
            Recording.call_id == call.id,
            Recording.retention_state != "deleted",
        )
    )
    return {
        "id": str(call.id),
        "direction": call.direction,
        "phone_number": call.phone_number,
        "normalized_phone": call.normalized_phone,
        "sim_slot": call.sim_slot,
        "device_model": call.device_model,
        "duration_seconds": call.duration_seconds,
        "occurred_at": call.occurred_at.isoformat(),
        "source": call.source,
        "unavailable_fields": call.unavailable_fields,
        "disposition": call.disposition,
        "contact_id": str(call.contact_id) if call.contact_id else None,
        "lead_id": str(call.lead_id) if call.lead_id else None,
        "opportunity_id": str(call.opportunity_id) if call.opportunity_id else None,
        "recording_id": str(rec.id) if rec else None,
        "recording_processing_state": rec.processing_state if rec else None,
    }


@router.get("/calls")
def get_calls(
    contact_id: uuid.UUID | None = Query(default=None),
    lead_id: uuid.UUID | None = Query(default=None),
    disposition: str | None = Query(default=None),
    direction: str | None = Query(default=None),
    limit: int = Query(default=50, ge=1, le=200),
    offset: int = Query(default=0, ge=0),
    ctx: TenantContext = Depends(require_permission(Permission.CRM_READ.value)),
    session: Session = Depends(get_db),
) -> dict[str, Any]:
    rows, total = list_calls_scoped(
        session,
        ctx=ctx,
        contact_id=contact_id,
        lead_id=lead_id,
        disposition=disposition,
        direction=direction,
        limit=limit,
        offset=offset,
    )
    return {
        "items": [_call_item_dict(session, c) for c in rows],
        "total": total,
        "limit": limit,
        "offset": offset,
    }


@router.get("/calls/{call_id}")
def get_call_detail(
    call_id: uuid.UUID,
    include_timeline: bool = Query(default=False),
    ctx: TenantContext = Depends(require_permission(Permission.CRM_READ.value)),
    session: Session = Depends(get_db),
) -> dict[str, Any]:
    call = get_call_scoped(session, ctx=ctx, call_id=call_id)
    payload = _call_item_dict(session, call)
    if include_timeline and call.contact_id is not None:
        payload["contact_timeline"] = get_record_timeline(
            session, ctx=ctx, entity_type="contact", entity_id=call.contact_id
        )
    return payload


@router.post(
    "/recordings/upload-sessions",
    status_code=status.HTTP_201_CREATED,
    dependencies=[Depends(rate_limit("upload_init", limit_attr="RATE_LIMIT_SENSITIVE_PER_MINUTE"))],
)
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


class UpsertIntegrationRequest(BaseModel):
    display_name: str = Field(min_length=2, max_length=120)
    is_enabled: bool = True
    webhook_key_id: str | None = Field(default=None, max_length=64)
    config: dict[str, Any] = Field(default_factory=dict)


@router.get("/integrations/telephony")
def get_telephony_integrations(
    ctx: TenantContext = Depends(require_permission(Permission.INTEGRATION_MANAGE.value)),
    session: Session = Depends(get_db),
) -> list[dict[str, Any]]:
    rows = list_integration_connections(session, organization_id=ctx.organization_id)
    return [
        {
            "id": str(c.id),
            "provider": c.provider,
            "display_name": c.display_name,
            "is_enabled": c.is_enabled,
            "webhook_key_id": c.webhook_key_id,
            "config": c.config_json,
            "updated_at": c.updated_at.isoformat(),
        }
        for c in rows
    ]


@router.put("/integrations/telephony/{provider}")
def put_telephony_integration(
    provider: str,
    body: UpsertIntegrationRequest,
    ctx: TenantContext = Depends(require_permission(Permission.INTEGRATION_MANAGE.value)),
    session: Session = Depends(get_db),
) -> dict[str, Any]:
    conn = upsert_integration_connection(
        session,
        ctx=ctx,
        provider=provider,
        display_name=body.display_name,
        is_enabled=body.is_enabled,
        webhook_key_id=body.webhook_key_id,
        config_json=body.config,
    )
    return {
        "id": str(conn.id),
        "provider": conn.provider,
        "display_name": conn.display_name,
        "is_enabled": conn.is_enabled,
        "webhook_key_id": conn.webhook_key_id,
        "config": conn.config_json,
    }


@router.post(
    "/integrations/telephony/{provider}/webhook",
    dependencies=[
        Depends(rate_limit("telephony_webhook", limit_attr="RATE_LIMIT_SENSITIVE_PER_MINUTE"))
    ],
)
async def post_telephony_webhook(
    provider: str,
    request: Request,
    x_organization_id: uuid.UUID | None = Header(default=None, alias="X-Organization-Id"),
    authorization: str | None = Header(default=None, alias="Authorization"),
    x_signature: str | None = Header(default=None, alias="X-DialNest-Signature"),
    x_timestamp: str | None = Header(default=None, alias="X-DialNest-Timestamp"),
    session: Session = Depends(get_db),
) -> dict[str, Any]:
    """Signature-verifiable, replay-protected idempotent telephony webhook receiver."""
    settings: Settings = request.app.state.settings
    raw_body = await request.body()
    body = TelephonyWebhookRequest.model_validate_json(raw_body)

    if x_signature is not None or x_timestamp is not None:
        if x_organization_id is None:
            raise UnauthorizedError("X-Organization-Id header is required for signed webhooks.")
        verify_webhook_hmac_signature(
            raw_body=raw_body,
            timestamp_header=x_timestamp,
            signature_header=x_signature,
            secret=settings.TELEPHONY_WEBHOOK_SECRET,
        )
        org = session.scalar(select(Organization).where(Organization.id == x_organization_id))
        if org is None or org.lifecycle_state != "active":
            raise NotFoundError("Active organization not found.")
        org_id = org.id
    elif authorization is not None:
        actor = get_current_actor(request=request, authorization=authorization, session=session)
        ctx = get_tenant_context(
            actor=actor,
            x_organization_id=str(x_organization_id) if x_organization_id else None,
            x_support_grant_id=None,
            session=session,
        )
        if Permission.INTEGRATION_MANAGE.value not in ctx.effective_permissions:
            raise ForbiddenError("Missing required permission: integration:manage")
        org_id = ctx.organization_id
    else:
        raise UnauthorizedError(
            "Webhook requires valid HMAC signature headers or authorized Bearer token."
        )

    apply_pg_tenant_context(session, org_id)
    check_integration_enabled(session, organization_id=org_id, provider=provider)
    evt, duplicate = record_telephony_webhook_event(
        session,
        organization_id=org_id,
        provider=provider,
        external_event_id=body.external_event_id,
        event_type=body.event_type,
        payload=body.payload,
    )
    return {"event_id": str(evt.id), "status": evt.status, "duplicate": duplicate}


@router.post(
    "/recordings/{recording_id}/retry",
    dependencies=[
        Depends(rate_limit("recording_retry", limit_attr="RATE_LIMIT_SENSITIVE_PER_MINUTE"))
    ],
)
def post_retry_recording(
    recording_id: uuid.UUID,
    ctx: TenantContext = Depends(require_permission(Permission.RECORDING_UPLOAD.value)),
    session: Session = Depends(get_db),
) -> dict[str, Any]:
    """Authorize manual retry for an eligible failed or completed recording."""
    rec, job = retry_recording_processing(session, ctx=ctx, recording_id=recording_id)
    return {
        "recording_id": str(rec.id),
        "processing_state": rec.processing_state,
        "review_state": rec.review_state,
        "job_id": str(job.id),
    }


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
