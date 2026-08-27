import { FormEvent, Fragment, useEffect, useMemo, useState } from "react";
import { api, formatMoney, STATUS_LABELS } from "../api";

const HOURS = Array.from({ length: 11 }, (_, i) => 10 + i);

export function SchedulePage() {
  const [date, setDate] = useState(() => new Date().toISOString().slice(0, 10));
  const [staff, setStaff] = useState<any[]>([]);
  const [services, setServices] = useState<any[]>([]);
  const [clients, setClients] = useState<any[]>([]);
  const [appts, setAppts] = useState<any[]>([]);
  const [error, setError] = useState("");
  const [showForm, setShowForm] = useState(false);
  const [dragId, setDragId] = useState<number | null>(null);
  const [form, setForm] = useState({
    client_id: "",
    master_id: "",
    service_id: "",
    time: "11:00",
    notes: "",
  });

  async function load() {
    const start = new Date(`${date}T00:00:00`);
    const end = new Date(start);
    end.setDate(end.getDate() + 1);
    const [s, svc, c, a] = await Promise.all([
      api.staff(),
      api.services(),
      api.clients("", 1),
      api.appointments({ date_from: start.toISOString(), date_to: end.toISOString() }),
    ]);
    setStaff(s);
    setServices(svc);
    setClients(c.items);
    setAppts(a);
  }

  useEffect(() => {
    load().catch((e) => setError(e.message));
  }, [date]);

  const byMasterHour = useMemo(() => {
    const map: Record<string, any[]> = {};
    for (const a of appts) {
      const d = new Date(a.starts_at);
      const key = `${a.master_id}-${d.getHours()}`;
      map[key] = map[key] || [];
      map[key].push(a);
    }
    return map;
  }, [appts]);

  async function createAppt(e: FormEvent) {
    e.preventDefault();
    setError("");
    try {
      await api.createAppointment({
        client_id: Number(form.client_id),
        master_id: Number(form.master_id),
        service_ids: [Number(form.service_id)],
        starts_at: new Date(`${date}T${form.time}:00`).toISOString(),
        notes: form.notes || null,
        branch_id: 1,
      });
      setShowForm(false);
      await load();
    } catch (err: any) {
      setError(err.message);
    }
  }

  async function onDrop(masterId: number, hour: number) {
    if (!dragId) return;
    const starts = new Date(`${date}T${String(hour).padStart(2, "0")}:00:00`);
    try {
      await api.updateAppointment(dragId, { starts_at: starts.toISOString(), master_id: masterId });
      setDragId(null);
      await load();
    } catch (err: any) {
      setError(err.message);
      setDragId(null);
    }
  }

  async function setStatus(id: number, status: string) {
    try {
      await api.updateAppointment(id, { status });
      await load();
    } catch (err: any) {
      setError(err.message);
    }
  }

  return (
    <div>
      <h2 className="page-title">Расписание</h2>
      <p className="page-sub">Календарь по мастерам · перетащите запись для переноса</p>

      <div className="actions">
        <input type="date" value={date} onChange={(e) => setDate(e.target.value)} />
        <button className="btn rose" onClick={() => setShowForm((v) => !v)}>
          {showForm ? "Закрыть" : "Новая запись"}
        </button>
      </div>
      {error && <div className="error">{error}</div>}

      {showForm && (
        <form className="panel form-grid" onSubmit={createAppt}>
          <div className="field">
            <label>Клиент</label>
            <select required value={form.client_id} onChange={(e) => setForm({ ...form, client_id: e.target.value })}>
              <option value="">Выберите</option>
              {clients.map((c) => (
                <option key={c.id} value={c.id}>
                  {c.full_name} · {c.phone}
                </option>
              ))}
            </select>
          </div>
          <div className="field">
            <label>Мастер</label>
            <select required value={form.master_id} onChange={(e) => setForm({ ...form, master_id: e.target.value })}>
              <option value="">Выберите</option>
              {staff.map((s) => (
                <option key={s.id} value={s.id}>
                  {s.full_name}
                </option>
              ))}
            </select>
          </div>
          <div className="field">
            <label>Услуга</label>
            <select required value={form.service_id} onChange={(e) => setForm({ ...form, service_id: e.target.value })}>
              <option value="">Выберите</option>
              {services.map((s) => (
                <option key={s.id} value={s.id}>
                  {s.name} · {formatMoney(s.price)}
                </option>
              ))}
            </select>
          </div>
          <div className="field">
            <label>Время</label>
            <input type="time" value={form.time} onChange={(e) => setForm({ ...form, time: e.target.value })} />
          </div>
          <div className="field full">
            <label>Заметка</label>
            <input value={form.notes} onChange={(e) => setForm({ ...form, notes: e.target.value })} />
          </div>
          <div className="field full">
            <button className="btn" type="submit">
              Создать запись
            </button>
          </div>
        </form>
      )}

      <div className="panel schedule-wrap">
        <div className="schedule" style={{ ["--masters" as any]: Math.max(staff.length, 1) }}>
          <div className="sch-head">Время</div>
          {staff.map((s) => (
            <div key={s.id} className="sch-head" style={{ borderTop: `3px solid ${s.color}` }}>
              {s.full_name}
            </div>
          ))}
          {HOURS.map((h) => (
            <Fragment key={`row-${h}`}>
              <div className="sch-time">{String(h).padStart(2, "0")}:00</div>
              {staff.map((s) => (
                <div
                  key={`${s.id}-${h}`}
                  className="sch-cell"
                  onDragOver={(e) => e.preventDefault()}
                  onDrop={() => onDrop(s.id, h)}
                >
                  {(byMasterHour[`${s.id}-${h}`] || []).map((a) => (
                    <div
                      key={a.id}
                      className="appt-chip"
                      draggable
                      onDragStart={() => setDragId(a.id)}
                      style={{ borderLeftColor: s.color, marginBottom: 6 }}
                    >
                      <div className="t">{a.client_name}</div>
                      <div className="s">
                        {STATUS_LABELS[a.status]} · {formatMoney(a.total_amount)}
                      </div>
                      <div style={{ marginTop: 4, display: "flex", gap: 4, flexWrap: "wrap" }}>
                        {a.status !== "completed" && a.status !== "cancelled" && (
                          <>
                            <button type="button" className="btn secondary" style={{ padding: "2px 8px", fontSize: 11 }} onClick={() => setStatus(a.id, "confirmed")}>
                              OK
                            </button>
                            <button type="button" className="btn secondary" style={{ padding: "2px 8px", fontSize: 11 }} onClick={() => setStatus(a.id, "completed")}>
                              Готово
                            </button>
                            <button type="button" className="btn secondary" style={{ padding: "2px 8px", fontSize: 11 }} onClick={() => setStatus(a.id, "cancelled")}>
                              Отмена
                            </button>
                          </>
                        )}
                      </div>
                    </div>
                  ))}
                </div>
              ))}
            </Fragment>
          ))}
        </div>
      </div>
    </div>
  );
}
