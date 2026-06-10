import React, { useEffect } from "react";
import { BrowserRouter, Routes, Route, Navigate } from "react-router-dom";
import { Toaster } from "react-hot-toast";
import { configureAmplify } from "./services/api";
import { useAppStore } from "./store";

import LoginPage      from "./pages/LoginPage";
import SignupPage     from "./pages/SignupPage";
import DashboardPage  from "./pages/DashboardPage";
import RemindersPage  from "./pages/RemindersPage";
import AnalyticsPage  from "./pages/AnalyticsPage";
import WellnessPage   from "./pages/WellnessPage";
import ProfilePage    from "./pages/ProfilePage";
import Layout         from "./components/dashboard/Layout";

configureAmplify();

function Private({ children }) {
  const ok = useAppStore((s) => s.isAuthenticated);
  return ok ? children : <Navigate to="/login" replace />;
}
function Public({ children }) {
  const ok = useAppStore((s) => s.isAuthenticated);
  return ok ? <Navigate to="/dashboard" replace /> : children;
}

export default function App() {
  const { setUser, setProfile, logout } = useAppStore();
  useEffect(() => {
    const token = localStorage.getItem("smartnotify_token");
    const storedUser = localStorage.getItem("smartnotify_user");
    if (token && storedUser) {
      try {
        const u = JSON.parse(storedUser);
        setUser(u);
        setProfile(u);
      } catch (_) {
        logout();
      }
    } else {
      logout();
    }
  }, []);

  return (
    <BrowserRouter>
      <Toaster
        position="top-right"
        toastOptions={{
          style: { background: "#1e293b", color: "#f1f5f9", border: "1px solid #334155", borderRadius: "12px", fontSize: "14px" },
          success: { iconTheme: { primary: "#22c55e", secondary: "#0f172a" } },
          error:   { iconTheme: { primary: "#ef4444", secondary: "#0f172a" } }
        }}
      />
      <Routes>
        <Route path="/login"  element={<Public><LoginPage /></Public>} />
        <Route path="/signup" element={<Public><SignupPage /></Public>} />
        <Route path="/" element={<Private><Layout /></Private>}>
          <Route index element={<Navigate to="/dashboard" replace />} />
          <Route path="dashboard"  element={<DashboardPage />} />
          <Route path="reminders"  element={<RemindersPage />} />
          <Route path="analytics"  element={<AnalyticsPage />} />
          <Route path="wellness"   element={<WellnessPage />} />
          <Route path="profile"    element={<ProfilePage />} />
        </Route>
        <Route path="*" element={<Navigate to="/dashboard" replace />} />
      </Routes>
    </BrowserRouter>
  );
}
