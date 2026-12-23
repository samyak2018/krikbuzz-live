
import asyncio
from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.api.auth import router as auth_router
from app.api.matches import router as matches_router

from app.db.session import engine
from app.workers.simulator import run_simulator
from app.websocket.routes import router as websocket_router


@asynccontextmanager
async def lifespan(app: FastAPI):

    # Startup
    stop_event = asyncio.Event()

    simulator_task = asyncio.create_task(
        run_simulator(
            stop_event=stop_event,
            match_id="demo",
        ),
        name="demo-match-simulator",
    )

    app.state.simulator_task = simulator_task
    app.state.simulator_stop_event = stop_event

    try:
        yield

    finally:

        # Graceful shutdown
        stop_event.set()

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
app.include_router(auth_router)
app.include_router(matches_router)
app.include_router(websocket_router)


@app.get("/api/health", tags=["Health"])
async def health_check():
    return {"status": "ok"}
