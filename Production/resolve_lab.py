#!/usr/bin/env python3
"""Read-only Division 07 registry and actual-host evidence contract checker.

This verifies structure, references and declared evidence consistency; it does
not launch Resolve, discover license entitlement, inspect private logs, or
establish creative qualification. Missing evidence = not_run.
"""
import argparse
from collections import Counter
from datetime import datetime
import json
import math
from pathlib import Path
import re
import sys

HERE = Path(__file__).resolve().parent
LAB = HERE / "resolve"
CLASSES = {"documented_free", "studio_only", "host_check", "external_route", "aura_development"}
OUTCOMES = {"pass", "fail", "blocked", "not_applicable"}
METHODS = {"native", "manual", "external", "aura"}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def nonempty(value):
    return isinstance(value, str) and bool(value.strip())


def unique_object(pairs):
    obj = {}
    for key, value in pairs:
        require(key not in obj, f"duplicate JSON key: {key}")
        obj[key] = value
    return obj


def load(path):
    def bad_constant(value):
        raise ValueError(f"nonfinite JSON constant: {value}")
    with Path(path).open(encoding="utf-8") as file:
        return json.load(file, object_pairs_hook=unique_object, parse_constant=bad_constant)


def index(rows, name):
    require(isinstance(rows, list) and rows, f"{name}: nonempty array required")
    result = {}
    for row in rows:
        require(isinstance(row, dict) and nonempty(row.get("id")), f"{name}: missing ID")
        key = row["id"]
        require(key not in result, f"{name}: duplicate ID {key}")
        result[key] = row
    return result


def strings(row, fields, label):
    for field in fields:
        require(nonempty(row.get(field)), f"{label}: missing {field}")


def references(values, known, label, allow_empty=False):
    require(isinstance(values, list) and (allow_empty or values), f"{label}: invalid references")
    require(all(isinstance(key, str) and key in known for key in values), f"{label}: unknown reference")
    require(len(values) == len(set(values)), f"{label}: duplicate reference")


def verify_dag(benchmarks):
    active, done = set(), set()

    def visit(key):
        require(key not in active, f"benchmark dependency cycle at {key}")
        if key in done:
            return
        active.add(key)
        for dependency in benchmarks[key]["depends_on"]:
            visit(dependency)
        active.remove(key)
        done.add(key)
    for key in benchmarks:
        visit(key)


def read_registries(directory=LAB, verification=None):
    directory = Path(directory)
    if verification is None:
        verification = HERE / "verification" / "acceptance-matrix.json"
    data = {name: load(directory / (name + ".json")) for name in ("sources", "capabilities", "nodes", "benchmarks")}
    for name, value in data.items():
        require(isinstance(value, dict) and value.get("schema_version") == 1, f"{name}: unsupported schema")
    require(data["capabilities"].get("default_host_status") == "not_run", "capabilities: default must not_run")
    require(data["nodes"].get("default_host_status") == "not_run", "nodes: default must not_run")
    require(data["benchmarks"].get("default_status") == "not_run", "benchmarks: default must not_run")
    sources, caps, nodes, benchmarks = (index(data[name][name], name) for name in ("sources", "capabilities", "nodes", "benchmarks"))
    matrix = load(verification)
    existing_cases = {test["id"] for initiative in matrix["initiatives"] for test in initiative["tests"]}
    for key, row in sources.items():
        strings(row, ("title", "url", "scope"), key)
        require(row["url"].startswith("https://"), f"{key}: source URL must be HTTPS")
    for key, row in benchmarks.items():
        strings(row, ("title", "fixture", "acceptance", "negative_control"), key)
        require(row.get("priority") in {"P0", "P1", "P2"}, f"{key}: invalid priority")
        require(row.get("tier") in {"T3", "T4"}, f"{key}: invalid experiment tier")
        require(row.get("status") == "not_run", f"{key}: baseline cannot claim execution")
        references(row.get("depends_on"), benchmarks, key, allow_empty=True)
        references(row.get("verification_cases"), existing_cases, key)
    verify_dag(benchmarks)
    for key, row in caps.items():
        strings(row, ("page", "name", "route"), key)
        require(row.get("classification") in CLASSES, f"{key}: unknown capability classification")
        require(row.get("host_status") == "not_run", f"{key}: baseline cannot claim host result")
        references(row.get("source_ids"), sources, key)
        require(row.get("benchmark") in benchmarks, f"{key}: missing benchmark")
    for key, row in nodes.items():
        strings(row, ("family", "display_name", "input", "output", "principle", "fixture"), key)
        require(row.get("capability_id") in caps, f"{key}: missing capability")
        require(row.get("host_status") == "not_run", f"{key}: baseline cannot claim node result")
        references(row.get("source_ids"), sources, key)
        require(row.get("internal_id") is None or nonempty(row["internal_id"]), f"{key}: invalid internal ID")
    return {"sources": sources, "capabilities": caps, "nodes": nodes, "benchmarks": benchmarks}


def validate_evidence(record, registry):
    require(isinstance(record, dict) and record.get("schema_version") == 1, "unsupported evidence schema")
    require(record.get("record_type") == "actual_host", "actual_host record required")
    strings(record, ("run_id", "observed_at", "implementation_commit"), "host record")
    require(re.fullmatch(r"[0-9a-f]{40}", record["implementation_commit"]) is not None, "host record: full commit SHA required")
    try:
        when = datetime.fromisoformat(record["observed_at"].replace("Z", "+00:00"))
    except ValueError as error:
        raise ValueError("host record: invalid observed_at") from error
    require(when.tzinfo is not None, "host record: timestamp offset required")
    host = record.get("host")
    require(isinstance(host, dict) and host.get("edition") in {"Free", "Studio"}, "host: exact edition required")
    strings(host, ("version", "build", "distribution", "os", "gpu"), "host")
    memory = host.get("memory_gb")
    require(type(memory) in (int, float) and math.isfinite(memory) and memory > 0, "host: positive memory_gb required")
    rows = record.get("results")
    require(isinstance(rows, list), "host record: results must be array")
    seen = set()
    counts = {"capabilities": Counter(), "nodes": Counter()}
    for row in rows:
        require(isinstance(row, dict), "result: object required")
        strings(row, ("id", "target_type", "outcome", "method", "observed", "log_ref", "benchmark_id"), "result")
        kind, key = row["target_type"], row["id"]
        require(kind in {"capability", "node"}, "result: invalid target type")
        group = "capabilities" if kind == "capability" else "nodes"
        require(key in registry[group], f"result: unknown {kind} {key}")
        require((kind, key) not in seen, f"result: duplicate target {kind} {key}")
        seen.add((kind, key))
        require(row["outcome"] in OUTCOMES, f"{key}: invalid outcome")
        require(row["method"] in METHODS, f"{key}: invalid method")
        target = registry[group][key]
        cap = target if kind == "capability" else registry["capabilities"][target["capability_id"]]
        require(row["benchmark_id"] == cap["benchmark"], f"{key}: incorrect benchmark")
        if row["outcome"] == "pass":
            classification = cap["classification"]
            require(not (host["edition"] == "Free" and classification == "studio_only"), f"{key}: Studio-only capability cannot pass on Free")
            expected_methods = {"external"} if classification == "external_route" else {"aura"} if classification == "aura_development" else {"native", "manual"}
            require(row["method"] in expected_methods, f"{key}: pass method does not match route")
            if kind == "node":
                strings(row, ("internal_id",), key)
                if target["internal_id"] is not None:
                    require(row["internal_id"] == target["internal_id"], f"{key}: internal ID mismatch; revise registry using evidence")
        counts[group][row["outcome"]] += 1
    for name, outcomes in counts.items():
        outcomes["not_run"] = len(registry[name]) - sum(outcomes.values())
    return counts


def summary(registry, evidence=None):
    counts = validate_evidence(evidence, registry) if evidence is not None else {
        name: {"not_run": len(registry[name])} for name in ("capabilities", "nodes")
    }
    return {
        "scope": "declared host evidence consistency; not independently verified" if evidence is not None else "static research contract only; no host evidence",
        "recorded_host": {key: evidence["host"][key] for key in ("edition", "version", "build")} if evidence is not None else None,
        "capability_classes": dict(sorted(Counter(row["classification"] for row in registry["capabilities"].values()).items())),
        "sources": len(registry["sources"]),
        "benchmarks_planned": len(registry["benchmarks"]),
        "capability_outcomes": dict(sorted(counts["capabilities"].items())),
        "node_outcomes": dict(sorted(counts["nodes"].items())),
        "qualification": "not established by this checker"
    }


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("validate", help="validate public registry contracts and references")
    report = sub.add_parser("report", help="summarize without exposing private logs or paths")
    report.add_argument("--evidence", type=Path, help="existing private actual-host record (read only)")
    args = parser.parse_args(argv)
    try:
        registry = read_registries()
        if args.command == "validate":
            print("Valid research contracts; host and creative qualification not established.")
        else:
            print(json.dumps(summary(registry, load(args.evidence) if args.evidence else None), indent=2))
        return 0
    except (OSError, ValueError, KeyError, TypeError) as error:
        print(f"Division 07 validation failed: {error}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
