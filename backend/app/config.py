from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application configuration, loaded from environment / .env file."""

    algolia_app_id: str = "YOUR_APP_ID"
    algolia_admin_api_key: str = "YOUR_ADMIN_API_KEY"
    algolia_search_api_key: str = "YOUR_SEARCH_ONLY_API_KEY"

    index_doctors: str = "doctors"
    index_patients: str = "patients"
    index_appointments: str = "appointments"
    index_articles: str = "articles"

    phi_api_token: str = "change-me-in-production"
    frontend_origin: str = "http://localhost:5173"

    # ---- JWT auth ----
    jwt_secret_key: str = "dev-secret-change-me-in-production"
    jwt_algorithm: str = "HS256"
    jwt_expire_minutes: int = 60

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    @property
    def credentials_configured(self) -> bool:
        return not self.algolia_app_id.startswith("YOUR_")


@lru_cache
def get_settings() -> Settings:
    return Settings()
