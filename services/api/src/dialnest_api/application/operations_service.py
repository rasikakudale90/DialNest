"""Operational usage metering and ₹0 capacity safeguards (FR-OPS-001..004)."""

from __future__ import annotations

import uuid
from datetime import UTC, datetime, timedelta
from typing import Any

from sqlalchemy import select
from sqlalchemy.orm import Session

from dialnest_api.core.errors import RateLimitError
from dialnest_api.infrastructure.models_ops import TenantCapacityPolicy
from dialnest_api.infrastructure.models_recordings import AiAnalysisRun, ProcessingJob, Recording


def get_or_create_capacity_policy(
    session: Session, *, organization_id: uuid.UUID
) -> TenantCapacityPolicy:
    policy = session.scalar(
        select(TenantCapacityPolicy).where(TenantCapacityPolicy.organization_id == organization_id)
    )
    if policy is None:
        policy = TenantCapacityPolicy(organization_id=organization_id)
        session.add(policy)
        session.flush()
    return policy


def check_upload_capacity_safeguard(
    session: Session, *, organization_id: uuid.UUID, declared_bytes: int
) -> None:
    """Enforce tenant capacity safeguards with actionable user-facing explanations."""
    policy = get_or_create_capacity_policy(session, organization_id=organization_id)
    if policy.is_upload_paused:
        raise RateLimitError(
            "Recording uploads are temporarily paused for this organization by capacity policy."
        )
    if declared_bytes > policy.max_file_bytes:
        raise RateLimitError(
            f"Upload size exceeds organization limit ({policy.max_file_bytes} bytes)."
        )

    now = datetime.now(UTC)
    day_ago = now - timedelta(days=1)
    recent_uploads = list(
        session.scalars(
            select(Recording).where(
                Recording.organization_id == organization_id,
                Recording.created_at >= day_ago,
            )
        ).all()
    )
    if len(recent_uploads) >= policy.max_daily_uploads:
        raise RateLimitError(
            f"Daily recording upload limit reached ({policy.max_daily_uploads}/day). "
            "Try again tomorrow or contact your administrator."
        )


def get_tenant_usage_summary(session: Session, *, organization_id: uuid.UUID) -> dict[str, Any]:
    """Return tenant-scoped operational metering without exposing sensitive customer content."""
    recordings = list(
        session.scalars(select(Recording).where(Recording.organization_id == organization_id)).all()
    )
    jobs = list(
        session.scalars(
            select(ProcessingJob).where(ProcessingJob.organization_id == organization_id)
        ).all()
    )
    ai_runs = list(
        session.scalars(
            select(AiAnalysisRun).where(AiAnalysisRun.organization_id == organization_id)
        ).all()
    )
    policy = get_or_create_capacity_policy(session, organization_id=organization_id)

    job_counts: dict[str, int] = {}
    for j in jobs:
        job_counts[j.status] = job_counts.get(j.status, 0) + 1

    return {
        "organization_id": str(organization_id),
        "recordings": {
            "total_count": len(recordings),
            "total_bytes": sum(r.byte_size for r in recordings),
            "total_duration_seconds": sum(r.duration_seconds or 0 for r in recordings),
        },
        "jobs_by_status": job_counts,
        "ai_operations": {
            "run_count": len(ai_runs),
            "input_tokens": sum(r.input_tokens for r in ai_runs),
            "output_tokens": sum(r.output_tokens for r in ai_runs),
            "estimated_cost_inr_minor": sum(r.estimated_cost_inr_minor for r in ai_runs),
        },
        "capacity_policy": {
            "max_monthly_audio_minutes": policy.max_monthly_audio_minutes,
            "max_daily_uploads": policy.max_daily_uploads,
            "max_file_bytes": policy.max_file_bytes,
            "is_upload_paused": policy.is_upload_paused,
        },
    }


def get_platform_operations_overview(session: Session) -> dict[str, Any]:
    """Platform-wide job & failure counters for Super Admin without reading customer content."""
    jobs = list(session.scalars(select(ProcessingJob)).all())
    by_status: dict[str, int] = {}
    for j in jobs:
        by_status[j.status] = by_status.get(j.status, 0) + 1
    return {
        "total_jobs": len(jobs),
        "jobs_by_status": by_status,
        "dead_letter_count": by_status.get("dead_letter", 0),
    }
