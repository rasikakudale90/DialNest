# DialNest Backend API (`services/api`)

Modular monolith backend service for DialNest.

## Layers
- `core/` — Environment configuration, error envelopes, structured redacting logging.
- `transport/` — FastAPI routes, request/response schemas, correlation middleware.
- `application/` — Use-case orchestration & transaction boundaries (added per domain phase).
- `domain/` — Entities, invariants, policies (added per domain phase).
- `infrastructure/` — Database, Redis, Auth, Storage, AI, and Email adapters.
