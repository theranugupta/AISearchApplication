import { createContext, useCallback, useContext, useEffect, useMemo, useState } from "react";

const STORAGE_KEY = "medfind_auth";
const AuthContext = createContext(null);

function readStored() {
  try {
    const raw = localStorage.getItem(STORAGE_KEY);
    if (!raw) return null;
    const parsed = JSON.parse(raw);
    // Drop already-expired sessions on load.
    if (parsed.expiresAt && parsed.expiresAt <= Date.now()) return null;
    return parsed;
  } catch {
    return null;
  }
}

/**
 * Holds the JWT + user returned by the backend, persists it to localStorage,
 * and exposes login/logout plus an authFetch helper that attaches the bearer
 * token and auto-logs-out on a 401.
 */
export function AuthProvider({ children }) {
  const [auth, setAuth] = useState(readStored);

  const logout = useCallback(() => {
    localStorage.removeItem(STORAGE_KEY);
    setAuth(null);
  }, []);

  const login = useCallback(async (username, password) => {
    const res = await fetch("/api/auth/login", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ username, password }),
    });
    if (!res.ok) {
      const detail = await res.json().catch(() => ({}));
      throw new Error(detail.detail || `Login failed (${res.status})`);
    }
    const data = await res.json();
    const next = {
      token: data.access_token,
      user: data.user,
      expiresAt: Date.now() + data.expires_in * 1000,
    };
    localStorage.setItem(STORAGE_KEY, JSON.stringify(next));
    setAuth(next);
    return next;
  }, []);

  // Authenticated fetch: attaches the bearer token; logs out on 401.
  const authFetch = useCallback(
    async (url, options = {}) => {
      const headers = { ...(options.headers || {}) };
      if (auth?.token) headers.Authorization = `Bearer ${auth.token}`;
      const res = await fetch(url, { ...options, headers });
      if (res.status === 401) logout();
      return res;
    },
    [auth, logout]
  );

  // Auto-logout when the token expires.
  useEffect(() => {
    if (!auth?.expiresAt) return undefined;
    const ms = auth.expiresAt - Date.now();
    if (ms <= 0) {
      logout();
      return undefined;
    }
    const t = setTimeout(logout, ms);
    return () => clearTimeout(t);
  }, [auth, logout]);

  const value = useMemo(
    () => ({
      token: auth?.token || null,
      user: auth?.user || null,
      isAuthenticated: !!auth?.token,
      login,
      logout,
      authFetch,
    }),
    [auth, login, logout, authFetch]
  );

  return <AuthContext.Provider value={value}>{children}</AuthContext.Provider>;
}

export function useAuth() {
  const ctx = useContext(AuthContext);
  if (!ctx) throw new Error("useAuth must be used within an AuthProvider");
  return ctx;
}
