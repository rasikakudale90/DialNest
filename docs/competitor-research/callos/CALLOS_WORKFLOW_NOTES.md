# CallOS Workflow Notes

**Source:** Step-by-step read-only observation of `https://callos.in/` on 8 December 2026.

---

## Workflow 1: Employee & Device Onboarding
- **Starting Screen:** `/Organization/Employees`
- **User Action:** Click `Register Employee` (or inspect embedded `/MobileOnboarding?embed=true`).
- **Visible Result:** Opens a 5-step mobile onboarding wizard guide showing the organization's `Device Connect Code` (also pinned in the top-right header across all pages):
  1. `App Permissions` (grant Android phone/call-log/storage permissions)
  2. `Sign Up` (enter name, email, phone, and org Device Connect Code)
  3. `SIM Selection` (choose business SIM vs personal SIM)
  4. `SIM Verification`
  5. `Dashboard` (sync begins)
- **Observed Data Visibility:** Once paired, `/Organization/Employees` → `View Details` exposes SIM slot configuration (`SIM 1`, phone number, `Track Call: All Calls`) and full Android hardware telemetry (`Version Name/Code`, `Brand`, `Model`, `Android Version`, `Board`, `SDK Version`).
- **Observed Defect:** Console logs `Uncaught ReferenceError: resizeOnboardingIframe is not defined` on `/Organization/Employees`.

---

## Workflow 2: Call Monitoring → Contact Timeline Drawer
- **Starting Screen:** `/CallLogs`
- **User Action:** Browse the 15-column Syncfusion DataGrid; click the `Action` timeline icon (which carries a numeric badge for total calls with that number and a purple sparkle icon when AI/transcript data exists).
- **Visible Result:** A right-hand **Contact Timeline** slide-over drawer opens without navigating away from `/CallLogs`:
  - Header displays avatar initials, contact name, phone number, last rep name, and deal status badge (`Open`).
  - Summary strip shows 4 KPI tiles: `CALLS` (with connected count), `TALK TIME`, `AVG SCORE /10`, and `FOLLOW-UP`.
  - Filter pills (`All`, `Connected`, `Not connected`, `AI reports`) filter the chronological date-grouped accordions (`YESTERDAY`, `2 DEC 2026`, etc.).
  - Expanding a call shows direction, duration, rep, timestamp, `This call` marker, AI score pill, processing state (`Transcript ready · AI report pending` or `Recording available · not analyzed yet`), inline HTML5 audio scrubber, `Summary` / `Transcript` toggle tabs, `BANT COVERAGE`, `NEXT STEPS`, `OBJECTIONS`, and `Open full report` link.
  - Sticky footer pins quick `Call` (`tel:`) and `WhatsApp` (`wa.me`) buttons.

---

## Workflow 3: Recording Playback & Manual Transcription Queue
- **Starting Screen:** `/CallLogs` or `/Transcribe`
- **User Action (Playback):** Click `Play recording` in `/CallLogs` or the blue play icon in `/Transcribe`.
- **Visible Result:** Opens a lightweight `Call Audio` modal containing a standard browser `<audio>` element (play/pause, seek bar, mute, volume, speed/download menu). No waveform or speaker track is rendered.
- **User Action (Transcription Queue):** Open `/Transcribe`.
- **Visible Result:** Top 3-step instruction banner explains:
  1. Locate a recording with status `Pending`, `Failed`, or `No Voice`.
  2. Click the yellow `Transcribe` icon button in the row.
  3. Once status turns `Completed`, click the eye (`View`) icon to open `/CallReport/{callId}`.

---

## Workflow 4: AI Call Audit, Coaching & CRM Lead Update
- **Starting Screen:** `/CallReport/{callId}?source=calllogs` (opened in a new tab from Timeline Drawer or `/Transcribe`).
- **Observed Sections (Top to Bottom):**
  1. **Header Card:** Contact + phone, rep, relative timestamp, duration, call type tag (`discovery`), framework (`BANT`), status (`Completed`), `Confidence: medium`, 90-day Team vs Rep score benchmarks, circular `6.0 SCORE` badge, and `Export PDF`.
  2. **Synced Audio Player:** Standard `<audio>` player; clicking timestamp chips in the transcript panel jumps playback.
  3. **Lead & Follow-up Form:** `LEAD STATUS` dropdown (populated from `/Organization/Dispositions`), `FOLLOW UP ON` datetime picker, `NOTES` textarea, and `Save` button.
  4. **Discovery Depth (BANT):** 4 progress cards (`PAIN`, `BUDGET`, `DECISION MAKER`, `TIMELINE` scored `/10`).
  5. **Strengths & Gaps:** Two-column cards; Strengths show `SCORE X` badges, Gaps show `LOW` / `MEDIUM` severity badges.
  6. **Objection Handling:** Lists verbatim customer objection quotes, handling score (`7/10`, `8/10`), and coaching feedback.
  7. **Say It Better:** Red/green split comparison cards (`WHAT WAS SAID` vs `TRY INSTEAD` with `Copy` button + explanation).
  8. **Closing Quality & Next Steps:** Checklist (`CTA Present`, `Next Step Defined`, `Commitment Obtained`) + AI-recommended follow-up bullets.
  9. **Coaching:** `TACTICAL` and `STRATEGIC` advice rows.
  10. **Transcript:** Two-sided chat bubbles (`AGENT SAYS` blue left, `CUSTOMER SAYS` orange right), clickable timestamps (`0:00`, `0:01`, `0:04`...), `Search transcript` filter, `Copy` button. Observed Romanized Marathi/Hinglish text.
- **Missing Interaction States:** Transcript text and AI insight cards are read-only; no inline correction or approval workflow exists.

---

## Workflow 5: Opportunity Tracking & Deal Closure
- **Starting Screen:** `/OpportunitiesClosed` (or `Close Deal` handshake button in `/CallLogs`).
- **Observed Logic:**
  - Calls with `> 0s` connected duration aggregate by contact/phone into `Opportunities`.
  - Tabs separate `Opportunities Summary`, `Opportunities` (ranked by connects/closed status), and `Repeat Client` (clients contacted again after a deal was closed).
  - Empty state on `Repeat Client` clearly renders `No opportunities found.`, `No Deal Status found`, and `0 of 0 pages (0 item)`.
  - Clicking `Close Deal` (not executed in read-only crawl) transitions status toward `Deal Closed` and increments `Deal Close Count`.

---

## Workflow 6: Team Reporting & Monthly Heatmap Drill-Down
- **Starting Screen:** `/Organization/Employees/Report`
- **User Action:** Filter by `Select Employees`, `From Date`, `To Date`, `Select Call Type`, and optional `Exclude Numbers Mentioned in Exclude Phone Numbers` checkbox, then switch across 9 report tabs or click `EXPORT` (`.xlsx`).
- **Monthly Report Tab:** Renders an Employee × Day-of-Month calendar matrix supporting metric switching (including `WhatsApp Calls`) and `Source: Phone / WhatsApp`, plus `Idle working days` KPI; cells support click-to-drill-down into `Call History`.

---

## Workflow 7: Outbound CRM Webhook Setup
- **Starting Screen:** `/Integrations`
- **Observed Flow:** Displays live 24h delivery KPIs (`Active connections`, `Delivered · 24h`, `Failed · 24h`, `In queue`). Users pick a pre-built connector (`LeadSquared`, `Zoho CRM via Zoho Flow`, `Odoo`, `B2B Bricks`, `Zapier`, `Pabbly Connect`, `Make`) or `Custom webhook`.
- **Developers Tab:** Documents Standard Webhooks HMAC-SHA256 verification across Node/Python/PHP/C#, 15s timeout, 8 retries over ~3 days, auto-disable on HTTP `410 Gone`, 6 event types (`call.logged`, `call.disposition_updated`, `call.recording_uploaded`, `call.transcribed`, `call.analyzed`, `webhook.test`), and a `Load sample from your latest call` inspector.
