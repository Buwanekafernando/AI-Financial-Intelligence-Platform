"""Caller holds a shared lock on the business across all source reads."""
from datetime import date, timedelta
from decimal import Decimal

from sqlalchemy import select

from app.db.models import Period
from app.db.schema_v1 import statements as st
from app.financial.metrics_v1 import calculate, change, comparable, frequency
from app.services.statements import Invalid, approved, resolve, rows


def facts(db, period, currency, balance_only=False):
    data, sources = {}, []
    for item in approved(db, period):
        if balance_only and item.statement_type != "balance":
            continue
        if item.currency != currency or item.reporting_scope != "standalone":
            raise Invalid("Incompatible reporting scope or currency")
        values, excluded, totals, issues = resolve(item, rows(db, period, item))
        if any(i["severity"] == "error" for i in issues):
            raise Invalid("Invalid approved revision")
        sources.append(item.id)
        data.update(values)
        data.update({code: Decimal(0) for code in excluded})
        data.update({k:v for k,v in totals.items() if k != "difference"})
    return data, sorted(sources)


def snapshot(db, period, currency, compare_to=None):
    data, sources = facts(db, period, currency)
    candidates = db.scalars(select(Period).where(
        Period.business_id == period.business_id,
        Period.end_date == (period.start_date - timedelta(days=1) if period.start_date > date.min else None)
    ).order_by(Period.id)).all()
    balances, opening_ids, prior, prior_ids = [], [], {}, []
    for candidate in candidates:
        opening, keys = facts(db, candidate, currency, True)
        if keys:
            balances.append(opening)
            opening_ids.extend(keys)
        if compare_to is None and comparable(period, candidate):
            prior, prior_ids = facts(db, candidate, currency)
    if compare_to and comparable(period, compare_to):
        prior, prior_ids = facts(db, compare_to, currency)
    consistent = all(x == balances[0] for x in balances)
    metrics = calculate(data, balances[0] if balances and consistent else {}, prior)
    if not consistent:
        for metric in metrics.values():
            if metric["reason"] == "MISSING_OPENING_BALANCE":
                metric["reason"] = "AMBIGUOUS_OPENING_BALANCE"
    return dict(business_id=period.business_id, period_id=period.id, currency=currency,
                frequency=frequency(period), taxonomy_version="1", calculation_version="1",
                source_revisions=sources, opening_revisions=opening_ids, baseline_revisions=prior_ids,
                metrics=metrics), data


def compare(db, period, previous, currency):
    current, data = snapshot(db, period, currency, previous)
    baseline, prior = snapshot(db, previous, currency)
    result = dict(current=current, previous=baseline, changes={}, trends={})
    if not comparable(period, previous) or not data or not prior:
        result["reason"] = "INCOMPARABLE_PERIODS" if not comparable(period, previous) else "MISSING_APPROVED_STATEMENT"
        return result
    for key in ("revenue", "operating_expenses", "gross_profit", "operating_profit", "net_profit",
                "total_assets", "total_liabilities", "total_equity", "net_movement"):
        result["changes"][key] = change(data.get(key), prior.get(key))
    for key, metric in current["metrics"].items():
        old = baseline["metrics"][key]
        delta = change(metric["value"], old["value"])
        result["trends"][key] = dict(absolute=delta["absolute"],
            unit="percentage_points" if metric["unit"] == "percentage" else metric["unit"],
            reason="MISSING_VALUE" if delta["absolute"] is None else None)
    return result
