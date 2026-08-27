import { useEffect, useState } from "react";
import { api, formatMoney } from "../api";

export function ReportsPage() {
  const [from, setFrom] = useState(() => {
    const d = new Date();
    d.setDate(d.getDate() - 30);
    return d.toISOString().slice(0, 10);
  });
  const [to, setTo] = useState(() => new Date().toISOString().slice(0, 10));
  const [data, setData] = useState<any>(null);
  const [error, setError] = useState("");

  async function load() {
    setData(await api.report(from, to));
  }

  useEffect(() => {
    load().catch((e) => setError(e.message));
  }, []);

  return (
    <div>
      <h2 className="page-title">Отчёты</h2>
      <p className="page-sub">Выручка, загрузка, средний чек в тенге</p>
      <div className="actions">
        <input type="date" value={from} onChange={(e) => setFrom(e.target.value)} />
        <input type="date" value={to} onChange={(e) => setTo(e.target.value)} />
        <button className="btn rose" onClick={() => load().catch((e) => setError(e.message))}>
          Обновить
        </button>
        <a
          className="btn secondary"
          href={`${import.meta.env.VITE_API_URL || "http://localhost:8000"}/api/reports/export.xlsx?period_from=${from}&period_to=${to}`}
          onClick={(e) => {
            e.preventDefault();
            const token = localStorage.getItem("token");
            fetch(
              `${import.meta.env.VITE_API_URL || "http://localhost:8000"}/api/reports/export.xlsx?period_from=${from}&period_to=${to}`,
              { headers: { Authorization: `Bearer ${token}` } }
            )
              .then((r) => r.blob())
              .then((blob) => {
                const url = URL.createObjectURL(blob);
                const a = document.createElement("a");
                a.href = url;
                a.download = "angel_beauty_report.xlsx";
                a.click();
              })
              .catch((err) => setError(err.message));
          }}
        >
          Excel
        </a>
      </div>
      {error && <div className="error">{error}</div>}
      {data && (
        <>
          <div className="grid-stats">
            <div className="stat">
              <div className="label">Выручка</div>
              <div className="value">{formatMoney(data.revenue)}</div>
            </div>
            <div className="stat">
              <div className="label">Средний чек</div>
              <div className="value">{formatMoney(data.avg_check)}</div>
            </div>
            <div className="stat">
              <div className="label">Завершено / отмены</div>
              <div className="value" style={{ fontSize: "1.6rem" }}>
                {data.completed} / {data.cancelled}
              </div>
            </div>
            <div className="stat">
              <div className="label">No-show / повторные</div>
              <div className="value" style={{ fontSize: "1.6rem" }}>
                {data.no_show} / {data.repeat_clients}
              </div>
            </div>
          </div>
          <div className="panel">
            <h3 style={{ fontFamily: "var(--font-display)" }}>По мастерам</h3>
            <table className="table">
              <thead>
                <tr>
                  <th>Мастер</th>
                  <th>Сумма</th>
                  <th>Визиты</th>
                </tr>
              </thead>
              <tbody>
                {data.by_master.map((r: any) => (
                  <tr key={r.name}>
                    <td>{r.name}</td>
                    <td>{formatMoney(r.amount)}</td>
                    <td>{r.count}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
          <div className="panel">
            <h3 style={{ fontFamily: "var(--font-display)" }}>По услугам</h3>
            <table className="table">
              <thead>
                <tr>
                  <th>Услуга</th>
                  <th>Сумма</th>
                  <th>Кол-во</th>
                </tr>
              </thead>
              <tbody>
                {data.by_service.map((r: any) => (
                  <tr key={r.name}>
                    <td>{r.name}</td>
                    <td>{formatMoney(r.amount)}</td>
                    <td>{r.count}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </>
      )}
    </div>
  );
}
