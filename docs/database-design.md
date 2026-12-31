# Identity, tenancy and reporting periods

## Relationships

```mermaid
erDiagram
    USERS ||--o{ BUSINESS_MEMBERSHIPS : holds
    BUSINESSES ||--|{ BUSINESS_MEMBERSHIPS : authorizes
    BUSINESSES ||--o{ FINANCIAL_PERIODS : reports
    USERS {
        uuid id PK
        varchar email UK
        varchar password_hash
        boolean active
    }
    BUSINESSES {
        uuid id PK
        varchar name
        varchar base_currency
    }
    BUSINESS_MEMBERSHIPS {
        uuid id PK
        uuid user_id FK
        uuid business_id FK
        varchar role
    }
    FINANCIAL_PERIODS {
        uuid id PK
        uuid business_id FK
        varchar name
        date start_date
        date end_date
        varchar status
    }
```

## Storage and constraints

Revision `0001` creates all four tables. All columns are required. IDs are application-generated UUIDv4 primary keys. Every table records created_at, and all except memberships also record updated_at. PostgreSQL TIMESTAMPTZ stores instants. Connections use UTC. Server defaults use now(), and SQLAlchemy emits now() on updates. Direct SQL writers must maintain updated_at themselves.

| Table | Rules and indexes |
| --- | --- |
| users | Unique indexed email, normalized lowercase and trimmed, 3–254 characters in storage. API validates email syntax. Password hashes are encoded Argon2id strings. Active defaults to true. |
| businesses | Trimmed nonempty name, maximum 150 characters. Base currency defaults to LKR. Database and API allow LKR, USD, EUR, GBP and INR. |
| business_memberships | Unique (business_id, user_id) supports tenant scans and membership lookup. Separate user_id index supports listing a user's businesses. Roles are owner, admin, analyst and viewer. |
| financial_periods | Name rules match businesses. Inclusive dates require start_date <= end_date. Unique (business_id, start_date, end_date) supports tenant and date lookup. Status defaults to open and can be closed. |

All foreign keys use ON DELETE RESTRICT. Membership removal deletes the link only. No user, business or reporting-period deletion API exists. Do not run downgrade on retained data. It drops the foundation tables.

## Isolation and transaction boundaries

The application is the authorization boundary. PostgreSQL row-level security is not configured. A valid JWT identifies an active user. Business listing joins memberships by user ID. A single-business operation resolves the business through that user's membership. Every child lookup includes business_id and child ID. Returning 404 for foreign resources conceals their existence. Members without the necessary role receive 403.

One synchronous SQLAlchemy session and transaction serve each persistent request. Function-scoped dependency cleanup commits before sending a successful response and rolls back on exceptions. Explicit flushes surface uniqueness conflicts as HTTP 409. Business creation flushes the business and owner link in the same transaction.

Mutations lock the authorized business row, then reread the actor's role. This serializes membership changes and period closure with other writes for that business under PostgreSQL READ COMMITTED. Final-owner protection and closed-state transitions are enforced by the application. Direct writes could bypass these rules. Keep database privileges limited. A second owner can be granted by an existing owner. Admins can only manage non-owners.

## Verification and future financial statements

The test runner uses a temporary PostgreSQL cluster. A fixture creates a separate random database, upgrades, downgrades to base, verifies removal, upgrades again and runs Alembic check. Separate SQL tests exercise check constraints and restricted deletion because autogeneration does not compare all constraint expressions.

Before adding statements, give periods a unique (business_id, id) key and reference it with a composite foreign key from statements. Scope every statement and line to its tenant. Lock the same business when checking period status. Preserve approved revisions, currency and source evidence. Prevent currency changes from reinterpreting historical values. Keep forecasts separate from actuals and calculate metrics through the existing Decimal service.

## Revision 0002

```mermaid
erDiagram
    BUSINESSES ||--o{ FINANCIAL_PERIODS : owns
    FINANCIAL_PERIODS ||--o{ FINANCIAL_STATEMENTS : contains
    FINANCIAL_STATEMENTS o|--o| FINANCIAL_STATEMENTS : precedes
    FINANCIAL_STATEMENTS ||--o{ STATEMENT_LINE_ITEMS : contains
    ACCOUNT_DEFINITIONS ||--o{ STATEMENT_LINE_ITEMS : classifies
    FINANCIAL_STATEMENTS ||--o{ STATEMENT_VALIDATION_RESULTS : checks
    FINANCIAL_PERIODS ||--o{ FINANCIAL_AUDIT_EVENTS : records
    FINANCIAL_STATEMENTS o|--o{ FINANCIAL_AUDIT_EVENTS : references
    USERS ||--o{ FINANCIAL_AUDIT_EVENTS : acts
```

The five v1 financial tables are declared with SQLAlchemy Core in backend/app/db/schema_v1.py. All use UUIDs and TIMESTAMPTZ. References restrict deletion. No metric cache exists.

- financial_statements stores one revision per row. Business, period, statement type, currency, standalone scope and revision number are unique together. A first revision uses its own ID as series ID. The composite parent key matches the same context and series at the generated previous number n−1. Strict descent prevents cycles. Unique predecessor IDs prevent forks. Partial unique indexes allow at most one active draft/submission and one approved revision.
- statement_line_items references the business-period-revision tuple. Separate composite keys enforce statement type and taxonomy matching. Unique revision/account pairs carry an exact amount or a documented exclusion, optional source label and reserved JSON source evidence.
- account_definitions is global, unique by code and taxonomy version. Read-only for runtime. Seeded classification and sign policies drive line guards.
- statement_validation_results groups structured checks by run and content version with wider NUMERIC(24,4) differences. Successful runs with no findings leave a validation audit event. Failed transitions roll back their findings. Use explicit validation to persist findings separately.
- financial_audit_events stores actor, tenant, period, optional revision, resource ID, action, state transition, content version and reason. Both history tables index business, period, revision and creation time. Inserts share the mutation transaction. Triggers disallow update and delete.

PostgreSQL guards enforce draft-only line writes, fixed identity and dates, sequential lineage, allowed transitions, complete component sets at submission, manager review and a replacement approval before supersession commits. Deferred triggers require lifecycle events. The authenticated API sets transaction-local actor context. A database login alone is not an independent user identity. See [limitations](technical-debt.md).

Analysis holds a shared business lock until all statements, opening snapshots and comparison sources have been read. All authorized writes and membership changes take the conflicting exclusive business lock and recheck permissions. This gives a consistent set for cooperating API transactions at READ COMMITTED. Keep future writers on the same protocol.

Future extraction should create drafts with reviewed document, page and cell references. Future forecasts must store separate predictions and training cutoffs. Future AI tools must authorize membership and cite approved revision IDs and source evidence. Never use generated text as accounting input without validation.
