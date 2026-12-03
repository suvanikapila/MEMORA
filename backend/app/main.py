
from fastapi import FastAPI
from backend.app.api.notes import router as notes_router


app = FastAPI(
    title="MEMORA API",
    description="Personal AI Memory and Action System",
    version="0.1.0"
)


app.include_router(notes_router)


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
