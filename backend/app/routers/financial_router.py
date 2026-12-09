from fastapi import APIRouter
from app.schemas.financial_schema import (IncomeStatementRequest ,IncomeStatementResponse)
from app.services.financial_service import analyze_income_statement

router = APIRouter(
    prefix="/api/v1/financial",
    tags=["Financial Analysis"]
)

@router.post("/calculate", response_model=IncomeStatementResponse)
def calculate_financial_metrics(financial_data: IncomeStatementRequest):
    # Convert Pydantic model to dictionary
    financial_data_dict = financial_data.model_dump()
    # Pass the dictionary to the service function
    result = analyze_income_statement(financial_data_dict)
    return result


