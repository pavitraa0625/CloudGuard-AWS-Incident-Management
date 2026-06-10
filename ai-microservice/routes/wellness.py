from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import Optional, List, Dict, Any
import numpy as np
import logging
from utils.ml_models import WellnessModel

logger = logging.getLogger(__name__)
router = APIRouter()
model  = WellnessModel()


class ReminderStats(BaseModel):
    total: int = 0
    completed: int = 0
    missed: int = 0
    pending: int = 0
    completionRate: float = 0.0


class WellnessRequest(BaseModel):
    userId: str
    date: str
    reminderStats: ReminderStats
    categoryDistribution: Optional[Dict[str, int]] = {}
    recentReminders: Optional[List[Dict[str, Any]]] = []


class WellnessResponse(BaseModel):
    productivityScore: float
    stressLevel: float
    overloadDetected: bool
    focusHours: float
    breaksTaken: int
    insights: str
    recommendations: List[str]
    trend: str
    confidence: float


@router.post("/analyze-wellness", response_model=WellnessResponse)
async def analyze_wellness(req: WellnessRequest):
    try:
        from utils.metrics_engine import metrics_engine
        m = metrics_engine.generate_current_metrics()
        
        prod = metrics_engine.calculate_health_score(m)
        stress = metrics_engine.calculate_outage_probability(m)
        overload = m["is_anomaly"]
        
        insights_str = ""
        if overload:
            insights_str = f"Critical anomaly detected! Error rate spiked to {m['error_rate']}% and latency to {m['api_latency_ms']}ms. Immediate attention required."
        elif stress > 50:
            insights_str = f"System under heavy load. CPU at {m['cpu_utilization']}% and memory at {m['memory_usage']}%. Auto-scaling rules pending."
        else:
            insights_str = f"Infrastructure highly stable. Processing {m['request_throughput']} req/s with {m['api_latency_ms']}ms average latency."
            
        recs = metrics_engine.get_recommendations(m)

        return WellnessResponse(
            productivityScore=round(prod, 1),
            stressLevel=round(stress, 1),
            overloadDetected=overload,
            focusHours=24.0,
            breaksTaken=1 if overload else 0,
            insights=insights_str,
            recommendations=recs,
            trend="declining" if stress > 50 else ("improving" if stress < 20 else "stable"),
            confidence=0.95
        )
    except Exception as e:
        logger.error(f"Wellness analysis failed: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))


def extract_features(stats: ReminderStats, cats: Dict, rems: List) -> np.ndarray:
    total = max(stats.total, 1)
    cat_vals = list(cats.values()) if cats else [1]
    cat_total = sum(cat_vals)
    probs = [v / cat_total for v in cat_vals]
    diversity = -sum(p * np.log(p + 1e-9) for p in probs)
    work_ratio = cats.get("WORK", 0) / max(cat_total, 1)
    high_pri = sum(1 for r in rems if r.get("priority") in ("HIGH", "CRITICAL"))
    high_ratio = high_pri / max(len(rems), 1)
    hours = []
    for r in rems:
        s = r.get("scheduledTime", "")
        if s:
            try:
                from datetime import datetime
                dt = datetime.fromisoformat(s.replace("Z", "+00:00"))
                hours.append(dt.hour)
            except Exception:
                pass
    hour_var = float(np.var(hours)) if hours else 12.0
    return np.array([
        stats.completionRate / 100,
        stats.missed / total,
        stats.pending / total,
        min(total / 20, 1.0),
        diversity,
        work_ratio,
        high_ratio,
        hour_var / 144.0,
        min(stats.completed / 10, 1.0),
    ]).reshape(1, -1)


def build_insights(prod, stress, stats, overload):
    if overload:
        return f"High alert volume detected with {stats.total} active incidents. Consider auto-scaling or load-shedding."
    if prod >= 80:
        return f"Excellent system health at {prod:.0f}% uptime. Infrastructure is highly stable."
    if stress > 70:
        return f"High outage risk detected ({stress:.0f}%). Focus on identifying root cause of latency spikes."
    if stats.completionRate < 40:
        return f"Resolution rate low ({stats.completionRate:.0f}%). Review alert routing and MTTR."
    return f"Steady infrastructure health today at {prod:.0f}% stability with {stats.completed} incidents resolved."


def build_recommendations(prod, stress, cats, overload):
    recs = []
    if overload:
        recs.append("Focus on SEV-1 and SEV-2 incidents; suppress minor alerts.")
        recs.append("Route non-critical telemetry alerts to secondary logging queues.")
    if stress > 65:
        recs.append("Deploy additional read replicas to reduce database load.")
    if prod < 50:
        recs.append("Implement rate limiting on edge gateways to mitigate traffic spikes.")
        recs.append("Schedule heavy batch processing jobs for off-peak hours (1-4 AM).")
    if cats.get("WORK", 0) > 0 and cats.get("HEALTH", 0) == 0:
        recs.append("Configure automated rollback rules - prevents 20% of prolonged outages.")
    if not recs:
        recs = ["Review resolved incident post-mortems to improve MTTR.",
                "Review capacity planning for upcoming high-traffic windows.",
                "Acknowledge SRE team for maintaining high service level objectives!"]
    return recs[:4]


def build_trend(prod, stress):
    if prod >= 70 and stress <= 50:
        return "excellent"
    if prod >= 55:
        return "improving"
    if stress > 70:
        return "stressed"
    if prod < 40:
        return "declining"
    return "stable"
