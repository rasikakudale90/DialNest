# DialNest Competitive Gap Analysis (vs. CallOS)

**Baseline Authority:** [DialNest PRD v1.2](../../DialNest_PRD.md) & [DialNest SRS v2.1](../../DialNest_SRS.md). CallOS observations inform UX patterns and feature priorities but never override DialNest's security, multi-tenancy, ₹0 launch, or platform-honesty constraints.

---

## 1. Where CallOS Is Strong (Patterns Worth Adapting Originally for DialNest)

1. **Contact Timeline Slide-Over Drawer in Call Logs:** Clicking a call row opens an instant prospect timeline without losing grid filters/scroll position—showing call count, talk time, average AI score, inline playback, BANT summary, objections, and quick actions.
2. **Actionable AI Coaching Report (`/CallReport/{id}`):**
   - **"Say It Better" Side-by-Side Coaching (`What Was Said` → `Try Instead` + Rationale):** Directly actionable for Indian sales reps speaking Hinglish/Marathi/regional languages.
   - **Discovery Depth + Strengths/Gaps + Objection Handling + Closing Quality Checklist + 90-Day Team/Rep Benchmarks.**
   - **Romanized Indian-Language Chat Transcript with Clickable Audio Timestamps.**
3. **India-First Call Analytics Depth:** `Never Attended` vs `Not Pickup by Client` distinction, `Working Hours` vs `Non-Working Hours` breakdown, `Repeat Client` post-close tracking, `Excluded Phone Numbers` (so personal/internal calls don't pollute sales KPIs), and the **Monthly Employee × Day Heatmap**.
4. **Device Pairing & Onboarding UX:** Persistent `Device Connect Code` + 5-step mobile onboarding checklist + visible employee device/SIM diagnostics (`View Details`) for troubleshooting Android sync.
5. **Standard Webhooks Developer Experience (P1/P2):** Built-in HMAC-SHA256 docs, delivery logs, retry schedule, and `Load sample from latest call`.

---

## 2. Where CallOS Has Gaps That DialNest Must Solve (DialNest Differentiators)

| Gap in CallOS | Why It Matters | DialNest SRS Coverage |
|---|---|---|
| **No True CRM Core (No Accounts, Multi-Stage Kanban Deals, Custom Fields, Duplicate Merge, or Task Queue)** | CallOS is call-log-centric; growing teams still have to export to LeadSquared/Zoho/Odoo for real deal pipelines, accounts, and task tracking. | `FR-CRM-001..008`, `CRM-001..020` (P0) |
| **No Manual Audio Upload / Device-Honesty Fallback** | CallOS assumes Android companion auto-recording works on supported OEMs; unsupported phones or web users have no manual upload path. | `FR-CALL-002..003`, `FR-MOB-001..003` (P0) |
| **No Human Transcript / AI Correction & Provenance** | CallOS AI outputs and Romanized transcripts are read-only; errors cannot be corrected or tracked with reviewer history. | `FR-AI-004`, `AI-010..011` (P0) |
| **No Per-Claim Evidence Jumps or Low-Confidence Gate** | CallOS shows `Confidence: medium` at top level, but individual Strengths/Gaps/Next Steps don't link to transcript segments or block unverified CRM writes. | `FR-AI-002..003`, `FR-AI-005..006` (P0) |
| **No Org Hierarchy, Custom Roles, or Granular RBAC** | CallOS has flat employee lists and an admin/rep binary split; managers cannot be scoped to specific branches/teams or custom permission sets. | `FR-ORG-001`, `FR-RBAC-001..003`, `AUTH-001..012` (P0) |
| **No Visible Audit Log, Retention/Deletion Policy, or Multi-Tenant Switcher** | CallOS web UI has no audit trail viewer, retention policy settings, or multi-org switcher. | `FR-GOV-001..005`, `TEN-001..011` (P0) |
| **No In-App Notification Center** | CallOS relies on daily email digests; users lack real-time in-app alerts for AI completions, overdue follow-ups, or approval requests. | `FR-NOT-001`, `SRS §13.3` (P0) |
| **Responsive & Data-Quality Polish Defects** | Horizontal table clipping at 1440px, uncollapsed tablet sidebar, cramped mobile header, `0m 0s` metric bug, and chart x-axis clipping. | `NFR-002`, `NFR-008`, `UI Quality Checklist` |

---

## 3. Proposed Additions (`PROPOSED` — Pending Product Owner Approval)

Per [DialNest SRS §2.2](../../DialNest_SRS.md#L130-L141), capabilities observed in CallOS that enrich DialNest beyond the existing SRS baseline are recorded below as **`PROPOSED`** items requiring product-owner approval before entering committed scope:

| Proposed ID | Priority | Title | Description & Value | Dependencies & Security/Privacy Notes | Acceptance Criteria |
|---|---|---|---|---|---|
| `PROPOSED-CALL-007` | **P1** | **Excluded Phone Numbers List & Import** | Allow org admins to exclude personal, family, or internal colleague phone numbers (single entry or CSV/Excel import) so they are filtered out of call analytics, leaderboards, and transcription queues. | Requires `PERM: organization settings`; tenant-scoped table; must not leak excluded numbers across tenants or silently drop auditability if a number was already logged. | Given an admin adds/imports an excluded number with `Active=true`, when analytics or dashboards aggregate calls, then calls matching that number are excluded when the exclusion filter is active without deleting underlying raw logs unless retention policy requires it. |
| `PROPOSED-AI-008` | **P1** | **"Say It Better" Coaching Rewrites & Closing Checklist** | Inside AI Call Audit, include side-by-side coaching rewrites (`What Was Said` linked to transcript segment vs `Suggested Alternative` + rationale) and a Closing Quality checklist (`CTA Present`, `Next Step Defined`, `Commitment Obtained`). | Depends on `FR-AI-001..002`, `FR-COACH-001`; must clearly label rewrites as AI suggestions (`AI-007`) and link `What Was Said` directly to the timestamped transcript evidence. | Given a completed transcript with detectable agent turns, when AI analysis runs, then each rewrite cites the source transcript timestamp/segment and marks closing checklist items `Unknown/Insufficient evidence` when audio ends abruptly or is unclear. |
| `PROPOSED-AN-004` | **P1** | **India-First Call Metric Breakdowns & Monthly Attendance Heatmap** | Add `Never Attended` (inbound missed and never called back), `Not Pickup by Client`, `Working Hours` vs `Non-Working Hours` splits (configurable org schedule), `Repeat Client` post-close tracking, and a monthly Employee × Day heatmap. | Depends on `FR-AN-001..003`, `FR-ADM-003` (org timezone & working hours); must preserve `FR-AN-003` rule distinguishing unavailable recording/metadata from zero activity. | Given an org configures working hours and working days, when a manager views Team Reports, then calls are accurately partitioned into working/non-working hours and `Never Attended` / `Not Pickup` cohorts within the user's RBAC scope. |
| `PROPOSED-CRM-009` | **P0/P1** | **Call-Log Contact Timeline Slide-Over Drawer** | Clicking any call row in Call Logs opens a right-hand slide-over drawer aggregating that contact's full call history, audio playback, AI summaries, deal status, and follow-ups without leaving the table. | Depends on `FR-CRM-003`, `FR-CALL-005`, `FR-RBAC-002`; drawer must enforce recording & contact read permissions server-side and clearly badge uncertain call-to-contact matches. | Given an authorized user clicks a call row in `/calls`, when the timeline drawer opens, then only calls/notes/recordings within the user's tenant and team/record scope are displayed, and table scroll/filter state is preserved on close. |
| `PROPOSED-MOB-004` | **P1** | **Org Device Connect Code & Admin Device Diagnostics** | Provide an org-scoped pairing/connect code (or QR/deep-link) for rapid Android employee pairing alongside visible device/OS/app-version/SIM-exposure diagnostics for admin troubleshooting. | Depends on `FR-ONB-001`, `FR-MOB-001..002`; connect code alone MUST NOT bypass user authentication or membership verification (`BR-01`). | Given an employee pairs their Android app, when an admin opens Employee Device Details, then OS version, app version, and supported-recording-exposure status are visible without exposing private device contents. |
| `PROPOSED-INT-003` | **P1/P2** | **Outbound Signed CRM Webhooks (Standard Webhooks) & Delivery Log** | Allow orgs to push signed HMAC-SHA256 webhook events (`call.logged`, `recording.processed`, `ai.analyzed`, `lead.updated`) to external CRMs/automation tools with a delivery log and retry policy. | Depends on `FR-INT-002`, `FR-WF-001`; outbound webhooks are external data disclosures—must obey org privacy/AI autonomy policies and never include raw signed audio URLs unless explicitly permitted. | Given an admin configures a signed webhook endpoint, when a subscribed event occurs, then delivery attempts, HTTP status, retry count, and failure reasons appear in the tenant-scoped delivery log with bounded retries. |
