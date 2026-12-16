import logging
import time

from contextlib import asynccontextmanager

from fastapi import FastAPI, Request, Depends

from backend.app.logging_config import configure_logging

from backend.app.api.notes import router as notes_router

from backend.app.api.auth import router as auth_router

from backend.app.api.documents import (
    router as documents_router,
)

from backend.app.api.memory import router as memory_router

from backend.app.api.rag import router as rag_router

from backend.app.api.agent import router as agent_router

from backend.app.api.google_integration import (
    router as google_integration_router,
)

from backend.app.api.google_data import (
    router as google_data_router,
)

from backend.app.api.google_sync import (
    router as google_sync_router,
)

from backend.app.api.google_actions import (
    router as google_actions_router,
)

from backend.app.api.agent_actions import (
    router as agent_actions_router,
)

from backend.app.api.reminders import (
    router as reminders_router,
)

from backend.app.api.automation import (
    router as automation_router,
)

from backend.app.api.briefing import (
    router as briefing_router,
)

from backend.app.api.conversations import (
    router as conversations_router,
)

from backend.app.services.ml_service import ml_service

from backend.app.services.scheduler_service import (
    scheduler_service,
)

from backend.app.services.reminder_scheduler import (
    reminder_scheduler,
)

from backend.app.services.auto_index_scheduler import (
    auto_index_scheduler,
)

from backend.app.dependencies.auth import (
    get_current_user,
)

from backend.app.models.user import User

from backend.app.api.conversation_stream import (
    router as conversation_stream_router,
)

configure_logging()

logger = logging.getLogger("memora")


# ==========================================
# Application lifecycle
# ==========================================

@asynccontextmanager
async def lifespan(app: FastAPI):

    logger.info("Starting MEMORA")

    model_loaded = ml_service.load_model()

    if model_loaded:

        logger.info("ML model ready")

    else:

        logger.warning(
            "ML model unavailable; running in degraded mode"
        )

    try:

        scheduler_service.start()

        reminder_scheduler.start()

        auto_index_scheduler.start()

        yield

    finally:

        auto_index_scheduler.stop()

        reminder_scheduler.stop()

        scheduler_service.stop()

        logger.info("MEMORA shutdown complete")


# ==========================================
# FastAPI application
# ==========================================

app = FastAPI(

    title="MEMORA",

    description="Personal AI Memory and Action System",

    version="0.6.0",

    lifespan=lifespan,
)


# ==========================================
# API routers
# ==========================================

app.include_router(notes_router)

app.include_router(auth_router)

app.include_router(documents_router)

app.include_router(memory_router)

app.include_router(rag_router)

app.include_router(google_integration_router)

app.include_router(google_data_router)

app.include_router(google_sync_router)

app.include_router(google_actions_router)

app.include_router(agent_router)

app.include_router(agent_actions_router)

app.include_router(reminders_router)

app.include_router(automation_router)

app.include_router(briefing_router)

app.include_router(conversations_router)

app.include_router(conversation_stream_router)
# ==========================================
# Request logging middleware
# ==========================================

@app.middleware("http")
async def log_requests(
    request: Request,
    call_next,
):

    start_time = time.perf_counter()

    response = await call_next(request)

    duration_ms = (
        time.perf_counter() - start_time
    ) * 1000

    route = request.scope.get("route")

    route_path = getattr(
        route,
        "path",
        "unmatched",
    )

    logger.info(

        "%s %s | status=%s | duration=%.2f ms",

        request.method,

        route_path,

        response.status_code,

        duration_ms,
    )

    return response


# ==========================================
# General endpoints
# ==========================================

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


# ==========================================
# ML health endpoint
# ==========================================

@app.get("/ml/health")
def ml_health(

    current_user: User = Depends(
        get_current_user
    ),
):

    return ml_service.get_status()


# ==========================================
# Background scheduler status
# ==========================================

@app.get("/scheduler/status")
def scheduler_status(

    current_user: User = Depends(
        get_current_user
    ),
):

    allowed = (

        current_user.user_id

        in scheduler_service.get_allowed_users()
    )

    if not allowed:

        return {

            "enabled": False,

            "running": False,

            "next_run": None,

            "user_enabled": False,
        }

    return {

        **scheduler_service.get_status(),

        "user_enabled": True,
    }