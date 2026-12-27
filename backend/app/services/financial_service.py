"""Deterministic profitability calculations. Inputs are validated at the API boundary."""

from decimal import Context, Decimal, ROUND_HALF_EVEN, localcontext
from typing import TypedDict

MONEY_DIGITS = 20
MONEY_PLACES = 4
RATIO_STEP = Decimal("0.0000000001")
# Allows 22 integer percentage digits, 10 fractional digits and guard digits.
CALCULATION = Context(prec=50, rounding=ROUND_HALF_EVEN)
Amount = Decimal | int | float | str


class IncomeStatement(TypedDict):
    revenue: Amount
    cost_of_goods_sold: Amount
    operating_expenses: Amount
    interest_expense: Amount
    taxes: Amount


class Analysis(TypedDict):
    gross_profit: Decimal
    operating_profit: Decimal
    net_profit: Decimal
    gross_profit_margin: Decimal | None
    operating_profit_margin: Decimal | None
    net_profit_margin: Decimal | None


def _amount(value: Amount) -> Decimal:
    result = Decimal(str(value))
    if not result.is_finite():
        raise ValueError("Amounts must be finite")
    return result


def _margin(profit: Decimal, revenue: Decimal) -> Decimal | None:
    if not revenue:
        return None
    with localcontext(CALCULATION):
        return (profit * 100 / revenue).quantize(RATIO_STEP)


def calculate_gross_profit(revenue: Amount, cost_of_goods_sold: Amount) -> Decimal:
    with localcontext(CALCULATION):
        return _amount(revenue) - _amount(cost_of_goods_sold)


def calculate_operation_profit(
    revenue: Amount, cost_of_goods_sold: Amount, operating_expenses: Amount
) -> Decimal:
    with localcontext(CALCULATION):
        return calculate_gross_profit(revenue, cost_of_goods_sold) - _amount(operating_expenses)


def calculate_net_profit(
    revenue: Amount, cost_of_goods_sold: Amount, operating_expenses: Amount,
    interest_expense: Amount, taxes: Amount,
) -> Decimal:
    with localcontext(CALCULATION):
        operating = calculate_operation_profit(revenue, cost_of_goods_sold, operating_expenses)
        return operating - _amount(interest_expense) - _amount(taxes)


def calculate_gross_profit_margin(revenue: Amount, cost_of_goods_sold: Amount) -> Decimal | None:
    return _margin(calculate_gross_profit(revenue, cost_of_goods_sold), _amount(revenue))


def calculate_operating_profit_margin(
    revenue: Amount, cost_of_goods_sold: Amount, operating_expenses: Amount
) -> Decimal | None:
    profit = calculate_operation_profit(revenue, cost_of_goods_sold, operating_expenses)
    return _margin(profit, _amount(revenue))


def calculate_net_profit_margin(
    revenue: Amount, cost_of_goods_sold: Amount, operating_expenses: Amount,
    interest_expense: Amount, taxes: Amount,
) -> Decimal | None:
    profit = calculate_net_profit(
        revenue, cost_of_goods_sold, operating_expenses, interest_expense, taxes
    )
    return _margin(profit, _amount(revenue))


def analyze_income_statement(financial_data: IncomeStatement) -> Analysis:
    with localcontext(CALCULATION):
        revenue = _amount(financial_data["revenue"])
        gross = calculate_gross_profit(revenue, financial_data["cost_of_goods_sold"])
        operating = gross - _amount(financial_data["operating_expenses"])
        net = operating - _amount(financial_data["interest_expense"]) - _amount(financial_data["taxes"])
        return {
            "gross_profit": gross,
            "operating_profit": operating,
            "net_profit": net,
            "gross_profit_margin": _margin(gross, revenue),
            "operating_profit_margin": _margin(operating, revenue),
            "net_profit_margin": _margin(net, revenue),
        }
