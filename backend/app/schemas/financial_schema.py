from pydantic import BaseModel

class IncomeStatementRequest(BaseModel):
    revenue: float
    cost_of_goods_sold: float
    operating_expenses: float
    interest_expense: float
    taxes: float

class IncomeStatementResponse(BaseModel):
    gross_profit: float
    operating_profit: float
    net_profit: float
    gross_profit_margin: float
    operating_profit_margin: float
    net_profit_margin: float








if __name__ == "__main__":

    financial_data = IncomeStatementRequest(
        revenue=1000000,
        cost_of_goods_sold=400000,
        operating_expenses=250000,
        interest_expense=50000,
        taxes=60000
    )

    print(financial_data.model_dump())