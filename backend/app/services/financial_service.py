import json


def calculate_gross_profit(revenue:float,cost_of_goods_sold:float) -> float:
    gross_profit = revenue - cost_of_goods_sold
    return gross_profit

def calculate_operation_profit(revenue:float, cost_of_goods_sold:float, operating_expenses:float) -> float:
    gross_profit = calculate_gross_profit(revenue, cost_of_goods_sold)
    operation_profit = gross_profit - operating_expenses
    return operation_profit

def calculate_net_profit(revenue:float, cost_of_goods_sold:float, operating_expenses:float, interest_expense:float, taxes:float) -> float:
    operation_profit = calculate_operation_profit(revenue, cost_of_goods_sold, operating_expenses)
    net_profit = operation_profit - interest_expense - taxes
    return net_profit

def calculate_gross_profit_margin(revenue:float, cost_of_goods_sold:float) -> float:
    if revenue == 0:
        return None
    gross_profit = calculate_gross_profit(revenue, cost_of_goods_sold)
    gross_profit_margin = (gross_profit / revenue) * 100
    return gross_profit_margin

def calculate_operating_profit_margin(revenue:float, cost_of_goods_sold:float, operating_expenses:float) -> float:
    if revenue == 0:
        return None
    operation_profit = calculate_operation_profit(revenue, cost_of_goods_sold, operating_expenses)
    operating_profit_margin = (operation_profit / revenue) * 100
    return operating_profit_margin

def calculate_net_profit_margin(revenue:float, cost_of_goods_sold:float, operating_expenses:float, interest_expense:float, taxes:float) -> float:
    if revenue == 0:
        return None
    net_profit = calculate_net_profit(revenue, cost_of_goods_sold, operating_expenses, interest_expense, taxes)
    net_profit_margin = (net_profit / revenue) * 100
    return net_profit_margin


def analyze_income_statement(financial_data: dict) -> dict:
    revenue = financial_data["revenue"]
    cost_of_goods_sold = financial_data["cost_of_goods_sold"]
    operating_expenses = financial_data["operating_expenses"]
    interest_expense = financial_data["interest_expense"]
    taxes = financial_data["taxes"]

    gross_profit = calculate_gross_profit(revenue, cost_of_goods_sold)
    operating_profit = calculate_operation_profit(revenue, cost_of_goods_sold, operating_expenses)
    net_profit = calculate_net_profit(revenue, cost_of_goods_sold, operating_expenses, interest_expense, taxes)
    gross_profit_margin = calculate_gross_profit_margin(revenue, cost_of_goods_sold)
    operating_profit_margin = calculate_operating_profit_margin(revenue, cost_of_goods_sold, operating_expenses)
    net_profit_margin = calculate_net_profit_margin(revenue, cost_of_goods_sold, operating_expenses, interest_expense, taxes)

    return {
        "gross_profit": gross_profit,
        "operating_profit": operating_profit,
        "net_profit": net_profit,
        "gross_profit_margin": gross_profit_margin,
        "operating_profit_margin": operating_profit_margin,
        "net_profit_margin": net_profit_margin
    }
    

if __name__ == "__main__":

    financial_data = {
        "revenue": 1000000,
        "cost_of_goods_sold": 400000,
        "operating_expenses": 250000,
        "interest_expense": 50000,
        "taxes": 60000
    }

    results = analyze_income_statement(financial_data)

    print(json.dumps(results, indent=4))