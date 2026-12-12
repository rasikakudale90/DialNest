# DialNest Design Tokens
**Reference:** SaaSlu — CRM & Sales Pipeline Admin Dashboard UI (Dribbble)  
**Purpose:** Reproduce the reference's visual language closely while applying it to DialNest's real product workflows.  
**Primary design goal:** **A deliberate, human-designed, non-AI-generic interface.**

> Accuracy note: The eight base colours below are published in the Dribbble reference. `#BEBED9` is sampled from the supplied 640 × 640 screenshot. Layout measurements are estimates from that screenshot, not original CSS values. The exact font family and original CSS gradient stops are not verifiable from the screenshot. Do not present inferred values as source-authentic.

---

## 1. Non-negotiable visual direction

DialNest must feel like a carefully art-directed, established B2B CRM product:

- Light, cool, muted, compact and information-dense.
- Pale lavender-grey workspace, white cards, muted blue/teal sidebar.
- Fine lavender-grey outlines are a defining visual feature.
- Clear hierarchy through typography, alignment, spacing and restrained colour.
- Use colour to communicate data and state, not as decoration.
- Prefer solid surfaces and subtle elevation over glassmorphism.
- Keep gradients limited and purposeful; do not add fashionable gradients merely to make the UI look modern.
- Preserve visual consistency across every owner-facing web screen.
- The Android employee app shares the design language and tokens, but uses mobile-native layouts and navigation.

### Explicitly avoid

- Generic purple-blue AI gradients on every page or card.
- Glowing borders, neon accents, excessive blur or glassmorphism.
- Oversized headings and excessive whitespace that reduce information density.
- Randomly coloured cards, arbitrary gradients and decorative blobs.
- Emoji in place of a coherent icon system.
- Inconsistent corner radii, shadows, icon sizes or spacing.
- Generic dashboard templates that do not reflect DialNest's CRM and call-intelligence workflows.
- Invented metrics, fake charts, fake activity or fabricated AI insights.

## 2. Source palette

These eight values are the reference's published palette. Preserve them exactly.

| Token | Hex | Intended use in DialNest |
|---|---|---|
| `palette.canvas` | `#F5F5FA` | Main application workspace |
| `palette.muted-lavender` | `#8586AF` | Muted outlines, secondary accents, selected-state details |
| `palette.cool-grey` | `#B5C0C8` | Quiet dividers, disabled details, neutral chart support |
| `palette.deep-navy` | `#123553` | Strong headings, dark text accents, navigation details |
| `palette.slate-lavender` | `#70739B` | Secondary text and subdued lavender accents |
| `palette.dark-blue-grey` | `#30414C` | Body text / dark neutral surfaces where contrast permits |
| `palette.copper` | `#BD7945` | Rare warm accent, attention or promotional accent |
| `palette.vivid-blue` | `#2537B9` | Primary action / selected data series accent |

### Screenshot-sampled colour

| Token | Hex | Confidence / use |
|---|---|---|
| `palette.outer-lavender-sampled` | `#BEBED9` | Sampled from the screenshot's outer lavender canvas; use as the reference surround or a restrained shell accent, not as a replacement for the published muted lavender |

Do not silently replace the published palette with Tailwind default blue, indigo, slate or violet values.

## 3. Semantic colour roles & implemented CSS tokens

These tokens reflect the exact values implemented in [tokens.css](file:///e:/DialNest/apps/web/src/styles/tokens.css) and [globals.css](file:///e:/DialNest/apps/web/src/styles/globals.css) for `apps/web` (derived from the SaaSlu reference palette).

```css
:root {
  /* Reference palette */
  --dn-palette-canvas: #F5F5FA;
  --dn-palette-muted-lavender: #8586AF;
  --dn-palette-cool-grey: #B5C0C8;
  --dn-palette-deep-navy: #123553;
  --dn-palette-slate-lavender: #70739B;
  --dn-palette-dark-blue-grey: #30414C;
  --dn-palette-copper: #BD7945;
  --dn-palette-vivid-blue: #2537B9;
  --dn-palette-outer-lavender-sampled: #BEBED9;

  /* Surfaces & borders */
  --dn-color-app-bg: #F5F5FA;
  --dn-color-outer-surround: #BEBED9;
  --dn-color-card: #FFFFFF;
  --dn-color-card-subtle: #F5F5FA;
  --dn-color-sidebar: #477F99;
  --dn-color-sidebar-top: #3F6E8B;
  --dn-color-sidebar-bottom: #386985;
  --dn-color-sidebar-hover: rgb(255 255 255 / 13%);
  --dn-color-sidebar-active: #FFFFFF;
  --dn-color-outline: #8586AF;
  --dn-color-border-card: rgb(133 134 175 / 26%);
  --dn-color-border-card-hover: rgb(133 134 175 / 52%);
  --dn-color-divider: rgb(181 192 200 / 48%);

  /* Text */
  --dn-color-text-primary: #30414C;
  --dn-color-text-strong: #123553;
  --dn-color-text-secondary: #70739B;
  --dn-color-text-on-sidebar: #FFFFFF;
  --dn-color-text-on-sidebar-muted: rgb(255 255 255 / 72%);
  --dn-color-text-disabled: #8586AF;

  /* Actions, semantic states & subtle fills */
  --dn-color-primary: #2537B9;
  --dn-color-primary-hover: #1E2D9B;
  --dn-color-primary-subtle: rgb(37 55 185 / 10%);
  --dn-color-accent-warm: #BD7945;
  --dn-color-chart-teal: #398F91;
  --dn-color-success: #21865B;
  --dn-color-success-subtle: rgb(33 134 91 / 12%);
  --dn-color-warning: #BD7945;
  --dn-color-warning-subtle: rgb(189 121 69 / 14%);
  --dn-color-danger: #C65353;
  --dn-color-danger-subtle: rgb(198 83 83 / 12%);
  --dn-color-info: #477F99;
  --dn-color-info-subtle: rgb(71 127 153 / 12%);
}
```

### Additional implemented colours (components & charts)

Beyond the core CSS variables above, the following exact hex and alpha values are used in `apps/web`:

| Token / Usage | Value | Where used |
|---|---|---|
| Brand mark gold accent | `#F5C563` | Logo badge `D` & onboarding checkmarks (`Sidebar.tsx`, `page.tsx`, `sign-in/page.tsx`) over `rgb(255 255 255 / 18%)` |
| Promo amber start | `#F0A830` | `.dn-sidebar-promo` gradient start (paired with `#BD7945`) |
| Deep chart teal (hover) | `#2F7B7D` | `.dn-btn-gradient:hover` end stop (paired with `#1E2D9B`) |
| Gauge / donut track light | `#E8EAF2`, `#EFEFF7` | Inactive gauge & donut ring tracks (`DashboardCharts.tsx`) |
| Bar inactive track | `rgb(181 192 200 / 45%)` | Non-highlighted bar tracks (`DashboardCharts.tsx`) |
| Chart series palette (`SLICE_COLORS`) | `#2537B9`, `#398F91`, `#BD7945`, `#70739B`, `#21865B` | Multi-series charts & donut slices (`DashboardCharts.tsx`) |
| Modal / drawer backdrop | `rgb(18 53 83 / 35%)`, `rgb(18 53 83 / 40%)` | `Dialog.tsx`, `SlideOverDrawer.tsx`, mobile `Sidebar.tsx` |
| Shell / frame outline | `rgb(133 134 175 / 35%)`, `rgb(133 134 175 / 38%)` | `AppShell.tsx`, `workspaces/page.tsx`, `page.tsx`, `sign-in/page.tsx` |
| Badge borders | `rgb(37 55 185 / 24%)` (primary), `rgb(33 134 91 / 28%)` (success), `rgb(189 121 69 / 30%)` (warning), `rgb(198 83 83 / 28%)` (danger), `rgb(71 127 153 / 28%)` (info) | `Badge.tsx` |
| Alert & toast borders | `rgb(198 83 83 / 35%)`–`45%` (error), `rgb(33 134 91 / 40%)` (success), `rgb(189 121 69 / 35%)` (warning) | `StatePanels.tsx`, `Toast.tsx`, `calls/[id]/page.tsx`, `sign-in/page.tsx` |
| Hover & interactive tints | `rgb(71 127 153 / 6%)` (table row), `rgb(71 127 153 / 8%–9%)` (card spotlight), `rgb(133 134 175 / 12%)` (ghost btn), `rgb(133 134 175 / 16%)` (inactive tab) | `DataTable.tsx`, `Card.tsx`, `InteractiveCard.tsx`, `Button.tsx`, `Tabs.tsx` |

**Implementation note:** Sidebar teals (`#3F6E8B`, `#477F99`, `#386985`), chart teals (`#398F91`, `#2F7B7D`), brand gold (`#F5C563`, `#F0A830`), success green (`#21865B`), and danger red (`#C65353`) are DialNest implementation values extending the eight published SaaSlu palette colours.

### Colour usage rules

- Keep the workspace very light. Do not tint every card.
- White is the default card surface.
- Use the muted lavender for fine outlines and subtle emphasis, not large blocks of text.
- Use vivid blue sparingly for primary actions, active chart series and selected states.
- Copper is a rare accent, not a second primary colour.
- Use semantic status colours consistently. Never use colour alone to communicate status; include text or an icon.
- Maintain WCAG AA text contrast for normal text and controls. Where a reference shade fails contrast, preserve the visual family but adjust the semantic text shade.

## 4. Gradients

### What is actually supported by the reference

The screenshot is predominantly composed of solid surfaces. The prominent colour transitions are visible in data visualisations: chart lines, translucent area fills, gauges and segmented charts. The screenshot does not support a claim that the whole application uses a large background gradient.

### Rules

1. Do not create a global page gradient.
2. Do not apply a gradient to every card, button or navigation item.
3. Keep cards white and the workspace pale.
4. Recreate chart fills with low-opacity area fills under their corresponding chart lines.
5. Use gradients only where inspection of the original asset/source confirms them.
6. Do not invent exact gradient stop positions or claim that a CSS gradient is pixel-identical to the reference.

### Implemented CSS gradients & shimmer (`globals.css`)

```css
/* Sidebar & teal button surface */
.dn-sidebar-surface,
.dn-btn-teal {
  background: linear-gradient(
    180deg,
    var(--dn-color-sidebar-top) 0%,    /* #3F6E8B */
    var(--dn-color-sidebar) 48%,       /* #477F99 (55% on .dn-btn-teal) */
    var(--dn-color-sidebar-bottom) 100% /* #386985 */
  );
}

/* Warm promo badge/card */
.dn-sidebar-promo {
  background: linear-gradient(135deg, #F0A830 0%, #BD7945 100%);
}

/* Primary action gradient */
.dn-btn-gradient {
  background: linear-gradient(135deg, #2537B9 0%, #398F91 100%);
}
.dn-btn-gradient:hover {
  background: linear-gradient(135deg, #1E2D9B 0%, #2F7B7D 100%);
}

/* Chart area fill */
.dn-chart-area {
  background: linear-gradient(
    180deg,
    rgb(37 55 185 / 16%) 0%,
    rgb(37 55 185 / 5%) 58%,
    rgb(37 55 185 / 0%) 100%
  );
}

/* Palette-aware loading shimmer (static rgb(190 190 217 / 28%) under reduced-motion) */
.dn-shimmer {
  background: linear-gradient(
    90deg,
    rgb(190 190 217 / 28%) 20%,
    rgb(71 127 153 / 14%) 45%,
    rgb(255 255 255 / 88%) 60%,
    rgb(190 190 217 / 28%) 85%
  );
}
```

## 5. Typography

### Visual characteristics observed

- Clean contemporary sans-serif.
- Compact labels and table content.
- Dark, clearly weighted page and card headings.
- Bold metric values with strong numerical hierarchy.
- Muted secondary labels and helper text.
- Limited number of font sizes and weights.

### Font decision (implemented in `apps/web`)

`apps/web` uses **Plus Jakarta Sans** for UI/body text (`13.5px` base, `line-height: 1.45`) and **JetBrains Mono** for monospace values/code, defined in [tokens.css](file:///e:/DialNest/apps/web/src/styles/tokens.css#L52-L53):

```css
--dn-font-sans: var(--font-plus-jakarta, "Plus Jakarta Sans"), ui-sans-serif,
  system-ui, -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif;
--dn-font-mono: var(--font-jetbrains-mono, "JetBrains Mono"), ui-monospace,
  monospace;
```

### Type scale — initial implementation targets

| Token | Size | Weight | Use |
|---|---:|---:|---|
| `type.page-title` | 20–22 px | 600 | Page title |
| `type.section-title` | 14–16 px | 600 | Card/section heading |
| `type.metric-value` | 23–28 px | 700 | KPI values |
| `type.body` | 13–14 px | 400 | Main body |
| `type.table` | 12–13 px | 400–500 | Tables |
| `type.label` | 10–11 px | 500–600 | Metric labels, chart labels |
| `type.caption` | 10–11 px | 400 | Metadata and helper text |

Use tabular numerals for KPIs, amounts, dates and table metrics. Avoid excessive uppercase text. Use sentence case for navigation and headings unless the reference clearly uses another treatment.

## 6. Spacing and sizing

The values below are starting estimates from the screenshot. Use a consistent 4 px base scale and tune after implementing the first reference-matched screen.

| Token | Implemented value |
|---|---|
| `space.1` | `4px` |
| `space.2` | `8px` |
| `space.3` | `12px` |
| `space.4` | `16px` |
| `space.5` | `20px` |
| `space.6` | `24px` |
| `space.8` | `32px` |
| `--dn-page-padding` | `18px` |
| `--dn-card-gap` | `12px` |
| `--dn-card-padding` | `16px` |
| `--dn-header-height` | `52px` |
| `--dn-sidebar-width` | `224px` |
| `--dn-sidebar-collapsed-width` | `68px` |

Keep alignment precise. Reuse the same spacing values across screens. Avoid arbitrary one-off margins.

## 7. Borders, radii and elevation

The thin muted-lavender outline is a key part of the reference. It must not be removed or replaced by shadow-only cards.

| Token | Implemented value |
|---|---|
| `border.width` | `1px` |
| `--dn-color-border-card` | `rgb(133 134 175 / 26%)` |
| `--dn-color-border-card-hover` | `rgb(133 134 175 / 52%)` |
| `--dn-color-divider` | `rgb(181 192 200 / 48%)` |
| `--dn-radius-card` | `13px` |
| `--dn-radius-control` | `7px` |
| `--dn-radius-pill` | `999px` |
| `--dn-shadow-card` | `0 2px 8px rgb(18 53 83 / 4%)` |
| `--dn-shadow-popover` | `0 8px 24px rgb(18 53 83 / 10%)` |
| `shadow.card-hover` | `0 8px 22px rgb(18 53 83 / 9%)` |
| `shadow.btn-teal-hover` | `0 6px 16px rgb(63 110 139 / 28%)` |
| `--dn-motion-fast` / `normal` / `panel` / `section` | `120ms` / `180ms` / `220ms` / `300ms` |

Implemented CSS (`tokens.css` & `globals.css`):

```css
.dn-card {
  background-color: var(--dn-color-card);
  border: 1px solid var(--dn-color-border-card);
  border-radius: var(--dn-radius-card);
  box-shadow: var(--dn-shadow-card);
}
```

## 8. Core component styling

### App shell and sidebar
- Keep the sidebar visually distinct with the muted blue/teal treatment.
- Use compact icon-plus-label navigation.
- Group navigation into meaningful sections.
- Active item: light/white background, rounded corners, dark readable label.
- Keep icon stroke, size and alignment consistent.
- Do not overfill the sidebar with every possible route; use role-aware navigation.

### Header
- Compact horizontal header.
- Search and breadcrumbs should not dominate.
- Keep utility icons small and consistently spaced.
- Account/profile controls aligned at the far edge.

### KPI cards
- White surface, thin outline, compact padding.
- Small label, prominent value, small delta/context.
- Mini chart only when backed by real data.
- Keep card heights consistent within a row.

### Charts
- Use a restrained, repeatable series palette.
- Always include meaningful legends, labels and accessible tooltips.
- Use subtle gridlines and low-opacity area fills.
- Avoid rainbow charts unless categories genuinely need distinct colours.
- Do not fabricate data to fill empty states.

### Tables
- Compact but readable rows.
- Clear column hierarchy and aligned numeric values.
- Thin separators rather than heavy grid borders.
- Muted metadata; strong emphasis only for key values.
- Provide loading, empty, error and pagination states.

### Buttons and controls
- Primary action uses the vivid blue family.
- Secondary actions use white/light surfaces and fine borders.
- Keep button heights and radii consistent.
- Focus, hover, pressed, disabled and loading states must be designed.
- Avoid gradient buttons and oversized pill controls unless the reference uses them.

### Forms
- White/light input surface, fine outline, clear label.
- Consistent control height, radius and focus ring.
- Validation text must be readable and placed consistently.
- Do not use placeholder text as the only field label.

## 9. DialNest web application mapping

The business-owner web application should use the reference's dashboard language while representing actual DialNest capabilities. Build screens only for approved SRS requirements.

Suggested mapping:
- Overview: owner KPIs, lead funnel, call activity, team activity and recent changes.
- CRM: leads, contacts, companies, customer detail and ownership.
- Pipeline: stages, opportunities, deal values and conversion.
- Calls: call records, recording availability/status, transcript and call details.
- AI insights: summaries, evidence-linked observations, recommendations and review status.
- Tasks and follow-ups: assignments, due dates, reminders and completion.
- Team: employees, roles, assignments and permitted performance views.
- Analytics: filters, date ranges, reports and export where specified.
- Settings: organization, integrations, permissions, retention and configuration.

Do not add template-only features that DialNest does not require. Do not hide required DialNest functionality merely because it is absent from the reference.

## 10. Android employee application

The Android application (`apps/android`) uses the **exact same design tokens** as `apps/web`—sharing:
- Palette and semantic colour roles.
- Typography family (`Plus Jakarta Sans` + `JetBrains Mono`) and tabular numerals for metrics/durations.
- Border (`1.dp` `#8586AF` at `26%` alpha), radius (`13.dp` cards, `7.dp` controls, pill badges), and icon language.
- Button and form appearance.
- Status and chart colour meanings.

It must not copy the desktop layout literally. Use mobile-first navigation (bottom nav bar, bottom sheets, touch-sized controls), concise task flows, and responsive information hierarchy. Only expose employee-authorized data and actions.

### Jetpack Compose / Material 3 token mapping

```kotlin
// Surfaces & Borders
val AppBackground     = Color(0xFFF5F5FA) // --dn-color-app-bg
val OuterSurround     = Color(0xFFBEBED9) // --dn-color-outer-surround
val CardSurface       = Color(0xFFFFFFFF) // --dn-color-card
val HeaderTeal        = Color(0xFF477F99) // --dn-color-sidebar (top #3F6E8B -> bottom #386985)
val OutlineLavender   = Color(0xFF8586AF) // --dn-color-outline (Card border: 26% alpha, 1.dp)
val DividerCoolGrey   = Color(0x7AB5C0C8) // --dn-color-divider (48% alpha)

// Text
val TextPrimary       = Color(0xFF30414C) // --dn-color-text-primary
val TextStrong        = Color(0xFF123553) // --dn-color-text-strong
val TextSecondary     = Color(0xFF70739B) // --dn-color-text-secondary
val TextDisabled      = Color(0xFF8586AF) // --dn-color-text-disabled

// Actions, Brand & Semantic
val PrimaryBlue       = Color(0xFF2537B9) // --dn-color-primary (Pressed/Hover: #1E2D9B)
val ChartTeal         = Color(0xFF398F91) // --dn-color-chart-teal
val CopperAccent      = Color(0xFFBD7945) // --dn-color-accent-warm / warning
val BrandGold         = Color(0xFFF5C563) // Brand mark / checkmarks
val SuccessGreen      = Color(0xFF21865B) // --dn-color-success
val DangerRed         = Color(0xFFC65353) // --dn-color-danger
val InfoTeal          = Color(0xFF477F99) // --dn-color-info

// Radii & Spacing
val RadiusCard        = 13.dp
val RadiusControl     = 7.dp
val PagePadding       = 18.dp
val CardPadding       = 16.dp
val CardGap           = 12.dp
```

## 11. Responsive behaviour

- Desktop: preserve the reference's sidebar plus multi-column dashboard composition.
- Tablet: reduce columns and collapse the right rail below primary content when needed.
- Mobile web: use a compact navigation pattern and single-column cards.
- Avoid horizontal overflow in tables; use responsive columns or a deliberate scroll container.
- Do not shrink desktop content until it becomes unreadable.

Exact breakpoints should follow the existing project conventions. If none exist, propose and document them before implementation rather than scattering arbitrary media queries.

## 12. Accessibility and interaction states

Every component must define:
- Default
- Hover
- Focus-visible
- Active/pressed
- Disabled
- Loading
- Error
- Empty, where relevant

Requirements:
- Keyboard navigation and visible focus.
- Accessible names for icon-only buttons.
- Sufficient text and control contrast.
- Do not rely on colour alone for statuses or charts.
- Respect reduced-motion preferences.
- Use motion sparingly; avoid distracting animated backgrounds.

## 13. Strict Antigravity implementation rules

1. Read the latest approved DialNest SRS and `AGENTS.md` before implementation.
2. Treat this file as the visual source of truth for the shared design language.
3. Build reusable design tokens and components before duplicating page-specific styles.
4. Use the exact published palette hex values. Do not casually substitute colours.
5. Preserve the muted lavender outline treatment across cards, panels and relevant containers.
6. Do not invent exact font or gradient provenance. Verify from source assets when possible; otherwise use the documented fallback/approximation.
7. Do not introduce generic AI-dashboard patterns that conflict with this reference.
8. Do not use fake metrics, fake records or fabricated AI analysis in production UI.
9. Use real backend data and proper loading, empty, error and permission states.
10. Maintain role-based access and tenant isolation in the backend; UI hiding is not authorization.
11. Keep web and Android visual language consistent while respecting platform-specific interaction patterns.
12. Do not redesign unrelated screens or alter approved business logic without approval.
13. After implementation, capture screenshots at the same approximate viewport as the reference and compare layout, colour, density, borders, typography and spacing.
14. Report what is matched, what is approximate, what could not be verified and which tests were run.

## 14. Visual acceptance checklist

A screen is not considered reference-matched until:

- [ ] Main canvas is pale cool lavender-grey, not generic white.
- [ ] Cards are predominantly white with fine muted-lavender outlines.
- [ ] Sidebar has the muted blue/teal character and compact navigation.
- [ ] Typography is compact, consistent and hierarchy-driven.
- [ ] KPI values, labels and metadata follow a consistent scale.
- [ ] Card gaps, padding and radii are consistent.
- [ ] Shadows are subtle and do not replace borders.
- [ ] Gradients are restrained and used only where justified.
- [ ] Charts use a coherent, limited palette and real data.
- [ ] The page has the reference's information density and alignment.
- [ ] Responsive states remain deliberate rather than merely compressed.
- [ ] The result does not look like a generic AI-generated SaaS dashboard.

## 15. Known uncertainties

The supplied screenshot is 640 × 640 pixels. It supports visual sampling and layout estimation, but not exact recovery of the original source CSS.

Still requiring source/demo verification:
- Exact font family and font files.
- Exact gradient definitions, directions, stops and opacities.
- Exact sidebar background hex.
- Original border opacity and shadow CSS.
- Exact spacing, breakpoints and component dimensions.
- Full dark-mode token values.

When the original React/Tailwind template source or higher-resolution screenshots become available, inspect them and update this file with measured values. Preserve the distinction between verified source values and implementation estimates.
