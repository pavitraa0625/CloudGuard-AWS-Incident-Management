import { create } from "zustand";
import { persist } from "zustand/middleware";

export const useAppStore = create(
  persist(
    (set) => ({
      user: null,
      profile: null,
      isAuthenticated: false,
      setUser:    (user)    => set({ user, isAuthenticated: !!user }),
      setProfile: (profile) => set({ profile }),
      logout:     ()        => set({ user: null, profile: null, isAuthenticated: false }),

      reminders: [],
      setReminders:   (reminders) => set({ reminders }),
      addReminder:    (r) => set((s) => ({ reminders: [r, ...s.reminders] })),
      updateReminder: (id, updates) =>
        set((s) => ({ reminders: s.reminders.map((r) => r.reminderId === id ? { ...r, ...updates } : r) })),
      removeReminder: (id) =>
        set((s) => ({ reminders: s.reminders.filter((r) => r.reminderId !== id) })),

      wellness: null,
      wellnessHistory: [],
      setWellness:        (wellness)        => set({ wellness }),
      setWellnessHistory: (wellnessHistory) => set({ wellnessHistory }),

      analyticsSummary:  null,
      productivityTrend: [],
      categoryBreakdown: [],
      setAnalyticsSummary:  (analyticsSummary)  => set({ analyticsSummary }),
      setProductivityTrend: (productivityTrend) => set({ productivityTrend }),
      setCategoryBreakdown: (categoryBreakdown) => set({ categoryBreakdown }),

      sidebarOpen: true,
      setSidebarOpen: (open) => set({ sidebarOpen: open }),
    }),
    {
      name: "smartnotify-store",
      partialize: (s) => ({ user: s.user, profile: s.profile, isAuthenticated: s.isAuthenticated, sidebarOpen: s.sidebarOpen })
    }
  )
);
