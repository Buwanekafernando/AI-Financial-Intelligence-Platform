# Financial accounts, version 1

This is a simplified standalone SME management model. It does not establish IFRS or Sri Lanka Accounting Standards compliance. Codes are unique within a taxonomy version. The migration seeds 43 deterministic IDs from the frozen [v1 registry](../backend/app/financial/accounts_v1.py). All businesses share definitions. The optional source_label records local terminology. Aggregate equivalent source rows before recording one normalized line. Reusable tenant mapping tables are deferred.

## Components

Report each component exactly once. Bold codes always require a numeric disclosure, including explicit zero where true. Other components require a value or an explicit not_applicable line with an explanation. Absent lines are missing. Drafts may omit them, calculations for an incomplete statement are withheld, and submission fails. A permitted exclusion contributes nothing to its category while remaining distinguishable from reported zero in the revision. Reviewers must assess the justification. A false assertion of inapplicability cannot be detected by arithmetic.

| Parent | Codes | Treatment |
| --- | --- | --- |
| Revenue and direct cost | **IS_REVENUE**, **IS_COGS** | Revenue less cost of goods sold |
| Operating expenses | **IS_OPEX**, IS_DA, IS_OTHER_OP_EXPENSE | Deduct mutually exclusive operating expenses, depreciation and amortization, and other operating expenses |
| Operating income | IS_OTHER_OP_INCOME | Add to operating profit |
| Finance | IS_FINANCE_INCOME, IS_FINANCE_COST | Add income and deduct costs below operating profit |
| Other | IS_OTHER_NONOP_INCOME, IS_OTHER_NONOP_EXPENSE | Add income and deduct expenses before tax |
| Tax | **IS_TAX** | Deduct income tax |
| Current assets | **BS_CASH**, BS_RECEIVABLES, BS_INVENTORY, BS_OTHER_CA | Cash and equivalents, trade receivables, inventory, other current assets |
| Non-current assets | BS_PPE, BS_INTANGIBLES, BS_OTHER_NCA | Net property, plant and equipment, intangibles, other non-current assets |
| Current liabilities | BS_PAYABLES, BS_SHORT_DEBT, BS_OTHER_CL | Trade payables, interest-bearing short borrowings, remaining current liabilities |
| Non-current liabilities | BS_LONG_DEBT, BS_OTHER_NCL | Long borrowings and other non-current liabilities |
| Equity | BS_SHARE_CAPITAL, **BS_RETAINED_EARNINGS**, BS_OTHER_EQUITY | Sum capital, signed accumulated earnings or losses and signed remaining equity |
| Cash flows | **CF_OPERATING**, **CF_INVESTING**, **CF_FINANCING** | Signed net flows, positive inflow and negative outflow |
| Cash bridge | **CF_OPENING_CASH**, **CF_CLOSING_CASH**, **CF_FX_EFFECT** | Nonnegative cash balances and signed FX adjustment, explicitly zero if none |

Unless marked signed, components are nonnegative magnitudes. Reclassify borrowings separately from cash. Do not submit inclusive operating expenses and separate depreciation together. Tax credits and contra accounts require a future policy. No automatic indirect cash flow derivation.

## Optional inputs

- IS_NET_CREDIT_SALES is the portion of revenue sold on credit. IS_INTEREST_EXPENSE is interest included in finance costs. Both are nonnegative and cannot exceed their parent amount.
- CF_CAPEX is gross cash expenditure on long-lived assets as a positive magnitude. Do not use net investing activity in its place.
- Signed reported controls are IS_REPORTED_GROSS_PROFIT, IS_REPORTED_OPERATING_PROFIT, IS_REPORTED_PBT, IS_REPORTED_NET_PROFIT, BS_REPORTED_TOTAL_ASSETS, BS_REPORTED_TOTAL_LIABILITIES, BS_REPORTED_TOTAL_EQUITY and CF_REPORTED_NET_MOVEMENT. Compare each with its computed counterpart. None enter component sums.

## Version policy

Retain the v1 schema, registry, calculation modules, seed IDs and golden fixtures. Never edit a historical definition to change accounting meaning. Introduce new definitions, a migration, a new calculation implementation and explicit dispatch for each supported pair. V1 accepts only taxonomy 1 and calculation 1, and fails closed for unknown versions. Preserve the Phase 1 gross subtraction behavior used by v1. Historical analysis consumers must retain the returned approved, opening and baseline revision IDs. Repeating a current-period request after a correction intentionally uses the replacement.
