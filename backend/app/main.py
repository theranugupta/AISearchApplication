from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from .config import get_settings
from .routers import auth, search
from .schemas import HealthResponse

settings = get_settings()

app = FastAPI(
    title="Healthcare Search API",
    version="1.0.0",
    description="Backend for the Algolia-powered healthcare search app. "
    "Handles indexing and the secured patient (PHI) search proxy.",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[settings.frontend_origin],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router)
app.include_router(search.router)


@app.get("/api/health", response_model=HealthResponse, tags=["meta"])
def health() -> HealthResponse:
    return HealthResponse(
        status="ok",
        algolia_configured=settings.credentials_configured,
        indices={
            "doctors": settings.index_doctors,
            "patients": settings.index_patients,
            "appointments": settings.index_appointments,
            "articles": settings.index_articles,
        },
    )


@app.get("/api/config/public", tags=["meta"])
def public_config() -> dict:
    """Non-secret config the frontend needs to talk to Algolia directly."""
    return {
        "appId": settings.algolia_app_id,
        "searchApiKey": settings.algolia_search_api_key,
        "indices": {
            "doctors": settings.index_doctors,
            "appointments": settings.index_appointments,
            "articles": settings.index_articles,
        },
    }
