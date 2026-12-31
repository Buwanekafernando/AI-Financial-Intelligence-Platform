"""Preserve v1 behavior and golden vectors when adding a new ruleset."""
from decimal import Context, Decimal, ROUND_HALF_EVEN, localcontext

from app.financial.accounts_v1 import ACCOUNTS, GROUPS
from app.services.financial_service import calculate_gross_profit

CONTEXT = Context(prec=50, rounding=ROUND_HALF_EVEN)
STEP = Decimal("0.0000000001")


def finding(code, message, refs, expected=None, actual=None, severity="error"):
    return dict(validation_code=code, message=message, account_references=refs,
                severity=severity, expected_value=expected, actual_value=actual,
                difference=None if expected is None or actual is None else actual - expected)


def evaluate(kind, values, excluded=()):
    """Only explicitly justified exclusions may contribute the additive identity."""
    with localcontext(CONTEXT):
        data = dict(values)
        issues = []
        for code, meta in ACCOUNTS.items():
            if meta["statement_type"] != kind or not meta["required"]:
                continue
            if code in excluded and meta["allow_na"]:
                data[code] = Decimal(0)
            elif data.get(code) is None:
                issues.append(finding("REQUIRED_ACCOUNT_MISSING", "Supply a value or permitted exclusion", [code]))
        if issues:
            return {}, issues
        totals = {}
        if kind == "income":
            revenue = data["IS_REVENUE"]
            gross = calculate_gross_profit(revenue, data["IS_COGS"])
            expenses = data["IS_OPEX"] + data["IS_DA"] + data["IS_OTHER_OP_EXPENSE"]
            operating = gross - expenses + data["IS_OTHER_OP_INCOME"]
            pbt = (operating + data["IS_FINANCE_INCOME"] - data["IS_FINANCE_COST"]
                   + data["IS_OTHER_NONOP_INCOME"] - data["IS_OTHER_NONOP_EXPENSE"])
            totals.update(revenue=revenue, gross_profit=gross, operating_expenses=expenses,
                          operating_profit=operating, pbt=pbt, net_profit=pbt-data["IS_TAX"])
            for key in ("gross_profit", "operating_profit", "net_profit"):
                totals[key + "_margin"] = ((100 * totals[key] / revenue).quantize(STEP)
                                           if revenue else None)
            for part, whole in [("IS_NET_CREDIT_SALES", "IS_REVENUE"),
                                ("IS_INTEREST_EXPENSE", "IS_FINANCE_COST")]:
                if part in data and data[part] > data[whole]:
                    issues.append(finding("COMPONENT_EXCEEDS_TOTAL", "Disclosure exceeds total",
                                          [part, whole], data[whole], data[part]))
        elif kind == "balance":
            for group, names in GROUPS[kind].items():
                if group != "reported":
                    totals[group] = sum(data["BS_" + name] for name in names.split())
            assets = totals["current_assets"] + totals["noncurrent_assets"]
            debt = totals["current_liabilities"] + totals["noncurrent_liabilities"]
            equity = totals["equity"]
            totals.update(total_assets=assets, total_liabilities=debt, total_equity=equity,
                          working_capital=totals["current_assets"] - totals["current_liabilities"],
                          difference=assets-debt-equity)
            if totals["difference"]:
                issues.append(finding("BALANCE_SHEET_UNBALANCED", "Assets differ from liabilities plus equity",
                                      list(data), debt+equity, assets))
        elif kind == "cash_flow":
            movement = data["CF_OPERATING"] + data["CF_INVESTING"] + data["CF_FINANCING"]
            expected = data["CF_OPENING_CASH"] + movement + data["CF_FX_EFFECT"]
            closing = data["CF_CLOSING_CASH"]
            totals.update(net_movement=movement, expected_closing_cash=expected, difference=closing-expected)
            if closing != expected:
                issues.append(finding("CASH_FLOW_UNRECONCILED", "Closing cash differs from cash bridge",
                                      list(data), expected, closing))
        else:
            raise ValueError("Unknown statement type")
        for key in ("equity", "operating_profit", "working_capital"):
            if totals.get(key, 0) < 0:
                issues.append(finding("NEGATIVE_" + key.upper(), "Negative " + key.replace("_", " "),
                                      list(data), actual=totals[key], severity="warning"))
        for code, value in data.items():
            if "_REPORTED_" in code:
                expected = totals[code.split("_REPORTED_")[1].lower()]
                if value != expected:
                    issues.append(finding("SUBTOTAL_MISMATCH", "Reported subtotal differs from components",
                                          [code], expected, value))
        return totals, issues
