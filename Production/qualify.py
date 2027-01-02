"""Inventory the active briefs and qualify only the supplied evidence. AURA-CI-010."""
import argparse
from collections import Counter
import hashlib
import importlib.metadata
import json
from pathlib import Path
import re
import shutil
import sys

import av
import checks
import director_gate as gate
import workspace

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
SPEC = json.loads((HERE / "verification/qualification.json").read_text())
SKILLS = ROOT / ".claude/skills"
AGENTS = ROOT / ".claude/agents"


def catalog():
    """Tool records are leads. Keep extended-catalog duplicates with their own review gates."""
    out = []
    for name in ("catalog", "extended-catalog"):
        for item in json.loads((HERE / f"upstream-tools/{name}.json").read_text())["tools"]:
            key = item["id"]
            version = None
            dist = {"opencv": "opencv-python-headless", "pyscenedetect": "scenedetect"}.get(key, key)
            try:
                version = importlib.metadata.version(dist)
            except importlib.metadata.PackageNotFoundError:
                pass
            out.append(dict(id=key, catalog=name, historical=item["status"], gate=item["review_gate"],
                            current_python_distribution=version,
                            executable_found=bool(shutil.which(key)), host_qualification="unverified"))
    effects = json.loads((HERE / "effects/effects.json").read_text())["effects"]
    return {"upstream": out, "effects": [dict(id=e["id"], historical=e["status"], note=e.get("test")) for e in effects]}


def describe(path, kind, name, agents):
    text = path.read_text()
    head, _, body = text.removeprefix("---\n").partition("\n---\n")
    issues = checks.links(path)
    label = re.findall(r"(?m)^name: (.*)$", head)
    desc = re.findall(r"(?m)^description: (.*)$", head)
    if (not text.startswith("---\n") or not body.strip() or label != [name] or len(desc) != 1
            or not 40 < len(desc[0]) < 600 or ": " in desc[0] or not re.fullmatch(r"[a-z0-9-]+", name)):
        issues.append("Invalid brief or metadata")
    for field in re.findall(r"(?m)^(?:tools|allowed-tools): *(.*)$", head):
        if set(map(str.strip, field.split(","))) - set(SPEC["allowed_agent_tools"]):
            issues.append("Tool outside reviewed interface")
    assigned = set(re.findall(r"(?m)^  - (\S+)$", head))
    if kind == "agent" and not assigned:
        issues.append("Agent has no skill handoff")
    assigned.update(re.findall(r"\]\(\.\./([a-z0-9-]+)/SKILL.md", body))
    named = set(re.findall(r"`([a-z0-9-]+)`", body))
    known = named & agents
    for key in named - agents:
        if key.endswith(("-critic", "-director", "-builder", "-scout", "-researcher")):
            issues.append("Missing agent " + key)
    deps = {"skill:" + key for key in assigned} | {"agent:" + key for key in known}
    paths = {path}
    if kind == "skill":
        paths.update(path.parent.glob("*.md"))
        if name != "type-morph" and not (path.parent / "depth.md").is_file():
            issues.append("Missing depth guide")
    for tool in re.findall(r"\b[\w-]+\.(?:py|swift)\b", body):
        files = [p for p in (HERE / tool, HERE / "effects" / tool) if p.is_file()]
        if len(files) != 1:
            issues.append("Missing or ambiguous tool " + tool)
        paths.update(files)
    for tool in re.findall(r"Production/[\w/-]+\.(?:py|swift|json|md)", body):
        p = ROOT / tool
        if not p.is_file():
            issues.append("Missing " + tool)
        else:
            paths.add(p)
    # The dispatcher imports command modules lazily. Bind the complete evaluation
    # surface, including gate and data dependencies, even for help-only probes.
    if HERE / "evaluate.py" in paths:
        backend = """
            comparison.py benchmarks.py av.py director_gate.py evolution.py workspace.py
            qualify.py checks.py run_tests.py exam.py learn.py gitguard.py shellguard.py
            verification/qualification_smoke.py verification/qualification.schema.json
            verification/acceptance-matrix.json verification/lenses.json verification/research.json
            verification/evaluation-fixture.json verification/ledger-fixture.json
            benchmark/exam.json benchmark/library.v1.json benchmark/plan.schema.json
            effects/effects.json upstream-tools/catalog.json upstream-tools/extended-catalog.json
        """
        for rel in backend.split():
            if not (HERE / rel).is_file():
                issues.append("Missing backend dependency " + rel)
            else:
                paths.add(HERE / rel)
    if HERE / "connect.py" in paths:  # what a brief points at is part of the brief
        paths.add(HERE / "connections.json")
    for p in paths:
        if p.suffix == ".md" and p != path:
            issues.extend(checks.links(p))
    guide = path.parent / "depth.md"
    depth = guide.read_text() if kind == "skill" and guide.exists() else ""
    rule = re.search(r"\*\*Pass only if:\*\* (.*)", depth)
    pitfall = re.search(r"(?m)^\|---.*\n\| (.*?) \|", depth)
    historical = re.search(r"\*\*State:\*\* (.*)", body)
    key = ("agent:" if kind == "agent" else "skill:") + name
    contract = dict(spec="verification/qualification.json", cases=SPEC["cases"],
                    mode="behavior" if name in SPEC["behavior_only"][kind].split() else "motion",
                    brief=str(path.relative_to(ROOT)), handoff=(desc or [""])[0],
                    positive=rule[1] if rule else "Deliver the versioned handoff in the brief and verify it with its recipient.",
                    negative=pitfall[1] if pitfall else "Withhold a required input or approval. Stop and identify the missing item.",
                    axes=list(SPEC["checks"]))
    if name == "type-morph":
        contract.update(positive="One gesture moves the word and the world. Read it between occlusions.",
                        negative="Remove the lettering. Flag a world that no longer responds to the performance.")
    if kind == "agent" and "Return" in body:
        contract["positive"] = body[body.rfind("Return"):].strip().split("\n\n")[0]
    return dict(id=key, kind=kind, name=name, dependencies=sorted(deps), issues=issues,
                historical=historical[1] if historical else None, contract=contract), paths


def registered():
    agents = {p.stem for p in AGENTS.glob("*.md")}
    sources = [(p, "agent", p.stem) for p in sorted(AGENTS.glob("*.md"))]
    for p in sorted(SKILLS.glob("*/SKILL.md")):
        name = p.parent.name
        sources.append((p, "command" if name.startswith("aura-") else "skill", name))
    rows, files = {}, {}
    for p, kind, name in sources:
        row, paths = describe(p, kind, name, agents)
        rows[row["id"]] = row
        files[row["id"]] = paths
    missing = set(SPEC["required"]) - rows.keys()
    if missing:
        raise ValueError("Missing registered capability: " + ", ".join(sorted(missing)))
    # Bind proof to the brief, linked handoffs and referenced implementation files.
    checksums = {}
    for key, row in rows.items():
        todo, seen = {key}, set()
        paths = {HERE / "verification/qualification.json"}
        while todo:
            k = todo.pop()
            if k not in rows:
                row["issues"].append("Unavailable dependency " + k)
                continue
            seen.add(k)
            if k != key and rows[k]["issues"]:
                row["issues"].append("Invalid dependency " + k)
            paths.update(files[k])
            todo.update(set(rows[k]["dependencies"]) - seen)
        h = hashlib.sha256()
        for path in sorted(paths):
            if path not in checksums:
                checksums[path] = workspace.sha256(path)
            h.update((str(path.relative_to(ROOT)) + ":" + checksums[path]).encode())
        row["contract_sha256"] = h.hexdigest()
        row["files"] = sorted(str(p.relative_to(ROOT)) for p in paths)
    return rows


def need(value, message):
    if not value:
        raise ValueError(message)


def artifact(ref):
    path = ref["path"]
    need(isinstance(path, str) and path.startswith(("Private/Projects/", "Private/Library/Media/")),
         "Use private project evidence")
    p = workspace.safe_local(path)
    need(p.is_file() and p.stat().st_size and workspace.sha256(p) == ref["sha256"], "Missing or stale evidence")
    return p


def record(ref):
    return json.loads(artifact(ref).read_text())


def motion(path, expected):
    need(type(expected) is int and expected >= 2, "Motion frame count required")
    need(path.suffix.lower() in (".mov", ".mp4", ".mkv", ".mxf"), "Motion file required")
    need(not av.picture(path, expected), "Full picture checks failed")
    # A still repeated for a few frames can evade the general freeze detector.
    out = av.call(["ffmpeg", "-nostdin", "-v", "error", "-i", path, "-map", "0:v:0",
                   "-f", "framemd5", "-"], text=True)
    frames = {s.split(",")[-1].strip() for s in out.stdout.splitlines() if s and not s.startswith("#")}
    need(not out.returncode and len(frames) >= 2, "No changing frames")


def fields(d, names):
    for name in names.split():
        need(isinstance(d.get(name), str) and d[name].strip(), "Missing " + name)


def verify(row, proof):
    call = record(proof["invocation"])
    fields(call, "run_id maker_id command host fixture_version handoff")
    fields(call, "implementation_commit")
    need(re.fullmatch("[0-9a-f]{40}", call["implementation_commit"]), "Exact implementation commit required")
    need(call["authorized"] is True and call["installed_host"] is True, "Host and permission required")
    need(call["id"] == row["id"] and call["contract_sha256"] == row["contract_sha256"], "Stale contract")
    need(type(call["exit"]) is int and call["exit"] == 0 and gate.when(call["date"]), "Invocation failed or undated")
    output = artifact(call["output"])
    backend = call.get("interface") == "backend"
    if backend:
        need(row["kind"] == "command" and len(proof) == 2 and
             call["command"].split()[:3] == ["python3.12", "Production/evaluate.py", row["name"][5:]],
             "Unrelated backend or attempted promotion")
    elif row["kind"] == "command":
        need("/" + row["name"] == call["command"].split()[0], "Missing exact slash invocation")
    if backend:
        receipt = record(call["receipt"])
        need(receipt["command"] == call["command"] and type(receipt["exit"]) is int and receipt["exit"] == 0 and
             json.loads(receipt["stdout"]) == json.loads(output.read_text()), "Backend receipt mismatch")
    else:
        artifact(call["receipt"])
    axes = call["checks"]
    need(isinstance(axes, dict) and "execution" in axes and axes.keys() <= SPEC["checks"].keys(), "Unknown or missing check")
    for check in axes.values():
        fields(check, "expected observed")
        need(check["result"] == "pass", "Failed or incomplete behavior")
        artifact(check["log"])
    level = dict(level="L2", backend=backend, run=gate.who(call["run_id"]), axes=sorted(axes))
    need(level["run"] and gate.who(call["maker_id"]), "Missing run identity")
    if "review" not in proof:
        need(not ({"packet", "owner"} & proof.keys()), "Missing review")
        return level
    need(axes.keys() == SPEC["checks"].keys(), "Incomplete representative controls")
    review = record(proof["review"])
    fields(review, "reviewer_id run_id findings")
    maker, reviewer = gate.who(call["maker_id"]), gate.who(review["reviewer_id"])
    need(reviewer and reviewer != maker and gate.who(review["run_id"]) and
         gate.who(review["run_id"]) != level["run"], "Self-review")
    reviewed = gate.when(review["date"])
    need(reviewed and reviewed >= gate.when(call["date"]) and review["decision"] == "accept" and
         review["invocation_sha256"] == proof["invocation"]["sha256"], "Unaccepted or stale review")
    # A critic returns notes and must also identify the exact moving shot inspected.
    movie = call.get("motion", call["output"])
    if row["contract"]["mode"] == "motion":
        motion(artifact(movie) if "motion" in call else output, call["frames"])
        need(review["full_playback"] is True, "Complete playback review required")
    level["level"] = "L3"
    if "packet" not in proof and "owner" not in proof:
        return level
    packet = record(proof["packet"])
    dates = []
    need(call["production"] is True, "Production evidence required")
    need(packet["stage"] in ("motion", "delivery") and not gate.validate(packet, dates=dates), "Director gate failed")
    for shot in packet["shots"]:
        need(reviewer != gate.who(shot["builder_id"]) and gate.who(review["run_id"]) != gate.who(shot["builder_run_id"]),
             "Reviewer also built a shot")
    owner = record(proof["owner"])
    evidence = {k + "_sha256": proof[k]["sha256"] for k in ("packet", "review", "invocation")}
    need(all(owner[k] == v for k, v in evidence.items()), "Stale qualification approval")
    fields(owner, "said")
    approved = gate.when(owner["date"])
    need(approved and approved >= max([reviewed] + dates) and owner["scope"] == "qualification" and
         owner["decision"] == "approved" and owner["artist"] == "IAMAURA", "Scoped artist acceptance required")
    target = next(s["motion_proof"] for s in packet["shots"] if s["shot_id"] == call["shot_id"])
    need(owner["artifact_sha256"] == target["sha256"], "Wrong proof")
    if row["contract"]["mode"] == "motion":
        need(movie["sha256"] == target["sha256"], "Unrelated motion")
    else:
        motion(artifact(target), call["shot_frames"])
    src = call["source"]
    artifact(src)
    need(owner["source_sha256"] == src["sha256"] and owner["project_id"] == packet["project_id"], "Wrong production")
    level.update(level="L4", project=packet["project_id"], source=src["sha256"], target=target["sha256"],
                 signature=owner.get("signature") is True)
    return level


def assess(row, proofs):
    row.update(level="L1", evidence=[], gaps=list(row["issues"]), status="blocked")
    claims = []
    if not row["issues"]:
        for proof in proofs:
            try:
                claims.append(verify(row, proof))
            except (KeyError, StopIteration, TypeError, ValueError, AttributeError, OSError, IndexError, ArithmeticError) as e:
                row["issues"].append("Invalid proof: " + (str(e) if isinstance(e, ValueError) else type(e).__name__))
    if row["kind"] == "command":
        row["backend_level"] = "unverified"
        if not row["issues"] and any(c["backend"] for c in claims):
            row["backend_level"] = "L2"
            row["backend_evidence"] = [p["invocation"]["sha256"] for p, c in zip(proofs, claims) if c["backend"]]
        proofs = [p for p, c in zip(proofs, claims) if not c["backend"]]
        claims = [c for c in claims if not c["backend"]]
    if row["issues"]:
        row.update(status="fail", gaps=row["issues"])
    elif claims:
        level = max(c["level"] for c in claims)
        signatures = [c for c in claims if c.get("signature")]
        if any(all(a[k] != b[k] for k in ("project", "run", "source", "target")) for a in signatures for b in signatures):
            level = "L5"
        row.update(level=level, status="pass", evidence=[p["invocation"]["sha256"] for p in proofs])
    if row["level"] != "L5":
        row["gaps"].append("Next evidence: " + SPEC["levels"]["L" + str(int(row["level"][1]) + 1)])
    best = max(claims, key=lambda c: (c["level"], len(c["axes"])), default=None)
    row["checks"] = dict.fromkeys(SPEC["checks"], "blocked")
    if best and not row["issues"]:
        row["checks"].update(dict.fromkeys(best["axes"], "pass"))
    return row


def inventory(evidence=None):
    rows = registered()
    if evidence is None:
        evidence = {"version": 1, "records": []}
    need(set(evidence) == {"version", "records"}, "Invalid index fields")
    need(type(evidence["version"]) is int and evidence["version"] == SPEC["version"] and isinstance(evidence["records"], list), "Invalid evidence index")
    grouped = {key: [] for key in rows}
    for rec in evidence["records"]:
        need(rec["id"] in rows, "Unknown capability")
        need("invocation" in rec and rec.keys() <= {"id", "invocation", "review", "packet", "owner"},
             "Malformed record")
        grouped[rec["id"]].append(rec)
    return [assess(row, grouped[key]) for key, row in rows.items()]


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--id")
    parser.add_argument("--summary", action="store_true")
    parser.add_argument("--evidence", type=Path)
    parser.add_argument("--require", choices=SPEC["levels"])
    args = parser.parse_args(argv)
    try:
        rows = inventory(json.loads(args.evidence.read_text()) if args.evidence else None)
        if args.id:
            rows = [r for r in rows if r["id"] == args.id]
            need(rows, "Unknown capability")
        result = {k: Counter(r[k] for r in rows) for k in ("kind", "level", "status")} if args.summary else {
            "version": SPEC["version"], "capabilities": rows, **catalog()}
        if args.summary:
            result["backend_level"] = Counter(r["backend_level"] for r in rows if "backend_level" in r)
        print(json.dumps(result, indent=2))
        return int(any(r["status"] == "fail" or (args.require and r["level"] < args.require) for r in rows))
    except (KeyError, ValueError, TypeError, OSError, AttributeError) as e:
        print("Invalid qualification input:", e, file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
