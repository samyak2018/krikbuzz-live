import asyncio
import logging
import os
from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.api.auth import router as auth_router
from app.api.matches import router as matches_router
from app.api.predictions import router as predictions_router
from app.db.session import engine
from app.workers.simulator import run_simulator
from app.websocket.routes import router as websocket_router
from app.api.chat import router as chat_router
from app.services.ai_service import close_ai_client



logger = logging.getLogger("uvicorn.error")


@asynccontextmanager
async def lifespan(app: FastAPI):

    stop_event = asyncio.Event()
    simulator_task = None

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

    try:
        yield

    finally:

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
           try:
             await close_ai_client()
           finally:
              await engine.dispose()



app = FastAPI(
    title="Krikbuzz Live API",
    description="AI-powered real-time cricket match centre",
    version="1.0.0",
    lifespan=lifespan,
)


# Register API routers

app.include_router(auth_router)
app.include_router(matches_router)
app.include_router(websocket_router)
app.include_router(predictions_router)
app.include_router(predictions_router)
app.include_router(chat_router)
app.include_router(auth_router)
app.include_router(matches_router)
app.include_router(websocket_router)
app.include_router(predictions_router)
app.include_router(chat_router)


@app.get("/api/health", tags=["Health"])
async def health_check():
    return {"status": "ok"}
