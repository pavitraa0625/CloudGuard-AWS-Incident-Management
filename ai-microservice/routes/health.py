from fastapi import APIRouter
from datetime import datetime, timezone

router = APIRouter()

@router.get("/health")
async def health():
    return {
        "status": "healthy",
        "service": "SmartNotify AI Microservice",
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "models": ["WellnessModel", "ProductivityScorer", "StressDetector", "TimeOptimizer"]
    }
