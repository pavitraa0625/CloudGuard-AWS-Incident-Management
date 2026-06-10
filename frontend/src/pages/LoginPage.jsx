import React, { useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import { useAppStore } from "../store";
import toast from "react-hot-toast";

export default function LoginPage() {
  const navigate = useNavigate();
  const { setUser, setProfile } = useAppStore();
  const [form, setForm]       = useState({ email: "", password: "" });
  const [loading, setLoading] = useState(false);
  const [showPw, setShowPw]   = useState(false);

  const handle = (e) => setForm({ ...form, [e.target.name]: e.target.value });

  const submit = async (e) => {
    e.preventDefault();
    if (!form.email || !form.password) return toast.error("All fields required");
    
    setLoading(true);
    // Add a short network delay for premium realistic UI loading spinner feel
    await new Promise((resolve) => setTimeout(resolve, 600));

    try {
      let loggedInUser = null;

      if (form.email.toLowerCase() === "demo@smartnotify.ai" && form.password === "Demo@1234!") {
        loggedInUser = {
          userId: "demo-id",
          name: "Demo User",
          email: "demo@smartnotify.ai",
          phone: "+91 98765 43210",
          timezone: "Asia/Kolkata",
          notificationPreferences: { email: true, sms: true, aiOptimize: true, weeklyReport: false, overloadAlerts: true },
          createdAt: new Date().toISOString()
        };
      } else {
        const users = JSON.parse(localStorage.getItem("smartnotify_users") || "[]");
        const found = users.find((u) => u.email.toLowerCase() === form.email.toLowerCase() && u.password === form.password);
        if (found) {
          loggedInUser = found;
        }
      }

      if (loggedInUser) {
        const mockToken = btoa(JSON.stringify(loggedInUser));
        localStorage.setItem("smartnotify_token", mockToken);
        localStorage.setItem("smartnotify_user", JSON.stringify(loggedInUser));
        
        setUser(loggedInUser);
        setProfile(loggedInUser);
        toast.success("Welcome back!");
        navigate("/dashboard");
      } else {
        toast.error("Invalid email or password");
      }
    } catch (err) {
      toast.error(err.message || "Login failed");
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="min-h-screen bg-surface-950 flex items-center justify-center p-4">
      <div className="w-full max-w-md animate-fade-in">
        <div className="glass-card rounded-2xl p-8 shadow-2xl">
          <div className="flex items-center gap-3 mb-8">
            <div className="w-10 h-10 rounded-xl bg-gradient-to-br from-brand-500 to-purple-500 flex items-center justify-center text-xl font-bold text-white">⚡</div>
            <div>
              <div className="font-display text-lg font-bold text-surface-100">SmartNotify AI</div>
              <div className="text-xs text-surface-400 font-mono">Cloud-Native · AWS Powered</div>
            </div>
          </div>

          <h1 className="font-display text-2xl font-bold text-surface-100 mb-1">Welcome back</h1>
          <p className="text-surface-400 text-sm mb-8">Sign in with your Cognito account</p>

          <form onSubmit={submit} className="space-y-4">
            <div>
              <label className="block text-xs font-mono text-surface-400 mb-2 uppercase tracking-wider">Email</label>
              <input type="email" name="email" value={form.email} onChange={handle} placeholder="you@example.com" autoComplete="email"
                className="w-full bg-surface-900 border border-surface-600 rounded-xl px-4 py-3 text-surface-100 placeholder-surface-500 text-sm focus:outline-none focus:border-brand-500 transition-colors" />
            </div>
            <div>
              <label className="block text-xs font-mono text-surface-400 mb-2 uppercase tracking-wider">Password</label>
              <div className="relative">
                <input type={showPw ? "text" : "password"} name="password" value={form.password} onChange={handle} placeholder="••••••••" autoComplete="current-password"
                  className="w-full bg-surface-900 border border-surface-600 rounded-xl px-4 py-3 pr-16 text-surface-100 placeholder-surface-500 text-sm focus:outline-none focus:border-brand-500 transition-colors" />
                <button type="button" onClick={() => setShowPw(!showPw)}
                  className="absolute right-4 top-1/2 -translate-y-1/2 text-xs text-surface-500 hover:text-surface-300">{showPw ? "Hide" : "Show"}</button>
              </div>
            </div>
            <button type="submit" disabled={loading}
              className="w-full bg-brand-500 hover:bg-brand-600 disabled:opacity-50 text-white font-display font-semibold py-3 rounded-xl transition-all flex items-center justify-center gap-2 mt-2">
              {loading ? <><span className="w-4 h-4 border-2 border-white/30 border-t-white rounded-full animate-spin" />Authenticating...</> : "Sign In"}
            </button>
          </form>

          <div className="flex items-center gap-3 my-6">
            <div className="flex-1 h-px bg-surface-700" />
            <span className="text-xs text-surface-500 font-mono">demo</span>
            <div className="flex-1 h-px bg-surface-700" />
          </div>

          <div className="bg-surface-900 border border-surface-700 rounded-xl p-4 mb-6">
            <div className="text-xs font-mono text-surface-500 mb-2 uppercase">Demo Credentials</div>
            <div className="flex justify-between text-sm">
              <span className="text-surface-500">Email:</span>
              <button onClick={() => setForm({ ...form, email: "demo@smartnotify.ai" })} className="text-brand-400 font-mono text-xs hover:text-brand-300">demo@smartnotify.ai</button>
            </div>
            <div className="flex justify-between text-sm mt-1">
              <span className="text-surface-500">Password:</span>
              <button onClick={() => setForm({ ...form, password: "Demo@1234!" })} className="text-brand-400 font-mono text-xs hover:text-brand-300">Demo@1234!</button>
            </div>
          </div>

          <p className="text-center text-surface-500 text-sm">
            No account? <Link to="/signup" className="text-brand-400 hover:text-brand-300 font-medium">Sign up free</Link>
          </p>
        </div>
      </div>
    </div>
  );
}
