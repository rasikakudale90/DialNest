# DialNest Deployment Guide & ₹0 Free-Tier Caveats

## Services
1. **API (`services/api`):** Run `uvicorn dialnest_api.main:app --app-dir services/api/src --host 0.0.0.0 --port 8000`
2. **Worker (`services/worker`):** Run `celery -A dialnest_worker.celery_app:celery_app worker --loglevel=info` (plus periodic beat/cron for `dialnest.ai.reap_stale_jobs`)
3. **Database Migrations:** `alembic -c database/alembic.ini upgrade head`

## Free-Tier Limitations & Open Pilot Conflicts (PRD §20.2–20.3)
- **Zero-Spend Policy:** Development and initial deployment must not incur automatic paid upgrades. Startup validation (`validate_startup_configuration`) fails fast if `staging`/`production` lacks explicit credentials or leaves local-only flags active.
- **Worker Hosting Conflict (Open):** Render's free tier sleeps web services after inactivity and does not provide a free always-on background worker. Local Docker Compose runs API + Celery worker cleanly; before production pilot, the owner must select a free worker host or approve a worker hosting plan.
- **Push Notifications Conflict (Open):** Brevo email is wired (`BrevoEmailProvider`); mobile/web push remains `PUSH_PROVIDER=disabled` until Brevo free-tier push vs. FCM is validated.
- **Supabase Ceilings:** Monitor DB size (500 MB free cap) and private bucket storage (1 GB free cap) via `/api/v1/operations/usage` and `TenantCapacityPolicy`.
