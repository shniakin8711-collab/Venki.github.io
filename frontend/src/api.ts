const API_URL = import.meta.env.VITE_API_URL || "http://localhost:8000";

export type User = {
  id: number;
  email: string;
  full_name: string;
  role: string;
  phone?: string;
};

function authHeaders(): HeadersInit {
  const token = localStorage.getItem("token");
  return token
    ? { Authorization: `Bearer ${token}`, "Content-Type": "application/json" }
    : { "Content-Type": "application/json" };
}

async function request<T>(path: string, options: RequestInit = {}): Promise<T> {
  const res = await fetch(`${API_URL}${path}`, {
    ...options,
    headers: { ...authHeaders(), ...(options.headers || {}) },
  });
  if (res.status === 401) {
    localStorage.removeItem("token");
    if (!window.location.pathname.includes("/login")) {
      window.location.href = "/login";
    }
    throw new Error("Не авторизован");
  }
  if (!res.ok) {
    const err = await res.json().catch(() => ({ detail: res.statusText }));
    throw new Error(typeof err.detail === "string" ? err.detail : JSON.stringify(err.detail));
  }
  if (res.status === 204) return undefined as T;
  return res.json();
}

export const api = {
  login: async (email: string, password: string) => {
    const data = await request<{ access_token: string }>("/api/auth/login-json", {
      method: "POST",
      body: JSON.stringify({ email, password }),
    });
    localStorage.setItem("token", data.access_token);
    return data;
  },
  me: () => request<User>("/api/auth/me"),
  dashboard: () => request<any>("/api/dashboard"),
  clients: (q = "", page = 1) =>
    request<{ items: any[]; total: number }>(`/api/clients?q=${encodeURIComponent(q)}&page=${page}`),
  createClient: (body: any) => request("/api/clients", { method: "POST", body: JSON.stringify(body) }),
  services: () => request<any[]>("/api/services"),
  categories: () => request<any[]>("/api/services/categories"),
  staff: () => request<any[]>("/api/staff"),
  appointments: (params: Record<string, string>) => {
    const qs = new URLSearchParams(params).toString();
    return request<any[]>(`/api/appointments?${qs}`);
  },
  createAppointment: (body: any) =>
    request("/api/appointments", { method: "POST", body: JSON.stringify(body) }),
  updateAppointment: (id: number, body: any) =>
    request(`/api/appointments/${id}`, { method: "PATCH", body: JSON.stringify(body) }),
  payments: () => request<any[]>("/api/payments"),
  createPayment: (body: any) => request("/api/payments", { method: "POST", body: JSON.stringify(body) }),
  products: () => request<any[]>("/api/inventory/products"),
  stockMove: (body: any) => request("/api/inventory/movements", { method: "POST", body: JSON.stringify(body) }),
  report: (from: string, to: string) =>
    request<any>(`/api/reports/summary?period_from=${from}&period_to=${to}`),
  settings: () => request<any>("/api/settings"),
};

export function formatMoney(amount: number | string) {
  const n = Number(amount || 0);
  return `${n.toLocaleString("ru-KZ")} ₸`;
}

export const STATUS_LABELS: Record<string, string> = {
  new: "Новая",
  confirmed: "Подтверждена",
  arrived: "Пришёл",
  in_progress: "В работе",
  completed: "Завершена",
  cancelled: "Отменена",
  no_show: "No-show",
};
