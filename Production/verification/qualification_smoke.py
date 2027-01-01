"""Exercise the evaluation backends on public fixtures and retain private L2 invocation receipts."""
import argparse
from datetime import datetime, timezone
import json
from pathlib import Path
import platform
import subprocess
import sys
import uuid

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import qualify as q
import workspace


def run(maker):
    q.need(q.gate.who(maker), "Supply the actual runner ID")
    root = q.ROOT
    commit = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=root, text=True).strip()
    q.need(not subprocess.check_output(["git", "status", "--porcelain", "--", "Production", ".claude/agents",
                                        ".claude/skills"], cwd=root), "Commit or isolate the implementation first")
    registry = q.registered()
    run_id = uuid.uuid4().hex
    base = f"Private/Projects/effects-lab/06_Review/QA/Qualification/{run_id}"
    dest = workspace.safe_local(base)
    dest.mkdir(parents=True, exist_ok=False)

    def put(name, data):
        file = dest / (name + ".json")
        with file.open("x") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
        return dict(path=f"{base}/{file.name}", sha256=workspace.sha256(file))

    findings = "Production/verification/evaluation-fixture.json"
    tests = [
        ("benchmark list", "Exam plus Aura Press", lambda x: len(x) > 12 and "aura-press" in x),
        ("curriculum typography", "Type-morph exercise", lambda x: x["skill"] == "type-morph" and x["experiment"]),
        ("gap-scan " + findings, "Ranked findings", lambda x: x[0]["priority"] > 0),
        ("evolve " + findings, "Experiment without promotion", lambda x: x["first"] and x["automatic_promotion"] is False),
        ("regression ledger Production/verification/ledger-fixture.json", "Ledger without creative approval",
         lambda x: x["frames"] > 0 and x["reviewed"] is False),
        ("calibrate", "Blank anchors only, no reviewer", lambda x: len(x["answers"]) >= 3 and x["reviewer_id"] is None),
        ("qualify --summary", "All documented capabilities", lambda x: sum(x["kind"].values()) == len(registry))
    ]
    index = dict(version=1, records=[])
    for args, expected, accept in tests:
        name = args.split()[0]
        key = "skill:aura-" + name
        command = "python3.12 Production/evaluate.py " + args
        result = subprocess.run(command.split(), cwd=root, capture_output=True, text=True, timeout=120)
        log = put(name + "-receipt", dict(command=command, exit=result.returncode, stderr=result.stderr,
                                          stdout=result.stdout))
        q.need(result.returncode == 0, name + " failed")
        value = json.loads(result.stdout)
        q.need(accept(value), name + " output mismatch")
        output = put(name + "-output", value)
        call = dict(id=key, contract_sha256=registry[key]["contract_sha256"], implementation_commit=commit,
                    run_id=run_id, maker_id=maker, date=datetime.now(timezone.utc).isoformat(), interface="backend",
                    command=command, host=f"{platform.system()} {platform.release()} Python {platform.python_version()}",
                    fixture_version=commit, authorized=True, installed_host=True, production=False, exit=0,
                    handoff="JSON consumed by qualification_smoke predicates", receipt=log, output=output,
                    checks={"execution": dict(expected=expected, observed="Validated JSON output at " + output["sha256"],
                                               result="pass", log=log)})
        index["records"].append(dict(id=key, invocation=put(name, call)))
    rows = q.inventory(index)
    q.need(sum(r.get("backend_level") == "L2" for r in rows) == len(tests), "Receipts failed qualification")
    put("index", index)
    return dest / "index.json"


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--maker", required=True)
    try:
        print(run(parser.parse_args().maker))
    except (OSError, ValueError, KeyError, subprocess.SubprocessError) as e:
        sys.exit(f"Smoke run stopped: {e}")
