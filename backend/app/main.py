from fastapi import FastAPI

app = FastAPI() # this will manage the API routers , responces and validations and app config

@app.get("/")

def home():
    return{"message": "Welcome to AI Financial Intelligence Platform"}

@app.get("/api/v1/health")
def health_check():
    return{"status": "healthy",
  "service": "financial-intelligence-api",
  "version": "0.1.0"}
    
    