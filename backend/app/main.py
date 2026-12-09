from fastapi import FastAPI
from app.schemas.financial_schema import IncomeStatementRequest
from app.services.financial_service import analyze_income_statement

app = FastAPI() # this will manage the API routers , responces and validations and app config

@app.post("/api/v1/financial/calculate")
def calculate_financial_metrics(financial_data: IncomeStatementRequest):
    #pydantic into dict
    financial_data_dict = financial_data.model_dump()
    #pas the dict to the service function
    result = analyze_income_statement(financial_data_dict)
    return result

    
    