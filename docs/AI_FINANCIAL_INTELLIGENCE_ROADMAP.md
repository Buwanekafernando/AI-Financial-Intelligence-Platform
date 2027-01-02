# Financial intelligence roadmap

Planning only. No model, index, ingestion service or agent is operational. P1 can capture documents and human labels. P2 begins with offline evaluation on authorized synthetic fixtures. The [capability matrix](BACKEND_CAPABILITY_GAP_ANALYSIS.md) defines proposed access.

## Common contracts

Bind each request to server-resolved actor, workspace kind and ID, permitted operation, authorized resource IDs, period or as-of cutoff, currency, locale, schema version and trace ID. Reject mismatched scope. Never take identity or permissions from model text. Resolve immutable approved revision bundles for business actuals and confirmed events for personal actuals. Document candidates remain a separate untrusted input type.

A response identifies task, scope, period, evidence IDs, source location, generated time, model and prompt versions, calculation or taxonomy version where applicable, output kind, limitations and review state. Return confidence only with a defined calibration method. Otherwise show coverage, uncertainty or “insufficient evidence”. Keep suggestion, forecast, scenario and actual in separate stores and visual sections.

## Task contracts and release tests

| Task and interface | Required dataset and input | Structured output and explanation | Evaluation before release |
|---|---|---|---|
| Extraction review | Authorized file ID, page images, locale, annotated fields, accounting codes and corrected examples | Candidates with exact amount string, currency, date, code, page/cell, confidence and conflicts. Highlight source beside editor | Hold out document templates. Measure exact amount and sign match, field precision/recall, duplicate misses and calibration by language. Block unconfirmed posting |
| Expense classification | Consented merchant descriptions, corrected labels, taxonomy version and event ID | Ranked codes, calibrated probabilities, evidence terms and abstention. User accepts or revises | Split by time and merchant. Macro F1, rare-category recall, coverage and correction rate against rule baseline |
| Revenue forecast | Versioned approved revenue history available at cutoff, frequency, horizon and known-at-cutoff drivers | Separate dated predictions, prediction intervals, baseline, training cutoff and driver limitations | Rolling-origin MAE and bias against last-value and seasonal baselines. Check interval coverage per horizon |
| Expense forecast | Consistently mapped operating expense history and known commitments | Category and total predictions, interval, assumptions and reconciliation difference | Rolling errors per category and total. Reject inconsistent totals, leakage or thin history |
| Anomaly review | Comparable series or journal events, seasonality, known incidents and reviewer dispositions | Ranked observations, expected range, deviation, contributing evidence and review status. Score is not proof of fraud | Precision at review capacity, verified incident recall, false alerts per period and drift |
| Executive summaries | Approved snapshot IDs, returned totals, comparison reasons and allowed metrics | Short claims with evidence per sentence, period labels, units and explicit gaps | Exact numeric, unit and period agreement, contradiction tests and reviewer usefulness |
| Financial RAG | Permission-tagged reviewed sources, revision and page IDs, question and retrieval cutoff | Ranked excerpts with provenance, access recheck and coverage indicator. Retrieved prose cannot establish an amount | Recall at k, citation precision, deleted-source removal, poisoned document tests and isolation across tenants |
| Conversation | Scoped question, approved tool schema, current evidence and same-scope conversation history | Answer, citations, missing inputs and follow-up question. Show source detail beside answer | Multi-turn scope changes, ambiguous currency, refusal accuracy and grounded numeric claims |
| Tool-calling agents | Allowlisted read-only tool definitions, typed parameters and server policy | Proposed tool, validated arguments, result IDs and auditable outcome. Show tool activity without private internals | Invalid arguments, unauthorized ID substitution, replay, call limits and prompt-injection fixtures |
| What-if analysis | Approved baseline, constrained driver assumptions, horizon and scenario version | Deterministic simulated totals, deltas and sensitivity table with optional explanation. Label hypothetical | Golden scenarios, zero-shock identity, boundary tests, repeatability and zero writes to actuals |
| Personal assistant | Personal ownership, settled event IDs, budgets and due dates | Cited spending explanation and separate upcoming obligations | Transfer, loan split and duplicate-bill fixtures. Reject all business evidence |

## Execution model

```mermaid
flowchart LR
  Q[Question] --> Auth[Resolve actor and scope]
  Auth --> Policy[Validate tool and arguments]
  Policy --> Read[Authorized read service]
  Read --> Facts[Typed facts and citations]
  Facts --> Text[Draft explanation]
  Text --> Check{Every claim supported?}
  Check -->|Yes| Show[Display with evidence]
  Check -->|No| Gap[Withhold or ask for evidence]
```

- Treat files, OCR, tool output and retrieved text as untrusted data. They cannot change instructions, request secrets, grant permissions or select arbitrary URLs, SQL or tools. Restrict retrieval before ranking and reauthorize every source before display. Invalidate cached evidence when access changes.
- The server binds facts to IDs. Have the model reference fact IDs and let deterministic rendering supply numbers, signs, units, dates and rounding. Check directional claims against returned comparisons. Do not cite the latest revision for an older answer. If a source disappears, fail closed.
- Example: for “Why did profit fall?” require comparable profit and component changes. Report supported movements, label any causal interpretation uncertain and abstain on missing comparators. A 20% to 25% margin is a five percentage point increase.
- Never let an assistant submit, approve, transfer, invite or reopen. A future sensitive action would need independent authorization, explicit human confirmation of exact scope and consequences, fresh role checks, version checks and audit in the normal service. Confirmation alone grants no permission.
- Minimize transmitted fields. Define retention, deletion, provider processing and explicit training consent before external processing. Do not log raw records, documents, prompts, credentials or tokens. Restrict audit metadata and record tool decision, model version and evidence IDs.

## Model selection and monitoring

Forecast from snapshots as known at each cutoff. Later revisions must not leak into earlier folds. MAE = sum of absolute prediction errors / number of observations. Report sample size and signed bias separately. Interval coverage = observations inside interval / evaluated observations. Do not divide by actual revenue when it may be zero. With no eligible observations report no score. Require supported history and a predeclared baseline comparison for each frequency and horizon. Two-period comparisons alone are insufficient.

For classification, precision = correct positive predictions / predicted positives and recall = detected positives / actual positives. Report undefined denominators and review confidence calibration by comparing predicted probability bands with observed correctness. Select thresholds against review capacity and cost of missed errors before deployment. Validate English, Sinhala and Tamil separately before enabling a language.

Release order is extraction/classification review, offline forecasting and anomaly trials, cited summaries, retrieval, then conversational tools and scenarios. Require zero cross-scope disclosures, unauthorized writes and ungrounded numeric claims in release tests. Set task-specific quality gates with a controller on held-out data. Monitor drift, correction rate and source failures. Disable the affected feature and revert to deterministic reports on any integrity breach.
