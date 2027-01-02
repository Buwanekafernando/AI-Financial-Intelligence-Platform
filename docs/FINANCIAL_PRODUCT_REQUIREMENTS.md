# Financial product requirements

Phase 4.2A proposal. Priorities and permissions follow the [capability matrix](BACKEND_CAPABILITY_GAP_ANALYSIS.md). Acceptance scenarios use synthetic records only.

## Business MVP

| ID | User outcome | Acceptance example |
|---|---|---|
| B1 | Establish identity and context | Register, sign in separately, load current user and all membership pages. Choose a business or create one. Never assume owner rights while resolving membership. |
| B2 | Define the reporting boundary | Confirm name, base currency and inclusive dates. Support one-day and overlapping periods, reject identical ranges within the business. Lock dates after first period statement and currency after first business statement. |
| B3 | Save a statement | Create income, balance or cash flow draft with partial lines. Show server version after each successful change. A failed line leaves prior saves visible and remaining work unsaved. |
| B4 | Resolve discrepancies | Display expected, actual, actual minus expected, severity, affected codes and rule version. Any nonzero difference matters. Preserve warnings. A stale run never clears current work. |
| B5 | Control publication | Submit the reviewed version. Only submitted records are reviewable for a decision. Reject with reason or approve individually or in an atomic group of two or three distinct revisions. Attribute self-review. |
| B6 | Correct history | Copy the latest eligible approved or rejected revision. Keep prior approval current until replacement commits. Show immutable versions, supersession and reason. |
| B7 | Close and reopen | Block close with pending drafts or submissions. Closed periods are read-only. Only owner can reopen with a recorded nonempty reason. Reopening does not alter approved figures. |
| B8 | Explain performance | Serve the [dashboard contract](DASHBOARD_KPI_DICTIONARY.md) from approved revisions. Allow inspection of sources, missing reasons and eligible comparisons. Never merge the public calculator into reporting. |
| B9 | Govern access | Add an existing account by email, change or remove membership within role rules, retain an owner. Only authorized managers inspect period or statement audit events. Do not imply full before/after draft history. |

## Three entry paths

### A. Simple transaction entry, P1

Choose workspace, account, event type, effective date, amount, currency, counterparty, category and optional reference. Show a plain-language preview of affected balances. Validate ownership, open business period when applicable, sign convention and balanced postings. Require a unique client submission key per workspace. Replaying the same key and payload returns the original outcome. Reject changed payloads under that key. Flag matching account, date, amount and normalized reference as possible duplicates. Allow an explained override for legitimate repeats.

Propose a separate journal with linked postings and reversals. A confirmed business transaction can feed a mapped statement draft after reconciliation to an opening balance and source totals. Select one source per account and period or explicitly reconcile overlapping manual entries. Never add imported totals to the same underlying journal totals. Require B4–B6 before it affects approved reporting.

### B. Structured statements, P0

Use the [versioned taxonomy](financial-account-taxonomy.md). Filter accounts by kind. One line per code, maximum 100. Distinguish reported amount from permitted exclusion with mandatory reason and no amount. Preserve source label and notes. Aggregate equivalent rows once. Signed controls check totals without contributing twice. Retain draft omissions. Submit only complete reconciled components.

Serialize line edits using the latest version query parameter. After a delete returning no body, refetch before the next edit. On conflict preserve a local comparison while authorized, reload and require explicit reconciliation. Never silently replay a write after timeout. Group results by validation run and statement version. A clean response to explicit validation is evidence for that run only. An empty result history cannot prove a clean run.

Check assets = liabilities + equity and closing cash = opening + operating + investing + financing + FX. Cross-statement cash mismatch may reach submission for linked corrections. Approval must validate the entire candidate set against retained approvals. No automatic plug entry. See [workflow](financial-statement-workflow.md).

### C. Document-assisted entry, P1 capture and P2 extraction

Authorize upload, quarantine and validate content, size and file type before parsing. Associate workspace, source ID, digest, uploader and retention policy. Flag exact duplicate files within scope, then check candidate business, period, currency, account codes and amounts for semantic overlaps. Preserve original page, table, cell or bounding box, extracted text, confidence, reviewer and corrections in a future evidence store. Current line input cannot supply arbitrary source references.

Require a side-by-side human decision for every included field. Reject uncertain scope and conflicting totals. Accepted fields enter an ordinary draft with a traceable mapping. Review permission never grants approval. Failed or malicious extraction leaves actuals untouched.

## Personal finance model, P1 proposal

Business statements are periodic aggregates with approvals. Personal budgets need dated events, counterpart accounts, due dates, allocations and valuations. Use independently owned accounts, event headers, balanced postings, categories, recurring occurrences, budgets, goals, loan contracts, repayment splits, holdings and dated valuations. Reuse exact-money helpers only after independent policy tests.

| Synthetic event | Cash effect | Income or spending treatment |
|---|---|---|
| Salary of 100 | +100 | Income 100 |
| Purchase of 20 | −20 | Spending 20 once |
| Move 30 between owned accounts | −30 and +30 | No income or spending |
| Reserve 10 for a goal | 0 unless transferred | Allocation only, avoid subtracting twice |
| Borrow 50 or lend 50 | +50 or −50 | Increase liability or receivable, exclude principal from income and spending |
| Repay 12 comprising 10 principal and 2 interest | −12 | Reduce liability by 10, spending 2 |
| Receive equivalent repayment | +12 | Reduce receivable by 10, income 2 |
| Buy investment for 15 | −15 | Increase investment asset, separate fees and subsequent valuation change |

Under the proposed cash-budget policy, sum external recognized income less recognized spending for surplus. Reconcile actual cash movement separately including financing and investments. Credit purchases count once when recorded under the selected recognition policy. Settlement of the card liability must not repeat the purchase. A scheduled bill remains planned until matched to one actual event. Use one occurrence key and one settlement link. Cross-workspace owner draws require separate authorized records and explicit classification.

Net worth equals dated assets less outstanding liabilities in a common currency. Include receivables only once. Show missing or stale valuations and suppress combined totals without an approved conversion basis. Monthly budget variance is actual spending minus plan. Remaining discretionary allowance equals limit minus eligible spending and can be negative. Do not double subtract reserved cash and its later use.

## Integrity and security acceptance

- Follow [calculation policy](financial-calculation-reference.md). Parse numeric JSON tokens losslessly before conversion. Send decimal strings, reject scale above four and whole digits above sixteen. Never calculate from formatted labels. Preserve numeric zero, exclusions, missing inputs, undefined denominators and failures separately.
- Scope query keys by session, workspace kind, owner or business, period, revision and comparison. On switch cancel requests, discard previous context and reject delayed responses. Test a foreign child ID on both read and write, revoked roles mid-edit and stale dashboard refresh.
- Keep access tokens in memory. Warn before 15-minute expiry. On logout or expired session clear private state and caches. Reauthenticate without replaying changes. No secrets in browser settings, URLs, exports or logs. Account recovery needs a separate service.
- Preserve the shared business lock over analysis and exclusive lock over mutations, authorization rechecks and audit insertion. Future writers must follow the same protocol. No client operation can extend a database lock across requests.
- Test precision boundaries, version collisions, failed batch rollback, duplicate event replay and household isolation before enabling each pathway.
