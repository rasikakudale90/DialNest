"""Application service for Phase 3 universal CRM, pipelines, tasks, timelines, and merges."""

from __future__ import annotations

import uuid
from datetime import UTC, date, datetime
from typing import Any

from sqlalchemy import Select, asc, desc, or_, select
from sqlalchemy.orm import Session

from dialnest_api.application.audit_service import record_audit_event
from dialnest_api.application.notifications_service import emit_notification
from dialnest_api.core.errors import ConflictError, FieldError, NotFoundError
from dialnest_api.domain.phone import normalize_phone_number
from dialnest_api.domain.rbac_catalogue import AccessScope
from dialnest_api.infrastructure.models import OrganizationMembership, Team
from dialnest_api.infrastructure.models_crm import (
    Account,
    Activity,
    CallDisposition,
    Contact,
    ExcludedPhoneNumber,
    Lead,
    Opportunity,
    Pipeline,
    PipelineStage,
    StageHistory,
    Task,
)
from dialnest_api.infrastructure.models_recordings import CallRecord
from dialnest_api.infrastructure.tenancy import TenantContext

_DEFAULT_STAGES: list[tuple[str, bool, bool]] = [
    ("New", False, False),
    ("Contacted", False, False),
    ("Qualified", False, False),
    ("Proposal", False, False),
    ("Closed Won", True, False),
    ("Closed Lost", False, True),
]

_DEFAULT_DISPOSITIONS = [
    "Hot",
    "Warm",
    "Cold",
    "Lost",
    "Follow-up",
    "Not Interested",
    "Didn't Connect",
]


def ensure_default_crm_setup(session: Session, organization_id: uuid.UUID) -> Pipeline:
    """Idempotently ensure a default deal pipeline and default call dispositions exist."""
    pipeline = session.scalar(
        select(Pipeline).where(
            Pipeline.organization_id == organization_id,
            Pipeline.entity_type == "deal",
            Pipeline.is_default.is_(True),
        )
    )
    if pipeline is None:
        pipeline = Pipeline(
            organization_id=organization_id,
            name="Default Sales Pipeline",
            entity_type="deal",
            is_default=True,
        )
        session.add(pipeline)
        session.flush()
        for pos, (stage_name, won, lost) in enumerate(_DEFAULT_STAGES, start=1):
            session.add(
                PipelineStage(
                    organization_id=organization_id,
                    pipeline_id=pipeline.id,
                    name=stage_name,
                    position=pos,
                    is_closed_won=won,
                    is_closed_lost=lost,
                )
            )
        session.flush()

    existing_disp = session.scalar(
        select(CallDisposition.id).where(CallDisposition.organization_id == organization_id)
    )
    if existing_disp is None:
        for idx, disp in enumerate(_DEFAULT_DISPOSITIONS, start=1):
            session.add(
                CallDisposition(
                    organization_id=organization_id,
                    name=disp,
                    position=idx,
                    is_system=disp in {"Follow-up", "Not Interested", "Didn't Connect"},
                )
            )
        session.flush()
    return pipeline


def _apply_sort(
    stmt: Select[Any],
    *,
    sort_by: str | None,
    sort_dir: str,
    allowlist: dict[str, Any],
    default_col: Any,
) -> Select[Any]:
    col = allowlist.get(sort_by or "", default_col)
    if sort_by and sort_by not in allowlist:
        raise ConflictError(
            f"Unsupported sort field '{sort_by}'. Allowed: {', '.join(sorted(allowlist))}."
        )
    return stmt.order_by(asc(col) if sort_dir == "asc" else desc(col))


def create_pipeline(
    session: Session,
    *,
    ctx: TenantContext,
    name: str,
    entity_type: str = "deal",
    is_default: bool = False,
) -> Pipeline:
    existing = session.scalar(
        select(Pipeline).where(
            Pipeline.organization_id == ctx.organization_id,
            Pipeline.name == name.strip(),
            Pipeline.entity_type == entity_type,
        )
    )
    if existing is not None:
        raise ConflictError("Pipeline with this name already exists for this entity type.")
    if is_default:
        for p in session.scalars(
            select(Pipeline).where(
                Pipeline.organization_id == ctx.organization_id,
                Pipeline.entity_type == entity_type,
                Pipeline.is_default.is_(True),
            )
        ).all():
            p.is_default = False
    pipeline = Pipeline(
        organization_id=ctx.organization_id,
        name=name.strip(),
        entity_type=entity_type,
        is_default=is_default,
    )
    session.add(pipeline)
    session.flush()
    record_audit_event(
        session,
        organization_id=ctx.organization_id,
        actor_user_id=ctx.user_id,
        action="crm.pipeline_created",
        resource_type="pipeline",
        resource_id=str(pipeline.id),
    )
    return pipeline


def create_pipeline_stage(
    session: Session,
    *,
    ctx: TenantContext,
    pipeline_id: uuid.UUID,
    name: str,
    position: int,
    is_closed_won: bool = False,
    is_closed_lost: bool = False,
) -> PipelineStage:
    _verify_fk_in_org(session, Pipeline, pipeline_id, ctx.organization_id, "Pipeline")
    if is_closed_won and is_closed_lost:
        raise ConflictError("Stage cannot be both closed-won and closed-lost.")
    stage = PipelineStage(
        organization_id=ctx.organization_id,
        pipeline_id=pipeline_id,
        name=name.strip(),
        position=position,
        is_closed_won=is_closed_won,
        is_closed_lost=is_closed_lost,
    )
    session.add(stage)
    session.flush()
    return stage


def _apply_owner_scope(
    stmt: Select[Any],
    model: type[Account] | type[Contact] | type[Lead] | type[Opportunity],
    ctx: TenantContext,
) -> Select[Any]:
    if ctx.effective_scope == AccessScope.ORGANIZATION:
        return stmt
    if ctx.effective_scope in {AccessScope.TEAM, AccessScope.HIERARCHY}:
        clauses = []
        if ctx.visible_membership_ids:
            clauses.append(model.owner_membership_id.in_(ctx.visible_membership_ids))
        if ctx.visible_team_ids:
            clauses.append(model.team_id.in_(ctx.visible_team_ids))
        return stmt.where(or_(*clauses)) if clauses else stmt.where(model.id.is_(None))
    if ctx.membership_id is None:
        return stmt.where(model.id.is_(None))
    return stmt.where(model.owner_membership_id == ctx.membership_id)


def _check_record_in_scope(
    owner_membership_id: uuid.UUID | None,
    team_id: uuid.UUID | None,
    ctx: TenantContext,
) -> None:
    if ctx.effective_scope == AccessScope.ORGANIZATION:
        return
    if ctx.effective_scope in {AccessScope.TEAM, AccessScope.HIERARCHY}:
        if (owner_membership_id and owner_membership_id in ctx.visible_membership_ids) or (
            team_id and team_id in ctx.visible_team_ids
        ):
            return
        raise NotFoundError("Record not found.")
    if ctx.membership_id is not None and owner_membership_id == ctx.membership_id:
        return
    raise NotFoundError("Record not found.")


def _verify_owner_and_team(
    session: Session,
    *,
    ctx: TenantContext,
    owner_membership_id: uuid.UUID | None,
    team_id: uuid.UUID | None,
) -> tuple[uuid.UUID | None, uuid.UUID | None]:
    resolved_owner = owner_membership_id if owner_membership_id is not None else ctx.membership_id
    resolved_team = team_id if team_id is not None else ctx.team_id

    if resolved_owner is not None:
        m = session.scalar(
            select(OrganizationMembership).where(
                OrganizationMembership.id == resolved_owner,
                OrganizationMembership.organization_id == ctx.organization_id,
            )
        )
        if m is None:
            raise NotFoundError("Owner membership not found in active organization.")
    if resolved_team is not None:
        t = session.scalar(
            select(Team).where(
                Team.id == resolved_team, Team.organization_id == ctx.organization_id
            )
        )
        if t is None:
            raise NotFoundError("Team not found in active organization.")
    return resolved_owner, resolved_team


def _verify_fk_in_org(
    session: Session,
    model: type[Account] | type[Contact] | type[Lead] | type[Pipeline] | type[PipelineStage],
    record_id: uuid.UUID | None,
    organization_id: uuid.UUID,
    label: str,
) -> None:
    if record_id is None:
        return
    row = session.scalar(
        select(model.id).where(model.id == record_id, model.organization_id == organization_id)
    )
    if row is None:
        raise NotFoundError(f"{label} not found in active organization.")


def create_account(
    session: Session,
    *,
    ctx: TenantContext,
    name: str,
    industry: str | None = None,
    website: str | None = None,
    phone: str | None = None,
    owner_membership_id: uuid.UUID | None = None,
    team_id: uuid.UUID | None = None,
    custom_fields: dict[str, Any] | None = None,
) -> Account:
    owner_id, resolved_team = _verify_owner_and_team(
        session, ctx=ctx, owner_membership_id=owner_membership_id, team_id=team_id
    )
    account = Account(
        organization_id=ctx.organization_id,
        name=name.strip(),
        industry=industry,
        website=website,
        phone=normalize_phone_number(phone) or phone,
        owner_membership_id=owner_id,
        team_id=resolved_team,
        custom_fields=custom_fields or {},
    )
    session.add(account)
    session.flush()
    record_audit_event(
        session,
        organization_id=ctx.organization_id,
        actor_user_id=ctx.user_id,
        action="crm.account_created",
        resource_type="account",
        resource_id=str(account.id),
    )
    return account


def list_accounts(
    session: Session,
    *,
    ctx: TenantContext,
    q: str | None = None,
    include_archived: bool = False,
    sort_by: str | None = None,
    sort_dir: str = "desc",
    limit: int = 50,
    offset: int = 0,
) -> tuple[list[Account], int]:
    stmt = select(Account).where(Account.organization_id == ctx.organization_id)
    if not include_archived:
        stmt = stmt.where(Account.is_archived.is_(False))
    if q:
        pattern = f"%{q.strip()}%"
        stmt = stmt.where(Account.name.ilike(pattern))
    stmt = _apply_owner_scope(stmt, Account, ctx)
    stmt = _apply_sort(
        stmt,
        sort_by=sort_by,
        sort_dir=sort_dir,
        allowlist={
            "name": Account.name,
            "created_at": Account.created_at,
            "updated_at": Account.updated_at,
        },
        default_col=Account.updated_at,
    )
    all_rows = list(session.scalars(stmt).all())
    return all_rows[offset : offset + limit], len(all_rows)


def get_account(session: Session, *, ctx: TenantContext, account_id: uuid.UUID) -> Account:
    acc = session.scalar(
        select(Account).where(
            Account.id == account_id, Account.organization_id == ctx.organization_id
        )
    )
    if acc is None:
        raise NotFoundError("Account not found.")
    _check_record_in_scope(acc.owner_membership_id, acc.team_id, ctx)
    return acc


def update_account(
    session: Session,
    *,
    ctx: TenantContext,
    account_id: uuid.UUID,
    expected_version: int | None = None,
    name: str | None = None,
    industry: str | None = None,
    website: str | None = None,
    phone: str | None = None,
    owner_membership_id: uuid.UUID | None = None,
    is_archived: bool | None = None,
    custom_fields: dict[str, Any] | None = None,
) -> Account:
    acc = get_account(session, ctx=ctx, account_id=account_id)
    if expected_version is not None and acc.version != expected_version:
        raise ConflictError("Account has been modified concurrently; refresh and retry.")
    if name is not None:
        acc.name = name.strip()
    if industry is not None:
        acc.industry = industry
    if website is not None:
        acc.website = website
    if phone is not None:
        acc.phone = normalize_phone_number(phone) or phone
    if owner_membership_id is not None:
        owner_id, resolved_team = _verify_owner_and_team(
            session, ctx=ctx, owner_membership_id=owner_membership_id, team_id=acc.team_id
        )
        acc.owner_membership_id = owner_id
        acc.team_id = resolved_team
    if is_archived is not None:
        acc.is_archived = is_archived
    if custom_fields is not None:
        acc.custom_fields = custom_fields
    acc.version += 1
    session.flush()
    record_audit_event(
        session,
        organization_id=ctx.organization_id,
        actor_user_id=ctx.user_id,
        action="crm.account_updated",
        resource_type="account",
        resource_id=str(acc.id),
    )
    return acc


def create_contact(
    session: Session,
    *,
    ctx: TenantContext,
    full_name: str,
    email: str | None = None,
    phone: str | None = None,
    account_id: uuid.UUID | None = None,
    owner_membership_id: uuid.UUID | None = None,
    team_id: uuid.UUID | None = None,
    custom_fields: dict[str, Any] | None = None,
    allow_duplicate: bool = False,
) -> Contact:
    _verify_fk_in_org(session, Account, account_id, ctx.organization_id, "Account")
    owner_id, resolved_team = _verify_owner_and_team(
        session, ctx=ctx, owner_membership_id=owner_membership_id, team_id=team_id
    )
    norm_phone = normalize_phone_number(phone)
    norm_email = email.strip().lower() if email and email.strip() else None

    if not allow_duplicate and (norm_phone or norm_email):
        dup_clauses = []
        if norm_phone:
            dup_clauses.append(Contact.normalized_phone == norm_phone)
        if norm_email:
            dup_clauses.append(Contact.email == norm_email)
        dups = list(
            session.scalars(
                select(Contact).where(
                    Contact.organization_id == ctx.organization_id,
                    Contact.is_archived.is_(False),
                    or_(*dup_clauses),
                )
            ).all()
        )
        if dups:
            raise ConflictError(
                "Likely duplicate contact detected; confirm or merge instead of silent creation.",
                code="DUPLICATE_DETECTED",
                field_errors=[
                    FieldError(
                        field="duplicate_contact_id",
                        message=str(dups[0].id),
                        code="DUPLICATE_CANDIDATE",
                    )
                ],
            )

    contact = Contact(
        organization_id=ctx.organization_id,
        account_id=account_id,
        full_name=full_name.strip(),
        email=norm_email,
        phone=phone.strip() if phone else None,
        normalized_phone=norm_phone,
        owner_membership_id=owner_id,
        team_id=resolved_team,
        custom_fields=custom_fields or {},
    )
    session.add(contact)
    session.flush()
    record_audit_event(
        session,
        organization_id=ctx.organization_id,
        actor_user_id=ctx.user_id,
        action="crm.contact_created",
        resource_type="contact",
        resource_id=str(contact.id),
    )
    return contact


def list_contacts(
    session: Session,
    *,
    ctx: TenantContext,
    q: str | None = None,
    account_id: uuid.UUID | None = None,
    include_archived: bool = False,
    sort_by: str | None = None,
    sort_dir: str = "desc",
    limit: int = 50,
    offset: int = 0,
) -> tuple[list[Contact], int]:
    stmt = select(Contact).where(Contact.organization_id == ctx.organization_id)
    if not include_archived:
        stmt = stmt.where(Contact.is_archived.is_(False))
    if account_id is not None:
        stmt = stmt.where(Contact.account_id == account_id)
    if q:
        pattern = f"%{q.strip()}%"
        stmt = stmt.where(
            or_(
                Contact.full_name.ilike(pattern),
                Contact.email.ilike(pattern),
                Contact.phone.ilike(pattern),
                Contact.normalized_phone.ilike(pattern),
            )
        )
    stmt = _apply_owner_scope(stmt, Contact, ctx)
    stmt = _apply_sort(
        stmt,
        sort_by=sort_by,
        sort_dir=sort_dir,
        allowlist={
            "full_name": Contact.full_name,
            "created_at": Contact.created_at,
            "updated_at": Contact.updated_at,
        },
        default_col=Contact.updated_at,
    )
    all_rows = list(session.scalars(stmt).all())
    return all_rows[offset : offset + limit], len(all_rows)


def get_contact(session: Session, *, ctx: TenantContext, contact_id: uuid.UUID) -> Contact:
    contact = session.scalar(
        select(Contact).where(
            Contact.id == contact_id, Contact.organization_id == ctx.organization_id
        )
    )
    if contact is None:
        raise NotFoundError("Contact not found.")
    _check_record_in_scope(contact.owner_membership_id, contact.team_id, ctx)
    return contact


def update_contact(
    session: Session,
    *,
    ctx: TenantContext,
    contact_id: uuid.UUID,
    expected_version: int | None = None,
    full_name: str | None = None,
    email: str | None = None,
    phone: str | None = None,
    account_id: uuid.UUID | None = None,
    is_archived: bool | None = None,
    custom_fields: dict[str, Any] | None = None,
) -> Contact:
    contact = session.scalar(
        select(Contact).where(
            Contact.id == contact_id, Contact.organization_id == ctx.organization_id
        )
    )
    if contact is None:
        raise NotFoundError("Contact not found.")
    _check_record_in_scope(contact.owner_membership_id, contact.team_id, ctx)

    if expected_version is not None and contact.version != expected_version:
        raise ConflictError("Contact has been modified concurrently; refresh and retry.")

    if account_id is not None:
        _verify_fk_in_org(session, Account, account_id, ctx.organization_id, "Account")
        contact.account_id = account_id
    if full_name is not None:
        contact.full_name = full_name.strip()
    if email is not None:
        contact.email = email.strip().lower() or None
    if phone is not None:
        contact.phone = phone.strip() or None
        contact.normalized_phone = normalize_phone_number(phone)
    if is_archived is not None:
        contact.is_archived = is_archived
    if custom_fields is not None:
        contact.custom_fields = custom_fields

    contact.version += 1
    session.flush()
    return contact


def merge_contacts(
    session: Session,
    *,
    ctx: TenantContext,
    source_contact_id: uuid.UUID,
    target_contact_id: uuid.UUID,
) -> Contact:
    if source_contact_id == target_contact_id:
        raise ConflictError("Cannot merge a contact into itself.")

    source = session.scalar(
        select(Contact).where(
            Contact.id == source_contact_id, Contact.organization_id == ctx.organization_id
        )
    )
    target = session.scalar(
        select(Contact).where(
            Contact.id == target_contact_id, Contact.organization_id == ctx.organization_id
        )
    )
    if source is None or target is None:
        raise NotFoundError("Source or target contact not found.")
    _check_record_in_scope(source.owner_membership_id, source.team_id, ctx)
    _check_record_in_scope(target.owner_membership_id, target.team_id, ctx)

    if source.merged_into_contact_id is not None:
        raise ConflictError("Source contact has already been merged.")

    # Preserve history: reassign leads, opportunities, activities, tasks to target contact
    for lead in session.scalars(
        select(Lead).where(
            Lead.organization_id == ctx.organization_id, Lead.contact_id == source.id
        )
    ).all():
        lead.contact_id = target.id
    for deal in session.scalars(
        select(Opportunity).where(
            Opportunity.organization_id == ctx.organization_id,
            Opportunity.contact_id == source.id,
        )
    ).all():
        deal.contact_id = target.id
    for act in session.scalars(
        select(Activity).where(
            Activity.organization_id == ctx.organization_id,
            Activity.entity_type == "contact",
            Activity.entity_id == source.id,
        )
    ).all():
        act.entity_id = target.id
    for task in session.scalars(
        select(Task).where(
            Task.organization_id == ctx.organization_id,
            Task.entity_type == "contact",
            Task.entity_id == source.id,
        )
    ).all():
        task.entity_id = target.id

    if not target.email and source.email:
        target.email = source.email
    if not target.phone and source.phone:
        target.phone = source.phone
        target.normalized_phone = source.normalized_phone

    source.merged_into_contact_id = target.id
    source.is_archived = True
    source.version += 1
    target.version += 1

    session.add(
        Activity(
            organization_id=ctx.organization_id,
            entity_type="contact",
            entity_id=target.id,
            activity_type="merge",
            summary=f"Merged duplicate contact {source.full_name}",
            actor_user_id=ctx.user_id,
            source="manual",
            metadata_json={"merged_contact_id": str(source.id)},
        )
    )
    session.flush()
    record_audit_event(
        session,
        organization_id=ctx.organization_id,
        actor_user_id=ctx.user_id,
        action="crm.contact_merged",
        resource_type="contact",
        resource_id=str(target.id),
        metadata={"source_contact_id": str(source.id)},
    )
    return target


def create_lead(
    session: Session,
    *,
    ctx: TenantContext,
    title: str,
    full_name: str,
    email: str | None = None,
    phone: str | None = None,
    source: str | None = None,
    disposition: str = "Not set",
    account_id: uuid.UUID | None = None,
    contact_id: uuid.UUID | None = None,
    owner_membership_id: uuid.UUID | None = None,
    team_id: uuid.UUID | None = None,
    custom_fields: dict[str, Any] | None = None,
    allow_duplicate: bool = False,
) -> Lead:
    _verify_fk_in_org(session, Account, account_id, ctx.organization_id, "Account")
    _verify_fk_in_org(session, Contact, contact_id, ctx.organization_id, "Contact")
    owner_id, resolved_team = _verify_owner_and_team(
        session, ctx=ctx, owner_membership_id=owner_membership_id, team_id=team_id
    )
    norm_phone = normalize_phone_number(phone)
    norm_email = email.strip().lower() if email and email.strip() else None

    if not allow_duplicate and (norm_phone or norm_email):
        dup_clauses = []
        if norm_phone:
            dup_clauses.append(Lead.normalized_phone == norm_phone)
        if norm_email:
            dup_clauses.append(Lead.email == norm_email)
        dups = list(
            session.scalars(
                select(Lead).where(
                    Lead.organization_id == ctx.organization_id,
                    Lead.is_archived.is_(False),
                    or_(*dup_clauses),
                )
            ).all()
        )
        if dups:
            raise ConflictError(
                "Likely duplicate lead detected; review before creating.",
                code="DUPLICATE_DETECTED",
                field_errors=[
                    FieldError(
                        field="duplicate_lead_id",
                        message=str(dups[0].id),
                        code="DUPLICATE_CANDIDATE",
                    )
                ],
            )

    lead = Lead(
        organization_id=ctx.organization_id,
        account_id=account_id,
        contact_id=contact_id,
        title=title.strip(),
        full_name=full_name.strip(),
        email=norm_email,
        phone=phone.strip() if phone else None,
        normalized_phone=norm_phone,
        source=source,
        disposition=disposition,
        owner_membership_id=owner_id,
        team_id=resolved_team,
        custom_fields=custom_fields or {},
    )
    session.add(lead)
    session.flush()
    record_audit_event(
        session,
        organization_id=ctx.organization_id,
        actor_user_id=ctx.user_id,
        action="crm.lead_created",
        resource_type="lead",
        resource_id=str(lead.id),
    )
    return lead


def list_leads(
    session: Session,
    *,
    ctx: TenantContext,
    q: str | None = None,
    disposition: str | None = None,
    include_archived: bool = False,
    sort_by: str | None = None,
    sort_dir: str = "desc",
    limit: int = 50,
    offset: int = 0,
) -> tuple[list[Lead], int]:
    stmt = select(Lead).where(Lead.organization_id == ctx.organization_id)
    if not include_archived:
        stmt = stmt.where(Lead.is_archived.is_(False))
    if disposition:
        stmt = stmt.where(Lead.disposition == disposition)
    if q:
        pattern = f"%{q.strip()}%"
        stmt = stmt.where(
            or_(
                Lead.title.ilike(pattern),
                Lead.full_name.ilike(pattern),
                Lead.email.ilike(pattern),
                Lead.normalized_phone.ilike(pattern),
            )
        )
    stmt = _apply_owner_scope(stmt, Lead, ctx)
    stmt = _apply_sort(
        stmt,
        sort_by=sort_by,
        sort_dir=sort_dir,
        allowlist={
            "title": Lead.title,
            "full_name": Lead.full_name,
            "created_at": Lead.created_at,
            "updated_at": Lead.updated_at,
        },
        default_col=Lead.updated_at,
    )
    all_rows = list(session.scalars(stmt).all())
    return all_rows[offset : offset + limit], len(all_rows)


def get_lead(session: Session, *, ctx: TenantContext, lead_id: uuid.UUID) -> Lead:
    lead = session.scalar(
        select(Lead).where(Lead.id == lead_id, Lead.organization_id == ctx.organization_id)
    )
    if lead is None:
        raise NotFoundError("Lead not found.")
    _check_record_in_scope(lead.owner_membership_id, lead.team_id, ctx)
    return lead


def update_lead(
    session: Session,
    *,
    ctx: TenantContext,
    lead_id: uuid.UUID,
    expected_version: int | None = None,
    title: str | None = None,
    full_name: str | None = None,
    email: str | None = None,
    phone: str | None = None,
    disposition: str | None = None,
    owner_membership_id: uuid.UUID | None = None,
    is_archived: bool | None = None,
    custom_fields: dict[str, Any] | None = None,
) -> Lead:
    lead = get_lead(session, ctx=ctx, lead_id=lead_id)
    if expected_version is not None and lead.version != expected_version:
        raise ConflictError("Lead has been modified concurrently; refresh and retry.")
    if title is not None:
        lead.title = title.strip()
    if full_name is not None:
        lead.full_name = full_name.strip()
    if email is not None:
        lead.email = email.strip().lower() or None
    if phone is not None:
        lead.phone = phone.strip() or None
        lead.normalized_phone = normalize_phone_number(phone)
    if disposition is not None:
        lead.disposition = disposition.strip()
    if owner_membership_id is not None:
        owner_id, resolved_team = _verify_owner_and_team(
            session, ctx=ctx, owner_membership_id=owner_membership_id, team_id=lead.team_id
        )
        lead.owner_membership_id = owner_id
        lead.team_id = resolved_team
    if is_archived is not None:
        lead.is_archived = is_archived
    if custom_fields is not None:
        lead.custom_fields = custom_fields
    lead.version += 1
    session.flush()
    record_audit_event(
        session,
        organization_id=ctx.organization_id,
        actor_user_id=ctx.user_id,
        action="crm.lead_updated",
        resource_type="lead",
        resource_id=str(lead.id),
    )
    return lead


def convert_lead(
    session: Session,
    *,
    ctx: TenantContext,
    lead_id: uuid.UUID,
    create_deal: bool = True,
    deal_title: str | None = None,
    amount_minor: int | None = None,
    currency_code: str = "INR",
) -> tuple[Lead, Contact, Opportunity | None]:
    lead = get_lead(session, ctx=ctx, lead_id=lead_id)
    if lead.contact_id is not None:
        contact = get_contact(session, ctx=ctx, contact_id=lead.contact_id)
    else:
        contact = create_contact(
            session,
            ctx=ctx,
            full_name=lead.full_name,
            email=lead.email,
            phone=lead.phone,
            account_id=lead.account_id,
            owner_membership_id=lead.owner_membership_id,
            team_id=lead.team_id,
            allow_duplicate=True,
        )
        lead.contact_id = contact.id

    deal: Opportunity | None = None
    if create_deal:
        deal = create_opportunity(
            session,
            ctx=ctx,
            title=deal_title or lead.title,
            account_id=lead.account_id,
            contact_id=contact.id,
            lead_id=lead.id,
            amount_minor=amount_minor,
            currency_code=currency_code,
            owner_membership_id=lead.owner_membership_id,
            team_id=lead.team_id,
        )

    lead.is_archived = True
    lead.version += 1
    session.flush()
    record_audit_event(
        session,
        organization_id=ctx.organization_id,
        actor_user_id=ctx.user_id,
        action="crm.lead_converted",
        resource_type="lead",
        resource_id=str(lead.id),
        metadata={"contact_id": str(contact.id), "opportunity_id": str(deal.id) if deal else None},
    )
    return lead, contact, deal


def create_opportunity(
    session: Session,
    *,
    ctx: TenantContext,
    title: str,
    pipeline_id: uuid.UUID | None = None,
    stage_id: uuid.UUID | None = None,
    account_id: uuid.UUID | None = None,
    contact_id: uuid.UUID | None = None,
    lead_id: uuid.UUID | None = None,
    amount_minor: int | None = None,
    currency_code: str = "INR",
    expected_close_date: date | None = None,
    owner_membership_id: uuid.UUID | None = None,
    team_id: uuid.UUID | None = None,
    custom_fields: dict[str, Any] | None = None,
) -> Opportunity:
    default_pipeline = ensure_default_crm_setup(session, ctx.organization_id)
    resolved_pipeline_id = pipeline_id or default_pipeline.id
    _verify_fk_in_org(session, Pipeline, resolved_pipeline_id, ctx.organization_id, "Pipeline")

    if stage_id is None:
        first_stage = session.scalar(
            select(PipelineStage)
            .where(
                PipelineStage.organization_id == ctx.organization_id,
                PipelineStage.pipeline_id == resolved_pipeline_id,
            )
            .order_by(PipelineStage.position)
        )
        if first_stage is None:
            raise ConflictError("Selected pipeline has no stages.")
        resolved_stage_id = first_stage.id
    else:
        stage_obj = session.scalar(
            select(PipelineStage).where(
                PipelineStage.id == stage_id,
                PipelineStage.organization_id == ctx.organization_id,
                PipelineStage.pipeline_id == resolved_pipeline_id,
            )
        )
        if stage_obj is None:
            raise NotFoundError("Pipeline stage not found for selected pipeline.")
        resolved_stage_id = stage_obj.id

    _verify_fk_in_org(session, Account, account_id, ctx.organization_id, "Account")
    _verify_fk_in_org(session, Contact, contact_id, ctx.organization_id, "Contact")
    _verify_fk_in_org(session, Lead, lead_id, ctx.organization_id, "Lead")
    owner_id, resolved_team = _verify_owner_and_team(
        session, ctx=ctx, owner_membership_id=owner_membership_id, team_id=team_id
    )

    deal = Opportunity(
        organization_id=ctx.organization_id,
        account_id=account_id,
        contact_id=contact_id,
        lead_id=lead_id,
        title=title.strip(),
        pipeline_id=resolved_pipeline_id,
        stage_id=resolved_stage_id,
        amount_minor=amount_minor,
        currency_code=currency_code,
        expected_close_date=expected_close_date,
        owner_membership_id=owner_id,
        team_id=resolved_team,
        custom_fields=custom_fields or {},
    )
    session.add(deal)
    session.flush()
    session.add(
        StageHistory(
            organization_id=ctx.organization_id,
            entity_type="deal",
            entity_id=deal.id,
            from_stage_id=None,
            to_stage_id=resolved_stage_id,
            changed_by_user_id=ctx.user_id,
        )
    )
    record_audit_event(
        session,
        organization_id=ctx.organization_id,
        actor_user_id=ctx.user_id,
        action="crm.opportunity_created",
        resource_type="opportunity",
        resource_id=str(deal.id),
    )
    return deal


def transition_opportunity_stage(
    session: Session,
    *,
    ctx: TenantContext,
    opportunity_id: uuid.UUID,
    to_stage_id: uuid.UUID,
    expected_version: int | None = None,
) -> Opportunity:
    deal = session.scalar(
        select(Opportunity).where(
            Opportunity.id == opportunity_id,
            Opportunity.organization_id == ctx.organization_id,
        )
    )
    if deal is None:
        raise NotFoundError("Opportunity not found.")
    _check_record_in_scope(deal.owner_membership_id, deal.team_id, ctx)

    if expected_version is not None and deal.version != expected_version:
        raise ConflictError("Opportunity was modified concurrently; refresh and retry.")

    current_stage = session.scalar(select(PipelineStage).where(PipelineStage.id == deal.stage_id))
    target_stage = session.scalar(
        select(PipelineStage).where(
            PipelineStage.id == to_stage_id,
            PipelineStage.organization_id == ctx.organization_id,
            PipelineStage.pipeline_id == deal.pipeline_id,
        )
    )
    if target_stage is None:
        raise NotFoundError("Target stage not found in this pipeline.")

    if (
        current_stage is not None
        and current_stage.allowed_next_stage_ids
        and str(target_stage.id) not in current_stage.allowed_next_stage_ids
    ):
        raise ConflictError(
            f"Transition from '{current_stage.name}' to '{target_stage.name}' is not allowed."
        )

    prev_stage_id = deal.stage_id
    deal.stage_id = target_stage.id
    deal.version += 1
    session.add(
        StageHistory(
            organization_id=ctx.organization_id,
            entity_type="deal",
            entity_id=deal.id,
            from_stage_id=prev_stage_id,
            to_stage_id=target_stage.id,
            changed_by_user_id=ctx.user_id,
        )
    )
    session.add(
        Activity(
            organization_id=ctx.organization_id,
            entity_type="deal",
            entity_id=deal.id,
            activity_type="stage_change",
            summary=f"Stage changed to {target_stage.name}",
            actor_user_id=ctx.user_id,
            source="manual",
            metadata_json={
                "from_stage_id": str(prev_stage_id),
                "to_stage_id": str(target_stage.id),
            },
        )
    )
    session.flush()
    record_audit_event(
        session,
        organization_id=ctx.organization_id,
        actor_user_id=ctx.user_id,
        action="crm.opportunity_stage_changed",
        resource_type="opportunity",
        resource_id=str(deal.id),
        metadata={"to_stage_id": str(target_stage.id)},
    )
    return deal


def list_opportunities(
    session: Session,
    *,
    ctx: TenantContext,
    stage_id: uuid.UUID | None = None,
    include_archived: bool = False,
    sort_by: str | None = None,
    sort_dir: str = "desc",
    limit: int = 50,
    offset: int = 0,
) -> tuple[list[Opportunity], int]:
    stmt = select(Opportunity).where(Opportunity.organization_id == ctx.organization_id)
    if not include_archived:
        stmt = stmt.where(Opportunity.is_archived.is_(False))
    if stage_id is not None:
        stmt = stmt.where(Opportunity.stage_id == stage_id)
    stmt = _apply_owner_scope(stmt, Opportunity, ctx)
    stmt = _apply_sort(
        stmt,
        sort_by=sort_by,
        sort_dir=sort_dir,
        allowlist={
            "title": Opportunity.title,
            "amount_minor": Opportunity.amount_minor,
            "expected_close_date": Opportunity.expected_close_date,
            "created_at": Opportunity.created_at,
            "updated_at": Opportunity.updated_at,
        },
        default_col=Opportunity.updated_at,
    )
    all_rows = list(session.scalars(stmt).all())
    return all_rows[offset : offset + limit], len(all_rows)


def get_opportunity(
    session: Session, *, ctx: TenantContext, opportunity_id: uuid.UUID
) -> Opportunity:
    deal = session.scalar(
        select(Opportunity).where(
            Opportunity.id == opportunity_id,
            Opportunity.organization_id == ctx.organization_id,
        )
    )
    if deal is None:
        raise NotFoundError("Opportunity not found.")
    _check_record_in_scope(deal.owner_membership_id, deal.team_id, ctx)
    return deal


def update_opportunity(
    session: Session,
    *,
    ctx: TenantContext,
    opportunity_id: uuid.UUID,
    expected_version: int | None = None,
    title: str | None = None,
    amount_minor: int | None = None,
    currency_code: str | None = None,
    expected_close_date: date | None = None,
    owner_membership_id: uuid.UUID | None = None,
    is_archived: bool | None = None,
    custom_fields: dict[str, Any] | None = None,
) -> Opportunity:
    deal = get_opportunity(session, ctx=ctx, opportunity_id=opportunity_id)
    if expected_version is not None and deal.version != expected_version:
        raise ConflictError("Opportunity was modified concurrently; refresh and retry.")
    if title is not None:
        deal.title = title.strip()
    if amount_minor is not None:
        deal.amount_minor = amount_minor
    if currency_code is not None:
        deal.currency_code = currency_code
    if expected_close_date is not None:
        deal.expected_close_date = expected_close_date
    if owner_membership_id is not None:
        owner_id, resolved_team = _verify_owner_and_team(
            session, ctx=ctx, owner_membership_id=owner_membership_id, team_id=deal.team_id
        )
        deal.owner_membership_id = owner_id
        deal.team_id = resolved_team
    if is_archived is not None:
        deal.is_archived = is_archived
    if custom_fields is not None:
        deal.custom_fields = custom_fields
    deal.version += 1
    session.flush()
    record_audit_event(
        session,
        organization_id=ctx.organization_id,
        actor_user_id=ctx.user_id,
        action="crm.opportunity_updated",
        resource_type="opportunity",
        resource_id=str(deal.id),
    )
    return deal


def _load_scoped_entity(
    session: Session,
    *,
    entity_type: str,
    entity_id: uuid.UUID,
    ctx: TenantContext,
) -> Account | Contact | Lead | Opportunity:
    if entity_type == "account":
        acc = session.scalar(
            select(Account).where(
                Account.id == entity_id, Account.organization_id == ctx.organization_id
            )
        )
        if acc is None:
            raise NotFoundError("Account not found.")
        _check_record_in_scope(acc.owner_membership_id, acc.team_id, ctx)
        return acc
    if entity_type == "contact":
        contact = session.scalar(
            select(Contact).where(
                Contact.id == entity_id, Contact.organization_id == ctx.organization_id
            )
        )
        if contact is None:
            raise NotFoundError("Contact not found.")
        _check_record_in_scope(contact.owner_membership_id, contact.team_id, ctx)
        return contact
    if entity_type == "lead":
        lead = session.scalar(
            select(Lead).where(Lead.id == entity_id, Lead.organization_id == ctx.organization_id)
        )
        if lead is None:
            raise NotFoundError("Lead not found.")
        _check_record_in_scope(lead.owner_membership_id, lead.team_id, ctx)
        return lead
    if entity_type == "deal":
        deal = session.scalar(
            select(Opportunity).where(
                Opportunity.id == entity_id, Opportunity.organization_id == ctx.organization_id
            )
        )
        if deal is None:
            raise NotFoundError("Opportunity not found.")
        _check_record_in_scope(deal.owner_membership_id, deal.team_id, ctx)
        return deal
    raise ConflictError("Unsupported CRM entity type.")


def create_activity(
    session: Session,
    *,
    ctx: TenantContext,
    entity_type: str,
    entity_id: uuid.UUID,
    activity_type: str,
    summary: str,
    body: str | None = None,
    source: str = "manual",
    occurred_at: datetime | None = None,
    metadata: dict[str, Any] | None = None,
) -> Activity:
    _load_scoped_entity(session, entity_type=entity_type, entity_id=entity_id, ctx=ctx)

    act = Activity(
        organization_id=ctx.organization_id,
        entity_type=entity_type,
        entity_id=entity_id,
        activity_type=activity_type,
        summary=summary.strip(),
        body=body,
        actor_user_id=ctx.user_id,
        source=source,
        occurred_at=occurred_at or datetime.now(UTC),
        metadata_json=metadata or {},
    )
    session.add(act)
    session.flush()
    return act


def create_task(
    session: Session,
    *,
    ctx: TenantContext,
    title: str,
    description: str | None = None,
    assigned_to_membership_id: uuid.UUID | None = None,
    entity_type: str | None = None,
    entity_id: uuid.UUID | None = None,
    priority: str = "medium",
    due_at: datetime | None = None,
    source: str = "manual",
) -> Task:
    assignee_id = assigned_to_membership_id or ctx.membership_id
    if assignee_id is None:
        raise ConflictError("Task assignee membership is required.")
    assignee = session.scalar(
        select(OrganizationMembership).where(
            OrganizationMembership.id == assignee_id,
            OrganizationMembership.organization_id == ctx.organization_id,
        )
    )
    if assignee is None:
        raise NotFoundError("Assignee membership not found in active organization.")

    if entity_type and entity_id:
        model_map: dict[str, type[Account] | type[Contact] | type[Lead] | type[Opportunity]] = {
            "account": Account,
            "contact": Contact,
            "lead": Lead,
            "deal": Opportunity,
        }
        model = model_map.get(entity_type)
        if model is None:
            raise ConflictError("Unsupported entity type.")
        _verify_fk_in_org(session, model, entity_id, ctx.organization_id, "CRM record")  # type: ignore[arg-type]

    task = Task(
        organization_id=ctx.organization_id,
        entity_type=entity_type,
        entity_id=entity_id,
        title=title.strip(),
        description=description,
        assigned_to_membership_id=assignee.id,
        team_id=assignee.team_id,
        priority=priority,
        due_at=due_at,
        source=source,
        created_by_user_id=ctx.user_id,
    )
    session.add(task)
    session.flush()
    if ctx.membership_id is None or assignee.id != ctx.membership_id:
        emit_notification(
            session,
            organization_id=ctx.organization_id,
            recipient_membership_id=assignee.id,
            event_type="task.assigned",
            title=f"Follow-up assigned: {task.title[:120]}",
            body="A follow-up task has been assigned to you in DialNest CRM.",
            idempotency_key=f"task-assigned:{task.id}:{assignee.id}",
            resource_type="task",
            resource_id=str(task.id),
        )
    return task


def update_task(
    session: Session,
    *,
    ctx: TenantContext,
    task_id: uuid.UUID,
    expected_version: int | None = None,
    title: str | None = None,
    description: str | None = None,
    status: str | None = None,
    priority: str | None = None,
    due_at: datetime | None = None,
    assigned_to_membership_id: uuid.UUID | None = None,
) -> Task:
    task = session.scalar(
        select(Task).where(Task.id == task_id, Task.organization_id == ctx.organization_id)
    )
    if task is None:
        raise NotFoundError("Task not found.")
    _check_record_in_scope(task.assigned_to_membership_id, task.team_id, ctx)
    if expected_version is not None and task.version != expected_version:
        raise ConflictError("Task has been modified concurrently; refresh and retry.")

    if title is not None:
        task.title = title.strip()
    if description is not None:
        task.description = description
    if priority is not None:
        task.priority = priority
    if due_at is not None:
        task.due_at = due_at
    if status is not None:
        task.status = status
        task.completed_at = datetime.now(UTC) if status == "completed" else None
    reassigned = False
    if (
        assigned_to_membership_id is not None
        and assigned_to_membership_id != task.assigned_to_membership_id
    ):
        assignee = session.scalar(
            select(OrganizationMembership).where(
                OrganizationMembership.id == assigned_to_membership_id,
                OrganizationMembership.organization_id == ctx.organization_id,
            )
        )
        if assignee is None:
            raise NotFoundError("Assignee membership not found in active organization.")
        task.assigned_to_membership_id = assignee.id
        task.team_id = assignee.team_id
        reassigned = True

    task.version += 1
    session.flush()
    if reassigned and task.assigned_to_membership_id != ctx.membership_id:
        emit_notification(
            session,
            organization_id=ctx.organization_id,
            recipient_membership_id=task.assigned_to_membership_id,
            event_type="task.assigned",
            title=f"Follow-up reassigned: {task.title[:120]}",
            body="A follow-up task has been reassigned to you in DialNest CRM.",
            idempotency_key=f"task-assigned:{task.id}:v{task.version}",
            resource_type="task",
            resource_id=str(task.id),
        )
    return task


def list_tasks(
    session: Session,
    *,
    ctx: TenantContext,
    status_filter: str | None = None,
    limit: int = 50,
    offset: int = 0,
) -> tuple[list[Task], int]:
    stmt = select(Task).where(Task.organization_id == ctx.organization_id)
    if status_filter:
        stmt = stmt.where(Task.status == status_filter)
    if ctx.effective_scope != AccessScope.ORGANIZATION:
        if ctx.effective_scope in {AccessScope.TEAM, AccessScope.HIERARCHY}:
            stmt = stmt.where(
                or_(
                    Task.assigned_to_membership_id.in_(ctx.visible_membership_ids),
                    Task.team_id.in_(ctx.visible_team_ids),
                )
            )
        elif ctx.membership_id is not None:
            stmt = stmt.where(Task.assigned_to_membership_id == ctx.membership_id)
        else:
            stmt = stmt.where(Task.id.is_(None))
    rows = list(session.scalars(stmt.order_by(desc(Task.created_at))).all())
    return rows[offset : offset + limit], len(rows)


def get_record_timeline(
    session: Session,
    *,
    ctx: TenantContext,
    entity_type: str,
    entity_id: uuid.UUID,
) -> list[dict[str, Any]]:
    _load_scoped_entity(session, entity_type=entity_type, entity_id=entity_id, ctx=ctx)

    items: list[dict[str, Any]] = []
    for act in session.scalars(
        select(Activity).where(
            Activity.organization_id == ctx.organization_id,
            Activity.entity_type == entity_type,
            Activity.entity_id == entity_id,
        )
    ).all():
        items.append(
            {
                "kind": "activity",
                "id": str(act.id),
                "type": act.activity_type,
                "summary": act.summary,
                "body": act.body,
                "source": act.source,
                "occurred_at": act.occurred_at.isoformat(),
            }
        )
    for task in session.scalars(
        select(Task).where(
            Task.organization_id == ctx.organization_id,
            Task.entity_type == entity_type,
            Task.entity_id == entity_id,
        )
    ).all():
        items.append(
            {
                "kind": "task",
                "id": str(task.id),
                "type": task.status,
                "summary": task.title,
                "body": task.description,
                "source": task.source,
                "occurred_at": task.created_at.isoformat(),
            }
        )
    if entity_type in {"contact", "lead", "deal"}:
        call_col = {
            "contact": CallRecord.contact_id,
            "lead": CallRecord.lead_id,
            "deal": CallRecord.opportunity_id,
        }[entity_type]
        for call in session.scalars(
            select(CallRecord).where(
                CallRecord.organization_id == ctx.organization_id,
                call_col == entity_id,
            )
        ).all():
            items.append(
                {
                    "kind": "call",
                    "id": str(call.id),
                    "type": call.direction,
                    "summary": f"{call.direction.title()} call ({call.disposition})",
                    "body": call.notes,
                    "source": call.source,
                    "occurred_at": call.occurred_at.isoformat(),
                }
            )
    if entity_type == "deal":
        for sh in session.scalars(
            select(StageHistory).where(
                StageHistory.organization_id == ctx.organization_id,
                StageHistory.entity_type == "deal",
                StageHistory.entity_id == entity_id,
            )
        ).all():
            items.append(
                {
                    "kind": "stage_history",
                    "id": str(sh.id),
                    "type": "stage_transition",
                    "summary": f"Stage transition to {sh.to_stage_id}",
                    "body": None,
                    "source": "system",
                    "occurred_at": sh.created_at.isoformat(),
                }
            )
    items.sort(key=lambda item: str(item["occurred_at"]), reverse=True)
    return items


def add_excluded_phone_number(
    session: Session,
    *,
    ctx: TenantContext,
    phone_number: str,
    label: str | None = None,
) -> ExcludedPhoneNumber:
    norm = normalize_phone_number(phone_number)
    if not norm:
        raise ConflictError("Invalid phone number.")
    existing = session.scalar(
        select(ExcludedPhoneNumber).where(
            ExcludedPhoneNumber.organization_id == ctx.organization_id,
            ExcludedPhoneNumber.normalized_phone == norm,
        )
    )
    if existing is not None:
        raise ConflictError("Phone number is already excluded.")
    row = ExcludedPhoneNumber(
        organization_id=ctx.organization_id,
        phone_number=phone_number.strip(),
        normalized_phone=norm,
        label=label.strip() if label else None,
        is_active=True,
    )
    session.add(row)
    session.flush()
    return row
