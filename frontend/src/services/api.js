import axios from "axios";

export const configureAmplify = () => {
  // No-op for local mock authentication
};

const API = axios.create({
  baseURL: process.env.REACT_APP_API_URL || "http://localhost:8000/api"
});

API.interceptors.request.use(async (config) => {
  try {
    const token = localStorage.getItem("smartnotify_token");
    if (token) config.headers.Authorization = `Bearer ${token}`;
  } catch (_) {}
  return config;
});

API.interceptors.response.use(
  (res) => res,
  (err) => {
    if (err.response?.status === 401) window.location.href = "/login";
    return Promise.reject(err);
  }
);

export const remindersAPI = {
  list:     (params) => API.get("/reminders", { params }),
  get:      (id)     => API.get(`/reminders/${id}`),
  create:   (data)   => API.post("/reminders", data),
  update:   (id, d)  => API.put(`/reminders/${id}`, d),
  delete:   (id)     => API.delete(`/reminders/${id}`),
  complete: (id)     => API.post(`/reminders/${id}/complete`)
};

export const wellnessAPI = {
  today:    ()       => API.get("/wellness/today"),
  history:  (days)   => API.get("/wellness/history", { params: { days } }),
  analyze:  ()       => API.post("/analyze-wellness", {
    userId: "demo",
    date: new Date().toISOString().split('T')[0],
    reminderStats: { total: 10, completed: 7, missed: 1, pending: 2, completionRate: 70 },
    categoryDistribution: { WORK: 4, HEALTH: 2, PERSONAL: 2, FINANCE: 1, OTHER: 1 },
    recentReminders: []
  }).then(r => ({ data: { data: r.data } })),
  insights: ()       => API.post("/insights", {
    userId: "demo",
    history: [
      { date: "2024-05-08", productivityScore: 75, stressLevel: 40 },
      { date: "2024-05-09", productivityScore: 80, stressLevel: 35 }
    ]
  }).then(r => ({ data: { data: r.data } }))
};

export const analyticsAPI = {
  summary:     ()      => API.get("/analytics/summary"),
  productivity:(days)  => API.get("/analytics/productivity", { params: { days } }),
  categories:  ()      => API.get("/analytics/categories"),
  completion:  (weeks) => API.get("/analytics/completion", { params: { weeks } }),
  heatmap:     ()      => API.get("/analytics/heatmap")
};

export const authAPI = {
  profile:       ()     => API.get("/auth/profile"),
  updateProfile: (data) => API.put("/auth/profile", data)
};

export const notificationsAPI = {
  send: (data) => API.post("/notifications", data),
  history: () => API.get("/notifications/history")
};

export const simulationAPI = {
  critical: () => API.post("/simulate/critical"),
  warning: () => API.post("/simulate/warning"),
  recovery: () => API.post("/simulate/recovery")
};

export default API;
