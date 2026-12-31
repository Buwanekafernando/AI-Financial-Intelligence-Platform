"""Mutating callers hold the tenant row lock through transaction commit."""
from datetime import UTC, date, datetime, timedelta
from uuid import uuid4

from sqlalchemy import delete, insert, select, update

from app.db.models import Period
from app.db.repositories import Conflict
from app.db.schema_v1 import accounts, events, findings, lines, statements as st
from app.financial.accounts_v1 import ACCOUNTS
from app.financial.rules_v1 import evaluate, finding


class Invalid(Exception):
    pass


class Missing(Exception):
    pass


def required(row):
    if row is None:
        raise Missing
    return row


def scoped(table, period):
    return (table.c.business_id == period.business_id) & (table.c.period_id == period.id)


def fetch(db, period, key):
    return required(db.execute(select(st).where(scoped(st, period), st.c.id == key)).mappings().first())


def open_period(period):
    if period.status != "open":
        raise Conflict


def audit(db, period, user, action, item=None, old=None, reason=None, line=None):
    db.execute(insert(events).values(
        id=uuid4(), business_id=period.business_id, period_id=period.id, actor_id=user.id,
        action=action, statement_id=item.id if item else None, reason=reason,
        resource_type="line" if line else "statement" if item else "period",
        resource_id=line or (item.id if item else period.id), previous_status=old,
        new_status=item.status if item else period.status,
        change_summary={"version": item.version} if item else {},
    ))


def rows(db, period, item):
    return db.execute(select(lines, accounts.c.code).join(
        accounts, lines.c.account_definition_id == accounts.c.id
    ).where(scoped(lines, period), lines.c.statement_id == item.id).order_by(accounts.c.code)).mappings().all()


def resolve(item, records):
    if (item.calculation_version, item.taxonomy_version) != ("1", "1"):
        raise Invalid("Unsupported historical policy")
    values = {x.code: x.amount for x in records if x.state == "reported"}
    excluded = {x.code for x in records if x.state == "not_applicable"}
    totals, issues = evaluate(item.statement_type, values, excluded)
    return values, excluded, totals, issues


def detail(db, period, item):
    records = rows(db, period, item)
    _, _, totals, issues = resolve(item, records)
    return dict(item, lines=[dict(x) for x in records], totals=totals, component_findings=issues)


def line_values(item, line):
    spec = ACCOUNTS[line.code]
    if spec["statement_type"] != item.statement_type:
        raise Invalid("Account classification mismatch")
    return dict(account_definition_id=spec["id"], **line.model_dump(exclude={"code"}))


def add_line(db, period, item, line):
    values = line_values(item, line)
    if db.scalar(select(lines.c.id).where(scoped(lines, period), lines.c.statement_id == item.id,
                                         lines.c.account_definition_id == values["account_definition_id"])):
        raise Conflict
    key = uuid4()
    db.execute(insert(lines).values(id=key, business_id=item.business_id, period_id=period.id,
        statement_id=item.id, statement_type=item.statement_type, taxonomy_version="1", **values))
    return key


def create(db, tenant, period, user, data, previous=None):
    open_period(period)
    kind = previous.statement_type if previous else data.statement_type
    latest = db.execute(select(st).where(scoped(st, period), st.c.statement_type == kind)
                        .order_by(st.c.revision_number.desc())).mappings().first()
    if previous:
        if latest.id != previous.id or previous.status not in ("approved", "rejected"):
            raise Conflict
    elif latest:
        raise Conflict
    key = uuid4()
    item = db.execute(insert(st).values(
        id=key, business_id=tenant.id, period_id=period.id, statement_type=kind,
        currency=tenant.base_currency, reporting_scope="standalone", created_by=user.id,
        series_id=previous.series_id if previous else key, status="draft", version=1,
        revision_number=previous.revision_number+1 if previous else 1,
        previous_revision_id=previous.id if previous else None,
        taxonomy_version="1", calculation_version="1", source_type="manual",
        notes=previous.notes if previous else data.notes,
    ).returning(st)).mappings().one()
    if previous:
        for row in rows(db, period, previous):
            db.execute(insert(lines).values(
                **{k: row[k] for k in lines.c.keys() if k not in
                   ("id","statement_id","created_at","updated_at")},
                id=uuid4(), statement_id=key))
    else:
        for line in data.lines:
            add_line(db, period, item, line)
    audit(db, period, user, "revision_created" if previous else "statement_created", item)
    return detail(db, period, item)


def transition(db, period, user, item, action, *, reason=None, line=None, **values):
    open_period(period)
    updated = db.execute(update(st).where(scoped(st, period), st.c.id == item.id,
        st.c.version == item.version).values(version=item.version+1, updated_at=datetime.now(UTC),
        **values).returning(st)).mappings().first()
    if not updated:
        raise Conflict
    audit(db, period, user, action, updated, item.status, reason, line)
    return updated


def edit(db, period, user, item, version, data=None, key=None, notes=None):
    open_period(period)
    if item.status != "draft" or item.version != version:
        raise Conflict
    changes = {}
    if notes:
        action = "statement_updated"
        changes["notes"] = notes
    elif key is None:
        key = add_line(db, period, item, data)
        action = "line_added"
    else:
        row = required(next((r for r in rows(db, period, item) if r.id == key), None))
        where = (scoped(lines, period), lines.c.statement_id == item.id, lines.c.id == key)
        if data is None:
            db.execute(delete(lines).where(*where))
            action = "line_removed"
        else:
            if row.code != data.code:
                raise Invalid("Account identity cannot change")
            db.execute(update(lines).where(*where).values(**line_values(item, data), updated_at=datetime.now(UTC)))
            action = "line_updated"
    return detail(db, period, transition(db, period, user, item, action, line=key, **changes))


def approved(db, period):
    return db.execute(select(st).where(scoped(st, period), st.c.status == "approved")).mappings().all()


def validate(db, period, user, item, batch=()):
    open_period(period)
    if item.status not in ("draft", "submitted"):
        raise Conflict
    values, _, _, issues = resolve(item, rows(db, period, item))
    others = {x.statement_type: x for x in [*approved(db, period), *batch]}
    if item.statement_type in ("cash_flow", "balance"):
        cash = item.statement_type == "cash_flow"
        other = others.get("balance" if cash else "cash_flow")
        a, b = ("CF_CLOSING_CASH", "BS_CASH") if cash else ("BS_CASH", "CF_CLOSING_CASH")
        if other and a in values:
            counterpart = {r.code:r.amount for r in rows(db, period, other)}.get(b)
            if counterpart is not None and values[a] != counterpart:
                issues.append(finding("CROSS_STATEMENT_CASH_MISMATCH", "Cash balances disagree",
                                      [a,b], counterpart, values[a]))
        elif not other:
            issues.append(finding("MISSING_COUNTERPART", "No approved cash counterpart", [b], severity="warning"))
        if cash and "CF_OPENING_CASH" in values and period.start_date > date.min:
            prior = db.execute(select(st.c.id, lines.c.amount).select_from(st)
                .join(Period, Period.id == st.c.period_id).join(lines, lines.c.statement_id == st.c.id)
                .where(st.c.business_id == period.business_id, Period.business_id == period.business_id,
                       Period.end_date == period.start_date - timedelta(days=1),
                       st.c.currency == item.currency, st.c.status == "approved",
                       lines.c.account_definition_id == ACCOUNTS["CF_CLOSING_CASH"]["id"])).all()
            for key, closing in prior:
                if closing != values["CF_OPENING_CASH"]:
                    issues.append(finding("CASH_CONTINUITY_GAP", f"Prior closing cash differs ({key})",
                                          ["CF_OPENING_CASH"], closing, values["CF_OPENING_CASH"], "warning"))
    run = uuid4()
    for issue in issues:
        issue.update(id=uuid4(), statement_id=item.id, business_id=period.business_id, period_id=period.id,
                     validation_run_id=run, statement_version=item.version, rule_version="1")
        db.execute(insert(findings).values(**issue))
    audit(db, period, user, "validated", item)
    return issues


def decide(db, period, user, items, action, reason=None):
    open_period(period)
    if any(x.status != ("draft" if action == "submitted" else "submitted") for x in items):
        raise Conflict
    if action != "rejected":
        issues = [i for item in items for i in validate(db, period, user, item, items)]
        # Corrections can be submitted together with a pending counterpart mismatch.
        # Approval always checks the entire proposed replacement set.
        if any(i["severity"] == "error" and not (
                action == "submitted" and i["validation_code"] == "CROSS_STATEMENT_CASH_MISMATCH"
        ) for i in issues):
            raise Invalid(issues)
    result = []
    for item in items:
        if action == "approved":
            for old in approved(db, period):
                if old.series_id == item.series_id:
                    transition(db, period, user, old, "superseded", status="superseded")
        now = datetime.now(UTC)
        attrs = (dict(submitted_by=user.id, submitted_at=now) if action == "submitted"
                 else dict(reviewed_by=user.id, reviewed_at=now, review_reason=reason))
        result.append(dict(transition(db, period, user, item, action, reason=reason, status=action, **attrs)))
    return result
