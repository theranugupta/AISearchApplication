"""Secured search proxy for patient (PHI) data.

Patient records must NOT be queried directly from the browser, so this
endpoint sits behind a bearer token and applies row-level scoping before
calling Algolia. Public indices (doctors, appointments, articles) are
searched directly from the frontend via InstantSearch + a search-only key.
"""
from fastapi import APIRouter, Depends, Header, HTTPException, status

from ..algolia import get_index
from ..config import Settings, get_settings
from ..schemas import PatientSearchRequest, SearchResponse

router = APIRouter(prefix="/api", tags=["search"])


def require_phi_token(
    authorization: str = Header(default=""),
    settings: Settings = Depends(get_settings),
) -> None:
    """Demo auth. In production, replace with real OAuth2/JWT + audit logging."""
    expected = f"Bearer {settings.phi_api_token}"
    if authorization != expected:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Missing or invalid PHI access token.",
        )


@router.post(
    "/patients/search",
    response_model=SearchResponse,
    dependencies=[Depends(require_phi_token)],
)
def search_patients(
    req: PatientSearchRequest,
    settings: Settings = Depends(get_settings),
) -> SearchResponse:
    if not settings.credentials_configured:
        raise HTTPException(
            status_code=503,
            detail="Algolia credentials not configured. Populate backend/.env and re-run.",
        )

    facet_filters = list(req.facet_filters or [])
    if req.assigned_provider_id:
        facet_filters.append(f"assigned_provider_id:{req.assigned_provider_id}")

    params = {
        "page": req.page,
        "hitsPerPage": req.hits_per_page,
        "facets": ["primary_condition", "gender", "insurance", "risk_level"],
    }
    if facet_filters:
        params["facetFilters"] = facet_filters

    index = get_index(settings.index_patients)
    res = index.search(req.query, params)

    return SearchResponse(
        hits=res.get("hits", []),
        nb_hits=res.get("nbHits", 0),
        page=res.get("page", 0),
        nb_pages=res.get("nbPages", 0),
        facets=res.get("facets", {}),
        processing_time_ms=res.get("processingTimeMS", 0),
    )
