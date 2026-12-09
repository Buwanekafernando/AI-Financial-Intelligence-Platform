from fastapi import FastAPI
from app.routers.financial_router import router as financial_router

app = FastAPI(
    title="Financial Analysis API",
    description="API for financial analysis and reporting",
    version="1.0.0"
)  # this will manage the API routers , responces and validations and app config

app.include_router(financial_router)  # include the financial router to the main app

@app.get("/")
def read_root():
    return {"message": "Welcome to the Financial Analysis API!"}

@app.get("/api/v1/health")
def health_check():
    return {
        "status": "healthy",
        "service": "financial-intelligence-api",
        "version": "0.1.0"
    }   
    