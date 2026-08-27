import { useEffect, useState } from "react";
import { api, formatMoney } from "../api";

export function BillingPage() {
  const [usage, setUsage] = useState<any>(null);
  const [plans, setPlans] = useState<any[]>([]);
  const [error, setError] = useState("");

  async function load() {
    const [u, p] = await Promise.all([api.billingUsage(), api.billingPlans()]);
    setUsage(u);
    setPlans(p);
  }

  useEffect(() => {
    load().catch((e) => setError(e.message));
  }, []);

  async function upgrade(code: string) {
    try {
      await api.upgradePlan(code);
      await load();
    } catch (e: any) {
      setError(e.message);
    }
  }

  if (!usage) return <div>Загрузка тарифа…</div>;

  const plan = usage.plan;
  const lim = (v: number | null, used: number) => (v == null ? `${used} / ∞` : `${used} / ${v}`);

  return (
    <div>
      <h2 className="page-title">Тариф и лимиты</h2>
      <p className="page-sub">Текущий план: {plan.name} · {formatMoney(plan.price_monthly)}/мес</p>
      {error && <div className="error">{error}</div>}
      <div className="grid-stats">
        <div className="stat"><div className="label">Мастера</div><div className="value" style={{ fontSize: "1.4rem" }}>{lim(plan.max_masters, usage.masters)}</div></div>
        <div className="stat"><div className="label">Филиалы</div><div className="value" style={{ fontSize: "1.4rem" }}>{lim(plan.max_branches, usage.branches)}</div></div>
        <div className="stat"><div className="label">Клиенты</div><div className="value" style={{ fontSize: "1.4rem" }}>{lim(plan.max_clients, usage.clients)}</div></div>
        <div className="stat"><div className="label">SMS</div><div className="value" style={{ fontSize: "1.4rem" }}>{plan.sms_enabled ? "Да" : "Нет"}</div></div>
      </div>
      <div className="panel">
        <h3 style={{ marginTop: 0 }}>Сменить тариф</h3>
        <div className="actions">
          {plans.map((p) => (
            <button key={p.code} className="btn secondary" disabled={p.code === plan.code} onClick={() => upgrade(p.code)}>
              {p.name} · {formatMoney(p.price_monthly)}
            </button>
          ))}
        </div>
      </div>
    </div>
  );
}
