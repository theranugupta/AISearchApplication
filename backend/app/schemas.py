from typing import Any, Dict, List, Optional

from pydantic import BaseModel, Field


class PatientSearchRequest(BaseModel):
    query: str = Field("", description="Full-text query string")
    page: int = Field(0, ge=0)
    hits_per_page: int = Field(20, ge=1, le=100)
    # Optional Algolia facet filters, e.g. ["risk_level:High", "insurance:Aetna"]
    facet_filters: Optional[List[str]] = None
    # Restrict results to a single provider's panel (row-level scoping).
    assigned_provider_id: Optional[str] = None


class SearchResponse(BaseModel):
    hits: List[Dict[str, Any]]
    nb_hits: int
    page: int
    nb_pages: int
    facets: Dict[str, Dict[str, int]] = {}
    processing_time_ms: int = 0


class HealthResponse(BaseModel):
    status: str
    algolia_configured: bool
    indices: Dict[str, str]
