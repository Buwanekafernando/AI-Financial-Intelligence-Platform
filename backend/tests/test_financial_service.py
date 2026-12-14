from app.services.financial_service import (
    calculate_gross_profit,
    calculate_operation_profit,
    calculate_net_profit,
    calculate_gross_profit_margin,
    calculate_operating_profit_margin,
    calculate_net_profit_margin
)
import pytest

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
    result = calculate_operating_profit_margin(
        0, 400000, 250000
    )
    assert result is None


def test_net_profit_margin_zero_revenue():
    result = calculate_net_profit_margin(
        0, 400000, 250000, 50000, 60000
    )
    assert result is None


def test_gross_profit_margin_loss():
    result = calculate_gross_profit_margin(
        500000, 600000
    )
    assert result == pytest.approx(-20.0)


def test_gross_profit_margin_break_even():
    result = calculate_gross_profit_margin(
        500000, 500000
    )
    assert result == pytest.approx(0.0)
    