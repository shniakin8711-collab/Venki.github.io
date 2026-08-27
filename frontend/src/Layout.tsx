import { NavLink, Outlet } from "react-router-dom";
import { useAuth } from "./auth";

const links = [
  { to: "/", label: "Сегодня" },
  { to: "/schedule", label: "Расписание" },
  { to: "/clients", label: "Клиенты" },
  { to: "/services", label: "Услуги" },
  { to: "/staff", label: "Мастера" },
  { to: "/payments", label: "Касса" },
  { to: "/inventory", label: "Склад" },
  { to: "/reports", label: "Отчёты" },
];

export function Layout() {
  const { user, logout } = useAuth();
  return (
    <div className="app-shell">
      <aside className="sidebar" style={{ display: "flex", flexDirection: "column" }}>
        <h1 className="brand">
          Angel <span>Beauty</span>
        </h1>
        <div className="brand-sub">CRM салона · тенге ₸</div>
        <nav className="nav">
          {links.map((l) => (
            <NavLink key={l.to} to={l.to} end={l.to === "/"} className={({ isActive }) => (isActive ? "active" : "")}>
              {l.label}
            </NavLink>
          ))}
        </nav>
        <div className="user-box">
          <div>
            <strong>{user?.full_name}</strong>
          </div>
          <div style={{ color: "var(--muted)" }}>{user?.role}</div>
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
