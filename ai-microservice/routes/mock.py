from fastapi import APIRouter, Header
import base64
import json
from typing import Dict, Any
from .optimize import optimize_time, OptimizeRequest
from utils.metrics_engine import metrics_engine
from utils.notifier import notifier, notification_history

router = APIRouter()

dispatched_incident_ids = set()

@router.get("/wellness/today")
async def wellness_today():
    m = metrics_engine.generate_current_metrics()
    return {"data": {
        "productivityScore": round(metrics_engine.calculate_health_score(m), 1),
        "stressLevel": round(metrics_engine.calculate_outage_probability(m), 1),
        "completionRate": 99.9,
        "focusHours": 24.0,
        "breaksTaken": 1,
        "overloadDetected": m["is_anomaly"],
        "metrics": m
    }}

@router.get("/wellness/history")
async def wellness_history(days: int = 7):
    return {"data": {"history": metrics_engine.generate_time_series(days)}}

@router.get("/analytics/summary")
async def analytics_summary():
    m = metrics_engine.generate_current_metrics()
    return {"data": {
        "totalReminders": 142, "completed": 105, "completionRate": 74, "currentStreak": 14,
        "categoryBreakdown": {"WORK": 45, "HEALTH": 20, "PERSONAL": 18, "FINANCE": 10, "OTHER": 7},
        "cloudMetrics": m
    }}

@router.get("/analytics/productivity")
async def analytics_productivity(days: int = 14):
    ts = metrics_engine.generate_time_series(days)
    for i, t in enumerate(ts):
        t["date"] = f"D{i+1}"
    return {"data": {"trend": ts}}

@router.get("/analytics/categories")
async def analytics_categories():
    return {"data": {"categories": [
        {"category": "WORK", "total": 57, "completed": 42, "completionRate": 74},
        {"category": "HEALTH", "total": 25, "completed": 20, "completionRate": 80},
        {"category": "PERSONAL", "total": 23, "completed": 16, "completionRate": 70},
        {"category": "FINANCE", "total": 13, "completed": 10, "completionRate": 77}
    ]}}

@router.get("/analytics/completion")
async def analytics_completion(weeks: int = 8):
    return {"data": {"weekly": [{"weekLabel": f"Wk{i+1}", "completed": 40 + i*2, "missed": 10 - i, "total": 50 + i} for i in range(weeks)]}}

@router.get("/analytics/heatmap")
async def analytics_heatmap():
    return {"data": {"heatmap": [{"hour": h, "count": [0,0,0,0,0,0,3,5,9,10,8,7,5,4,6,7,8,6,5,4,3,2,1,0][h]} for h in range(24)]}}

@router.get("/reminders")
async def reminders_list(limit: int = 10):
    import datetime
    m = metrics_engine.generate_current_metrics()
    incidents = metrics_engine.detect_incidents(m)
    
    # Enrich with telemetry context for notifications
    risk = metrics_engine.calculate_outage_probability(m)
    recs = metrics_engine.get_recommendations(m)
    recommendation = recs[0] if recs else "System operational."
    
    telemetry_context = {
        **m,
        "risk": round(risk, 1),
        "recommendation": recommendation
    }
    
    for inc in incidents:
        notifier.dispatch_incident(inc, telemetry_context)
            
    # Add a dummy completed incident for history
    incidents.append({
        "reminderId": "inc-resolved-01", 
        "title": "Automated System Check: Healthy", 
        "category": "OTHER", 
        "scheduledTime": datetime.datetime.utcnow().isoformat() + "Z", 
        "priority": "LOW", 
        "status": "COMPLETED", 
        "aiOptimizedTime": datetime.datetime.utcnow().isoformat() + "Z",
        "tags": ["auto-resolved"]
    })
    
    return {"data": {"reminders": incidents}}

@router.post("/reminders")
async def reminders_create(data: Dict[Any, Any]):
    req = OptimizeRequest(
        userId="demo",
        scheduledTime=data.get("scheduledTime", ""),
        category=data.get("category", "WORK"),
        priority=data.get("priority", "MEDIUM"),
        title=data.get("title", "")
    )
    optimized_time = data.get("scheduledTime")
    try:
        opt_response = await optimize_time(req)
        optimized_time = opt_response.optimizedTime
    except Exception:
        pass
    return {"data": {**data, "reminderId": "mock-id", "status": "PENDING", "aiOptimizedTime": optimized_time}}

@router.put("/reminders/{id}")
async def reminders_update(id: str, data: Dict[Any, Any]):
    return {"data": {**data, "reminderId": id}}

@router.delete("/reminders/{id}")
async def reminders_delete(id: str):
    return {"data": {"success": True}}

@router.post("/reminders/{id}/complete")
async def reminders_complete(id: str):
    return {"data": {"success": True, "status": "COMPLETED"}}

@router.get("/auth/profile")
async def auth_profile(authorization: str = Header(None)):
    if authorization and authorization.startswith("Bearer "):
        try:
            token = authorization.split(" ")[1]
            decoded_bytes = base64.b64decode(token)
            user_data = json.loads(decoded_bytes.decode("utf-8"))
            return {"data": user_data}
        except Exception:
            pass
    return {"data": {
        "userId": "demo-id",
        "name": "Demo User",
        "email": "demo@smartnotify.ai",
        "phone": "+91 98765 43210",
        "timezone": "Asia/Kolkata",
        "plan": "FREE",
        "notificationPreferences": { "email": True, "sms": True, "aiOptimize": True, "weeklyReport": False, "overloadAlerts": True },
        "createdAt": "2026-05-20T00:00:00Z"
    }}

@router.put("/auth/profile")
async def auth_update_profile(data: Dict[Any, Any]):
    return {"data": data}

@router.get("/notifications/history")
async def notifications_history():
    return {"data": notification_history}

@router.post("/notifications")
async def send_notification(data: Dict[Any, Any]):
    notif_type = data.get("type", "email")
    title = data.get("message", "Test notification message")
    priority = "HIGH" if notif_type == "email" else "CRITICAL"
    
    mock_incident = {
        "title": title,
        "priority": priority,
        "category": "WORK" if notif_type == "email" else "HEALTH"
    }
    
    if notif_type == "email":
        notifier.send_email_alert(mock_incident)
    else:
        notifier.send_sms_alert(mock_incident)
        
    return {"data": {"success": True, "type": notif_type}}

@router.get("/reminders/{id}")
async def reminders_get(id: str):
    import datetime
    return {"data": {
        "reminderId": id,
        "title": "Incident Details",
        "category": "OTHER",
        "scheduledTime": datetime.datetime.utcnow().isoformat() + "Z",
        "priority": "LOW",
        "status": "PENDING",
        "aiOptimizedTime": datetime.datetime.utcnow().isoformat() + "Z",
        "tags": []
    }}

@router.post("/simulate/critical")
async def simulate_critical():
    metrics_engine.set_simulation_mode("CRITICAL")
    return {"data": {"status": "success", "mode": "CRITICAL"}}

@router.post("/simulate/warning")
async def simulate_warning():
    metrics_engine.set_simulation_mode("WARNING")
    return {"data": {"status": "success", "mode": "WARNING"}}

@router.post("/simulate/recovery")
async def simulate_recovery():
    metrics_engine.set_simulation_mode("NORMAL")
    return {"data": {"status": "success", "mode": "NORMAL"}}
