# Security Policy

## Reporting a Vulnerability

Do **not** open a public GitHub issue for security vulnerabilities, exposed credentials, or cross-tenant data access findings. Report security issues privately to the project owner (`rasikakudale90@gmail.com`) with reproduction steps and affected components.

## Core Security Expectations

- Never commit `.env`, private keys, tokens, service account files, real call recordings, or customer PII.
- Enforce tenant isolation (`organization_id` verification + PostgreSQL RLS) and least-privilege RBAC on the server for every protected endpoint and background job.
- Store call recordings privately and issue short-lived signed URLs only after server authorization.
- Redact PII, tokens, audio, transcripts, and signed URLs from all logs and error responses.
