# Personas and journeys

Phase 4.2A design hypotheses for usability testing. A persona describes a job. Only server authorization grants privileges.

| Persona | Decision or obstacle | Successful outcome |
|---|---|---|
| SME owner or entrepreneur | Can I afford another commitment? | Finds closing cash and liabilities and recognizes that near-term sufficiency is unknown |
| Financial manager or controller | Which figures can I release? | Reviews differences and linked corrections before publishing |
| Accountant or analyst serving several businesses | Which period and revision am I editing? | Switches tenants safely and resumes the correct draft |
| Read-only stakeholder | Why did margin change? | Compares eligible periods and opens supporting records without write access |
| Employee or individual | How much of my pay remains after bills? | Distinguishes settled spending from upcoming commitments |
| Freelancer with mixed roles | Is client revenue also personal income? | Keeps business receipts separate from personal draws |
| Household planner | Can we meet debt payments and savings goals? | Tracks loans and allocations without counting transfers as expenses. Sharing requires a future consent policy |

## Journey 1 · First useful business result

1. Visitor reads the business solution, registration terms and development limitations. Register with email and password, then sign in. On failure show a generic error with a retry path.
2. Load accessible businesses. With none, offer creation or explain that an existing business manager must add the registered account. With several, require a choice.
3. New owner confirms LKR or another allowed currency and creates a named period. Explain the date and currency freezes before the first draft. Use the inclusive end date for the balance sheet.
4. Offer income first, with optional explanations for direct costs and tax. Save incomplete work, resume from persisted records and fix linked validation findings.
5. Submit. A preparer sees “Waiting for review”. An authorized manager opens the submitted revision, checks evidence and approves or records a rejection reason.
6. Overview shows available income results and prompts for missing balance and cash flow sources. No comparison until eligible evidence exists. Success means the owner can trace profit to an approved revision.

## Journey 2 · Linked correction

The accountant identifies a cash discrepancy in a closed period. The owner records why the period is reopened. The accountant copies the latest balance and cash flow revisions, fixes each and submits both. The manager inspects the proposed pair and approves them together. If one fails, neither replaces the old approval. Rejection leaves both original records readable. Rework begins from the latest eligible revision. Close again only after pending work is resolved.

## Journey 3 · Read-only comparison and access loss

Select a business, period and earlier comparable period. Open net margin, read its change in percentage points and inspect inputs. If the denominator is zero explain why the ratio is undefined. On membership revocation clear sensitive screens and return to selection. A late response from the old business must never populate the next one.

## Journey 4 · Personal monthly review, future

Choose Personal, confirm currency and opening balances, record salary and a purchase, transfer to savings, set a monthly limit and match a recurring bill. Verify that the transfer does not alter spending. Review upcoming reminders, loan principal versus interest and a dated net-worth estimate. Missing investment prices prevent a complete total. A freelancer switching back to Business sees no personal amounts.

## Journey 5 · Evidence-assisted review, future

An authorized preparer uploads a statement. Resolve duplicate and currency warnings, compare each suggestion with the source, correct a misread decimal and confirm draft creation. A reviewer can reject it. Only after ordinary approval can a cited assistant explain results. When evidence is missing, the assistant identifies the gap and offers a source link where permitted.

## Usability checks

Ask a first-time owner to locate the period end without help, a controller to identify which revision remains current after failed approval, and a household planner to explain the effect of a transfer. Record task completion, errors and misunderstood labels using synthetic fixtures. Failure to distinguish approved, pending and projected figures blocks release.
