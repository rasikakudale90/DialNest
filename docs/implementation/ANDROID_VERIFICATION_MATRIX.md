# DialNest Android (`apps/android`) — Verification & Traceability Matrix

**Date:** 2026-12-12  
**Target:** `apps/android` (`minSdk = 26`, `compileSdk = 35`, `targetSdk = 35`)  
**Build & Lint Status:** `BUILD SUCCESSFUL` (`:app:assembleDebug`, `:app:lintDebug`, `testDebugUnitTest` across all modules)

---

## 1. Requirements Traceability (`AND-001..012`)

| Req ID | Capability | Implementing Module(s) | Automated Verification |
|---|---|---|---|
| `AND-001` | Keystore-backed auth, `/auth/me` bootstrap & RBAC | `:core:auth`, `:feature:auth`, `:app` | `SessionManagerTest` |
| `AND-002` | Employee Dashboard KPIs (`Total Calls`, `Connected`, `Talk Time`, `Open Tasks`) | `:feature:dashboard` | `DashboardViewModelTest` |
| `AND-003` | Leads view, disposition update, lead conversion | `:feature:crm` | `CrmViewModelTest` |
| `AND-004` | Contacts, Unified Timeline, and Activity logger | `:feature:crm` | `CrmViewModelTest` |
| `AND-005` | Deals stage transition & Tasks completion | `:feature:crm`, `:feature:dashboard` | `CrmViewModelTest`, `DashboardViewModelTest` |
| `AND-006` | Honest SAF audio import & format/size validation | `:feature:calls` (`AudioImportValidator`) | `AudioImportValidatorTest` |
| `AND-007` | Resumable WorkManager upload queue (`init` -> `PUT` -> `finalize`) | `:core:database`, `:feature:calls` | `RecordingUploadExecutorTest` |
| `AND-008` | Idempotent upload deduplication on `(organization_id, sha256)` | `:core:database`, `:feature:calls` | `RecordingUploadExecutorTest` |
| `AND-009` | Unsupported MIME/extension/empty/oversized rejection | `:feature:calls` | `AudioImportValidatorTest` |
| `AND-010` | Honest capability disclosure & "No recording attached" state | `:feature:calls`, `:feature:more` | `CallsScreen`, `MoreScreen` |
| `AND-011` | Workspace Switcher with tenant cache wipe (`X-Organization-Id`) | `:core:auth`, `:core:database`, `:feature:auth` | `SessionManagerTest`, `ErrorEnvelopeAndHeadersTest` |
| `AND-012` | `401`/revocation & logout wipe (Keystore + Room + WorkManager) | `:core:auth`, `:core:network` | `SessionManagerTest`, `ErrorEnvelopeAndHeadersTest` |

---

## 2. Automated Verification Command

```powershell
Set-Location e:\DialNest\apps\android
$env:GRADLE_USER_HOME = 'E:\.gradle'
$env:TEMP = 'E:\.temp'
$env:TMP = 'E:\.temp'
$env:JAVA_HOME = 'C:\Program Files\Android\Android Studio\jbr'
$env:GRADLE_OPTS = '-Djava.io.tmpdir=E:\.temp'

& 'C:\Users\Rasika\.gradle\wrapper\dists\gradle-8.9-bin\90cnw93cvbtalezasaz0blq0a\gradle-8.9\bin\gradle.bat' `
  :app:assembleDebug :app:lintDebug testDebugUnitTest --no-daemon --console=plain
```

- **Result:** `BUILD SUCCESSFUL` (all 12 modules compiled, `lintDebug` passed with 0 errors, and all unit test suites passed).
- **Live Emulator E2E Target:** Default debug `BuildConfig.API_BASE_URL` points to `http://10.0.2.2:8000` (override via `DIALNEST_API_BASE_URL` or `dialnest.apiBaseUrl` in `local.properties`).
