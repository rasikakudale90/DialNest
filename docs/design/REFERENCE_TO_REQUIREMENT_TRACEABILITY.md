# Reference-to-Requirement Traceability Matrix

Maps observed CallOS UI/workflow patterns and DialNest architectural extensions to CallOS evidence and DialNest SRS/PRD requirement IDs.

| Pattern / Feature | CallOS Evidence Source | Adoption Decision | DialNest Target Route / Component | DialNest Requirement ID(s) |
|---|---|---|---|---|
| Persistent Shell (Sidebar + Header + Active Context) | `/Dashboard` (Screenshot 1, 13, 14) | **Adapt & Fix** (auto-collapse sidebar `<1024px`, fix mobile header wrapping, add org switcher) | `(org)` Layout + `OrgContextHeader` | `WEB-001..003`, `TEN-002`, `NFR-008` |
| Executive KPI Cards + Team Leaderboard + Period Summary | `/Dashboard` (Screenshot 1) | **Adapt & Fix** (add global date/team filter, fix `0m 0s` bug & x-axis clipping, separate `Unavailable` from `0`) | `/dashboard` + `KpiTile` | `FR-AN-001`, `FR-AN-003`, `ANA-001..006` |
| High-Density Call Logs Grid + Column Chooser + Export | `/CallLogs` (Screenshot 2) | **Adapt & Fix** (fix horizontal scroll clipping, gate export by permission & audit) | `/calls` + `DataTable` | `FR-CALL-001`, `FR-RBAC-003`, `DAT-010` |
| Contact Timeline Slide-Over Drawer | `/CallLogs` Drawer (Screenshot 3) | **Adopt Pattern** (enforce tenant/team scope + uncertain match badge) | `ContactTimelineDrawer` | `FR-CRM-003`, `FR-CALL-005`, `PROPOSED-CRM-009` |
| Manual Audio Import & Match Review Queue | Not observed in CallOS | **DialNest Core Differentiator (New UI)** | `/calls/recordings/queue` + `RecordingUploadDropzone` | `FR-CALL-003..006`, `REC-001..014` |
| Recording Playback & Processing State Badges | `/Transcribe`, `/CallLogs` (Screenshot 3, 5) | **Adapt** (short-lived signed URLs, independent upload/AI/review states) | `AudioPlayerWithTranscriptSync` | `FR-CALL-006`, `REC-008`, `SEC-007` |
| Full AI Call Audit (BANT, Strengths/Gaps, Objections, Coaching) | `/CallReport/{id}` (Screenshot 4) | **Adapt & Govern** (add per-claim evidence links, uncertainty gating; stage advanced scorecards to P1) | `/calls/[callId]/intelligence` + `EvidenceLinkedInsightCard` | `FR-AI-002..003`, `FR-AI-007`, `FR-COACH-001` |
| "Say It Better" Coaching Rewrites & Closing Checklist | `/CallReport/{id}` (Screenshot 4) | **Propose for P1** (require transcript timestamp anchor & unknown-state handling) | `/calls/[callId]/intelligence` | `PROPOSED-AI-008` |
| Chat-Bubble Transcript + Timestamp Jump + Search | `/CallReport/{id}` (Screenshot 4) | **Adapt + Extend** (add inline human edit/speaker correction + provenance history) | `TranscriptViewerEditor` | `FR-AI-001`, `FR-AI-004`, `AI-010..011` |
| AI Autonomy Policy & Approval Queue | Not observed in CallOS | **DialNest Core Differentiator (New UI)** | `/ai/approvals` + `/settings/ai-policy` | `FR-AI-005..006`, `US-013`, `US-024` |
| Full CRM Core (Leads, Contacts, Accounts, Kanban Deals, Tasks) | Partial in CallOS (`/OpportunitiesClosed`) | **DialNest Core Differentiator (Full CRM)** | `/crm/*`, `/tasks` + `KanbanPipelineBoard` | `FR-CRM-001..008`, `CRM-001..020` |
| Periodic Reports & Monthly Employee × Day Heatmap | `/Organization/Employees/Report` (Screenshot 7, 8) | **Adapt** (scope strictly by hierarchy/RBAC; propose India-first cohorts in P1) | `/analytics` + `CallAnalyticsHeatmap` | `FR-AN-001..003`, `PROPOSED-AN-004` |
| Excluded Phone Numbers List | `/ExcludedNumbers` | **Propose for P1** | `/settings/governance` | `PROPOSED-CALL-007` |
| Org Setup, Dispositions, Working Hours & Device Telemetry | `/Organization/Settings`, `/Employees`, `/Dispositions` (Screenshot 9, 12) | **Adapt** (add multi-tier org hierarchy, CSV/Excel employee import validation, custom RBAC) | `/settings/organization`, `/settings/team`, `/settings/roles` | `FR-ADM-003`, `FR-ONB-002`, `FR-ORG-001`, `FR-RBAC-001..003`, `PROPOSED-MOB-004` |
| Signed Outbound Webhooks & Delivery Log | `/Integrations` (Screenshot 10) | **Defer to P1/P2** (focus P0 on pilot-gated inbound cloud telephony & core CRM) | `/settings/integrations` | `FR-CTI-001..002`, `FR-INT-001..002`, `PROPOSED-INT-003` |
| Audit Trail, Retention & Deletion Console | Not observed in CallOS web UI | **DialNest Core Differentiator (New UI)** | `/settings/governance` | `FR-GOV-001..005`, `US-020`, `US-023` |
| Billing / Razorpay Subscriptions / Invoices | `/Subscription`, `/Invoices` (Screenshot 11) | **Explicitly Deferred (₹0 Launch)** | Excluded from P0 | `PRD §02 Non-goals`, `PRD §20.2` |
