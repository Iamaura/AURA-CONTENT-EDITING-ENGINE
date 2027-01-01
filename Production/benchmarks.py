"""Versioned extensions to the original exam. Private inputs stay on the registered drive."""
import argparse
from datetime import datetime, timezone
from fractions import Fraction
import hashlib
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import av
import exam
import workspace


def catalog():
    lib = json.loads((HERE / "benchmark/library.v1.json").read_text())
    original = {c["id"]: c for c in exam.EXAM["challenges"]}
    rows = {}
    for slug, spec in lib["challenges"].items():
        old = original.get(slug, {})
        row = {**lib["defaults"], **spec, "benchmark_id": slug, "version": lib["version"],
               "baseline": old["tool"] if old else spec["baseline"],
               "expected_outcome": old["prove"] if old else spec["expected_outcome"],
               "references": old.get("references", []), "exam": bool(old),
               "hard_stops": exam.EXAM["hard_stops"], "scorecard": exam.EXAM["categories"]}
        row["skills"] = row["skills"] + [old["skill"] if old else row.pop("skill")]
        row["agents"] = sorted(set(row["agents"] + [row.pop("agent")]))
        rows[slug] = row
    if not original.keys() <= rows.keys():
        raise ValueError("Every original exam challenge needs an objective")
    return rows


def home():
    return workspace.safe_local("Private/Projects/effects-lab/06_Review/Benchmarks")


def local(path):
    """Only physical files in registered media or project folders. No path indirection."""
    p = Path(path)
    r = workspace.media_root()
    if p.resolve() != p or not any(p.is_relative_to(r / n) for n in ("Library", "Projects")):
        raise ValueError("Use absolute, non-symlink paths on the registered drive in Library or Projects")
    if not p.is_file() or not p.stat().st_size:
        raise ValueError("Missing or empty private input")
    return p


def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(",", ":")).encode()).hexdigest()


def read_plan(path, holdout):
    spec = json.loads((HERE / "benchmark/plan.schema.json").read_text())
    plan = json.loads(local(path).read_text())
    keys = set(spec["properties"] if holdout else spec["required"])
    if not isinstance(plan, dict) or set(plan) != keys:
        raise ValueError(f"Expected {sorted(keys)}")
    if any(not isinstance(plan[k], str) or not plan[k].strip() for k in keys - {"version"}):
        raise ValueError("Nonempty text required")
    if (type(plan['version']) != int or plan['version'] != spec["properties"]["version"]["const"]
            or plan["benchmark_id"] not in catalog() or not workspace.ID.fullmatch(plan['run_id'])):
        raise ValueError("Unknown benchmark, version or unsafe run ID")
    if not exam.who(plan["maker"]):
        raise ValueError("Missing maker")
    if holdout and (not exam.who(plan["custodian"]) or exam.who(plan["maker"]) == exam.who(plan["custodian"])):
        raise ValueError("Holdout custodian must be separate from maker")
    source, auth = local(plan["source"]), local(plan["authorization"])
    if source.suffix.lower() not in workspace.ASSET_TYPES["video_candidate"].split() or len({source, auth, Path(path)}) != 3:
        raise ValueError("Distinct plan, motion source and authorization required")
    return dict(plan, source_sha256=workspace.sha256(source), authorization_sha256=workspace.sha256(auth),
                plan=str(path), plan_sha256=workspace.sha256(Path(path)),
                challenge_sha256=digest(catalog()[plan["benchmark_id"]]),
                split="holdout" if holdout else "development")


def measure(path):
    video, audio, _ = av.probe(path)
    if not video or not audio:
        raise ValueError("Requires picture and authorized original audio")
    times = av.clock(path)
    rate = Fraction(video["avg_frame_rate"])
    if rate <= 0 or len(times) < 2 or any(abs(t - times[0] - i/rate) > Fraction(video["time_base"])
                                       for i, t in enumerate(times)):
        raise ValueError("Use an approved constant-rate reference with at least two frames")
    return dict(width=video["width"], height=video["height"], fps=video["avg_frame_rate"],
                frames=len(times), time_base=video["time_base"], audio_rate=int(audio["sample_rate"]),
                channels=audio["channels"], color_space=video.get("color_space"))


def store(folder, stem, value):
    path = home() / folder / (stem + ".json")
    if path.resolve() != path:
        raise ValueError("Refusing redirected output")
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("x", encoding="utf-8") as out:
        json.dump(value, out, indent=2, sort_keys=True)
        out.write("\n")
    return path


def lock(plan):
    # Exact-byte split is permanent. No private holdout text, path or title in its reservation.
    stamp = {"split": plan["split"]}
    if plan["split"] == "holdout":
        stamp["commitment"] = digest(plan)
    return stamp


def check_lock(plan):
    path = home() / "locks" / (plan["source_sha256"] + ".json")
    if json.loads(local(path).read_text()) != lock(plan):
        raise ValueError("Source belongs to another split or its reservation changed")


def reserve(path):
    """Custodian only, before development. Keep the plan itself out of the builder's possession."""
    plan = read_plan(path, True)
    try:
        return store("locks", plan["source_sha256"], lock(plan))
    except FileExistsError:
        raise ValueError("Holdout must have never been registered in either split") from None


def register(plan):
    plan["format"] = measure(plan["source"])
    plan["created_at"] = datetime.now(timezone.utc).isoformat()
    plan["binding_sha256"] = digest(plan)
    return store("bindings", plan["run_id"], plan)


def bind(path):
    plan = read_plan(path, False)
    try:
        store("locks", plan["source_sha256"], lock(plan))
    except FileExistsError:
        check_lock(plan)
    return register(plan)


def unlock(path, snapshot):
    plan = read_plan(path, True)
    check_lock(plan)
    snap = local(snapshot)
    if str(snap) in (plan["source"], plan["plan"], plan["authorization"]):
        raise ValueError("A distinct frozen implementation is required")
    return register(dict(plan, snapshot=str(snap), snapshot_sha256=workspace.sha256(snap)))


def verify_binding(path):
    path = local(path)
    record = json.loads(path.read_text())
    if not isinstance(record, dict) or record.get("split") not in ("development", "holdout"):
        raise ValueError("Not a benchmark binding")
    hidden = record["split"] == "holdout"
    plan = read_plan(record["plan"], hidden)
    if path != home() / "bindings" / (plan["run_id"] + ".json"):
        raise ValueError("Binding does not belong to this run")
    check_lock(plan)
    if hidden:
        snap = local(record["snapshot"])
        plan.update(snapshot=str(snap), snapshot_sha256=workspace.sha256(snap))
    plan.update(format=measure(plan['source']), created_at=record["created_at"])
    plan["binding_sha256"] = digest(plan)
    if digest(plan) != digest(record):
        raise ValueError("Binding, authorization, challenge, plan, source or implementation changed")
    return record


def history(path):
    """Assemble a private view. No scores or render records are written back to the public library."""
    import comparison
    b = verify_binding(path)
    case = catalog()[b["benchmark_id"]]
    for k in ("source", "source_version", "source_sha256", "format", "authorization", "split"):
        case[k] = b[k]
    case["run_id"] = b["run_id"]
    case["baseline_implementation"] = b["baseline"]
    generation, latest = comparison.latest(b)
    case["generation"] = generation
    case["champion"] = latest and latest["champion"]
    for step in range(1, generation + 1):
        saved = comparison.load(local(comparison.history(b) / f"{step:06}.json"))
        case["previous_renders"].append(saved["plan"]["proposal"]["champion"])
        case["artist_feedback"].append(dict(generation=step, run_id=saved["run_id"],
                                           decision=saved["decision"]["said"],
                                           sha256=saved["champion"]["sha256"]))
    # Include rejected or pending runs for this same controlled source.
    for file in sorted((home() / "comparisons").glob("*/plan.json")):
        record = comparison.load(local(file))
        run = file.parent.name
        binding = home() / "bindings" / (workspace.valid_id(run) + ".json")
        if not binding.exists():
            continue
        other = comparison.load(local(binding))
        if (other["benchmark_id"], other["source_sha256"]) != (b["benchmark_id"], b["source_sha256"]):
            continue
        if record["binding"] != other["binding_sha256"]:
            raise ValueError("Comparison plan and binding disagree")
        comparison.check_plan(file.parent, record)
        info = dict(run_id=run, candidate=record["proposal"]["candidate"], state="planned")
        keyfile = file.with_name("key.json")
        if keyfile.exists():
            info.update(state="screening", candidate=comparison.inspect_pair(file.parent, record)["pair"]["candidate"]["render"])
        for name in ("dispute.json", "assessment.json"):
            report = file.with_name(name)
            if report.exists():
                content = comparison.load(local(report))
                info["state"] = content["assessment"]["state"]
                info["assessment_path"] = str(report)
                for i, row in enumerate(content["assessment"]["results"]):
                    if row["regressions"] or not row["pass"]:
                        case["known_weaknesses"].append(dict(run_id=run, review_index=i, assessment=str(report),
                                                           regressions=row["regressions"], passed=row["pass"]))
        case["candidates"].append(info)
    return case


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="action", required=True)
    sub.add_parser("list")
    sub.add_parser("show").add_argument("id", choices=catalog())
    for command in ("bind", "reserve", "unlock", "verify", "history"):
        op = sub.add_parser(command)
        op.add_argument("path", type=Path, help="absolute private plan (verify and history take the binding)")
        if command == "unlock":
            op.add_argument("snapshot", type=Path, help="frozen implementation")
    args = parser.parse_args(argv)
    if args.action == "list":
        print(json.dumps(list(catalog())))
    elif args.action == "show":
        print(json.dumps(catalog()[args.id], indent=2))
    elif args.action == "history":
        print(json.dumps(history(args.path), indent=2))
    elif args.action == "verify":
        print(verify_binding(args.path)["binding_sha256"])
    elif args.action == "unlock":
        print(unlock(args.path, args.snapshot))
    else:
        print({"bind": bind, "reserve": reserve}[args.action](args.path))
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (ValueError, TypeError, KeyError, OSError, ArithmeticError) as exc:
        sys.exit(str(exc))
