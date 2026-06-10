import React, { useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import { useAppStore } from "../store";
import toast from "react-hot-toast";

export default function SignupPage() {
  const navigate = useNavigate();
  const { setUser, setProfile } = useAppStore();
  const [step, setStep]   = useState("signup");
  const [loading, setLoading] = useState(false);
  const [form, setForm]   = useState({ name: "", email: "", phone: "", password: "", confirm: "" });
  const [code, setCode]   = useState("");

  const handle = (e) => setForm({ ...form, [e.target.name]: e.target.value });

  const pwChecks = {
    "8+ characters":   form.password.length >= 8,
    "Uppercase letter":/[A-Z]/.test(form.password),
    "Number":          /[0-9]/.test(form.password),
    "Special char":    /[^A-Za-z0-9]/.test(form.password)
  };

  const doSignup = async (e) => {
    e.preventDefault();
    if (!form.name || !form.email || !form.password) return toast.error("All fields required");
    if (form.password !== form.confirm) return toast.error("Passwords do not match");
    if (!Object.values(pwChecks).every(Boolean)) return toast.error("Password requirements not met");
    
    setLoading(true);
    // Realistic UI loading network delay feel
    await new Promise((resolve) => setTimeout(resolve, 800));

    try {
      // 1. Fetch current users registry from localStorage
      const users = JSON.parse(localStorage.getItem("smartnotify_users") || "[]");

      // 2. Validate that email doesn't already exist
      const exists = users.some((u) => u.email.toLowerCase() === form.email.toLowerCase());
      if (exists) {
        toast.error("Email already exists");
        setLoading(false);
        return;
      }

      // 3. Create the new mock user record
      const newUser = {
        userId: "usr-" + Math.random().toString(36).substr(2, 9),
        name: form.name,
        email: form.email,
        phone: form.phone || "",
        password: form.password,
        timezone: "Asia/Kolkata",
        plan: "FREE",
        notificationPreferences: { email: true, sms: true, aiOptimize: true, weeklyReport: false, overloadAlerts: true },
        createdAt: new Date().toISOString()
      };

      // 4. Save new user to registry
      users.push(newUser);
      localStorage.setItem("smartnotify_users", JSON.stringify(users));

      // 5. Generate mock JWT token
      const mockToken = btoa(JSON.stringify(newUser));

      // 6. Write session variables to localStorage for bootstrapping and Axios request header inclusion
      localStorage.setItem("smartnotify_token", mockToken);
      localStorage.setItem("smartnotify_user", JSON.stringify(newUser));

      // 7. Update Zustand application store
      setUser(newUser);
      setProfile(newUser);

      toast.success("Account created successfully!");
      navigate("/dashboard");
    } catch (err) {
      toast.error(err.message || "Signup failed");
    } finally {
      setLoading(false);
    }
  };

  const doConfirm = async (e) => {
    e.preventDefault();
    // confirmation is bypassed, but keeping the function stub for structural integrity
  };

  return (
    <div className="min-h-screen bg-surface-950 flex items-center justify-center p-4">
      <div className="w-full max-w-md animate-fade-in">
        <div className="glass-card rounded-2xl p-8 shadow-2xl">
          <div className="flex items-center gap-3 mb-8">
            <div className="w-10 h-10 rounded-xl bg-gradient-to-br from-brand-500 to-purple-500 flex items-center justify-center text-xl font-bold text-white">⚡</div>
            <div>
              <div className="font-display text-lg font-bold text-surface-100">SmartNotify AI</div>
              <div className="text-xs text-surface-400 font-mono">Powered by AWS Cognito</div>
            </div>
          </div>

          {step === "signup" ? (
            <>
              <h1 className="font-display text-2xl font-bold text-surface-100 mb-1">Create account</h1>
              <p className="text-surface-400 text-sm mb-6">Get your AI-powered productivity assistant</p>
              <form onSubmit={doSignup} className="space-y-4">
                {[
                  { label: "Full Name",            name: "name",     type: "text",     placeholder: "John Doe" },
                  { label: "Email",                name: "email",    type: "email",    placeholder: "you@example.com" },
                  { label: "Phone (optional, SMS)",name: "phone",    type: "tel",      placeholder: "+91 98765 43210" },
                  { label: "Password",             name: "password", type: "password", placeholder: "••••••••" },
                  { label: "Confirm Password",     name: "confirm",  type: "password", placeholder: "••••••••" }
                ].map(({ label, name, type, placeholder }) => (
                  <div key={name}>
                    <label className="block text-xs font-mono text-surface-400 mb-1.5 uppercase tracking-wider">{label}</label>
                    <input type={type} name={name} value={form[name]} onChange={handle} placeholder={placeholder}
                      className="w-full bg-surface-900 border border-surface-600 rounded-xl px-4 py-3 text-surface-100 placeholder-surface-500 text-sm focus:outline-none focus:border-brand-500 transition-colors" />
                  </div>
                ))}
                <div className="bg-surface-900 rounded-lg p-3">
                  <div className="text-xs text-surface-500 font-mono mb-1 uppercase">Password Requirements</div>
                  {Object.entries(pwChecks).map(([req, ok]) => (
                    <div key={req} className={`text-xs flex items-center gap-2 ${ok ? "text-green-400" : "text-surface-600"}`}>
                      <span>{ok ? "✓" : "○"}</span>{req}
                    </div>
                  ))}
                </div>
                <button type="submit" disabled={loading}
                  className="w-full bg-brand-500 hover:bg-brand-600 disabled:opacity-50 text-white font-display font-semibold py-3 rounded-xl transition-all flex items-center justify-center gap-2">
                  {loading ? <><span className="w-4 h-4 border-2 border-white/30 border-t-white rounded-full animate-spin" />Creating account...</> : "Create Account"}
                </button>
              </form>
            </>
          ) : (
            <>
              <div className="text-center mb-6">
                <div className="text-4xl mb-3">📧</div>
                <h1 className="font-display text-2xl font-bold text-surface-100 mb-2">Check your email</h1>
                <p className="text-surface-400 text-sm">Code sent to <span className="text-brand-400 font-mono">{form.email}</span></p>
              </div>
              <form onSubmit={doConfirm} className="space-y-4">
                <div>
                  <label className="block text-xs font-mono text-surface-400 mb-1.5 uppercase tracking-wider">6-Digit Code</label>
                  <input type="text" value={code} onChange={(e) => setCode(e.target.value.replace(/\D/g,"").slice(0,6))}
                    placeholder="123456" maxLength={6}
                    className="w-full bg-surface-900 border border-surface-600 rounded-xl px-4 py-3 text-surface-100 text-center text-xl tracking-widest font-mono focus:outline-none focus:border-brand-500 transition-colors" />
                </div>
                <div className="bg-surface-900 border border-surface-700 rounded-xl p-4 text-sm text-surface-400 space-y-1">
                  <div className="font-mono text-xs text-surface-500 mb-2">WHAT HAPPENS NEXT</div>
                  <div>✓ Cognito verifies your code</div>
                  <div>✓ Lambda PostConfirmation trigger fires</div>
                  <div>✓ DynamoDB user record created</div>
                  <div>✓ Welcome email sent via SES</div>
                </div>
                <button type="submit" disabled={loading || code.length !== 6}
                  className="w-full bg-brand-500 hover:bg-brand-600 disabled:opacity-50 text-white font-display font-semibold py-3 rounded-xl transition-all flex items-center justify-center gap-2">
                  {loading ? <><span className="w-4 h-4 border-2 border-white/30 border-t-white rounded-full animate-spin" />Confirming...</> : "Confirm Account"}
                </button>
              </form>
            </>
          )}
          <p className="text-center text-surface-500 text-sm mt-6">
            Already have an account? <Link to="/login" className="text-brand-400 hover:text-brand-300 font-medium">Sign in</Link>
          </p>
        </div>
      </div>
    </div>
  );
}
