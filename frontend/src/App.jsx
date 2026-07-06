import { useState } from "react";
import InstantSearchTab from "./components/InstantSearchTab";
import PatientSearch from "./components/PatientSearch";
import DoctorHit from "./components/DoctorHit";
import AppointmentHit from "./components/AppointmentHit";
import ArticleHit from "./components/ArticleHit";
import { indices, credentialsConfigured } from "./searchClient";
import { useAuth } from "./auth";
import Login from "./components/Login";

const TABS = [
  {
    key: "doctors",
    label: "Find a Doctor",
    render: () => (
      <InstantSearchTab
        indexName={indices.doctors}
        hitComponent={DoctorHit}
        placeholder="Search by name, specialty, hospital, language…"
        facets={[
          { type: "list", attribute: "specialty", label: "Specialty", searchable: true, showMore: true },
          { type: "list", attribute: "city", label: "City", searchable: true },
          { type: "list", attribute: "hospital", label: "Hospital", limit: 5, showMore: true },
          { type: "list", attribute: "languages", label: "Languages" },
          { type: "toggle", attribute: "accepts_new_patients", label: "Accepting new patients" },
          { type: "toggle", attribute: "telehealth", label: "Telehealth available" },
        ]}
      />
    ),
  },
  {
    key: "appointments",
    label: "Appointments",
    render: () => (
      <InstantSearchTab
        indexName={indices.appointments}
        hitComponent={AppointmentHit}
        placeholder="Search by patient, provider, department, reason…"
        facets={[
          { type: "list", attribute: "department", label: "Department", searchable: true },
          { type: "list", attribute: "status", label: "Status" },
          { type: "list", attribute: "appointment_type", label: "Type" },
        ]}
      />
    ),
  },
  {
    key: "articles",
    label: "Knowledge Base",
    render: () => (
      <InstantSearchTab
        indexName={indices.articles}
        hitComponent={ArticleHit}
        placeholder="Search clinical articles, guidelines, drug info…"
        facets={[
          { type: "list", attribute: "category", label: "Category", searchable: true },
          { type: "list", attribute: "tags", label: "Tags", searchable: true, showMore: true },
          { type: "toggle", attribute: "peer_reviewed", label: "Peer-reviewed only" },
        ]}
      />
    ),
  },
  {
    key: "patients",
    label: "🔒 Patients (PHI)",
    render: () => <PatientSearch />,
  },
];

export default function App() {
  const [active, setActive] = useState(TABS[0].key);
  const tab = TABS.find((t) => t.key === active);
  const { isAuthenticated, user, logout } = useAuth();

  // Gate the whole app: unauthenticated visitors land on the login page.
  if (!isAuthenticated) return <Login />;

  return (
    <div className="app">
      <header className="app-header">
        <div className="brand">
          <span className="logo">⚕</span>
          <div>
            <h1>MedFind</h1>
            <p>Advanced healthcare search · powered by Algolia</p>
          </div>
          <div className="auth-badge">
            <span className="auth-user">
              {user.full_name}
              <span className="auth-role">{user.role}</span>
            </span>
            <button className="logout-btn" onClick={logout}>
              Sign out
            </button>
          </div>
        </div>
        <nav className="tabs">
          {TABS.map((t) => (
            <button
              key={t.key}
              className={`tab ${t.key === active ? "active" : ""}`}
              onClick={() => setActive(t.key)}
            >
              {t.label}
            </button>
          ))}
        </nav>
      </header>

      {!credentialsConfigured && (
        <div className="setup-banner">
          ⚠️ Algolia credentials not configured. Copy <code>frontend/.env.example</code> to{" "}
          <code>frontend/.env</code>, add your App ID + search key, then restart the dev server.
          The public tabs will be empty until then.
        </div>
      )}

      <main className="app-main">{tab.render()}</main>

      <footer className="app-footer">
        Demo application · all patient data is synthetic · not for production PHI use without a full HIPAA review.
      </footer>
    </div>
  );
}
