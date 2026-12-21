from fastapi import FastAPI

app = FastAPI(
    title="Krikbuzz Live API",
    description="AI-powered real-time cricket match centre",
    version="1.0.0"
)

@app.get("/api/health", tags=["Health"])
async def health_check():
    return {"status": "ok"}