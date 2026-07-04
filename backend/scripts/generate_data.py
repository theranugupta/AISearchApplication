"""Generate synthetic (fake) healthcare data for the four Algolia indices.

NO real PHI is used. Output is written to backend/data/*.json.

Run:  python -m scripts.generate_data
"""
import json
import os
import random
from datetime import datetime, timedelta

from faker import Faker

fake = Faker()
Faker.seed(42)
random.seed(42)

DATA_DIR = os.path.join(os.path.dirname(__file__), "..", "data")

SPECIALTIES = [
    "Cardiology", "Dermatology", "Neurology", "Oncology", "Pediatrics",
    "Orthopedics", "Psychiatry", "Radiology", "Endocrinology", "Gastroenterology",
    "Family Medicine", "Emergency Medicine",
]
SUBSPECIALTIES = {
    "Cardiology": ["Electrophysiology", "Interventional", "Heart Failure"],
    "Oncology": ["Hematologic", "Radiation", "Surgical"],
    "Neurology": ["Epilepsy", "Movement Disorders", "Stroke"],
}
CITIES = ["Boston", "New York", "Chicago", "Houston", "Seattle", "Denver", "Atlanta", "Miami"]
HOSPITALS = ["St. Mary's Medical Center", "Lakeview General", "Summit Health", "Riverside Clinic", "Unity Hospital"]
LANGUAGES = ["English", "Spanish", "Mandarin", "Hindi", "French", "Arabic"]
CONDITIONS = [
    "Type 2 Diabetes", "Hypertension", "Asthma", "Coronary Artery Disease",
    "Chronic Kidney Disease", "Depression", "COPD", "Migraine", "Arthritis", "Hypothyroidism",
]
INSURANCE = ["Aetna", "Blue Cross", "Cigna", "UnitedHealthcare", "Medicare", "Medicaid", "Kaiser"]
DEPARTMENTS = ["Cardiology", "Radiology", "Emergency", "Outpatient", "Surgery", "Pediatrics"]
APPT_TYPES = ["In-person", "Telehealth", "Follow-up", "Consultation"]
APPT_STATUS = ["Scheduled", "Completed", "Cancelled", "No-show"]
RISK = ["Low", "Medium", "High"]
CATEGORIES = ["Cardiology", "Nutrition", "Mental Health", "Pediatrics", "Preventive Care", "Pharmacology"]


def _ts(dt: datetime) -> int:
    return int(dt.timestamp())


def gen_doctors(n=120):
    out = []
    for i in range(n):
        spec = random.choice(SPECIALTIES)
        out.append({
            "objectID": f"doc_{i:04d}",
            "name": f"Dr. {fake.name()}",
            "specialty": spec,
            "subspecialties": random.sample(SUBSPECIALTIES.get(spec, []), k=min(1, len(SUBSPECIALTIES.get(spec, [])))) or [],
            "hospital": random.choice(HOSPITALS),
            "city": random.choice(CITIES),
            "languages": random.sample(LANGUAGES, k=random.randint(1, 3)),
            "years_experience": random.randint(1, 40),
            "rating": round(random.uniform(3.2, 5.0), 1),
            "accepts_new_patients": random.random() > 0.3,
            "telehealth": random.random() > 0.4,
            "bio": fake.paragraph(nb_sentences=3),
        })
    return out


def gen_patients(n=300, provider_ids=None):
    provider_ids = provider_ids or [f"doc_{i:04d}" for i in range(120)]
    out = []
    for i in range(n):
        updated = fake.date_time_between(start_date="-1y", end_date="now")
        out.append({
            "objectID": f"pat_{i:05d}",
            "name": fake.name(),
            "mrn": f"MRN{random.randint(100000, 999999)}",
            "gender": random.choice(["Female", "Male", "Other"]),
            "age": random.randint(1, 95),
            "primary_condition": random.choice(CONDITIONS),
            "insurance": random.choice(INSURANCE),
            "assigned_provider_id": random.choice(provider_ids),
            "risk_level": random.choices(RISK, weights=[6, 3, 1])[0],
            "updated_at": _ts(updated),
        })
    return out


def gen_appointments(n=400, provider_ids=None, patients=None):
    provider_ids = provider_ids or [f"doc_{i:04d}" for i in range(120)]
    patients = patients or []
    out = []
    for i in range(n):
        dt = fake.date_time_between(start_date="-2M", end_date="+2M")
        pat = random.choice(patients) if patients else {"name": fake.name(), "objectID": "pat_x"}
        out.append({
            "objectID": f"appt_{i:05d}",
            "patient_name": pat["name"],
            "patient_id": pat["objectID"],
            "provider_name": f"Dr. {fake.last_name()}",
            "provider_id": random.choice(provider_ids),
            "department": random.choice(DEPARTMENTS),
            "appointment_type": random.choice(APPT_TYPES),
            "status": random.choice(APPT_STATUS),
            "reason": random.choice(CONDITIONS) + " check-up",
            "date": dt.strftime("%Y-%m-%d %H:%M"),
            "date_ts": _ts(dt),
        })
    return out


def gen_articles(n=150):
    out = []
    for i in range(n):
        pub = fake.date_time_between(start_date="-3y", end_date="now")
        out.append({
            "objectID": f"art_{i:04d}",
            "title": fake.sentence(nb_words=8).rstrip("."),
            "summary": fake.paragraph(nb_sentences=2),
            "body": fake.paragraph(nb_sentences=8),
            "author": fake.name(),
            "category": random.choice(CATEGORIES),
            "tags": random.sample(
                ["guidelines", "research", "case-study", "review", "treatment", "diagnosis", "prevention"],
                k=random.randint(1, 3),
            ),
            "peer_reviewed": random.random() > 0.4,
            "views": random.randint(0, 50000),
            "published": pub.strftime("%Y-%m-%d"),
            "published_ts": _ts(pub),
        })
    return out


def main():
    os.makedirs(DATA_DIR, exist_ok=True)
    doctors = gen_doctors()
    provider_ids = [d["objectID"] for d in doctors]
    patients = gen_patients(provider_ids=provider_ids)
    appointments = gen_appointments(provider_ids=provider_ids, patients=patients)
    articles = gen_articles()

    datasets = {
        "doctors": doctors,
        "patients": patients,
        "appointments": appointments,
        "articles": articles,
    }
    for name, records in datasets.items():
        path = os.path.join(DATA_DIR, f"{name}.json")
        with open(path, "w") as f:
            json.dump(records, f, indent=2)
        print(f"Wrote {len(records):>4} records -> {os.path.relpath(path)}")


if __name__ == "__main__":
    main()
