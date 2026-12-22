from fastapi import FastAPI

from app.api.auth import router as auth_router


app = FastAPI(
    title="Krikbuzz Live API",
    description="AI-powered real-time cricket match centre",
    version="1.0.0"
)


app.include_router(auth_router)


@app.get("/api/health", tags=["Health"])
async def health_check():
    return {"status": "ok"}