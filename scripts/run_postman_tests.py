"""Generate DialNest Postman collection + environment and run it via Newman against a live API server."""

from __future__ import annotations

import base64
import json
import os
import shutil
import socket
import struct
import subprocess
import sys
import tempfile
import time
import urllib.request
from datetime import UTC, datetime, timedelta
from pathlib import Path
from typing import Any

import jwt

ROOT = Path(__file__).resolve().parent.parent
POSTMAN_DIR = ROOT / "tests" / "postman"
TEST_JWT_SECRET = "dialnest-postman-test-hs256-secret-min-32-chars"
TEST_WEBHOOK_SECRET = "dialnest-postman-webhook-hmac-secret-min-32c"
TEST_ISSUER = "https://auth.test.dialnest.local/auth/v1"
TEST_AUDIENCE = "authenticated"


def _issue_jwt(*, sub: str, email: str, full_name: str) -> str:
    now = datetime.now(UTC)
    return jwt.encode(
        {
            "sub": sub,
            "email": email,
            "aud": TEST_AUDIENCE,
            "iss": TEST_ISSUER,
            "iat": int(now.timestamp()),
            "exp": int((now + timedelta(hours=2)).timestamp()),
            "user_metadata": {"full_name": full_name},
        },
        TEST_JWT_SECRET,
        algorithm="HS256",
    )


def _valid_wav_b64() -> str:
    payload = b"\x00\x01" * 64
    header = (
        b"RIFF"
        + struct.pack("<I", 36 + len(payload))
        + b"WAVEfmt "
        + struct.pack("<IHHIIHH", 16, 1, 1, 8000, 16000, 2, 16)
        + b"data"
        + struct.pack("<I", len(payload))
    )
    return base64.b64encode(header + payload).decode("ascii")


def _req(
    name: str,
    method: str,
    path: str,
    *,
    headers: list[dict[str, str]] | None = None,
    body_json: Any = None,
    tests: list[str] | None = None,
    prerequest: list[str] | None = None,
    full_url: str | None = None,
) -> dict[str, Any]:
    raw_url = full_url or f"{{{{base_url}}}}{{{{api_prefix}}}}{path}"
    req_obj: dict[str, Any] = {
        "method": method,
        "header": headers or [],
        "url": {"raw": raw_url, "host": [raw_url]},
    }
    if body_json is not None:
        req_obj["header"].append({"key": "Content-Type", "value": "application/json"})
        req_obj["body"] = {
            "mode": "raw",
            "raw": json.dumps(body_json, indent=2),
            "options": {"raw": {"language": "json"}},
        }
    events: list[dict[str, Any]] = []
    if prerequest:
        events.append(
            {"listen": "prerequest", "script": {"type": "text/javascript", "exec": prerequest}}
        )
    if tests:
        events.append({"listen": "test", "script": {"type": "text/javascript", "exec": tests}})
    return {"name": name, "request": req_obj, "event": events}


def _auth_headers(
    token_var: str = "owner_token", org_var: str | None = "org_a_id"
) -> list[dict[str, str]]:
    hdrs = [{"key": "Authorization", "value": f"Bearer {{{{{token_var}}}}}"}]
    if org_var is not None:
        hdrs.append({"key": "X-Organization-Id", "value": f"{{{{{org_var}}}}}"})
    return hdrs


def build_collection() -> dict[str, Any]:
    wav_b64 = _valid_wav_b64()
    return {
        "info": {
            "name": "DialNest Backend API Suite",
            "_postman_id": "d1a10000-0000-4000-8000-000000000001",
            "description": "End-to-end Postman test suite covering DialNest P0 backend APIs, RBAC, tenant isolation, CRM, recordings/AI, analytics, notifications, integrations, and governance.",
            "schema": "https://schema.getpostman.com/json/collection/v2.1.0/collection.json",
        },
        "item": [
            {
                "name": "01. Health & Identity",
                "item": [
                    _req(
                        "Health Live",
                        "GET",
                        "/health/live",
                        tests=[
                            "pm.test('status 200', () => pm.response.to.have.status(200));",
                            "pm.test('request_id header present', () => pm.response.to.have.header('X-Request-ID'));",
                            "pm.test('security headers present', () => { pm.response.to.have.header('X-Content-Type-Options'); pm.response.to.have.header('X-Frame-Options'); });",
                        ],
                    ),
                    _req(
                        "Health Ready",
                        "GET",
                        "/health/ready",
                        tests=[
                            "pm.test('status 200 or 503', () => pm.expect([200, 503]).to.include(pm.response.code));",
                            "pm.test('database ready', () => pm.expect(pm.response.json().dependencies.database).to.eql('ok'));",
                        ],
                    ),
                    _req(
                        "Unauthenticated Auth Me Returns 401 Envelope",
                        "GET",
                        "/auth/me",
                        tests=[
                            "pm.test('status 401', () => pm.response.to.have.status(401));",
                            "pm.test('error envelope', () => pm.expect(pm.response.json().error.code).to.eql('UNAUTHORIZED'));",
                        ],
                    ),
                    _req(
                        "Auth Me (Before Org)",
                        "GET",
                        "/auth/me",
                        headers=_auth_headers("owner_token", None),
                        tests=[
                            "pm.test('status 200', () => pm.response.to.have.status(200));",
                            "pm.test('active_context null', () => pm.expect(pm.response.json().active_context).to.eql(null));",
                        ],
                    ),
                    _req(
                        "Create Organization A",
                        "POST",
                        "/organizations",
                        headers=_auth_headers("owner_token", None),
                        body_json={"name": "Postman Org A", "slug": "postman-org-a-{{run_tag}}"},
                        tests=[
                            "pm.test('status 201', () => pm.response.to.have.status(201));",
                            "pm.environment.set('org_a_id', pm.response.json().id);",
                        ],
                    ),
                    _req(
                        "Auth Me (With Org A Context)",
                        "GET",
                        "/auth/me",
                        headers=_auth_headers("owner_token", "org_a_id"),
                        tests=[
                            "pm.test('status 200', () => pm.response.to.have.status(200));",
                            "pm.test('org scope', () => pm.expect(pm.response.json().active_context.effective_scope).to.eql('organization'));",
                        ],
                    ),
                    _req(
                        "List My Organizations",
                        "GET",
                        "/organizations/mine",
                        headers=_auth_headers("owner_token", None),
                        tests=["pm.test('status 200', () => pm.response.to.have.status(200));"],
                    ),
                    _req(
                        "Get Current Organization",
                        "GET",
                        "/organizations/current",
                        headers=_auth_headers(),
                        tests=["pm.test('status 200', () => pm.response.to.have.status(200));"],
                    ),
                    _req(
                        "Patch Current Organization",
                        "PATCH",
                        "/organizations/current",
                        headers=_auth_headers(),
                        body_json={"name": "Postman Org A Updated", "timezone": "Asia/Kolkata"},
                        tests=[
                            "pm.test('status 200', () => pm.response.to.have.status(200));",
                            "pm.test('name updated', () => pm.expect(pm.response.json().name).to.eql('Postman Org A Updated'));",
                        ],
                    ),
                ],
            },
            {
                "name": "02. Hierarchy, RBAC & Onboarding",
                "item": [
                    _req(
                        "Get Permission Catalogue",
                        "GET",
                        "/roles/permissions",
                        headers=_auth_headers(),
                        tests=[
                            "pm.test('status 200', () => pm.response.to.have.status(200));",
                            "pm.test('non-empty catalogue', () => pm.expect(pm.response.json().length).to.be.above(10));",
                        ],
                    ),
                    _req(
                        "List Roles",
                        "GET",
                        "/roles",
                        headers=_auth_headers(),
                        tests=[
                            "pm.test('status 200', () => pm.response.to.have.status(200));",
                            "const emp = pm.response.json().find(r => r.slug === 'employee');",
                            "pm.environment.set('employee_role_id', emp.id);",
                        ],
                    ),
                    _req(
                        "Create Custom Role",
                        "POST",
                        "/roles",
                        headers=_auth_headers(),
                        body_json={
                            "name": "QA Analyst",
                            "slug": "qa-analyst-{{run_tag}}",
                            "default_scope": "team",
                            "permissions": ["crm:read"],
                        },
                        tests=["pm.test('status 201', () => pm.response.to.have.status(201));"],
                    ),
                    _req(
                        "Create Team",
                        "POST",
                        "/teams",
                        headers=_auth_headers(),
                        body_json={"name": "Inside Sales {{run_tag}}", "unit_type": "team"},
                        tests=[
                            "pm.test('status 201', () => pm.response.to.have.status(201));",
                            "pm.environment.set('team_id', pm.response.json().id);",
                        ],
                    ),
                    _req(
                        "List Teams",
                        "GET",
                        "/teams",
                        headers=_auth_headers(),
                        tests=["pm.test('status 200', () => pm.response.to.have.status(200));"],
                    ),
                    _req(
                        "Patch Team",
                        "PATCH",
                        "/teams/{{team_id}}",
                        headers=_auth_headers(),
                        body_json={"name": "Inside Sales West {{run_tag}}"},
                        tests=["pm.test('status 200', () => pm.response.to.have.status(200));"],
                    ),
                    _req(
                        "Create Invitation",
                        "POST",
                        "/invitations",
                        headers=_auth_headers(),
                        body_json={
                            "email": "rep.postman@example.com",
                            "role_id": "{{employee_role_id}}",
                            "team_id": "{{team_id}}",
                        },
                        tests=[
                            "pm.test('status 201', () => pm.response.to.have.status(201));",
                            "pm.environment.set('invite_token', pm.response.json().invite_token);",
                        ],
                    ),
                    _req(
                        "List Invitations",
                        "GET",
                        "/invitations?status=pending",
                        headers=_auth_headers(),
                        tests=[
                            "pm.test('status 200', () => pm.response.to.have.status(200));",
                            "pm.test('pending invite listed', () => pm.expect(pm.response.json().total).to.be.above(0));",
                        ],
                    ),
                    _req(
                        "Accept Invitation As Rep",
                        "POST",
                        "/invitations/accept",
                        headers=_auth_headers("rep_token", None),
                        body_json={"token": "{{invite_token}}"},
                        tests=[
                            "pm.test('status 200', () => pm.response.to.have.status(200));",
                            "pm.environment.set('rep_membership_id', pm.response.json().id);",
                        ],
                    ),
                    _req(
                        "List Memberships",
                        "GET",
                        "/memberships",
                        headers=_auth_headers(),
                        tests=["pm.test('status 200', () => pm.response.to.have.status(200));"],
                    ),
                    _req(
                        "Employee CSV Preview",
                        "POST",
                        "/onboarding/employees/import-preview",
                        headers=_auth_headers(),
                        body_json={
                            "csv_text": "email,full_name,role_slug,team_name\ncsvrep@example.com,CSV Rep,employee,"
                        },
                        tests=[
                            "pm.test('status 200', () => pm.response.to.have.status(200));",
                            "pm.test('1 valid row', () => pm.expect(pm.response.json().valid_count).to.eql(1));",
                        ],
                    ),
                    _req(
                        "Employee CSV Commit",
                        "POST",
                        "/onboarding/employees/import-commit",
                        headers=_auth_headers(),
                        body_json={
                            "csv_text": "email,full_name,role_slug,team_name\ncsvrep@example.com,CSV Rep,employee,"
                        },
                        tests=["pm.test('status 201', () => pm.response.to.have.status(201));"],
                    ),
                ],
            },
            {
                "name": "03. Universal CRM Lifecycle",
                "item": [
                    _req(
                        "Get Pipelines",
                        "GET",
                        "/crm/pipelines",
                        headers=_auth_headers(),
                        tests=[
                            "pm.test('status 200', () => pm.response.to.have.status(200));",
                            "const stages = pm.response.json()[0].stages;",
                            "pm.environment.set('stage_1_id', stages[0].id);",
                            "pm.environment.set('stage_2_id', stages[1].id);",
                        ],
                    ),
                    _req(
                        "Create Custom Pipeline",
                        "POST",
                        "/crm/pipelines",
                        headers=_auth_headers(),
                        body_json={
                            "name": "Postman Custom {{run_tag}}",
                            "entity_type": "deal",
                            "is_default": False,
                        },
                        tests=[
                            "pm.test('status 201', () => pm.response.to.have.status(201));",
                            "pm.environment.set('custom_pipeline_id', pm.response.json().id);",
                        ],
                    ),
                    _req(
                        "Add Custom Pipeline Stage",
                        "POST",
                        "/crm/pipelines/{{custom_pipeline_id}}/stages",
                        headers=_auth_headers(),
                        body_json={"name": "Demo Scheduled", "position": 1},
                        tests=["pm.test('status 201', () => pm.response.to.have.status(201));"],
                    ),
                    _req(
                        "Get Call Dispositions",
                        "GET",
                        "/crm/dispositions",
                        headers=_auth_headers(),
                        tests=["pm.test('status 200', () => pm.response.to.have.status(200));"],
                    ),
                    _req(
                        "Create Account",
                        "POST",
                        "/crm/accounts",
                        headers=_auth_headers(),
                        body_json={"name": "Postman Tech Pvt Ltd", "industry": "SaaS"},
                        tests=[
                            "pm.test('status 201', () => pm.response.to.have.status(201));",
                            "pm.environment.set('account_id', pm.response.json().id);",
                        ],
                    ),
                    _req(
                        "Get Account Detail",
                        "GET",
                        "/crm/accounts/{{account_id}}",
                        headers=_auth_headers(),
                        tests=["pm.test('status 200', () => pm.response.to.have.status(200));"],
                    ),
                    _req(
                        "Patch Account",
                        "PATCH",
                        "/crm/accounts/{{account_id}}",
                        headers=_auth_headers(),
                        body_json={
                            "expected_version": 1,
                            "website": "https://postmantech.example.com",
                        },
                        tests=[
                            "pm.test('status 200', () => pm.response.to.have.status(200));",
                            "pm.test('version bumped', () => pm.expect(pm.response.json().version).to.eql(2));",
                        ],
                    ),
                    _req(
                        "Patch Account Stale Version Returns 409",
                        "PATCH",
                        "/crm/accounts/{{account_id}}",
                        headers=_auth_headers(),
                        body_json={"expected_version": 1, "name": "Stale"},
                        tests=["pm.test('status 409', () => pm.response.to.have.status(409));"],
                    ),
                    _req(
                        "Create Contact",
                        "POST",
                        "/crm/contacts",
                        headers=_auth_headers(),
                        body_json={
                            "full_name": "Priya Nair",
                            "phone": "9810011223",
                            "email": "priya@example.com",
                            "account_id": "{{account_id}}",
                        },
                        tests=[
                            "pm.test('status 201', () => pm.response.to.have.status(201));",
                            "pm.test('India E164 norm', () => pm.expect(pm.response.json().normalized_phone).to.eql('+919810011223'));",
                            "pm.environment.set('contact_id', pm.response.json().id);",
                        ],
                    ),
                    _req(
                        "Duplicate Contact Rejected With 409",
                        "POST",
                        "/crm/contacts",
                        headers=_auth_headers(),
                        body_json={"full_name": "Priya Dup", "phone": "+91 98100 11223"},
                        tests=[
                            "pm.test('status 409', () => pm.response.to.have.status(409));",
                            "pm.test('DUPLICATE_DETECTED', () => pm.expect(pm.response.json().error.code).to.eql('DUPLICATE_DETECTED'));",
                        ],
                    ),
                    _req(
                        "Get Contact Detail",
                        "GET",
                        "/crm/contacts/{{contact_id}}",
                        headers=_auth_headers(),
                        tests=["pm.test('status 200', () => pm.response.to.have.status(200));"],
                    ),
                    _req(
                        "Patch Contact",
                        "PATCH",
                        "/crm/contacts/{{contact_id}}",
                        headers=_auth_headers(),
                        body_json={"expected_version": 1, "full_name": "Priya Nair Sharma"},
                        tests=["pm.test('status 200', () => pm.response.to.have.status(200));"],
                    ),
                    _req(
                        "Create Lead",
                        "POST",
                        "/crm/leads",
                        headers=_auth_headers(),
                        body_json={
                            "title": "Inbound Demo Lead",
                            "full_name": "Rohan Verma",
                            "phone": "9833011224",
                        },
                        tests=[
                            "pm.test('status 201', () => pm.response.to.have.status(201));",
                            "pm.environment.set('lead_id', pm.response.json().id);",
                        ],
                    ),
                    _req(
                        "Patch Lead",
                        "PATCH",
                        "/crm/leads/{{lead_id}}",
                        headers=_auth_headers(),
                        body_json={"expected_version": 1, "disposition": "Hot"},
                        tests=["pm.test('status 200', () => pm.response.to.have.status(200));"],
                    ),
                    _req(
                        "Convert Lead To Contact & Opportunity",
                        "POST",
                        "/crm/leads/{{lead_id}}/convert",
                        headers=_auth_headers(),
                        body_json={"create_deal": True, "amount_minor": 150000},
                        tests=[
                            "pm.test('status 200', () => pm.response.to.have.status(200));",
                            "pm.environment.set('deal_id', pm.response.json().opportunity.id);",
                            "pm.environment.set('converted_contact_id', pm.response.json().contact.id);",
                        ],
                    ),
                    _req(
                        "Transition Opportunity Stage",
                        "POST",
                        "/crm/opportunities/{{deal_id}}/stage",
                        headers=_auth_headers(),
                        body_json={"to_stage_id": "{{stage_2_id}}", "expected_version": 1},
                        tests=["pm.test('status 200', () => pm.response.to.have.status(200));"],
                    ),
                    _req(
                        "Create Activity & Task",
                        "POST",
                        "/crm/tasks",
                        headers=_auth_headers(),
                        body_json={
                            "title": "Send proposal",
                            "assigned_to_membership_id": "{{rep_membership_id}}",
                            "entity_type": "contact",
                            "entity_id": "{{converted_contact_id}}",
                        },
                        tests=[
                            "pm.test('status 201', () => pm.response.to.have.status(201));",
                            "pm.environment.set('task_id', pm.response.json().id);",
                        ],
                    ),
                    _req(
                        "Complete Task",
                        "PATCH",
                        "/crm/tasks/{{task_id}}",
                        headers=_auth_headers("rep_token"),
                        body_json={"expected_version": 1, "status": "completed"},
                        tests=["pm.test('status 200', () => pm.response.to.have.status(200));"],
                    ),
                    _req(
                        "Export CRM CSV (Owner Allowed)",
                        "GET",
                        "/crm/export?entity_type=contacts",
                        headers=_auth_headers(),
                        tests=["pm.test('status 200', () => pm.response.to.have.status(200));"],
                    ),
                    _req(
                        "Export CRM CSV (Rep Denied 403)",
                        "GET",
                        "/crm/export?entity_type=contacts",
                        headers=_auth_headers("rep_token"),
                        tests=["pm.test('status 403', () => pm.response.to.have.status(403));"],
                    ),
                ],
            },
            {
                "name": "04. Calls, Recordings, AI & Integrations",
                "item": [
                    _req(
                        "Log Call Record",
                        "POST",
                        "/calls",
                        headers=_auth_headers(),
                        body_json={
                            "direction": "outgoing",
                            "phone_number": "9833011224",
                            "duration_seconds": 48,
                            "contact_id": "{{converted_contact_id}}",
                            "unavailable_fields": ["carrier_name"],
                        },
                        tests=[
                            "pm.test('status 201', () => pm.response.to.have.status(201));",
                            "pm.environment.set('call_id', pm.response.json().id);",
                        ],
                    ),
                    _req(
                        "List Calls",
                        "GET",
                        "/calls?contact_id={{converted_contact_id}}",
                        headers=_auth_headers(),
                        tests=[
                            "pm.test('status 200', () => pm.response.to.have.status(200));",
                            "pm.test('call listed', () => pm.expect(pm.response.json().total).to.eql(1));",
                        ],
                    ),
                    _req(
                        "Get Call With Enriched Contact Timeline",
                        "GET",
                        "/calls/{{call_id}}?include_timeline=true",
                        headers=_auth_headers(),
                        tests=[
                            "pm.test('status 200', () => pm.response.to.have.status(200));",
                            "pm.test('timeline included', () => pm.expect(pm.response.json().contact_timeline.length).to.be.above(1));",
                        ],
                    ),
                    _req(
                        "Init Recording Upload Session",
                        "POST",
                        "/recordings/upload-sessions",
                        headers=[
                            *_auth_headers(),
                            {"key": "Idempotency-Key", "value": "postman-upload-{{run_tag}}"},
                        ],
                        body_json={
                            "filename": "demo.wav",
                            "mime_type": "audio/wav",
                            "declared_bytes": 172,
                            "call_id": "{{call_id}}",
                        },
                        tests=[
                            "pm.test('status 201', () => pm.response.to.have.status(201));",
                            "pm.environment.set('recording_id', pm.response.json().recording_id);",
                            "pm.environment.set('upload_url', pm.response.json().upload_url);",
                        ],
                    ),
                    {
                        "name": "Upload Binary WAV Audio",
                        "event": [
                            {
                                "listen": "prerequest",
                                "script": {
                                    "type": "text/javascript",
                                    "exec": [f"pm.environment.set('wav_b64', '{wav_b64}');"],
                                },
                            },
                            {
                                "listen": "test",
                                "script": {
                                    "type": "text/javascript",
                                    "exec": [
                                        "pm.test('status 200', () => pm.response.to.have.status(200));"
                                    ],
                                },
                            },
                        ],
                        "request": {
                            "method": "PUT",
                            "header": [{"key": "Content-Type", "value": "audio/wav"}],
                            "body": {"mode": "raw", "raw": ""},
                            "url": {"raw": "{{upload_url}}", "host": ["{{upload_url}}"]},
                        },
                    },
                ],
            },
        ],
    }


def _patch_wav_upload_for_newman(collection: dict[str, Any], wav_path: Path) -> None:
    """Point the WAV PUT request in Newman to an actual binary WAV file on disk."""
    for folder in collection["item"]:
        if folder["name"].startswith("04."):
            for item in folder["item"]:
                if item["name"] == "Upload Binary WAV Audio":
                    item["request"]["body"] = {"mode": "file", "file": {"src": str(wav_path)}}


def _append_remaining_folders(collection: dict[str, Any]) -> None:
    # Add post-upload recording, AI, integrations, analytics, notifications, governance, and tenant isolation folders
    folder4 = collection["item"][3]["item"]
    folder4.extend(
        [
            _req(
                "Finalize Recording Upload",
                "POST",
                "/recordings/{{recording_id}}/finalize",
                headers=_auth_headers(),
                body_json={"duration_seconds": 48},
                tests=[
                    "pm.test('status 200', () => pm.response.to.have.status(200));",
                    "pm.test('queued', () => pm.expect(pm.response.json().processing_state).to.eql('queued'));",
                ],
            ),
            _req(
                "Get Playback Signed URL",
                "GET",
                "/recordings/{{recording_id}}/playback-url",
                headers=_auth_headers(),
                tests=[
                    "pm.test('status 200', () => pm.response.to.have.status(200));",
                    "pm.environment.set('playback_url', pm.response.json().playback_url);",
                ],
            ),
            _req(
                "Stream Playback From Signed URL",
                "GET",
                "",
                full_url="{{playback_url}}",
                tests=["pm.test('status 200', () => pm.response.to.have.status(200));"],
            ),
            _req(
                "Upsert Telephony Integration",
                "PUT",
                "/integrations/telephony/exotel",
                headers=_auth_headers(),
                body_json={
                    "display_name": "Exotel India",
                    "is_enabled": True,
                    "webhook_key_id": "pm-k1",
                },
                tests=["pm.test('status 200', () => pm.response.to.have.status(200));"],
            ),
            _req(
                "Signed Telephony Webhook (HMAC + Timestamp)",
                "POST",
                "/integrations/telephony/exotel/webhook",
                headers=[
                    {"key": "X-Organization-Id", "value": "{{org_a_id}}"},
                    {"key": "X-DialNest-Timestamp", "value": "{{wh_ts}}"},
                    {"key": "X-DialNest-Signature", "value": "{{wh_sig}}"},
                ],
                body_json={
                    "external_event_id": "pm-evt-{{run_tag}}",
                    "event_type": "call.completed",
                    "payload": {"sid": "pm1"},
                },
                prerequest=[
                    "const ts = Math.floor(Date.now() / 1000).toString();",
                    "pm.environment.set('wh_ts', ts);",
                    "const raw = pm.variables.replaceIn(pm.request.body.raw);",
                    "const sig = CryptoJS.HmacSHA256(ts + '.' + raw, pm.environment.get('webhook_secret')).toString(CryptoJS.enc.Hex);",
                    "pm.environment.set('wh_sig', 'sha256=' + sig);",
                ],
                tests=[
                    "pm.test('status 200', () => pm.response.to.have.status(200));",
                    "pm.test('not duplicate', () => pm.expect(pm.response.json().duplicate).to.eql(false));",
                ],
            ),
        ]
    )

    collection["item"].append(
        {
            "name": "05. Analytics, Notifications, Ops & Governance",
            "item": [
                _req(
                    "Analytics Summary",
                    "GET",
                    "/analytics/summary",
                    headers=_auth_headers(),
                    tests=["pm.test('status 200', () => pm.response.to.have.status(200));"],
                ),
                _req(
                    "Analytics Export CSV",
                    "GET",
                    "/analytics/export",
                    headers=_auth_headers(),
                    tests=["pm.test('status 200', () => pm.response.to.have.status(200));"],
                ),
                _req(
                    "Rep Notifications Inbox",
                    "GET",
                    "/notifications",
                    headers=_auth_headers("rep_token"),
                    tests=[
                        "pm.test('status 200', () => pm.response.to.have.status(200));",
                        "pm.test('task notification delivered', () => pm.expect(pm.response.json().items.length).to.be.above(0));",
                    ],
                ),
                _req(
                    "Operations Usage Metering",
                    "GET",
                    "/operations/usage",
                    headers=_auth_headers(),
                    tests=["pm.test('status 200', () => pm.response.to.have.status(200));"],
                ),
                _req(
                    "Audit Events Trail",
                    "GET",
                    "/audit-events",
                    headers=_auth_headers(),
                    tests=[
                        "pm.test('status 200', () => pm.response.to.have.status(200));",
                        "pm.test('audit rows recorded', () => pm.expect(pm.response.json().total).to.be.above(3));",
                    ],
                ),
                _req(
                    "Set Recording Legal Hold",
                    "POST",
                    "/governance/recordings/{{recording_id}}/legal-hold",
                    headers=_auth_headers(),
                    body_json={"hold": True},
                    tests=["pm.test('status 200', () => pm.response.to.have.status(200));"],
                ),
                _req(
                    "Delete Recording Blocked By Legal Hold",
                    "POST",
                    "/governance/recordings/{{recording_id}}/delete",
                    headers=_auth_headers(),
                    tests=[
                        "pm.test('status 200', () => pm.response.to.have.status(200));",
                        "pm.test('blocked_legal_hold', () => pm.expect(pm.response.json().status).to.eql('blocked_legal_hold'));",
                    ],
                ),
                _req(
                    "Release Legal Hold & Cascade Delete",
                    "POST",
                    "/governance/recordings/{{recording_id}}/legal-hold",
                    headers=_auth_headers(),
                    body_json={"hold": False},
                    tests=["pm.test('status 200', () => pm.response.to.have.status(200));"],
                ),
                _req(
                    "Confirm Cascading Delete Completes",
                    "POST",
                    "/governance/recordings/{{recording_id}}/delete",
                    headers=_auth_headers(),
                    tests=[
                        "pm.test('status 200', () => pm.response.to.have.status(200));",
                        "pm.test('completed', () => pm.expect(pm.response.json().status).to.eql('completed'));",
                    ],
                ),
            ],
        }
    )

    collection["item"].append(
        {
            "name": "06. Cross-Tenant Isolation Negative Checks",
            "item": [
                _req(
                    "Create Organization B",
                    "POST",
                    "/organizations",
                    headers=_auth_headers("tenant_b_token", None),
                    body_json={"name": "Postman Org B", "slug": "postman-org-b-{{run_tag}}"},
                    tests=[
                        "pm.test('status 201', () => pm.response.to.have.status(201));",
                        "pm.environment.set('org_b_id', pm.response.json().id);",
                    ],
                ),
                _req(
                    "Tenant B Cannot Read Tenant A Contact",
                    "GET",
                    "/crm/contacts/{{contact_id}}",
                    headers=_auth_headers("tenant_b_token", "org_b_id"),
                    tests=["pm.test('status 404', () => pm.response.to.have.status(404));"],
                ),
                _req(
                    "Tenant B Cannot Access Tenant A Org Header",
                    "GET",
                    "/audit-events",
                    headers=_auth_headers("tenant_b_token", "org_a_id"),
                    tests=["pm.test('status 403', () => pm.response.to.have.status(403));"],
                ),
            ],
        }
    )


def build_environment(base_url: str) -> dict[str, Any]:
    run_tag = str(int(time.time()))
    values = [
        ("base_url", base_url),
        ("api_prefix", "/api/v1"),
        ("run_tag", run_tag),
        ("webhook_secret", TEST_WEBHOOK_SECRET),
        (
            "owner_token",
            _issue_jwt(
                sub="pm-owner", email="owner.postman@example.com", full_name="Postman Owner"
            ),
        ),
        (
            "rep_token",
            _issue_jwt(sub="pm-rep", email="rep.postman@example.com", full_name="Postman Rep"),
        ),
        (
            "tenant_b_token",
            _issue_jwt(
                sub="pm-tenant-b", email="tenantb.postman@example.com", full_name="Tenant B"
            ),
        ),
    ]
    return {
        "name": "DialNest Local Test Environment",
        "values": [{"key": k, "value": v, "enabled": True} for k, v in values],
    }


def _find_free_port() -> int:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.bind(("127.0.0.1", 0))
        return int(s.getsockname()[1])


def main() -> int:
    POSTMAN_DIR.mkdir(parents=True, exist_ok=True)
    tmp_dir = Path(tempfile.mkdtemp(prefix="dialnest_postman_"))
    wav_path = tmp_dir / "sample.wav"
    wav_path.write_bytes(base64.b64decode(_valid_wav_b64()))

    port = _find_free_port()
    base_url = f"http://127.0.0.1:{port}"

    collection = build_collection()
    _append_remaining_folders(collection)
    _patch_wav_upload_for_newman(collection, wav_path)
    env_doc = build_environment(base_url)

    col_path = POSTMAN_DIR / "DialNest.postman_collection.json"
    env_path = POSTMAN_DIR / "DialNest.postman_environment.json"
    col_path.write_text(json.dumps(collection, indent=2) + "\n", encoding="utf-8")
    env_path.write_text(json.dumps(env_doc, indent=2) + "\n", encoding="utf-8")

    db_path = tmp_dir / "dialnest_postman.db"
    storage_dir = tmp_dir / "storage"
    storage_dir.mkdir(exist_ok=True)

    server_env = os.environ.copy()
    server_env.update(
        {
            "APP_ENV": "test",
            "DATABASE_URL": f"sqlite+pysqlite:///{db_path.as_posix()}",
            "API_BASE_URL": base_url,
            "STORAGE_PROVIDER": "local",
            "STORAGE_LOCAL_DIR": str(storage_dir),
            "AUTH_ISSUER_URL": TEST_ISSUER,
            "AUTH_JWT_AUDIENCE": TEST_AUDIENCE,
            "AUTH_JWT_SECRET": TEST_JWT_SECRET,
            "AUTH_ALLOW_LOCAL_HS256": "true",
            "TELEPHONY_WEBHOOK_SECRET": TEST_WEBHOOK_SECRET,
            "RATE_LIMIT_DEFAULT_PER_MINUTE": "500",
            "RATE_LIMIT_SENSITIVE_PER_MINUTE": "500",
        }
    )

    # Initialize SQLite schema for live server
    init_code = (
        "from dialnest_api.infrastructure import models, models_crm, models_governance, models_ops, models_recordings; "
        "from dialnest_api.infrastructure.db import Base, create_db_engine; "
        "from dialnest_api.core.config import get_settings; "
        "eng = create_db_engine(get_settings()); Base.metadata.create_all(bind=eng); eng.dispose()"
    )
    subprocess.run([sys.executable, "-c", init_code], env=server_env, check=True)

    uvicorn_proc = subprocess.Popen(
        [
            sys.executable,
            "-m",
            "uvicorn",
            "dialnest_api.main:app",
            "--app-dir",
            str(ROOT / "services" / "api" / "src"),
            "--host",
            "127.0.0.1",
            "--port",
            str(port),
            "--log-level",
            "warning",
        ],
        env=server_env,
    )
    try:
        for _ in range(40):
            try:
                with urllib.request.urlopen(f"{base_url}/api/v1/health/live", timeout=1) as resp:
                    if resp.status == 200:
                        break
            except Exception:
                time.sleep(0.25)
        else:
            raise RuntimeError("DialNest API server did not become healthy in time.")

        npx_exe = shutil.which("npx") or "npx"
        newman_cmd = [
            npx_exe,
            "--yes",
            "newman",
            "run",
            str(col_path),
            "-e",
            str(env_path),
            "--reporters",
            "cli",
        ]
        res = subprocess.run(newman_cmd, check=False)
        return int(res.returncode)
    finally:
        uvicorn_proc.terminate()
        try:
            uvicorn_proc.wait(timeout=5)
        except subprocess.TimeoutExpired:
            uvicorn_proc.kill()
        shutil.rmtree(tmp_dir, ignore_errors=True)


if __name__ == "__main__":
    raise SystemExit(main())
