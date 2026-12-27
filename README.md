# AI Financial Intelligence Platform

A financial analysis platform for small and medium-sized businesses. Phase 2 adds PostgreSQL-backed users, businesses, memberships and reporting periods. The public profitability calculator remains stateless. Use synthetic data locally.

## Architecture and repository

The Python modular monolith uses FastAPI and Uvicorn for HTTP, Pydantic for contracts and Decimal for financial arithmetic. Pytest and FastAPI TestClient with HTTPX exercise the service and API.

```text
AGENTS.md                       Engineering and phase rules
backend/
  .env.example                  Local configuration template
  alembic.ini                   Online migration configuration
  migrations/                   Versioned PostgreSQL schema
  app/
    core/                       Settings, Argon2id and JWT
    db/                         Models, sessions and repositories
    routers/auth.py             Identity and authorization
    routers/businesses.py       Businesses, memberships and periods
    schemas/platform.py         Persistent API contracts
    services/business.py        Owner and membership rules
    services/periods.py         Period lifecycle
    main.py                     FastAPI app, release version and health
    routers/financial_router.py HTTP and numeric JSON encoding
    schemas/financial_schema.py Request and response validation
    services/financial_service.py  Typed financial calculations
  tests/
    integration/                PostgreSQL API and migration tests
    run_postgres.py             Temporary Windows PostgreSQL runner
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

For runtime only, use requirements.txt instead. Only the public calculator, welcome and health routes work without persistent configuration. For the complete API, finish the PostgreSQL setup below before starting Uvicorn from backend.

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

## PostgreSQL on Windows

Run from backend. PostgreSQL 18 command-line utilities were verified locally. If necessary add the installed PostgreSQL bin directory to the current shell's PATH. Check the server before creating anything. Use new names if the example role or database already exists. Stop on errors and never repurpose an existing database.

```powershell
pg_isready -h 127.0.0.1 -p 5432
createuser -h 127.0.0.1 -U postgres --pwprompt --no-superuser --no-createdb --no-createrole afi_dev
createdb -h 127.0.0.1 -U postgres -O afi_dev afi_dev
if (!(Test-Path .env)) { Copy-Item .env.example .env }
```

Set these values in the ignored backend/.env file or process environment. Environment values take precedence. Restart the API after changes.

| Variable | Purpose |
| --- | --- |
| DATABASE_URL | Development connection using postgresql+psycopg://afi_dev:URL_ENCODED_PASSWORD@127.0.0.1:5432/afi_dev. Percent-encode reserved password characters. |
| JWT_SECRET | Independent random signing secret. Use at least 32 random bytes. The example below sets a temporary process value without displaying it. |
| ISSUER / AUDIENCE | Optional token identifiers, default financial-intelligence-api and financial-intelligence-client. |
| TEST_DATABASE_URL | Process only. The test runner supplies its own local maintenance URL. Never use a retained database or development credentials. |

```powershell
$env:JWT_SECRET = & .\.venv\Scripts\python.exe -c "import secrets; print(secrets.token_urlsafe(48))"
.\.venv\Scripts\python.exe -m app.db.session
.\.venv\Scripts\python.exe -m alembic upgrade head
.\.venv\Scripts\python.exe -m alembic current
.\.venv\Scripts\python.exe -m alembic check
```

The connection check runs SELECT 1. Startup never creates tables. Review generated migrations before applying them. Downgrading revision 0001 drops tables and is only exercised on disposable data. See [database design](docs/database-design.md).

### Full verification

The plain pytest command above skips PostgreSQL tests when TEST_DATABASE_URL is unset. For complete verification, run this command from backend with initdb, pg_ctl and createdb on PATH.

```powershell
.\.venv\Scripts\python.exe -B tests/run_postgres.py
```

It initializes a new temporary loopback-only cluster with SCRAM authentication and a random port, generates temporary credentials, creates afi_test, then runs the suite. The fixture creates a random child database for upgrade, downgrade, re-upgrade, schema comparison and API tests. It drops only the database it created. The runner stops its own cluster and removes its temporary directory. No existing server or .env credentials are needed.

## Authentication and business API

All paths below use /api/v1. Registration accepts a normalized, lowercased email and a 15–128 character password. Use a unique passphrase. Passwords are hashed with Argon2id. Login accepts JSON and returns a bearer token. The backend verifies the HS256 signature, required subject, issue time, expiry, issuer and audience. Tokens last 15 minutes. Log in again after expiry. Each request rechecks active status and current membership.

| Method | Path | Purpose |
| --- | --- | --- |
| POST | /auth/register | Register, 201 |
| POST | /auth/login | Authenticate, 200 |
| GET | /auth/me | Current user |
| GET, POST | /businesses | List accessible businesses or create with owner, 201 on creation |
| GET, PATCH | /businesses/{business_id} | Read or update name and currency |
| GET, POST | /businesses/{business_id}/members | List membership IDs and roles or add an existing user by email and role |
| PATCH, DELETE | /businesses/{business_id}/members/{membership_id} | Change role or remove link, 204 on removal |
| GET, POST | /businesses/{business_id}/periods | List or create periods |
| GET, PATCH | /businesses/{business_id}/periods/{period_id} | Read or update open period |
| POST | /businesses/{business_id}/periods/{period_id}/close | Close permanently |

Collections use offset=0 and limit=50 by default, with limit from 1 to 100. Creates return 201. Missing or invalid authentication returns 401. Non-members and foreign child identifiers return 404 for otherwise authorized operations. Members lacking action permission receive 403. Duplicate records, last-owner changes and closed-period writes return 409. Invalid inputs return 422 except generic login failures.

| Permission | Owner | Admin | Analyst | Viewer |
| --- | --- | --- | --- | --- |
| Read business, member links and periods | Yes | Yes | Yes | Yes |
| Edit business or manage non-owners | Yes | Yes | No | No |
| Grant or change owner role | Yes | No | No | No |
| Create or edit open periods | Yes | Yes | Yes | No |
| Close periods | Yes | Yes | No | No |

An owner must remain. Role names are lowercase. No public user directory exists. Base currency defaults to LKR. Supported uppercase codes are LKR, INR, USD, EUR and GBP, a product allowlist with no exchange-rate conversion. Dates are inclusive. A one-day period is valid. Exact same-business date duplicates are prohibited. Monthly, quarterly and annual ranges may overlap. Closed periods cannot be reopened.

### Local example

Run in a second PowerShell terminal with a new synthetic email and a generated test password. Keep the returned token in memory.

```powershell
$api = 'http://127.0.0.1:8000/api/v1'
$credentials = @{email = 'sample@example.com'; password = [guid]::NewGuid().ToString()} | ConvertTo-Json
Invoke-RestMethod "$api/auth/register" -Method Post -ContentType application/json -Body $credentials
$session = Invoke-RestMethod "$api/auth/login" -Method Post -ContentType application/json -Body $credentials
$headers = @{Authorization = "Bearer $($session.access_token)"}
Invoke-RestMethod "$api/auth/me" -Headers $headers
$company = Invoke-RestMethod "$api/businesses" -Headers $headers -Method Post -ContentType application/json -Body '{"name":"Example SME"}'
$base = "$api/businesses/$($company.id)"
Invoke-RestMethod "$base/members" -Headers $headers
Invoke-RestMethod "$base/periods" -Headers $headers -Method Post -ContentType application/json -Body '{"name":"FY 2026","start_date":"2026-01-01","end_date":"2026-12-31"}'
```

## Limitations and roadmap

Development only. Before handling customer data, address TLS, rate limits, secret rotation, backup and recovery, audit logging and defense in depth for tenant isolation. Duplicate registration can reveal an existing email. There is no email verification, password recovery, MFA, refresh token or per-token revocation. Discarding a token does not invalidate a stolen copy. The health endpoint checks application liveness only.

Next planned work covers approved financial statements, reconciliation and ratios. Frontend, ingestion, forecasting and AI remain future phases.
