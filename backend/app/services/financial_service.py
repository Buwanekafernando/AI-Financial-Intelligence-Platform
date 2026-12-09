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
        return 0.0
    gross_profit = calculate_gross_profit(revenue, cost_of_goods_sold)
    gross_profit_margin = (gross_profit / revenue) * 100
    return gross_profit_margin

def calculate_operating_profit_margin(revenue:float, cost_of_goods_sold:float, operating_expenses:float) -> float:
    if revenue == 0:
        return 0.0
    operation_profit = calculate_operation_profit(revenue, cost_of_goods_sold, operating_expenses)
    operating_profit_margin = (operation_profit / revenue) * 100
    return operating_profit_margin

def calculate_net_profit_margin(revenue:float, cost_of_goods_sold:float, operating_expenses:float, interest_expense:float, taxes:float) -> float:
    if revenue == 0:
        return 0.0
    net_profit = calculate_net_profit(revenue, cost_of_goods_sold, operating_expenses, interest_expense, taxes)
    net_profit_margin = (net_profit / revenue) * 100
    return net_profit_margin
