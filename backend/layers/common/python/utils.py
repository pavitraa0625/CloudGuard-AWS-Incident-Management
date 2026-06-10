import json
import boto3
import logging
import os
from datetime import datetime, timezone
from decimal import Decimal
import uuid

logger = logging.getLogger()
logger.setLevel(logging.INFO)

CORS_HEADERS = {
    "Access-Control-Allow-Origin": os.environ.get("FRONTEND_URL", "*"),
    "Access-Control-Allow-Headers": "Content-Type,Authorization,X-Amz-Date,X-Api-Key",
    "Access-Control-Allow-Methods": "GET,POST,PUT,DELETE,OPTIONS",
    "Content-Type": "application/json"
}

def response(status_code, body):
    return {
        "statusCode": status_code,
        "headers": CORS_HEADERS,
        "body": json.dumps(body, default=decimal_serializer)
    }

def success(data, message="Success"):
    return response(200, {"success": True, "message": message, "data": data})

def created(data, message="Created"):
    return response(201, {"success": True, "message": message, "data": data})

def error(message, status_code=400):
    return response(status_code, {"success": False, "error": message})

def unauthorized():
    return error("Unauthorized", 401)

def not_found(resource="Resource"):
    return error(f"{resource} not found", 404)

def server_error(msg="Internal server error"):
    return error(msg, 500)

def decimal_serializer(obj):
    if isinstance(obj, Decimal):
        return float(obj)
    raise TypeError(f"Type {type(obj)} not serializable")

def parse_body(event):
    try:
        body = event.get("body", "{}")
        if isinstance(body, str):
            return json.loads(body)
        return body or {}
    except json.JSONDecodeError:
        return {}

def get_user_id(event):
    try:
        return event["requestContext"]["authorizer"]["claims"]["sub"]
    except (KeyError, TypeError):
        return None

def get_path_param(event, key):
    return (event.get("pathParameters") or {}).get(key)

def get_query_param(event, key, default=None):
    return (event.get("queryStringParameters") or {}).get(key, default)

dynamodb = boto3.resource("dynamodb", region_name=os.environ.get("AWS_REGION", "ap-south-1"))

def get_table(name):
    return dynamodb.Table(name)

def generate_id(prefix=""):
    return f"{prefix}{uuid.uuid4().hex[:12]}"

def now_iso():
    return datetime.now(timezone.utc).isoformat()

cw = boto3.client("cloudwatch", region_name=os.environ.get("AWS_REGION", "ap-south-1"))

def put_metric(metric_name, value=1, unit="Count", dimensions=None):
    try:
        cw.put_metric_data(
            Namespace="SmartNotifyAI",
            MetricData=[{
                "MetricName": metric_name,
                "Value": value,
                "Unit": unit,
                "Timestamp": datetime.now(timezone.utc),
                "Dimensions": dimensions or []
            }]
        )
    except Exception as e:
        logger.warning(f"CloudWatch metric failed: {e}")

VALID_CATEGORIES = {"WORK", "HEALTH", "PERSONAL", "FINANCE", "EDUCATION", "SOCIAL", "OTHER"}
VALID_PRIORITIES = {"LOW", "MEDIUM", "HIGH", "CRITICAL"}
VALID_RECURRENCES = {"NONE", "DAILY", "WEEKLY", "MONTHLY"}

def validate_reminder(data):
    if not data.get("title"):
        return False, "Title is required"
    if len(data["title"]) > 200:
        return False, "Title too long (max 200 chars)"
    if data.get("category") and data["category"] not in VALID_CATEGORIES:
        return False, f"Invalid category. Must be one of: {VALID_CATEGORIES}"
    if data.get("priority") and data["priority"] not in VALID_PRIORITIES:
        return False, "Invalid priority"
    if not data.get("scheduledTime"):
        return False, "scheduledTime is required"
    try:
        datetime.fromisoformat(data["scheduledTime"].replace("Z", "+00:00"))
    except ValueError:
        return False, "Invalid scheduledTime format (ISO 8601 required)"
    return True, ""
