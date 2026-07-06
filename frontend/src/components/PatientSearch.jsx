import { useCallback, useEffect, useMemo, useState } from "react";
import { useAuth } from "../auth";

const FACET_FIELDS = ["risk_level", "gender", "insurance", "primary_condition"];

/**
 * Patient (PHI) search goes through the FastAPI backend proxy, NOT direct to
 * Algolia — the browser never holds an Algolia key that can read patient data.
 * The backend authenticates the JWT and applies row-level scoping before
 * querying. (App-level auth guarantees a signed-in user reaches this component.)
 */
export default function PatientSearch() {
  const { user, authFetch } = useAuth();
  const [query, setQuery] = useState("");
  const [selected, setSelected] = useState({}); // { field: Set(values) }
  const [providerId, setProviderId] = useState("");
  const [data, setData] = useState(null);
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);
  const [page, setPage] = useState(0);

  const facetFilters = useMemo(() => {
    const filters = [];
    for (const [field, values] of Object.entries(selected)) {
      // OR within a field -> nested array
      const group = [...values].map((v) => `${field}:${v}`);
      if (group.length) filters.push(group);
    }
    return filters;
  }, [selected]);

  const runSearch = useCallback(async () => {
    setLoading(true);
    setError("");
    try {
      const res = await authFetch("/api/patients/search", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          query,
          page,
          hits_per_page: 12,
          facet_filters: facetFilters,
          assigned_provider_id: providerId || null,
        }),
      });
      if (!res.ok) {
        const detail = await res.json().catch(() => ({}));
        throw new Error(detail.detail || `Request failed (${res.status})`);
      }
      setData(await res.json());
    } catch (e) {
      setError(e.message);
      setData(null);
    } finally {
      setLoading(false);
    }
  }, [query, page, facetFilters, providerId, authFetch]);

  // Re-run on query/filter/page changes (debounced for the text query).
  useEffect(() => {
    const t = setTimeout(runSearch, 250);
    return () => clearTimeout(t);
  }, [runSearch]);

  const toggleFacet = (field, value) => {
    setPage(0);
    setSelected((prev) => {
      const next = { ...prev };
      const set = new Set(next[field] || []);
      set.has(value) ? set.delete(value) : set.add(value);
      next[field] = set;
      return next;
    });
  };

  // Providers are hard-scoped to their own panel by the backend, so hide the
  // free-form provider input for them.
  const isProvider = user?.role === "provider";

  return (
    <div className="search-layout">
      <aside className="facets">
        <div className="facets-head">
          <h4>Refine</h4>
          <button
            className="ais-ClearRefinements-button"
            onClick={() => {
              setSelected({});
              setProviderId("");
              setPage(0);
            }}
          >
            Clear
          </button>
        </div>
        <div className="facet-block">
          <h5>Scope to provider ID</h5>
          {isProvider ? (
            <p className="facet-note">
              Scoped to your panel (<code>{user.provider_id}</code>) — enforced by
              the server.
            </p>
          ) : (
            <input
              className="text-input"
              placeholder="e.g. doc_0007"
              value={providerId}
              onChange={(e) => {
                setPage(0);
                setProviderId(e.target.value.trim());
              }}
            />
          )}
        </div>
        {FACET_FIELDS.map((field) => (
          <div className="facet-block" key={field}>
            <h5>{field.replace(/_/g, " ")}</h5>
            <div className="facet-list">
              {Object.entries(data?.facets?.[field] || {})
                .sort((a, b) => b[1] - a[1])
                .slice(0, 8)
                .map(([value, count]) => (
                  <label className="facet-item" key={value}>
                    <input
                      type="checkbox"
                      checked={selected[field]?.has(value) || false}
                      onChange={() => toggleFacet(field, value)}
                    />
                    <span>{value}</span>
                    <span className="facet-count">{count}</span>
                  </label>
                ))}
            </div>
          </div>
        ))}
      </aside>

      <section className="results">
        <div className="results-toolbar">
          <input
            className="ais-SearchBox-input phi-searchbox"
            placeholder="Search patients by name, MRN, condition…"
            value={query}
            onChange={(e) => {
              setPage(0);
              setQuery(e.target.value);
            }}
          />
        </div>

        <div className="phi-banner">
          🔒 Patient search is proxied through the authenticated backend. Synthetic demo data only.
        </div>

        {error && <div className="error-box">{error}</div>}
        {loading && <div className="ais-Stats-text">Searching…</div>}
        {data && (
          <div className="ais-Stats-text">
            {data.nb_hits} patients found in {data.processing_time_ms}ms
          </div>
        )}

        <div className="hits-grid">
          {data?.hits?.map((hit) => (
            <article className="hit-card" key={hit.objectID}>
              <div className="hit-head">
                <h3>{hit.name}</h3>
                <span className={`badge ${riskClass(hit.risk_level)}`}>{hit.risk_level} risk</span>
              </div>
              <p className="hit-sub">{hit.mrn} · {hit.gender}, {hit.age}</p>
              <p className="hit-meta">{hit.primary_condition} · {hit.insurance}</p>
              <p className="hit-snippet">Provider: {hit.assigned_provider_id}</p>
            </article>
          ))}
        </div>

        {data && data.nb_pages > 1 && (
          <div className="pagination-wrap">
            <button className="pg-btn" disabled={page <= 0} onClick={() => setPage((p) => p - 1)}>
              ‹ Prev
            </button>
            <span className="pg-info">Page {page + 1} of {data.nb_pages}</span>
            <button
              className="pg-btn"
              disabled={page >= data.nb_pages - 1}
              onClick={() => setPage((p) => p + 1)}
            >
              Next ›
            </button>
          </div>
        )}
      </section>
    </div>
  );
}

function riskClass(level) {
  return { High: "tag-red", Medium: "tag-blue", Low: "tag-green" }[level] || "tag-grey";
}
