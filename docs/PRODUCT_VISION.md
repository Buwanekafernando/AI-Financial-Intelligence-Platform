# Fintrix by Ceytrix

Phase 4.2A product proposal based on commit 53a30e3. Financial clarity. Intelligent decisions.

A Sri Lankan business owner should be able to ask “Did we make money last month, and what evidence supports that answer?” An accountant should be able to open the exact approved figures behind the answer, correct them through review and preserve the original record. That is the first release test.

## Product boundaries

- P0 delivers standalone business reporting from reviewed statements. A user may manage several businesses. Small teams may self-approve under current policy, with attribution. The existing simplified calculator stays separate. No claim of statutory reporting, live banking or tax filing.
- P1 adds operational records and a separate personal workspace for employees, freelancers and households. An account can have both contexts. No implicit consolidation, shared permissions, joint balances or automatic copying of owner transactions.
- P2 adds evidence-linked intelligence. Until implemented and evaluated, describe these features as planned. Predictions never appear in actuals.
- Today the frontend is a branded shell and development gallery. Phase 3 APIs exist independently. A working API alone is insufficient to advertise a shipped customer workflow.

## Architecture

Keep a single React application and the existing FastAPI modular monolith. Share identity, presentation and transport. Separate business membership from personal ownership. Authorize the selected workspace and every child record server-side. Personal writes must never target a business period. Business analysis continues to use versioned deterministic services.

```mermaid
flowchart TD
  Account --> Choice[Authorized workspace choice]
  Choice --> Business[Business membership]
  Business --> Period --> Draft --> Review --> Approved
  Approved --> Analysis[Versioned analysis]
  Choice -. future .-> Personal[Personal ownership]
  Personal --> Ledger[Personal accounts and events]
  Ledger --> Plan[Budget and net worth]
  Analysis -. authorized evidence .-> Explanation[Future cited explanations]
  Plan -. separate authorized request .-> Explanation
```

## Sri Lanka first

Suggest LKR and show the ISO code before confirmation. Respect existing businesses' selected currency. Start with English and locale-aware grouping, date display and pluralization. Keep ISO dates and decimal strings at boundaries. Prepare English, Sinhala and Tamil message catalogs with whole phrases, stable account codes and translated explanations. Verify native-script font coverage, wrapping, keyboard entry and screen-reader pronunciation with local reviewers before claiming support. Locale changes must preserve values. Defer FX until rates, valuation dates and rounding policy exist.

## Measures for a synthetic pilot

Track completed first approval per eligible new business, time from creation to first approval, corrections after submission and successful source lookup during usability tasks. Count each business once per cohort and report sample size. Separate abandonment from permission blocks. No targets or telemetry collection are assumed. Require zero cross-workspace disclosure and zero unsupported numeric claims in release tests.

## Reading order

1. [Personas and journeys](USER_PERSONAS_AND_JOURNEYS.md) and [requirements](FINANCIAL_PRODUCT_REQUIREMENTS.md)
2. [Navigation](INFORMATION_ARCHITECTURE.md) and [wireframes](UI_UX_SPECIFICATION.md)
3. [KPI dictionary](DASHBOARD_KPI_DICTIONARY.md) and [capability matrix](BACKEND_CAPABILITY_GAP_ANALYSIS.md)
4. [AI roadmap](AI_FINANCIAL_INTELLIGENCE_ROADMAP.md) and [delivery gates](PRODUCT_IMPLEMENTATION_ROADMAP.md)

The [database design](database-design.md), [statement workflow](financial-statement-workflow.md), [financial API](financial-api-reference.md) and [technical limitations](technical-debt.md) remain authoritative for Phase 3. See the [frontend baseline](../frontend/README.md) for setup.
