"""CSV bulk employee onboarding with row-level preview validation and idempotent commit."""

from __future__ import annotations

import csv
import io
import re
import uuid
from dataclasses import dataclass

from sqlalchemy import select
from sqlalchemy.orm import Session

from dialnest_api.application.organizations_service import create_invitation
from dialnest_api.core.errors import ForbiddenError
from dialnest_api.infrastructure.models import Invitation, OrganizationMembership, Role, Team, User
from dialnest_api.infrastructure.tenancy import TenantContext

_EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


@dataclass(frozen=True)
class ImportRowPreview:
    row_number: int
    email: str
    full_name: str
    role_slug: str
    team_name: str | None
    valid: bool
    errors: list[str]
    role_id: uuid.UUID | None = None
    team_id: uuid.UUID | None = None


def preview_employee_csv_import(
    session: Session,
    *,
    ctx: TenantContext,
    csv_text: str,
) -> list[ImportRowPreview]:
    """Parse CSV text and validate every row without mutating the database."""
    reader = csv.DictReader(io.StringIO(csv_text.strip()))
    roles_by_slug = {
        r.slug: r
        for r in session.scalars(
            select(Role).where(Role.organization_id == ctx.organization_id)
        ).all()
    }
    teams_by_name = {
        t.name.lower(): t
        for t in session.scalars(
            select(Team).where(Team.organization_id == ctx.organization_id)
        ).all()
    }
    existing_member_emails = {
        email.lower()
        for email in session.scalars(
            select(User.email)
            .join(OrganizationMembership, OrganizationMembership.user_id == User.id)
            .where(OrganizationMembership.organization_id == ctx.organization_id)
        ).all()
    }
    pending_invite_emails = {
        e.lower()
        for e in session.scalars(
            select(Invitation.email).where(
                Invitation.organization_id == ctx.organization_id,
                Invitation.status == "pending",
            )
        ).all()
    }

    seen_emails: set[str] = set()
    previews: list[ImportRowPreview] = []
    for idx, row in enumerate(reader, start=2):
        email = (row.get("email") or "").strip().lower()
        full_name = (row.get("full_name") or "").strip()
        role_slug = (row.get("role_slug") or "employee").strip().lower()
        team_name = (row.get("team_name") or "").strip() or None

        errors: list[str] = []
        if not email or not _EMAIL_RE.match(email):
            errors.append("Invalid email address.")
        elif email in seen_emails:
            errors.append("Duplicate email in import file.")
        elif email in existing_member_emails:
            errors.append("User is already a member of this organization.")
        elif email in pending_invite_emails:
            errors.append("A pending invitation already exists for this email.")

        if not full_name:
            errors.append("full_name is required.")

        role = roles_by_slug.get(role_slug)
        if role is None:
            errors.append(f"Unknown role_slug '{role_slug}'.")

        team_id: uuid.UUID | None = None
        if team_name is not None:
            team = teams_by_name.get(team_name.lower())
            if team is None:
                errors.append(f"Unknown team_name '{team_name}'.")
            else:
                team_id = team.id

        if email:
            seen_emails.add(email)

        previews.append(
            ImportRowPreview(
                row_number=idx,
                email=email,
                full_name=full_name,
                role_slug=role_slug,
                team_name=team_name,
                valid=len(errors) == 0,
                errors=errors,
                role_id=role.id if role else None,
                team_id=team_id,
            )
        )
    return previews


def commit_employee_csv_import(
    session: Session,
    *,
    ctx: TenantContext,
    csv_text: str,
) -> dict[str, object]:
    """Commit only valid rows from a validated CSV import and report skipped/error rows."""
    if ctx.membership_id is None:
        raise ForbiddenError("Import commit requires an active organization membership.")

    previews = preview_employee_csv_import(session, ctx=ctx, csv_text=csv_text)
    created_invitations: list[dict[str, str]] = []
    skipped_rows: list[dict[str, object]] = []

    for row in previews:
        if not row.valid or row.role_id is None:
            skipped_rows.append(
                {"row_number": row.row_number, "email": row.email, "errors": row.errors}
            )
            continue
        inv, raw_token = create_invitation(
            session,
            ctx=ctx,
            email=row.email,
            role_id=row.role_id,
            team_id=row.team_id,
        )
        created_invitations.append(
            {"invitation_id": str(inv.id), "email": inv.email, "invite_token": raw_token}
        )

    return {
        "created_count": len(created_invitations),
        "skipped_count": len(skipped_rows),
        "created": created_invitations,
        "skipped": skipped_rows,
    }
