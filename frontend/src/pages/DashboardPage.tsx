import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { api, formatMoney, STATUS_LABELS } from "../api";

export function DashboardPage() {
  const [dash, setDash] = useState<any>(null);
  const [appts, setAppts] = useState<any[]>([]);
  const [error, setError] = useState("");

  useEffect(() => {
    const start = new Date();
    start.setHours(0, 0, 0, 0);
    const end = new Date(start);
    end.setDate(end.getDate() + 1);
    Promise.all([
      api.dashboard(),
      api.appointments({
        date_from: start.toISOString(),
        date_to: end.toISOString(),
      }),
    ])
      .then(([d, a]) => {
        setDash(d);
        setAppts(a);
      })
      .catch((e) => setError(e.message));
  }, []);

  return (
    <div>
      <h2 className="page-title">Сегодня в Angel Beauty</h2>
      <p className="page-sub">Записи, касса и быстрые действия администратора</p>

      <div className="actions">
        <Link className="btn rose" to="/schedule">
          Новая запись
        </Link>
        <Link className="btn secondary" to="/clients">
          Новый клиент
        </Link>
        <Link className="btn secondary" to="/payments">
          Оплата
        </Link>
      </div>

      {error && <div className="error">{error}</div>}

      {dash && (
        <div className="grid-stats">
          <div className="stat">
            <div className="label">Записей сегодня</div>
            <div className="value">{dash.today_appointments}</div>
          </div>
          <div className="stat">
            <div className="label">Выручка сегодня</div>
            <div className="value">{formatMoney(dash.today_revenue)}</div>
          </div>
          <div className="stat">
            <div className="label">За неделю</div>
            <div className="value">{formatMoney(dash.week_revenue)}</div>
          </div>
          <div className="stat">
            <div className="label">Загрузка</div>
            <div className="value">{dash.occupancy_percent}%</div>
          </div>
        </div>
      )}

      <div className="panel">
        <h3 style={{ marginTop: 0, fontFamily: "var(--font-display)", fontSize: "1.6rem" }}>Расписание на сегодня</h3>
        <table className="table">
          <thead>
            <tr>
              <th>Время</th>
              <th>Клиент</th>
              <th>Мастер</th>
              <th>Сумма</th>
              <th>Статус</th>
            </tr>
          </thead>
          <tbody>
            {appts.map((a) => (
              <tr key={a.id}>
                <td>
                  {new Date(a.starts_at).toLocaleTimeString("ru-KZ", { hour: "2-digit", minute: "2-digit" })}
                  {" – "}
                  {new Date(a.ends_at).toLocaleTimeString("ru-KZ", { hour: "2-digit", minute: "2-digit" })}
                </td>
                <td>{a.client_name}</td>
                <td>{a.master_name}</td>
                <td>{formatMoney(a.total_amount)}</td>
                <td>
                  <span className={`badge ${a.status}`}>{STATUS_LABELS[a.status] || a.status}</span>
                </td>
              </tr>
            ))}
            {!appts.length && (
              <tr>
                <td colSpan={5}>На сегодня записей нет</td>
              </tr>
            )}
          </tbody>
        </table>
      </div>
    </div>
  );
}
