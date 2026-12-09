# CallOS Page & Route Inventory

**Source:** Live read-only crawl of `https://callos.in/` on 8 December 2026.  
**Status Vocabulary:** `Observed`, `Partially observed`, `Not observed`, `Inaccessible`, `Unverified`.

---

## 1. Signed-In Application Shell & Routes

| Nav Group / Entry | Route / URL | Page Title | Visible Modules & Key Elements | Access Status |
|---|---|---|---|---|
| Brand Logo | `/Dashboard` | `Call Analytics Dashboard - CallOS` | Links to main dashboard | Observed |
| `Dashboard` | `/Dashboard` | `Call Analytics Dashboard - CallOS` | Top Opportunities (This Week), Opportunities Pipeline (Full Month), Top Salesperson, Team Leaderboard, 3 Call Performance charts, Today/Yesterday/Last Week summary cards, 6-tab Detailed Analytics | Observed |
| `Manage` → `Employees` | `/Organization/Employees` | `Manage Employees - CallOS` | Employee grid, Register Employee button (opens Mobile Onboarding modal), `Show Trashed Employees` toggle, `View Details` (SIM + Android telemetry), Update, Remove, View Report, Login/Logout History | Observed |
| Embedded Onboarding | `/MobileOnboarding?embed=true` | `Mobile Onboarding - CallOS` | 5-step Android companion setup guide using org Device Connect Code (`App Permissions` → `Sign Up` → `SIM Selection` → `SIM Verification` → `Dashboard`) | Observed |
| `Manage` → `Excluded Phone Number` | `/ExcludedNumbers` | `Excluded Numbers - CallOS` | Exclude personal/internal numbers from analytics/reports; `Add Number`, `Import`, `Excel Export`, table (`Phone Number`, `Name`, `Active`, `Created On`, `Actions`) | Observed |
| `Manage` → `Call Status` | `/Organization/Dispositions` | `Call Status - CallOS` | Up to 5 customizable/reorderable dispositions + 3 fixed statuses (`Follow-up`, `Not Interested`, `Didn't Connect`), synced to mobile after-call popup | Observed |
| `Call Logs` | `/CallLogs` | `Call Logs - CallOS` | 15-column Syncfusion DataGrid, Excel Export, column chooser, search/filters, `Play recording` audio modal, Contact Timeline slide-over drawer, `Close Deal` action | Observed |
| `Transcribe` | `/Transcribe` | `Transcribe - CallOS` | 3-step manual trigger guide banner, call recording queue (`Pending` / `Completed` / `Failed` / `No Voice`), yellow trigger icon, audio modal, eye icon to Full Report | Observed |
| Full AI Call Report (new tab) | `/CallReport/{callId}?source=calllogs` | `Transcribe Full Report - CallOS` | Header score & benchmark, HTML5 audio player, Lead & Follow-up form, BANT Discovery Depth, Strengths, Gaps, Objection Handling, Say It Better rewrites, Closing Quality, Next Steps, Coaching, Searchable Chat Transcript, Export PDF | Observed |
| `Opportunities Closed` | `/OpportunitiesClosed` | `Opportunities Closed - CallOS` | 3 tabs (`Opportunities Summary`, `Opportunities`, `Repeat Client`), employee/date/deal-status filters, donut chart, grid with `Close Deal` action, `EXPORT` | Observed |
| `Reports` | `/Organization/Employees/Report` | `Periodic Reports - CallOS` | 9 tabs (`Summary`, `Analysis`, `Day-wise Analysis`, `Hourly Analysis`, `Monthly Report` heatmap, `Never Attended`, `Not Pickup by Client`, `Unique Clients`, `Call History`), shared filters, `.xlsx` export | Observed |
| `Integrations` | `/Integrations` | `Integrations - CallOS` | Delivery KPI cards, 3 tabs (`Connections`, `Delivery log`, `Developers` Standard Webhooks docs + sample payload loader), pre-built CRM/automation cards | Observed |
| `Resources` (`NEW` badge) | `/Resources` | `Resources - CallOS` | Sales playbooks & objection script ebooks (2 downloadable/readable, 2 coming soon) | Observed |
| `Subscription` | `/Subscription` | `Subscription - CallOS` | Plan cards (`Starter` ₹99/user/mo, `Growth` ₹99/user/mo + ₹299/mo org add-on), Recording Storage & Transcribe 5 GB packs, Razorpay UPI/eMandate banner | Observed |
| Upgrade Checkout | `/Subscriptions/Upgrade?plan=1` or `2` | — | Linked from Subscription plan CTAs (not opened to avoid billing flow) | Partially observed (URL only) |
| `Invoices` | `/Invoices` | `Invoices - CallOS` | Billing history grid (`Subtotal`, `GST 18%`, `Total`, `Paid`, `UPI`, `View PDF` → `/api/v1/invoices/{id}/pdf`) | Observed |
| `Settings` | `/Organization/Settings` | `Settings - CallOS` | 5 tabs (`Organization`, `Change Password`, `Subscription`, `Invoice`, `Email Notifications`) | Observed |
| Footer `Sign Out` | `/Account/Logout` | — | Terminates session (not clicked) | Partially observed (link only) |

---

## 2. Public Marketing & Authentication Entry Routes

| Route | Page Title | Visible Modules & Key Elements | Access Status |
|---|---|---|---|
| `/` | Public Landing Page | Top nav (`Feature`, `Devices`, `How CallOS Works?`, `Industries`, `Pricing`, `FAQ`, `Blogs`, `Sign In`, `Signup - Its free`), hero positioning, Android compatibility matrix (20 OEMs / 100+ models, Android 10+), ISO 9001:2015 / ISO 27001:2022 / GDPR badges, Play Store link (`com.innovura.callos`) | Observed |
| `/Account/Login` | `Login - CallOS` | Sign-in entry point | Observed |
| `/Account/Register` | — | Sign-up entry point (not submitted) | Partially observed (link only) |
| `/PrivacyPolicy`, `/TermsOfService`, `/PartnerPolicy`, `/delete-account`, `/blogs` | — | Footer legal, account-deletion, and blog links | Partially observed (links only) |

---

## 3. Companion & Non-Web Surfaces

| Surface | Details | Access Status |
|---|---|---|
| Android Companion App (`com.innovura.callos`) | Referenced on public site and `/MobileOnboarding?embed=true`; device/SIM metadata visible in `/Organization/Employees` (`View Details`) | Inaccessible (on-device app not inspected) |
| Backend APIs (`/api/v1/...`, SignalR) | Observed `/api/v1/invoices/{id}/pdf` link and SignalR `404` console error; internal API contracts are outside UI crawl | Unverified |
