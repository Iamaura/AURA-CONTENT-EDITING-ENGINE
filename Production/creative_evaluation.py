"""Division 06 study diagnostics. Read-only; does not grant creative or technical approval."""
from collections import Counter
import argparse
import hashlib
import json
from pathlib import Path
import re

HERE = Path(__file__).resolve().parent
CATALOG = HERE / "verification/division06/curriculum.json"


def need(condition, message):
    if not condition:
        raise ValueError(message)


def token(value):
    need(isinstance(value, str) and re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_.:-]{0,127}", value),
         "invalid or missing study identifier")
    return value


def digest(value):
    need(isinstance(value, str) and re.fullmatch(r"[0-9a-f]{64}", value), "expected SHA-256")
    return value


def canonical(data):
    return hashlib.sha256(json.dumps(data, sort_keys=True, separators=(",", ":"), allow_nan=False).encode()).hexdigest()


def distinct(values):
    values = [token(v) for v in values]
    need(len(values) == len(set(values)), "duplicate study identifier")
    return set(values)


def ratio(n, d):
    return n / d if d else None


def result(kind, **data):
    return dict(study=kind, **data, qualification="unassessed", approval="not_granted",
                evidence_limit="Calculations on submitted records only; verify custody, observation, authorship and scope separately.")


def catalog():
    data = json.loads(CATALOG.read_text(encoding="utf-8"))
    matrix = json.loads((HERE / "verification/acceptance-matrix.json").read_text(encoding="utf-8"))
    spec = json.loads((HERE / "verification/qualification.json").read_text(encoding="utf-8"))
    cases = {c["id"] for i in matrix["initiatives"] for c in i["tests"]}
    need(len(distinct(p["id"] for p in data["programs"])) == 12, "missing research program")
    agents = distinct(x["id"] for x in data["exams"])
    need(agents == {x for x in spec["required"] if x.startswith("agent:")}, "agent examination coverage changed")
    for row in data["programs"] + data["exams"]:
        need(row["cases"] and set(row["cases"]) <= cases, "unregistered case")
        need(all(isinstance(row[k], str) and row[k].strip() for k in ("exercise", "evidence", "reject")),
             "incomplete examination")
    return result("curriculum", programs=data["programs"], exams=data["exams"])


def annotations(rows, frames):
    need(isinstance(rows, list), "annotations must be a list")
    items = []
    for row in rows:
        frame, kind = row["frame"], token(row["kind"])
        need(type(frame) is int and 0 <= frame < frames, "annotation outside picture")
        items.append((kind, frame))
    need(len(items) == len(set(items)), "duplicate annotation")
    return items


def match_annotations(truth, observations, tolerance):
    """One-to-one maximum matching for sorted single-frame points per defect class."""
    matches = 0
    for kind in {k for k, _ in truth + observations}:
        a = sorted(f for k, f in truth if k == kind)
        b = sorted(f for k, f in observations if k == kind)
        i = j = 0
        while i < len(a) and j < len(b):
            if abs(a[i] - b[j]) <= tolerance:
                matches += 1
                i += 1
                j += 1
            elif a[i] < b[j]:
                i += 1
            else:
                j += 1
    return matches


def critic(data):
    """Detection and false-alarm counts. Ground truth is supplied by a custodian, not inferred."""
    tol = data["tolerance_frames"]
    need(type(tol) is int and 0 <= tol <= 120, "freeze a nonnegative frame tolerance, at most 120")
    rows = data["cases"]
    distinct(r["case_id"] for r in rows)
    need(rows, "empty critic study")
    tp = fp = fn = clean = clean_flagged = 0
    for row in rows:
        frames = row["frames"]
        need(type(frames) is int and frames > 0, "positive frame count required")
        digest(row["artifact_sha256"])
        truth = annotations(row["known"], frames)
        observed = annotations(row["observed"], frames)
        matched = match_annotations(truth, observed, tol)
        tp += matched
        fp += len(observed) - matched
        fn += len(truth) - matched
        if not truth:
            clean += 1
            clean_flagged += bool(observed)
    need(tp + fn > 0 and clean > 0, "include defective and clean controls")
    return result("critic", cases=len(rows), tolerance_frames=tol, true_positive=tp,
                  false_positive=fp, false_negative=fn, precision=ratio(tp, tp+fp),
                  recall=ratio(tp, tp+fn), clean_cases=clean, clean_flagged=clean_flagged,
                  clean_false_alarm_rate=ratio(clean_flagged, clean))


def order(data):
    """Compare matched repeated screenings without treating agreement as proof of independence."""
    rows = data["pairs"]
    need(rows, "empty order study")
    distinct(r["pair_id"] for r in rows)
    seen = set()
    outcomes = Counter()
    for row in rows:
        token(row["reviewer_id"])
        identities = [digest(row[k]) for k in ("champion_sha256", "candidate_sha256")]
        need(len(set(identities)) == 2, "identical render pair")
        votes = row["votes"]
        need(len(votes) == 2 and {v["candidate_label"] for v in votes} == {"A", "B"},
             "counterbalance the exact pair")
        normalized = []
        for v in votes:
            run = token(v["run_id"])
            need(run not in seen, "reused review run")
            seen.add(run)
            need(v["preference"] in ("A", "B", "tie"), "invalid preference")
            normalized.append("tie" if v["preference"] == "tie" else
                              "candidate" if v["preference"] == v["candidate_label"] else "champion")
        outcomes["consistent" if normalized[0] == normalized[1] else "changed"] += 1
        outcomes["tie_in_either"] += "tie" in normalized
    return result("order", pairs=len(rows), consistent=outcomes["consistent"],
                  changed=outcomes["changed"], tie_in_either=outcomes["tie_in_either"],
                  disagreement_rate=ratio(outcomes["changed"], len(rows)))


def retrieval(data):
    """Compute ranked retrieval of curator-labeled relevant records, including prohibited hits."""
    rows = data["queries"]
    k = data["k"]
    need(type(k) is int and 1 <= k <= 1000 and rows, "positive k and queries required")
    distinct(q["query_id"] for q in rows)
    precisions, recalls = [], []
    prohibited_hits = empty = 0
    for q in rows:
        relevant = distinct(q["relevant"])
        prohibited = distinct(q["prohibited"])
        need(not relevant & prohibited, "contradictory retrieval labels")
        distinct(q["ranked"])
        selected = set(q["ranked"][:k])
        hits = len(relevant & selected)
        prohibited_hits += len(prohibited & selected)
        precisions.append(hits / k)
        if relevant:
            recalls.append(hits / len(relevant))
        else:
            empty += 1
    need(recalls, "include queries with relevant lessons")
    return result("retrieval", queries=len(rows), k=k, macro_precision_at_k=sum(precisions)/len(precisions),
                  macro_recall_at_k=sum(recalls)/len(recalls), zero_relevant_queries=empty,
                  prohibited_hits=prohibited_hits)


def splits(data):
    """Reject declared same-take families and identical source digests across partitions."""
    rows = data["cases"]
    distinct(r["case_id"] for r in rows)
    partitions, families, sources = set(), {}, {}
    for row in rows:
        part = row["partition"]
        need(part in ("development", "calibration", "holdout"), "unknown partition")
        partitions.add(part)
        family, src = token(row["take_family"]), digest(row["source_sha256"])
        need(families.setdefault(family, part) == part, "take-family leakage")
        need(sources.setdefault(src, part) == part, "source digest leakage")
    need(partitions == {"development", "calibration", "holdout"}, "all three partitions required")
    return result("splits", cases=len(rows), partitions=sorted(partitions), distinct_families=len(families),
                  declared_leakage=False)


def controls(data):
    """Compare current control manifests against a custodian-retained pre-render commitment."""
    plan = data["plan"]
    need(digest(data["frozen_plan_sha256"]) == canonical(plan), "changed frozen plan")
    token(plan["run_id"])
    need(isinstance(plan["hypothesis"], str) and plan["hypothesis"].strip(), "missing hypothesis")
    token(plan["target"])
    need(digest(plan["implementation_sha256"]) == digest(data["candidate_implementation_sha256"]),
         "changed implementation commitment")
    fixed = plan["fixed"]
    required = {"source_sha256", "audio_sha256", "clock", "duration_frames", "raster", "color_pipeline"}
    need(isinstance(fixed, dict) and required <= fixed.keys(), "incomplete fixed controls")
    digest(fixed["source_sha256"])
    digest(fixed["audio_sha256"])
    need(all(isinstance(fixed[k], str) and fixed[k].strip() for k in ("clock", "raster", "color_pipeline")),
         "missing control descriptor")
    need(type(fixed["duration_frames"]) is int and fixed["duration_frames"] > 0, "invalid duration")
    need(data["champion_controls"] == fixed and data["candidate_controls"] == fixed,
         "changed control manifest")
    need(digest(data["champion_sha256"]) != digest(data["candidate_sha256"]), "identical artifact")
    return result("controls", matched_controls=len(fixed), frozen_plan_sha256=canonical(plan))


STUDIES = {"critic": critic, "order": order, "retrieval": retrieval, "splits": splits, "controls": controls}


def main(argv):
    p = argparse.ArgumentParser(description=__doc__)
    s = p.add_subparsers(dest="mode", required=True)
    s.add_parser("catalog")
    for name in STUDIES:
        s.add_parser(name).add_argument("input", type=Path)
    a = p.parse_args(argv)
    out = catalog() if a.mode == "catalog" else STUDIES[a.mode](json.loads(a.input.read_text(encoding="utf-8")))
    print(json.dumps(out, indent=2, allow_nan=False))
    return 0
