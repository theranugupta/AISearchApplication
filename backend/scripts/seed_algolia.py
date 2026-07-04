"""Push generated data into Algolia and apply per-index settings.

Prereqs:
  1. Fill backend/.env with real ALGOLIA_APP_ID + ALGOLIA_ADMIN_API_KEY.
  2. Generate data:  python -m scripts.generate_data

Run:  python -m scripts.seed_algolia
"""
import json
import os
import sys

# Allow running as `python -m scripts.seed_algolia` from backend/.
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.algolia import apply_settings, save_objects  # noqa: E402
from app.config import get_settings  # noqa: E402

DATA_DIR = os.path.join(os.path.dirname(__file__), "..", "data")


def load(name: str):
    path = os.path.join(DATA_DIR, f"{name}.json")
    if not os.path.exists(path):
        raise SystemExit(
            f"Missing {path}. Run `python -m scripts.generate_data` first."
        )
    with open(path) as f:
        return json.load(f)


def main():
    settings = get_settings()
    if not settings.credentials_configured:
        raise SystemExit(
            "Algolia credentials not set. Copy .env.example to .env and fill in "
            "ALGOLIA_APP_ID and ALGOLIA_ADMIN_API_KEY."
        )

    mapping = {
        settings.index_doctors: "doctors",
        settings.index_patients: "patients",
        settings.index_appointments: "appointments",
        settings.index_articles: "articles",
    }
    for index_name, file_key in mapping.items():
        records = load(file_key)
        print(f"Seeding '{index_name}' with {len(records)} records...")
        save_objects(index_name, records)
        apply_settings(index_name, settings_key=file_key)
    print("Done. Indices populated and configured.")


if __name__ == "__main__":
    main()
