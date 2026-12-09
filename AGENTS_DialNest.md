# AGENTS.md --- DialNest Engineering Rules

These rules apply to every AI coding agent and developer working in this
repository.

## 1. Source of Truth

-   Read the latest approved DialNest SRS/PRD and relevant project
    documentation before changing code.
-   Follow approved requirements. Do not invent features, silently
    change scope, or overwrite existing decisions.
-   If requirements conflict or an important decision is missing, stop
    and ask instead of guessing.
-   Keep documentation and implementation aligned.

## 2. Application Architecture

-   DialNest has **two separate client applications**:
    -   **Web app:** business owners and administrators.
    -   **Android app:** employees.
-   Both apps must use the **same backend, API layer, and shared
    database**.
-   Enforce role-based permissions on the backend. Never rely only on
    hiding UI elements.
-   Keep tenant data strictly isolated. Every tenant-scoped operation
    must verify the authenticated user's tenant and permissions.

## 3. Technology and Code Quality

-   Use the approved stack and existing project conventions. The web
    frontend is **Next.js + TypeScript + Tailwind CSS**.
-   Do not introduce a new framework, service, dependency, or
    architecture without approval.
-   Write modular, readable, typed, maintainable code. Avoid duplicated
    business logic.
-   Do not leave placeholder implementations, fake success responses,
    dead code, or unexplained TODOs in completed features.
-   Preserve working functionality. Do not make unrelated changes or
    redesign approved screens without permission.

## 4. Security, Privacy and Configuration

-   Never hardcode secrets, API keys, passwords, tokens, tenant IDs,
    environment names, or deployment URLs.
-   Use environment variables and update `.env.example` with names and
    safe placeholders only. Never commit real `.env` files or
    credentials.
-   Validate inputs on the server; use secure authentication,
    authorization, session/token handling, and safe error responses.
-   Protect call recordings, transcripts, customer information, and
    other personal data with least-privilege access and appropriate
    retention/deletion controls.
-   Do not bypass Android, OEM, platform, consent, or legal restrictions
    for call recording. Never claim unsupported recording capabilities.

## 5. AI and Data Integrity

-   Treat AI output as assistive, not authoritative. Do not fabricate
    call details, summaries, sentiment, or CRM facts.
-   Link AI-generated insights to available source evidence and
    represent uncertainty clearly.
-   Never silently overwrite verified user-entered CRM data with AI
    output. Require review where appropriate.
-   Use asynchronous processing for long-running media/AI tasks and
    handle retries and failures safely.

## 6. Testing and Delivery

-   Add or update tests for every meaningful change, including
    authorization and tenant-isolation cases.
-   Run relevant tests, linting, type checks, and builds before
    reporting completion.
-   Do not claim a test passed unless it was actually run and passed.
    Report failures and limitations honestly.
-   Make database changes through versioned migrations; never modify
    production data or schema manually.
-   Keep changes focused. Summarize files changed, behavior added,
    checks run, and any remaining risks.

## 7. Competitor Research

-   Use CallOS only as a reference for product research and workflow
    understanding; DialNest must retain its own branding and design
    identity.
-   Access only public or explicitly authorized areas. Never bypass
    authentication, paywalls, rate limits, or access controls.
-   Do not copy proprietary source code, text, brand assets, or customer
    data. Record observations as evidence and label unverified
    assumptions.

## 8. Call me by my name
-   You have to call me "Rasika Babe" all the time whenever your responding to me, or asking me something, reposrting me of what tasks   your done with you have to strictly call me by my name only.

**Final rule:** When uncertain, stop, explain the uncertainty, and ask
for approval. Never guess, conceal, or claim work that was not
completed.
