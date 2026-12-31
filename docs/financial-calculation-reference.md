# Deterministic calculation reference, v1

All reported inputs use Decimal and NUMERIC(20,4), with at most 16 whole digits. API precision violations are rejected before storage. PostgreSQL may round excess scale supplied directly to NUMERIC. Use decimal strings for exact input. Output numeric tokens require a decimal-aware client parser for full precision. Intermediate precision is 50 significant digits, final ratios use round-half-even to 10 decimals. Monetary differences are exact with zero tolerance. Differences equal actual minus expected. No automatic balancing entry.

## Statements

- Revenue is IS_REVENUE. Gross profit equals revenue less COGS. Operating expenses sum OPEX, DA and other operating expenses. Operating profit equals gross plus other operating income less operating expenses. PBT adds finance and non-operating income and deducts finance and non-operating expenses. Net profit deducts income tax from PBT.
- Sum the corresponding current and non-current categories in the [taxonomy](financial-account-taxonomy.md). Total assets must equal total liabilities plus the signed equity sum. Balance date is the inclusive period end.
- Net movement sums operating, investing and financing flows. Closing cash must equal opening cash plus movement plus FX. Match same-period balance cash when comparable. A preceding cash flow ending the previous day provides a continuity check. Discontinuity is a warning pending review.

## Metrics

All use the same business, standalone scope and currency. Percent means multiply by 100. Multiples use a factor of one. Monetary results are in base currency. Flow values cover the period as reported, with no annualization. Balance inputs are closing snapshots unless averaged. Averages are (opening + closing) / 2. The opening source must be an approved balance sheet ending the day before the period begins. Multiple inconsistent opening snapshots make average-based metrics unavailable. No closing-only substitutes.

| Metric | Calculation | Interpretation limit |
| --- | --- | --- |
| Gross profit margin | Gross / revenue, percent | Depends on direct cost classification |
| Operating profit margin | Operating profit / revenue, percent | Includes other operating income |
| Net profit margin | Net profit / revenue, percent | Includes financing and tax |
| Return on assets | Net profit / average assets, percent | Two-point average ignores intra-period movements |
| Return on equity | Net profit / average equity, percent | Both endpoint equities must be positive |
| Current ratio | Current assets / current liabilities, multiple | Ignores conversion timing |
| Quick ratio | (Cash + trade receivables) / current liabilities, multiple | Excludes unclassified assets and inventory |
| Cash ratio | Cash / current liabilities, multiple | Assumes available cash |
| Working capital | Current assets less current liabilities, currency | Negative values are valid |
| Debt to equity | Borrowings / equity, multiple | Non-positive equity unavailable |
| Debt to assets | Borrowings / total assets, percent | Borrowings include short and long interest-bearing debt only |
| Interest coverage | Operating profit / disclosed interest, multiple | Operating profit is an EBIT proxy |
| Asset turnover | Revenue / average assets, multiple | Sensitive to period length |
| Inventory turnover | COGS / average inventory, multiple | Requires inventory balances |
| Receivables turnover | Net credit sales / average trade receivables, multiple | No revenue approximation |
| Operating cash flow margin | Operating cash flow / revenue, percent | Sensitive to collection timing |
| Free cash flow | Operating cash flow less positive CAPEX, currency | Requires explicit CAPEX |
| Revenue growth | Change / prior revenue, percent | Comparable periods only |
| Net profit growth | Change / prior net profit, percent | Suppress loss transitions |
| Operating expense growth | Change / prior combined operating expenses, percent | Consistent category definitions required |

Missing required sources yield null with a reason. Zero denominators are undefined, negative denominators are suppressed, negative numerators and numeric zero are valid. Growth requires a positive baseline with no move into loss. Zero baseline, loss narrowing, loss widening, loss to profit and profit to loss have explicit reasons. Absolute changes remain available when both inputs exist. Percentage metric trends are percentage-point differences.

Use complete calendar months, quarters or years of the same frequency. Explicit comparisons require an earlier non-overlapping period. Default growth uses the immediately preceding comparable period. Never sum overlapping reports. Nonstandard periods have no automatic comparison.

## Reconciled synthetic fixture in LKR

The executable sample in [test_rules.py](../backend/tests/test_rules.py) supplies explicit zeros for remaining components. Revenue 1,000,000, COGS 400,000, OPEX 200,000, DA 50,000, other operating income and expense 10,000 each, finance income 5,000, finance costs 55,000 and tax 60,000 give net profit 240,000. Cash 250,000, receivables 150,000, inventory 200,000, other current assets 50,000, PPE 500,000 and intangibles 50,000 total 1,200,000. Payables 100,000, short debt 100,000, other current liabilities 50,000, long debt 300,000, other non-current liabilities 50,000, share capital 350,000 and retained earnings 250,000 reconcile. Opening cash 100,000 plus operating 300,000, investing −100,000, financing −50,000 and FX zero yields closing cash 250,000. CAPEX 100,000 gives free cash flow 200,000.
