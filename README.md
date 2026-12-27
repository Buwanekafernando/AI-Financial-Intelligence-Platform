# AI Financial Intelligence Platform

A financial analysis platform for small and medium-sized businesses. Phase 1 provides a stateless profitability calculator. Use synthetic data locally. There is no authentication, storage or deployed service.

## Architecture and repository

The Python modular monolith uses FastAPI and Uvicorn for HTTP, Pydantic for contracts and Decimal for financial arithmetic. Pytest and FastAPI TestClient with HTTPX exercise the service and API.

```text
AGENTS.md                       Engineering and phase rules
backend/
  app/
    main.py                     FastAPI app, release version and health
    routers/financial_router.py HTTP and numeric JSON encoding
    schemas/financial_schema.py Request and response validation
    services/financial_service.py  Typed financial calculations
  tests/
    test_financial_service.py
    test_financial_api.py
  requirements.txt              Runtime pins
  requirements-dev.txt          Runtime plus testing pins
```

## Windows PowerShell

Run from the repository root with Python 3.12 (tested with 3.12.7). For a new checkout, create an environment and install the development dependencies. Skip setup if the existing backend environment is ready.

```powershell
Set-Location backend
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements-dev.txt
```

For runtime only, use requirements.txt instead. No credentials or environment variables are required. From backend, start the local API.

```powershell
.\.venv\Scripts\python.exe -m uvicorn app.main:app --reload
```

Open [interactive documentation](http://127.0.0.1:8000/docs). Run the suite from backend in another terminal.

```powershell
.\.venv\Scripts\python.exe -B -m pytest -p no:cacheprovider -q tests
```

Tests run in process without a server. FastAPI's TestClient imports Starlette 1.10.0's test client, which tries `httpx2` first. With the pinned HTTPX 0.29.0 environment it falls back to `httpx` and emits a deprecation warning at import. This affects the test client only. Keep the warning visible and evaluate `httpx2` with the full API suite during an approved dependency update.

## HTTP API

| Method | Path | Result |
| --- | --- | --- |
| GET | / | Welcome message |
| GET | /api/v1/health | Service status and application version |
| POST | /api/v1/financial/calculate | Profits and percentage margins |

Example PowerShell request with a JSON body

```powershell
$body = '{"revenue":200,"cost_of_goods_sold":40,"operating_expenses":25,"interest_expense":5,"taxes":6}'
Invoke-RestMethod -Method Post -Uri http://127.0.0.1:8000/api/v1/financial/calculate -ContentType application/json -Body $body
```

Equivalent JSON response

```json
{
  "gross_profit": 160,
  "operating_profit": 135,
  "net_profit": 124,
  "gross_profit_margin": 80,
  "operating_profit_margin": 67.5,
  "net_profit_margin": 62
}
```

## Rules and precision

All five fields are required and must use one currency and reporting period. Enter expenses as positive deductions or zero. No credits, currency conversion or other income categories are modeled.

- Gross profit equals revenue minus cost of goods sold. Operating profit subtracts operating expenses from gross profit. Net profit subtracts interest expense and taxes from operating profit. Losses are valid.
- Each margin equals 100 times the corresponding profit divided by revenue. A value of 25 means 25%. With zero revenue all three margins are null, even if profits are zero. Break-even with positive revenue yields numeric zero.
- Send JSON numbers or numeric decimal strings, including scientific notation. Numeric strings preserve precision when a client cannot construct an exact number. No currency symbols, grouping separators or underscores.
- Amounts follow NUMERIC(20,4) bounds, from 0 through 9999999999999999.9999, with at most 16 whole digits and four fractional places excluding redundant trailing zeros. Excess precision is rejected. Output losses can exceed the input magnitude.
- Invalid fields return HTTP 422 with field locations and messages. Missing, null, negative, boolean, non-finite, malformed, out-of-range and unknown fields are rejected.
- The financial route reads numeric tokens as text before Decimal validation. Python callers should prefer Decimal, integers or decimal strings. Legacy float inputs use their string representation, which cannot restore previously lost precision.
- The service uses 50 significant digits for intermediate arithmetic. Monetary subtraction is exact within the supported domain. Only final percentage margins are rounded, to ten fractional places using round-half-even. An exact tie goes to the nearest even final digit. Very small nonzero margins can round to zero.
- Responses carry finite decimal values as unquoted JSON numbers. Ordinary JavaScript numbers and many JSON parsers may lose precision. For exact consumption, use a decimal-aware parser on the original response text. Apply currency or chart display rounding separately.

## Roadmap

Next planned work covers PostgreSQL, SQLAlchemy, Alembic, authenticated business isolation and reporting periods. Later phases add full statements and ratios, React with TypeScript, Vite and Recharts, evidence-backed document imports, separate forecasts and anomaly detection, grounded AI summaries, pgvector retrieval, read-only tools, reports and deployment. Hosting remains undecided.
