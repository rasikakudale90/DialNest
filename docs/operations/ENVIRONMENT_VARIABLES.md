# DialNest Environment Variables Reference

All runtime behavior MUST be driven by environment variables. No secrets or environment-specific URLs may be hardcoded in source code (`DialNest_SRS.md §15`).

| Variable | Owner | Classification | Required In Prod | Purpose |
|---|---|---|---|---|
| `APP_ENV` | API, Worker | Server Non-Secret | Yes | `local`, `test`, `development`, `staging`, or `production` |
| `APP_NAME` | API, Worker | Server Non-Secret | No | Service display name (`DialNest`) |
| `APP_BASE_URL` | API | Server Non-Secret | Yes | Base URL of web application (for links/CORS) |
| `API_BASE_URL` | API | Server Non-Secret | Yes | Public/internal base URL of backend API |
| `API_V1_PREFIX` | API | Server Non-Secret | No | Versioned API prefix (default `/api/v1`) |
| `LOG_LEVEL` | API, Worker | Server Non-Secret | No | `DEBUG`, `INFO`, `WARNING`, `ERROR` |
| `CORS_ALLOWED_ORIGINS` | API | Server Non-Secret | Yes | Comma-separated allowed browser origins |
| `DATABASE_URL` | API, Worker, Migrations | Server Secret | Yes | PostgreSQL connection URI (`postgresql+psycopg://...`) |
| `DATABASE_POOL_SIZE` | API | Server Non-Secret | No | SQLAlchemy connection pool size |
| `DATABASE_MAX_OVERFLOW` | API | Server Non-Secret | No | SQLAlchemy pool overflow limit |
| `AUTH_PROVIDER` | API | Server Non-Secret | Yes | Identity adapter (`supabase`) |
| `AUTH_ISSUER_URL` | API | Server Non-Secret | Yes | Expected JWT `iss` claim |
| `AUTH_JWKS_URL` | API | Server Non-Secret | Yes | Remote JWKS endpoint for asymmetric JWT validation |
| `AUTH_JWT_AUDIENCE` | API | Server Non-Secret | Yes | Expected JWT `aud` claim (`authenticated`) |
| `AUTH_JWT_SECRET` | API | Server Secret | Conditional | HS256 secret (only allowed in `local`/`test` or explicit Supabase legacy HS256 setup; min 32 chars) |
| `AUTH_ALLOW_LOCAL_HS256` | API | Server Non-Secret | Must be `false` in prod | Permits local HS256 test tokens ONLY when `APP_ENV` is `local` or `test` |
| `STORAGE_PROVIDER` | API, Worker | Server Non-Secret | Yes (`s3` or `supabase`) | `local` (only `local`/`test`), `s3`, or `supabase` |
| `STORAGE_LOCAL_DIR` | API, Worker | Server Non-Secret | No | Local quarantine/storage folder for `local`/`test` only |
| `STORAGE_ENDPOINT` | API, Worker | Server Non-Secret | Conditional | S3-compatible / Supabase Storage endpoint |
| `STORAGE_REGION` | API, Worker | Server Non-Secret | No | Storage region (default `ap-south-1`) |
| `STORAGE_BUCKET_PRIVATE` | API, Worker | Server Non-Secret | Yes | Private bucket name for recordings |
| `STORAGE_ACCESS_KEY_ID` | API, Worker | Server Secret | Yes | Storage access key |
| `STORAGE_SECRET_ACCESS_KEY` | API, Worker | Server Secret | Yes | Storage secret key |
| `STORAGE_SIGNED_URL_TTL_SECONDS` | API | Server Non-Secret | No | Pre-signed URL expiry (default `900` seconds) |
| `REDIS_URL` | API, Worker | Server Secret | Yes | Redis connection URL for readiness & SSE pub/sub |
| `CELERY_BROKER_URL` | API, Worker | Server Secret | Yes | Celery broker URL |
| `CELERY_RESULT_BACKEND` | Worker | Server Secret | Yes | Celery result backend URL |
| `CELERY_AUTO_DISPATCH` | API | Server Non-Secret | No | Optional immediate broker push alongside transactional outbox relay |
| `WORKER_CONCURRENCY` | Worker | Server Non-Secret | No | Worker concurrency count |
| `AI_PROVIDER` | Worker, API | Server Non-Secret | Yes (`gemini`) | `mock` (`local`/`test` only) or `gemini` |
| `AI_API_KEY` | Worker | Server Secret | Yes (when `AI_PROVIDER=gemini`) | Google Gemini API key |
| `AI_MODEL` | Worker | Server Non-Secret | Yes | Configurable Gemini model identifier |
| `AI_REQUEST_TIMEOUT_SECONDS` | Worker | Server Non-Secret | No | Timeout for AI provider calls |
| `AI_MAX_AUDIO_MB` | API, Worker | Server Non-Secret | No | Max audio file size safeguard (MB) |
| `AI_MAX_AUDIO_SECONDS` | API, Worker | Server Non-Secret | No | Max audio duration safeguard (seconds) |
| `EMAIL_PROVIDER` | Worker, API | Server Non-Secret | Yes (`brevo`) | `console` (`local`/`test`) or `brevo` |
| `EMAIL_API_KEY` | Worker | Server Secret | Yes (when `EMAIL_PROVIDER=brevo`) | Brevo API key |
| `EMAIL_FROM_ADDRESS` | Worker | Server Non-Secret | Yes | Sender address |
| `EMAIL_FROM_NAME` | Worker | Server Non-Secret | No | Sender display name |
| `PUSH_PROVIDER` | Worker | Server Non-Secret | No | `disabled` (until push provider approved under ₹0 constraint) |
| `RATE_LIMIT_ENABLED` | API | Server Non-Secret | No | Enables API abuse rate limiting |
| `RATE_LIMIT_DEFAULT_PER_MINUTE` | API | Server Non-Secret | No | Default sliding-window limit per minute |
| `RATE_LIMIT_SENSITIVE_PER_MINUTE` | API | Server Non-Secret | No | Stricter per-minute limit on uploads, imports, exports, webhooks, and retries |
| `TELEPHONY_WEBHOOK_SECRET` | API | Server Secret | Conditional | Shared HMAC-SHA256 secret for inbound signed telephony webhooks |
| `UPLOAD_MAX_BYTES` | API | Server Non-Secret | No | Hard byte limit on recording uploads |
| `OTEL_EXPORTER_ENDPOINT` | API, Worker | Server Non-Secret | No | Optional OpenTelemetry collector endpoint |
| `ERROR_REPORTING_DSN` | API, Worker | Server Secret | No | Optional error-tracking DSN |

## Rotation & Safety Rules
1. Rotate `AUTH_JWT_SECRET`, `STORAGE_SECRET_ACCESS_KEY`, `AI_API_KEY`, `EMAIL_API_KEY`, and `DATABASE_URL` via the hosting secret store—never in `.env.example` or Git.
2. Process startup fails fast if `APP_ENV` is `staging` or `production` and any required secret is blank or a local-only flag (`AUTH_ALLOW_LOCAL_HS256`, `STORAGE_PROVIDER=local`, `AI_PROVIDER=mock`) is enabled.
