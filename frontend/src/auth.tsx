import React, { createContext, useContext, useEffect, useState } from "react";
import { useNavigate } from "react-router-dom";
import { api, tenantPath, User } from "./api";

type AuthCtx = {
  user: User | null;
  loading: boolean;
  login: (email: string, password: string, tenant_slug?: string) => Promise<void>;
  logout: () => void;
};

const Ctx = createContext<AuthCtx | null>(null);

export function AuthProvider({ children }: { children: React.ReactNode }) {
  const [user, setUser] = useState<User | null>(null);
  const [loading, setLoading] = useState(true);
  const nav = useNavigate();

  useEffect(() => {
    const token = localStorage.getItem("token");
    if (!token) {
      setLoading(false);
      return;
    }
    api
      .me()
      .then((u) => {
        setUser(u);
        if (u.tenant_slug) localStorage.setItem("tenant_slug", u.tenant_slug);
      })
      .catch(() => localStorage.removeItem("token"))
      .finally(() => setLoading(false));
  }, []);

  async function login(email: string, password: string, tenant_slug?: string) {
    const data = await api.login(email, password, tenant_slug);
    const u = await api.me();
    setUser(u);
    if (data.tenant_slug) localStorage.setItem("tenant_slug", data.tenant_slug);
    if (u.role === "platform_super_admin") nav("/platform");
    else nav(tenantPath());
  }

  function logout() {
    localStorage.removeItem("token");
    localStorage.removeItem("tenant_slug");
    setUser(null);
    nav("/login");
  }

  return <Ctx.Provider value={{ user, loading, login, logout }}>{children}</Ctx.Provider>;
}

export function useAuth() {
  const ctx = useContext(Ctx);
  if (!ctx) throw new Error("AuthProvider missing");
  return ctx;
}
