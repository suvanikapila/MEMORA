import time
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request, Depends

from backend.app.api.notes import router as notes_router
from backend.app.api.auth import router as auth_router
from backend.app.api.documents import router as documents_router

from backend.app.logging_config import configure_logging
from backend.app.services.ml_service import ml_service
from backend.app.dependencies.auth import get_current_user
from backend.app.models.user import User
from backend.app.api.memory import router as memory_router
from backend.app.api.rag import router as rag_router

logger = configure_logging()


@asynccontextmanager
async def lifespan(app: FastAPI):

    logger.info("MEMORA application starting")

    model_loaded = ml_service.load_model()

    if model_loaded:
        logger.info("ML inference service ready")
    else:
        logger.warning(
            "ML unavailable. Running in degraded mode."
        )

    yield

    logger.info("MEMORA application stopped")


app = FastAPI(
    title="MEMORA",
    description="Personal AI Memory and Action System",
    version="0.5.0",
    lifespan=lifespan,
)


app.include_router(notes_router)
app.include_router(auth_router)
app.include_router(documents_router)
app.include_router(memory_router)
app.include_router(rag_router)

@app.middleware("http")
async def log_requests(request: Request, call_next):

    start = time.perf_counter()

    try:
        response = await call_next(request)

    except Exception as error:

        logger.error(
            "Request failed | method=%s | error=%s",
            request.method,
            type(error).__name__,
        )

        raise

    duration = (time.perf_counter() - start) * 1000

    route = request.scope.get("route")

    path = getattr(route, "path", "unmatched")

    logger.info(
        "%s %s | status=%s | duration=%.2f ms",
        request.method,
        path,
        response.status_code,
        duration,
    )

    return response


@app.get("/")
def home():

    return {
        "message": "Welcome to MEMORA",
        "status": "running",
    }


@app.get("/health")
def health():

    return {
        "status": "healthy",
    }


@app.get("/ml/health", tags=["Machine Learning"])
def ml_health(
    current_user: User = Depends(get_current_user),
):

    return ml_service.get_status()