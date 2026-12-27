import json

from fastapi import APIRouter, Request, Response
from fastapi.routing import APIRoute

from app.schemas.financial_schema import IncomeStatementRequest, IncomeStatementResponse
from app.services.financial_service import analyze_income_statement


class FinancialRequest(Request):
    async def json(self) -> object:
        # Preserve decimal tokens until Pydantic validation. Nonstandard NaN/Infinity
        # tokens also stay strings so validation errors remain JSON serializable.
        return json.loads(await self.body(), parse_float=str, parse_int=str, parse_constant=str)


class FinancialRoute(APIRoute):
    def get_route_handler(self):
        handler = super().get_route_handler()

        async def handle(request: Request) -> Response:
            return await handler(FinancialRequest(request.scope, request.receive))

        return handle


router = APIRouter(
    prefix="/api/v1/financial", tags=["Financial Analysis"], route_class=FinancialRoute
)


@router.post("/calculate", response_model=IncomeStatementResponse)
def calculate_financial_metrics(financial_data: IncomeStatementRequest) -> Response:
    result = analyze_income_statement(financial_data.model_dump())
    # A raw Response bypasses FastAPI validation, so validate before encoding.
    # Only fixed model keys and finite Decimal or null values enter this flat object.
    validated = IncomeStatementResponse.model_validate(result)
    fields = [
        f'{json.dumps(key)}:{value if value is not None else "null"}'
        for key, value in validated
    ]
    return Response("{" + ",".join(fields) + "}", media_type="application/json")
