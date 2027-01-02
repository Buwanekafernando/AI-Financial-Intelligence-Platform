# Dashboard KPI dictionary

P0 is an approved reporting view. The [v1 calculations](financial-calculation-reference.md), [taxonomy](financial-account-taxonomy.md), [metrics implementation](../backend/app/financial/metrics_v1.py) and [analysis service](../backend/app/services/analysis.py) govern results. Formulas here explain the interface. Never recompute authoritative values in a browser or LLM.

## Five decisions

| Question | First evidence | Limit and next action |
|---|---|---|
| Are we profitable? | Revenue, net profit, gross and operating profit and three margins | Open the income revision and review cost classification |
| Is cash sufficient? | Closing cash, operating cash flow, current and quick ratios | No yes/no conclusion from statements. Need current reconciled balances, restrictions, due dates and expected receipts |
| Where is money going? | Income expense components and three signed cash flows | Expenses and payments differ. Supplier and category drill-down needs transactions |
| Are we improving? | Two comparable periods, absolute movements, eligible growth and margin changes | Explain period gaps. Two observations cannot establish a sustained trend |
| What needs attention? | Current-version errors, warnings, missing approvals and submitted work | Show permitted next actions. No ungrounded urgency or health grade |

## Reading rules inherited by every row

- **Money** means the business ISO currency. **F** covers the inclusive reporting interval, **S** is the closing date, **A** combines a flow with the average of opening and closing stocks. Opening balance must be approved at start minus one day. Conflicting openings suppress affected results. No annualization.
- **D** is a pinned approved detail line or total. **Δ** means the comparison API returns current minus previous and conditional percent change for this amount. **M** is a returned metric with a two-period absolute trend in its unit, percentage points for percentages. **Pair** permits side-by-side source values only. **New** needs a new service. No delta unless supplied.
- Compare within one business, standalone scope, currency and compatible versions. Choose an earlier non-overlapping period of the same recognized calendar frequency (month, aligned quarter or calendar year). Default growth uses an eligible immediately preceding period. Explicit comparison may skip intervals. Print both date ranges. Previous growth can have its own baseline. Ineligible periods suppress comparisons even if snapshots are returned.
- Missing required evidence yields unavailable with reason. Preserve true zero, negatives, explicit N/A and source errors. Allowed exclusions contribute zero only within the backend's category calculations. An excluded line stays N/A on screen. A returned metric's status and reason control display. For division, zero denominator means undefined, negative denominator unavailable, subject to the equity exception below. Non-division rows have no denominator check.
- Growth g(X) = 100 × (current X − prior X) / prior X. Require positive prior and nonnegative current. Zero baseline, negative baseline and moves into loss suppress percentage change. Preserve the supplied absolute movement when available and explain loss transitions. No invented change from a blank response.

## Approved measures and components

| Definition | Required source and formula | Unit/time | Availability and comparison | Limitation |
|---|---|---|---|---|
| Total revenue R | IS_REVENUE → revenue | Money F | D Δ | Recognized sales, not receipts |
| Gross profit G | R − IS_COGS | Money F | D Δ | Direct cost classification matters |
| Operating expenses E | IS_OPEX + IS_DA + IS_OTHER_OP_EXPENSE | Money F | D Δ | Excludes direct costs, finance and tax |
| Operating profit O | G + IS_OTHER_OP_INCOME − E | Money F | D Δ | Other operating income affects comparisons |
| Net profit N | O + finance income − finance cost + other nonoperating income − other nonoperating expense − income tax | Money F | D Δ | Use net_profit total, not cash movement |
| Cash and equivalents C | BS_CASH | Money S | D Pair | No bank synchronization or available-funds claim |
| Trade receivables T | BS_RECEIVABLES | Money S | D Pair | No invoice age, collectability or overdue total |
| Trade payables | BS_PAYABLES | Money S | D Pair | No settlement schedule or overdue total |
| Operating cash flow H | CF_OPERATING | Money F | D Pair | Signed net operating flow |
| Investing and financing | CF_INVESTING and CF_FINANCING separately | Money F | D Pair | Neither represents gross purchases |
| Net movement | H + investing + financing | Money F | D Δ | Closing cash also includes opening and FX |
| Assets, liabilities, equity | Sum corresponding balance categories separately | Money S | D Δ for each | Validate assets = liabilities + equity |
| Expense breakdown | Disjoint COGS, operating components, finance cost, nonoperating expense and tax lines | Money F | D Pair | No subtotal duplication or payment timing. Never add disclosed interest again |

## All 20 returned metrics

Each row is M. Use the API unit. Percent formulas below include the factor 100. Average means (opening + closing) / 2. Debt means short plus long interest-bearing borrowings. CA and CL are current assets and current liabilities.

| Group and financial meaning | Formula and required inputs | Unit/time | Interpretation or special null rule |
|---|---|---|---|
| Profitability · gross margin | 100 G / R | % F | Sensitive to direct costs |
| Operating margin | 100 O / R | % F | Includes other operating income |
| Net margin | 100 N / R | % F | Includes tax and financing |
| Return on assets | 100 N / average assets | % A | Two endpoints miss intra-period shifts |
| Return on equity | 100 N / average equity | % A | Either equity endpoint ≤ 0 means undefined |
| Liquidity · current ratio | CA / CL | × S | Ignores maturity |
| Quick ratio | (C + T) / CL | × S | Excludes inventory and other current assets |
| Cash ratio | C / CL | × S | Cash restrictions not supplied |
| Working capital | CA − CL | Money S | Negative is valid |
| Solvency · debt to equity | debt / equity | × S | Equity ≤ 0 means undefined |
| Debt to assets | 100 debt / assets | % S | Excludes other obligations |
| Interest coverage | O / IS_INTEREST_EXPENSE | × F | Operating profit proxy, explicit interest required |
| Efficiency · asset turnover | R / average assets | × A | Changes with interval length |
| Inventory turnover | IS_COGS / average BS_INVENTORY | × A | Inventory required |
| Receivables turnover | IS_NET_CREDIT_SALES / average T | × A | Never substitute all revenue |
| Cash flow · operating cash margin | 100 H / R | % F | Collection timing affects result |
| Free cash flow | H − CF_CAPEX | Money F | Require explicit gross CAPEX magnitude, including reported zero |
| Growth · revenue | g(R) | % F | Eligible prior revenue |
| Net profit growth | g(N) | % F | Suppress loss transitions |
| Operating expense growth | g(E) | % F | Same operating categories only |

## Composites and future sources

| Element | Calculation, unit and window | Comparison and missing policy | Availability |
|---|---|---|---|
| Revenue versus expenses | R and E, money F in labelled bars | Compare each Δ independently. Difference is not profit | D Δ |
| Profitability and cash trends | Plot approved levels per period, margins in % and cash in money | Two periods only initially. Show gaps. No synthetic connecting periods | D/M, New for series |
| Outstanding collections or bills | Sum open invoice or bill amounts less matched settlements and credits at cutoff, money S | Separate due and overdue by due date. Missing allocation means incomplete. No division | New subledgers |
| Budget versus actual | Actual expense − approved plan in money F. Relative variance = 100 × difference / plan | Same category, plan version, currency and window. No percentage for nonpositive plan. Missing plan distinct from zero | New budgets and mapping |
| Cash sufficiency scenario | Reconciled unrestricted opening funds + expected receipts − due outflows by date, money | Show horizon, assumptions and missing obligations. No live claim or universal cutoff | New balances, schedules and scenarios |
| Reporting progress | Count distinct approved kinds out of three for selected period | A pending correction can coexist with approval. Incomplete pagination means unknown count | Statement list |
| Alerts and quick actions | Current findings by severity and submitted IDs in scope at fetch time | Separate from actuals. Omit totals if run or page coverage uncertain. Filter actions by role and status | Partial, needs run summary |
| AI insight | Cited description of returned values for stated periods | No independent numeric formula. Abstain without evidence | Future AI |

## Snapshot and freshness protocol

1. Header shows business, reporting interval, currency, selected baseline or none, approval coverage and last successful client retrieval time with timezone. Show balance date separately from reviewer timestamp. No server snapshot timestamp exists. Retrieval never implies bank freshness.
2. Read one ratios snapshot or the comparison pair. Pin source, opening and baseline revision IDs, calculation and taxonomy versions. Fetch details by exact IDs under their correct period. Resolve opening periods from scoped records if possible. Omit unresolved links rather than assuming IDs belong to the current period.
3. Verify identity, currency, versions and revision sets. If superseded during loading, refresh the entire analytical view or show a dated prior snapshot explicitly. Do not combine newer details with older metrics. Publish together and keep operational alerts separately timestamped.
4. A future atomic summary should return source-to-period mappings, timestamp, totals and validation coverage within the same shared business lock. Preserve historical golden fixtures and test concurrent replacement during refresh.
