import json

from datetime import date
from pathlib import Path

from app.database import SessionLocal

from app.models import (
    University,
    UniversityTuition,
    Scholarship,
)


DATA_PATH = (
    Path(__file__).resolve().parent
    / "data"
    / "university_finances.json"
)


def parse_dates(data):

    parsed = data.copy()

    for field in [
        "verified_date",
        "application_deadline",
    ]:

        if parsed.get(field):
            parsed[field] = date.fromisoformat(
                parsed[field]
            )

    return parsed


def seed_university_finances():

    db = SessionLocal()

    tuition_added = 0
    tuition_updated = 0

    scholarships_added = 0
    scholarships_updated = 0

    try:

        with DATA_PATH.open(encoding="utf-8") as file:
            entries = json.load(file)

        for entry in entries:

            university = (
                db.query(University)
                .filter(
                    University.name == entry["university_name"],
                    University.country == "United States",
                )
                .one_or_none()
            )

            if university is None:
                raise ValueError(
                    f"University not found: "
                    f"{entry['university_name']}"
                )

            tuition_data = entry.get("tuition")

            if tuition_data:

                data = parse_dates(tuition_data)

                tuition = (
                    db.query(UniversityTuition)
                    .filter(
                        UniversityTuition.university_id
                        == university.id,
                        UniversityTuition.academic_year
                        == data["academic_year"],
                    )
                    .one_or_none()
                )

                if tuition is None:

                    tuition = UniversityTuition(
                        university_id=university.id,
                        **data,
                    )

                    db.add(tuition)

                    tuition_added += 1

                else:

                    for key, value in data.items():
                        setattr(tuition, key, value)

                    tuition_updated += 1

            for scholarship_data in entry.get(
                "scholarships", []
            ):

                data = parse_dates(scholarship_data)

                scholarship = (
                    db.query(Scholarship)
                    .filter(
                        Scholarship.university_id
                        == university.id,
                        Scholarship.name == data["name"],
                        Scholarship.academic_year
                        == data["academic_year"],
                    )
                    .one_or_none()
                )

                if scholarship is None:

                    scholarship = Scholarship(
                        university_id=university.id,
                        **data,
                    )

                    db.add(scholarship)

                    scholarships_added += 1

                else:

                    for key, value in data.items():
                        setattr(scholarship, key, value)

                    scholarships_updated += 1

        db.commit()

        print("Financial data seeded successfully.")

        print(f"Tuition records added: {tuition_added}")
        print(f"Tuition records updated: {tuition_updated}")

        print(f"Scholarships added: {scholarships_added}")
        print(f"Scholarships updated: {scholarships_updated}")

    except Exception:

        db.rollback()
        raise

    finally:

        db.close()


if __name__ == "__main__":

    seed_university_finances()