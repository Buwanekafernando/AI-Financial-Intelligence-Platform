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
