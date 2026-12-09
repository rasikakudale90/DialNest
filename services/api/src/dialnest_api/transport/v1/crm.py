"""Universal CRM routes (accounts, contacts, leads, deals, stages, activities, tasks, timelines)."""

from __future__ import annotations

import uuid
from datetime import date, datetime
from typing import Any, Literal

from fastapi import APIRouter, Depends, Query, Response, status
from pydantic import BaseModel, Field
from sqlalchemy import select
from sqlalchemy.orm import Session

from dialnest_api.application.auth_dependencies import get_db, require_permission
from dialnest_api.application.crm_import_export_service import (
    commit_contact_csv_import,
    export_scoped_crm_csv,
    preview_contact_csv_import,
)
from dialnest_api.application.crm_service import (
    add_excluded_phone_number,
    convert_lead,
    create_account,
    create_activity,
    create_contact,
    create_lead,
    create_opportunity,
    create_pipeline,
    create_pipeline_stage,
    create_task,
    ensure_default_crm_setup,
    get_account,
    get_contact,
    get_lead,
    get_opportunity,
    get_record_timeline,
    list_accounts,
    list_contacts,
    list_leads,
    list_opportunities,
    list_tasks,
    merge_contacts,
    transition_opportunity_stage,
    update_account,
    update_contact,
    update_lead,
    update_opportunity,
    update_task,
)
from dialnest_api.domain.rbac_catalogue import Permission
from dialnest_api.infrastructure.models_crm import (
    Account,
    CallDisposition,
    Contact,
    ExcludedPhoneNumber,
    Lead,
    Opportunity,
    Pipeline,
    PipelineStage,
    Task,
)
from dialnest_api.infrastructure.rate_limiter import rate_limit
from dialnest_api.infrastructure.tenancy import TenantContext

router = APIRouter(prefix="/crm", tags=["CRM"])


class CreateAccountRequest(BaseModel):
    name: str = Field(min_length=1, max_length=200)
    industry: str | None = Field(default=None, max_length=120)
    website: str | None = Field(default=None, max_length=300)
    phone: str | None = Field(default=None, max_length=32)
    owner_membership_id: uuid.UUID | None = None
    team_id: uuid.UUID | None = None
    custom_fields: dict[str, Any] = Field(default_factory=dict)


class AccountResponse(BaseModel):
    id: uuid.UUID
    organization_id: uuid.UUID
    name: str
    industry: str | None
    website: str | None
    phone: str | None
    owner_membership_id: uuid.UUID | None
    is_archived: bool
    version: int


class CreateContactRequest(BaseModel):
    full_name: str = Field(min_length=1, max_length=200)
    email: str | None = Field(default=None, max_length=320)
    phone: str | None = Field(default=None, max_length=32)
    account_id: uuid.UUID | None = None
    owner_membership_id: uuid.UUID | None = None
    team_id: uuid.UUID | None = None
    custom_fields: dict[str, Any] = Field(default_factory=dict)
    allow_duplicate: bool = False


class UpdateContactRequest(BaseModel):
    expected_version: int | None = None
    full_name: str | None = Field(default=None, min_length=1, max_length=200)
    email: str | None = None
    phone: str | None = None
    account_id: uuid.UUID | None = None
    is_archived: bool | None = None
    custom_fields: dict[str, Any] | None = None


class ContactResponse(BaseModel):
    id: uuid.UUID
    organization_id: uuid.UUID
    account_id: uuid.UUID | None
    full_name: str
    email: str | None
    phone: str | None
    normalized_phone: str | None
    owner_membership_id: uuid.UUID | None
    is_archived: bool
    merged_into_contact_id: uuid.UUID | None
    version: int


class MergeContactsRequest(BaseModel):
    source_contact_id: uuid.UUID
    target_contact_id: uuid.UUID


class CreateLeadRequest(BaseModel):
    title: str = Field(min_length=1, max_length=200)
    full_name: str = Field(min_length=1, max_length=200)
    email: str | None = None
    phone: str | None = None
    source: str | None = None
    disposition: str = "Not set"
    account_id: uuid.UUID | None = None
    contact_id: uuid.UUID | None = None
    owner_membership_id: uuid.UUID | None = None
    team_id: uuid.UUID | None = None
    custom_fields: dict[str, Any] = Field(default_factory=dict)
    allow_duplicate: bool = False


class LeadResponse(BaseModel):
    id: uuid.UUID
    organization_id: uuid.UUID
    title: str
    full_name: str
    email: str | None
    phone: str | None
    normalized_phone: str | None
    disposition: str
    owner_membership_id: uuid.UUID | None
    is_archived: bool
    version: int


class CreateOpportunityRequest(BaseModel):
    title: str = Field(min_length=1, max_length=200)
    pipeline_id: uuid.UUID | None = None
    stage_id: uuid.UUID | None = None
    account_id: uuid.UUID | None = None
    contact_id: uuid.UUID | None = None
    lead_id: uuid.UUID | None = None
    amount_minor: int | None = Field(default=None, ge=0)
    currency_code: str = Field(default="INR", min_length=3, max_length=8)
    expected_close_date: date | None = None
    owner_membership_id: uuid.UUID | None = None
    team_id: uuid.UUID | None = None
    custom_fields: dict[str, Any] = Field(default_factory=dict)


class TransitionStageRequest(BaseModel):
    to_stage_id: uuid.UUID
    expected_version: int | None = None


class OpportunityResponse(BaseModel):
    id: uuid.UUID
    organization_id: uuid.UUID
    title: str
    pipeline_id: uuid.UUID
    stage_id: uuid.UUID
    account_id: uuid.UUID | None
    contact_id: uuid.UUID | None
    amount_minor: int | None
    currency_code: str
    expected_close_date: date | None
    owner_membership_id: uuid.UUID | None
    version: int


class CreateActivityRequest(BaseModel):
    entity_type: Literal["account", "contact", "lead", "deal"]
    entity_id: uuid.UUID
    activity_type: Literal["note", "call", "meeting"] = "note"
    summary: str = Field(min_length=1, max_length=300)
    body: str | None = None
    occurred_at: datetime | None = None


class CreateTaskRequest(BaseModel):
    title: str = Field(min_length=1, max_length=240)
    description: str | None = None
    assigned_to_membership_id: uuid.UUID | None = None
    entity_type: Literal["account", "contact", "lead", "deal"] | None = None
    entity_id: uuid.UUID | None = None
    priority: Literal["low", "medium", "high"] = "medium"
    due_at: datetime | None = None


class TaskResponse(BaseModel):
    id: uuid.UUID
    organization_id: uuid.UUID
    entity_type: str | None
    entity_id: uuid.UUID | None
    title: str
    status: str
    priority: str
    due_at: datetime | None
    source: str
    assigned_to_membership_id: uuid.UUID
    version: int


class PipelineStageResponse(BaseModel):
    id: uuid.UUID
    name: str
    position: int
    is_closed_won: bool
    is_closed_lost: bool


class PipelineResponse(BaseModel):
    id: uuid.UUID
    name: str
    entity_type: str
    is_default: bool
    stages: list[PipelineStageResponse]


class ExcludedNumberRequest(BaseModel):
    phone_number: str = Field(min_length=4, max_length=32)
    label: str | None = Field(default=None, max_length=120)


class CreatePipelineRequest(BaseModel):
    name: str = Field(min_length=2, max_length=120)
    entity_type: Literal["deal", "lead"] = "deal"
    is_default: bool = False


class CreatePipelineStageRequest(BaseModel):
    name: str = Field(min_length=1, max_length=100)
    position: int = Field(ge=1, le=100)
    is_closed_won: bool = False
    is_closed_lost: bool = False


class UpdateAccountRequest(BaseModel):
    expected_version: int | None = None
    name: str | None = Field(default=None, min_length=1, max_length=200)
    industry: str | None = Field(default=None, max_length=120)
    website: str | None = Field(default=None, max_length=300)
    phone: str | None = Field(default=None, max_length=32)
    owner_membership_id: uuid.UUID | None = None
    is_archived: bool | None = None
    custom_fields: dict[str, Any] | None = None


class UpdateLeadRequest(BaseModel):
    expected_version: int | None = None
    title: str | None = Field(default=None, min_length=1, max_length=200)
    full_name: str | None = Field(default=None, min_length=1, max_length=200)
    email: str | None = None
    phone: str | None = None
    disposition: str | None = None
    owner_membership_id: uuid.UUID | None = None
    is_archived: bool | None = None
    custom_fields: dict[str, Any] | None = None


class ConvertLeadRequest(BaseModel):
    create_deal: bool = True
    deal_title: str | None = Field(default=None, max_length=200)
    amount_minor: int | None = Field(default=None, ge=0)
    currency_code: str = Field(default="INR", min_length=3, max_length=8)


class UpdateOpportunityRequest(BaseModel):
    expected_version: int | None = None
    title: str | None = Field(default=None, min_length=1, max_length=200)
    amount_minor: int | None = Field(default=None, ge=0)
    currency_code: str | None = Field(default=None, min_length=3, max_length=8)
    expected_close_date: date | None = None
    owner_membership_id: uuid.UUID | None = None
    is_archived: bool | None = None
    custom_fields: dict[str, Any] | None = None


class UpdateTaskRequest(BaseModel):
    expected_version: int | None = None
    title: str | None = Field(default=None, min_length=1, max_length=240)
    description: str | None = None
    status: Literal["open", "in_progress", "completed", "cancelled"] | None = None
    priority: Literal["low", "medium", "high"] | None = None
    due_at: datetime | None = None
    assigned_to_membership_id: uuid.UUID | None = None


class ContactCsvImportRequest(BaseModel):
    csv_text: str = Field(min_length=5, max_length=2_000_000)


def _account_resp(a: Account) -> AccountResponse:
    return AccountResponse(
        id=a.id,
        organization_id=a.organization_id,
        name=a.name,
        industry=a.industry,
        website=a.website,
        phone=a.phone,
        owner_membership_id=a.owner_membership_id,
        is_archived=a.is_archived,
        version=a.version,
    )


def _contact_resp(c: Contact) -> ContactResponse:
    return ContactResponse(
        id=c.id,
        organization_id=c.organization_id,
        account_id=c.account_id,
        full_name=c.full_name,
        email=c.email,
        phone=c.phone,
        normalized_phone=c.normalized_phone,
        owner_membership_id=c.owner_membership_id,
        is_archived=c.is_archived,
        merged_into_contact_id=c.merged_into_contact_id,
        version=c.version,
    )


def _lead_resp(lead: Lead) -> LeadResponse:
    return LeadResponse(
        id=lead.id,
        organization_id=lead.organization_id,
        title=lead.title,
        full_name=lead.full_name,
        email=lead.email,
        phone=lead.phone,
        normalized_phone=lead.normalized_phone,
        disposition=lead.disposition,
        owner_membership_id=lead.owner_membership_id,
        is_archived=lead.is_archived,
        version=lead.version,
    )


def _deal_resp(d: Opportunity) -> OpportunityResponse:
    return OpportunityResponse(
        id=d.id,
        organization_id=d.organization_id,
        title=d.title,
        pipeline_id=d.pipeline_id,
        stage_id=d.stage_id,
        account_id=d.account_id,
        contact_id=d.contact_id,
        amount_minor=d.amount_minor,
        currency_code=d.currency_code,
        expected_close_date=d.expected_close_date,
        owner_membership_id=d.owner_membership_id,
        version=d.version,
    )


def _task_resp(t: Task) -> TaskResponse:
    return TaskResponse(
        id=t.id,
        organization_id=t.organization_id,
        entity_type=t.entity_type,
        entity_id=t.entity_id,
        title=t.title,
        status=t.status,
        priority=t.priority,
        due_at=t.due_at,
        source=t.source,
        assigned_to_membership_id=t.assigned_to_membership_id,
        version=t.version,
    )


@router.get("/pipelines", response_model=list[PipelineResponse])
def get_pipelines(
    ctx: TenantContext = Depends(require_permission(Permission.CRM_READ.value)),
    session: Session = Depends(get_db),
) -> list[PipelineResponse]:
    ensure_default_crm_setup(session, ctx.organization_id)
    pipelines = list(
        session.scalars(
            select(Pipeline).where(Pipeline.organization_id == ctx.organization_id)
        ).all()
    )
    out: list[PipelineResponse] = []
    for p in pipelines:
        stages = list(
            session.scalars(
                select(PipelineStage)
                .where(PipelineStage.pipeline_id == p.id)
                .order_by(PipelineStage.position)
            ).all()
        )
        out.append(
            PipelineResponse(
                id=p.id,
                name=p.name,
                entity_type=p.entity_type,
                is_default=p.is_default,
                stages=[
                    PipelineStageResponse(
                        id=s.id,
                        name=s.name,
                        position=s.position,
                        is_closed_won=s.is_closed_won,
                        is_closed_lost=s.is_closed_lost,
                    )
                    for s in stages
                ],
            )
        )
    return out


@router.post("/pipelines", status_code=status.HTTP_201_CREATED)
def post_pipeline(
    body: CreatePipelineRequest,
    ctx: TenantContext = Depends(require_permission(Permission.ORG_UPDATE.value)),
    session: Session = Depends(get_db),
) -> dict[str, Any]:
    pipeline = create_pipeline(
        session, ctx=ctx, name=body.name, entity_type=body.entity_type, is_default=body.is_default
    )
    return {
        "id": str(pipeline.id),
        "name": pipeline.name,
        "entity_type": pipeline.entity_type,
        "is_default": pipeline.is_default,
    }


@router.post("/pipelines/{pipeline_id}/stages", status_code=status.HTTP_201_CREATED)
def post_pipeline_stage(
    pipeline_id: uuid.UUID,
    body: CreatePipelineStageRequest,
    ctx: TenantContext = Depends(require_permission(Permission.ORG_UPDATE.value)),
    session: Session = Depends(get_db),
) -> PipelineStageResponse:
    stage = create_pipeline_stage(
        session,
        ctx=ctx,
        pipeline_id=pipeline_id,
        name=body.name,
        position=body.position,
        is_closed_won=body.is_closed_won,
        is_closed_lost=body.is_closed_lost,
    )
    return PipelineStageResponse(
        id=stage.id,
        name=stage.name,
        position=stage.position,
        is_closed_won=stage.is_closed_won,
        is_closed_lost=stage.is_closed_lost,
    )


@router.get("/dispositions", response_model=list[str])
def get_dispositions(
    ctx: TenantContext = Depends(require_permission(Permission.CRM_READ.value)),
    session: Session = Depends(get_db),
) -> list[str]:
    ensure_default_crm_setup(session, ctx.organization_id)
    rows = list(
        session.scalars(
            select(CallDisposition.name)
            .where(
                CallDisposition.organization_id == ctx.organization_id,
                CallDisposition.is_active.is_(True),
            )
            .order_by(CallDisposition.position)
        ).all()
    )
    return rows


@router.post("/accounts", response_model=AccountResponse, status_code=status.HTTP_201_CREATED)
def post_account(
    body: CreateAccountRequest,
    ctx: TenantContext = Depends(require_permission(Permission.CRM_WRITE.value)),
    session: Session = Depends(get_db),
) -> AccountResponse:
    acc = create_account(
        session,
        ctx=ctx,
        name=body.name,
        industry=body.industry,
        website=body.website,
        phone=body.phone,
        owner_membership_id=body.owner_membership_id,
        team_id=body.team_id,
        custom_fields=body.custom_fields,
    )
    return AccountResponse(
        id=acc.id,
        organization_id=acc.organization_id,
        name=acc.name,
        industry=acc.industry,
        website=acc.website,
        phone=acc.phone,
        owner_membership_id=acc.owner_membership_id,
        is_archived=acc.is_archived,
        version=acc.version,
    )


@router.get("/accounts")
def get_accounts(
    q: str | None = Query(default=None),
    include_archived: bool = Query(default=False),
    sort_by: str | None = Query(default=None),
    sort_dir: Literal["asc", "desc"] = Query(default="desc"),
    limit: int = Query(default=50, ge=1, le=200),
    offset: int = Query(default=0, ge=0),
    ctx: TenantContext = Depends(require_permission(Permission.CRM_READ.value)),
    session: Session = Depends(get_db),
) -> dict[str, Any]:
    rows, total = list_accounts(
        session,
        ctx=ctx,
        q=q,
        include_archived=include_archived,
        sort_by=sort_by,
        sort_dir=sort_dir,
        limit=limit,
        offset=offset,
    )
    return {
        "items": [_account_resp(a) for a in rows],
        "total": total,
        "limit": limit,
        "offset": offset,
    }


@router.get("/accounts/{account_id}", response_model=AccountResponse)
def get_account_detail(
    account_id: uuid.UUID,
    ctx: TenantContext = Depends(require_permission(Permission.CRM_READ.value)),
    session: Session = Depends(get_db),
) -> AccountResponse:
    return _account_resp(get_account(session, ctx=ctx, account_id=account_id))


@router.patch("/accounts/{account_id}", response_model=AccountResponse)
def patch_account(
    account_id: uuid.UUID,
    body: UpdateAccountRequest,
    ctx: TenantContext = Depends(require_permission(Permission.CRM_WRITE.value)),
    session: Session = Depends(get_db),
) -> AccountResponse:
    acc = update_account(
        session,
        ctx=ctx,
        account_id=account_id,
        expected_version=body.expected_version,
        name=body.name,
        industry=body.industry,
        website=body.website,
        phone=body.phone,
        owner_membership_id=body.owner_membership_id,
        is_archived=body.is_archived,
        custom_fields=body.custom_fields,
    )
    return _account_resp(acc)


@router.post("/contacts", response_model=ContactResponse, status_code=status.HTTP_201_CREATED)
def post_contact(
    body: CreateContactRequest,
    ctx: TenantContext = Depends(require_permission(Permission.CRM_WRITE.value)),
    session: Session = Depends(get_db),
) -> ContactResponse:
    c = create_contact(
        session,
        ctx=ctx,
        full_name=body.full_name,
        email=body.email,
        phone=body.phone,
        account_id=body.account_id,
        owner_membership_id=body.owner_membership_id,
        team_id=body.team_id,
        custom_fields=body.custom_fields,
        allow_duplicate=body.allow_duplicate,
    )
    return ContactResponse(
        id=c.id,
        organization_id=c.organization_id,
        account_id=c.account_id,
        full_name=c.full_name,
        email=c.email,
        phone=c.phone,
        normalized_phone=c.normalized_phone,
        owner_membership_id=c.owner_membership_id,
        is_archived=c.is_archived,
        merged_into_contact_id=c.merged_into_contact_id,
        version=c.version,
    )


@router.get("/contacts")
def get_contacts(
    q: str | None = Query(default=None),
    account_id: uuid.UUID | None = Query(default=None),
    include_archived: bool = Query(default=False),
    sort_by: str | None = Query(default=None),
    sort_dir: Literal["asc", "desc"] = Query(default="desc"),
    limit: int = Query(default=50, ge=1, le=200),
    offset: int = Query(default=0, ge=0),
    ctx: TenantContext = Depends(require_permission(Permission.CRM_READ.value)),
    session: Session = Depends(get_db),
) -> dict[str, Any]:
    rows, total = list_contacts(
        session,
        ctx=ctx,
        q=q,
        account_id=account_id,
        include_archived=include_archived,
        sort_by=sort_by,
        sort_dir=sort_dir,
        limit=limit,
        offset=offset,
    )
    return {
        "items": [_contact_resp(c) for c in rows],
        "total": total,
        "limit": limit,
        "offset": offset,
    }


@router.post("/contacts/import-preview")
def post_contact_import_preview(
    body: ContactCsvImportRequest,
    ctx: TenantContext = Depends(require_permission(Permission.CRM_WRITE.value)),
    session: Session = Depends(get_db),
) -> dict[str, Any]:
    rows = preview_contact_csv_import(session, ctx=ctx, csv_text=body.csv_text)
    return {
        "total_rows": len(rows),
        "valid_count": sum(1 for r in rows if r.valid),
        "error_count": sum(1 for r in rows if not r.valid),
        "rows": [
            {
                "row_number": r.row_number,
                "full_name": r.full_name,
                "email": r.email,
                "phone": r.phone,
                "normalized_phone": r.normalized_phone,
                "valid": r.valid,
                "errors": r.errors,
            }
            for r in rows
        ],
    }


@router.post(
    "/contacts/import-commit",
    status_code=status.HTTP_201_CREATED,
    dependencies=[
        Depends(rate_limit("crm_contact_import", limit_attr="RATE_LIMIT_SENSITIVE_PER_MINUTE"))
    ],
)
def post_contact_import_commit(
    body: ContactCsvImportRequest,
    ctx: TenantContext = Depends(require_permission(Permission.CRM_WRITE.value)),
    session: Session = Depends(get_db),
) -> dict[str, Any]:
    return commit_contact_csv_import(session, ctx=ctx, csv_text=body.csv_text)


@router.get("/contacts/{contact_id}", response_model=ContactResponse)
def get_contact_detail(
    contact_id: uuid.UUID,
    ctx: TenantContext = Depends(require_permission(Permission.CRM_READ.value)),
    session: Session = Depends(get_db),
) -> ContactResponse:
    return _contact_resp(get_contact(session, ctx=ctx, contact_id=contact_id))


@router.patch("/contacts/{contact_id}", response_model=ContactResponse)
def patch_contact(
    contact_id: uuid.UUID,
    body: UpdateContactRequest,
    ctx: TenantContext = Depends(require_permission(Permission.CRM_WRITE.value)),
    session: Session = Depends(get_db),
) -> ContactResponse:
    c = update_contact(
        session,
        ctx=ctx,
        contact_id=contact_id,
        expected_version=body.expected_version,
        full_name=body.full_name,
        email=body.email,
        phone=body.phone,
        account_id=body.account_id,
        is_archived=body.is_archived,
        custom_fields=body.custom_fields,
    )
    return ContactResponse(
        id=c.id,
        organization_id=c.organization_id,
        account_id=c.account_id,
        full_name=c.full_name,
        email=c.email,
        phone=c.phone,
        normalized_phone=c.normalized_phone,
        owner_membership_id=c.owner_membership_id,
        is_archived=c.is_archived,
        merged_into_contact_id=c.merged_into_contact_id,
        version=c.version,
    )


@router.post("/contacts/merge", response_model=ContactResponse)
def post_merge_contacts(
    body: MergeContactsRequest,
    ctx: TenantContext = Depends(require_permission(Permission.CRM_WRITE.value)),
    session: Session = Depends(get_db),
) -> ContactResponse:
    c = merge_contacts(
        session,
        ctx=ctx,
        source_contact_id=body.source_contact_id,
        target_contact_id=body.target_contact_id,
    )
    return ContactResponse(
        id=c.id,
        organization_id=c.organization_id,
        account_id=c.account_id,
        full_name=c.full_name,
        email=c.email,
        phone=c.phone,
        normalized_phone=c.normalized_phone,
        owner_membership_id=c.owner_membership_id,
        is_archived=c.is_archived,
        merged_into_contact_id=c.merged_into_contact_id,
        version=c.version,
    )


@router.post("/leads", response_model=LeadResponse, status_code=status.HTTP_201_CREATED)
def post_lead(
    body: CreateLeadRequest,
    ctx: TenantContext = Depends(require_permission(Permission.CRM_WRITE.value)),
    session: Session = Depends(get_db),
) -> LeadResponse:
    lead = create_lead(
        session,
        ctx=ctx,
        title=body.title,
        full_name=body.full_name,
        email=body.email,
        phone=body.phone,
        source=body.source,
        disposition=body.disposition,
        account_id=body.account_id,
        contact_id=body.contact_id,
        owner_membership_id=body.owner_membership_id,
        team_id=body.team_id,
        custom_fields=body.custom_fields,
        allow_duplicate=body.allow_duplicate,
    )
    return LeadResponse(
        id=lead.id,
        organization_id=lead.organization_id,
        title=lead.title,
        full_name=lead.full_name,
        email=lead.email,
        phone=lead.phone,
        normalized_phone=lead.normalized_phone,
        disposition=lead.disposition,
        owner_membership_id=lead.owner_membership_id,
        is_archived=lead.is_archived,
        version=lead.version,
    )


@router.get("/leads")
def get_leads(
    q: str | None = Query(default=None),
    disposition: str | None = Query(default=None),
    include_archived: bool = Query(default=False),
    sort_by: str | None = Query(default=None),
    sort_dir: Literal["asc", "desc"] = Query(default="desc"),
    limit: int = Query(default=50, ge=1, le=200),
    offset: int = Query(default=0, ge=0),
    ctx: TenantContext = Depends(require_permission(Permission.CRM_READ.value)),
    session: Session = Depends(get_db),
) -> dict[str, Any]:
    rows, total = list_leads(
        session,
        ctx=ctx,
        q=q,
        disposition=disposition,
        include_archived=include_archived,
        sort_by=sort_by,
        sort_dir=sort_dir,
        limit=limit,
        offset=offset,
    )
    return {
        "items": [_lead_resp(lead) for lead in rows],
        "total": total,
        "limit": limit,
        "offset": offset,
    }


@router.get("/leads/{lead_id}", response_model=LeadResponse)
def get_lead_detail(
    lead_id: uuid.UUID,
    ctx: TenantContext = Depends(require_permission(Permission.CRM_READ.value)),
    session: Session = Depends(get_db),
) -> LeadResponse:
    return _lead_resp(get_lead(session, ctx=ctx, lead_id=lead_id))


@router.patch("/leads/{lead_id}", response_model=LeadResponse)
def patch_lead(
    lead_id: uuid.UUID,
    body: UpdateLeadRequest,
    ctx: TenantContext = Depends(require_permission(Permission.CRM_WRITE.value)),
    session: Session = Depends(get_db),
) -> LeadResponse:
    lead = update_lead(
        session,
        ctx=ctx,
        lead_id=lead_id,
        expected_version=body.expected_version,
        title=body.title,
        full_name=body.full_name,
        email=body.email,
        phone=body.phone,
        disposition=body.disposition,
        owner_membership_id=body.owner_membership_id,
        is_archived=body.is_archived,
        custom_fields=body.custom_fields,
    )
    return _lead_resp(lead)


@router.post("/leads/{lead_id}/convert")
def post_convert_lead(
    lead_id: uuid.UUID,
    body: ConvertLeadRequest,
    ctx: TenantContext = Depends(require_permission(Permission.CRM_WRITE.value)),
    session: Session = Depends(get_db),
) -> dict[str, Any]:
    lead, contact, deal = convert_lead(
        session,
        ctx=ctx,
        lead_id=lead_id,
        create_deal=body.create_deal,
        deal_title=body.deal_title,
        amount_minor=body.amount_minor,
        currency_code=body.currency_code,
    )
    return {
        "lead": _lead_resp(lead).model_dump(mode="json"),
        "contact": _contact_resp(contact).model_dump(mode="json"),
        "opportunity": _deal_resp(deal).model_dump(mode="json") if deal else None,
    }


@router.post(
    "/opportunities", response_model=OpportunityResponse, status_code=status.HTTP_201_CREATED
)
def post_opportunity(
    body: CreateOpportunityRequest,
    ctx: TenantContext = Depends(require_permission(Permission.CRM_WRITE.value)),
    session: Session = Depends(get_db),
) -> OpportunityResponse:
    deal = create_opportunity(
        session,
        ctx=ctx,
        title=body.title,
        pipeline_id=body.pipeline_id,
        stage_id=body.stage_id,
        account_id=body.account_id,
        contact_id=body.contact_id,
        lead_id=body.lead_id,
        amount_minor=body.amount_minor,
        currency_code=body.currency_code,
        expected_close_date=body.expected_close_date,
        owner_membership_id=body.owner_membership_id,
        team_id=body.team_id,
        custom_fields=body.custom_fields,
    )
    return OpportunityResponse(
        id=deal.id,
        organization_id=deal.organization_id,
        title=deal.title,
        pipeline_id=deal.pipeline_id,
        stage_id=deal.stage_id,
        account_id=deal.account_id,
        contact_id=deal.contact_id,
        amount_minor=deal.amount_minor,
        currency_code=deal.currency_code,
        expected_close_date=deal.expected_close_date,
        owner_membership_id=deal.owner_membership_id,
        version=deal.version,
    )


@router.post("/opportunities/{opportunity_id}/stage", response_model=OpportunityResponse)
def post_opportunity_stage(
    opportunity_id: uuid.UUID,
    body: TransitionStageRequest,
    ctx: TenantContext = Depends(require_permission(Permission.CRM_WRITE.value)),
    session: Session = Depends(get_db),
) -> OpportunityResponse:
    deal = transition_opportunity_stage(
        session,
        ctx=ctx,
        opportunity_id=opportunity_id,
        to_stage_id=body.to_stage_id,
        expected_version=body.expected_version,
    )
    return OpportunityResponse(
        id=deal.id,
        organization_id=deal.organization_id,
        title=deal.title,
        pipeline_id=deal.pipeline_id,
        stage_id=deal.stage_id,
        account_id=deal.account_id,
        contact_id=deal.contact_id,
        amount_minor=deal.amount_minor,
        currency_code=deal.currency_code,
        expected_close_date=deal.expected_close_date,
        owner_membership_id=deal.owner_membership_id,
        version=deal.version,
    )


@router.get("/opportunities")
def get_opportunities(
    stage_id: uuid.UUID | None = Query(default=None),
    include_archived: bool = Query(default=False),
    sort_by: str | None = Query(default=None),
    sort_dir: Literal["asc", "desc"] = Query(default="desc"),
    limit: int = Query(default=50, ge=1, le=200),
    offset: int = Query(default=0, ge=0),
    ctx: TenantContext = Depends(require_permission(Permission.CRM_READ.value)),
    session: Session = Depends(get_db),
) -> dict[str, Any]:
    rows, total = list_opportunities(
        session,
        ctx=ctx,
        stage_id=stage_id,
        include_archived=include_archived,
        sort_by=sort_by,
        sort_dir=sort_dir,
        limit=limit,
        offset=offset,
    )
    return {
        "items": [_deal_resp(d) for d in rows],
        "total": total,
        "limit": limit,
        "offset": offset,
    }


@router.get("/opportunities/{opportunity_id}", response_model=OpportunityResponse)
def get_opportunity_detail(
    opportunity_id: uuid.UUID,
    ctx: TenantContext = Depends(require_permission(Permission.CRM_READ.value)),
    session: Session = Depends(get_db),
) -> OpportunityResponse:
    return _deal_resp(get_opportunity(session, ctx=ctx, opportunity_id=opportunity_id))


@router.patch("/opportunities/{opportunity_id}", response_model=OpportunityResponse)
def patch_opportunity(
    opportunity_id: uuid.UUID,
    body: UpdateOpportunityRequest,
    ctx: TenantContext = Depends(require_permission(Permission.CRM_WRITE.value)),
    session: Session = Depends(get_db),
) -> OpportunityResponse:
    deal = update_opportunity(
        session,
        ctx=ctx,
        opportunity_id=opportunity_id,
        expected_version=body.expected_version,
        title=body.title,
        amount_minor=body.amount_minor,
        currency_code=body.currency_code,
        expected_close_date=body.expected_close_date,
        owner_membership_id=body.owner_membership_id,
        is_archived=body.is_archived,
        custom_fields=body.custom_fields,
    )
    return _deal_resp(deal)


@router.post("/activities", status_code=status.HTTP_201_CREATED)
def post_activity(
    body: CreateActivityRequest,
    ctx: TenantContext = Depends(require_permission(Permission.CRM_WRITE.value)),
    session: Session = Depends(get_db),
) -> dict[str, Any]:
    act = create_activity(
        session,
        ctx=ctx,
        entity_type=body.entity_type,
        entity_id=body.entity_id,
        activity_type=body.activity_type,
        summary=body.summary,
        body=body.body,
        occurred_at=body.occurred_at,
    )
    return {"id": str(act.id), "summary": act.summary, "occurred_at": act.occurred_at.isoformat()}


@router.post("/tasks", response_model=TaskResponse, status_code=status.HTTP_201_CREATED)
def post_task(
    body: CreateTaskRequest,
    ctx: TenantContext = Depends(require_permission(Permission.CRM_WRITE.value)),
    session: Session = Depends(get_db),
) -> TaskResponse:
    task = create_task(
        session,
        ctx=ctx,
        title=body.title,
        description=body.description,
        assigned_to_membership_id=body.assigned_to_membership_id,
        entity_type=body.entity_type,
        entity_id=body.entity_id,
        priority=body.priority,
        due_at=body.due_at,
    )
    return TaskResponse(
        id=task.id,
        organization_id=task.organization_id,
        entity_type=task.entity_type,
        entity_id=task.entity_id,
        title=task.title,
        status=task.status,
        priority=task.priority,
        due_at=task.due_at,
        source=task.source,
        assigned_to_membership_id=task.assigned_to_membership_id,
        version=task.version,
    )


@router.get("/tasks")
def get_tasks(
    status_filter: str | None = Query(default=None, alias="status"),
    limit: int = Query(default=50, ge=1, le=200),
    offset: int = Query(default=0, ge=0),
    ctx: TenantContext = Depends(require_permission(Permission.CRM_READ.value)),
    session: Session = Depends(get_db),
) -> dict[str, Any]:
    rows, total = list_tasks(
        session, ctx=ctx, status_filter=status_filter, limit=limit, offset=offset
    )
    return {
        "items": [_task_resp(t) for t in rows],
        "total": total,
        "limit": limit,
        "offset": offset,
    }


@router.patch("/tasks/{task_id}", response_model=TaskResponse)
def patch_task(
    task_id: uuid.UUID,
    body: UpdateTaskRequest,
    ctx: TenantContext = Depends(require_permission(Permission.CRM_WRITE.value)),
    session: Session = Depends(get_db),
) -> TaskResponse:
    task = update_task(
        session,
        ctx=ctx,
        task_id=task_id,
        expected_version=body.expected_version,
        title=body.title,
        description=body.description,
        status=body.status,
        priority=body.priority,
        due_at=body.due_at,
        assigned_to_membership_id=body.assigned_to_membership_id,
    )
    return _task_resp(task)


@router.get(
    "/export",
    dependencies=[Depends(rate_limit("crm_export", limit_attr="RATE_LIMIT_SENSITIVE_PER_MINUTE"))],
)
def get_crm_export(
    entity_type: Literal["accounts", "contacts", "leads", "deals"] = Query(default="contacts"),
    ctx: TenantContext = Depends(require_permission(Permission.CRM_EXPORT.value)),
    session: Session = Depends(get_db),
) -> Response:
    csv_text = export_scoped_crm_csv(session, ctx=ctx, entity_type=entity_type)
    return Response(
        content=csv_text,
        media_type="text/csv; charset=utf-8",
        headers={"Content-Disposition": f'attachment; filename="dialnest-{entity_type}.csv"'},
    )


@router.get("/records/{entity_type}/{entity_id}/timeline")
def get_timeline(
    entity_type: Literal["account", "contact", "lead", "deal"],
    entity_id: uuid.UUID,
    ctx: TenantContext = Depends(require_permission(Permission.CRM_READ.value)),
    session: Session = Depends(get_db),
) -> dict[str, Any]:
    items = get_record_timeline(session, ctx=ctx, entity_type=entity_type, entity_id=entity_id)
    return {"entity_type": entity_type, "entity_id": str(entity_id), "items": items}


@router.post("/excluded-numbers", status_code=status.HTTP_201_CREATED)
def post_excluded_number(
    body: ExcludedNumberRequest,
    ctx: TenantContext = Depends(require_permission(Permission.ORG_UPDATE.value)),
    session: Session = Depends(get_db),
) -> dict[str, Any]:
    row = add_excluded_phone_number(
        session, ctx=ctx, phone_number=body.phone_number, label=body.label
    )
    return {
        "id": str(row.id),
        "phone_number": row.phone_number,
        "normalized_phone": row.normalized_phone,
        "label": row.label,
    }


@router.get("/excluded-numbers")
def get_excluded_numbers(
    ctx: TenantContext = Depends(require_permission(Permission.ORG_READ.value)),
    session: Session = Depends(get_db),
) -> list[dict[str, Any]]:
    rows = list(
        session.scalars(
            select(ExcludedPhoneNumber).where(
                ExcludedPhoneNumber.organization_id == ctx.organization_id,
                ExcludedPhoneNumber.is_active.is_(True),
            )
        ).all()
    )
    return [
        {
            "id": str(r.id),
            "phone_number": r.phone_number,
            "normalized_phone": r.normalized_phone,
            "label": r.label,
        }
        for r in rows
    ]
