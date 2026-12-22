# DialNest Repository Memory (Session Handoff)

**Last Synced Commit:** `6855d79` (`main` at `https://github.com/rasikakudale90/DialNest.git`)  
**Last Updated:** 2026-12-22  
**Owner Addressing Rule (`AGENTS_DialNest.md §8`):** Always address the user as **`Rasika Babe`** in every reply.

---

## 1. Current Project State
- **Backend (`services/api`, `services/worker`, `database/`):** Complete, built, and verified for all P0 SRS requirements.
- **Web Frontend (`apps/web`):** Phases A–G implemented and pushed (`f41db32`) in Next.js 15 App Router + TypeScript + Tailwind CSS v4. `docs/DESIGN_TOKEN.md` is synced to every implemented colour, gradient, font (`Plus Jakarta Sans` + `JetBrains Mono`), spacing, radius, shadow, and motion token in `apps/web/src/styles/tokens.css` & `globals.css`.
- **Android (`apps/android`):** Implementation plan ([ANDROID_IMPLEMENTATION_PLAN.md](file:///e:/DialNest/docs/implementation/ANDROID_IMPLEMENTATION_PLAN.md)) and verification matrix ([ANDROID_VERIFICATION_MATRIX.md](file:///e:/DialNest/docs/implementation/ANDROID_VERIFICATION_MATRIX.md)) complete. **Phases A–F** implemented and verified (`:app:assembleDebug`, `:app:lintDebug`, `testDebugUnitTest` across all 12 modules).
- **Competitor Reference:** Read-only CallOS web crawl artifacts live under `docs/competitor-research/callos/`, and CallOS Android reference screenshots live under `docs/images/*.jpeg`. Provisional docs in `docs/design/` are marked **ON HOLD** until owner designs arrive.

---

## 2. Key Architecture & Invariants
- **Tenancy & RLS:** Every tenant-owned table has non-null `organization_id` and PostgreSQL Row-Level Security bound to `NULLIF(current_setting('app.current_organization_id', true), '')::uuid` (hardened in migration `20261209_0008`). Never trust raw client org claims without server-side membership/support-grant verification.
- **AI Governance:** `ProcessingJob` acts as transactional outbox (`queued` -> Celery worker / `dialnest.ai.dispatch_outbox`). Human transcript/insight corrections (`ReviewDecision`) MUST NEVER be overwritten on AI reruns or manual retries (`POST /api/v1/recordings/{id}/retry`).
- **Security & Rate Limiting:** Sliding-window rate limiter (`infrastructure/rate_limiter.py`), HMAC-SHA256 + `±300s` replay guard on webhooks (`integrations_service.py`), formula-safe CSV export (`core/csv_utils.py`), redacting structured JSON logging, and standardized `ErrorEnvelope`.
- **Local Dev & Gemini Audio Notes (Verified 2026-12-13):**
  - Windows hosts a pre-existing `postgresql-x64-16` service on `127.0.0.1:5432` (so Docker `postgres` on `5432` is shadowed unless mapped to another port); local live testing works cleanly using `DATABASE_URL=sqlite+pysqlite:///e:/DialNest/local_dialnest.db` + Docker `redis:7-alpine` (`127.0.0.1:6379`).
  - Celery `5.7.0` (`kombu`) on Windows requires `--pool=solo`, running `celery beat` as a separate process (no `-B`), and `redis>=6.1.0` installed in `.venv` (`8.2.0` installed).
  - `gemini-2.5-flash` was deprecated Dec 1, 2026 (`404`); live Marathi + English `.mp4` audio transcription was verified end-to-end with `AI_PROVIDER=gemini`, `AI_MODEL=gemini-3.1-flash-lite`, and `AI_REQUEST_TIMEOUT_SECONDS=120` (~20s completion).
  - Uncommitted local fixes from live QA: *(Committed & pushed in `fbf087b`)* `apps/web/src/app/(org)/calls/page.tsx`, `apps/web/src/app/(org)/settings/team/page.tsx`, `services/api/src/dialnest_api/infrastructure/ai_provider.py`, `services/api/src/dialnest_api/core/config.py`, and `.env.example`.
  - **Android Local-Dev Email Sign-In & Physical Device Notes (`6855d79`, Verified 2026-12-14):**
    - Added `local`-only `POST /api/v1/auth/dev-token` (`transport/v1/auth.py`, returns `404` when `APP_ENV != "local"` or `AUTH_ALLOW_LOCAL_HS256=False`, verified in `services/api/tests/test_dev_token.py`).
    - Android debug builds without Supabase configured (`!isSupabaseConfigured && isDebugBuild`) now show **Work Email Sign-In** upfront (`SignInScreen.kt`, `AuthViewModel.kt`, `DialNestApiService.kt`, `ApiModels.kt`, `DialNestMainShell.kt`) with **Bearer JWT Sign-In** under the toggle.
    - Physical device `CPH2643` (`BE4DOBD6LBEEBMLJ`) verified signed in via USB (`adb reverse tcp:8001 tcp:8001`), and note that `adb reverse` drops whenever `adb` restarts between commands — for untethered/reliable local phone testing, run `uvicorn` on `0.0.0.0:8001` with `DATABASE_URL=sqlite+pysqlite:///e:/DialNest/local_dialnest.db` and build with `DIALNEST_API_BASE_URL=http://<PC_LAN_IP>:8001` (last built for `http://192.168.1.28:8001` at `apps/android/app/build/outputs/apk/debug/app-debug.apk`).
    - On `apps/android`, **Plus Jakarta Sans** & **JetBrains Mono** `.ttf` fonts are bundled in `core/designsystem/src/main/res/font/` (`bceb52f`). Debug APK is ~23.76 MB (`20.89 MB` `classes*.dex` due to unminified `material-icons-extended` + Compose in debug; release uses `isMinifyEnabled = true`).
  - `pytest` and `uvicorn` asyncio loops hang inside the Windows standard sandbox (`_fallback_socketpair` restriction); run `pytest`, `scripts/run_postman_tests.py`, and user-facing local servers (`uvicorn`, `next dev`) outside sandbox (`BypassSandbox: true`).
  - Local dev without Docker Desktop: `services/api` runs cleanly on `127.0.0.1:8000` using `DATABASE_URL=sqlite+pysqlite:///e:/DialNest/local_dialnest.db`, and `apps/web` runs on `localhost:3000` with `LOCAL_DEV_AUTH=true` + matching `AUTH_JWT_SECRET` in `apps/web/.env.local`. (Async Gemini AI worker requires Docker Redis + Celery.)
  - Vercel plugin is installed & authenticated (`rasikakudale90`, `team_Eze7Tnxm9pSRqJ5HFXmumEDc`), though `create_git_project` returned `403 forbidden` via MCP; initial project import should be done via `https://vercel.com/new` (`Root Directory: apps/web`) or `npx vercel login`.
  - `ruff`, `mypy`, `alembic --sql`, and `export_openapi.py` run cleanly inside the standard sandbox.
  - **Android Gradle Builds on Windows:** `C:\` has `0 GB` free (`E:\` has `234+ GB` free), and system `java.exe` is JDK 24. Run Gradle with `BypassSandbox: true`, `GRADLE_USER_HOME=E:\.gradle`, `TEMP=E:\.temp`, `TMP=E:\.temp`, `JAVA_HOME="C:\Program Files\Android\Android Studio\jbr"`, and `GRADLE_OPTS="-Djava.io.tmpdir=E:\.temp"` using `C:\Users\Rasika\.gradle\wrapper\dists\gradle-8.9-bin\90cnw93cvbtalezasaz0blq0a\gradle-8.9\bin\gradle.bat` (or `gradlew.bat` once wrapper dist is on `E:\.gradle`).

---

## 3. Essential Verification Commands
- **Android Phase A build & unit tests (`E:\` cache, `BypassSandbox: true`):**
  `gradle.bat :app:assembleDebug :core:network:testDebugUnitTest :core:designsystem:testDebugUnitTest --no-daemon --console=plain`
- **Lint, format & types:**
  `e:\DialNest\.venv\Scripts\ruff.exe check services tests database scripts`
  `e:\DialNest\.venv\Scripts\ruff.exe format --check services tests database scripts`
  `e:\DialNest\.venv\Scripts\mypy.exe services/api/src services/worker/src scripts/run_postman_tests.py`
- **Unit, integration, isolation & security suite:**
  `e:\DialNest\.venv\Scripts\pytest.exe -v`
- **Live HTTP API Postman/Newman suite (63 requests, 84 assertions):**
  `e:\DialNest\.venv\Scripts\python.exe scripts/run_postman_tests.py`
- **OpenAPI contract sync:**
  `e:\DialNest\.venv\Scripts\python.exe scripts/export_openapi.py`
- **Offline SQL DDL check:**
  `alembic -c database/alembic.ini upgrade head --sql` (with `APP_ENV=test` and `AUTH_JWT_SECRET` set).
