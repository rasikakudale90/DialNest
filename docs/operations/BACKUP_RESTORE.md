# DialNest Backup & Restore Procedure

1. **Logical Backup (PostgreSQL):**
   ```powershell
   pg_dump "$env:DATABASE_URL" --format=custom --no-owner --file="dialnest_backup_$(Get-Date -Format yyyyMMdd_HHmmss).dump"
   ```
2. **Object Storage:** Mirror private recording bucket prefixes (`tenants/{org_id}/recordings/*`) to secondary private storage before destructive maintenance.
3. **Restore Verification Drill:**
   - Provision a clean PostgreSQL database.
   - Run `pg_restore --dbname="$env:RESTORE_DATABASE_URL" <dump-file>` followed by `alembic -c database/alembic.ini upgrade head`.
   - Verify row counts on `organizations`, `recordings`, `transcripts`, `audit_events`, and run `pytest` smoke checks against the restored instance before pilot go-live.
4. **Deleted Data Caveat:** Completed `DeletionRequest` records purge live DB rows and object storage immediately; immutable point-in-time backups expire on the configured backup retention window and must not be restored to resurrect deleted customer audio.
