"""Notifications, preferences, and authenticated tenant-scoped SSE stream routes."""

from __future__ import annotations

import json
import uuid
from collections.abc import Iterator
from typing import Any

from fastapi import APIRouter, Depends, Header, Query, Request
from fastapi.responses import StreamingResponse
from pydantic import BaseModel
from sqlalchemy import select
from sqlalchemy.orm import Session

from dialnest_api.application.auth_dependencies import get_db, get_tenant_context
from dialnest_api.application.notifications_service import (
    list_my_notifications,
    list_sse_events_after,
    mark_notification_read,
)
from dialnest_api.infrastructure.models_ops import NotificationPreference
from dialnest_api.infrastructure.tenancy import TenantContext

router = APIRouter(tags=["Notifications & Real-time"])


class NotificationPreferencesRequest(BaseModel):
    in_app_enabled: bool = True
    email_enabled: bool = True
    push_enabled: bool = False
    daily_digest_enabled: bool = True


@router.get("/notifications")
def get_notifications(
    limit: int = Query(default=50, ge=1, le=200),
    offset: int = Query(default=0, ge=0),
    ctx: TenantContext = Depends(get_tenant_context),
    session: Session = Depends(get_db),
) -> dict[str, Any]:
    rows, total = list_my_notifications(session, ctx=ctx, limit=limit, offset=offset)
    return {
        "items": [
            {
                "id": str(n.id),
                "event_type": n.event_type,
                "title": n.title,
                "body": n.body,
                "resource_type": n.resource_type,
                "resource_id": n.resource_id,
                "status": n.status,
                "created_at": n.created_at.isoformat(),
            }
            for n in rows
        ],
        "total": total,
        "limit": limit,
        "offset": offset,
    }


@router.post("/notifications/{notification_id}/read")
def post_mark_notification_read(
    notification_id: uuid.UUID,
    ctx: TenantContext = Depends(get_tenant_context),
    session: Session = Depends(get_db),
) -> dict[str, str]:
    n = mark_notification_read(session, ctx=ctx, notification_id=notification_id)
    return {"id": str(n.id), "status": n.status}


@router.put("/notifications/preferences")
def put_notification_preferences(
    body: NotificationPreferencesRequest,
    ctx: TenantContext = Depends(get_tenant_context),
    session: Session = Depends(get_db),
) -> dict[str, bool]:
    pref = session.scalar(
        select(NotificationPreference).where(
            NotificationPreference.organization_id == ctx.organization_id,
            NotificationPreference.membership_id == ctx.membership_id,
        )
    )
    if pref is None and ctx.membership_id is not None:
        pref = NotificationPreference(
            organization_id=ctx.organization_id,
            membership_id=ctx.membership_id,
        )
        session.add(pref)
    if pref is not None:
        pref.in_app_enabled = body.in_app_enabled
        pref.email_enabled = body.email_enabled
        pref.push_enabled = body.push_enabled
        pref.daily_digest_enabled = body.daily_digest_enabled
        session.flush()
    return {
        "in_app_enabled": body.in_app_enabled,
        "email_enabled": body.email_enabled,
        "push_enabled": body.push_enabled,
        "daily_digest_enabled": body.daily_digest_enabled,
    }


@router.get("/events/stream")
def stream_sse_events(
    request: Request,
    last_event_id: str | None = Header(default=None, alias="Last-Event-ID"),
    after_seq: int = Query(default=0, ge=0),
    ctx: TenantContext = Depends(get_tenant_context),
    session: Session = Depends(get_db),
) -> StreamingResponse:
    """Authorized SSE stream replaying missed tenant events + emitting a heartbeat."""
    cursor = after_seq
    if last_event_id and last_event_id.isdigit():
        cursor = max(cursor, int(last_event_id))

    events = list_sse_events_after(session, ctx=ctx, last_event_seq=cursor)

    def _event_generator() -> Iterator[str]:
        for ev in events:
            payload = json.dumps(
                {
                    "seq": ev.seq,
                    "event_name": ev.event_name,
                    "resource_type": ev.resource_type,
                    "resource_id": ev.resource_id,
                    "created_at": ev.created_at.isoformat(),
                }
            )
            yield f"id: {ev.seq}\nevent: {ev.event_name}\ndata: {payload}\n\n"
        yield ": heartbeat\n\n"

    return StreamingResponse(
        _event_generator(),
        media_type="text/event-stream",
        headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"},
    )
