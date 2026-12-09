# DialNest Recording Pipeline Architecture

1. **Authorization Check:** `device_sync` uploads require active `DeviceRecordingAuthorization(status="authorized")`. `manual_import` is always available as P0 fallback.
2. **Upload Session Init:** `POST /api/v1/recordings/upload-sessions` validates MIME allowlist, file-size limits, and `TenantCapacityPolicy`, enforces `Idempotency-Key`, and returns a server-generated UUID `storage_key` + short-lived signed PUT URL.
3. **Finalize & Magic-Byte Validation:** `POST /api/v1/recordings/{id}/finalize` verifies actual byte size, leading audio magic bytes (WAV/MP3/MP4/OGG/WEBM/AMR), optional SHA-256 hint, and deduplicates by SHA-256 checksum within the organization before creating a durable `ProcessingJob` (`status="queued"`).
4. **Match & Playback:** Unmatched recordings enter `uncertain_review` (`resolve_recording_match` binds to a `CallRecord`). Playback issues short-lived signed GET URLs and writes an `AuditEvent`.
5. **Recovery:** `ProcessingJob` tracks `attempt_count`, bounded backoff (`next_retry_at`), `lease_expires_at`, `dead_letter`, and `reap_stale_processing_jobs` recovers crashed workers.
