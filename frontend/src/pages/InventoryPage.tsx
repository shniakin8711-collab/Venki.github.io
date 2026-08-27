import { FormEvent, useEffect, useState } from "react";
import { api, formatMoney } from "../api";

export function InventoryPage() {
  const [products, setProducts] = useState<any[]>([]);
  const [error, setError] = useState("");
  const [form, setForm] = useState({ product_id: "", movement_type: "in", qty: "1", note: "" });

  async function load() {
    setProducts(await api.products());
  }

  useEffect(() => {
    load().catch((e) => setError(e.message));
  }, []);

  async function onMove(e: FormEvent) {
    e.preventDefault();
    try {
      await api.stockMove({
        product_id: Number(form.product_id),
        movement_type: form.movement_type,
        qty: Number(form.qty),
        note: form.note || null,
      });
      await load();
    } catch (err: any) {
      setError(err.message);
    }
  }

  return (
    <div>
      <h2 className="page-title">Склад</h2>
      <p className="page-sub">Расходники и остатки · порог минимального запаса</p>
      {error && <div className="error">{error}</div>}
      <form className="panel form-grid" onSubmit={onMove}>
        <div className="field">
          <label>Товар</label>
          <select required value={form.product_id} onChange={(e) => setForm({ ...form, product_id: e.target.value })}>
            <option value="">Выберите</option>
            {products.map((p) => (
              <option key={p.id} value={p.id}>
                {p.name}
              </option>
            ))}
          </select>
        </div>
        <div className="field">
          <label>Операция</label>
          <select value={form.movement_type} onChange={(e) => setForm({ ...form, movement_type: e.target.value })}>
            <option value="in">Приход</option>
            <option value="out">Списание</option>
            <option value="adjust">Корректировка</option>
          </select>
        </div>
        <div className="field">
          <label>Количество</label>
          <input required type="number" step="0.001" min="0.001" value={form.qty} onChange={(e) => setForm({ ...form, qty: e.target.value })} />
        </div>
        <div className="field">
          <label>Комментарий</label>
          <input value={form.note} onChange={(e) => setForm({ ...form, note: e.target.value })} />
        </div>
        <div className="field full">
          <button className="btn" type="submit">
            Провести
          </button>
        </div>
      </form>
      <div className="panel">
        <table className="table">
          <thead>
            <tr>
              <th>Товар</th>
              <th>SKU</th>
              <th>Остаток</th>
              <th>Мин.</th>
              <th>Цена</th>
            </tr>
          </thead>
          <tbody>
            {products.map((p) => (
              <tr key={p.id}>
                <td>
                  {p.name}
                  {p.low_stock && <span className="badge no_show" style={{ marginLeft: 8 }}>мало</span>}
                </td>
                <td>{p.sku}</td>
                <td>
                  {p.stock_qty} {p.unit}
                </td>
                <td>{p.min_stock}</td>
                <td>{formatMoney(p.price)}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
}
