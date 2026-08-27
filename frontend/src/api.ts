const API_URL = import.meta.env.VITE_API_URL || "http://localhost:8000";
const API_PREFIX = "/api/v1";

export type User = {
  id: number;
  email: string;
  full_name: string;
  role: string;
  tenant_id?: number;
  tenant_slug?: string;
};

function tenantSlug(): string | null {
  const fromStorage = localStorage.getItem("tenant_slug");
  if (fromStorage) return fromStorage;
  const m = window.location.pathname.match(/^\/t\/([^/]+)/);
  return m ? m[1] : null;
}

function authHeaders(): HeadersInit {
  const token = localStorage.getItem("token");
  const slug = tenantSlug();
  const headers: Record<string, string> = { "Content-Type": "application/json" };
  if (token) headers.Authorization = `Bearer ${token}`;
  if (slug) headers["X-Tenant-Slug"] = slug;
  return headers;
}

async function request<T>(path: string, options: RequestInit = {}): Promise<T> {
  const res = await fetch(`${API_URL}${API_PREFIX}${path}`, {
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
    const detail = err.detail;
    if (typeof detail === "object" && detail?.message) throw new Error(detail.message);
    throw new Error(typeof detail === "string" ? detail : JSON.stringify(detail));
  }
  if (res.status === 204) return undefined as T;
  return res.json();
}

export const api = {
  signup: (body: Record<string, string>) =>
    request<{ tenant_slug: string; access_token: string; refresh_token: string }>("/signup", {
      method: "POST",
      body: JSON.stringify(body),
    }),
  login: async (email: string, password: string, tenant_slug?: string) => {
    const data = await request<{ access_token: string; refresh_token: string; tenant_slug?: string }>(
      "/auth/login-json",
      { method: "POST", body: JSON.stringify({ email, password, tenant_slug }) }
    );
    localStorage.setItem("token", data.access_token);
    if (data.tenant_slug) localStorage.setItem("tenant_slug", data.tenant_slug);
    return data;
  },
  me: () => request<User>("/auth/me"),
  dashboard: () => request<any>("/dashboard"),
  billingUsage: () => request<any>("/billing/usage"),
  billingPlans: () => request<any[]>("/billing/plans"),
  upgradePlan: (plan_code: string) =>
    request("/billing/upgrade", { method: "POST", body: JSON.stringify({ plan_code }) }),
  platformStats: () => request<any>("/platform/stats"),
  platformTenants: () => request<any[]>("/platform/tenants"),
  clients: (q = "", page = 1) =>
    request<{ items: any[]; total: number }>(`/clients?q=${encodeURIComponent(q)}&page=${page}`),
  createClient: (body: any) => request("/clients", { method: "POST", body: JSON.stringify(body) }),
  services: () => request<any[]>("/services"),
  categories: () => request<any[]>("/services/categories"),
  staff: () => request<any[]>("/staff"),
  appointments: (params: Record<string, string>) => {
    const qs = new URLSearchParams(params).toString();
    return request<any[]>(`/appointments?${qs}`);
  },
  createAppointment: (body: any) =>
    request("/appointments", { method: "POST", body: JSON.stringify(body) }),
  updateAppointment: (id: number, body: any) =>
    request(`/appointments/${id}`, { method: "PATCH", body: JSON.stringify(body) }),
  payments: () => request<any[]>("/payments"),
  createPayment: (body: any) => request("/payments", { method: "POST", body: JSON.stringify(body) }),
  products: () => request<any[]>("/inventory/products"),
  stockMove: (body: any) => request("/inventory/movements", { method: "POST", body: JSON.stringify(body) }),
  report: (from: string, to: string) =>
    request<any>(`/reports/summary?period_from=${from}&period_to=${to}`),
  settings: () => request<any>("/settings"),
};

export function formatMoney(amount: number | string) {
  return `${Number(amount || 0).toLocaleString("ru-KZ")} ₸`;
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

export function tenantPath(path = "") {
  const slug = tenantSlug();
  return slug ? `/t/${slug}${path}` : path || "/";
}
