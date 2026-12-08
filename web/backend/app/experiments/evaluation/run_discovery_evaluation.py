"""Evaluate the existing university discovery agent across ten majors.
Place beside run_comparison.py. Run as a module from web/backend.
No admission/financial assessments or production code changes.
"""
import argparse
import ast
import csv
import importlib
import json
import logging
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent
APP = ROOT.parents[1]
OUT = ROOT / "discovery_results"
MAJORS = [
    "Computer Engineering", "Chemistry", "Biology",
    "Computer Science", "Psychology", "Mechanical Engineering",
    "Accounting", "Nursing", "Economics", "Political Science",
]
TARGET = 3

def resolve_agent(explicit):
    if explicit:
        return importlib.import_module(explicit)
    matches = []
    for path in APP.rglob("*.py"):
        if "experiments" in path.relative_to(APP).parts:
            continue
        try:
            tree = ast.parse(path.read_text(encoding="utf-8-sig"))
        except (SyntaxError, UnicodeError):
            continue
        names = {n.name for n in tree.body if isinstance(n, ast.FunctionDef)}
        if {"discover_universities", "generate_candidates", "validate_candidates", "collect_sources"} <= names:
            matches.append(".".join(path.relative_to(APP.parent).with_suffix("").parts))
    if len(matches) != 1:
        raise SystemExit(f"Discovery modules found: {matches}. Specify --module app.ai.agents.YOUR_MODULE")
    return importlib.import_module(matches[0])

def save(path, data):
    tmp = path.with_suffix(path.suffix + ".tmp")
    tmp.write_text(json.dumps(data, indent=2, ensure_ascii=False, default=str), encoding="utf-8")
    for attempt in range(10):
        try:
            tmp.replace(path)
            return
        except PermissionError:
            if attempt == 9:
                raise
            time.sleep(1)

def dump(items):
    return [item.model_dump(mode="json") for item in items]

def key(item):
    return (item["university_name"].strip().casefold(), item["matched_major"].strip().casefold(),
            item["program_source_url"].strip(), item["evidence_text"].strip())

class LogCapture(logging.Handler):
    def __init__(self):
        super().__init__()
        self.events = []
    def emit(self, record):
        self.events.append(self.format(record))

def evaluate(agent, major, delay, throttle):
    record = {"major": major, "target": TARGET, "sources": {}, "generation_batches": [],
              "validation_batches": [], "returned": [], "error": None, "logs": []}
    collect, generate, validate, text = (agent.collect_sources, agent.generate_candidates,
                                         agent.validate_candidates, agent.generate_text)
    logger = logging.getLogger(agent.__name__)
    capture = LogCapture()
    logger.addHandler(capture)
    def collect_wrapper(*args, **kwargs):
        sources = collect(*args, **kwargs)
        record["sources"].update(sources)
        return sources
    def generate_wrapper(*args, **kwargs):
        result = generate(*args, **kwargs)
        record["generation_batches"].append({"recovery": kwargs.get("recovery_feedback") is not None,
                                               "candidates": dump(result)})
        return result
    def validate_wrapper(*args, **kwargs):
        candidates = kwargs["candidates"] if "candidates" in kwargs else args[0]
        accepted = validate(*args, **kwargs)
        record["validation_batches"].append({"input": dump(candidates), "accepted": dump(accepted)})
        return accepted
    def text_wrapper(*args, **kwargs):
        if throttle[0] is not None:
            time.sleep(max(0, delay - (time.monotonic() - throttle[0])))
        try:
            return text(*args, **kwargs)
        finally:
            throttle[0] = time.monotonic()
    agent.collect_sources, agent.generate_candidates = collect_wrapper, generate_wrapper
    agent.validate_candidates, agent.generate_text = validate_wrapper, text_wrapper
    start = time.perf_counter()
    try:
        result = agent.discover_universities(intended_majors=[major], preferred_regions=[], max_universities=TARGET)
        record["returned"] = dump(result)
    except Exception as exc:
        record["error"] = f"{type(exc).__name__}: {exc}"
    finally:
        agent.collect_sources, agent.generate_candidates = collect, generate
        agent.validate_candidates, agent.generate_text = validate, text
        logger.removeHandler(capture)
    record["seconds_including_throttle"] = round(time.perf_counter() - start, 3)
    record["logs"] = capture.events
    # Exact unique candidate identities: distinct proposed evidence variants are
    # counted separately; repeated recovery outputs are not double counted.
    raw = {key(c) for b in record["generation_batches"] for c in b["candidates"]}
    accepted = {key(c) for b in record["validation_batches"] for c in b["accepted"]}
    record["raw_unique_candidates"] = len(raw)
    record["internally_validated_candidates"] = len(raw & accepted)
    record["returned_count"] = len(record["returned"])
    record["source_count"] = len(record["sources"])
    record["parse_failure"] = any("Unable to parse university discovery response" in x for x in record["logs"])
    return record

def export(records):
    fields = ["major", "target", "source_count", "raw_unique_candidates",
              "internally_validated_candidates", "returned_count", "parse_failure",
              "seconds_including_throttle", "error"]
    print("\nDISCOVERY EVALUATION — internal checks, NOT independent precision")
    print(f"{'Major':24} {'Sources':>7} {'Raw':>5} {'Validated':>10} {'Returned':>9}")
    for r in records:
        print(f"{r['major']:24} {r['source_count']:7} {r['raw_unique_candidates']:5} "
              f"{r['internally_validated_candidates']:10} {r['returned_count']:9}")
    print(f"Majors attempted: {len(records)}/{len(MAJORS)}")
    print(f"Returned programs: {sum(r['returned_count'] for r in records)}/{len(MAJORS)*TARGET} planned")
    print(f"Majors reaching target: {sum(r['returned_count'] >= TARGET for r in records)}/{len(MAJORS)}")
    print(f"Operational errors: {sum(bool(r['error']) for r in records)}")
    print(f"Parse failure in at least one generation: {sum(r['parse_failure'] for r in records)}")
    with (OUT / "discovery_summary.csv").open("w", newline="", encoding="utf-8-sig") as f:
        w = csv.DictWriter(f, fieldnames=fields, extrasaction="ignore")
        w.writeheader()
        w.writerows(records)
    # Independent audit sheet. Never silently equate internal acceptance with truth.
    audit_fields = ["major", "university_name", "program_name", "country", "state",
                    "official_domain", "program_source_url", "evidence_text",
                    "independently_verified", "independent_source_url", "review_notes"]
    with (OUT / "discovery_audit.csv").open("w", newline="", encoding="utf-8-sig") as f:
        w = csv.DictWriter(f, fieldnames=audit_fields, extrasaction="ignore")
        w.writeheader()
        for r in records:
            for c in r["returned"]:
                w.writerow({"major": r["major"], **c})
    print(f"Saved: {OUT}")

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--module", help="Optional full dotted import path of discovery agent")
    p.add_argument("--delay", type=float, default=30, help="Seconds between model calls")
    p.add_argument("--retry-errors", action="store_true", help="Retry majors with operational errors")
    p.add_argument("--major", choices=MAJORS, help="Run one major only if desired")
    p.add_argument("--dry-run", action="store_true", help="Resolve agent only; no calls")
    args = p.parse_args()
    agent = resolve_agent(args.module)
    print("Using production agent:", agent.__name__)
    print("Discovery model:", agent.DISCOVERY_MODEL)
    if args.dry_run:
        print("No model or search calls made.")
        return
    OUT.mkdir(exist_ok=True)
    path = OUT / "discovery_predictions.json"
    manifest = {"model": agent.DISCOVERY_MODEL, "agent": agent.__name__, "majors": MAJORS, "target": TARGET, "preferred_regions": []}
    manifest_path = OUT / "manifest.json"
    if manifest_path.exists() and json.loads(manifest_path.read_text(encoding="utf-8")) != manifest:
        raise SystemExit("Existing output has different model or settings. Preserve it and use a new directory.")
    save(manifest_path, manifest)
    rows = {r["major"]:r for r in json.loads(path.read_text(encoding="utf-8"))} if path.exists() else {}
    throttle = [None]
    try:
        for major in ([args.major] if args.major else MAJORS):
            if major in rows and not (args.retry_errors and rows[major]["error"]):
                continue
            print(f"\nEvaluating {major}", flush=True)
            r = evaluate(agent, major, max(0, args.delay), throttle)
            rows[major] = r
            save(path, list(rows.values()))
            print(f"{major}: {r['raw_unique_candidates']} candidates, {r['internally_validated_candidates']} internally validated, {r['returned_count']} returned.", flush=True)
            if r["error"]:
                print("Error:", r["error"], flush=True)
                # Continue to other majors rather than discard saved work.
    finally:
        export([rows[m] for m in MAJORS if m in rows])

if __name__ == "__main__":
    main()
