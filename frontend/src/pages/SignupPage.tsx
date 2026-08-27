import { FormEvent, useState } from "react";
import { Link, Navigate, useNavigate } from "react-router-dom";
import { api, tenantPath } from "../api";
import { useAuth } from "../auth";

export function SignupPage() {
  const { user } = useAuth();
  const nav = useNavigate();
  const [form, setForm] = useState({
    salon_name: "",
    slug: "",
    owner_email: "",
    owner_password: "",
    owner_name: "",
    city: "Алматы",
  });
  const [error, setError] = useState("");

  if (user) return <Navigate to={tenantPath()} replace />;

  async function onSubmit(e: FormEvent) {
    e.preventDefault();
    setError("");
    try {
      const data = await api.signup(form);
      localStorage.setItem("token", data.access_token);
      localStorage.setItem("tenant_slug", data.tenant_slug);
      nav(tenantPath());
      window.location.reload();
    } catch (err: any) {
      setError(err.message);
    }
  }

  return (
    <div className="login-page">
      <form className="login-card" onSubmit={onSubmit}>
        <h1>Регистрация салона</h1>
        <p>SaaS CRM · 14 дней Pro бесплатно · ₸</p>
        <div className="field" style={{ marginBottom: 10 }}>
          <label>Название салона</label>
          <input required value={form.salon_name} onChange={(e) => setForm({ ...form, salon_name: e.target.value })} />
        </div>
        <div className="field" style={{ marginBottom: 10 }}>
          <label>Slug (URL)</label>
          <input required placeholder="my-salon-almaty" value={form.slug} onChange={(e) => setForm({ ...form, slug: e.target.value })} />
        </div>
        <div className="field" style={{ marginBottom: 10 }}>
          <label>Ваше имя</label>
          <input required value={form.owner_name} onChange={(e) => setForm({ ...form, owner_name: e.target.value })} />
        </div>
        <div className="field" style={{ marginBottom: 10 }}>
          <label>Email</label>
          <input required type="email" value={form.owner_email} onChange={(e) => setForm({ ...form, owner_email: e.target.value })} />
        </div>
        <div className="field" style={{ marginBottom: 16 }}>
          <label>Пароль</label>
          <input required type="password" minLength={6} value={form.owner_password} onChange={(e) => setForm({ ...form, owner_password: e.target.value })} />
        </div>
        <button className="btn rose" style={{ width: "100%" }} type="submit">
          Создать салон
        </button>
        {error && <div className="error">{error}</div>}
        <div className="hint" style={{ textAlign: "center", marginTop: 12 }}>
          Уже есть аккаунт? <Link to="/login">Войти</Link>
        </div>
      </form>
    </div>
  );
}
