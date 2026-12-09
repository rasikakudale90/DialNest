"""Scoped CRM CSV export and validated bulk contact CSV import."""

from __future__ import annotations

import csv
import io
from dataclasses import dataclass
from typing import Any, Literal

from sqlalchemy import or_, select
from sqlalchemy.orm import Session

from dialnest_api.application.audit_service import record_audit_event
from dialnest_api.application.crm_service import (
    create_contact,
    list_accounts,
    list_contacts,
    list_leads,
    list_opportunities,
)
from dialnest_api.core.csv_utils import sanitize_csv_cell
from dialnest_api.core.errors import ConflictError
from dialnest_api.domain.phone import normalize_phone_number
from dialnest_api.infrastructure.models_crm import Contact
from dialnest_api.infrastructure.tenancy import TenantContext


def export_scoped_crm_csv(
    session: Session,
    *,
    ctx: TenantContext,
    entity_type: Literal["accounts", "contacts", "leads", "deals"],
) -> str:
    """Export RBAC- and tenant-scoped CRM entities to CSV with audit logging."""
    buf = io.StringIO()
    writer = csv.writer(buf)
    row_count = 0

    if entity_type == "accounts":
        rows, _ = list_accounts(session, ctx=ctx, limit=2000, offset=0)
        writer.writerow(["id", "name", "industry", "website", "phone", "is_archived", "version"])
        for a in rows:
            writer.writerow(
                [
                    sanitize_csv_cell(a.id),
                    sanitize_csv_cell(a.name),
                    sanitize_csv_cell(a.industry or ""),
                    sanitize_csv_cell(a.website or ""),
                    sanitize_csv_cell(a.phone or ""),
                    sanitize_csv_cell(a.is_archived),
                    sanitize_csv_cell(a.version),
                ]
            )
        row_count = len(rows)
    elif entity_type == "contacts":
        rows_c, _ = list_contacts(session, ctx=ctx, limit=2000, offset=0)
        writer.writerow(["id", "full_name", "email", "phone", "normalized_phone", "is_archived"])
        for c in rows_c:
            writer.writerow(
                [
                    sanitize_csv_cell(c.id),
                    sanitize_csv_cell(c.full_name),
                    sanitize_csv_cell(c.email or ""),
                    sanitize_csv_cell(c.phone or ""),
                    sanitize_csv_cell(c.normalized_phone or ""),
                    sanitize_csv_cell(c.is_archived),
                ]
            )
        row_count = len(rows_c)
    elif entity_type == "leads":
        rows_l, _ = list_leads(session, ctx=ctx, limit=2000, offset=0)
        writer.writerow(
            ["id", "title", "full_name", "email", "phone", "disposition", "is_archived"]
        )
        for lead in rows_l:
            writer.writerow(
                [
                    sanitize_csv_cell(lead.id),
                    sanitize_csv_cell(lead.title),
                    sanitize_csv_cell(lead.full_name),
                    sanitize_csv_cell(lead.email or ""),
                    sanitize_csv_cell(lead.phone or ""),
                    sanitize_csv_cell(lead.disposition),
                    sanitize_csv_cell(lead.is_archived),
                ]
            )
        row_count = len(rows_l)
    else:
        rows_d, _ = list_opportunities(session, ctx=ctx, limit=2000, offset=0)
        writer.writerow(
            ["id", "title", "pipeline_id", "stage_id", "amount_minor", "currency_code", "version"]
        )
        for d in rows_d:
            writer.writerow(
                [
                    sanitize_csv_cell(d.id),
                    sanitize_csv_cell(d.title),
                    sanitize_csv_cell(d.pipeline_id),
                    sanitize_csv_cell(d.stage_id),
                    sanitize_csv_cell(d.amount_minor if d.amount_minor is not None else ""),
                    sanitize_csv_cell(d.currency_code),
                    sanitize_csv_cell(d.version),
                ]
            )
        row_count = len(rows_d)

    record_audit_event(
        session,
        organization_id=ctx.organization_id,
        actor_user_id=ctx.user_id,
        action="crm.exported_csv",
        resource_type=entity_type,
        metadata={"row_count": row_count, "scope": ctx.effective_scope.value},
    )
    return buf.getvalue()


@dataclass
class ContactCsvPreviewRow:
    row_number: int
    full_name: str
    email: str | None
    phone: str | None
    normalized_phone: str | None
    valid: bool
    errors: list[str]


def preview_contact_csv_import(
    session: Session,
    *,
    ctx: TenantContext,
    csv_text: str,
) -> list[ContactCsvPreviewRow]:
    reader = csv.DictReader(io.StringIO(csv_text.strip()))
    if not reader.fieldnames or "full_name" not in reader.fieldnames:
        raise ConflictError("CSV must contain at least a 'full_name' column header.")

    seen_phones: set[str] = set()
    seen_emails: set[str] = set()
    results: list[ContactCsvPreviewRow] = []

    for idx, raw_row in enumerate(reader, start=1):
        if idx > 1000:
            raise ConflictError("Bulk contact import supports at most 1000 rows per batch.")

        full_name = (raw_row.get("full_name") or "").strip()
        email_raw = (raw_row.get("email") or "").strip().lower() or None
        phone_raw = (raw_row.get("phone") or "").strip() or None
        norm_phone = normalize_phone_number(phone_raw) if phone_raw else None
        errors: list[str] = []

        if not full_name:
            errors.append("full_name is required.")
        if phone_raw and not norm_phone:
            errors.append("phone could not be normalized cleanly.")
        if norm_phone:
            if norm_phone in seen_phones:
                errors.append("Duplicate phone inside CSV batch.")
            seen_phones.add(norm_phone)
        if email_raw:
            if "@" not in email_raw:
                errors.append("Invalid email format.")
            elif email_raw in seen_emails:
                errors.append("Duplicate email inside CSV batch.")
            seen_emails.add(email_raw)

        if not errors and (norm_phone or email_raw):
            clauses = []
            if norm_phone:
                clauses.append(Contact.normalized_phone == norm_phone)
            if email_raw:
                clauses.append(Contact.email == email_raw)
            existing = session.scalar(
                select(Contact.id).where(
                    Contact.organization_id == ctx.organization_id,
                    Contact.is_archived.is_(False),
                    or_(*clauses),
                )
            )
            if existing is not None:
                errors.append(f"Duplicate of existing contact {existing}.")

        results.append(
            ContactCsvPreviewRow(
                row_number=idx,
                full_name=full_name,
                email=email_raw,
                phone=phone_raw,
                normalized_phone=norm_phone,
                valid=len(errors) == 0,
                errors=errors,
            )
        )
    return results


def commit_contact_csv_import(
    session: Session,
    *,
    ctx: TenantContext,
    csv_text: str,
) -> dict[str, Any]:
    preview = preview_contact_csv_import(session, ctx=ctx, csv_text=csv_text)
    created_ids: list[str] = []
    skipped_rows: list[dict[str, Any]] = []

    for row in preview:
        if not row.valid:
            skipped_rows.append({"row_number": row.row_number, "errors": row.errors})
            continue
        contact = create_contact(
            session,
            ctx=ctx,
            full_name=row.full_name,
            email=row.email,
            phone=row.phone,
            allow_duplicate=False,
        )
        created_ids.append(str(contact.id))

    record_audit_event(
        session,
        organization_id=ctx.organization_id,
        actor_user_id=ctx.user_id,
        action="crm.contacts_csv_imported",
        resource_type="contact",
        metadata={"created_count": len(created_ids), "skipped_count": len(skipped_rows)},
    )
    return {
        "created_count": len(created_ids),
        "skipped_count": len(skipped_rows),
        "created_contact_ids": created_ids,
        "skipped_rows": skipped_rows,
    }
