
from fastapi import FastAPI

app = FastAPI(
    title="MEMORA API",
    description="Personal AI Memory and Action System",
    version="0.1.0"
)


@app.get("/")
def home():
    return {
        "message": "Welcome to MEMORA",
        "status": "running"
    }


@app.get("/health")
def health_check():
    return {
        "status": "healthy",
        "service": "MEMORA Backend"
    }
