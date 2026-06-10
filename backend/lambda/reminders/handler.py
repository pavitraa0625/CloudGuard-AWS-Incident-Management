import json
import boto3
import os
import logging
import urllib.request
import sys
sys.path.insert(0, "/opt/python")
from utils import (
    success, created, error, not_found, server_error, unauthorized,
    parse_body, get_user_id, get_path_param, get_query_param,
    get_table, generate_id, now_iso, put_metric, validate_reminder, CORS_HEADERS
)
from datetime import datetime, timezone

logger = logging.getLogger()
logger.setLevel(logging.INFO)

events_client = boto3.client("events", region_name=os.environ.get("AWS_REGION", "ap-south-1"))

REMINDERS_TABLE     = os.environ.get("REMINDERS_TABLE", "smartnotify-reminders")
NOTIFICATION_LAMBDA = os.environ.get("NOTIFICATION_LAMBDA_ARN", "")
AI_SERVICE_URL      = os.environ.get("AI_SERVICE_URL", "")


def lambda_handler(event, context):
    logger.info(json.dumps(event))

    if event.get("httpMethod") == "OPTIONS":
        return {"statusCode": 200, "headers": CORS_HEADERS, "body": ""}

    if event.get("source") == "eventbridge" and event.get("action") == "cleanup-missed":
        return cleanup_missed()

    method   = event.get("httpMethod", "")
    resource = event.get("resource", "")
    user_id  = get_user_id(event)
    if not user_id:
        return unauthorized()

    try:
        if method == "POST"   and resource == "/reminders":                     return create_reminder(event, user_id)
        if method == "GET"    and resource == "/reminders":                     return list_reminders(event, user_id)
        if method == "GET"    and resource == "/reminders/{reminderId}":        return get_reminder(event, user_id)
        if method == "PUT"    and resource == "/reminders/{reminderId}":        return update_reminder(event, user_id)
        if method == "DELETE" and resource == "/reminders/{reminderId}":        return delete_reminder(event, user_id)
        if method == "POST"   and resource == "/reminders/{reminderId}/complete": return complete_reminder(event, user_id)
        return error("Route not found", 404)
    except Exception as e:
        logger.error(str(e), exc_info=True)
        put_metric("LambdaErrors", 1, dimensions=[{"Name": "Function", "Value": "reminders"}])
        return server_error(str(e))


def create_reminder(event, user_id):
    body = parse_body(event)
    valid, msg = validate_reminder(body)
    if not valid:
        return error(msg)

    reminder_id = generate_id("rem_")
    ai_time = body["scheduledTime"]

    try:
        payload = json.dumps({
            "userId": user_id,
            "scheduledTime": body["scheduledTime"],
            "category": body.get("category", "WORK"),
            "priority": body.get("priority", "MEDIUM")
        }).encode()
        req = urllib.request.Request(
            f"{AI_SERVICE_URL}/api/optimize-time",
            data=payload,
            headers={"Content-Type": "application/json"},
            method="POST"
        )
        with urllib.request.urlopen(req, timeout=3) as resp:
            ai_resp = json.loads(resp.read())
            ai_time = ai_resp.get("optimizedTime", body["scheduledTime"])
    except Exception as e:
        logger.warning(f"AI service unavailable: {e}")

    item = {
        "userId": user_id,
        "reminderId": reminder_id,
        "title": body["title"],
        "description": body.get("description", ""),
        "category": body.get("category", "WORK"),
        "priority": body.get("priority", "MEDIUM"),
        "scheduledTime": body["scheduledTime"],
        "originalTime": body["scheduledTime"],
        "aiOptimizedTime": ai_time,
        "status": "PENDING",
        "recurrence": body.get("recurrence", "NONE"),
        "notificationSent": False,
        "completedAt": None,
        "tags": body.get("tags", []),
        "eventBridgeRuleId": None,
        "createdAt": now_iso(),
        "updatedAt": now_iso()
    }

    rule_id = schedule_eventbridge(reminder_id, user_id, ai_time, body["title"])
    if rule_id:
        item["eventBridgeRuleId"] = rule_id

    get_table(REMINDERS_TABLE).put_item(Item=item)
    put_metric("RemindersCreated", 1, dimensions=[{"Name": "Category", "Value": item["category"]}])
    return created(item, "Reminder created successfully")


def list_reminders(event, user_id):
    table    = get_table(REMINDERS_TABLE)
    category = get_query_param(event, "category")
    status   = get_query_param(event, "status")
    limit    = int(get_query_param(event, "limit", 50))

    kwargs = {
        "KeyConditionExpression": "userId = :uid",
        "ExpressionAttributeValues": {":uid": user_id},
        "Limit": min(limit, 100),
        "ScanIndexForward": True
    }

    filters = []
    if category:
        filters.append("category = :cat")
        kwargs["ExpressionAttributeValues"][":cat"] = category
    if status:
        filters.append("#st = :status")
        kwargs["ExpressionAttributeValues"][":status"] = status
        kwargs.setdefault("ExpressionAttributeNames", {})["#st"] = "status"
    if filters:
        kwargs["FilterExpression"] = " AND ".join(filters)

    result = table.query(**kwargs)
    items  = result.get("Items", [])
    put_metric("RemindersListed", 1)
    return success({"reminders": items, "count": len(items)})


def get_reminder(event, user_id):
    rid = get_path_param(event, "reminderId")
    if not rid:
        return error("reminderId required")
    item = get_table(REMINDERS_TABLE).get_item(Key={"userId": user_id, "reminderId": rid}).get("Item")
    if not item:
        return not_found("Reminder")
    return success(item)


def update_reminder(event, user_id):
    rid  = get_path_param(event, "reminderId")
    body = parse_body(event)
    if not rid:
        return error("reminderId required")

    table    = get_table(REMINDERS_TABLE)
    existing = table.get_item(Key={"userId": user_id, "reminderId": rid}).get("Item")
    if not existing:
        return not_found("Reminder")

    expr_parts  = ["updatedAt = :updated"]
    expr_names  = {}
    expr_values = {":updated": now_iso()}

    for field in ["title", "description", "category", "priority", "scheduledTime", "recurrence", "tags"]:
        if field in body:
            k = f"#f_{field}"
            v = f":v_{field}"
            expr_names[k]  = field
            expr_values[v] = body[field]
            expr_parts.append(f"{k} = {v}")

    if "scheduledTime" in body and existing.get("eventBridgeRuleId"):
        delete_eventbridge_rule(existing["eventBridgeRuleId"])
        new_rule = schedule_eventbridge(rid, user_id, body["scheduledTime"], body.get("title", existing["title"]))
        if new_rule:
            expr_names["#eb"]  = "eventBridgeRuleId"
            expr_values[":eb"] = new_rule
            expr_parts.append("#eb = :eb")

    update_kwargs = {
        "Key": {"userId": user_id, "reminderId": rid},
        "UpdateExpression": "SET " + ", ".join(expr_parts),
        "ExpressionAttributeValues": expr_values
    }
    if expr_names:
        update_kwargs["ExpressionAttributeNames"] = expr_names

    table.update_item(**update_kwargs)
    updated = table.get_item(Key={"userId": user_id, "reminderId": rid}).get("Item")
    put_metric("RemindersUpdated", 1)
    return success(updated, "Reminder updated")


def delete_reminder(event, user_id):
    rid = get_path_param(event, "reminderId")
    if not rid:
        return error("reminderId required")
    table    = get_table(REMINDERS_TABLE)
    existing = table.get_item(Key={"userId": user_id, "reminderId": rid}).get("Item")
    if not existing:
        return not_found("Reminder")
    if existing.get("eventBridgeRuleId"):
        delete_eventbridge_rule(existing["eventBridgeRuleId"])
    table.delete_item(Key={"userId": user_id, "reminderId": rid})
    put_metric("RemindersDeleted", 1)
    return success({"reminderId": rid}, "Reminder deleted")


def complete_reminder(event, user_id):
    rid = get_path_param(event, "reminderId")
    if not rid:
        return error("reminderId required")
    table = get_table(REMINDERS_TABLE)
    if not table.get_item(Key={"userId": user_id, "reminderId": rid}).get("Item"):
        return not_found("Reminder")
    table.update_item(
        Key={"userId": user_id, "reminderId": rid},
        UpdateExpression="SET #st = :s, completedAt = :ca, updatedAt = :u",
        ExpressionAttributeNames={"#st": "status"},
        ExpressionAttributeValues={":s": "COMPLETED", ":ca": now_iso(), ":u": now_iso()}
    )
    put_metric("RemindersCompleted", 1)
    return success({"reminderId": rid, "status": "COMPLETED"}, "Reminder completed")


def cleanup_missed():
    from boto3.dynamodb.conditions import Attr
    table  = get_table(REMINDERS_TABLE)
    now    = now_iso()
    result = table.scan(FilterExpression=Attr("status").eq("PENDING") & Attr("scheduledTime").lt(now))
    count  = 0
    for item in result.get("Items", []):
        table.update_item(
            Key={"userId": item["userId"], "reminderId": item["reminderId"]},
            UpdateExpression="SET #st = :s, updatedAt = :u",
            ExpressionAttributeNames={"#st": "status"},
            ExpressionAttributeValues={":s": "MISSED", ":u": now}
        )
        count += 1
    return {"statusCode": 200, "body": f"Marked {count} reminders as MISSED"}


def schedule_eventbridge(reminder_id, user_id, scheduled_time_iso, title):
    try:
        dt = datetime.fromisoformat(scheduled_time_iso.replace("Z", "+00:00"))
        if dt <= datetime.now(timezone.utc):
            return None
        cron       = f"cron({dt.minute} {dt.hour} {dt.day} {dt.month} ? {dt.year})"
        rule_name  = f"smartnotify-rem-{reminder_id}"
        events_client.put_rule(Name=rule_name, ScheduleExpression=cron, State="ENABLED",
                               Description=f"SmartNotify: {title[:50]}")
        events_client.put_targets(Rule=rule_name, Targets=[{
            "Id": f"target-{reminder_id}",
            "Arn": NOTIFICATION_LAMBDA,
            "Input": json.dumps({"source": "eventbridge", "reminderId": reminder_id,
                                 "userId": user_id, "title": title})
        }])
        return rule_name
    except Exception as e:
        logger.error(f"EventBridge scheduling failed: {e}")
        return None


def delete_eventbridge_rule(rule_name):
    try:
        rid = rule_name.split("-")[-1]
        events_client.remove_targets(Rule=rule_name, Ids=[f"target-{rid}"])
        events_client.delete_rule(Name=rule_name)
    except Exception as e:
        logger.warning(f"Could not delete rule {rule_name}: {e}")
