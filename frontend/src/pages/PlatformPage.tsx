import { useEffect, useState } from "react";
import { api, formatMoney } from "../api";

export function PlatformPage() {
  const [stats, setStats] = useState<any>(null);
  const [tenants, setTenants] = useState<any[]>([]);

  useEffect(() => {
    Promise.all([api.platformStats(), api.platformTenants()]).then(([s, t]) => {
      setStats(s);
      setTenants(t);
    });
  }, []);

  if (!stats) return <div>Загрузка platform…</div>;

  return (
    <div>
      <h2 className="page-title">Platform Admin</h2>
      <p className="page-sub">Управление SaaS-платформой Angel Beauty</p>
      <div className="grid-stats">
        <div className="stat"><div className="label">Tenants</div><div className="value">{stats.tenants_total}</div></div>
        <div className="stat"><div className="label">Активных</div><div className="value">{stats.tenants_active}</div></div>
        <div className="stat"><div className="label">MRR</div><div className="value">{formatMoney(stats.mrr)}</div></div>
      </div>
      <div className="panel">
        <table className="table">
          <thead>
            <tr><th>Салон</th><th>Slug</th><th>План</th><th>MRR</th><th>Users</th><th>Статус</th></tr>
          </thead>
          <tbody>
            {tenants.map((t) => (
              <tr key={t.id}>
                <td>{t.name}</td>
                <td>{t.slug}</td>
                <td>{t.plan_name || "—"}</td>
                <td>{formatMoney(t.mrr)}</td>
                <td>{t.users_count}</td>
                <td>{t.is_suspended ? "Suspended" : "Active"}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
}
