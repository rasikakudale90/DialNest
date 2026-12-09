"""AI processing worker orchestration, human correction provenance, and approval queue."""

from __future__ import annotations

import uuid
from collections.abc import Callable
from datetime import UTC, datetime, timedelta
from typing import Any

from sqlalchemy import select
from sqlalchemy.orm import Session

from dialnest_api.application.audit_service import record_audit_event
from dialnest_api.application.crm_service import create_task
from dialnest_api.application.notifications_service import emit_notification
from dialnest_api.core.errors import ConflictError, ForbiddenError, NotFoundError
from dialnest_api.core.logging import get_request_id
from dialnest_api.domain.rbac_catalogue import AccessScope
from dialnest_api.domain.recording_state import can_transition_processing_state
from dialnest_api.infrastructure.ai_provider import (
    AiProviderAdapter,
    PermanentAiProviderError,
    RetryableAiProviderError,
)
from dialnest_api.infrastructure.models_crm import Task
from dialnest_api.infrastructure.models_recordings import (
    AiAnalysisRun,
    AiApprovalQueueItem,
    AiAutonomyPolicy,
    AiInsight,
    ProcessingJob,
    Recording,
    ReviewDecision,
    Transcript,
    TranscriptSegment,
)
from dialnest_api.infrastructure.storage import StorageAdapter
from dialnest_api.infrastructure.tenancy import TenantContext, apply_pg_tenant_context

_DEFAULT_AUTONOMY_MODES: dict[str, str] = {
    "read_only_analysis": "auto_if_confident",
    "internal_draft": "review_required",
    "crm_update": "review_required",
    "external_message": "review_required",
}


def get_org_autonomy_mode(
    session: Session, *, organization_id: uuid.UUID, action_class: str
) -> tuple[str, float]:
    policy = session.scalar(
        select(AiAutonomyPolicy).where(
            AiAutonomyPolicy.organization_id == organization_id,
            AiAutonomyPolicy.action_class == action_class,
        )
    )
    if policy is None:
        return _DEFAULT_AUTONOMY_MODES.get(action_class, "review_required"), 0.75
    return policy.autonomy_mode, policy.confidence_threshold


def process_recording_job(
    session: Session,
    *,
    job_id: uuid.UUID,
    storage: StorageAdapter,
    ai_provider: AiProviderAdapter,
    prompt_version: str = "v1.0",
) -> ProcessingJob:
    """Execute one durable AI processing job safely under at-least-once delivery."""
    job = session.scalar(select(ProcessingJob).where(ProcessingJob.id == job_id))
    if job is None:
        raise NotFoundError("Processing job not found.")

    apply_pg_tenant_context(session, job.organization_id)

    # Idempotent exit if job is already completed or dead-lettered
    if job.status in {"completed", "dead_letter"}:
        return job

    rec = session.scalar(
        select(Recording).where(
            Recording.id == job.recording_id,
            Recording.organization_id == job.organization_id,
        )
    )
    if rec is None or rec.retention_state == "deleted":
        job.status = "dead_letter"
        job.last_error_category = "missing_recording"
        job.last_error_message = "Recording no longer exists or was deleted."
        session.flush()
        return job

    now = datetime.now(UTC)
    job.status = "running"
    job.attempt_count += 1
    job.heartbeat_at = now
    job.lease_expires_at = now + timedelta(minutes=5)
    if can_transition_processing_state(rec.processing_state, "processing"):
        rec.processing_state = "processing"
    session.flush()

    run = AiAnalysisRun(
        organization_id=job.organization_id,
        recording_id=rec.id,
        provider="pending",
        model_id="pending",
        prompt_version=prompt_version,
        status="running",
    )
    session.add(run)
    session.flush()

    try:
        audio_bytes = storage.read_bytes(rec.storage_key)
        output = ai_provider.analyze_audio(
            audio_bytes=audio_bytes,
            mime_type=rec.mime_type,
            prompt_version=prompt_version,
        )
    except RetryableAiProviderError as exc:
        run.status = "failed"
        run.error_message = str(exc)[:400]
        job.last_error_category = "provider_transient"
        job.last_error_message = str(exc)[:400]
        if job.attempt_count >= job.max_attempts:
            job.status = "dead_letter"
            rec.processing_state = "failed_terminal"
            rec.failure_category = "ai_retries_exhausted"
            rec.failure_reason = str(exc)[:400]
            emit_notification(
                session,
                organization_id=job.organization_id,
                recipient_membership_id=rec.uploaded_by_membership_id,
                event_type="ai.processing_failed",
                title="Recording AI processing failed",
                body="A call recording exhausted retries and requires manual retry.",
                idempotency_key=f"ai-failed:{job.id}",
                resource_type="recording",
                resource_id=str(rec.id),
            )
        else:
            job.status = "failed_retryable"
            backoff_seconds = min(300, 15 * (2 ** (job.attempt_count - 1)))
            job.next_retry_at = now + timedelta(seconds=backoff_seconds)
            rec.processing_state = "failed_retryable"
            rec.failure_category = "provider_transient"
            rec.failure_reason = str(exc)[:400]
        session.flush()
        return job
    except PermanentAiProviderError as exc:
        run.status = "failed"
        run.error_message = str(exc)[:400]
        job.status = "dead_letter"
        job.last_error_category = "provider_permanent"
        job.last_error_message = str(exc)[:400]
        rec.processing_state = "failed_terminal"
        rec.failure_category = "provider_permanent"
        rec.failure_reason = str(exc)[:400]
        emit_notification(
            session,
            organization_id=job.organization_id,
            recipient_membership_id=rec.uploaded_by_membership_id,
            event_type="ai.processing_failed",
            title="Recording AI processing failed",
            body="A call recording could not be processed automatically.",
            idempotency_key=f"ai-failed:{job.id}",
            resource_type="recording",
            resource_id=str(rec.id),
        )
        session.flush()
        return job

    run.provider = output.provider
    run.model_id = output.model_id
    run.status = "completed"
    run.input_tokens = output.input_tokens
    run.output_tokens = output.output_tokens
    run.audio_seconds_billed = rec.duration_seconds or 0
    run.completed_at = datetime.now(UTC)

    raw_full_text = "\n".join(f"{s.speaker_label}: {s.text}" for s in output.segments)

    # CRITICAL RULE (AI-011): Never overwrite existing human corrections on AI rerun!
    transcript = session.scalar(
        select(Transcript).where(
            Transcript.organization_id == job.organization_id,
            Transcript.recording_id == rec.id,
        )
    )
    if transcript is None:
        transcript = Transcript(
            organization_id=job.organization_id,
            recording_id=rec.id,
            language_code=output.language_code,
            raw_text=raw_full_text,
            model_run_id=run.id,
        )
        session.add(transcript)
        session.flush()
    else:
        # Update raw_text and model_run_id only; preserve corrected_text/corrected_by/corrected_at
        transcript.raw_text = raw_full_text
        transcript.language_code = output.language_code
        transcript.model_run_id = run.id
        session.flush()

    existing_segments = {
        s.segment_index: s
        for s in session.scalars(
            select(TranscriptSegment).where(TranscriptSegment.transcript_id == transcript.id)
        ).all()
    }
    segment_id_by_idx: dict[int, str] = {}
    for idx, seg in enumerate(output.segments):
        existing_seg = existing_segments.get(idx)
        if existing_seg is None:
            seg_row = TranscriptSegment(
                organization_id=job.organization_id,
                transcript_id=transcript.id,
                segment_index=idx,
                speaker_label=seg.speaker_label,
                start_ms=seg.start_ms,
                end_ms=seg.end_ms,
                text=seg.text,
                confidence=seg.confidence,
                is_uncertain=seg.is_uncertain,
            )
            session.add(seg_row)
            session.flush()
            segment_id_by_idx[idx] = str(seg_row.id)
        else:
            existing_seg.text = seg.text
            existing_seg.speaker_label = seg.speaker_label
            existing_seg.start_ms = seg.start_ms
            existing_seg.end_ms = seg.end_ms
            existing_seg.confidence = seg.confidence
            existing_seg.is_uncertain = seg.is_uncertain
            # Preserve existing_seg.corrected_text!
            segment_id_by_idx[idx] = str(existing_seg.id)

    # Preserve any human-verified insights on rerun; append/refresh unverified insights
    has_uncertain_insight = False
    existing_verified_types = {
        ins.insight_type
        for ins in session.scalars(
            select(AiInsight).where(
                AiInsight.organization_id == job.organization_id,
                AiInsight.recording_id == rec.id,
                AiInsight.is_human_verified.is_(True),
            )
        ).all()
    }
    for old_unverified in session.scalars(
        select(AiInsight).where(
            AiInsight.organization_id == job.organization_id,
            AiInsight.recording_id == rec.id,
            AiInsight.is_human_verified.is_(False),
        )
    ).all():
        session.delete(old_unverified)
    session.flush()

    for ins in output.insights:
        if ins.insight_type in existing_verified_types:
            continue
        needs_rev = ins.confidence_label in {"low", "insufficient_evidence"} or (
            ins.confidence_score < 0.7
        )
        if needs_rev:
            has_uncertain_insight = True
        ev_ids = [
            segment_id_by_idx[i] for i in ins.evidence_segment_indices if i in segment_id_by_idx
        ]
        session.add(
            AiInsight(
                organization_id=job.organization_id,
                recording_id=rec.id,
                analysis_run_id=run.id,
                insight_type=ins.insight_type,
                content_text=ins.content_text,
                claim_kind=ins.claim_kind,
                confidence_label=ins.confidence_label,
                needs_review=needs_rev,
                evidence_segment_ids=ev_ids,
            )
        )

    for act in output.proposed_actions:
        mode, threshold = get_org_autonomy_mode(
            session, organization_id=job.organization_id, action_class=act.action_class
        )
        if mode == "disabled":
            continue
        existing_approval = session.scalar(
            select(AiApprovalQueueItem).where(
                AiApprovalQueueItem.organization_id == job.organization_id,
                AiApprovalQueueItem.recording_id == rec.id,
                AiApprovalQueueItem.action_type == act.action_type,
                AiApprovalQueueItem.status.in_(["pending", "approved", "edited_approved"]),
            )
        )
        if existing_approval is not None:
            continue
        ev_ids = [
            segment_id_by_idx[i] for i in act.evidence_segment_indices if i in segment_id_by_idx
        ]
        item = AiApprovalQueueItem(
            organization_id=job.organization_id,
            recording_id=rec.id,
            action_class=act.action_class,
            action_type=act.action_type,
            status="pending",
            proposed_payload=act.payload,
            evidence_segment_ids=ev_ids,
            confidence_label=act.confidence_label,
        )
        session.add(item)
        session.flush()

        # Auto-execute ONLY when org explicitly enabled auto_if_confident & confidence meets bar
        if (
            mode == "auto_if_confident"
            and act.action_class != "external_message"
            and act.confidence_score >= threshold
            and act.action_type == "create_task"
        ):
            session.add(
                Task(
                    organization_id=job.organization_id,
                    title=str(act.payload.get("title", "AI Follow-up")),
                    assigned_to_membership_id=rec.uploaded_by_membership_id,
                    team_id=rec.team_id,
                    priority=str(act.payload.get("priority", "medium")),
                    due_at=None,
                    source="ai_approved",
                    created_by_user_id=uuid.UUID(int=0),
                )
            )
            item.status = "approved"
            item.approved_payload = act.payload
            item.reviewed_at = datetime.now(UTC)
        elif item.status == "pending":
            emit_notification(
                session,
                organization_id=job.organization_id,
                recipient_membership_id=rec.uploaded_by_membership_id,
                event_type="ai.approval_required",
                title="AI follow-up suggestion awaiting approval",
                body="An AI-suggested action is waiting in your approval queue.",
                idempotency_key=f"ai-approval:{item.id}",
                resource_type="recording",
                resource_id=str(rec.id),
            )

    rec.processing_state = "completed"
    if rec.review_state == "not_required":
        rec.review_state = "awaiting_review" if has_uncertain_insight else "not_required"
    rec.failure_category = None
    rec.failure_reason = None
    job.status = "completed"
    job.lease_expires_at = None
    emit_notification(
        session,
        organization_id=job.organization_id,
        recipient_membership_id=rec.uploaded_by_membership_id,
        event_type="ai.processing_completed",
        title="Call intelligence ready",
        body="Summary and insights are ready to review for your call recording.",
        idempotency_key=f"ai-complete:{job.id}",
        resource_type="recording",
        resource_id=str(rec.id),
    )
    session.flush()
    return job


def reap_stale_processing_jobs(session: Session) -> int:
    """Recover crashed worker jobs whose lease expired without heartbeat (SRS §10.5)."""
    now = datetime.now(UTC)
    stale_jobs = list(
        session.scalars(
            select(ProcessingJob).where(
                ProcessingJob.status == "running",
                ProcessingJob.lease_expires_at < now,
            )
        ).all()
    )
    for job in stale_jobs:
        if job.attempt_count >= job.max_attempts:
            job.status = "dead_letter"
            job.last_error_category = "worker_lease_expired"
        else:
            job.status = "failed_retryable"
            job.next_retry_at = now + timedelta(seconds=15)
            job.last_error_category = "worker_lease_expired"
        rec = session.scalar(select(Recording).where(Recording.id == job.recording_id))
        if rec is not None:
            rec.processing_state = (
                "failed_terminal" if job.status == "dead_letter" else "failed_retryable"
            )
            rec.failure_category = "worker_lease_expired"
            rec.failure_reason = "Processing worker stopped responding; job marked recoverable."
    session.flush()
    return len(stale_jobs)


def correct_transcript_segment(
    session: Session,
    *,
    ctx: TenantContext,
    segment_id: uuid.UUID,
    corrected_text: str,
    reason: str | None = None,
) -> TranscriptSegment:
    seg = session.scalar(
        select(TranscriptSegment).where(
            TranscriptSegment.id == segment_id,
            TranscriptSegment.organization_id == ctx.organization_id,
        )
    )
    if seg is None:
        raise NotFoundError("Transcript segment not found.")

    transcript = session.scalar(select(Transcript).where(Transcript.id == seg.transcript_id))
    old_val = seg.corrected_text if seg.corrected_text is not None else seg.text
    seg.corrected_text = corrected_text.strip()
    if transcript is not None:
        transcript.corrected_by_user_id = ctx.user_id
        transcript.corrected_at = datetime.now(UTC)
        rec = session.scalar(select(Recording).where(Recording.id == transcript.recording_id))
        if rec is not None:
            rec.review_state = "corrected"

    session.add(
        ReviewDecision(
            organization_id=ctx.organization_id,
            target_type="transcript_segment",
            target_id=seg.id,
            analysis_run_id=transcript.model_run_id if transcript else None,
            reviewer_user_id=ctx.user_id,
            old_value=old_val,
            new_value=seg.corrected_text,
            reason=reason,
        )
    )
    session.flush()
    record_audit_event(
        session,
        organization_id=ctx.organization_id,
        actor_user_id=ctx.user_id,
        action="ai.transcript_corrected",
        resource_type="transcript_segment",
        resource_id=str(seg.id),
    )
    return seg


def correct_ai_insight(
    session: Session,
    *,
    ctx: TenantContext,
    insight_id: uuid.UUID,
    human_override_text: str,
    reason: str | None = None,
) -> AiInsight:
    ins = session.scalar(
        select(AiInsight).where(
            AiInsight.id == insight_id,
            AiInsight.organization_id == ctx.organization_id,
        )
    )
    if ins is None:
        raise NotFoundError("AI insight not found.")

    old_val = ins.human_override_text if ins.human_override_text is not None else ins.content_text
    ins.human_override_text = human_override_text.strip()
    ins.is_human_verified = True
    ins.needs_review = False

    session.add(
        ReviewDecision(
            organization_id=ctx.organization_id,
            target_type="ai_insight",
            target_id=ins.id,
            analysis_run_id=ins.analysis_run_id,
            reviewer_user_id=ctx.user_id,
            old_value=old_val,
            new_value=ins.human_override_text,
            reason=reason,
        )
    )
    session.flush()
    record_audit_event(
        session,
        organization_id=ctx.organization_id,
        actor_user_id=ctx.user_id,
        action="ai.insight_verified",
        resource_type="ai_insight",
        resource_id=str(ins.id),
    )
    return ins


def review_ai_approval_item(
    session: Session,
    *,
    ctx: TenantContext,
    item_id: uuid.UUID,
    decision: str,
    edited_payload: dict[str, Any] | None = None,
) -> AiApprovalQueueItem:
    item = session.scalar(
        select(AiApprovalQueueItem).where(
            AiApprovalQueueItem.id == item_id,
            AiApprovalQueueItem.organization_id == ctx.organization_id,
        )
    )
    if item is None:
        raise NotFoundError("Approval item not found.")
    if item.status != "pending":
        raise ConflictError(f"Approval item is already {item.status}.")
    if decision not in {"approve", "edit_approve", "reject"}:
        raise ConflictError("Invalid approval decision.")

    item.reviewed_by_user_id = ctx.user_id
    item.reviewed_at = datetime.now(UTC)

    if decision == "reject":
        item.status = "rejected"
        session.flush()
        record_audit_event(
            session,
            organization_id=ctx.organization_id,
            actor_user_id=ctx.user_id,
            action="ai.approval_rejected",
            resource_type="ai_approval_queue",
            resource_id=str(item.id),
        )
        return item

    final_payload = edited_payload if edited_payload is not None else dict(item.proposed_payload)
    item.approved_payload = final_payload
    item.status = "edited_approved" if edited_payload is not None else "approved"

    if item.action_type == "create_task":
        raw_due = final_payload.get("due_at")
        parsed_due = datetime.fromisoformat(raw_due) if isinstance(raw_due, str) else None
        create_task(
            session,
            ctx=ctx,
            title=str(final_payload.get("title", "AI Follow-up")),
            priority=str(final_payload.get("priority", "medium")),
            due_at=parsed_due,
            source="ai_approved",
        )

    session.flush()
    record_audit_event(
        session,
        organization_id=ctx.organization_id,
        actor_user_id=ctx.user_id,
        action=f"ai.approval_{item.status}",
        resource_type="ai_approval_queue",
        resource_id=str(item.id),
    )
    return item


def retry_recording_processing(
    session: Session,
    *,
    ctx: TenantContext,
    recording_id: uuid.UUID,
) -> tuple[Recording, ProcessingJob]:
    """Authorize and enqueue manual retry for an eligible recording without erasing reviews."""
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
        raise ForbiddenError("You do not have permission to retry this recording.")
    if rec.upload_state != "validated":
        raise ConflictError(
            "Only validated recordings can be retried; re-upload invalid audio instead."
        )
    if rec.processing_state not in {"failed_retryable", "failed_terminal", "completed"}:
        raise ConflictError(
            f"Recording in state '{rec.processing_state}' is not eligible for manual retry."
        )
    if not can_transition_processing_state(rec.processing_state, "queued"):
        raise ConflictError("Recording cannot transition to queued state.")

    rec.processing_state = "queued"
    rec.failure_category = None
    rec.failure_reason = None

    job = ProcessingJob(
        organization_id=ctx.organization_id,
        recording_id=rec.id,
        job_type="recording_ai_pipeline",
        idempotency_key=f"pipeline:{ctx.organization_id}:{rec.id}:manual:{uuid.uuid4().hex[:12]}",
        status="queued",
        request_id=get_request_id(),
    )
    session.add(job)
    session.flush()
    record_audit_event(
        session,
        organization_id=ctx.organization_id,
        actor_user_id=ctx.user_id,
        action="recording.manual_retry_queued",
        resource_type="recording",
        resource_id=str(rec.id),
        metadata={"job_id": str(job.id)},
    )
    return rec, job


def dispatch_queued_outbox_jobs(
    session: Session,
    *,
    broker_sender: Callable[[uuid.UUID], None],
    limit: int = 50,
) -> int:
    """Relay queued/due transactional outbox jobs to Celery idempotently."""
    now = datetime.now(UTC)
    jobs = list(
        session.scalars(
            select(ProcessingJob)
            .where(
                ProcessingJob.status.in_(["queued", "failed_retryable"]),
                ProcessingJob.dispatched_at.is_(None),
            )
            .limit(limit)
        ).all()
    )
    dispatched = 0
    for job in jobs:
        if job.next_retry_at is not None:
            retry_at = (
                job.next_retry_at
                if job.next_retry_at.tzinfo
                else job.next_retry_at.replace(tzinfo=UTC)
            )
            if retry_at > now:
                continue
        broker_sender(job.id)
        job.dispatched_at = now
        dispatched += 1
    session.flush()
    return dispatched
