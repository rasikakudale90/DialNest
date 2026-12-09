"""Retention policy, legal hold, and cascading recording deletion lifecycle (FR-GOV-002)."""

from __future__ import annotations

import uuid
from datetime import UTC, datetime, timedelta

from sqlalchemy import desc, select
from sqlalchemy.orm import Session

from dialnest_api.application.audit_service import record_audit_event
from dialnest_api.core.errors import NotFoundError
from dialnest_api.infrastructure.models import Organization
from dialnest_api.infrastructure.models_governance import DeletionRequest, RetentionPolicy
from dialnest_api.infrastructure.models_recordings import (
    AiAnalysisRun,
    AiApprovalQueueItem,
    AiInsight,
    Recording,
    Transcript,
    TranscriptSegment,
)
from dialnest_api.infrastructure.storage import StorageAdapter
from dialnest_api.infrastructure.tenancy import TenantContext


def get_or_create_retention_policy(
    session: Session, *, organization_id: uuid.UUID
) -> RetentionPolicy:
    policy = session.scalar(
        select(RetentionPolicy).where(RetentionPolicy.organization_id == organization_id)
    )
    if policy is None:
        policy = RetentionPolicy(organization_id=organization_id)
        session.add(policy)
        session.flush()
    return policy


def update_retention_policy(
    session: Session,
    *,
    ctx: TenantContext,
    recording_retention_days: int,
    transcript_retention_days: int,
    audit_retention_days: int,
    legal_hold_enabled: bool,
) -> RetentionPolicy:
    policy = get_or_create_retention_policy(session, organization_id=ctx.organization_id)
    policy.recording_retention_days = recording_retention_days
    policy.transcript_retention_days = transcript_retention_days
    policy.audit_retention_days = audit_retention_days
    policy.legal_hold_enabled = legal_hold_enabled
    policy.updated_by_user_id = ctx.user_id
    session.flush()
    record_audit_event(
        session,
        organization_id=ctx.organization_id,
        actor_user_id=ctx.user_id,
        action="governance.retention_policy_updated",
        resource_type="retention_policy",
        resource_id=str(policy.id),
        metadata={
            "recording_retention_days": recording_retention_days,
            "legal_hold_enabled": legal_hold_enabled,
        },
    )
    return policy


def set_recording_legal_hold(
    session: Session,
    *,
    ctx: TenantContext,
    recording_id: uuid.UUID,
    hold: bool,
) -> Recording:
    rec = session.scalar(
        select(Recording).where(
            Recording.id == recording_id,
            Recording.organization_id == ctx.organization_id,
        )
    )
    if rec is None or rec.retention_state == "deleted":
        raise NotFoundError("Recording not found.")
    rec.retention_state = "legal_hold" if hold else "active"
    session.flush()
    record_audit_event(
        session,
        organization_id=ctx.organization_id,
        actor_user_id=ctx.user_id,
        action="governance.legal_hold_updated",
        resource_type="recording",
        resource_id=str(rec.id),
        metadata={"legal_hold": hold},
    )
    return rec


def execute_recording_deletion(
    session: Session,
    *,
    ctx: TenantContext,
    storage: StorageAdapter,
    recording_id: uuid.UUID,
) -> DeletionRequest:
    """Apply policy & legal holds, then erase source audio and derived AI artifacts."""
    rec = session.scalar(
        select(Recording).where(
            Recording.id == recording_id,
            Recording.organization_id == ctx.organization_id,
        )
    )
    if rec is None:
        raise NotFoundError("Recording not found.")

    org_policy = get_or_create_retention_policy(session, organization_id=ctx.organization_id)

    req = DeletionRequest(
        organization_id=ctx.organization_id,
        requested_by_user_id=ctx.user_id,
        target_type="recording",
        target_id=rec.id,
        status="pending",
    )
    session.add(req)
    session.flush()

    if org_policy.legal_hold_enabled or rec.retention_state == "legal_hold":
        req.status = "blocked_legal_hold"
        req.block_reason = "Deletion blocked by active organization or recording legal hold policy."
        session.flush()
        record_audit_event(
            session,
            organization_id=ctx.organization_id,
            actor_user_id=ctx.user_id,
            action="governance.deletion_blocked",
            resource_type="recording",
            resource_id=str(rec.id),
            outcome="denied",
            metadata={"deletion_request_id": str(req.id)},
        )
        return req

    # Erase private storage object
    storage.delete_object(rec.storage_key)

    # Erase derived AI artifacts (segments, transcripts, insights, approvals, runs)
    deleted_segments = 0
    deleted_transcripts = 0
    for tr in session.scalars(
        select(Transcript).where(
            Transcript.organization_id == ctx.organization_id,
            Transcript.recording_id == rec.id,
        )
    ).all():
        for seg in session.scalars(
            select(TranscriptSegment).where(TranscriptSegment.transcript_id == tr.id)
        ).all():
            session.delete(seg)
            deleted_segments += 1
        session.delete(tr)
        deleted_transcripts += 1

    deleted_insights = 0
    for ins in session.scalars(
        select(AiInsight).where(
            AiInsight.organization_id == ctx.organization_id,
            AiInsight.recording_id == rec.id,
        )
    ).all():
        session.delete(ins)
        deleted_insights += 1

    deleted_approvals = 0
    for app_item in session.scalars(
        select(AiApprovalQueueItem).where(
            AiApprovalQueueItem.organization_id == ctx.organization_id,
            AiApprovalQueueItem.recording_id == rec.id,
        )
    ).all():
        session.delete(app_item)
        deleted_approvals += 1

    for run in session.scalars(
        select(AiAnalysisRun).where(
            AiAnalysisRun.organization_id == ctx.organization_id,
            AiAnalysisRun.recording_id == rec.id,
        )
    ).all():
        session.delete(run)

    rec.retention_state = "deleted"
    rec.processing_state = "cancelled"
    rec.sha256_checksum = None

    req.status = "completed"
    req.completed_at = datetime.now(UTC)
    req.deleted_artifacts_summary = {
        "storage_object_deleted": True,
        "transcripts_deleted": deleted_transcripts,
        "transcript_segments_deleted": deleted_segments,
        "ai_insights_deleted": deleted_insights,
        "ai_approvals_deleted": deleted_approvals,
    }
    session.flush()

    record_audit_event(
        session,
        organization_id=ctx.organization_id,
        actor_user_id=ctx.user_id,
        action="governance.recording_deleted",
        resource_type="recording",
        resource_id=str(rec.id),
        metadata={"deletion_request_id": str(req.id), **req.deleted_artifacts_summary},
    )
    return req


def list_deletion_requests(
    session: Session, *, organization_id: uuid.UUID, limit: int = 50
) -> list[DeletionRequest]:
    return list(
        session.scalars(
            select(DeletionRequest)
            .where(DeletionRequest.organization_id == organization_id)
            .order_by(desc(DeletionRequest.created_at))
            .limit(limit)
        ).all()
    )


def run_retention_sweep(
    session: Session,
    *,
    storage: StorageAdapter,
    organization_id: uuid.UUID | None = None,
    actor_user_id: uuid.UUID | None = None,
    now_utc: datetime | None = None,
) -> dict[str, int]:
    """Delete expired recordings per org retention policy while honoring legal holds."""
    now = now_utc or datetime.now(UTC)
    system_actor = actor_user_id or uuid.UUID(int=0)

    org_stmt = select(Organization).where(Organization.lifecycle_state == "active")
    if organization_id is not None:
        org_stmt = org_stmt.where(Organization.id == organization_id)
    orgs = list(session.scalars(org_stmt).all())

    deleted_count = 0
    skipped_legal_hold = 0

    for org in orgs:
        policy = get_or_create_retention_policy(session, organization_id=org.id)
        if policy.legal_hold_enabled:
            skipped_legal_hold += 1
            continue

        cutoff = now - timedelta(days=policy.recording_retention_days)
        candidates = list(
            session.scalars(
                select(Recording).where(
                    Recording.organization_id == org.id,
                    Recording.retention_state != "deleted",
                )
            ).all()
        )
        for rec in candidates:
            if rec.retention_state == "legal_hold":
                skipped_legal_hold += 1
                continue
            created = (
                rec.created_at if rec.created_at.tzinfo else rec.created_at.replace(tzinfo=UTC)
            )
            if created >= cutoff:
                continue

            storage.delete_object(rec.storage_key)
            for tr in session.scalars(
                select(Transcript).where(
                    Transcript.organization_id == org.id, Transcript.recording_id == rec.id
                )
            ).all():
                for seg in session.scalars(
                    select(TranscriptSegment).where(TranscriptSegment.transcript_id == tr.id)
                ).all():
                    session.delete(seg)
                session.delete(tr)
            for ins in session.scalars(
                select(AiInsight).where(
                    AiInsight.organization_id == org.id, AiInsight.recording_id == rec.id
                )
            ).all():
                session.delete(ins)
            for app_item in session.scalars(
                select(AiApprovalQueueItem).where(
                    AiApprovalQueueItem.organization_id == org.id,
                    AiApprovalQueueItem.recording_id == rec.id,
                )
            ).all():
                session.delete(app_item)
            for run in session.scalars(
                select(AiAnalysisRun).where(
                    AiAnalysisRun.organization_id == org.id,
                    AiAnalysisRun.recording_id == rec.id,
                )
            ).all():
                session.delete(run)

            rec.retention_state = "deleted"
            rec.processing_state = "cancelled"
            rec.sha256_checksum = None
            req = DeletionRequest(
                organization_id=org.id,
                requested_by_user_id=system_actor,
                target_type="recording",
                target_id=rec.id,
                status="completed",
                deleted_artifacts_summary={"sweep": True, "storage_object_deleted": True},
                completed_at=now,
            )
            session.add(req)
            session.flush()
            record_audit_event(
                session,
                organization_id=org.id,
                actor_user_id=actor_user_id,
                actor_type="user" if actor_user_id else "system",
                action="governance.retention_sweep_deleted",
                resource_type="recording",
                resource_id=str(rec.id),
                metadata={"retention_days": policy.recording_retention_days},
            )
            deleted_count += 1

    return {
        "checked_organizations": len(orgs),
        "deleted_recordings": deleted_count,
        "skipped_legal_hold": skipped_legal_hold,
    }
