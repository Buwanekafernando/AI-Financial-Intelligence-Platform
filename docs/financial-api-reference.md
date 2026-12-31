# Financial REST operations

Use Bearer authentication. B means /api/v1/businesses/{business_id}, P means B/periods/{period_id}, S means P/statements, R means S/{statement_id}. Lists accept offset and limit (default 50, maximum 100). Query version is a positive integer from the latest draft. Fields and response schemas are available at /docs.

| Path | Method and input |
| --- | --- |
| B/financial-accounts | GET, optional statement_type |
| B/financial-accounts/{code} | GET |
| P/reopen | POST reason |
| P/audit-events | GET |
| S | GET optional statement_type, POST statement_type, optional notes and lines |
| R | GET detail, PATCH notes with version |
| R/lines | GET, POST a line with version |
| R/lines/{line_id} | PATCH replacement value for the same code with version, DELETE with version |
| R/validate | POST, stores current findings |
| R/validation-results | GET historical findings |
| R/submit | POST with version |
| R/approve | POST |
| R/reject | POST reason |
| S/approve-batch | POST statement_ids containing two or three distinct submitted revision UUIDs |
| R/revisions | GET series, POST new draft copy |
| R/audit-events | GET |
| P/financial-ratios | GET all 20 |
| P/financial-ratios/{code} | GET one metric |
| P/financial-comparisons | GET with previous_period_id |

Example draft body, intentionally incomplete

```json
{"statement_type":"income","lines":[
  {"code":"IS_REVENUE","amount":"1000000.0000","source_label":"Turnover"},
  {"code":"IS_COGS","amount":0},
  {"code":"IS_DA","state":"not_applicable","notes":"No depreciable assets"}
]}
```

Types are income, balance and cash_flow. The default line state is reported. Omit missing lines. Send no amount for an exclusion. An edit replaces the entire line value and notes. Use POST R/submit?version=1 on a complete initial revision. A rejection or reopening takes a body such as `{"reason":"Correct omitted purchase"}`. Creation returns 201, deletion 204 and other successes 200.

401 indicates missing authentication, 403 insufficient role, 404 foreign or absent resource, 409 conflicting state or stale draft and 422 invalid structure or blocking financial findings. A draft detail includes component checks. Explicit validation also checks companion statements. Review structured account references, actual, expected and difference.

Ratios return source_revisions, opening_revisions and baseline_revisions with scope identifiers, versions and a metric dictionary. Each metric includes value, unit, status and reason. Comparisons include current and previous snapshots, absolute and percentage changes and metric trends. See [formulas](financial-calculation-reference.md).
