from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.exception_handlers import request_validation_exception_handler
from fastapi.responses import JSONResponse

from app.db.repositories import Conflict
from app.routers import auth, businesses
from app.routers import statements
from app.services.statements import Invalid, Missing
from app.services.business import Forbidden
from app.services.periods import DateOrderError
from app.routers.financial_router import router as financial_router

VERSION = "1.0.0"

app = FastAPI(
    title="Financial Analysis API",
    description="API for financial analysis and reporting",
    version=VERSION,
)

app.include_router(financial_router)
app.include_router(auth.router)
app.include_router(businesses.router)
app.include_router(statements.router)


@app.exception_handler(Invalid)
async def invalid_statement(request: Request, exc: Invalid):
    return statements.response({"detail": exc.args[0]}, 422)


@app.exception_handler(Missing)
async def missing_statement(request: Request, exc: Missing):
    return JSONResponse({"detail": "Resource not found"}, status_code=404)


@app.exception_handler(RequestValidationError)
async def validation_error(request: Request, exc: RequestValidationError):
    if request.url.path.startswith("/api/v1/financial/"):
        return await request_validation_exception_handler(request, exc)
    # Never echo submitted passwords or input in registration/login errors.
    if request.url.path == "/api/v1/auth/login":
        return JSONResponse({"detail": "Authentication failed"}, status_code=401,
                            headers={"WWW-Authenticate": "Bearer"})
    errors = [{k: error[k] for k in ("loc", "type", "msg")} for error in exc.errors()]
    return JSONResponse({"detail": errors}, status_code=422)


@app.exception_handler(Conflict)
async def conflict(request: Request, exc: Conflict):
    return JSONResponse({"detail": "Conflict with existing record or state"}, status_code=409)


@app.exception_handler(Forbidden)
async def forbidden(request: Request, exc: Forbidden):
    return JSONResponse({"detail": "Insufficient permissions"}, status_code=403)


@app.exception_handler(DateOrderError)
async def date_error(request: Request, exc: DateOrderError):
    return JSONResponse({"detail": "End date must be on or after start date"}, status_code=422)


@app.get("/")
def read_root():
    return {"message": "Welcome to the Financial Analysis API!"}


@app.get("/api/v1/health")
def health_check():
    return {
        "status": "healthy",
        "service": "financial-intelligence-api",
        "version": VERSION,
    }
