import json
import boto3
import os
import logging
import sys
sys.path.insert(0, "/opt/python")
from utils import (
    success, error, not_found, server_error, unauthorized,
    parse_body, get_user_id, get_table, now_iso, put_metric, CORS_HEADERS
)

logger = logging.getLogger()
logger.setLevel(logging.INFO)

ses   = boto3.client("ses", region_name=os.environ.get("AWS_REGION", "ap-south-1"))
USERS = os.environ.get("USERS_TABLE", "smartnotify-users")
FROM  = os.environ.get("SES_FROM_EMAIL", "noreply@smartnotify.ai")


def lambda_handler(event, context):
    trigger = event.get("triggerSource", "")

    if trigger == "PostConfirmation_ConfirmSignUp":
        return post_confirmation(event)
    if trigger == "PreSignUp_SignUp":
        return event
    if trigger == "PostAuthentication_Authentication":
        return post_authentication(event)

    if event.get("httpMethod") == "OPTIONS":
        return {"statusCode": 200, "headers": CORS_HEADERS, "body": ""}

    method   = event.get("httpMethod", "")
    resource = event.get("resource", "")
    user_id  = get_user_id(event)
    if not user_id:
        return unauthorized()

    try:
        if method == "GET"    and resource == "/auth/profile": return get_profile(user_id)
        if method == "PUT"    and resource == "/auth/profile": return update_profile(event, user_id)
        if method == "DELETE" and resource == "/auth/profile": return delete_profile(user_id)
        return error("Route not found", 404)
    except Exception as e:
        logger.error(str(e), exc_info=True)
        return server_error(str(e))


def post_confirmation(event):
    attrs   = event["request"]["userAttributes"]
    user_id = attrs["sub"]
    email   = attrs.get("email", "")
    name    = attrs.get("name", email.split("@")[0])
    phone   = attrs.get("phone_number", "")

    table = get_table(USERS)
    if table.get_item(Key={"userId": user_id}).get("Item"):
        return event

    table.put_item(Item={
        "userId":  user_id,
        "email":   email,
        "name":    name,
        "phone":   phone,
        "notificationPreferences": {"email": True, "sms": bool(phone), "pushEnabled": True},
        "timezone": "Asia/Kolkata",
        "plan":    "FREE",
        "onboardingComplete": False,
        "createdAt": now_iso(),
        "updatedAt": now_iso()
    })
    put_metric("UsersRegistered", 1)
    send_welcome(email, name)
    return event


def post_authentication(event):
    user_id = event["request"]["userAttributes"]["sub"]
    try:
        get_table(USERS).update_item(
            Key={"userId": user_id},
            UpdateExpression="SET lastLoginAt = :t, updatedAt = :u",
            ExpressionAttributeValues={":t": now_iso(), ":u": now_iso()}
        )
        put_metric("UserLogins", 1)
    except Exception as e:
        logger.warning(f"Login update failed: {e}")
    return event


def get_profile(user_id):
    item = get_table(USERS).get_item(Key={"userId": user_id}).get("Item")
    if not item:
        return not_found("User profile")
    return success(item)


def update_profile(event, user_id):
    body  = parse_body(event)
    table = get_table(USERS)
    allowed = ["name", "phone", "timezone", "notificationPreferences", "onboardingComplete"]

    expr_parts  = ["updatedAt = :updated"]
    expr_names  = {}
    expr_values = {":updated": now_iso()}

    for field in allowed:
        if field in body:
            k = f"#f_{field}"
            v = f":v_{field}"
            expr_names[k]  = field
            expr_values[v] = body[field]
            expr_parts.append(f"{k} = {v}")

    if len(expr_parts) == 1:
        return error("No updatable fields provided")

    update_kwargs = {
        "Key": {"userId": user_id},
        "UpdateExpression": "SET " + ", ".join(expr_parts),
        "ExpressionAttributeValues": expr_values
    }
    if expr_names:
        update_kwargs["ExpressionAttributeNames"] = expr_names

    table.update_item(**update_kwargs)
    updated = table.get_item(Key={"userId": user_id}).get("Item", {})
    put_metric("ProfilesUpdated", 1)
    return success(updated, "Profile updated")


def delete_profile(user_id):
    get_table(USERS).update_item(
        Key={"userId": user_id},
        UpdateExpression="SET accountStatus = :s, updatedAt = :u",
        ExpressionAttributeValues={":s": "DELETED", ":u": now_iso()}
    )
    put_metric("AccountsDeleted", 1)
    return success({"userId": user_id}, "Account scheduled for deletion")


def send_welcome(email, name):
    html = f"""<!DOCTYPE html>
<html><body style="font-family:sans-serif;background:#030712;padding:20px;">
<div style="max-width:560px;margin:0 auto;background:#1e293b;border-radius:16px;overflow:hidden;">
  <div style="background:linear-gradient(135deg,#6366f1,#8b5cf6);padding:40px;text-align:center;">
    <h1 style="color:#fff;margin:0;font-size:28px;">&#9889; Welcome to SmartNotify AI</h1>
  </div>
  <div style="padding:32px;">
    <h2 style="color:#f1f5f9;">Hey {name}! &#128075;</h2>
    <p style="color:#94a3b8;line-height:1.7;">Welcome aboard! SmartNotify AI uses machine learning on AWS to optimize your schedule and monitor your wellness.</p>
    <div style="margin:24px 0;">
      <div style="background:#0f172a;border-radius:10px;padding:16px;margin-bottom:12px;border-left:4px solid #6366f1;">
        <b style="color:#f8fafc;">&#129504; AI-Powered Scheduling</b>
        <p style="color:#64748b;margin:4px 0 0;font-size:13px;">Reminders optimized to your productivity patterns</p>
      </div>
      <div style="background:#0f172a;border-radius:10px;padding:16px;margin-bottom:12px;border-left:4px solid #22c55e;">
        <b style="color:#f8fafc;">&#128154; Wellness Monitoring</b>
        <p style="color:#64748b;margin:4px 0 0;font-size:13px;">Real-time stress and productivity tracking</p>
      </div>
      <div style="background:#0f172a;border-radius:10px;padding:16px;border-left:4px solid #f59e0b;">
        <b style="color:#f8fafc;">&#128202; Smart Analytics</b>
        <p style="color:#64748b;margin:4px 0 0;font-size:13px;">Detailed insights into your daily patterns</p>
      </div>
    </div>
  </div>
</div>
</body></html>"""
    try:
        ses.send_email(
            Source=FROM,
            Destination={"ToAddresses": [email]},
            Message={
                "Subject": {"Data": "Welcome to SmartNotify AI!", "Charset": "UTF-8"},
                "Body": {
                    "Html": {"Data": html, "Charset": "UTF-8"},
                    "Text": {"Data": f"Welcome to SmartNotify AI, {name}!", "Charset": "UTF-8"}
                }
            }
        )
    except Exception as e:
        logger.warning(f"Welcome email failed: {e}")
