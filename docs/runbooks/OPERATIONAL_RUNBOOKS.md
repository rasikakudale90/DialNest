# DialNest Operational Runbooks

1. **Failed Upload (`upload_state=invalid`):** Check `failure_category` (`size_violation`, `invalid_media_signature`, `checksum_mismatch`, `duplicate_audio`) via `GET /api/v1/recordings/{id}`. Duplicate audio returns the existing recording ID; invalid magic bytes require re-exporting valid WAV/MP3/M4A.
2. **Stuck Recording / Crashed Worker:** Run `dialnest.ai.reap_stale_jobs` to transition expired `running` leases back to `failed_retryable` (or `dead_letter` if retries exhausted).
3. **Exhausted AI Retries (`dead_letter`):** Check `ProcessingJob.last_error_category` (`provider_transient` vs `provider_permanent`). If Gemini quota (`429`) recovered, inspect `/api/v1/platform/operations/overview` and re-queue eligible recordings.
4. **AI / Email / Storage Provider Outage:** API CRM & metadata workflows remain operational (`NFR-REL-001`). Failed email attempts stay visible in `notification_delivery_attempts` while in-app notifications & SSE events persist.
5. **Queue / Database Outage:** `/api/v1/health/ready` returns `503 degraded` pinpointing `database` vs `redis`. Pause new uploads via `PUT /api/v1/platform/organizations/{id}/capacity-policy` (`is_upload_paused=true`) if recovery is prolonged.
6. **Suspected Cross-Tenant Data Leak:** Immediately revoke affected user/membership (`PATCH /api/v1/memberships/{id}` -> `suspended`), suspend org if needed, query `audit_events` by `request_id`, and run `pytest tests/tenant-isolation/`.
7. **Credential Rotation:** Rotate `AUTH_JWT_SECRET`, `STORAGE_SECRET_ACCESS_KEY`, `AI_API_KEY`, or `EMAIL_API_KEY` in the deployment secret store and restart API + Worker processes.
8. **Data Deletion Request (`FR-GOV-002`):** Verify no active legal hold (`retention_policies.legal_hold_enabled` or `recording.retention_state='legal_hold'`), execute `POST /api/v1/governance/recordings/{id}/delete`, and verify `DeletionRequest.status == 'completed'` + `audit_events`.
9. **Backup Restore & Deployment Rollback:** Roll back container/commit release first; if a migration must be reversed, prefer a forward compensating migration unless restoring from pre-deploy `pg_dump` per `BACKUP_RESTORE.md`.
