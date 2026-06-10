from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import Optional
from datetime import datetime, timezone, timedelta

router = APIRouter()

PEAK_HOURS = {
    "WORK":      [9, 10, 11, 14, 15],
    "HEALTH":    [6, 7, 17, 18, 19],
    "PERSONAL":  [8, 12, 18, 19, 20],
    "FINANCE":   [9, 10, 14, 15],
    "EDUCATION": [8, 9, 19, 20, 21],
    "SOCIAL":    [12, 17, 18, 19, 20],
    "OTHER":     [9, 10, 14, 15, 17],
}

PRIORITY_MINUTES = {"CRITICAL": 30, "HIGH": 15, "MEDIUM": 0, "LOW": -15}


class OptimizeRequest(BaseModel):
    userId: str
    scheduledTime: str
    category: Optional[str] = "WORK"
    priority: Optional[str] = "MEDIUM"
    title: Optional[str] = ""


class OptimizeResponse(BaseModel):
    originalTime: str
    optimizedTime: str
    reasoning: str
    confidenceScore: float
    adjustmentMinutes: int


@router.post("/optimize-time", response_model=OptimizeResponse)
async def optimize_time(req: OptimizeRequest):
    try:
        dt = datetime.fromisoformat(req.scheduledTime.replace("Z", "+00:00"))
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid scheduledTime format")

    cat      = req.category or "WORK"
    priority = req.priority or "MEDIUM"
    peaks    = PEAK_HOURS.get(cat, PEAK_HOURS["OTHER"])
    advance  = PRIORITY_MINUTES.get(priority, 0)

    orig_hour    = dt.hour
    nearest_peak = min(peaks, key=lambda h: abs(h - orig_hour))
    hour_diff    = nearest_peak - orig_hour
    adjustment   = hour_diff * 60 if abs(hour_diff) in (1, 2) else 0
    total_adj    = adjustment + advance

    opt_dt = dt + timedelta(minutes=total_adj)
    if opt_dt <= datetime.now(timezone.utc):
        opt_dt = dt

    if abs(total_adj) < 5:
        reason = f"Your {cat.lower()} reminder is already at an optimal time (hour {orig_hour})."
    else:
        direction = "earlier" if total_adj < 0 else "later"
        reason = (f"AI optimized: shifted {abs(total_adj)} min {direction}. "
                  f"{cat} tasks peak around {nearest_peak}:00.")

    base = 0.95 if hour_diff == 0 else 0.88 if abs(hour_diff) == 1 else 0.80
    bonus = {"CRITICAL": 0.05, "HIGH": 0.03, "MEDIUM": 0.0, "LOW": -0.02}.get(priority, 0)

    return OptimizeResponse(
        originalTime=req.scheduledTime,
        optimizedTime=opt_dt.isoformat(),
        reasoning=reason,
        confidenceScore=round(min(0.99, base + bonus), 2),
        adjustmentMinutes=total_adj
    )
