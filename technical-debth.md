# DialNest Technical Debt, Deferred Scope & Open Items

**Last Updated:** 2026-12-10  
**Scope:** Tracks all intentionally deferred features, external credential smoke tests, and minor engineering cleanup items left after P0 backend completion.

---

## 1. Intentionally Deferred Product Scope (Not Bugs)

| Item | SRS / ADR Ref | Current State | Unblock / Next Action |
|---|---|---|---|
| **Web Frontend (`apps/web`)** | `ADR-004`, `WEB-001..012` | Implemented (Phases A–G) | `typecheck`, `lint`, `vitest`, and `next build` passing; live Playwright E2E against `uvicorn` and high-res Dribbble visual diff remain for staging/browser QA. |
| **Android App (`apps/android`)** | `ADR-004`, `AND-001..012` | Deferred | Starts after Web frontend alignment and target Android device/OEM matrix confirmation. |
| **Live Cloud Telephony Connector** | `FR-CTI-001`, `FR-INT-001` | Blocked (Vendor TBD) | Generic signed HMAC webhook receiver (`POST /api/v1/integrations/telephony/{provider}/webhook`) and `integration_connections` enable/disable controls are built; specific vendor API connector (Exotel/Knowlarity/Ozonetel/Twilio) awaits vendor selection. |
| **Push Notification Delivery** | `PUSH_PROVIDER=disabled` | Stubbed behind interface | Email (Brevo + Console) and SSE real-time streams are implemented; mobile/web push awaits Firebase/FCM or equivalent ₹0 provider approval. |
| **CallOS P1/P2 Proposed Features** | `PROPOSED-CALL-007`, `PROPOSED-AI-008`, `PROPOSED-AN-004`, `PROPOSED-MOB-004`, `PROPOSED-INT-003` | Not Started | Pending explicit product-owner prioritization. |

---

## 2. Live Staging / External Provider Smoke Tests Pending Credentials

All external adapters have clean interfaces and automated CI tests with mocks/local equivalents, but live third-party API calls require real staging/production secrets:

1. **Google Gemini Live Audio/Transcript Smoke Test (`AI_PROVIDER=gemini`):** Verify live Gemini API key, model quota, and latency on synthetic non-PII audio clips.
2. **Supabase Auth Remote JWKS Verification (`AUTH_JWKS_URL`, `AUTH_ALLOW_LOCAL_HS256=false`):** Verify RS256/ES256 token verification against live Supabase Auth project in staging.
3. **S3 / Supabase Private Storage Signed URLs (`STORAGE_PROVIDER=s3|supabase`):** Verify pre-signed PUT/GET URL generation and cascading object deletion against a real private bucket.
4. **Brevo Transactional Email (`EMAIL_PROVIDER=brevo`):** Verify live delivery attempt logging and bounce handling with a Brevo sandbox/API key.
5. **Redis Multi-Worker Rate Limiter & Celery Beat Smoke Test:** Verify live Redis sliding-window counters, Celery `dispatch_outbox`, `reap_stale_jobs`, and `retention_sweep` in Docker Compose / staging.

---

## 3. Minor Engineering / Maintenance Debt

1. **Starlette `TestClient` Deprecation Warning:** Pytest emits `StarletteDeprecationWarning: Using httpx with starlette.testclient is deprecated; install httpx2 instead` from `fastapi/testclient.py`. Monitor FastAPI/Starlette minor releases and upgrade cleanly when `httpx2` support stabilizes.
2. **Local vs CI PostgreSQL Execution:** Local Windows `pytest` defaults to SQLite in-memory (fast, zero Docker dependency), while GitHub Actions CI executes `alembic upgrade head` and `test_postgres_migrations_and_rls.py` against `postgres:16-alpine`. Running `pytest` locally against Docker PostgreSQL (`infrastructure/docker/docker-compose.yml`) is optional if local Docker Desktop is started.
3. **Postman Temp Audio Upload Path:** `tests/postman/DialNest.postman_collection.json` stores the last generated temp WAV path from `scripts/run_postman_tests.py` for automated Newman runs; if importing manually into Postman Desktop, re-select any local `.wav` file on the `Upload Binary WAV Audio` request.
4. **Privacy Notice / Legal Copy (`FR-GOV-005`):** Retention rules, legal holds, and cascading deletion are enforced in backend, while final legal privacy notice copy requires qualified legal review before pilot launch.
