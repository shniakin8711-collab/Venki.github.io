import { useEffect, useState } from "react";
import { api } from "../api";

export function StaffPage() {
  const [staff, setStaff] = useState<any[]>([]);
  useEffect(() => {
    api.staff().then(setStaff);
  }, []);

  return (
    <div>
      <h2 className="page-title">Мастера</h2>
      <p className="page-sub">Специализация, комиссия, услуги</p>
      <div className="grid-stats" style={{ gridTemplateColumns: "repeat(auto-fill, minmax(220px, 1fr))" }}>
        {staff.map((s) => (
          <div key={s.id} className="stat" style={{ borderTop: `4px solid ${s.color}` }}>
            <div className="value" style={{ fontSize: "1.5rem" }}>
              {s.full_name}
            </div>
            <div className="label">{s.specialization}</div>
            <div style={{ marginTop: 10, fontSize: 0.9rem }}>Комиссия: {s.commission_percent}%</div>
            <div style={{ fontSize: 0.85rem, color: "var(--muted)" }}>Услуг: {s.service_ids.length}</div>
          </div>
        ))}
      </div>
    </div>
  );
}
