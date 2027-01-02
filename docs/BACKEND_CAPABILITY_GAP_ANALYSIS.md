# Backend capability and gap analysis

Evidence at 53a30e3, static repository review only. The [routers](../backend/app/routers), [schemas](../backend/app/schemas), [business models](../backend/app/db/models.py), [financial tables](../backend/app/db/schema_v1.py), [services](../backend/app/services) and [financial rules](../backend/app/financial) define the current contract. The [frontend](../frontend/README.md) provides the visual foundation only. No customer data, running database or remote service was inspected.

Four identity, membership, business and period tables plus account definitions, statements, line items, validation findings and audit events support 43 HTTP operations including root, health and the simplified calculator. There is no journal, personal ledger, document store, budget, forecast or assistant model. See [database boundaries](database-design.md) and [known limitations](technical-debt.md).

## Classification and legend

- A = available backend building block. B = complete via frontend integration with current services. C = partial, backend enhancement needed for stated objective. D = new domain service. E = future AI/ML. Static content is B with no API dependency. No row claims a shipped product screen.
- Paths below are relative to /api/v1 except site root. BIZ = /businesses/{business_id}, P = BIZ/periods/{period_id}, S = P/statements, R = S/{statement_id}. G = GET, + = POST, ~ = PATCH, − = DELETE. Expand suffixes under the indicated resource. Existing operations only appear in the current column. The proposed column describes missing endpoint responsibilities without reserving URL names. A dash means none.
- U = public, I = authenticated user, M = any business member, W = owner/admin/analyst, H = owner/admin, O = owner. F = future personal owner only. Future role choices are proposals. Always verify business and child scope. Read and write permissions are separate. Every row depends on the scope and data shown, plus named prerequisites.
- P0 = first business workflow, P1 = operational or personal extension, P2 = intelligence. P0 enhancements may have a documented fallback. No proposed endpoint is currently callable.

## Platform, discovery and identity

| Class / priority | Interface and objective | Required data and current operations | Proposed endpoint need | Permission, validation and dependency |
|---|---|---|---|---|
| A P0 | Diagnose liveness | G site root / and G /health | — | U, liveness only |
| A P0 | Preserve simplified calculation | Five inputs, + /financial/calculate | — | U, existing schema, isolated from approved reports |
| B P0 | Home, business solutions, features and About explain scope | Reviewed content and labelled examples, no API | — | U, verify feature status and brand |
| B P0 | Personal solution preview | Planned content only | — | U, no active account integration |
| B P0 | Privacy and security disclosure | Reviewed policies and limitations, no API | — | U, publication depends on policy decisions |
| B P0 | Register and sign in | Email/password, + /auth/register and + /auth/login | — | U, validate email and 15–128 characters. Registration returns user, login issues token |
| B P0 | Profile, expiration and local logout | Bearer token, G /auth/me | — | I, memory only, clear session on expiry. Local logout cannot revoke a token |
| C P0 | Invalidate sessions before customer release | Existing login only | Issue/revoke managed sessions | I, expiry, rotation and replay controls, security review |
| D P0 | Recover account before public release | No recovery mechanism | Request and consume single-use reset | U with verified channel, generic response, throttling, expiry and session invalidation |
| B P0 | Select business workspace | G /businesses, G /auth/me, G BIZ/members | — | I then M, page through links to match current user. No inferred role |
| C P1 | Unified personal/business choice | Business list only | List authorized contexts and caller role | I, requires personal ownership. Never expose amounts in chooser |
| B P0 | Local appearance settings | Light, dark and system preference, no API | — | U, allowlisted local choice only |

## Business reporting

| Class / priority | Interface and objective | Required data and current operations | Proposed endpoint need | Permission, validation and dependency |
|---|---|---|---|---|
| B P0 | Onboard, select and configure business | Name/currency, G + /businesses, G ~ BIZ | — | I create, M read, H edit, LKR default. Allow LKR/USD/EUR/GBP/INR, freeze after first statement |
| B P0 | Team and access | G + BIZ/members, ~ − BIZ/members/{membership_id} | — | M read, H manage nonowners, O owner changes. Existing user email, last owner protected |
| C P1 | Identify people in review queues | Member links expose IDs and roles | Authorized display labels | M within policy, avoid public directory |
| B P0 | Set period dates and name | G + BIZ/periods, G ~ P | — | M read, W write, inclusive dates, no exact duplicate, date freeze |
| B P0 | Close or reopen | + P/close, + P/reopen | — | H close after pending work resolved, O reopen with reason |
| A P0 | Discover account rules | G BIZ/financial-accounts and G BIZ/financial-accounts/{code} | — | M, use version, kind, required, signed and allow_na flags |
| B P0 | Create and inspect income, balance or cash flow | G + S, G ~ R, notes and totals | — | M read, W create/edit open drafts, unique codes and current version on edit |
| B P0 | Manage lines | G + R/lines, ~ − R/lines/{line_id} | — | M read, W mutate, version query, decimal string and permitted exclusions |
| B P0 | Reconcile and review | + R/validate, G R/validation-results | — | W validate open draft/submitted, M read, group findings by version and run |
| C P0 | Prove clean run and show current alert totals | Saved findings only | Latest run outcome including clean runs | M, bind version and counterpart evidence. Fallback shows known findings only |
| B P0 | Submit and decide | + R/submit, + R/approve, + R/reject, + S/approve-batch | — | W submit version, H decide, reason for rejection, atomic 2–3 distinct submitted items |
| B P0 | Correct prior figures | G + R/revisions | — | M history, W copy latest eligible record, retain immutable lineage |
| B P0 | Inspect financial audit | G P/audit-events, G R/audit-events | — | H, scoped actor IDs, action, time and reason. No claim of full draft diffs |
| A P0 | Resolve approved metrics | G P/financial-ratios and G P/financial-ratios/{code} | — | M, versioned snapshot and explicit metric status |
| B P0 | Ratios, historical comparison and on-screen reports | Above snapshot, G P/financial-comparisons?previous_period_id=… and G R | — | M, same frequency and nonoverlap for changes, preserve reasons |
| B P0 | Executive overview, quick actions and completion | G S, G R, ratios, comparisons and findings | — | M, gate actions by role. Pin revisions and separate live work from reporting |
| C P1 | Atomic summary, timestamp and longer trends | Two-period analytical reads only | Summary and series with period-to-revision manifest | M, shared lock and comparable periods. Preserve gaps |
| C P1 | Export approved report | Existing scoped detail and metric reads | Request, retrieve and expire export | Proposed H, reauthorize download, pin evidence, guard spreadsheet formulas |

## Business operations and intelligence

All P1 write roles here are proposed. Closed-period rules and reconciliation are prerequisites for journal integration. Until then the available approved aggregates support reporting only.

| Class / priority | Interface and objective | Required data and current operations | Proposed endpoint need | Permission, validation and dependency |
|---|---|---|---|---|
| D P1 | Record or reverse transactions | No ledger | Journal entries, postings and reversals | W, balanced postings, idempotency and account mapping |
| D P1 | Track sales and revenue | G R shows aggregate revenue only | Customers, sales, invoices and credits | W, unique references and recognition rules, journal |
| D P1 | Manage expenses | G R shows statement categories only | Vendor bills, purchases and categories | W, deduplicate receipts and settlements, journal |
| D P1 | Manage cash movements | G R shows closing cash and period flows | Accounts, transfers, reconciliation and dated balances | W, pair transfers, reconcile opening plus events, no implied bank feed |
| D P1 | Collect receivables | G R shows BS_RECEIVABLES only | Open invoices, aging and receipt allocations | W, cap allocations and handle credits, sales ledger |
| D P1 | Settle payables | G R shows BS_PAYABLES only | Open bills, due dates and payment matching | W, prevent duplicate settlement, expense ledger |
| D P1 | Budget versus actual | Actuals via G R | Versioned plans, approval and variance | W prepare, H approve, align currency, period, categories and baseline |
| D P1 | Store and review documents | Line source labels only | Upload, quarantine, retrieve and delete evidence | W upload, scoped reviewers, file policy and retention |
| E P2 | Extract structured lines | No extraction API | Extraction job and field review | W confirm draft, H approval separate, depends on document storage |
| E P2 | Suggest expense classes | No labelled transaction API | Ranked suggestions and corrections | W confirm, taxonomy and consented examples |
| E P2 | Forecast revenue and expenses | Approved comparisons insufficient alone | As-of history, forecast runs and intervals | M read, H initiate, chronological evaluation |
| E P2 | Triage anomalies | Validation findings are deterministic | Score, explain and resolve candidates | W triage, history and feedback, no automatic correction |
| E P2 | Explain executive results | G P/financial-ratios and G R supply evidence | Cited summary generation | M, verified numbers and periods only |
| E P2 | Search evidence with RAG | No document index | Scoped retrieval and citation lookup | M plus source access, prefilter and recheck each hit |
| E P2 | Ask an assistant or invoke tools | No conversation service | Conversation and read-only tool gateway | M, per-call authorization, allowlist, audit and injection tests |
| E P2 | Compare what-if assumptions | No simulation model | Deterministic scenario runs and optional narrative | M, version assumptions, isolate outputs from actuals |

## Personal domain

No personal API exists. All rows require an authenticated personal ownership check independent of business membership.

| Class / priority | Interface and objective | Required data and current operations | Proposed endpoint need | Permission, validation and dependency |
|---|---|---|---|---|
| D P1 | Personal onboarding and settings | Owner, currency, locale, none | Create and read personal scope | F, unique owner, no household sharing by default |
| D P1 | Cash and bank accounts | Opening balance and date, none | Accounts and reconciliation | F, consistent currency, no implied connectivity |
| D P1 | Income, daily expenses and transfers | Dated categorized events, none | Post, split, match and reverse | F, balance postings, unique replay key, paired transfers |
| D P1 | Monthly budget, limits and planned versus actual | Category, cap and period, none | Budget and spending summaries | F, separate plans from actuals, zero-plan policy |
| D P1 | Bills, subscriptions, recurring payments and reminders | Cadence, timezone, due date and channel, none | Schedule, occurrences, matching and notifications | F, opt in, one reminder per policy and occurrence, no auto-payment |
| D P1 | Savings goals | Target, deadline and allocations, none | Goals and contributions | F, no duplicate expense on transfer |
| D P1 | Borrowing, lending and repayment | Direction, outstanding principal, rate and schedule, none | Contracts and payment splits | F, distinguish interest and fees, reconcile principal |
| D P1 | Investments, assets, liabilities and net worth | Holdings, debt and valuation dates, none | Positions, prices and valuation snapshot | F, stale-price and currency checks, no double-counted loan |
| D P1 | Personal dashboard, cash flow and reports | Classified events and balances, none | Monthly overview and report detail | F, reconciled accounts and explicit missing coverage |
| E P2 | Personal assistant | No personal tools | Personal-only cited query service | F, separate evidence index and tool scope, no business joins |

## Cross-cutting checks

Collection defaults are offset 0 and limit 50 with maximum 100. Do not infer total counts from a page. Handle 401, 403, scoped 404, conflict 409 and structured 422 responses. See [API reference](financial-api-reference.md) for request examples. The development proxy does not supply production origin controls. Resolve the older README “Close permanently” wording against the implemented owner reopening workflow. Production security and infrastructure require separate approval.
