import { FormEvent, useEffect, useState } from "react";
import { api, formatMoney } from "../api";

export function PaymentsPage() {
  const [payments, setPayments] = useState<any[]>([]);
  const [clients, setClients] = useState<any[]>([]);
  const [error, setError] = useState("");
  const [form, setForm] = useState({
    client_id: "",
    amount: "",
    method: "cash",
    note: "",
  });

  async function load() {
    const [p, c] = await Promise.all([api.payments(), api.clients("", 1)]);
    setPayments(p);
    setClients(c.items);
  }

  useEffect(() => {
    load().catch((e) => setError(e.message));
  }, []);

  async function onPay(e: FormEvent) {
    e.preventDefault();
    try {
      await api.createPayment({
        client_id: Number(form.client_id),
        amount: Number(form.amount),
        method: form.method,
        note: form.note || null,
      });
      setForm({ client_id: "", amount: "", method: "cash", note: "" });
      await load();
    } catch (err: any) {
      setError(err.message);
    }
  }

  const methodLabel: Record<string, string> = {
    cash: "Наличные",
    card: "Карта",
    transfer: "Перевод",
    mixed: "Смешанная",
  };

  return (
    <div>
      <h2 className="page-title">Касса</h2>
      <p className="page-sub">Оплаты и возвраты · суммы в ₸</p>
      {error && <div className="error">{error}</div>}
      <form className="panel form-grid" onSubmit={onPay}>
        <div className="field">
          <label>Клиент</label>
          <select required value={form.client_id} onChange={(e) => setForm({ ...form, client_id: e.target.value })}>
            <option value="">Выберите</option>
            {clients.map((c) => (
              <option key={c.id} value={c.id}>
                {c.full_name}
              </option>
            ))}
          </select>
        </div>
        <div className="field">
          <label>Сумма, ₸</label>
          <input required type="number" min="1" value={form.amount} onChange={(e) => setForm({ ...form, amount: e.target.value })} />
        </div>
        <div className="field">
          <label>Способ</label>
          <select value={form.method} onChange={(e) => setForm({ ...form, method: e.target.value })}>
            <option value="cash">Наличные</option>
            <option value="card">Карта</option>
            <option value="transfer">Перевод</option>
            <option value="mixed">Смешанная</option>
          </select>
        </div>
        <div className="field">
          <label>Комментарий</label>
          <input value={form.note} onChange={(e) => setForm({ ...form, note: e.target.value })} />
        </div>
        <div className="field full">
          <button className="btn rose" type="submit">
            Принять оплату
          </button>
        </div>
      </form>
      <div className="panel">
        <table className="table">
          <thead>
            <tr>
              <th>Дата</th>
              <th>Клиент ID</th>
              <th>Сумма</th>
              <th>Способ</th>
              <th>Статус</th>
            </tr>
          </thead>
          <tbody>
            {payments.map((p) => (
              <tr key={p.id}>
                <td>{new Date(p.created_at).toLocaleString("ru-KZ")}</td>
                <td>{p.client_id}</td>
                <td>{formatMoney(p.amount)}</td>
                <td>{methodLabel[p.method] || p.method}</td>
                <td>{p.status}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
}
