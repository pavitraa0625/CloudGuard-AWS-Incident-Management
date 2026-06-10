from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import logging
import os

from routes.wellness import router as wellness_router
from routes.optimize import router as optimize_router
from routes.insights import router as insights_router
from routes.health   import router as health_router
from routes.mock     import router as mock_router

logging.basicConfig(level=logging.INFO,
                    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s")

app = FastAPI(
    title="SmartNotify AI Microservice",
    description="Wellness analysis, productivity scoring, reminder optimization",
    version="1.0.0"
)

app.add_middleware(CORSMiddleware, allow_origins=["*"],
                   allow_methods=["*"], allow_headers=["*"])

app.include_router(wellness_router, prefix="/api")
app.include_router(optimize_router, prefix="/api")
app.include_router(insights_router, prefix="/api")
app.include_router(mock_router, prefix="/api")
app.include_router(health_router)


@app.get("/")
async def root():
    return {
        "service": "SmartNotify AI Microservice",
        "version": "1.0.0",
        "status": "running",
        "endpoints": ["/api/analyze-wellness", "/api/optimize-time", "/api/insights", "/health"]
    }
