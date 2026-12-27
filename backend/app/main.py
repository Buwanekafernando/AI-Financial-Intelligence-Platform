from fastapi import FastAPI
from app.routers.financial_router import router as financial_router

VERSION = "1.0.0"

app = FastAPI(
    title="Financial Analysis API",
    description="API for financial analysis and reporting",
    version=VERSION,
)

app.include_router(financial_router)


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
