# Product implementation roadmap

Phase 4.2A ends with documentation. All subsequent steps are recommendations requiring separate approval. See [vision](PRODUCT_VISION.md), [interface inventory](INFORMATION_ARCHITECTURE.md) and [service gaps](BACKEND_CAPABILITY_GAP_ANALYSIS.md). Sequence by demonstrated dependencies rather than calendar estimates.

| Milestone | Dependencies | Deliverable and exit test |
|---|---|---|
| 4.2A planning | Phase 4.1 foundation | Nine linked specifications, current versus proposed services and decisions for review. No code changes |
| 4.2B P0 layout review | Accepted navigation and brand direction | Development-only public, account and business layouts using synthetic fixtures. Test keyboard traversal, context switching, role visibility, compact financial rows, footer and empty/denied states. No live requests |
| P0 public experience | Approved copy and scope | Home, solutions, features, About and privacy/security drafts. Test no unsupported claims or dead links. Enable account CTAs only when functional |
| P0 transport and identity | Approved dependency and session policy | Lossless numeric contract tests, scoped query invalidation, registration, login, current user and logout. Test expiration mid-edit, no token persistence and no data after logout |
| P0 business setup | Identity and scope controls | Existing membership selection, creation, team controls and periods. Test paginated role lookup, foreign child IDs, currency/date freeze and last-owner protection |
| P0 statement editor | Authorized open period and exact decimal input | All three draft types with taxonomy, source labels, N/A and serialized saves. Reject excess precision and show partial writes and stale versions accurately |
| P0 controller workflow | Draft editor and source references | Validate, submit, approve, reject, batch, revise, audit, close and reopen. Demonstrate unchanged prior data after failed replacement and denied viewer writes |
| P0 approved analysis | Reviewed revisions and historical fixtures | Executive view, all 20 metrics, two-period comparisons, source drill-down. Test absent sources, zero denominator, ambiguous openings, loss transitions and mid-refresh approval |
| P0 controlled acceptance | Complete workflow above | Synthetic owner, analyst, viewer and multi-business journeys pass. Verify accessibility, mobile layouts, theme persistence and evidence traceability. No customer data |
| Separate customer-release gate | Security, privacy and infrastructure approval | Review recovery, session revocation, rate limiting, TLS, secret rotation, backup restore, monitoring, retention, authorization and audit limitations. No deployment authorized here |
| P1 operational foundation | Controller-approved journal and recognition policy | Accounts, transaction entry, cash matching, sales, expenses, receivables and payables. Prove balanced reversals, duplicate prevention and statement tie-out |
| P1 planning and records | Category mapping, evidence policy and scoped reporting | Budget versions and variance, document quarantine and manual review, export access and optional summary/series endpoints. Test missing plans, revoked downloads and incomplete series |
| P1 personal extension | Independent ownership model and transaction policy | Accounts and events first, then budgets, bills, reminders, goals, lending, borrowing, holdings and reports. Pass transfer conservation, amortization split and business isolation tests |
| P2 intelligence | Sufficient authorized datasets, as-of history and evaluation approval | Follow [AI evaluation gates](AI_FINANCIAL_INTELLIGENCE_ROADMAP.md). Require source fidelity, abstention and safe disablement before each feature |

## Decisions requested

1. Approve development-only 4.2B layouts before live public pages. Keep Personal informational until ownership exists.
2. Keep current attributed self-approval for sole owners or propose a future independent-review policy for larger teams. Enforced separation requires backend changes.
3. Start P0 with revision-pinned reads and explicit missing coverage, or prioritize an atomic dashboard summary before analysis. Recommend pinned reads first with concurrency tests.
4. Choose the customer session policy and recovery channel before public release. Memory-only JWT is adequate for a synthetic pilot if refresh and expiry losses are explained.
5. Confirm English-first pilot, LKR suggestion and translation reviewers. Approve any new dark footer artwork separately.
6. Before P1 decide journal recognition, statement mapping, personal ownership versus household sharing and document retention. Before P2 decide permitted datasets, providers, evaluation thresholds and human review capacity.

## Engineering gates

Preserve [historical rules](financial-calculation-reference.md) and versioned fixtures. Require scoped denial tests, precision and stale response tests, type checking, lint, frontend tests and production build for applicable changes. Follow [repository guidance](../AGENTS.md) for backend regression and disposable database approval. Record skipped checks. Review the diff and stop at each approved boundary. No migration, package change, account action or deployment follows from this plan alone.
