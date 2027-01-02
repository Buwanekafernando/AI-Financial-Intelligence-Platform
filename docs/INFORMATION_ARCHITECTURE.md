# Information architecture

Phase 4.2A proposal. These are screen names, not implemented routes. The [current frontend](../frontend/src/app/App.tsx) exposes the root, development preview and unknown-route fallback. Use the [capability matrix](BACKEND_CAPABILITY_GAP_ANALYSIS.md) to gate releases.

## Public and account surfaces

| Destination | Information hierarchy and next step |
|---|---|
| Home | Purpose, illustrative preview, business and planned personal paths, how reporting works, data handling, FAQ, registration |
| Business solutions | Statements → review → approved analysis. Offer account creation once usable |
| Personal solutions | Explain planned budgeting and goals. No active personal signup or bank link |
| Features | Separate implemented backend, released UI and proposed intelligence. Link to relevant explanations |
| About | Fintrix by Ceytrix, audience, scope and limitations |
| Privacy and security | Data collected, purpose, access, retention, deletion/contact process and verified protections. Require policy review before publication |
| Login and registration | Email, password, validation, switch forms, supported next action |
| Account recovery | Future request, generic acknowledgment, expiring single-use reset, sign in. Omit dead links |
| Workspace selection | Signed-in business memberships, create business, future independent Personal context |
| Business onboarding | Business → period → first statement → review → overview |
| Personal onboarding | Future currency → accounts and opening positions → categories → first monthly plan |

Keep public navigation to Solutions, Features, About and account actions. Put privacy and security in the footer and near registration. Workspace selection and both onboarding flows require authentication.

## Business workspace

Global header holds business, period, currency, theme and profile. Business-level pages work without a period. Use breadcrumbs for nested statements. Top-level navigation grows by section only when usable.

| Group | P0 destinations | Later children within the group |
|---|---|---|
| Overview | Executive overview and next action | Budget variance, due items and evidence-backed insights |
| Reporting | Periods, statements, reconciliation, approvals | Documents and export jobs |
| Analysis | Ratios, historical comparisons | Forecasts, anomalies, scenarios and AI summaries |
| Manage | Business switch/create, team, audit history, settings | Mapping and retention policies |
| Operations, P1 | Hidden | Transactions, sales and revenue, expenses, cash management, receivables, payables and budgets |

Revision history belongs inside a statement. Group the three statement kinds into tabs. Use an approval queue for managers and inline submission status for preparers. Audit links require manager permission. Team links can be read by members. Use contextual assistant access only after authorization and evidence support. Put exports next to the report being exported. Avoid multiple sidebar entries for one task.

## Personal workspace, future

| Group | Destinations |
|---|---|
| Overview | Monthly dashboard, reminders and outstanding actions |
| Money | Cash and bank accounts, income, daily expenses, transfers and categories |
| Plan | Monthly budgets, planned versus actual, discretionary limits, recurring payments, bills, subscriptions and savings goals |
| Wealth and debt | Borrowed loans, money lent, repayments, investments, assets, liabilities and net worth |
| Review | Personal reports and a separately scoped assistant |

Keep one active workspace. Switching replaces navigation, clears private state and returns focus to the new context heading. For unsaved changes offer save when authorized, discard or stay. Never show an old tenant behind a loading overlay. Do not prefetch a second workspace.

## Language and progressive disclosure

| First label | Optional technical explanation |
|---|---|
| Money owed to you | Trade receivables at the reporting date. Invoice timing needs a separate record |
| Money you owe suppliers | Trade payables, distinct from loans |
| Check differences | Reconciliation of reported and calculated amounts |
| Cash at period end | Approved cash and equivalents at the closing date |
| Profit on each 100 of revenue | Net profit margin, including financing and tax |
| Previous versions | Immutable revisions and current approval |

Expose precise account codes and formulas on demand. Preserve terminology across mobile and desktop. Use a compact drawer on small screens and restore focus to its opener on close. No planned destination is a clickable placeholder.
