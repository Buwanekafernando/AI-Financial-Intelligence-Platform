from decimal import Decimal

import pytest

from app.services.financial_service import (
    analyze_income_statement,
    calculate_gross_profit,
    calculate_operation_profit,
    calculate_net_profit,
    calculate_gross_profit_margin,
    calculate_operating_profit_margin,
    calculate_net_profit_margin
)


def test_calculate_gross_profit():
    revenue = 1000000
    cost_of_goods_sold = 400000

    result = calculate_gross_profit(revenue, cost_of_goods_sold)

    assert result == pytest.approx(600000)


def test_calculate_operation_profit():
    revenue = 1000000
    cost_of_goods_sold = 400000
    operating_expenses = 250000

    result = calculate_operation_profit(revenue, cost_of_goods_sold, operating_expenses)

    assert result == pytest.approx(350000)


def test_calculate_net_profit():
    revenue = 1000000
    cost_of_goods_sold = 400000
    operating_expenses = 250000
    interest_expense = 50000
    taxes = 60000

    result = calculate_net_profit(revenue, cost_of_goods_sold, operating_expenses, interest_expense, taxes)

    assert result == pytest.approx(240000)


def test_calculate_gross_profit_margin():
    revenue = 1000000
    cost_of_goods_sold = 400000

    result = calculate_gross_profit_margin(revenue, cost_of_goods_sold)

    assert result == pytest.approx(60.0)


def test_calculate_operating_profit_margin():
    revenue = 1000000
    cost_of_goods_sold = 400000
    operating_expenses = 250000

    result = calculate_operating_profit_margin(revenue, cost_of_goods_sold, operating_expenses)

    assert result == pytest.approx(35.0)


def test_calculate_net_profit_margin():
    revenue = 1000000
    cost_of_goods_sold = 400000
    operating_expenses = 250000
    interest_expense = 50000
    taxes = 60000

    result = calculate_net_profit_margin(revenue, cost_of_goods_sold, operating_expenses, interest_expense, taxes)

    assert result == pytest.approx(24.0)


def test_gross_profit_margin_zero_revenue():
    result = calculate_gross_profit_margin(0, 400000)
    assert result is None


def test_operating_profit_margin_zero_revenue():
    result = calculate_operating_profit_margin(0, 400000, 250000)
    assert result is None


def test_net_profit_margin_zero_revenue():
    result = calculate_net_profit_margin(0, 400000, 250000, 50000, 60000)
    assert result is None


def test_gross_profit_margin_loss():
    result = calculate_gross_profit_margin(500000, 600000)
    assert result == pytest.approx(-20.0)


def test_gross_profit_margin_break_even():
    result = calculate_gross_profit_margin(500000, 500000)
    assert result == pytest.approx(0.0)


@pytest.mark.parametrize("inputs, profits, margins", [
    ((1000000, 400000, 250000, 50000, 60000), (600000, 350000, 240000), (60, 35, 24)),
    ((0, 4, 3, 2, 1), (-4, -7, -10), (None,) * 3),
    ((0,) * 5, (0,) * 3, (None,) * 3),
    ((20, 0, 0, 0, 0), (20,) * 3, (100,) * 3),
    ((20, 15, 10, 2, 1), (5, -5, -8), (25, -25, -40)),
    ((20, 15, 2, 4, 1), (5, 3, -2), (25, 15, -10)),
    ((20, 15, 5, 0, 1), (5, 0, -1), (25, 0, -5)),
    ((20, 15, 2, 2, 1), (5, 3, 0), (25, 15, 0)),
    ((0.3, 0.1, 0.2, 0, 0), (Decimal("0.2"), 0, 0), (Decimal("66.6666666667"), 0, 0)),
])
def test_analysis(inputs, profits, margins):
    keys = ("revenue", "cost_of_goods_sold", "operating_expenses", "interest_expense", "taxes")
    result = analyze_income_statement(dict(zip(keys, inputs)))
    names = ("gross_profit", "operating_profit", "net_profit")
    assert tuple(result[key] for key in names) == profits
    assert tuple(result[key + "_margin"] for key in names) == margins
    assert all(v is None or isinstance(v, Decimal) for v in result.values())


def test_extreme_margin_and_exact_subtraction():
    maximum = Decimal("9999999999999999.9999")
    minimum = Decimal("0.0001")
    assert calculate_gross_profit(maximum, minimum) == Decimal("9999999999999999.9998")
    assert calculate_gross_profit_margin(minimum, maximum) == Decimal("-9999999999999999999800")


@pytest.mark.parametrize("cost, expected", [(8191, "0.0122070312"), (8189, "0.0366210938")])
def test_half_even_rounding(cost, expected):
    assert calculate_gross_profit_margin(8192, cost) == Decimal(expected)
