import React, { useEffect, useState } from "react";
import { Outlet, NavLink, useNavigate, useLocation } from "react-router-dom";
import { useAppStore } from "../../store";
import toast from "react-hot-toast";

const NAV = [
  { to: "/dashboard", icon: "🏠", label: "Dashboard" },
  { to: "/reminders", icon: "🚨", label: "Incidents" },
  { to: "/analytics", icon: "📊", label: "Telemetry" },
  { to: "/wellness",  icon: "🛡️", label: "Stability"  },
  { to: "/profile",   icon: "👤", label: "Profile"   }
];

const TITLES = {
  "/dashboard": { title: "Dashboard",  sub: "System Overview" },
  "/reminders": { title: "Active Incidents",  sub: "Lambda · DynamoDB · EventBridge" },
  "/analytics": { title: "Telemetry",  sub: "CloudWatch · DynamoDB" },
  "/wellness":  { title: "Stability AI",   sub: "ECS AI Microservice · Scikit-learn" },
  "/profile":   { title: "Identity",    sub: "Amazon Cognito · JWT" }
};

export default function Layout() {
  const { profile, logout, reminders, sidebarOpen, setSidebarOpen } = useAppStore();
  const navigate  = useNavigate();
  const location  = useLocation();
  const [clock, setClock] = useState("");
  const pending   = reminders.filter((r) => r.status === "PENDING").length;
  const page      = TITLES[location.pathname] || { title: "AIOps Center", sub: "" };
  const initials  = (profile?.name || "U").split(" ").map((n) => n[0]).join("").slice(0, 2).toUpperCase();

  useEffect(() => {
    const tick = () => setClock(new Date().toLocaleTimeString("en-IN", { hour12: false }));
    tick();
    const id = setInterval(tick, 1000);
    return () => clearInterval(id);
  }, []);

  const handleLogout = async () => {
    try {
      localStorage.removeItem("smartnotify_token");
      localStorage.removeItem("smartnotify_user");
      logout();
      toast.success("Signed out");
      navigate("/login");
    } catch (e) {
      toast.error("Logout failed");
    }
  };

  return (
    <div className="flex h-screen bg-surface-950 overflow-hidden font-body text-surface-200">
      <aside className={`${sidebarOpen ? "w-60" : "w-0 overflow-hidden"} transition-all duration-300 bg-surface-900/80 backdrop-blur-md border-r border-surface-700 flex flex-col flex-shrink-0 z-10`}>
        <div className="flex items-center gap-3 p-5 border-b border-surface-700">
          <div className="w-8 h-8 rounded-lg bg-gradient-to-br from-brand-500 to-blue-400 flex items-center justify-center text-sm font-bold text-white shadow-[0_4px_12px_rgba(59,130,246,0.3)] flex-shrink-0">⚡</div>
          <div className="min-w-0">
            <div className="font-display text-sm font-semibold tracking-tight text-surface-100">OpsGuard AI</div>
            <div className="font-mono text-[10px] text-surface-500">Enterprise AIOps</div>
          </div>
        </div>

        <nav className="flex-1 py-4 px-2 overflow-y-auto">
          <div className="text-[10px] font-mono text-surface-600 uppercase tracking-wider px-3 mb-2">Navigation</div>
          {NAV.map(({ to, icon, label }) => (
            <NavLink key={to} to={to}
              className={({ isActive }) =>
                `flex items-center gap-3 px-3 py-2 rounded-lg text-sm font-medium transition-all mb-1 ${
                  isActive ? "bg-surface-800/80 text-brand-400 shadow-[inset_2px_0_0_0_#60a5fa]"
                           : "text-surface-400 hover:bg-surface-800 hover:text-surface-200"}`}>
              <span>{icon}</span>
              <span>{label}</span>
              {label === "Incidents" && pending > 0 && (
                <span className="ml-auto bg-red-500/20 text-red-400 text-[10px] border border-red-500/30 font-mono px-1.5 py-0.5 rounded-full">{pending}</span>
              )}
            </NavLink>
          ))}


        </nav>

        <div className="p-4 border-t border-surface-700">
          <div className="flex items-center gap-3 px-2 py-2 rounded-lg bg-surface-800 border border-surface-700 mb-3">
            <div className="w-8 h-8 rounded-full bg-gradient-to-br from-brand-500 to-blue-400 flex items-center justify-center text-xs font-semibold text-white flex-shrink-0 shadow-sm">{initials}</div>
            <div className="min-w-0 flex-1">
              <div className="text-xs font-medium text-surface-200 truncate">{profile?.name || "User"}</div>
              <div className="text-[10px] text-surface-500 truncate">{profile?.email || ""}</div>
            </div>
          </div>
          <button onClick={handleLogout} className="w-full text-xs text-surface-500 hover:text-red-400 py-1.5 px-3 rounded-lg hover:bg-red-500/10 transition-colors text-left font-mono">
            Sign out
          </button>
        </div>
      </aside>

      <div className="flex-1 flex flex-col overflow-hidden relative">
        <header className="h-14 bg-surface-950/80 backdrop-blur-md border-b border-surface-700 flex items-center px-6 gap-4 flex-shrink-0 z-10">
          <button onClick={() => setSidebarOpen(!sidebarOpen)} className="text-surface-500 hover:text-surface-200 transition-colors">
            <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2"><path d="M4 6h16M4 12h16M4 18h16"/></svg>
          </button>
          <div className="flex-1 min-w-0 flex items-center gap-2">
            <span className="font-display text-sm font-semibold tracking-tight text-surface-100">{page.title}</span>
            <span className="text-surface-600 text-xs font-mono hidden sm:inline-block">/ {page.sub}</span>
          </div>
          <div className="flex items-center gap-4">
            <div className="flex items-center gap-2 px-2 py-1 rounded-md bg-green-500/10 border border-green-500/20">
              <div className="w-1.5 h-1.5 rounded-full bg-green-400 animate-pulse-slow shadow-[0_0_8px_#4ade80]" />
              <span className="text-[10px] text-green-400 font-mono tracking-wide">LIVE</span>
            </div>
            <div className="text-[11px] text-surface-500 font-mono hidden sm:block">{clock}</div>
            <div className="h-4 w-px bg-surface-600" />
            <div onClick={() => navigate("/profile")}
              className="w-8 h-8 rounded-full bg-gradient-to-br from-brand-500 to-blue-400 flex items-center justify-center text-xs font-semibold text-white cursor-pointer hover:shadow-[0_4px_12px_rgba(59,130,246,0.3)] transition-all">
              {initials}
            </div>
          </div>
        </header>
        <main className="flex-1 overflow-y-auto p-6 md:p-8">
          <Outlet />
        </main>
      </div>
    </div>
  );
}
