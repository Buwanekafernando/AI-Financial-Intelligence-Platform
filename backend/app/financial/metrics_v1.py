"""All ratios use original Decimal balances, never rounded display values."""
from calendar import monthrange
from datetime import timedelta
from decimal import Decimal, localcontext

from app.financial.rules_v1 import CONTEXT, STEP


def frequency(period):
    start, end = period.start_date, period.end_date
    if start.day != 1 or end.day != monthrange(end.year, end.month)[1]:
        return None
    count = (end.year - start.year) * 12 + end.month - start.month + 1
    if count == 3 and start.month not in (1, 4, 7, 10):
        return None
    if count == 12 and start.month != 1:
        return None
    return {1: "monthly", 3: "quarterly", 12: "annual"}.get(count)


def comparable(period, previous):
    return bool(previous and frequency(period) and frequency(period) == frequency(previous)
                and previous.end_date < period.start_date)


def change(current, prior):
    with localcontext(CONTEXT):
        result = dict(absolute=None, percentage=None, reason=None)
        if current is None or prior is None:
            result["reason"] = "MISSING_VALUE"
            return result
        delta = current - prior
        result["absolute"] = delta
        if prior == 0:
            result["reason"] = "ZERO_BASELINE"
        elif prior < 0:
            result["reason"] = ("RETURN_TO_PROFIT" if current > 0 else "BREAK_EVEN" if current == 0
                                else "LOSS_NARROWED" if delta > 0 else "LOSS_WIDENED" if delta < 0
                                else "NEGATIVE_BASELINE")
        elif current < 0:
            result["reason"] = "MOVED_INTO_LOSS"
        else:
            result["percentage"] = (100 * delta / prior).quantize(STEP)
        return result


def calculate(data, opening, prior):
    result = {}

    def emit(key, unit, value, reason=None):
        result[key] = dict(unit=unit, value=value, reason=reason,
                           status="available" if value is not None else
                           "undefined" if reason in ("ZERO_DENOMINATOR", "NON_POSITIVE_EQUITY")
                           else "unavailable")

    def ratio(key, numerator, denominator, percent=False, reason=None):
        value = None
        if not reason:
            if numerator is None or denominator is None:
                reason = "MISSING_ACCOUNT"
            elif denominator <= 0:
                reason = "ZERO_DENOMINATOR" if denominator == 0 else "NEGATIVE_DENOMINATOR"
            else:
                value = (numerator * (100 if percent else 1) / denominator).quantize(STEP)
        emit(key, "percentage" if percent else "multiple", value, reason)

    with localcontext(CONTEXT):
        get = data.get
        revenue = get("revenue")
        for key in ("gross_profit", "operating_profit", "net_profit"):
            ratio(key + "_margin", get(key), revenue, True)
        for key, numerator, base, percent in [
            ("return_on_assets", "net_profit", "total_assets", True),
            ("return_on_equity", "net_profit", "total_equity", True),
            ("asset_turnover", "revenue", "total_assets", False),
            ("inventory_turnover", "IS_COGS", "BS_INVENTORY", False),
            ("receivables_turnover", "IS_NET_CREDIT_SALES", "BS_RECEIVABLES", False),
        ]:
            start, end = opening.get(base), get(base)
            reason = None
            average = None
            if start is None:
                reason = "MISSING_OPENING_BALANCE"
            elif end is not None:
                average = (start + end) / 2
                if base == "total_equity" and min(start, end) <= 0:
                    reason = "NON_POSITIVE_EQUITY"
            if numerator == "IS_NET_CREDIT_SALES" and get(numerator) is None:
                reason = "MISSING_CREDIT_SALES"
            ratio(key, get(numerator), average, percent, reason)
        cl = get("current_liabilities")
        ratio("current_ratio", get("current_assets"), cl)
        quick = debt = None
        if cl is not None:
            quick = data["BS_CASH"] + data["BS_RECEIVABLES"]
            debt = data["BS_SHORT_DEBT"] + data["BS_LONG_DEBT"]
        ratio("quick_ratio", quick, cl)
        ratio("cash_ratio", get("BS_CASH"), cl)
        emit("working_capital", "currency", get("working_capital"), "MISSING_ACCOUNT" if cl is None else None)
        ratio("debt_to_equity", debt, get("total_equity"), reason=(
            "NON_POSITIVE_EQUITY" if data.get("total_equity", 1) <= 0 else None))
        ratio("debt_to_assets", debt, get("total_assets"), True)
        ratio("interest_coverage", get("operating_profit"), get("IS_INTEREST_EXPENSE"))
        ratio("operating_cash_flow_margin", get("CF_OPERATING"), revenue, True)
        if "CF_CAPEX" in data and "CF_OPERATING" in data:
            emit("free_cash_flow", "currency", data["CF_OPERATING"] - data["CF_CAPEX"])
        else:
            emit("free_cash_flow", "currency", None, "MISSING_CAPEX" if "CF_CAPEX" not in data else "MISSING_ACCOUNT")
        for metric, key in [("revenue", "revenue"), ("net_profit", "net_profit"),
                            ("operating_expense", "operating_expenses")]:
            delta = change(get(key), prior.get(key))
            emit(metric + "_growth", "percentage", delta["percentage"], delta["reason"])
        return result
