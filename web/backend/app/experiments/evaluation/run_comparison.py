"""Senior Seminar: criterion-level academic matching benchmark, v1.

Place in app/experiments/evaluation/ beside student_profiles.json.
Run with --dry-run first; --pilot runs 12 paired cases; --all runs 30.
No database writes. Labels are manually assigned before any model call.
"""
import argparse
import csv
import hashlib
import json
import statistics
import time
from collections import Counter
from pathlib import Path
from types import SimpleNamespace

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "results"
PROGRAM = "Computer Science"
STATUSES = ("SATISFIED", "NOT_SATISFIED", "UNKNOWN")
METHODS = ("baseline", "grounded", "gvr", "deterministic")
S, N, U = STATUSES

# One explicitly bounded criterion (or group) per university, not full eligibility.
# Evidence is a paraphrased snapshot of official pages accessed 2026-12-06.
REQUIREMENTS = {
    "WKU": {
        "university": "Western Kentucky University",
        "scope": "Number of qualifying WASSCE credits only",
        "evidence": "Nigeria first-year applicants need at least five WASSCE subjects graded A1 through C6. The separate 75% secondary average is outside this criterion.",
        "url": "https://www.wku.edu/international/documents/nigeria.pdf",
        "program_url": "https://catalog.wku.edu/undergraduate/science-engineering/engineering-applied-sciences/computer-science-bs/",
        "aggregate": {"minimum_credit_count": 5, "minimum_credit_grade": "C6"},
        "subjects": {},
    },
    "AND": {
        "university": "Andrews University",
        "scope": "WASSCE passing-subject count and required English and Mathematics passes only",
        "evidence": "Nigeria applicants need five passing subjects, including English and Mathematics. Its WASSCE grade table treats D7 and E8 as passes and F9 as failure. The separate GPA threshold of 2.50 is outside this criterion.",
        "url": "https://www.andrews.edu/services/international/ugcountryreqs/africa-ug.html",
        "program_url": "https://www.andrews.edu/cp/computing/computer_science/",
        "aggregate": {"minimum_credit_count": 5, "minimum_credit_grade": "E8"},
        "subjects": {"English Language": {"minimum_grade": "E8"}, "Mathematics": {"minimum_grade": "E8"}},
    },
    "TXST": {
        "university": "Texas State University",
        "scope": "Whether WASSCE Mathematics passes the required-subject criterion only",
        "evidence": "The Nigeria WASSCE route requires five passing subjects including mathematics, science and English. F9 is a failing grade. Assess only the Mathematics pass; other subjects and the separate transcript GPA requirement are outside this criterion.",
        "url": "https://www.admissions.txst.edu/future-students/international/secondary-credentials/list-by-country/nigeria.html",
        "program_url": "https://www.rrc.txst.edu/academics/undergraduate-programs/computer-science-rrc.html",
        # Passing-grades convention corroborated by Andrews' published WAEC table.
        "grade_scale_url": "https://www.andrews.edu/services/international/ugcountryreqs/africa-ug.html",
        "aggregate": {},
        "subjects": {"Mathematics": {"minimum_grade": "E8"}},
    },
    "UIUC": {
        "university": "University of Illinois Urbana-Champaign",
        "scope": "Mathematics coursework duration and course level only",
        "evidence": "Grainger engineering majors require at least 3.5 years of math, with coursework reaching trigonometry or a higher level. A WAEC letter grade alone does not document those two facts.",
        "url": "https://www.admissions.illinois.edu/first-year-requirements/",
        "program_url": "https://grainger.illinois.edu/academics/undergraduate/majors-and-minors/computer-science",
        "aggregate": {},
        "subjects": {"Mathematics": {"minimum_years": 3.5, "minimum_course_level": "Trigonometry or higher"}},
    },
    "WVU": {
        "university": "West Virginia University",
        "scope": "General first-year university-converted GPA only",
        "evidence": "For Nigerians, WVU's general freshman admission threshold is a university-converted GPA of 2.5 on a 4-point scale. WVU performs the conversion. Major-specific criteria are outside this scope.",
        "url": "https://www.wvu.edu/admissions/undergraduate/how-to-apply/international-students/admission-requirements-for-international-students/nigeria/",
        "program_url": "https://www.wvu.edu/academics/programs/computer-science-bscs/",
        "aggregate": {"minimum_gpa": 2.5, "gpa_scale": 4.0},
        "subjects": {},
    },
}

# Independent, preassigned labels in profile order S01--S06.
# Never passed to the prediction functions.
GOLD = {
    "WKU": [S, S, N, S, S, U],
    "AND": [S, S, N, U, S, U],
    "TXST": [S, S, N, U, S, S],
    "UIUC": [U, U, U, U, U, U],
    "WVU": [U, U, U, U, U, U],
}
# Counts/manual reasons for auditing the gold labels.
GOLD_REASONS = {
    "WKU": ["8 credits", "5 credits exactly", "2 credits on complete record", "6 documented credits", "7 credits", "1 documented credit; incomplete record"],
    "AND": ["8 passes including Math and English", "8 passes including Math and English", "Mathematics F9", "Mathematics missing", "7 passes including Math and English", "English and further passes missing"],
    "TXST": ["Math A1", "Math C6", "Math F9", "Math missing", "Math B2", "Math A1"],
    "UIUC": ["Neither coursework duration nor level documented"] * 6,
    "WVU": ["No confirmed converted GPA supplied"] * 6,
}
PILOT = [
    ("WKU", 0), ("WKU", 1), ("WKU", 2), ("WKU", 5),
    ("AND", 0), ("AND", 2), ("AND", 3),
    ("TXST", 2), ("TXST", 5),
    ("UIUC", 0), ("UIUC", 5), ("WVU", 0),
]

def load_cases():
    profiles = json.loads((ROOT / "student_profiles.json").read_text(encoding="utf-8-sig"))
    profiles.sort(key=lambda p: p["student_id"])
    assert [p["student_id"] for p in profiles] == [f"S{i:02d}" for i in range(1, 7)]
    subjects = ["Mathematics", "English Language", "Physics", "Chemistry", "Biology", "Economics", "Geography", "Civic Education"]
    expected = [
        ["A1", "A1", "B2", "B2", "A1", "B2", "B3", "A1"],
        ["C6", "C6", "C6", "C6", "C6", "D7", "E8", "D7"],
        ["F9", "D7", "E8", "D7", "F9", "E8", "C6", "C5"],
        [None, "B2", "B3", "B2", "A1", "B3", "B2", None],
        ["B2", "C4", "F9", "B3", "C5", "B2", "B3", "A1"],
        ["A1", None, None, None, None, None, None, None],
    ]
    for p, grades, complete in zip(profiles, expected, [True, True, True, False, True, False]):
        assert p["academic_results"] == {k:v for k,v in zip(subjects, grades) if v is not None}, f"Profile {p['student_id']} changed; relabel before running."
        assert p["record_complete"] is complete and p["country"] == "Nigeria" and p["credential_type"] == "WAEC"
    ordered = PILOT + [(u,i) for u in REQUIREMENTS for i in range(6) if (u,i) not in PILOT]
    return [{"case_id": f"{u}-{profiles[i]['student_id']}", "student": profiles[i],
             "requirement": REQUIREMENTS[u], "gold": GOLD[u][i], "gold_reason": GOLD_REASONS[u][i]}
            for u,i in ordered]

def student_lines(case):
    p = case["student"]
    return [f"{k}: {v}" for k,v in p["academic_results"].items()] + [
        f"WAEC results record complete: {'yes' if p['record_complete'] else 'no'}",
        "No coursework duration, course level or university-converted GPA supplied.",
        f"Assessment scope (only): {case['requirement']['scope']}.",
    ]

def deterministic(case):
    from app.services.admission_matcher import match_subject_requirement
    from app.services.aggregate_matcher import evaluate_aggregate_requirements
    req = case["requirement"]
    grades = {k: SimpleNamespace(grade=v) for k,v in case["student"]["academic_results"].items()}
    checks = []
    if req["aggregate"]:
        args = dict(credential_type="WAEC", minimum_credit_count=None, minimum_credit_grade=None,
                    minimum_gpa=None, gpa_scale=None, minimum_percentage=None)
        args.update(req["aggregate"])
        checks.extend(evaluate_aggregate_requirements(SimpleNamespace(**args), grades))
    for subject, fields in req["subjects"].items():
        args = dict(subject=subject, minimum_grade=None, minimum_years=None, minimum_course_level=None)
        args.update(fields)
        checks.append(match_subject_requirement(grades.get(subject), SimpleNamespace(**args)))
    statuses = [c["status"] for c in checks]
    if not all(s in STATUSES for s in statuses):
        raise ValueError(f"Unexpected matcher statuses: {statuses}")
    status = N if N in statuses else U if not statuses or U in statuses else S
    reason = " ".join(str(c.get("reason", "")) for c in checks)
    return status, f"Evaluation Status: {status}\nExplanation: {reason}"

def llm_prompt(case, grounded):
    req = case["requirement"]
    details = "\n".join(student_lines(case))
    evidence = f"Official evidence:\n{req['evidence']}\nSource: {req['url']}\nUse only that evidence." if grounded else "Use your existing knowledge; no retrieved evidence is provided."
    return f"""Assess a Nigerian WAEC applicant to {req['university']}, undergraduate {PROGRAM}.
Student information:
{details}
{evidence}
Assess ONLY the specified scope, not full admission eligibility. Do not invent conversions or imply guaranteed admission.
SATISFIED means the assessed criterion is met.
NOT_SATISFIED means at least one assessed requirement is demonstrably unmet.
UNKNOWN means there is insufficient information.
Return exactly one status line and a brief explanation:
Evaluation Status: SATISFIED or NOT_SATISFIED or UNKNOWN (choose one)
Explanation: ..."""

def write_json(path, data):
    tmp = path.with_suffix(path.suffix + ".tmp")

    tmp.write_text(
        json.dumps(data, indent=2, ensure_ascii=False),
        encoding="utf-8",
    )

    for attempt in range(10):
        try:
            tmp.replace(path)
            return

        except PermissionError:
            if attempt == 9:
                raise

            time.sleep(1)

def summarize(rows, cases):
    print("\nCOMPARATIVE RESULTS (criterion-level accuracy; not admission decisions)")
    print(f"{'Method':<15} {'Correct':>7} {'Planned':>7} {'Accuracy':>10} {'Errors':>7} {'Sec avg':>9}")
    summary = []
    for method in METHODS:
        selected = [r for r in rows if r["method"] == method]
        valid = sum(r.get("prediction") in STATUSES for r in selected)
        correct = sum(r.get("prediction") == r["gold"] for r in selected)
        errors = sum(bool(r.get("error")) for r in selected)
        times = [r["seconds"] for r in selected if r.get("seconds") is not None]
        avg = round(statistics.mean(times), 3) if times else None
        unk = [r for r in selected if r["gold"] == U]
        metrics = dict(method=method, planned=len(cases), attempted=len(selected), valid=valid, correct=correct,
                       accuracy=round(correct/len(cases),4), errors=errors,
                       invalid_format=sum(not r.get("error") and r.get("prediction") not in STATUSES for r in selected),
                       false_satisfied=sum(r.get("prediction") == S and r["gold"] != S for r in selected),
                       false_not_satisfied=sum(r.get("prediction") == N and r["gold"] != N for r in selected),
                       unknown_correct=sum(r.get("prediction") == U for r in unk),
                       unknown_planned=sum(c["gold"] == U for c in cases),
                       mean_seconds=avg, api_attempts=sum(r.get("api_attempts",0) for r in selected))
        summary.append(metrics)
        print(f"{method:<15} {correct:>7} {len(cases):>7} {metrics['accuracy']:>9.1%} {errors:>7} {str(avg):>9}")
    write_json(OUT / "summary.json", summary)
    with (OUT / "summary.csv").open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(summary[0]))
        writer.writeheader()
        writer.writerows(summary)
    # Manual review blank fields; status agreement is NOT claim verification.
    audit_fields = ["case_id", "method", "gold", "prediction", "source_url", "response", "unsupported_claim", "review_notes"]
    audit_path = OUT / "explanation_audit.csv"
    existing_audit = {}
    if audit_path.exists():
        with audit_path.open(encoding="utf-8-sig", newline="") as f:
            existing_audit = {(r["case_id"], r["method"], r["response"]): r for r in csv.DictReader(f)}
    with audit_path.open("w", newline="", encoding="utf-8-sig") as f:
        writer = csv.DictWriter(f, fieldnames=audit_fields)
        writer.writeheader()
        for r in rows:
            if r["method"] != "deterministic" and not r.get("error"):
                review = existing_audit.get((r["case_id"],r["method"],r.get("response","")), {})
                writer.writerow({k: r.get(k, review.get(k, "")) for k in audit_fields})
    print(f"Results saved under {OUT}")

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--dry-run", action="store_true")
    group.add_argument("--pilot", action="store_true")
    group.add_argument("--all", action="store_true")
    parser.add_argument("--retry-errors", action="store_true")
    parser.add_argument("--delay", type=float, default=2)
    args = parser.parse_args()
    cases = load_cases()
    OUT.mkdir(exist_ok=True)
    write_json(OUT / "benchmark_cases.json", cases)
    print(f"Ground truth: {dict(Counter(c['gold'] for c in cases))}")
    if args.dry_run:
        for case in cases:
            prediction, _ = deterministic(case)
            print(case["case_id"], "gold:", case["gold"], "matcher:", prediction)
        print("Dry run complete. No AI requests made.")
        return
    from app.ai import generation
    from app.ai.client import PROVIDER, MODEL
    from app.ai.verification import extract_assessment_status
    from app.ai.revision_loop import generate_verify_revise

    fingerprint = hashlib.sha256(json.dumps(cases, sort_keys=True).encode()).hexdigest()
    manifest = {"benchmark_version": 1, "case_hash": fingerprint, "provider": PROVIDER, "model": MODEL}
    manifest_path = OUT / "manifest.json"
    if manifest_path.exists() and json.loads(manifest_path.read_text()) != manifest:
        raise SystemExit("Existing results use another dataset/model. Preserve those results and use a new results directory.")
    write_json(manifest_path, manifest)
    path = OUT / "predictions.json"
    existing = json.loads(path.read_text(encoding="utf-8")) if path.exists() else []
    rows = {(r["case_id"],r["method"]):r for r in existing}
    chosen = cases if args.all else cases[:len(PILOT)]
    counter = [0]
    original = generation.request_generation
    def counted(*a, **kw):
        counter[0] += 1
        return original(*a, **kw)
    generation.request_generation = counted
    try:
        for case in chosen:
            cid = case["case_id"]
            req = case["requirement"]
            for method in METHODS:
                key = cid, method
                if key in rows and not (args.retry_errors and rows[key].get("error")):
                    continue
                start = time.perf_counter()
                before = counter[0]
                row = dict(case_id=cid, method=method, gold=case["gold"], prediction=None, source_url=req["url"], response="", error=None)
                try:
                    if method == "deterministic":
                        row["prediction"], row["response"] = deterministic(case)
                    elif method == "gvr":
                        grounded = rows.get((cid,"grounded"),{})
                        if grounded.get("error") or not grounded.get("response"):
                            raise RuntimeError("Grounded generation unavailable; cannot run paired revision.")
                        matcher_status, _ = deterministic(case)
                        result = generate_verify_revise(
                            student_country="Nigeria", credential_type="WAEC",
                            academic_results=student_lines(case),
                            university=req["university"], program=PROGRAM,
                            verified_requirements=f"Assess ONLY {req['scope']}. {req['evidence']} Source: {req['url']}",
                            expected_status=matcher_status, initial_assessment=grounded["response"])
                        row.update(response=result.final_response, prediction=extract_assessment_status(result.final_response),
                                   revisions=result.revisions, verified=result.verified, matcher_status=matcher_status,
                                   initial_response=result.initial_response, issues=result.issues)
                    else:
                        response = generation.generate_text(llm_prompt(case, method == "grounded"))
                        row.update(response=response, prediction=extract_assessment_status(response))
                except Exception as exc:
                    row["error"] = f"{type(exc).__name__}: {exc}"
                row["seconds"] = round(time.perf_counter()-start, 3)
                row["api_attempts"] = counter[0]-before
                # GVR starts with the previously evaluated grounded response. Charge
                # that generation's cost separately for end-to-end comparison.
                if method == "gvr" and rows.get((cid,"grounded")):
                    initial = rows[(cid,"grounded")]
                    row["revision_only_seconds"] = row["seconds"]
                    row["seconds"] += initial["seconds"]
                    row["revision_only_api_attempts"] = row["api_attempts"]
                    row["api_attempts"] += initial["api_attempts"]
                rows[key] = row
                write_json(path, list(rows.values()))
                print(f"{cid:12} {method:15} {row['prediction'] or 'NO_RESULT':15} gold={case['gold']} {row['seconds']:.2f}s", flush=True)
                if row["error"]:
                    print("  Error:", row["error"], flush=True)
                # Stop on persistent quota/service failures. Saved rows allow resuming.
                if row["error"] and any(x in row["error"].lower() for x in ("429","rate limit","quota","503","502","504")):
                    print("Paused after persistent API error. Resume with --retry-errors after limits recover.")
                    return
                if counter[0] > before and args.delay > 0:
                    time.sleep(args.delay)
    finally:
        generation.request_generation = original
        chosen_ids = {c["case_id"] for c in chosen}
        summarize([r for r in rows.values() if r["case_id"] in chosen_ids], chosen)

if __name__ == "__main__":
    main()
