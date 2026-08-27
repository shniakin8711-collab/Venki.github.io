import { useEffect, useState } from "react";
import { api, formatMoney } from "../api";

export function ServicesPage() {
  const [services, setServices] = useState<any[]>([]);
  const [categories, setCategories] = useState<any[]>([]);

  useEffect(() => {
    Promise.all([api.services(), api.categories()]).then(([s, c]) => {
      setServices(s);
      setCategories(c);
    });
  }, []);

  const catName = (id: number) => categories.find((c) => c.id === id)?.name || "—";

  return (
    <div>
      <h2 className="page-title">Услуги и прайс</h2>
      <p className="page-sub">Цены в тенге · категории салона</p>
      <div className="panel">
        <table className="table">
          <thead>
            <tr>
              <th>Услуга</th>
              <th>Категория</th>
              <th>Длительность</th>
              <th>Цена</th>
              <th>Себестоимость</th>
            </tr>
          </thead>
          <tbody>
            {services.map((s) => (
              <tr key={s.id}>
                <td>
                  {s.name}
                  {s.is_package && <span className="badge confirmed" style={{ marginLeft: 8 }}>пакет</span>}
                </td>
                <td>{catName(s.category_id)}</td>
                <td>{s.duration_minutes} мин</td>
                <td>{formatMoney(s.price)}</td>
                <td>{formatMoney(s.cost_price)}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
}
