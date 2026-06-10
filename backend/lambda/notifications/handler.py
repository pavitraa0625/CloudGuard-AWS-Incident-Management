import json
import boto3
import os
import logging
import time
import uuid
import sys
sys.path.insert(0, "/opt/python")
from utils import (
    success, error, server_error, get_table, now_iso, put_metric, CORS_HEADERS
)

logger = logging.getLogger()
logger.setLevel(logging.INFO)

ses = boto3.client("ses", region_name=os.environ.get("AWS_REGION", "ap-south-1"))
sns = boto3.client("sns", region_name=os.environ.get("AWS_REGION", "ap-south-1"))

REMINDERS_TABLE     = os.environ.get("REMINDERS_TABLE", "smartnotify-reminders")
USERS_TABLE         = os.environ.get("USERS_TABLE", "smartnotify-users")
NOTIFICATIONS_TABLE = os.environ.get("NOTIFICATIONS_TABLE", "smartnotify-notifications")
SES_FROM            = os.environ.get("SES_FROM_EMAIL", "noreply@smartnotify.ai")


def lambda_handler(event, context):
    logger.info(json.dumps(event))

    if event.get("httpMethod") == "OPTIONS":
        return {"statusCode": 200, "headers": CORS_HEADERS, "body": ""}

    if event.get("source") == "eventbridge":
        return handle_scheduled(event)

    if event.get("httpMethod") == "POST":
        return handle_manual(event)

    return error("Method not supported", 405)


def handle_scheduled(event):
    reminder_id = event.get("reminderId")
    user_id     = event.get("userId")
    if not reminder_id or not user_id:
        logger.error("Missing reminderId or userId")
        return

    rem_table = get_table(REMINDERS_TABLE)
    reminder  = rem_table.get_item(Key={"userId": user_id, "reminderId": reminder_id}).get("Item")
    if not reminder or reminder.get("notificationSent"):
        return

    user = get_table(USERS_TABLE).get_item(Key={"userId": user_id}).get("Item")
    if not user:
        return

    prefs   = user.get("notificationPreferences", {})
    results = {}

    if prefs.get("email", True) and user.get("email"):
        results["email"] = send_email(user["email"], user.get("name", "User"), reminder)

    if prefs.get("sms", False) and user.get("phone"):
        results["sms"] = send_sms(user["phone"], reminder)

    rem_table.update_item(
        Key={"userId": user_id, "reminderId": reminder_id},
        UpdateExpression="SET notificationSent = :ns, updatedAt = :u",
        ExpressionAttributeValues={":ns": True, ":u": now_iso()}
    )

    log_notification(user_id, reminder_id, reminder["title"], results)
    put_metric("NotificationsSent", 1)
    return results


def handle_manual(event):
    body = {}
    try:
        body = json.loads(event.get("body", "{}"))
    except Exception:
        pass

    notif_type = body.get("type", "email")
    user_id    = body.get("userId")
    message    = body.get("message", "Test from SmartNotify AI")
    subject    = body.get("subject", "SmartNotify AI Notification")

    if not user_id:
        return error("userId required")

    user = get_table(USERS_TABLE).get_item(Key={"userId": user_id}).get("Item")
    if not user:
        return error("User not found", 404)

    results = {}
    if notif_type in ("email", "both") and user.get("email"):
        results["email"] = send_plain_email(user["email"], subject, message)
    if notif_type in ("sms", "both") and user.get("phone"):
        results["sms"] = send_sms_direct(user["phone"], message)

    put_metric("ManualNotificationsSent", 1)
    return success(results, "Notification sent")


def send_email(to_email, name, reminder):
    title       = reminder.get("title", "Reminder")
    description = reminder.get("description", "")
    category    = reminder.get("category", "WORK")
    priority    = reminder.get("priority", "MEDIUM")
    sched_time  = reminder.get("aiOptimizedTime", reminder.get("scheduledTime", ""))

    colors = {"CRITICAL": "#ef4444", "HIGH": "#f97316", "MEDIUM": "#6366f1", "LOW": "#22c55e"}
    color  = colors.get(priority, "#6366f1")

    html = f"""<!DOCTYPE html>
<html><head><meta charset="UTF-8"></head>
<body style="font-family:sans-serif;background:#030712;margin:0;padding:20px;">
<div style="max-width:580px;margin:0 auto;background:#1e293b;border-radius:16px;overflow:hidden;">
  <div style="background:linear-gradient(135deg,#6366f1,#8b5cf6);padding:32px;text-align:center;">
    <h1 style="color:#fff;margin:0;font-size:26px;">&#9889; SmartNotify AI</h1>
    <p style="color:rgba(255,255,255,.8);margin:8px 0 0;font-size:13px;">Intelligent Event and Wellness Management</p>
  </div>
  <div style="padding:32px;">
    <p style="color:#94a3b8;font-size:14px;margin:0 0 8px;">Hey {name},</p>
    <h2 style="color:#f1f5f9;font-size:20px;margin:0 0 20px;">You have a reminder! &#128276;</h2>
    <div style="background:#0f172a;border-radius:12px;padding:20px;border-left:4px solid {color};">
      <div style="margin-bottom:10px;">
        <span style="background:{color}22;color:{color};padding:3px 10px;border-radius:20px;font-size:11px;font-weight:600;">{priority}</span>
        <span style="background:#334155;color:#94a3b8;padding:3px 10px;border-radius:20px;font-size:11px;margin-left:6px;">{category}</span>
      </div>
      <h3 style="color:#f8fafc;font-size:18px;margin:0 0 8px;">{title}</h3>
      {f'<p style="color:#94a3b8;margin:0 0 12px;font-size:13px;">{description}</p>' if description else ''}
      <p style="color:#64748b;font-size:12px;margin:0;">&#128336; {sched_time}</p>
    </div>
    <p style="color:#475569;font-size:11px;text-align:center;margin-top:20px;">&#10024; Time AI-optimized for your peak productivity</p>
  </div>
</div>
</body></html>"""

    text = f"SmartNotify AI Reminder\n\n{title}\n{description}\nScheduled: {sched_time}\nPriority: {priority}"

    try:
        ses.send_email(
            Source=SES_FROM,
            Destination={"ToAddresses": [to_email]},
            Message={
                "Subject": {"Data": f"Reminder: {title}", "Charset": "UTF-8"},
                "Body": {
                    "Html": {"Data": html, "Charset": "UTF-8"},
                    "Text": {"Data": text, "Charset": "UTF-8"}
                }
            }
        )
        put_metric("EmailsSent", 1)
        return {"status": "sent", "to": to_email}
    except Exception as e:
        logger.error(f"SES failed: {e}")
        put_metric("EmailsFailed", 1)
        return {"status": "failed", "error": str(e)}


def send_sms(phone, reminder):
    title    = reminder.get("title", "Reminder")
    priority = reminder.get("priority", "MEDIUM")
    msg      = f"SmartNotify AI\nReminder: {title}\nPriority: {priority}"
    return send_sms_direct(phone, msg)


def send_sms_direct(phone, message):
    try:
        sns.publish(
            PhoneNumber=phone,
            Message=message,
            MessageAttributes={
                "AWS.SNS.SMS.SenderID": {"DataType": "String", "StringValue": "SmartNotify"},
                "AWS.SNS.SMS.SMSType":  {"DataType": "String", "StringValue": "Transactional"}
            }
        )
        put_metric("SMSSent", 1)
        return {"status": "sent", "to": phone}
    except Exception as e:
        logger.error(f"SNS failed: {e}")
        put_metric("SMSFailed", 1)
        return {"status": "failed", "error": str(e)}


def send_plain_email(to_email, subject, message):
    try:
        ses.send_email(
            Source=SES_FROM,
            Destination={"ToAddresses": [to_email]},
            Message={
                "Subject": {"Data": subject, "Charset": "UTF-8"},
                "Body": {"Text": {"Data": message, "Charset": "UTF-8"}}
            }
        )
        return {"status": "sent"}
    except Exception as e:
        return {"status": "failed", "error": str(e)}


def log_notification(user_id, reminder_id, title, results):
    try:
        get_table(NOTIFICATIONS_TABLE).put_item(Item={
            "notificationId": f"notif_{uuid.uuid4().hex[:12]}",
            "userId":         user_id,
            "reminderId":     reminder_id,
            "title":          title,
            "results":        results,
            "sentAt":         now_iso(),
            "ttl":            int(time.time()) + 30 * 24 * 3600
        })
    except Exception as e:
        logger.warning(f"Notification log failed: {e}")
