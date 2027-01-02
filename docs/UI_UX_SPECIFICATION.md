# Interface specification and wireframes

Phase 4.2A concepts. Each row reads in visual and keyboard order. A vertical divider in a description denotes adjacent regions conceptually. P1 and P2 surfaces remain hidden until their [delivery gates](PRODUCT_IMPLEMENTATION_ROADMAP.md) pass.

## Page wireframes

| Screen | Desktop arrangement | Mobile arrangement | Main action and exceptional state |
|---|---|---|---|
| 1. Home | Wordmark and navigation above tagline beside clearly synthetic preview. Below, solution paths, reporting steps, privacy, FAQ and footer | Menu, headline, CTA, preview, single-column solution links and accordion | Explore business reporting. Show registration only when functional. Label personal and AI plans |
| 2. Login and registration | Narrow form beside brief data-handling explanation. Email, password reveal, registration confirmation and 15–128 character hint | Wordmark, heading, stacked fields, full-width submit and switch form link | Sign in or register. Permit paste and password managers. Focus error summary. No unsupported reset link |
| 3. Workspace selection | Account header, accessible businesses with role and currency, creation action. Future Personal tile separated | Full-width context buttons followed by create action | Choose scope. No memberships leads to create or request access. Unresolved role cannot enable writes |
| 4. Business onboarding | Stepper above name and currency, period name and dates, statement type, review summary | Step count, one form per view, sticky continuation with safe area | Confirm details before first draft. Duplicate dates link back to fields. Resume from saved progress |
| 5. Business overview | Context and freshness, attention strip, four KPIs, paired comparison bars beside margin table, cash bridge and source drawer | Actions first when incomplete, compact metric pairs or rows, comparison table, source detail screen | Inspect evidence or resume review. Partial approvals reveal only supported cards |
| 6. Personal overview, P1 | Month and currency, cash and surplus, spending by category beside budget progress, upcoming bills, savings, debt and net worth | One summary, add event, limits, next bills, expandable balances and goal list | Record expense. No accounts leads to opening setup. Missing valuations show partial coverage |
| 7. Statement entry | Breadcrumb and version, grouped account table with code, state, amount and notes, side totals and findings, action row | Account sections, decimal keyboard, separate totals and sticky save/validate actions | Save, validate, submit. Read-only submitted view. On conflict show changed version before resuming |
| 8. Analysis | Current and prior filters, six metric categories, current/previous/change table, accessible two-period chart, formula and source drawer | Period selectors, category dropdown, expandable metric rows and source links | Compare. Explain ineligible periods, unavailable inputs and undefined ratios separately |
| 9. Document review, P1/P2 | Authorized upload, processing status, source page beside extracted fields, confidence and duplicate flags | File picker, page/field switch, review queue and explicit confirmation | Confirm draft only after review. Quarantine failures and remove inaccessible previews |
| 10. Assistant, P2 | Scope and date banner, question history, answer with inline source references, evidence panel and tool activity | Persistent scope, conversation, expandable evidence, bottom composer | Ask a question. Cancel pending work. Refuse unsupported actions or explain gaps without fabricated results |

## Composition and interaction

Reuse FintrixLogo, ThemeToggle, PageHeader, Card, FinancialMetricCard, Button, Input, Badge, LoadingIndicator, EmptyState and ErrorState. Proposed additions include ContextSelector, EvidencePanel, FindingsTable, PeriodComparison, StatusSummary and ConfirmationDialog. Keep financial logic on the server.

- Dashboard lead cards show revenue, net profit, closing cash and operating cash flow. Show gross and operating profit with margins beneath. Compare like units with labelled bars and a data table. Avoid a line through absent periods. Use the [KPI dictionary](DASHBOARD_KPI_DICTIONARY.md).
- Entry table supports account search by name or code, explicit N/A with reason, inline validation and navigation from findings. Save progress shows the last confirmed version. Confirm consequential actions with business, period, revision and result. Rejection and reopening require reasons.
- Reconciliation uses expected, actual and signed difference columns with rule and affected account links. Reviewers inspect submitted revisions and a selected batch together. Audit view filters by statement within a period and displays actor ID, time, action and reason where available.
- Personal budget bars show actual and plan amounts as text. An overrun can exceed 100%. Zero plan uses a money difference without a percentage. Distinguish scheduled and settled events.

## Shared state contract

| State | Presentation and recovery |
|---|---|
| Loading | Stable skeletons and polite status announcement. Disable duplicate submits. No zero placeholders |
| Empty | Explain missing prerequisite and offer the next permitted action. A viewer sees guidance instead of creation |
| Missing or undefined | Preserve server reason. Link to the missing source when allowed. Keep explicit exclusions and reported zero distinct |
| Request error | Safe feedback and retry for reads. Check latest server state before retrying uncertain writes |
| Permission denied | Clear data on access loss. Handle 401 by reauthentication, 403 by permission guidance and 404 without revealing another workspace |
| Stale or changed | Show last successful retrieval and refresh action for the same scope. Replace analytical figures together. Never retain data across workspace changes |
| Form error | Link summary to labelled fields, preserve authorized edits, announce changes and avoid colour-only cues |

## Review of the Phase 4.1 preview

The [gallery](../frontend/src/features/preview/Preview.tsx) and saved Edge captures show a clear wordmark, legible status icons and strong heading contrast. The dark footer's white rectangle attracts attention, eight full-width phone cards take several scrolls and currency labels compete with compact values.

- Keep the canonical footer lockup unchanged. First test a quieter, consistently padded light footer strip with deliberate alignment. Consider an approved reversed footer asset later. Do not recolour the SVG.
- On phones show the two decision-critical metrics first, then compact label/value rows with an expand control. Fall back to one column for long amounts or translated labels. No ellipsis on money. Offer exact values wherever displays are rounded.
- Keep Plus Jakarta Sans headings, Inter tabular amounts and JetBrains Mono for technical IDs. Right-align numerical columns, align decimal places within units and ease tight tracking on long numbers. Keep currency explicit and separate percentage points from percent.
- Preserve [semantic tokens](../frontend/src/styles/theme.css), original aspect ratios, 8px rhythm, light/dark/system choice and Fintrix by Ceytrix footer. Avoid repeating the gallery artwork on operational pages.

## Verification plan

At 375, 768, 1366 and 1920 CSS pixels test both themes, long translated strings, large negative values, loading and error transitions. At tablet width collapse the sidebar, use two cards per row and move detail panels below tables. Check reflow at 320 CSS pixels and zoom. Local table scrolling must retain headers and never scroll the whole page sideways.

Target WCAG 2.2 AA. Include skip links, visible focus, landmarks, descriptive headings, accessible names for icons, 44px primary targets, reduced motion and text alternatives to graphs. Tab follows reading order. Enter or Space activates controls, Escape closes overlays and focus returns to the opener. Test keyboard-only completion and a screen reader. Keep sticky controls clear of focused inputs and the mobile keyboard.
