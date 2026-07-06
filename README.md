# MedFind — Advanced Healthcare Search

An advanced, faceted search application for a healthcare firm, built with
**React + Vite** (frontend), **Python + FastAPI** (backend), and **Algolia**
(search engine). It searches across four domains:

| Domain | How it's searched | Why |
|---|---|---|
| **Doctors / Providers** | Directly from the browser via Algolia InstantSearch (search-only key) | Public directory data |
| **Appointments** | Directly via InstantSearch | Operational data |
| **Knowledge base / Articles** | Directly via InstantSearch | Public content |
| **Patients (PHI)** | Proxied through the FastAPI backend behind **JWT login** + row-level scoping | PHI must never be queried directly from the client |

> ⚠️ **All patient data is synthetic.** This is a reference implementation.
> Storing real PHI in a third-party search service requires a signed BAA and a
> full HIPAA review — see *Security notes* below.

## Architecture

```
┌────────────┐   InstantSearch (search-only key)   ┌──────────┐
│  React /   │ ──────────────────────────────────► │          │
│  Vite      │   doctors · appointments · articles  │ Algolia  │
│  (browser) │                                      │          │
│            │   POST /api/patients/search          │          │
│            │ ──────────────┐                      └──────────┘
└────────────┘               ▼                            ▲
                     ┌─────────────────┐  admin key       │
                     │ FastAPI backend │ ─────────────────┘
                     │  · PHI proxy    │  (indexing + PHI search)
                     │  · seeding      │
                     └─────────────────┘
```

The **admin key** lives only on the backend (indexing + patient search). The
browser only ever gets the **search-only key** for public indices.

## Prerequisites

- Python 3.8+  ·  Node 18+
- A free Algolia account → https://dashboard.algolia.com/

## 1. Backend setup

```bash
cd backend
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt

cp .env.example .env
# Edit .env: set ALGOLIA_APP_ID, ALGOLIA_ADMIN_API_KEY, ALGOLIA_SEARCH_API_KEY
# (find these at dashboard.algolia.com → Settings → API Keys)

# Generate synthetic data + push it to Algolia with tuned index settings:
python -m scripts.generate_data
python -m scripts.seed_algolia

# Run the API (http://localhost:8000, docs at /docs):
uvicorn app.main:app --reload
```

## 2. Frontend setup

```bash
cd frontend
npm install

cp .env.example .env
# Edit .env: set VITE_ALGOLIA_APP_ID + VITE_ALGOLIA_SEARCH_API_KEY
# (search-only key — safe for the browser)

npm run dev   # http://localhost:5173
```

The Vite dev server proxies `/api/*` to the backend on port 8000, so run both.

## Advanced search features

- **Instant, typo-tolerant full-text search** across all four indices
- **Faceted refinement**: specialty, city, hospital, language, department,
  status, category, tags — with searchable facets and "show more"
- **Toggle filters**: accepting-new-patients, telehealth, peer-reviewed
- **Highlighting & snippeting** of matched terms
- **Custom ranking**: doctors by rating/experience, articles by recency/views,
  appointments by date
- **Pagination + live result stats + current-refinements chips**
- **Secured PHI search** with OR-facet filters, provider-panel scoping, and
  **JWT-authenticated** server-side access (role-based: providers are hard-scoped
  to their own panel, admins can search all)

## Authentication (JWT)

The **Patients (PHI)** tab is gated behind a login form. Sign in to obtain a
short-lived JWT, which the frontend stores and sends as a bearer token on every
PHI request. The backend verifies it and applies role-based row-level scoping.

Demo accounts (defined in `backend/app/security.py`):

| Username | Password | Role | Sees |
|---|---|---|---|
| `admin` | `admin123` | admin | all patients (can scope to any provider ID) |
| `dr.smith` | `provider123` | provider | only their own panel (`doc_0007`), enforced server-side |

Auth endpoints: `POST /api/auth/login` (JSON `{username, password}` → access token)
and `GET /api/auth/me`. Configure the signing secret + token lifetime via
`JWT_SECRET_KEY` / `JWT_EXPIRE_MINUTES` in `backend/.env`.

## Tuning search relevance

Per-index Algolia settings (searchable attributes, facets, custom ranking,
snippeting) live in `backend/app/algolia.py → INDEX_SETTINGS` and are applied
during seeding. Edit there and re-run `python -m scripts.seed_algolia`.

## Security notes (production hardening)

The demo ships with **JWT auth** and an in-memory user store. Before any real use:

1. **Sign a BAA with Algolia** and enable PHI-appropriate data controls, or keep
   PHI in your own datastore and index only non-identifying tokens.
2. Replace the in-memory demo users in `backend/app/security.py` with a real user
   store / **OAuth2/OIDC** provider, set a strong random `JWT_SECRET_KEY`, and add
   refresh tokens + revocation.
3. Add **audit logging** for every patient search (who searched what, when).
4. Use Algolia **Secured API Keys** to enforce per-user `filters` server-side.
5. Enforce TLS, rate limiting, and least-privilege API keys.
```
