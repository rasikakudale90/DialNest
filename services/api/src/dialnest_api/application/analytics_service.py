"""Role-scoped analytics service distinguishing unavailable vs zero with audited CSV export."""

from __future__ import annotations

import csv
import io
from datetime import UTC, datetime
from typing import Any

from sqlalchemy import select
from sqlalchemy.orm import Session

from dialnest_api.application.audit_service import record_audit_event
from dialnest_api.domain.rbac_catalogue import AccessScope
from dialnest_api.infrastructure.models_crm import Opportunity, PipelineStage, Task
from dialnest_api.infrastructure.models_recordings import CallRecord, Recording
from dialnest_api.infrastructure.tenancy import TenantContext


def _sanitize_csv_cell(value: object) -> str:
    """Prevent spreadsheet CSV formula injection on exported cells."""
    text = str(value) if value is not None else ""
    if text and text[0] in {"=", "+", "-", "@", "\t", "\r"}:
        return "'" + text
    return text


def get_scoped_analytics_summary(
    session: Session,
    *,
    ctx: TenantContext,
    from_dt: datetime | None = None,
    to_dt: datetime | None = None,
) -> dict[str, Any]:
    """Compute role- and hierarchy-scoped CRM, call, recording, and follow-up metrics."""
    now = datetime.now(UTC)

    # 1. Pipeline summary
    deal_stmt = select(Opportunity).where(
        Opportunity.organization_id == ctx.organization_id,
        Opportunity.is_archived.is_(False),
    )
    if ctx.effective_scope in {AccessScope.SELF, AccessScope.ASSIGNED}:
        deal_stmt = deal_stmt.where(Opportunity.owner_membership_id == ctx.membership_id)
    elif ctx.effective_scope in {AccessScope.TEAM, AccessScope.HIERARCHY}:
        deal_stmt = deal_stmt.where(Opportunity.owner_membership_id.in_(ctx.visible_membership_ids))
    deals = list(session.scalars(deal_stmt).all())

    stage_names = {
        s.id: s.name
        for s in session.scalars(
            select(PipelineStage).where(PipelineStage.organization_id == ctx.organization_id)
        ).all()
    }
    pipeline_breakdown: dict[str, dict[str, int]] = {}
    for d in deals:
        s_name = stage_names.get(d.stage_id, "Unknown")
        bucket = pipeline_breakdown.setdefault(s_name, {"count": 0, "amount_minor": 0})
        bucket["count"] += 1
        bucket["amount_minor"] += d.amount_minor or 0

    # 2. Calls & Recording Coverage (explicitly distinguish unavailable vs zero!)
    call_stmt = select(CallRecord).where(CallRecord.organization_id == ctx.organization_id)
    if from_dt:
        call_stmt = call_stmt.where(CallRecord.occurred_at >= from_dt)
    if to_dt:
        call_stmt = call_stmt.where(CallRecord.occurred_at <= to_dt)
    if ctx.effective_scope in {AccessScope.SELF, AccessScope.ASSIGNED}:
        call_stmt = call_stmt.where(CallRecord.membership_id == ctx.membership_id)
    elif ctx.effective_scope in {AccessScope.TEAM, AccessScope.HIERARCHY}:
        call_stmt = call_stmt.where(CallRecord.membership_id.in_(ctx.visible_membership_ids))
    calls = list(session.scalars(call_stmt).all())

    rec_stmt = select(Recording).where(
        Recording.organization_id == ctx.organization_id,
        Recording.retention_state != "deleted",
    )
    if ctx.effective_scope in {AccessScope.SELF, AccessScope.ASSIGNED}:
        rec_stmt = rec_stmt.where(Recording.uploaded_by_membership_id == ctx.membership_id)
    elif ctx.effective_scope in {AccessScope.TEAM, AccessScope.HIERARCHY}:
        rec_stmt = rec_stmt.where(
            Recording.uploaded_by_membership_id.in_(ctx.visible_membership_ids)
        )
    recordings = list(session.scalars(rec_stmt).all())

    calls_with_duration = [c.duration_seconds for c in calls if c.duration_seconds is not None]
    total_talk_seconds: int | None = sum(calls_with_duration) if calls_with_duration else None
    calls_without_recording = max(0, len(calls) - len([r for r in recordings if r.call_id]))

    # 3. Tasks & Overdue Follow-ups
    task_stmt = select(Task).where(Task.organization_id == ctx.organization_id)
    if ctx.effective_scope in {AccessScope.SELF, AccessScope.ASSIGNED}:
        task_stmt = task_stmt.where(Task.assigned_to_membership_id == ctx.membership_id)
    elif ctx.effective_scope in {AccessScope.TEAM, AccessScope.HIERARCHY}:
        task_stmt = task_stmt.where(Task.assigned_to_membership_id.in_(ctx.visible_membership_ids))
    tasks = list(session.scalars(task_stmt).all())

    overdue_tasks = 0
    for t in tasks:
        if t.status in {"open", "in_progress"} and t.due_at is not None:
            due = t.due_at if t.due_at.tzinfo else t.due_at.replace(tzinfo=UTC)
            if due < now:
                overdue_tasks += 1

    return {
        "scope": ctx.effective_scope.value,
        "freshness_utc": now.isoformat(),
        "period": {
            "from": from_dt.isoformat() if from_dt else None,
            "to": to_dt.isoformat() if to_dt else None,
        },
        "pipeline": {
            "total_deals": len(deals),
            "by_stage": pipeline_breakdown,
        },
        "calls_and_recordings": {
            "total_calls": len(calls),
            "connected_calls": sum(1 for c in calls if (c.duration_seconds or 0) > 0),
            "total_talk_seconds": total_talk_seconds,
            "talk_time_status": "measured" if total_talk_seconds is not None else "unavailable",
            "recordings_total": len(recordings),
            "recordings_completed": sum(1 for r in recordings if r.processing_state == "completed"),
            "recordings_failed": sum(
                1
                for r in recordings
                if r.processing_state in {"failed_retryable", "failed_terminal"}
            ),
            "calls_without_recording": calls_without_recording,
        },
        "tasks": {
            "open_tasks": sum(1 for t in tasks if t.status in {"open", "in_progress"}),
            "overdue_tasks": overdue_tasks,
            "completed_tasks": sum(1 for t in tasks if t.status == "completed"),
        },
        "metric_definitions": {
            "talk_time_status": (
                "unavailable when no calls expose duration metadata; never implied as zero"
            ),
            "calls_without_recording": (
                "calls lacking an associated recording; does not imply rep inactivity"
            ),
        },
    }


def export_scoped_calls_csv(session: Session, *, ctx: TenantContext) -> str:
    """Export authorized, tenant-scoped call summary CSV and write an audit trail event."""
    call_stmt = select(CallRecord).where(CallRecord.organization_id == ctx.organization_id)
    if ctx.effective_scope in {AccessScope.SELF, AccessScope.ASSIGNED}:
        call_stmt = call_stmt.where(CallRecord.membership_id == ctx.membership_id)
    elif ctx.effective_scope in {AccessScope.TEAM, AccessScope.HIERARCHY}:
        call_stmt = call_stmt.where(CallRecord.membership_id.in_(ctx.visible_membership_ids))
    calls = list(session.scalars(call_stmt.order_by(CallRecord.occurred_at.desc())).all())

    buf = io.StringIO()
    writer = csv.writer(buf)
    writer.writerow(
        ["call_id", "direction", "normalized_phone", "duration_seconds", "source", "occurred_at"]
    )
    for c in calls:
        writer.writerow(
            [
                _sanitize_csv_cell(c.id),
                _sanitize_csv_cell(c.direction),
                _sanitize_csv_cell(c.normalized_phone or c.phone_number),
                _sanitize_csv_cell(
                    c.duration_seconds if c.duration_seconds is not None else "unavailable"
                ),
                _sanitize_csv_cell(c.source),
                _sanitize_csv_cell(c.occurred_at.isoformat()),
            ]
        )

    record_audit_event(
        session,
        organization_id=ctx.organization_id,
        actor_user_id=ctx.user_id,
        action="analytics.exported_csv",
        resource_type="call_report",
        metadata={"row_count": len(calls), "scope": ctx.effective_scope.value},
    )
    return buf.getvalue()
