import json
import os
import logging
import urllib.request
import sys
sys.path.insert(0, "/opt/python")
from utils import (
    success, error, not_found, server_error, unauthorized,
    get_user_id, get_query_param, get_table, now_iso, put_metric, CORS_HEADERS
)
from datetime import datetime, timezone, timedelta

logger = logging.getLogger()
logger.setLevel(logging.INFO)

WELLNESS_TABLE  = os.environ.get("WELLNESS_TABLE", "smartnotify-wellness")
REMINDERS_TABLE = os.environ.get("REMINDERS_TABLE", "smartnotify-reminders")
AI_SERVICE_URL  = os.environ.get("AI_SERVICE_URL", "http://localhost:8000")


def lambda_handler(event, context):
    if event.get("httpMethod") == "OPTIONS":
        return {"statusCode": 200, "headers": CORS_HEADERS, "body": ""}

    method   = event.get("httpMethod", "")
    resource = event.get("resource", "")
    user_id  = get_user_id(event)
    if not user_id:
        return unauthorized()

    try:
        if method == "GET"  and resource == "/wellness/today":   return get_today(user_id)
        if method == "GET"  and resource == "/wellness/history": return get_history(event, user_id)
        if method == "POST" and resource == "/wellness/analyze": return analyze(user_id)
        if method == "GET"  and resource == "/wellness/insights":return get_insights(user_id)
        return error("Route not found", 404)
    except Exception as e:
        logger.error(str(e), exc_info=True)
        put_metric("WellnessErrors", 1)
        return server_error(str(e))


def get_today(user_id):
    today = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    item  = get_table(WELLNESS_TABLE).get_item(Key={"userId": user_id, "date": today}).get("Item")
    if not item:
        item = compute_wellness(user_id, today)
    return success(item)


def get_history(event, user_id):
    days  = min(int(get_query_param(event, "days", 7)), 90)
    today = datetime.now(timezone.utc)
    start = (today - timedelta(days=days)).strftime("%Y-%m-%d")
    end   = today.strftime("%Y-%m-%d")

    result = get_table(WELLNESS_TABLE).query(
        KeyConditionExpression="userId = :uid AND #d BETWEEN :s AND :e",
        ExpressionAttributeNames={"#d": "date"},
        ExpressionAttributeValues={":uid": user_id, ":s": start, ":e": end},
        ScanIndexForward=True
    )
    return success({"history": result.get("Items", []), "days": days})


def analyze(user_id):
    today = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    rems  = get_table(REMINDERS_TABLE).query(
        KeyConditionExpression="userId = :uid",
        ExpressionAttributeValues={":uid": user_id},
        Limit=100
    ).get("Items", [])

    total     = len(rems)
    completed = sum(1 for r in rems if r.get("status") == "COMPLETED")
    missed    = sum(1 for r in rems if r.get("status") == "MISSED")

    cats = {}
    for r in rems:
        c = r.get("category", "OTHER")
        cats[c] = cats.get(c, 0) + 1

    payload = json.dumps({
        "userId": user_id, "date": today,
        "reminderStats": {
            "total": total, "completed": completed, "missed": missed,
            "pending": total - completed - missed,
            "completionRate": round(completed / total * 100, 1) if total else 0
        },
        "categoryDistribution": cats,
        "recentReminders": rems[-20:]
    }).encode()

    try:
        req = urllib.request.Request(
            f"{AI_SERVICE_URL}/api/analyze-wellness",
            data=payload, headers={"Content-Type": "application/json"}, method="POST"
        )
        with urllib.request.urlopen(req, timeout=10) as resp:
            ai = json.loads(resp.read())

        item = {
            "userId": user_id, "date": today,
            "productivityScore": ai.get("productivityScore", 0),
            "stressLevel":       ai.get("stressLevel", 0),
            "overloadDetected":  ai.get("overloadDetected", False),
            "remindersCompleted": completed, "remindersMissed": missed,
            "totalReminders": total,
            "completionRate": round(completed / total * 100, 1) if total else 0,
            "focusHours":  ai.get("focusHours", 0),
            "breaksTaken": ai.get("breaksTaken", 0),
            "aiInsights":  ai.get("insights", ""),
            "recommendations": ai.get("recommendations", []),
            "updatedAt": now_iso()
        }
        get_table(WELLNESS_TABLE).put_item(Item=item)
        put_metric("WellnessAnalyzed", 1)
        put_metric("ProductivityScore", float(ai.get("productivityScore", 0)), "None")
        put_metric("StressLevel",       float(ai.get("stressLevel", 0)), "None")
        return success(item, "Wellness analysis complete")
    except Exception as e:
        logger.warning(f"AI service error: {e}")
        item = compute_wellness(user_id, today)
        return success(item, "Wellness computed (AI service unavailable)")


def get_insights(user_id):
    today    = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    week_ago = (datetime.now(timezone.utc) - timedelta(days=7)).strftime("%Y-%m-%d")
    hist = get_table(WELLNESS_TABLE).query(
        KeyConditionExpression="userId = :uid AND #d BETWEEN :s AND :e",
        ExpressionAttributeNames={"#d": "date"},
        ExpressionAttributeValues={":uid": user_id, ":s": week_ago, ":e": today}
    ).get("Items", [])

    payload = json.dumps({"userId": user_id, "history": hist}).encode()
    try:
        req = urllib.request.Request(
            f"{AI_SERVICE_URL}/api/insights",
            data=payload, headers={"Content-Type": "application/json"}, method="POST"
        )
        with urllib.request.urlopen(req, timeout=8) as resp:
            return success(json.loads(resp.read()))
    except Exception:
        return success({
            "insights": ["Keep up with daily reminders for best productivity",
                         "Maintain a consistent schedule",
                         "Take regular breaks to reduce stress"],
            "trend": "stable", "nextBestTime": "09:00"
        })


def compute_wellness(user_id, date):
    import random
    rems  = get_table(REMINDERS_TABLE).query(
        KeyConditionExpression="userId = :uid",
        ExpressionAttributeValues={":uid": user_id}, Limit=50
    ).get("Items", [])
    total     = len(rems)
    completed = sum(1 for r in rems if r.get("status") == "COMPLETED")
    missed    = sum(1 for r in rems if r.get("status") == "MISSED")
    rate      = round(completed / total * 100, 1) if total else 0
    prod      = min(100, int(rate * 0.7 + random.randint(10, 30)))
    stress    = max(0, min(100, 100 - prod + random.randint(-10, 10)))

    item = {
        "userId": user_id, "date": date,
        "productivityScore": prod, "stressLevel": stress,
        "overloadDetected": total > 15 or stress > 75,
        "remindersCompleted": completed, "remindersMissed": missed,
        "totalReminders": total, "completionRate": rate,
        "focusHours": round(prod / 20, 1), "breaksTaken": max(1, total // 5),
        "aiInsights": "Complete more reminders to improve your productivity score",
        "recommendations": [
            "Schedule important tasks in the morning",
            "Take a 5-minute break every hour",
            "Review pending reminders before end of day"
        ],
        "updatedAt": now_iso()
    }
    get_table(WELLNESS_TABLE).put_item(Item=item)
    return item
