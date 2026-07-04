"""Thin wrapper around the Algolia Python client (v3 API).

The backend uses the ADMIN key for indexing/seeding and for the secured
patient (PHI) search proxy. The frontend never sees the admin key.
"""
from functools import lru_cache
from typing import Any, Dict, List, Optional

from algoliasearch.search_client import SearchClient

from .config import get_settings


@lru_cache
def get_client() -> SearchClient:
    settings = get_settings()
    return SearchClient.create(settings.algolia_app_id, settings.algolia_admin_api_key)


def get_index(index_name: str):
    return get_client().init_index(index_name)


# ---- Per-index settings tuned for healthcare search ----
# searchableAttributes ordered by importance; attributesForFaceting enable
# filtering/refinement in the UI. `filterOnly` hides a facet from the UI menu
# but still allows programmatic filtering (used for PHI scoping).
INDEX_SETTINGS: Dict[str, Dict[str, Any]] = {
    "doctors": {
        "searchableAttributes": [
            "name",
            "specialty",
            "unordered(subspecialties)",
            "hospital",
            "city",
            "languages",
            "bio",
        ],
        "attributesForFaceting": [
            "searchable(specialty)",
            "searchable(city)",
            "searchable(hospital)",
            "languages",
            "accepts_new_patients",
            "telehealth",
        ],
        "customRanking": ["desc(rating)", "desc(years_experience)"],
        "attributesToSnippet": ["bio:30"],
    },
    "patients": {
        "searchableAttributes": ["name", "mrn", "primary_condition", "insurance"],
        "attributesForFaceting": [
            "searchable(primary_condition)",
            "gender",
            "insurance",
            "filterOnly(assigned_provider_id)",
            "risk_level",
        ],
        "customRanking": ["desc(updated_at)"],
    },
    "appointments": {
        "searchableAttributes": [
            "patient_name",
            "provider_name",
            "department",
            "reason",
        ],
        "attributesForFaceting": [
            "searchable(department)",
            "status",
            "appointment_type",
            "filterOnly(date_ts)",
        ],
        "customRanking": ["asc(date_ts)"],
    },
    "articles": {
        "searchableAttributes": ["title", "unordered(summary)", "body", "tags", "author"],
        "attributesForFaceting": ["searchable(tags)", "category", "peer_reviewed"],
        "customRanking": ["desc(published_ts)", "desc(views)"],
        "attributesToSnippet": ["summary:40", "body:40"],
    },
}


def apply_settings(index_name: str, settings_key: Optional[str] = None) -> None:
    """Apply tuned settings to `index_name`. `settings_key` selects the config
    (defaults to index_name) so custom Algolia index names still work."""
    settings = INDEX_SETTINGS.get(settings_key or index_name)
    if settings:
        get_index(index_name).set_settings(settings)


def save_objects(index_name: str, objects: List[Dict[str, Any]]) -> None:
    get_index(index_name).save_objects(objects)
