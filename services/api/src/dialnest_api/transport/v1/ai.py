"""AI transcript, evidence-linked insights, human corrections, autonomy policy & approvals."""

from __future__ import annotations

import uuid
from typing import Any, Literal

from fastapi import APIRouter, Depends
from pydantic import BaseModel, Field
from sqlalchemy import select
from sqlalchemy.orm import Session

from dialnest_api.application.ai_service import (
    correct_ai_insight,
    correct_transcript_segment,
    get_org_autonomy_mode,
    review_ai_approval_item,
)
from dialnest_api.application.audit_service import record_audit_event
from dialnest_api.application.auth_dependencies import get_db, require_permission
from dialnest_api.core.errors import NotFoundError
from dialnest_api.domain.rbac_catalogue import Permission
from dialnest_api.infrastructure.models_recordings import (
    AiApprovalQueueItem,
    AiAutonomyPolicy,
    AiInsight,
    Recording,
    Transcript,
    TranscriptSegment,
)
from dialnest_api.infrastructure.tenancy import TenantContext

router = APIRouter(prefix="/ai", tags=["AI Intelligence"])


class CorrectSegmentRequest(BaseModel):
    corrected_text: str = Field(min_length=1, max_length=5000)
    reason: str | None = Field(default=None, max_length=300)


class CorrectInsightRequest(BaseModel):
    human_override_text: str = Field(min_length=1, max_length=5000)
    reason: str | None = Field(default=None, max_length=300)


class UpdateAutonomyPolicyRequest(BaseModel):
    action_class: Literal["read_only_analysis", "internal_draft", "crm_update", "external_message"]
    autonomy_mode: Literal["review_required", "auto_if_confident", "disabled"]
    confidence_threshold: float = Field(default=0.75, ge=0.0, le=1.0)


class ApprovalDecisionRequest(BaseModel):
    decision: Literal["approve", "edit_approve", "reject"]
    edited_payload: dict[str, Any] | None = None


@router.get("/recordings/{recording_id}/intelligence")
def get_recording_intelligence(
    recording_id: uuid.UUID,
    ctx: TenantContext = Depends(require_permission(Permission.AI_READ.value)),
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

    transcript = session.scalar(
        select(Transcript).where(
            Transcript.organization_id == ctx.organization_id,
            Transcript.recording_id == recording_id,
        )
    )
    segments = (
        list(
            session.scalars(
                select(TranscriptSegment)
                .where(
                    TranscriptSegment.organization_id == ctx.organization_id,
                    TranscriptSegment.transcript_id == transcript.id,
                )
                .order_by(TranscriptSegment.segment_index)
            ).all()
        )
        if transcript
        else []
    )
    insights = list(
        session.scalars(
            select(AiInsight).where(
                AiInsight.organization_id == ctx.organization_id,
                AiInsight.recording_id == recording_id,
            )
        ).all()
    )
    return {
        "recording_id": str(rec.id),
        "processing_state": rec.processing_state,
        "review_state": rec.review_state,
        "transcript": {
            "id": str(transcript.id),
            "language_code": transcript.language_code,
            "raw_text": transcript.raw_text,
            "segments": [
                {
                    "id": str(s.id),
                    "index": s.segment_index,
                    "speaker_label": s.speaker_label,
                    "start_ms": s.start_ms,
                    "end_ms": s.end_ms,
                    "text": s.text,
                    "corrected_text": s.corrected_text,
                    "confidence": s.confidence,
                    "is_uncertain": s.is_uncertain,
                }
                for s in segments
            ],
        }
        if transcript
        else None,
        "insights": [
            {
                "id": str(i.id),
                "insight_type": i.insight_type,
                "content_text": i.content_text,
                "human_override_text": i.human_override_text,
                "is_human_verified": i.is_human_verified,
                "claim_kind": i.claim_kind,
                "confidence_label": i.confidence_label,
                "needs_review": i.needs_review,
                "evidence_segment_ids": i.evidence_segment_ids,
            }
            for i in insights
        ],
    }


@router.patch("/segments/{segment_id}/correction")
def patch_segment_correction(
    segment_id: uuid.UUID,
    body: CorrectSegmentRequest,
    ctx: TenantContext = Depends(require_permission(Permission.AI_REVIEW.value)),
    session: Session = Depends(get_db),
) -> dict[str, Any]:
    seg = correct_transcript_segment(
        session,
        ctx=ctx,
        segment_id=segment_id,
        corrected_text=body.corrected_text,
        reason=body.reason,
    )
    return {
        "segment_id": str(seg.id),
        "original_text": seg.text,
        "corrected_text": seg.corrected_text,
    }


@router.patch("/insights/{insight_id}/correction")
def patch_insight_correction(
    insight_id: uuid.UUID,
    body: CorrectInsightRequest,
    ctx: TenantContext = Depends(require_permission(Permission.AI_REVIEW.value)),
    session: Session = Depends(get_db),
) -> dict[str, Any]:
    ins = correct_ai_insight(
        session,
        ctx=ctx,
        insight_id=insight_id,
        human_override_text=body.human_override_text,
        reason=body.reason,
    )
    return {
        "insight_id": str(ins.id),
        "original_content": ins.content_text,
        "human_override_text": ins.human_override_text,
        "is_human_verified": ins.is_human_verified,
    }


@router.put("/autonomy-policies")
def put_autonomy_policy(
    body: UpdateAutonomyPolicyRequest,
    ctx: TenantContext = Depends(require_permission(Permission.AI_POLICY_MANAGE.value)),
    session: Session = Depends(get_db),
) -> dict[str, Any]:
    policy = session.scalar(
        select(AiAutonomyPolicy).where(
            AiAutonomyPolicy.organization_id == ctx.organization_id,
            AiAutonomyPolicy.action_class == body.action_class,
        )
    )
    if policy is None:
        policy = AiAutonomyPolicy(
            organization_id=ctx.organization_id,
            action_class=body.action_class,
        )
        session.add(policy)
    policy.autonomy_mode = body.autonomy_mode
    policy.confidence_threshold = body.confidence_threshold
    session.flush()
    record_audit_event(
        session,
        organization_id=ctx.organization_id,
        actor_user_id=ctx.user_id,
        action="ai.autonomy_policy_updated",
        resource_type="ai_autonomy_policy",
        resource_id=str(policy.id),
        metadata={"action_class": policy.action_class, "mode": policy.autonomy_mode},
    )
    return {
        "action_class": policy.action_class,
        "autonomy_mode": policy.autonomy_mode,
        "confidence_threshold": policy.confidence_threshold,
    }


@router.get("/autonomy-policies/{action_class}")
def get_autonomy_policy(
    action_class: str,
    ctx: TenantContext = Depends(require_permission(Permission.AI_READ.value)),
    session: Session = Depends(get_db),
) -> dict[str, Any]:
    mode, threshold = get_org_autonomy_mode(
        session, organization_id=ctx.organization_id, action_class=action_class
    )
    return {
        "action_class": action_class,
        "autonomy_mode": mode,
        "confidence_threshold": threshold,
    }


@router.get("/approvals")
def list_approvals(
    status_filter: str = "pending",
    ctx: TenantContext = Depends(require_permission(Permission.AI_REVIEW.value)),
    session: Session = Depends(get_db),
) -> list[dict[str, Any]]:
    rows = list(
        session.scalars(
            select(AiApprovalQueueItem).where(
                AiApprovalQueueItem.organization_id == ctx.organization_id,
                AiApprovalQueueItem.status == status_filter,
            )
        ).all()
    )
    return [
        {
            "id": str(item.id),
            "recording_id": str(item.recording_id),
            "action_class": item.action_class,
            "action_type": item.action_type,
            "status": item.status,
            "proposed_payload": item.proposed_payload,
            "confidence_label": item.confidence_label,
            "evidence_segment_ids": item.evidence_segment_ids,
        }
        for item in rows
    ]


@router.post("/approvals/{item_id}/decision")
def post_approval_decision(
    item_id: uuid.UUID,
    body: ApprovalDecisionRequest,
    ctx: TenantContext = Depends(require_permission(Permission.AI_REVIEW.value)),
    session: Session = Depends(get_db),
) -> dict[str, Any]:
    item = review_ai_approval_item(
        session,
        ctx=ctx,
        item_id=item_id,
        decision=body.decision,
        edited_payload=body.edited_payload,
    )
    return {
        "id": str(item.id),
        "status": item.status,
        "approved_payload": item.approved_payload,
    }
