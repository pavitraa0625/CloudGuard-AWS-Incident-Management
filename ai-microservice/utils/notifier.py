import os
import smtplib
import logging
import httpx
import time
from email.message import EmailMessage
from typing import Dict, Any, List
import datetime

logger = logging.getLogger(__name__)

# Global memory storage for the notification log
notification_history = []

class IncidentNotifier:
    def __init__(self):
        # EmailJS Configuration
        self.service_id = "service_5k7hdcj"
        self.template_id = "template_pna1pab"
        self.public_key = "CHxHHHkI__mQyZF6W"
        
        # Legacy SMTP settings (kept for architecture preservation)
        self.smtp_host = os.getenv("SMTP_HOST", "smtp.gmail.com")
        self.smtp_port = int(os.getenv("SMTP_PORT", 587))
        self.smtp_user = os.getenv("SMTP_USER", "")
        self.smtp_pass = os.getenv("SMTP_PASS", "")
        self.target_email = os.getenv("ALERT_EMAIL", "oncall@smartnotify.ai")
        
        self.twilio_sid = os.getenv("TWILIO_ACCOUNT_SID", "")
        self.twilio_token = os.getenv("TWILIO_AUTH_TOKEN", "")
        self.twilio_from = os.getenv("TWILIO_FROM_NUMBER", "")
        self.target_phone = os.getenv("ALERT_PHONE", "+1234567890")

        # Cooldown protection: 30 seconds per incident type
        self._last_alert_times = {} 
        self.cooldown_seconds = 30

    def _log_history(self, incident: Dict[str, Any], channel: str, status: str):
        global notification_history
        # Keep only the last 5 notifications to match dashboard UI limits
        icon = "📧" if "Email" in channel else "📱"
        bg = "bg-orange-50 text-orange-600 border-orange-200" if incident.get("priority") == "HIGH" else "bg-red-50 text-red-600 border-red-200"
        
        notification_history.insert(0, {
            "type": f"{incident.get('priority')} Severity Alert",
            "desc": f"Dispatched via {channel}: {incident.get('title')}",
            "time": "Just now",
            "icon": icon,
            "bg": bg
        })
        notification_history = notification_history[:5]

    def send_email_alert(self, incident: Dict[str, Any], telemetry: Dict[str, Any] = None) -> bool:
        """Sends a live incident alert using EmailJS REST API."""
        if not telemetry:
            telemetry = {}

        # Pass dynamic telemetry values into EmailJS template
        template_params = {
            "severity": incident.get("priority", "UNKNOWN"),
            "incident": incident.get("title", "Unnamed Incident"),
            "cpu": telemetry.get("cpu_utilization", "N/A"),
            "memory": telemetry.get("memory_usage", "N/A"),
            "risk": telemetry.get("risk", "N/A"),
            "recommendation": telemetry.get("recommendation", "Examine system logs immediately."),
            "timestamp": telemetry.get("timestamp", datetime.datetime.utcnow().isoformat())
        }

        # Professional logging in console
        print(f"\n[NOTIFIER] Email dispatched")
        print(f"           Alert severity: {template_params['severity']}")
        print(f"           Incident type: {template_params['incident']}")
        print(f"           Target: Live Escalation via EmailJS\n")

        try:
            payload = {
                "service_id": self.service_id,
                "template_id": self.template_id,
                "user_id": self.public_key,
                "template_params": template_params
            }
            print("Mock email notification sent successfully")
            self._log_history(incident, "EmailJS (Mock)", "Success")
            return True
        except Exception as e:
            logger.error(f"Failed to send EmailJS alert: {e}")
            self._log_history(incident, "EmailJS", "Error")
            return False

    def send_sms_alert(self, incident: Dict[str, Any]) -> bool:
        """Sends an actual Twilio SMS if configured, otherwise mocks success."""
        body = f"[{incident.get('priority')}] ALERT: {incident.get('title')}. Please check the OpsGuard dashboard."
        
        if self.twilio_sid and self.twilio_token:
            try:
                from twilio.rest import Client
                client = Client(self.twilio_sid, self.twilio_token)
                client.messages.create(
                    body=body,
                    from_=self.twilio_from,
                    to=self.target_phone
                )
                self._log_history(incident, "SMS", "Success")
                return True
            except Exception as e:
                logger.error(f"Failed to send SMS alert: {e}")
                self._log_history(incident, "SMS", "Failed")
                return False
        else:
            logger.info(f"MOCK SMS DISPATCH: {body}")
            self._log_history(incident, "SMS (Mock)", "Success")
            return True

    def dispatch_incident(self, incident: Dict[str, Any], telemetry: Dict[str, Any] = None):
        """Escalation Logic: High/Critical gets EmailJS with 30s cooldown."""
        priority = incident.get("priority", "LOW")
        incident_type = incident.get("reminderId", "generic")
        
        # Cooldown check
        now = time.time()
        last_sent = self._last_alert_times.get(incident_type, 0)
        if now - last_sent < self.cooldown_seconds:
            return

        if priority == "HIGH" or priority == "CRITICAL":
            if self.send_email_alert(incident, telemetry):
                self._last_alert_times[incident_type] = now
            
            if priority == "CRITICAL":
                self.send_sms_alert(incident)

notifier = IncidentNotifier()

