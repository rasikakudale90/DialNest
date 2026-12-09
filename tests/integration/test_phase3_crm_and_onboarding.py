"""Integration, concurrency, merge, scope, and cross-tenant tests for Phase 3 CRM."""

from __future__ import annotations

from conftest import issue_test_jwt
from fastapi.testclient import TestClient


def _hdr(token: str, org_id: str | None = None) -> dict[str, str]:
    headers = {"Authorization": f"Bearer {token}"}
    if org_id:
        headers["X-Organization-Id"] = org_id
    return headers


def test_crm_lifecycle_duplicate_merge_concurrency_and_timeline(client: TestClient) -> None:
    owner_token = issue_test_jwt(sub="sub-crm-owner", email="crmowner@example.com")
    org_id = client.post(
        "/api/v1/organizations",
        json={"name": "Apex Realty", "slug": "apex-realty"},
        headers=_hdr(owner_token),
    ).json()["id"]

    # Pipelines & Dispositions auto-provisioned
    pipelines = client.get("/api/v1/crm/pipelines", headers=_hdr(owner_token, org_id)).json()
    assert len(pipelines) == 1
    stages = pipelines[0]["stages"]
    assert stages[0]["name"] == "New"
    qualified_stage_id = next(s["id"] for s in stages if s["name"] == "Qualified")

    # Account creation
    acc = client.post(
        "/api/v1/crm/accounts",
        json={"name": "Skyline Builders", "industry": "Real Estate", "phone": "09820011223"},
        headers=_hdr(owner_token, org_id),
    )
    assert acc.status_code == 201
    acc_id = acc.json()["id"]

    # Contact creation + Indian phone duplicate detection (+91 vs 0-prefixed vs 10-digit)
    c1 = client.post(
        "/api/v1/crm/contacts",
        json={
            "full_name": "Aarav Deshmukh",
            "phone": "9876543210",
            "email": "aarav@skyline.example",
            "account_id": acc_id,
        },
        headers=_hdr(owner_token, org_id),
    )
    assert c1.status_code == 201
    c1_id = c1.json()["id"]
    assert c1.json()["normalized_phone"] == "+919876543210"

    dup_c = client.post(
        "/api/v1/crm/contacts",
        json={"full_name": "Aarav D", "phone": "+91 98765-43210"},
        headers=_hdr(owner_token, org_id),
    )
    assert dup_c.status_code == 409
    assert dup_c.json()["error"]["code"] == "DUPLICATE_DETECTED"

    # Explicit override allowed -> create second contact then merge cleanly preserving history
    c2 = client.post(
        "/api/v1/crm/contacts",
        json={"full_name": "Aarav Secondary", "phone": "09876543210", "allow_duplicate": True},
        headers=_hdr(owner_token, org_id),
    )
    assert c2.status_code == 201
    c2_id = c2.json()["id"]

    # Optimistic concurrency conflict check
    stale_patch = client.patch(
        f"/api/v1/crm/contacts/{c1_id}",
        json={"expected_version": 99, "full_name": "Stale Edit"},
        headers=_hdr(owner_token, org_id),
    )
    assert stale_patch.status_code == 409

    # Attach activity & task to c2, then merge c2 -> c1
    client.post(
        "/api/v1/crm/activities",
        json={
            "entity_type": "contact",
            "entity_id": c2_id,
            "activity_type": "note",
            "summary": "Requested brochure on WhatsApp",
        },
        headers=_hdr(owner_token, org_id),
    )
    client.post(
        "/api/v1/crm/tasks",
        json={"title": "Send 3BHK floor plan", "entity_type": "contact", "entity_id": c2_id},
        headers=_hdr(owner_token, org_id),
    )

    merged = client.post(
        "/api/v1/crm/contacts/merge",
        json={"source_contact_id": c2_id, "target_contact_id": c1_id},
        headers=_hdr(owner_token, org_id),
    )
    assert merged.status_code == 200

    # Survivor timeline retains transferred activity, task, and merge event
    timeline = client.get(
        f"/api/v1/crm/records/contact/{c1_id}/timeline",
        headers=_hdr(owner_token, org_id),
    )
    assert timeline.status_code == 200
    summaries = {item["summary"] for item in timeline.json()["items"]}
    assert "Requested brochure on WhatsApp" in summaries
    assert "Send 3BHK floor plan" in summaries
    assert any(s.startswith("Merged duplicate contact") for s in summaries)

    # Opportunity creation & stage transition
    deal = client.post(
        "/api/v1/crm/opportunities",
        json={
            "title": "Skyline 3BHK Unit 402",
            "account_id": acc_id,
            "contact_id": c1_id,
            "amount_minor": 1250000000,
            "currency_code": "INR",
        },
        headers=_hdr(owner_token, org_id),
    )
    assert deal.status_code == 201
    deal_id = deal.json()["id"]

    moved = client.post(
        f"/api/v1/crm/opportunities/{deal_id}/stage",
        json={"to_stage_id": qualified_stage_id, "expected_version": 1},
        headers=_hdr(owner_token, org_id),
    )
    assert moved.status_code == 200
    assert moved.json()["stage_id"] == qualified_stage_id
    assert moved.json()["version"] == 2

    deal_timeline = client.get(
        f"/api/v1/crm/records/deal/{deal_id}/timeline",
        headers=_hdr(owner_token, org_id),
    )
    assert any("Qualified" in i["summary"] for i in deal_timeline.json()["items"])


def test_crm_scope_and_cross_tenant_fk_isolation(client: TestClient) -> None:
    owner_a = issue_test_jwt(sub="sub-a-crm", email="ownera-crm@example.com")
    rep_a = issue_test_jwt(sub="sub-rep-a", email="repa@example.com")
    owner_b = issue_test_jwt(sub="sub-b-crm", email="ownerb-crm@example.com")

    org_a_id = client.post(
        "/api/v1/organizations",
        json={"name": "Org A CRM", "slug": "org-a-crm"},
        headers=_hdr(owner_a),
    ).json()["id"]
    org_b_id = client.post(
        "/api/v1/organizations",
        json={"name": "Org B CRM", "slug": "org-b-crm"},
        headers=_hdr(owner_b),
    ).json()["id"]

    roles_a = client.get("/api/v1/roles", headers=_hdr(owner_a, org_a_id)).json()
    emp_role = next(r for r in roles_a if r["slug"] == "employee")
    inv = client.post(
        "/api/v1/invitations",
        json={"email": "repa@example.com", "role_id": emp_role["id"]},
        headers=_hdr(owner_a, org_a_id),
    ).json()
    client.post(
        "/api/v1/invitations/accept",
        json={"token": inv["invite_token"]},
        headers=_hdr(rep_a),
    )

    # Owner A creates a private lead owned by Owner A
    owner_lead = client.post(
        "/api/v1/crm/leads",
        json={"title": "VIP Lead", "full_name": "Meera Kulkarni", "phone": "9811122233"},
        headers=_hdr(owner_a, org_a_id),
    )
    assert owner_lead.status_code == 201

    # Rep A (ASSIGNED scope) sees 0 leads (does not see Owner A's lead)
    rep_leads = client.get("/api/v1/crm/leads", headers=_hdr(rep_a, org_a_id)).json()
    assert rep_leads["total"] == 0

    # Rep A creates own lead -> sees 1 lead
    client.post(
        "/api/v1/crm/leads",
        json={"title": "Rep Lead", "full_name": "Rohan Patil", "phone": "9822233344"},
        headers=_hdr(rep_a, org_a_id),
    )
    assert client.get("/api/v1/crm/leads", headers=_hdr(rep_a, org_a_id)).json()["total"] == 1

    # Org B CANNOT link Org A's account/lead or read Org A's leads
    org_a_acc = client.post(
        "/api/v1/crm/accounts",
        json={"name": "Tenant A Private Account"},
        headers=_hdr(owner_a, org_a_id),
    ).json()["id"]
    cross_link = client.post(
        "/api/v1/crm/contacts",
        json={"full_name": "Cross Contact", "account_id": org_a_acc},
        headers=_hdr(owner_b, org_b_id),
    )
    assert cross_link.status_code == 404


def test_employee_csv_onboarding_preview_and_commit(client: TestClient) -> None:
    owner_token = issue_test_jwt(sub="sub-csv-owner", email="csvowner@example.com")
    org_id = client.post(
        "/api/v1/organizations",
        json={"name": "CSV Import Corp", "slug": "csv-import-corp"},
        headers=_hdr(owner_token),
    ).json()["id"]
    client.post(
        "/api/v1/teams",
        json={"name": "West Sales", "unit_type": "region"},
        headers=_hdr(owner_token, org_id),
    )

    csv_data = (
        "email,full_name,role_slug,team_name\n"
        "good1@example.com,Good One,employee,West Sales\n"
        "bad-email,Bad Email,employee,West Sales\n"
        "good1@example.com,Dup Email,employee,West Sales\n"
        "unknownrole@example.com,No Role,superhero,West Sales\n"
        "good2@example.com,Good Two,manager,\n"
    )

    preview = client.post(
        "/api/v1/onboarding/employees/import-preview",
        json={"csv_text": csv_data},
        headers=_hdr(owner_token, org_id),
    )
    assert preview.status_code == 200
    p_body = preview.json()
    assert p_body["total_rows"] == 5
    assert p_body["valid_count"] == 2
    assert p_body["error_count"] == 3

    committed = client.post(
        "/api/v1/onboarding/employees/import-commit",
        json={"csv_text": csv_data},
        headers=_hdr(owner_token, org_id),
    )
    assert committed.status_code == 201
    c_body = committed.json()
    assert c_body["created_count"] == 2
    assert c_body["skipped_count"] == 3

    # Excluded numbers API
    excl = client.post(
        "/api/v1/crm/excluded-numbers",
        json={"phone_number": "09988776655", "label": "CEO Personal"},
        headers=_hdr(owner_token, org_id),
    )
    assert excl.status_code == 201
    assert excl.json()["normalized_phone"] == "+919988776655"
