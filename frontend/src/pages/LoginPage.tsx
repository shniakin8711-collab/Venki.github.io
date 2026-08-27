import { FormEvent, useState } from "react";
import { Link, Navigate } from "react-router-dom";
import { tenantPath } from "./api";
import { useAuth } from "./auth";

export function LoginPage() {
  const { user, login } = useAuth();
  const [email, setEmail] = useState("owner@angelbeauty.kz");
  const [password, setPassword] = useState("owner123");
  const [tenantSlug, setTenantSlug] = useState("");
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);

  if (user) {
    if (user.role === "platform_super_admin") return <Navigate to="/platform" replace />;
    return <Navigate to={tenantPath()} replace />;
  }

  async function onSubmit(e: FormEvent) {
    e.preventDefault();
    setLoading(true);
    setError("");
    try {
      await login(email, password, tenantSlug || undefined);
    } catch (err: any) {
      setError(err.message);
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
        <p>SaaS CRM для салонов · ₸</p>
        <div className="field" style={{ marginBottom: 12 }}>
          <label>Email</label>
          <input value={email} onChange={(e) => setEmail(e.target.value)} type="email" required />
        </div>
        <div className="field" style={{ marginBottom: 12 }}>
          <label>Пароль</label>
          <input value={password} onChange={(e) => setPassword(e.target.value)} type="password" required />
        </div>
        <div className="field" style={{ marginBottom: 16 }}>
          <label>Slug салона (опционально)</label>
          <input value={tenantSlug} onChange={(e) => setTenantSlug(e.target.value)} placeholder="angel-beauty-almaty" />
        </div>
        <button className="btn rose" style={{ width: "100%" }} disabled={loading}>
          {loading ? "Вход…" : "Войти"}
        </button>
        {error && <div className="error">{error}</div>}
        <div className="hint">
          Demo: owner@angelbeauty.kz / owner123
          <br />
          Platform: platform@angelbeauty.kz / platform123
          <br />
          <Link to="/signup">Регистрация нового салона</Link>
        </div>
      </form>
    </div>
  );
}
