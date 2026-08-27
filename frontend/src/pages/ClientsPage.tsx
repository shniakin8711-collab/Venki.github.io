import { FormEvent, useEffect, useState } from "react";
import { api, formatMoney } from "../api";

export function ClientsPage() {
  const [q, setQ] = useState("");
  const [items, setItems] = useState<any[]>([]);
  const [total, setTotal] = useState(0);
  const [error, setError] = useState("");
  const [show, setShow] = useState(false);
  const [form, setForm] = useState({
    full_name: "",
    phone: "",
    email: "",
    tags: "",
    notes: "",
    allergies: "",
  });

  async function load(query = q) {
    const data = await api.clients(query, 1);
    setItems(data.items);
    setTotal(data.total);
  }

  useEffect(() => {
    load().catch((e) => setError(e.message));
  }, []);

  async function onCreate(e: FormEvent) {
    e.preventDefault();
    try {
      await api.createClient({
        ...form,
        email: form.email || null,
        tags: form.tags || null,
        notes: form.notes || null,
        allergies: form.allergies || null,
        branch_id: 1,
      });
      setShow(false);
      setForm({ full_name: "", phone: "", email: "", tags: "", notes: "", allergies: "" });
      await load();
    } catch (err: any) {
      setError(err.message);
    }
  }

  return (
    <div>
      <h2 className="page-title">Клиенты</h2>
      <p className="page-sub">Карточки, теги, LTV в тенге · всего {total}</p>
      <div className="actions">
        <input
          placeholder="Поиск по имени или телефону"
          value={q}
          onChange={(e) => setQ(e.target.value)}
          style={{ minWidth: 260, borderRadius: 12, border: "1px solid var(--line)", padding: "10px 12px" }}
        />
        <button className="btn secondary" onClick={() => load().catch((e) => setError(e.message))}>
          Найти
        </button>
        <button className="btn rose" onClick={() => setShow((v) => !v)}>
          Новый клиент
        </button>
      </div>
      {error && <div className="error">{error}</div>}
      {show && (
        <form className="panel form-grid" onSubmit={onCreate}>
          <div className="field">
            <label>ФИО</label>
            <input required value={form.full_name} onChange={(e) => setForm({ ...form, full_name: e.target.value })} />
          </div>
          <div className="field">
            <label>Телефон</label>
            <input required value={form.phone} onChange={(e) => setForm({ ...form, phone: e.target.value })} />
          </div>
          <div className="field">
            <label>Email</label>
            <input value={form.email} onChange={(e) => setForm({ ...form, email: e.target.value })} />
          </div>
          <div className="field">
            <label>Теги</label>
            <input value={form.tags} onChange={(e) => setForm({ ...form, tags: e.target.value })} placeholder="VIP, постоянный" />
          </div>
          <div className="field full">
            <label>Заметки</label>
            <textarea value={form.notes} onChange={(e) => setForm({ ...form, notes: e.target.value })} />
          </div>
          <div className="field full">
            <label>Аллергии / противопоказания</label>
            <textarea value={form.allergies} onChange={(e) => setForm({ ...form, allergies: e.target.value })} />
          </div>
          <div className="field full">
            <button className="btn" type="submit">
              Сохранить
            </button>
          </div>
        </form>
      )}
      <div className="panel">
        <table className="table">
          <thead>
            <tr>
              <th>Клиент</th>
              <th>Телефон</th>
              <th>Теги</th>
              <th>Визиты</th>
              <th>LTV</th>
            </tr>
          </thead>
          <tbody>
            {items.map((c) => (
              <tr key={c.id}>
                <td>
                  <strong>{c.full_name}</strong>
                  {c.allergies && <div style={{ color: "var(--rose)", fontSize: 12 }}>⚠ {c.allergies}</div>}
                </td>
                <td>{c.phone}</td>
                <td>{c.tags || "—"}</td>
                <td>{c.visit_count}</td>
                <td>{formatMoney(c.ltv)}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
}
