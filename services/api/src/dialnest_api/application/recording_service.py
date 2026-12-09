"""Application services for call metadata, recording upload/lifecycle, and matching."""

from __future__ import annotations

import hashlib
import uuid
from datetime import UTC, datetime
from typing import Any

from sqlalchemy import desc, select
from sqlalchemy.orm import Session

from dialnest_api.application.audit_service import record_audit_event
from dialnest_api.application.operations_service import check_upload_capacity_safeguard
from dialnest_api.core.config import Settings
from dialnest_api.core.errors import ConflictError, ForbiddenError, NotFoundError
from dialnest_api.core.logging import get_request_id
from dialnest_api.domain.phone import normalize_phone_number
from dialnest_api.domain.rbac_catalogue import AccessScope
from dialnest_api.domain.recording_state import (
    ALLOWED_AUDIO_MIME_TYPES,
    can_transition_processing_state,
    detect_audio_format_from_bytes,
    sanitize_filename,
)
from dialnest_api.infrastructure.models_crm import Contact, Lead, Opportunity
from dialnest_api.infrastructure.models_recordings import (
    CallRecord,
    DeviceRecordingAuthorization,
    ProcessingJob,
    ProviderWebhookEvent,
    Recording,
)
from dialnest_api.infrastructure.storage import StorageAdapter
from dialnest_api.infrastructure.tenancy import TenantContext


def set_device_recording_authorization(
    session: Session,
    *,
    ctx: TenantContext,
    status: str,
    supported_exposure: bool,
    device_brand: str | None = None,
    device_model: str | None = None,
    android_sdk: int | None = None,
    app_version: str | None = None,
) -> DeviceRecordingAuthorization:
    if ctx.membership_id is None:
        raise ForbiddenError("Device authorization requires an active membership.")
    if status not in {"authorized", "revoked"}:
        raise ConflictError("Invalid device authorization status.")

    auth_row = session.scalar(
        select(DeviceRecordingAuthorization).where(
            DeviceRecordingAuthorization.organization_id == ctx.organization_id,
            DeviceRecordingAuthorization.membership_id == ctx.membership_id,
        )
    )
    if auth_row is None:
        auth_row = DeviceRecordingAuthorization(
            organization_id=ctx.organization_id,
            membership_id=ctx.membership_id,
        )
        session.add(auth_row)

    auth_row.status = status
    auth_row.supported_exposure = supported_exposure
    auth_row.device_brand = device_brand
    auth_row.device_model = device_model
    auth_row.android_sdk = android_sdk
    auth_row.app_version = app_version
    auth_row.revoked_at = datetime.now(UTC) if status == "revoked" else None
    session.flush()

    record_audit_event(
        session,
        organization_id=ctx.organization_id,
        actor_user_id=ctx.user_id,
        action=f"recording.device_authorization_{status}",
        resource_type="device_recording_authorization",
        resource_id=str(auth_row.id),
        metadata={"supported_exposure": supported_exposure},
    )
    return auth_row


def create_call_record(
    session: Session,
    *,
    ctx: TenantContext,
    direction: str,
    phone_number: str,
    sim_slot: str | None = None,
    device_model: str | None = None,
    duration_seconds: int | None = None,
    occurred_at: datetime | None = None,
    source: str = "sim_metadata",
    unavailable_fields: list[str] | None = None,
    contact_id: uuid.UUID | None = None,
    lead_id: uuid.UUID | None = None,
    opportunity_id: uuid.UUID | None = None,
) -> CallRecord:
    if ctx.membership_id is None:
        raise ForbiddenError("Call logging requires an active membership.")
    if contact_id is not None and not session.scalar(
        select(Contact.id).where(
            Contact.id == contact_id, Contact.organization_id == ctx.organization_id
        )
    ):
        raise NotFoundError("Contact not found in active organization.")
    if lead_id is not None and not session.scalar(
        select(Lead.id).where(Lead.id == lead_id, Lead.organization_id == ctx.organization_id)
    ):
        raise NotFoundError("Lead not found in active organization.")
    if opportunity_id is not None and not session.scalar(
        select(Opportunity.id).where(
            Opportunity.id == opportunity_id,
            Opportunity.organization_id == ctx.organization_id,
        )
    ):
        raise NotFoundError("Opportunity not found in active organization.")

    call = CallRecord(
        organization_id=ctx.organization_id,
        membership_id=ctx.membership_id,
        team_id=ctx.team_id,
        direction=direction,
        phone_number=phone_number.strip(),
        normalized_phone=normalize_phone_number(phone_number),
        sim_slot=sim_slot,
        device_model=device_model,
        duration_seconds=duration_seconds,
        occurred_at=occurred_at or datetime.now(UTC),
        source=source,
        unavailable_fields=unavailable_fields or [],
        contact_id=contact_id,
        lead_id=lead_id,
        opportunity_id=opportunity_id,
    )
    session.add(call)
    session.flush()
    return call


def init_upload_session(
    session: Session,
    *,
    ctx: TenantContext,
    settings: Settings,
    storage: StorageAdapter,
    idempotency_key: str,
    filename: str,
    mime_type: str,
    declared_bytes: int,
    source: str = "manual_import",
    call_id: uuid.UUID | None = None,
) -> tuple[Recording, str, bool]:
    """Create or idempotently return an upload session and short-lived pre-signed PUT URL."""
    if ctx.membership_id is None:
        raise ForbiddenError("Recording upload requires an active membership.")

    # Honor device recording revocation immediately (FR-GOV-004)
    if source == "device_sync":
        auth = session.scalar(
            select(DeviceRecordingAuthorization).where(
                DeviceRecordingAuthorization.organization_id == ctx.organization_id,
                DeviceRecordingAuthorization.membership_id == ctx.membership_id,
            )
        )
        if auth is None or auth.status != "authorized":
            raise ForbiddenError(
                "Device recording sync authorization is revoked or not granted; "
                "restore authorization or use manual import."
            )

    existing = session.scalar(
        select(Recording).where(
            Recording.organization_id == ctx.organization_id,
            Recording.idempotency_key == idempotency_key.strip(),
        )
    )
    if existing is not None:
        url = storage.generate_upload_url(
            existing.storage_key,
            existing.mime_type,
            settings.STORAGE_SIGNED_URL_TTL_SECONDS,
        )
        return existing, url, True

    normalized_mime = mime_type.strip().lower()
    if normalized_mime not in ALLOWED_AUDIO_MIME_TYPES:
        raise ConflictError(f"Unsupported audio MIME type: {normalized_mime}")
    if declared_bytes <= 0 or declared_bytes > settings.UPLOAD_MAX_BYTES:
        raise ConflictError(f"Upload exceeds configured limit ({settings.UPLOAD_MAX_BYTES} bytes).")
    check_upload_capacity_safeguard(
        session, organization_id=ctx.organization_id, declared_bytes=declared_bytes
    )

    match_status = "unmatched"
    match_confidence: float | None = None
    if call_id is not None:
        call = session.scalar(
            select(CallRecord).where(
                CallRecord.id == call_id, CallRecord.organization_id == ctx.organization_id
            )
        )
        if call is None:
            raise NotFoundError("Referenced call record not found in active organization.")
        match_status = "matched"
        match_confidence = 1.0

    rec_id = uuid.uuid4()
    storage_key = f"tenants/{ctx.organization_id}/recordings/{rec_id}.bin"
    rec = Recording(
        id=rec_id,
        organization_id=ctx.organization_id,
        uploaded_by_membership_id=ctx.membership_id,
        team_id=ctx.team_id,
        call_id=call_id,
        match_status=match_status,
        match_confidence=match_confidence,
        source=source,
        storage_key=storage_key,
        original_filename_sanitized=sanitize_filename(filename),
        mime_type=normalized_mime,
        byte_size=declared_bytes,
        upload_state="pending",
        processing_state="not_queued",
        idempotency_key=idempotency_key.strip(),
    )
    session.add(rec)
    session.flush()
    upload_url = storage.generate_upload_url(
        rec.storage_key, rec.mime_type, settings.STORAGE_SIGNED_URL_TTL_SECONDS
    )
    return rec, upload_url, False


def finalize_recording_upload(
    session: Session,
    *,
    ctx: TenantContext,
    settings: Settings,
    storage: StorageAdapter,
    recording_id: uuid.UUID,
    duration_seconds: int | None = None,
    sha256_hint: str | None = None,
) -> tuple[Recording, ProcessingJob | None, bool]:
    """Validate uploaded bytes, deduplicate by SHA-256, and enqueue durable outbox job."""
    rec = session.scalar(
        select(Recording).where(
            Recording.id == recording_id,
            Recording.organization_id == ctx.organization_id,
        )
    )
    if rec is None:
        raise NotFoundError("Recording not found.")
    if (
        ctx.effective_scope in {AccessScope.SELF, AccessScope.ASSIGNED}
        and rec.uploaded_by_membership_id != ctx.membership_id
    ):
        raise NotFoundError("Recording not found.")

    # Idempotent repeat finalization returns existing durable job without creating duplicates
    if rec.upload_state == "validated" and rec.processing_state != "not_queued":
        existing_job = session.scalar(
            select(ProcessingJob).where(
                ProcessingJob.recording_id == rec.id,
                ProcessingJob.organization_id == ctx.organization_id,
            )
        )
        return rec, existing_job, True

    data = storage.read_bytes(rec.storage_key)
    actual_size = len(data)
    if actual_size <= 0 or actual_size > settings.UPLOAD_MAX_BYTES:
        rec.upload_state = "invalid"
        rec.failure_category = "size_violation"
        rec.failure_reason = "Uploaded file is empty or exceeds maximum byte limit."
        session.flush()
        raise ConflictError(rec.failure_reason)

    detected_mime = detect_audio_format_from_bytes(data[:64])
    if detected_mime is None:
        rec.upload_state = "invalid"
        rec.failure_category = "invalid_media_signature"
        rec.failure_reason = "File content does not match an allowed audio format."
        session.flush()
        raise ConflictError(rec.failure_reason)

    checksum = hashlib.sha256(data).hexdigest()
    if sha256_hint and sha256_hint.lower() != checksum:
        rec.upload_state = "invalid"
        rec.failure_category = "checksum_mismatch"
        rec.failure_reason = "Uploaded file checksum did not match declared checksum."
        session.flush()
        raise ConflictError(rec.failure_reason)

    # Check content-fingerprint duplicate inside same organization (FR-CALL-004)
    dup = session.scalar(
        select(Recording).where(
            Recording.organization_id == ctx.organization_id,
            Recording.sha256_checksum == checksum,
            Recording.id != rec.id,
            Recording.upload_state == "validated",
        )
    )
    if dup is not None:
        storage.delete_object(rec.storage_key)
        rec.upload_state = "invalid"
        rec.processing_state = "cancelled"
        rec.failure_category = "duplicate_audio"
        rec.failure_reason = f"Duplicate of existing recording {dup.id}."
        session.flush()
        raise ConflictError(
            f"Duplicate audio detected; existing recording is {dup.id}.",
            code="DUPLICATE_RECORDING",
        )

    rec.byte_size = actual_size
    rec.mime_type = detected_mime
    rec.sha256_checksum = checksum
    rec.duration_seconds = duration_seconds
    rec.upload_state = "validated"

    # Attempt heuristic call match if unmatched
    if rec.call_id is None:
        rec.match_status = "uncertain_review"
        rec.match_confidence = 0.0

    if not can_transition_processing_state(rec.processing_state, "queued"):
        raise ConflictError("Recording cannot transition to queued state.")
    rec.processing_state = "queued"

    job_idem = f"pipeline:{rec.organization_id}:{rec.id}:v1"
    job = ProcessingJob(
        organization_id=ctx.organization_id,
        recording_id=rec.id,
        job_type="recording_ai_pipeline",
        idempotency_key=job_idem,
        status="queued",
        request_id=get_request_id(),
    )
    session.add(job)
    session.flush()

    record_audit_event(
        session,
        organization_id=ctx.organization_id,
        actor_user_id=ctx.user_id,
        action="recording.finalized_and_queued",
        resource_type="recording",
        resource_id=str(rec.id),
        metadata={"byte_size": actual_size, "mime_type": detected_mime, "job_id": str(job.id)},
    )
    return rec, job, False


def resolve_recording_match(
    session: Session,
    *,
    ctx: TenantContext,
    recording_id: uuid.UUID,
    call_id: uuid.UUID,
) -> Recording:
    rec = session.scalar(
        select(Recording).where(
            Recording.id == recording_id,
            Recording.organization_id == ctx.organization_id,
        )
    )
    if rec is None:
        raise NotFoundError("Recording not found.")
    call = session.scalar(
        select(CallRecord).where(
            CallRecord.id == call_id, CallRecord.organization_id == ctx.organization_id
        )
    )
    if call is None:
        raise NotFoundError("Call record not found in active organization.")

    rec.call_id = call.id
    rec.match_status = "matched"
    rec.match_confidence = 1.0
    session.flush()
    record_audit_event(
        session,
        organization_id=ctx.organization_id,
        actor_user_id=ctx.user_id,
        action="recording.match_resolved",
        resource_type="recording",
        resource_id=str(rec.id),
        metadata={"call_id": str(call.id)},
    )
    return rec


def get_recording_playback_url(
    session: Session,
    *,
    ctx: TenantContext,
    settings: Settings,
    storage: StorageAdapter,
    recording_id: uuid.UUID,
) -> tuple[str, int]:
    rec = session.scalar(
        select(Recording).where(
            Recording.id == recording_id,
            Recording.organization_id == ctx.organization_id,
        )
    )
    if rec is None or rec.retention_state == "deleted":
        raise NotFoundError("Recording not found.")
    if (
        ctx.effective_scope in {AccessScope.SELF, AccessScope.ASSIGNED}
        and rec.uploaded_by_membership_id != ctx.membership_id
    ):
        raise NotFoundError("Recording not found.")

    ttl = settings.STORAGE_SIGNED_URL_TTL_SECONDS
    url = storage.generate_playback_url(rec.storage_key, ttl)
    record_audit_event(
        session,
        organization_id=ctx.organization_id,
        actor_user_id=ctx.user_id,
        action="recording.playback_url_issued",
        resource_type="recording",
        resource_id=str(rec.id),
        metadata={"ttl_seconds": ttl},
    )
    return url, ttl


def list_recordings_scoped(
    session: Session,
    *,
    ctx: TenantContext,
    processing_state: str | None = None,
    limit: int = 50,
    offset: int = 0,
) -> tuple[list[Recording], int]:
    stmt = select(Recording).where(
        Recording.organization_id == ctx.organization_id,
        Recording.retention_state != "deleted",
    )
    if processing_state:
        stmt = stmt.where(Recording.processing_state == processing_state)
    if ctx.effective_scope in {AccessScope.SELF, AccessScope.ASSIGNED}:
        stmt = stmt.where(Recording.uploaded_by_membership_id == ctx.membership_id)
    elif ctx.effective_scope in {AccessScope.TEAM, AccessScope.HIERARCHY}:
        stmt = stmt.where(Recording.uploaded_by_membership_id.in_(ctx.visible_membership_ids))
    rows = list(session.scalars(stmt.order_by(desc(Recording.created_at))).all())
    return rows[offset : offset + limit], len(rows)


def list_calls_scoped(
    session: Session,
    *,
    ctx: TenantContext,
    contact_id: uuid.UUID | None = None,
    lead_id: uuid.UUID | None = None,
    disposition: str | None = None,
    direction: str | None = None,
    limit: int = 50,
    offset: int = 0,
) -> tuple[list[CallRecord], int]:
    stmt = select(CallRecord).where(CallRecord.organization_id == ctx.organization_id)
    if contact_id is not None:
        stmt = stmt.where(CallRecord.contact_id == contact_id)
    if lead_id is not None:
        stmt = stmt.where(CallRecord.lead_id == lead_id)
    if disposition:
        stmt = stmt.where(CallRecord.disposition == disposition)
    if direction:
        stmt = stmt.where(CallRecord.direction == direction)
    if ctx.effective_scope in {AccessScope.SELF, AccessScope.ASSIGNED}:
        stmt = stmt.where(CallRecord.membership_id == ctx.membership_id)
    elif ctx.effective_scope in {AccessScope.TEAM, AccessScope.HIERARCHY}:
        stmt = stmt.where(CallRecord.membership_id.in_(ctx.visible_membership_ids))
    rows = list(session.scalars(stmt.order_by(desc(CallRecord.occurred_at))).all())
    return rows[offset : offset + limit], len(rows)


def get_call_scoped(
    session: Session,
    *,
    ctx: TenantContext,
    call_id: uuid.UUID,
) -> CallRecord:
    call = session.scalar(
        select(CallRecord).where(
            CallRecord.id == call_id,
            CallRecord.organization_id == ctx.organization_id,
        )
    )
    if call is None:
        raise NotFoundError("Call record not found.")
    if (
        ctx.effective_scope in {AccessScope.SELF, AccessScope.ASSIGNED}
        and call.membership_id != ctx.membership_id
    ):
        raise NotFoundError("Call record not found.")
    if (
        ctx.effective_scope in {AccessScope.TEAM, AccessScope.HIERARCHY}
        and call.membership_id not in ctx.visible_membership_ids
    ):
        raise NotFoundError("Call record not found.")
    return call


def record_telephony_webhook_event(
    session: Session,
    *,
    organization_id: uuid.UUID,
    provider: str,
    external_event_id: str,
    event_type: str,
    payload: dict[str, Any],
) -> tuple[ProviderWebhookEvent, bool]:
    """Idempotently accept inbound cloud-telephony webhook events (FR-CTI-002)."""
    existing = session.scalar(
        select(ProviderWebhookEvent).where(
            ProviderWebhookEvent.organization_id == organization_id,
            ProviderWebhookEvent.provider == provider,
            ProviderWebhookEvent.external_event_id == external_event_id,
        )
    )
    if existing is not None:
        return existing, True

    evt = ProviderWebhookEvent(
        organization_id=organization_id,
        provider=provider,
        external_event_id=external_event_id,
        event_type=event_type,
        status="accepted",
        payload_sanitized=payload,
    )
    session.add(evt)
    session.flush()
    return evt, False
