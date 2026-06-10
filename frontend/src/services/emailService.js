import emailjs from "@emailjs/browser";
import toast from "react-hot-toast";

// 5-minute cooldown configuration (5 minutes = 300,000 milliseconds)
const COOLDOWN_MS = 5 * 60 * 1000;

// Registry tracking the last sent timestamp for each distinct alert type/reason.
// This prevents duplicate spam emails for the same alert trigger.
const lastSentTimestamps = {};

/**
 * Sends an automated EmailJS alert when a telemetry anomaly is detected.
 * Includes a robust cooldown mechanism to prevent spamming duplicate alerts.
 * 
 * @param {Object} alertData - The alert parameters
 * @param {number} alertData.cpu_usage - CPU utilization percentage
 * @param {number} alertData.memory_usage - Memory usage percentage
 * @param {number} alertData.tab_count - Browser tab count proxy
 * @param {number} alertData.outage_risk - Calculated system outage risk percentage
 * @param {string} alertData.alert_reason - The specific reason/condition that triggered the alert
 */
export const sendAlertEmail = async (alertData) => {
  const now = Date.now();
  const reasonKey = alertData.alert_reason;

  // COOLDOWN MECHANISM LOGIC:
  // We check if this particular alert reason was triggered recently.
  // If it was triggered less than 5 minutes ago, we block the email to prevent operator spam.
  if (lastSentTimestamps[reasonKey] && (now - lastSentTimestamps[reasonKey] < COOLDOWN_MS)) {
    const elapsedSeconds = Math.round((now - lastSentTimestamps[reasonKey]) / 1000);
    const remainingSeconds = 300 - elapsedSeconds;
    console.log(
      `[EmailJS Cooldown Active] Alert "${reasonKey}" blocked to prevent spam. ` +
      `Elapsed: ${elapsedSeconds}s / 300s. Next allowed in: ${remainingSeconds}s.`
    );
    return;
  }

  // Update the cooldown timestamp immediately to prevent race conditions during concurrent polling
  lastSentTimestamps[reasonKey] = now;

  // Retrieve the dynamic recipient email from localStorage with a fallback
  let userEmail = "vivektejbb@gmail.com";
  try {
    const user = JSON.parse(localStorage.getItem("smartnotify_user"));
    if (user && user.email) {
      userEmail = user.email;
    }
  } catch (e) {
    console.error("[EmailJS] Failed to parse smartnotify_user from localStorage", e);
  }

  // Dynamic variables for EmailJS template payload.
  // Maps precisely to the variables expected: to_email, cpu_usage, memory_usage, tab_count, outage_risk, alert_reason, time
  const templateParams = {
    to_email: userEmail,
    cpu_usage: `${alertData.cpu_usage}%`,
    memory_usage: `${alertData.memory_usage}%`,
    tab_count: alertData.tab_count,
    outage_risk: `${alertData.outage_risk}%`,
    alert_reason: alertData.alert_reason,
    time: new Date().toLocaleString("en-IN", { hour12: false }) // Current timestamp format
  };

  console.log(
    `[EmailJS Dispatching Alert to ${userEmail}] Reason: "${alertData.alert_reason}" | ` +
    `CPU: ${templateParams.cpu_usage} | MEM: ${templateParams.memory_usage} | TABS: ${templateParams.tab_count} | RISK: ${templateParams.outage_risk}`
  );

  try {
    const response = await emailjs.send(
      "service_lmtd9b9",
      "template_q6klk15",
      templateParams,
      "MEYqdHxPBJ2fNhd_L"
    );
    console.log("[EmailJS Success Response]", response.status, response.text);
    
    // Toast notification for successful delivery (Requirement 6)
    toast.success(`Alert Email Sent: ${alertData.alert_reason}`);
  } catch (err) {
    console.error("[EmailJS Error Response]", err);
    
    // Toast notification for delivery failure (Requirement 6)
    toast.error(`Failed to send alert email: ${err.text || err.message || err}`);
    
    // Clear cooldown on failure so the system can attempt to retry on the next evaluation tick
    delete lastSentTimestamps[reasonKey];
  }
};
