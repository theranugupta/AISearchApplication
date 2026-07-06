import { useState } from "react";
import { useAuth } from "../auth";

/**
 * Full-screen landing page shown before authentication. Signing in stores the
 * JWT (via AuthProvider) and unlocks the app. All search — public directories
 * and secured PHI — lives behind this gate.
 */
export default function Login() {
  const { login } = useAuth();
  const [username, setUsername] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);

  const submit = async (e) => {
    e.preventDefault();
    setError("");
    setLoading(true);
    try {
      await login(username.trim(), password);
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="landing">
      <section className="landing-hero">
        <div className="brand">
          <span className="logo">⚕</span>
          <div>
            <h1>MedFind</h1>
            <p>Advanced healthcare search · powered by Algolia</p>
          </div>
        </div>
        <h2 className="landing-headline">Sign in to search across your organization.</h2>
        <ul className="landing-points">
          <li>🔎 Instant, typo-tolerant search over doctors, appointments &amp; articles</li>
          <li>🔒 Secured patient (PHI) search with role-based access</li>
          <li>🎯 Faceted refinement, highlighting &amp; custom relevance ranking</li>
        </ul>
      </section>

      <section className="landing-form">
        <form className="login-card" onSubmit={submit}>
          <h2>Sign in</h2>
          <p className="login-sub">
            Authenticate to obtain a short-lived access token. Patient records
            are further scoped to your role.
          </p>

          {error && <div className="error-box">{error}</div>}

          <label className="login-field">
            <span>Username</span>
            <input
              className="text-input"
              autoComplete="username"
              value={username}
              onChange={(e) => setUsername(e.target.value)}
              required
            />
          </label>

          <label className="login-field">
            <span>Password</span>
            <input
              className="text-input"
              type="password"
              autoComplete="current-password"
              value={password}
              onChange={(e) => setPassword(e.target.value)}
              required
            />
          </label>

          <button className="login-btn" type="submit" disabled={loading}>
            {loading ? "Signing in…" : "Sign in"}
          </button>

          <div className="login-hint">
            Demo accounts: <code>admin</code> / <code>admin123</code> (sees all) ·{" "}
            <code>dr.smith</code> / <code>provider123</code> (scoped to their panel)
          </div>
        </form>
      </section>
    </div>
  );
}
