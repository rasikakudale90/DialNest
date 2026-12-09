# DialNest Design Tokens

> **STATUS: ON HOLD / PROVISIONAL ONLY (Owner Override — 9 Dec 2026)**  
> Per explicit product-owner instruction, **UI/UX designs and frontend implementation are deferred until the backend is completely built.** The product owner will provide the final UI/UX designs and design tokens at that time. Do **not** implement or lock frontend styling from this file without owner approval.

**Ownership:** Original DialNest-owned design tokens (`packages/design-tokens` / `apps/web/src/styles/tokens.css`).  
**UX Inspiration vs. Differentiation:** Informed by the clean light-mode SaaS density and high legibility observed during CallOS reconnaissance, while establishing DialNest's own brand identity, improved responsive spacing, visible keyboard focus rings, and strict semantic states for AI uncertainty, provenance, and tenant isolation.

---

## 1. Color Palette (Semantic CSS Variables)

### Brand & Accent (DialNest Indigo-Teal Identity — Distinct from CallOS Royal Blue)
- `--dn-brand-primary`: `#1D4ED8` *(Interactive primary CTAs, active nav indicator — accessible >= 4.5:1 with `#FFFFFF` text)*
- `--dn-brand-primary-hover`: `#1E40AF`
- `--dn-brand-primary-soft`: `#EFF6FF` *(Active sidebar item tint, selected row highlight)*
- `--dn-brand-accent`: `#0F766E` *(DialNest teal accent for AI evidence links, verified human badges, and secondary highlights)*
- `--dn-brand-accent-soft`: `#F0FDFA`

### Surfaces & Borders
- `--dn-bg-canvas`: `#F8FAFC` *(App background)*
- `--dn-bg-surface`: `#FFFFFF` *(Cards, drawers, modals, tables, sidebar)*
- `--dn-bg-subtle`: `#F1F5F9` *(Table headers, grouped sections, secondary buttons)*
- `--dn-border-default`: `#E2E8F0` *(1px card and table dividers)*
- `--dn-border-strong`: `#CBD5E1` *(Input borders, interactive outlines)*

### Text Hierarchy
- `--dn-text-primary`: `#0F172A`
- `--dn-text-secondary`: `#475569`
- `--dn-text-muted`: `#64748B`
- `--dn-text-inverse`: `#FFFFFF`

### Semantic Status & AI Trust Tokens
*(Must always pair with an icon or explicit text label—never convey status by color alone, per `NFR-008`.)*
- `--dn-status-success-fg`: `#15803D` / `--dn-status-success-bg`: `#DCFCE7` *(Completed, Verified, Connected, Deal Won)*
- `--dn-status-warning-fg`: `#B45309` / `--dn-status-warning-bg`: `#FEF3C7` *(Pending Review, Uncertain Match, Low AI Confidence, Warm)*
- `--dn-status-danger-fg`: `#B91C1C` / `--dn-status-danger-bg`: `#FEE2E2` *(Failed, Overdue, Missed/Rejected, Revoked Access)*
- `--dn-status-info-fg`: `#0369A1` / `--dn-status-info-bg`: `#E0F2FE` *(Processing, Queued, AI Suggestion Draft)*
- `--dn-status-unavailable-fg`: `#475569` / `--dn-status-unavailable-bg`: `#F1F5F9` *(Missing/Unavailable Data — visually distinct from `0`)*
- `--dn-speaker-agent-bg`: `#EFF6FF` / `--dn-speaker-agent-border`: `#BFDBFE` *(Transcript Agent turn)*
- `--dn-speaker-customer-bg`: `#FFF7ED` / `--dn-speaker-customer-border`: `#FED7AA` *(Transcript Customer turn)*

### Focus & Overlay
- `--dn-focus-ring`: `0 0 0 3px rgba(29, 78, 216, 0.35)` *(Mandatory visible keyboard focus ring)*
- `--dn-backdrop`: `rgba(15, 23, 42, 0.45)` *(Drawer/modal scrim)*

---

## 2. Typography Scale

- **Font Families:**
  - `--dn-font-sans`: `'Inter', system-ui, -apple-system, sans-serif`
  - `--dn-font-mono`: `'JetBrains Mono', ui-monospace, monospace` *(Timestamps, IDs, webhook signatures, connect codes)*
- **Scale & Line Heights:**
  - `--dn-text-xs`: `0.75rem` / `1rem` *(Table sub-labels, badges, timestamps)*
  - `--dn-text-sm`: `0.875rem` / `1.25rem` *(Body copy, table cells, form labels)*
  - `--dn-text-base`: `1rem` / `1.5rem` *(Primary reading text, transcript bubbles)*
  - `--dn-text-lg`: `1.125rem` / `1.75rem` *(Card titles, drawer headers)*
  - `--dn-text-xl`: `1.375rem` / `1.875rem` *(Page `<h1>` header)*
  - `--dn-text-2xl`: `1.75rem` / `2.25rem` *(KPI hero numerals — always `font-variant-numeric: tabular-nums`)*

---

## 3. Spacing, Layout, Radius, Elevation & Breakpoints

- **Spacing Scale (4px base):** `4px` (`1`), `8px` (`2`), `12px` (`3`), `16px` (`4`), `20px` (`5`), `24px` (`6`), `32px` (`8`), `48px` (`12`).
- **Layout Dimensions:**
  - Sidebar width: `248px` expanded / `72px` icon-rail collapsed (auto-collapsed below `1024px` to prevent CallOS's tablet squeeze defect).
  - Top bar height: `64px` desktop (`min-height: 56px` mobile with responsive truncation so org badge never clips).
  - Max content width: `1440px` (`--dn-container-max`).
- **Border Radius:**
  - `--dn-radius-sm`: `6px` *(Buttons, inputs, badges)*
  - `--dn-radius-md`: `10px` *(Nested stat tiles, transcript bubbles)*
  - `--dn-radius-lg`: `12px` *(Cards, modals, data containers)*
  - `--dn-radius-full`: `9999px` *(Status pills, avatars)*
- **Elevation (Shadows):**
  - `--dn-shadow-xs`: `0 1px 2px rgba(15, 23, 42, 0.04)` *(Default card)*
  - `--dn-shadow-md`: `0 4px 12px rgba(15, 23, 42, 0.08)` *(Dropdowns, popovers)*
  - `--dn-shadow-xl`: `-8px 0 24px rgba(15, 23, 42, 0.14)` *(Slide-over Contact Timeline Drawer & Modals)*
- **Breakpoints (Tailwind aligned):**
  - `sm`: `640px` (Mobile up to 639px — single column, drawer sidebar)
  - `md`: `768px` (Tablet — drawer sidebar collapsed by default, 1–2 col cards)
  - `lg`: `1024px` (Small desktop — collapsible sidebar)
  - `xl`: `1280px` (Standard desktop — full 248px sidebar + multi-col workspace)
  - `2xl`: `1536px` (Wide analytical grids)
- **Z-Index Layers:** `base: 0`, `sticky-header: 20`, `sidebar-overlay: 30`, `drawer: 40`, `modal: 50`, `toast: 60`.
- **Motion:** `--dn-duration-fast: 120ms`, `--dn-duration-normal: 200ms`, `--dn-ease-standard: cubic-bezier(0.2, 0, 0, 1)`; honor `prefers-reduced-motion: reduce`.
