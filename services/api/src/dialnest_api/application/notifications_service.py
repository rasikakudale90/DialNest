"""Durable notifications, delivery attempts, preferences, and tenant-scoped SSE events."""

from __future__ import annotations

import uuid
from datetime import UTC, datetime

from sqlalchemy import desc, or_, select
from sqlalchemy.orm import Session

from dialnest_api.core.errors import NotFoundError
from dialnest_api.infrastructure.email_provider import EmailProviderAdapter
from dialnest_api.infrastructure.models import OrganizationMembership, User
from dialnest_api.infrastructure.models_ops import (
    Notification,
    NotificationDeliveryAttempt,
    NotificationPreference,
    RealtimeEvent,
)
from dialnest_api.infrastructure.tenancy import TenantContext


def emit_notification(
    session: Session,
    *,
    organization_id: uuid.UUID,
    recipient_membership_id: uuid.UUID,
    event_type: str,
    title: str,
    body: str,
    idempotency_key: str,
    resource_type: str | None = None,
    resource_id: str | None = None,
    email_provider: EmailProviderAdapter | None = None,
) -> tuple[Notification, bool]:
    """Persist an idempotent notification, SSE event, and optional email delivery attempt."""
    existing = session.scalar(
        select(Notification).where(
            Notification.organization_id == organization_id,
            Notification.idempotency_key == idempotency_key,
        )
    )
    if existing is not None:
        return existing, True

    member = session.scalar(
        select(OrganizationMembership).where(
            OrganizationMembership.id == recipient_membership_id,
            OrganizationMembership.organization_id == organization_id,
        )
    )
    if member is None:
        raise NotFoundError("Notification recipient not found in active organization.")

    notif = Notification(
        organization_id=organization_id,
        recipient_membership_id=recipient_membership_id,
        event_type=event_type,
        title=title[:200],
        body=body,
        resource_type=resource_type,
        resource_id=resource_id,
        idempotency_key=idempotency_key,
    )
    session.add(notif)
    session.flush()

    # Always append minimal non-sensitive SSE event metadata (SRS §13.3)
    session.add(
        RealtimeEvent(
            organization_id=organization_id,
            target_membership_id=recipient_membership_id,
            event_name=event_type,
            resource_type=resource_type or "notification",
            resource_id=resource_id or str(notif.id),
        )
    )

    pref = session.scalar(
        select(NotificationPreference).where(
            NotificationPreference.organization_id == organization_id,
            NotificationPreference.membership_id == recipient_membership_id,
        )
    )
    email_allowed = pref.email_enabled if pref is not None else True

    if email_provider is not None and email_allowed:
        user = session.scalar(select(User).where(User.id == member.user_id))
        if user is not None:
            res = email_provider.send_email(to_email=user.email, subject=title, text_body=body)
            session.add(
                NotificationDeliveryAttempt(
                    organization_id=organization_id,
                    notification_id=notif.id,
                    channel="email",
                    provider=res.provider,
                    status="delivered" if res.delivered else "failed",
                    provider_message_id=res.message_id,
                    error_message=res.error_message,
                )
            )
    elif email_provider is not None and not email_allowed:
        session.add(
            NotificationDeliveryAttempt(
                organization_id=organization_id,
                notification_id=notif.id,
                channel="email",
                provider="policy",
                status="skipped",
                error_message="Recipient opted out of email notifications.",
            )
        )

    session.flush()
    return notif, False


def list_my_notifications(
    session: Session,
    *,
    ctx: TenantContext,
    limit: int = 50,
    offset: int = 0,
) -> tuple[list[Notification], int]:
    if ctx.membership_id is None:
        return [], 0
    stmt = select(Notification).where(
        Notification.organization_id == ctx.organization_id,
        Notification.recipient_membership_id == ctx.membership_id,
    )
    rows = list(session.scalars(stmt.order_by(desc(Notification.created_at))).all())
    return rows[offset : offset + limit], len(rows)


def mark_notification_read(
    session: Session, *, ctx: TenantContext, notification_id: uuid.UUID
) -> Notification:
    notif = session.scalar(
        select(Notification).where(
            Notification.id == notification_id,
            Notification.organization_id == ctx.organization_id,
            Notification.recipient_membership_id == ctx.membership_id,
        )
    )
    if notif is None:
        raise NotFoundError("Notification not found.")
    notif.status = "read"
    notif.read_at = datetime.now(UTC)
    session.flush()
    return notif


def list_sse_events_after(
    session: Session,
    *,
    ctx: TenantContext,
    last_event_seq: int = 0,
    limit: int = 50,
) -> list[RealtimeEvent]:
    """Fetch tenant- and recipient-authorized SSE events strictly after last_event_seq."""
    stmt = select(RealtimeEvent).where(
        RealtimeEvent.organization_id == ctx.organization_id,
        RealtimeEvent.seq > last_event_seq,
        or_(
            RealtimeEvent.target_membership_id.is_(None),
            RealtimeEvent.target_membership_id == ctx.membership_id,
        ),
    )
    return list(session.scalars(stmt.order_by(RealtimeEvent.seq).limit(limit)).all())
