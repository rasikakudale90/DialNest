# DialNest Technical Debt, Deferred Scope & Open Items

**Last Updated:** 2026-12-23  
**Scope:** Tracks all intentionally deferred features, external credential smoke tests, and minor engineering cleanup items left after P0 backend completion.

---

## 1. Intentionally Deferred Product Scope (Not Bugs)

| Item | SRS / ADR Ref | Current State | Unblock / Next Action |
|---|---|---|---|
| **Web Frontend (`apps/web`)** | `ADR-004`, `WEB-001..012` | Implemented (Phases A–G) | `typecheck`, `lint`, `vitest`, and `next build` passing; live Playwright E2E against `uvicorn` and high-res Dribbble visual diff remain for staging/browser QA. |
| **Android App (`apps/android`)** | `ADR-004`, `AND-001..012` | Phases A–F Complete + Fonts Bundled + Local-Dev Email Sign-In (`6855d79`) + Edit/Delete Lead + Concept A ("DN") Adaptive Icon (`:app:assembleDebug`, `:app:lintDebug`, `:feature:crm:testDebugUnitTest` passing; `Pixel_6` emulator E2E & `CPH2643` USB sign-in verified) | Remaining: install updated Wi-Fi LAN APK (`http://10.82.84.95:8001`, or current LAN IP) on `CPH2643`, verify Edit/Delete Lead + SAF audio import/upload + Media3 playback E2E, commit/push pending changes, and configure release signing/hosted URLs (`assembleRelease`). |
| **Live Cloud Telephony Connector** | `FR-CTI-001`, `FR-INT-001` | Blocked (Vendor TBD) | Generic signed HMAC webhook receiver (`POST /api/v1/integrations/telephony/{provider}/webhook`) and `integration_connections` enable/disable controls are built; specific vendor API connector (Exotel/Knowlarity/Ozonetel/Twilio) awaits vendor selection. |
| **Push Notification Delivery** | `PUSH_PROVIDER=disabled` | Stubbed behind interface | Email (Brevo + Console) and SSE real-time streams are implemented; mobile/web push awaits Firebase/FCM or equivalent ₹0 provider approval. |
| **CallOS P1/P2 Proposed Features** | `PROPOSED-CALL-007`, `PROPOSED-AI-008`, `PROPOSED-AN-004`, `PROPOSED-MOB-004`, `PROPOSED-INT-003` | Not Started | Pending explicit product-owner prioritization. |

---

## 2. Live Staging / External Provider Smoke Tests Pending Credentials

All external adapters have clean interfaces and automated CI tests with mocks/local equivalents, but live third-party API calls require real staging/production secrets:

1. **Google Gemini Live Audio/Transcript Smoke Test (`AI_PROVIDER=gemini`):** Verified live on `gemini-3.1-flash-lite` with Marathi + English `.mp4` audio (~20s processing, transcript, insights, and approvals). *(Note: `gemini-2.5-flash` was deprecated Dec 1, 2026.)*
2. **Supabase Auth Remote JWKS Verification (`AUTH_JWKS_URL`, `AUTH_ALLOW_LOCAL_HS256=false`):** Verify RS256/ES256 token verification against live Supabase Auth project in staging.
3. **S3 / Supabase Private Storage Signed URLs (`STORAGE_PROVIDER=s3|supabase`):** Verify pre-signed PUT/GET URL generation and cascading object deletion against a real private bucket.
4. **Brevo Transactional Email (`EMAIL_PROVIDER=brevo`):** Verify live delivery attempt logging and bounce handling with a Brevo sandbox/API key.
5. **Redis Multi-Worker Rate Limiter & Celery Beat Smoke Test:** Local Docker Redis + Celery worker/beat (`--pool=solo` on Windows) verified for `dispatch_outbox` and `reap_stale_jobs`. *(Note: `celery 5.7.0` requires `redis>=6.1.0`—`8.2.0` is installed in `.venv`—while `pyproject.toml` lists `redis<6.0.0,>=5.2.0`; align `pyproject.toml` when convenient. Also Windows hosts a local `postgresql-x64-16` service on port `5432`, shadowing Docker `postgres` on `127.0.0.1:5432`.)*

---

## 3. Minor Engineering / Maintenance Debt

1. **Starlette `TestClient` Deprecation Warning:** Pytest emits `StarletteDeprecationWarning: Using httpx with starlette.testclient is deprecated; install httpx2 instead` from `fastapi/testclient.py`. Monitor FastAPI/Starlette minor releases and upgrade cleanly when `httpx2` support stabilizes.
2. **Local vs CI PostgreSQL Execution:** Local Windows `pytest` defaults to SQLite in-memory (fast, zero Docker dependency), while GitHub Actions CI executes `alembic upgrade head` and `test_postgres_migrations_and_rls.py` against `postgres:16-alpine`. Running `pytest` locally against Docker PostgreSQL (`infrastructure/docker/docker-compose.yml`) is optional if local Docker Desktop is started.
3. **Postman Temp Audio Upload Path:** `tests/postman/DialNest.postman_collection.json` stores the last generated temp WAV path from `scripts/run_postman_tests.py` for automated Newman runs; if importing manually into Postman Desktop, re-select any local `.wav` file on the `Upload Binary WAV Audio` request.
4. **Privacy Notice / Legal Copy (`FR-GOV-005`):** Retention rules, legal holds, and cascading deletion are enforced in backend, while final legal privacy notice copy requires qualified legal review before pilot launch.
5. **Vercel Project Creation & Hosted API Dependency:** Vercel MCP `create_git_project` returned `403 forbidden` (`rasikakudale90`), so initial project import must be done via `https://vercel.com/new` (`Root Directory: apps/web`) or `npx vercel login`. For full sign-in, CRM, and uploads on Vercel preview URLs, `NEXT_PUBLIC_API_BASE_URL` must target a publicly reachable `services/api` deployment rather than `localhost:8000`.
6. **Local Dev Artifacts:** `local_dialnest.db`, `sample_test_call.wav`, `.env`, and `apps/web/.env.local` (with `LOCAL_DEV_AUTH=true`) exist locally for testing without Docker Desktop; keep local `.env*`, `.db`, and test `.wav` files untracked.
7. **Android Live Device SAF/Media3 QA, Debug APK Size & `C:\` Disk Space:** `Plus Jakarta Sans` & `JetBrains Mono` `.ttf` fonts are bundled in `apps/android/core/designsystem/src/main/res/font/`. Debug APK is ~23.76 MB (`20.89 MB` `classes*.dex` from unminified `material-icons-extended` + Compose; release has `isMinifyEnabled = true`, and `isShrinkResources = true` can be added). Physical-device SAF audio import + Media3 playback E2E (`connectedDebugAndroidTest`) and release keystore/hosted URL config (`assembleRelease`) remain. Also keep `GRADLE_USER_HOME=E:\.gradle` and `TEMP`/`TMP=E:\.temp` for Android builds due to low `C:\` space (~2 GB free).
