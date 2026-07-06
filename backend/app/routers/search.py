"""Secured search proxy for patient (PHI) data.

Patient records must NOT be queried directly from the browser, so this
endpoint sits behind JWT authentication and applies row-level scoping before
calling Algolia. Public indices (doctors, appointments, articles) are
searched directly from the frontend via InstantSearch + a search-only key.
"""
from fastapi import APIRouter, Depends, HTTPException

from ..algolia import get_index
from ..config import Settings, get_settings
from ..schemas import PatientSearchRequest, SearchResponse
from ..security import User, get_current_user

router = APIRouter(prefix="/api", tags=["search"])


@router.post("/patients/search", response_model=SearchResponse)
def search_patients(
    req: PatientSearchRequest,
    current_user: User = Depends(get_current_user),
    settings: Settings = Depends(get_settings),
) -> SearchResponse:
    if not settings.credentials_configured:
        raise HTTPException(
            status_code=503,
            detail="Algolia credentials not configured. Populate backend/.env and re-run.",
        )

    facet_filters = list(req.facet_filters or [])

    # Row-level scoping. Providers are hard-scoped to their own panel regardless
    # of what the client sends; admins may optionally scope to a provider ID.
    if current_user.role == "provider":
        effective_provider = current_user.provider_id
    else:
        effective_provider = req.assigned_provider_id
    if effective_provider:
        facet_filters.append(f"assigned_provider_id:{effective_provider}")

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
