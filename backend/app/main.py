import asyncio
import logging
import os

from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.auth import router as auth_router
from app.api.matches import router as matches_router
from app.api.predictions import router as predictions_router
from app.api.chat import router as chat_router
from app.api.ask import router as ask_router
from app.api.summaries import router as summaries_router
from app.api.push import router as push_router

from app.websocket.routes import router as websocket_router

from app.db.session import engine

from app.core.config import settings
from app.core.redis_client import initialize_redis, close_redis
from app.core.commentary_queue import commentary_queue
from app.core.summary_queue import summary_queue

from app.workers.simulator import run_simulator
from app.workers.commentary_worker import run_commentary_worker
from app.workers.summary_worker import run_summary_worker

from app.services.event_service import run_event_subscriber
from app.services.ai_service import close_ai_client


logger = logging.getLogger("uvicorn.error")


# =====================================================
# APPLICATION LIFESPAN
# =====================================================

@asynccontextmanager
async def lifespan(app: FastAPI):

    stop_event = asyncio.Event()

    simulator_task = None
    subscriber_task = None
    commentary_task = None
    summary_task = None

    try:

        # Step 1: Initialize Redis.

        if settings.REDIS_ENABLED:

            await initialize_redis()

            redis_ready = asyncio.Event()

            subscriber_task = asyncio.create_task(
                run_event_subscriber(redis_ready),
                name="redis-event-subscriber",
            )

            await asyncio.wait_for(
                redis_ready.wait(),
                timeout=15.0,
            )

            logger.info("Distributed Redis events enabled")

        else:

            logger.info("Single-instance mode enabled")

        app.state.subscriber_task = subscriber_task

        # Step 2: Start AI background workers.

        commentary_task = asyncio.create_task(
            run_commentary_worker(),
            name="ai-commentary-worker",
        )

        summary_task = asyncio.create_task(
            run_summary_worker(),
            name="ai-summary-worker",
        )

        app.state.commentary_task = commentary_task
        app.state.summary_task = summary_task

        logger.info("AI background workers started")

        # Step 3: Start simulator if enabled.

        simulator_enabled = (
            os.getenv("SIMULATOR_ENABLED", "true")
            .strip()
            .lower()
            in {"true", "1", "yes"}
        )

        if simulator_enabled:

            simulator_task = asyncio.create_task(
                run_simulator(
                    stop_event=stop_event,
                    match_id="demo",
                ),
                name="demo-match-simulator",
            )

            logger.info("Automatic simulator enabled")

        else:

            logger.info("Automatic simulator disabled")

        app.state.simulator_task = simulator_task
        app.state.simulator_stop_event = stop_event

        yield

    finally:

        logger.info("Starting graceful shutdown")

        # Stop producing new balls.

        stop_event.set()

        try:

            if simulator_task is not None:

                try:

                    await asyncio.wait_for(
                        asyncio.shield(simulator_task),
                        timeout=30.0,
                    )

                except asyncio.TimeoutError:

                    simulator_task.cancel()

                    await asyncio.gather(
                        simulator_task,
                        return_exceptions=True,
                    )

        finally:

            # Allow pending AI jobs to finish.

            try:

                if (
                    commentary_task is not None
                    and summary_task is not None
                ):

                    await asyncio.wait_for(
                        asyncio.gather(
                            commentary_queue.join(),
                            summary_queue.join(),
                        ),
                        timeout=20.0,
                    )

            except asyncio.TimeoutError:

                logger.warning("AI queue drain timed out")

            finally:

                # Stop background workers.

                tasks = [
                    task
                    for task in [
                        commentary_task,
                        summary_task,
                        subscriber_task,
                    ]
                    if task is not None
                ]

                for task in tasks:
                    task.cancel()

                await asyncio.gather(
                    *tasks,
                    return_exceptions=True,
                )

                # Close external resources.

                try:

                    await close_ai_client()

                finally:

                    try:

                        await close_redis()

                    finally:

                        await engine.dispose()

                logger.info("Application resources closed")


# =====================================================
# FASTAPI APPLICATION
# =====================================================

app = FastAPI(
    title="Krikbuzz Live API",
    description="AI-powered real-time cricket match centre",
    version="1.0.0",
    lifespan=lifespan,
)


# =====================================================
# CORS CONFIGURATION
# =====================================================

allowed_origins = [
    origin.strip()
    for origin in os.getenv(
        "CORS_ORIGINS",
        "http://localhost:5173,http://127.0.0.1:5173",
    ).split(",")
    if origin.strip()
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=allowed_origins,
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)


# =====================================================
# REGISTER ROUTERS
# =====================================================

app.include_router(auth_router)
app.include_router(matches_router)
app.include_router(websocket_router)
app.include_router(predictions_router)
app.include_router(chat_router)
app.include_router(ask_router)
app.include_router(summaries_router)
app.include_router(push_router)


# =====================================================
# HEALTH CHECK
# =====================================================

@app.get("/api/health", tags=["Health"])
async def health_check():

    return {"status": "ok"}