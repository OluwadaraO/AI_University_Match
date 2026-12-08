"""Production recommendation service integration, using six synthetic profiles.

Run from backend: python -m app.experiments.evaluation.run_recommendation_evaluation
Optional: --live-db captures real database-backed results without writing data.
The controlled mode replaces database I/O only; no live LLM or discovery calls.
"""
import argparse
import csv
import json
from datetime import date
from pathlib import Path
from types import SimpleNamespace as NS
from unittest.mock import patch
from collections import defaultdict

from .run_comparison import load_cases

OUT = Path(__file__).resolve().parent / "recommendation_results"
S, N, U = "SATISFIED", "NOT_SATISFIED", "UNKNOWN"


def profile_results(profile):
    return [NS(subject=k, grade=v) for k, v in profile["academic_results"].items()]


def make_requirement(case, i):
    r = case["requirement"]
    fields = dict(
        id=i, credential_type="WAEC", requirement_level="required",
        minimum_credit_count=None, minimum_credit_grade=None,
        minimum_gpa=None, gpa_scale=None, minimum_percentage=None,
        sources=[NS(id=i, source_title=r["university"] + " official admission requirements",
                    source_url=r["url"], verified_date=date(2026, 12, 6),
                    evidence_text=r["evidence"], admission_cycle=None)],
        subject_requirements=[],
    )
    fields.update(r["aggregate"])
    for j, (subject, criteria) in enumerate(r["subjects"].items(), 1):
        values = dict(id=i*10+j, subject=subject, requirement_level="required",
                      minimum_grade=None, minimum_years=None, minimum_course_level=None)
        values.update(criteria)
        fields["subject_requirements"].append(NS(**values))
    return NS(**fields)


class Query:
    def __init__(self, rows):
        self.rows = rows
    def options(self, *args):
        return self
    def filter(self, *args):
        return self
    def join(self, *args):
        return self
    def order_by(self, *args):
        return self
    def all(self):
        return self.rows
    def first(self):
        return self.rows[0] if self.rows else None


class FixtureSession:
    """No SQL is executed. Only known, controlled rows can be returned."""
    def __init__(self, service, programs, profile):
        self.tables = {
            service.StudentPreference: [],
            service.AcademicCredential: [NS(results=profile_results(profile))],
            service.Program: programs,
        }
    def query(self, model):
        if model not in self.tables:
            raise AssertionError(f"Unexpected fixture query: {model}")
        return Query(self.tables[model])


def student_for(profile, i):
    return NS(id=-1000-i, student_index=f"EVAL-{profile['student_id']}",
              country=profile["country"])


def dump(response):
    return response.model_dump(mode="json")


def write_json(name, value):
    (OUT / name).write_text(json.dumps(value, indent=2, ensure_ascii=False),
                            encoding="utf-8")


def run_controlled(service, groups):
    rows, responses, profile_checks = [], [], []
    priority = {S: 0, U: 1, N: 2}
    for index, (student_id, cases) in enumerate(sorted(groups.items()), 1):
        profile = cases[0]["student"]
        programs, requirements, expected = [], {}, {}
        for i, case in enumerate(cases, 1):
            r = case["requirement"]
            university = service.University(id=i, name=r["university"],
                                            country="United States")
            program = service.Program(id=i, name="Computer Science",
                                      university_id=i, university=university)
            programs.append(program)
            requirements[i] = make_requirement(case, i)
            expected[i] = case

        def retrieve(db, university_id, program_id, applicant_country, credential_type):
            assert applicant_country == "Nigeria" and credential_type == "WAEC"
            assert university_id == program_id
            return [requirements[program_id]]

        db = FixtureSession(service, programs, profile)
        with patch.object(service, "get_verified_requirements", side_effect=retrieve):
            response = service.generate_recommendations(
                db=db, student=student_for(profile, index),
                intended_major="Computer Science", use_ai=False,
            )
        payload = dump(response)
        responses.append({"student_id": student_id, "response": payload})
        returned = {r.program_id: r for r in response.recommendations}
        ranks = [priority[r.evaluated_requirements_status] for r in response.recommendations]
        checks = {
            "student_id": student_id,
            "all_expected_programs_returned": set(returned) == set(expected),
            "no_duplicate_programs": len(returned) == len(response.recommendations),
            "count_consistent": response.total_recommendations == len(response.recommendations),
            "status_ranking_correct": ranks == sorted(ranks),
            "major_correct": all(r.program_name == "Computer Science" for r in response.recommendations),
        }
        profile_checks.append(checks)
        for i, case in expected.items():
            r = returned.get(i)
            actual = r.evaluated_requirements_status if r else None
            assessments = (list(r.subject_assessments) + list(r.aggregate_assessments)) if r else []
            source_ok = bool(assessments) and all(
                any(str(src.url) == case["requirement"]["url"] for src in a.sources)
                for a in assessments
            )
            # Independent academic-status expectation given deliberately partial requirements.
            gold_academic = N if case["gold"] == N else U
            academic = r.academic_status if r else None
            row = dict(case_id=case["case_id"], student_id=student_id,
                       university=case["requirement"]["university"],
                       gold=case["gold"], actual=actual, criterion_correct=actual == case["gold"],
                       gold_academic=gold_academic, actual_academic=academic,
                       academic_correct=academic == gold_academic,
                       source_preserved=source_ok,
                       no_admission_overclaim=bool(r and r.requirements_complete is False and academic != S),
                       gold_reason=case["gold_reason"])
            rows.append(row)
            print(f'{row["case_id"]:12} gold={row["gold"]:14} actual={str(actual):14} '
                  f'source={source_ok} {"PASS" if row["criterion_correct"] else "MISMATCH"}')
    write_json("controlled_responses.json", responses)
    write_json("controlled_profile_checks.json", profile_checks)
    with (OUT / "controlled_case_results.csv").open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    summary = {"scope": "Controlled production service integration; database I/O replaced; AI and discovery disabled",
               "profiles": len(groups), "cases": len(rows)}
    for key in ("criterion_correct", "academic_correct", "source_preserved", "no_admission_overclaim"):
        summary[key] = sum(r[key] for r in rows)
    summary["profiles_passing_structural_checks"] = sum(
        all(v for k,v in x.items() if k != "student_id") for x in profile_checks)
    write_json("controlled_summary.json", summary)
    print(json.dumps(summary, indent=2))


def run_live(service, groups):
    """Actual DB retrieval, graph, ranking and serialization; synthetic grade input.

    Not scored as criterion accuracy: live requirements may differ from the
    intentionally restricted benchmark. Preserve all details for later review.
    """
    from app.database import SessionLocal
    responses = []
    for index, (student_id, cases) in enumerate(sorted(groups.items()), 1):
        profile = cases[0]["student"]
        db = SessionLocal()
        try:
            results = {r.subject.casefold(): r for r in profile_results(profile)}
            with patch.object(service, "get_student_waec_results", return_value=results):
                response = service.generate_recommendations(
                    db=db, student=student_for(profile, index),
                    intended_major="Computer Science", use_ai=False)
            responses.append({"student_id": student_id, "student": profile,
                              "response": dump(response)})
            print(student_id, "returned", response.total_recommendations)
        finally:
            db.rollback()
            db.close()
        write_json("live_db_responses.json", responses)
    print("Live DB capture complete; independently review returned criteria before scoring.")


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--live-db", action="store_true")
    args = p.parse_args()
    from app.services import recommendation_service as service
    OUT.mkdir(exist_ok=True)
    groups = defaultdict(list)
    for case in load_cases():
        groups[case["student"]["student_id"]].append(case)
    assert len(groups) == 6 and sum(map(len, groups.values())) == 30
    if args.live_db:
        run_live(service, groups)
    else:
        run_controlled(service, groups)
    print("Saved:", OUT)


if __name__ == "__main__":
    main()
