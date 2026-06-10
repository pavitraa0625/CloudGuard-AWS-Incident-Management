import React, { useEffect, useState } from "react";
import { authAPI, notificationsAPI } from "../services/api";
import { useAppStore } from "../store";
import toast from "react-hot-toast";

const AWS_STACK = [
  { l: "Region",            v: "ap-south-1 (Mumbai)",        c: "text-brand-400"  },
  { l: "DynamoDB",          v: "5 tables · PAY_PER_REQUEST", c: "text-green-400"  },
  { l: "Lambda Functions",  v: "4 functions · Active",        c: "text-green-400"  },
  { l: "ECS Fargate",       v: "AI microservice · 2 tasks",   c: "text-green-400"  },
  { l: "ECR Repository",    v: "smartnotify-ai:latest",       c: "text-cyan-400"   },
  { l: "S3 Hosting",        v: "Static + CloudFront CDN",     c: "text-green-400"  },
  { l: "EventBridge",       v: "12 active rules",             c: "text-amber-400"  },
  { l: "CloudWatch",        v: "Metrics + Alarms active",     c: "text-green-400"  },
  { l: "Cognito",           v: "JWT · RS256 · Active",        c: "text-purple-400" }
];

export default function ProfilePage() {
  const { profile, setProfile } = useAppStore();
  const [form, setForm]         = useState({ name: "", phone: "", timezone: "Asia/Kolkata" });
  const [prefs, setPrefs]       = useState({ email: true, sms: true, aiOptimize: true, weeklyReport: false, overloadAlerts: true });
  const [loading, setLoading]   = useState(true);
  const [saving, setSaving]     = useState(false);
  const [testing, setTesting]   = useState(false);

  useEffect(() => { load(); }, []);

  const load = async () => {
    setLoading(true);
    try {
      const { data } = await authAPI.profile();
      const p = data.data;
      setProfile(p);
      setForm({ name: p.name || "", phone: p.phone || "", timezone: p.timezone || "Asia/Kolkata" });
      if (p.notificationPreferences) setPrefs({ ...prefs, ...p.notificationPreferences });
    } catch (_) { toast.error("Failed to load profile"); }
    finally { setLoading(false); }
  };

  const save = async (e) => {
    e.preventDefault();
    setSaving(true);
    try {
      const updatedProfile = {
        ...profile,
        name: form.name,
        phone: form.phone,
        timezone: form.timezone,
        notificationPreferences: prefs
      };
      
      const { data } = await authAPI.updateProfile(updatedProfile);
      const savedProfile = data.data;
      
      // Update local storage session values
      localStorage.setItem("smartnotify_user", JSON.stringify(savedProfile));
      const mockToken = btoa(JSON.stringify(savedProfile));
      localStorage.setItem("smartnotify_token", mockToken);

      // Update this user's details inside the registry of users for future logins
      const users = JSON.parse(localStorage.getItem("smartnotify_users") || "[]");
      const updatedUsers = users.map((u) => u.email.toLowerCase() === savedProfile.email.toLowerCase() ? { ...u, ...savedProfile } : u);
      localStorage.setItem("smartnotify_users", JSON.stringify(updatedUsers));

      setProfile(savedProfile);
      toast.success("Profile updated");
    } catch (_) { 
      toast.error("Failed to update"); 
    } finally { 
      setSaving(false); 
    }
  };

  const testNotif = async (type) => {
    setTesting(true);
    try {
      await notificationsAPI.send({ type, userId: profile?.userId, message: "Test from SmartNotify AI!", subject: "Test Notification" });
      toast.success(`Test ${type.toUpperCase()} sent via ${type === "email" ? "SES" : "SNS"}!`);
    } catch (_) { toast.error("Test notification failed"); }
    finally { setTesting(false); }
  };

  const initials = (profile?.name || "U").split(" ").map((n) => n[0]).join("").slice(0, 2).toUpperCase();

  return (
    <div className="space-y-5 animate-fade-in">
      <div>
        <h1 className="font-display text-xl font-bold text-surface-100">Profile Settings</h1>
        <p className="text-xs text-surface-500 font-mono mt-0.5">Amazon Cognito · JWT · DynamoDB</p>
      </div>

      <div className="grid grid-cols-2 gap-4">
        <div className="space-y-4">
          <div className="glass-card rounded-2xl p-5">
            <div className="flex items-center gap-4 pb-5 mb-5 border-b border-surface-700">
              <div className="w-16 h-16 rounded-2xl bg-gradient-to-br from-brand-500 to-purple-500 flex items-center justify-center text-xl font-bold text-white">{initials}</div>
              <div>
                <div className="font-display text-lg font-bold text-surface-100">{profile?.name || "User"}</div>
                <div className="text-sm text-surface-400">{profile?.email}</div>
                <span className="text-[10px] font-mono bg-brand-500/10 text-brand-400 px-2 py-0.5 rounded-full mt-1 inline-block">{profile?.plan || "FREE"} PLAN</span>
              </div>
            </div>

            <form onSubmit={save} className="space-y-4">
              {[
                { label: "Full Name",            name: "name",     type: "text", placeholder: "John Doe"          },
                { label: "Phone (for SNS SMS)",  name: "phone",    type: "tel",  placeholder: "+91 98765 43210"   }
              ].map(({ label, name, type, placeholder }) => (
                <div key={name}>
                  <label className="block text-xs font-mono text-surface-400 mb-1.5 uppercase tracking-wider">{label}</label>
                  <input type={type} value={form[name]} onChange={(e) => setForm({ ...form, [name]: e.target.value })}
                    placeholder={placeholder}
                    className="w-full bg-surface-900 border border-surface-600 rounded-xl px-4 py-2.5 text-surface-100 placeholder-surface-500 text-sm focus:outline-none focus:border-brand-500 transition-colors" />
                </div>
              ))}

              <div>
                <label className="block text-xs font-mono text-surface-400 mb-1.5 uppercase tracking-wider">Timezone</label>
                <select value={form.timezone} onChange={(e) => setForm({ ...form, timezone: e.target.value })}
                  className="w-full bg-surface-900 border border-surface-600 rounded-xl px-4 py-2.5 text-surface-100 text-sm focus:outline-none focus:border-brand-500 transition-colors">
                  {["Asia/Kolkata","UTC","America/New_York","America/Los_Angeles","Europe/London","Asia/Tokyo","Australia/Sydney"].map((tz) => (
                    <option key={tz} value={tz}>{tz}</option>
                  ))}
                </select>
              </div>

              <div className="bg-surface-900 border border-surface-700 rounded-xl p-3">
                <div className="text-[10px] font-mono text-surface-500 uppercase tracking-wider mb-2">Cognito Details</div>
                <div className="text-[11px] font-mono text-surface-400 space-y-1">
                  <div>User ID: <span className="text-surface-300">{profile?.userId?.slice(0, 20) || "N/A"}...</span></div>
                  <div>Member since: <span className="text-surface-300">{profile?.createdAt ? new Date(profile.createdAt).toLocaleDateString() : "N/A"}</span></div>
                  <div>Auth method: <span className="text-green-400">JWT · RS256 · Cognito</span></div>
                </div>
              </div>

              <button type="submit" disabled={saving}
                className="w-full bg-brand-500 hover:bg-brand-600 disabled:opacity-50 text-white font-display font-semibold py-2.5 rounded-xl text-sm transition-all flex items-center justify-center gap-2">
                {saving ? <><span className="w-3.5 h-3.5 border-2 border-white/30 border-t-white rounded-full animate-spin" />Saving...</> : "Save Changes"}
              </button>
            </form>
          </div>

          <div className="glass-card rounded-2xl p-5">
            <div className="font-display text-sm font-semibold text-surface-100 mb-1">Test Notifications</div>
            <div className="text-xs text-surface-500 font-mono mb-4">SES Email · SNS SMS</div>
            <div className="grid grid-cols-2 gap-3">
              <button onClick={() => testNotif("email")} disabled={testing}
                className="bg-brand-500/10 border border-brand-500/20 hover:bg-brand-500/20 text-brand-400 font-display font-semibold py-2.5 rounded-xl text-sm transition-all flex items-center justify-center gap-2 disabled:opacity-50">
                📧 Test SES Email
              </button>
              <button onClick={() => testNotif("sms")} disabled={testing}
                className="bg-green-500/10 border border-green-500/20 hover:bg-green-500/20 text-green-400 font-display font-semibold py-2.5 rounded-xl text-sm transition-all flex items-center justify-center gap-2 disabled:opacity-50">
                📱 Test SNS SMS
              </button>
            </div>
          </div>
        </div>

        <div className="space-y-4">
          <div className="glass-card rounded-2xl p-5">
            <div className="font-display text-sm font-semibold text-surface-100 mb-1">Notification Preferences</div>
            <div className="text-xs text-surface-500 font-mono mb-4">Controls SES, SNS, and AI behavior</div>
            {[
              { key: "email",         label: "Email Notifications",   sub: "via Amazon SES"           },
              { key: "sms",           label: "SMS Notifications",     sub: "via Amazon SNS"           },
              { key: "aiOptimize",    label: "AI Time Optimization",  sub: "ECS Fargate microservice" },
              { key: "weeklyReport",  label: "Weekly Analytics Report",sub: "Automated email via SES" },
              { key: "overloadAlerts",label: "Overload Detection",    sub: "AI stress monitoring"     }
            ].map(({ key, label, sub }) => (
              <div key={key} className="flex items-center justify-between py-3 border-b border-surface-700/50 last:border-0">
                <div>
                  <div className="text-sm text-surface-200">{label}</div>
                  <div className="text-[11px] text-surface-500 font-mono">{sub}</div>
                </div>
                <button onClick={() => setPrefs({ ...prefs, [key]: !prefs[key] })}
                  className={`relative flex-shrink-0 rounded-full transition-colors`}
                  style={{ width: 40, height: 22, background: prefs[key] ? "#6366f1" : "#334155" }}>
                  <div className="absolute top-0.5 bg-white rounded-full shadow-sm transition-all"
                    style={{ width: 18, height: 18, left: prefs[key] ? 20 : 2, transition: "left 0.2s" }} />
                </button>
              </div>
            ))}
          </div>

          <div className="glass-card rounded-2xl p-5">
            <div className="font-display text-sm font-semibold text-surface-100 mb-1">AWS Infrastructure</div>
            <div className="text-xs text-surface-500 font-mono mb-4">Deployed stack overview</div>
            <div className="space-y-2">
              {AWS_STACK.map(({ l, v, c }) => (
                <div key={l} className="flex justify-between items-center py-1.5 border-b border-surface-700/30 last:border-0">
                  <span className="text-xs text-surface-500 font-mono">{l}</span>
                  <span className={`text-xs font-mono font-medium ${c}`}>{v}</span>
                </div>
              ))}
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}
