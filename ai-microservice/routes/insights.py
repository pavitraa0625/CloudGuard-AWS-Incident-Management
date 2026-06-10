from fastapi import APIRouter
from pydantic import BaseModel
from typing import List, Dict, Any, Optional
import numpy as np

router = APIRouter()


class InsightsRequest(BaseModel):
    userId: str
    history: List[Dict[str, Any]] = []


class InsightsResponse(BaseModel):
    insights: List[str]
    trend: str
    nextBestTime: str
    weeklyAvgProductivity: float
    weeklyAvgStress: float
    bestDay: Optional[str]
    worstDay: Optional[str]
    actionItems: List[str]


@router.post("/insights", response_model=InsightsResponse)
async def get_insights(req: InsightsRequest):
    history = req.history or []

    if not history:
        return InsightsResponse(
            insights=["Start using SmartNotify AI to get personalized insights!"],
            trend="stable", nextBestTime="09:00",
            weeklyAvgProductivity=0.0, weeklyAvgStress=0.0,
            bestDay=None, worstDay=None,
            actionItems=["Create your first reminder to get started"]
        )

    prods   = [h.get("productivityScore", 0) for h in history if h.get("productivityScore") is not None]
    stresses= [h.get("stressLevel", 0)       for h in history if h.get("stressLevel") is not None]

    avg_prod   = float(np.mean(prods))   if prods   else 0.0
    avg_stress = float(np.mean(stresses))if stresses else 0.0

    if len(prods) >= 3:
        recent = np.mean(prods[-3:])
        older  = np.mean(prods[:-3]) if len(prods) > 3 else recent
        trend  = "improving" if recent > older + 5 else "declining" if recent < older - 5 else "stable"
    else:
        trend = "stable"

    best  = max(history, key=lambda h: h.get("productivityScore", 0),   default=None)
    worst = min(history, key=lambda h: h.get("productivityScore", 100), default=None)

    insights = []
    if avg_prod >= 75:
        insights.append(f"Averaging {avg_prod:.0f}% productivity - excellent performance!")
    elif avg_prod >= 55:
        insights.append(f"Steady productivity at {avg_prod:.0f}% - you are on the right track.")
    else:
        insights.append(f"Productivity averaging {avg_prod:.0f}% - small changes can have big impact.")

    if avg_stress > 65:
        insights.append("Elevated stress patterns detected over the past week.")
    elif avg_stress < 35:
        insights.append("Low stress levels - great work maintaining balance!")

    if trend == "improving":
        insights.append("Upward trend in productivity - keep the momentum going!")
    elif trend == "declining":
        insights.append("Slight downward trend detected - consider reviewing your workload.")

    actions = []
    if avg_stress > 60:
        actions.append("Schedule mandatory 10-minute breaks every 2 hours")
    if avg_prod < 60:
        actions.append("Reduce total daily reminders to your top 8 most important")
    actions.append("Review your weekly patterns every Sunday for continuous improvement")
    if best:
        actions.append(f"Best day was {best.get('date', 'N/A')} - replicate that day schedule!")

    next_time = "09:00" if avg_prod > 70 else "10:00" if avg_prod > 50 else "14:00"

    return InsightsResponse(
        insights=insights[:4],
        trend=trend,
        nextBestTime=next_time,
        weeklyAvgProductivity=round(avg_prod, 1),
        weeklyAvgStress=round(avg_stress, 1),
        bestDay=best.get("date") if best else None,
        worstDay=worst.get("date") if worst else None,
        actionItems=actions[:3]
    )
