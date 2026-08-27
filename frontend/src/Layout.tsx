import { NavLink, Outlet, useParams } from "react-router-dom";
import { useAuth } from "./auth";

const tenantLinks = [
  { to: "", label: "Сегодня", end: true },
  { to: "schedule", label: "Расписание" },
  { to: "clients", label: "Клиенты" },
  { to: "services", label: "Услуги" },
  { to: "staff", label: "Мастера" },
  { to: "payments", label: "Касса" },
  { to: "inventory", label: "Склад" },
  { to: "reports", label: "Отчёты" },
  { to: "billing", label: "Тариф" },
];

export function Layout({ platform = false }: { platform?: boolean }) {
  const { user, logout } = useAuth();
  const { slug } = useParams();

  if (slug) localStorage.setItem("tenant_slug", slug);

  const base = platform ? "/platform" : `/t/${slug || localStorage.getItem("tenant_slug") || ""}`;

  return (
    <div className="app-shell">
      <aside className="sidebar" style={{ display: "flex", flexDirection: "column" }}>
        <h1 className="brand">
          Angel <span>Beauty</span>
        </h1>
        <div className="brand-sub">{platform ? "Platform SaaS" : `Салон · ${slug} · ₸`}</div>
        <nav className="nav">
          {platform ? (
            <NavLink to="/platform" end className={({ isActive }) => (isActive ? "active" : "")}>
              Tenants & MRR
            </NavLink>
          ) : (
            tenantLinks.map((l) => (
              <NavLink key={l.to} to={`${base}/${l.to}`.replace(/\/$/, "")} end={l.end} className={({ isActive }) => (isActive ? "active" : "")}>
                {l.label}
              </NavLink>
            ))
          )}
        </nav>
        <div className="user-box">
          <strong>{user?.full_name}</strong>
          <div style={{ color: "var(--muted)" }}>{user?.role}</div>
          {user?.role === "platform_super_admin" && !platform && (
            <NavLink to="/platform" className="btn secondary" style={{ display: "block", textAlign: "center", marginTop: 8 }}>
              Platform
            </NavLink>
          )}
          <button className="btn secondary" onClick={logout}>
            Выйти
          </button>
        </div>
      </aside>
      <main className="main">
        <Outlet />
      </main>
    </div>
  );
}
