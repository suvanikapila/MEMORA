
import time

from contextlib import asynccontextmanager

from fastapi import FastAPI, Request

from backend.app.api.notes import router as notes_router
from backend.app.logging_config import configure_logging
from backend.app.api.auth import router as auth_router
from backend.app.api.documents import router as documents_router

logger = configure_logging()


@asynccontextmanager
async def lifespan(app: FastAPI):

    logger.info("MEMORA backend started")

    yield

    logger.info("MEMORA backend stopped")


app = FastAPI(
    title="MEMORA API",
    description="Personal AI Memory and Action System",
    version="0.4.0",
    lifespan=lifespan
)


@app.middleware("http")
async def log_requests(request: Request, call_next):

    start_time = time.perf_counter()

    try:
        response = await call_next(request)

    except Exception as error:
        logger.error(
            "Request failed | %s | Error type: %s",
            request.method,
            type(error).__name__
        )
        raise

    duration = time.perf_counter() - start_time

    route = request.scope.get("route")
    route_path = getattr(route, "path", "unmatched")

    logger.info(
        "%s %s | Status: %s | Duration: %.4fs",
        request.method,
        route_path,
        response.status_code,
        duration
    )

    return response


app.include_router(notes_router)
app.include_router(auth_router)
app.include_router(documents_router)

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
