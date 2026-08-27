import { FormEvent, useState } from "react";
import { Navigate } from "react-router-dom";
import { useAuth } from "./auth";

export function LoginPage() {
  const { user, login } = useAuth();
  const [email, setEmail] = useState("admin@angelbeauty.kz");
  const [password, setPassword] = useState("admin123");
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);

  if (user) return <Navigate to="/" replace />;

  async function onSubmit(e: FormEvent) {
    e.preventDefault();
    setLoading(true);
    setError("");
    try {
      await login(email, password);
    } catch (err: any) {
      setError(err.message || "Ошибка входа");
    } finally {
      setLoading(false);
    }
  }

  return (
    <div className="login-page">
      <form className="login-card" onSubmit={onSubmit}>
        <h1>
          Angel <span style={{ color: "var(--rose)" }}>Beauty</span>
        </h1>
        <p>CRM салона красоты · Алматы</p>
        <div className="field" style={{ marginBottom: 12 }}>
          <label>Email</label>
          <input value={email} onChange={(e) => setEmail(e.target.value)} type="email" required />
        </div>
        <div className="field" style={{ marginBottom: 16 }}>
          <label>Пароль</label>
          <input value={password} onChange={(e) => setPassword(e.target.value)} type="password" required />
        </div>
        <button className="btn rose" style={{ width: "100%" }} disabled={loading}>
          {loading ? "Вход…" : "Войти"}
        </button>
        {error && <div className="error">{error}</div>}
        <div className="hint">
          Демо: admin@angelbeauty.kz / admin123
          <br />
          owner@angelbeauty.kz / owner123 · master1@angelbeauty.kz / master123
        </div>
      </form>
    </div>
  );
}
