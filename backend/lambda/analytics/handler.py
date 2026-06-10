import json
import os
import logging
from collections import defaultdict
from datetime import datetime, timezone, timedelta
import sys
sys.path.insert(0, "/opt/python")
from utils import (
    success, error, server_error, unauthorized,
    get_user_id, get_query_param, get_table, now_iso, put_metric, CORS_HEADERS
)

logger = logging.getLogger()
logger.setLevel(logging.INFO)

REMINDERS_TABLE = os.environ.get("REMINDERS_TABLE", "smartnotify-reminders")
WELLNESS_TABLE  = os.environ.get("WELLNESS_TABLE",  "smartnotify-wellness")


def lambda_handler(event, context):
    if event.get("httpMethod") == "OPTIONS":
        return {"statusCode": 200, "headers": CORS_HEADERS, "body": ""}

    method   = event.get("httpMethod", "")
    resource = event.get("resource", "")
    user_id  = get_user_id(event)
    if not user_id:
        return unauthorized()

    try:
        if method == "GET" and resource == "/analytics/summary":    return get_summary(user_id)
        if method == "GET" and resource == "/analytics/productivity":return get_productivity(event, user_id)
        if method == "GET" and resource == "/analytics/categories": return get_categories(user_id)
        if method == "GET" and resource == "/analytics/completion": return get_completion(event, user_id)
        if method == "GET" and resource == "/analytics/heatmap":    return get_heatmap(user_id)
        return error("Route not found", 404)
    except Exception as e:
        logger.error(str(e), exc_info=True)
        return server_error(str(e))


def get_summary(user_id):
    rems = get_table(REMINDERS_TABLE).query(
        KeyConditionExpression="userId = :uid",
        ExpressionAttributeValues={":uid": user_id}
    ).get("Items", [])

    total     = len(rems)
    completed = sum(1 for r in rems if r.get("status") == "COMPLETED")
    missed    = sum(1 for r in rems if r.get("status") == "MISSED")
    pending   = sum(1 for r in rems if r.get("status") == "PENDING")
    rate      = round(completed / total * 100, 1) if total else 0

    week_ago  = (datetime.now(timezone.utc) - timedelta(days=7)).isoformat()
    week_rems = [r for r in rems if r.get("createdAt", "") >= week_ago]
    week_done = sum(1 for r in week_rems if r.get("status") == "COMPLETED")

    well = get_table(WELLNESS_TABLE).query(
        KeyConditionExpression="userId = :uid",
        ExpressionAttributeValues={":uid": user_id},
        ScanIndexForward=False, Limit=1
    ).get("Items", [{}])[0]

    cats  = defaultdict(int)
    pris  = defaultdict(int)
    for r in rems:
        cats[r.get("category", "OTHER")] += 1
        pris[r.get("priority", "MEDIUM")] += 1

    put_metric("AnalyticsSummaryFetched", 1)
    return success({
        "totalReminders": total, "completed": completed,
        "missed": missed, "pending": pending, "completionRate": rate,
        "weeklyReminders": len(week_rems), "weeklyCompleted": week_done,
        "currentStreak": calc_streak(user_id),
        "productivityScore": well.get("productivityScore", 0),
        "stressLevel": well.get("stressLevel", 0),
        "overloadDetected": well.get("overloadDetected", False),
        "categoryBreakdown": dict(cats),
        "priorityBreakdown": dict(pris),
        "lastUpdated": now_iso()
    })


def get_productivity(event, user_id):
    days  = min(int(get_query_param(event, "days", 14)), 90)
    today = datetime.now(timezone.utc)
    start = (today - timedelta(days=days)).strftime("%Y-%m-%d")
    end   = today.strftime("%Y-%m-%d")

    items = get_table(WELLNESS_TABLE).query(
        KeyConditionExpression="userId = :uid AND #d BETWEEN :s AND :e",
        ExpressionAttributeNames={"#d": "date"},
        ExpressionAttributeValues={":uid": user_id, ":s": start, ":e": end},
        ScanIndexForward=True
    ).get("Items", [])

    date_map = {i["date"]: i for i in items}
    trend    = []
    for n in range(days):
        d = (today - timedelta(days=days - 1 - n)).strftime("%Y-%m-%d")
        w = date_map.get(d)
        trend.append({
            "date": d,
            "productivityScore": w.get("productivityScore") if w else None,
            "stressLevel":       w.get("stressLevel")       if w else None,
            "completionRate":    w.get("completionRate")     if w else None,
            "totalReminders":    w.get("totalReminders", 0)  if w else 0
        })
    return success({"trend": trend, "days": days})


def get_categories(user_id):
    rems = get_table(REMINDERS_TABLE).query(
        KeyConditionExpression="userId = :uid",
        ExpressionAttributeValues={":uid": user_id}
    ).get("Items", [])

    stats = defaultdict(lambda: {"total": 0, "completed": 0, "missed": 0, "pending": 0})
    for r in rems:
        c  = r.get("category", "OTHER")
        st = r.get("status", "PENDING")
        stats[c]["total"] += 1
        if st in stats[c]:
            stats[c][st] += 1

    breakdown = []
    for cat, s in stats.items():
        t    = s["total"]
        rate = round(s["completed"] / t * 100, 1) if t else 0
        breakdown.append({"category": cat, "total": t,
                          "completed": s["completed"], "missed": s["missed"],
                          "pending": s["pending"], "completionRate": rate})
    breakdown.sort(key=lambda x: x["total"], reverse=True)
    return success({"categories": breakdown})


def get_completion(event, user_id):
    weeks = min(int(get_query_param(event, "weeks", 8)), 26)
    rems  = get_table(REMINDERS_TABLE).query(
        KeyConditionExpression="userId = :uid",
        ExpressionAttributeValues={":uid": user_id}
    ).get("Items", [])

    week_stats = defaultdict(lambda: {"completed": 0, "missed": 0, "total": 0})
    for r in rems:
        created = r.get("createdAt", "")
        if created:
            try:
                dt  = datetime.fromisoformat(created.replace("Z", "+00:00"))
                key = dt.strftime("%Y-W%W")
                week_stats[key]["total"] += 1
                st = r.get("status", "PENDING")
                if st in ("completed", "COMPLETED"):
                    week_stats[key]["completed"] += 1
                elif st in ("missed", "MISSED"):
                    week_stats[key]["missed"] += 1
            except Exception:
                pass

    today  = datetime.now(timezone.utc)
    weekly = []
    for i in range(weeks - 1, -1, -1):
        ws  = today - timedelta(weeks=i)
        key = ws.strftime("%Y-W%W")
        s   = week_stats.get(key, {"completed": 0, "missed": 0, "total": 0})
        r   = round(s["completed"] / s["total"] * 100, 1) if s["total"] else 0
        weekly.append({"week": key, "weekLabel": ws.strftime("Week of %b %d"),
                       "completed": s["completed"], "missed": s["missed"],
                       "total": s["total"], "completionRate": r})
    return success({"weekly": weekly})


def get_heatmap(user_id):
    rems = get_table(REMINDERS_TABLE).query(
        KeyConditionExpression="userId = :uid",
        ExpressionAttributeValues={":uid": user_id}
    ).get("Items", [])

    heat = defaultdict(int)
    for r in rems:
        sched = r.get("scheduledTime", "")
        if sched:
            try:
                dt  = datetime.fromisoformat(sched.replace("Z", "+00:00"))
                heat[f"{dt.weekday()}-{dt.hour}"] += 1
            except Exception:
                pass

    days  = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]
    cells = []
    for d in range(7):
        for h in range(24):
            cells.append({"day": days[d], "dayIndex": d, "hour": h, "count": heat.get(f"{d}-{h}", 0)})
    return success({"heatmap": cells, "days": days})


def calc_streak(user_id):
    today = datetime.now(timezone.utc)
    streak = 0
    for i in range(30):
        d = (today - timedelta(days=i)).strftime("%Y-%m-%d")
        item = get_table(WELLNESS_TABLE).get_item(Key={"userId": user_id, "date": d}).get("Item")
        if item and item.get("productivityScore", 0) > 50:
            streak += 1
        else:
            break
    return streak
