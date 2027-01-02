#!/usr/bin/env python3
"""Hand a finished piece of a shot to the next role as a version that never changes.

  publish.py begin spec.json               reserve one version for one writer; prints the folder to work in
  publish.py submit FOLDER --run RUN       check every file and input, then freeze it for review
  publish.py review FOLDER review.json     the receiving role accepts it (publishes) or sends it back
  publish.py select ID@VERSION --by WHO --why TEXT    use this version now; an older one brings it back
  publish.py status PROJECT [SHOT]         every version, which is in use, and which need a new check

Lives in 04_Shots/<shot>/<kind>/<artifact>/<version>/. Work stays in <version>.partial, which nothing else reads,
until the receiving role accepts it. Nothing is overwritten, moved out or deleted, and accepting a handoff is
never IAMAURA's yes to release. Names and run IDs are typed in: the records agree, they do not prove who typed them.

spec.json: {"project_id", "shot_id", "artifact_id", "version": "v001", "kind": "comp",
  "producer": {"role_id", "agent_id", "run_id"}, "receiver": {"role_id"},
  "dependencies": [{"key": "ID@VERSION", "role": "plate"}], "host": {"app", "version"},
  "frames": {"start": 0, "end_exclusive": 48, "name": "beauty_######.exr", "fps": "24000/1001"} or null,
  "tests": ["what was run on it"], "limitations": []}
review.json: {"role_id", "reviewer_id", "run_id", "decision": "accept" | "revise" | "blocked",
  "manifest_sha256", "date", "checked": ["what was opened and seen"], "defects": []}
"""
import argparse
from datetime import datetime, timezone
import json
import os
from pathlib import Path
import re
import sys
import time
import uuid

sys.path.insert(0, str(Path(__file__).resolve().parent))
from director_gate import when, who  # noqa: E402
import registry  # noqa: E402
import timeline  # noqa: E402
import workspace  # noqa: E402

KINDS = {"scene": "02_Blender", "comp": "03_Fusion", "plate": "04_Plates", "pass_sequence": "05_Passes", "cache": "05_Passes",
         "composite": "06_Composite", "preview": "07_QA"}
VERSION = re.compile(r"v\d{3,}")


def need(ok, message):
    if not ok:
        raise ValueError(message)


def text(value):
    return isinstance(value, str) and bool(value.strip())


def read(path):
    data = json.loads(Path(path).read_text(encoding="utf-8"))
    need(isinstance(data, dict), f"{Path(path).name} must be a JSON record")
    return data


def write_new(path, data):
    """Create only, and only whole: two writers cannot both succeed, and a power cut never leaves half a record.
    The drive's format has no links, so a folder is the lock, held for a moment. One left by a crash is named for a person to remove: clearing it
    by age could let two writers in."""
    path = Path(path)
    temp, lock = path.with_name(f".{path.name}.{uuid.uuid4().hex}.tmp"), path.with_name(f".{path.name}.lock")
    with open(temp, "x", encoding="utf-8") as f:
        f.write(json.dumps(data, indent=1, ensure_ascii=False) + "\n")
        f.flush()
        os.fsync(f.fileno())
    try:
        for _ in range(100):
            try:
                lock.mkdir()
                break
            except FileExistsError:
                time.sleep(.02)
        else:
            raise ValueError(f"someone else is writing {path.name}. If nobody is, a crash left this empty folder behind; remove it: {lock}")
        try:
            if path.exists():
                raise FileExistsError(str(path))
            temp.rename(path)
        finally:
            lock.rmdir()
    finally:
        temp.unlink(missing_ok=True)


def now():
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def inputs(rows, own, before=None):
    """Every input resolved, hashed and cleared. Returns them with fingerprints, and everything beneath them."""
    rows = registry.needs_of(rows)
    need(len({r["key"] for r in rows}) == len(rows), "the same input is listed twice")
    for r in rows:
        need(registry.NAME.fullmatch(registry.split(r["key"])[1]), f"{r['key']} no_version: name an exact version, even for an optional input")
        need(r["key"] != own, "a version cannot need itself")
    reg = registry.load()
    found = reg.check([r["key"] for r in rows if r["required"] or r["key"] in reg.nodes])
    bad = [f"{p['key']} {p['code']}: {p['detail']}" for p in found["problems"]]
    for r in rows:
        have = found["manifests"].get(r["key"])
        if r["manifest_sha256"] and have and have != r["manifest_sha256"]:
            bad.append(f"{r['key']} changed since this work began")
        r["manifest_sha256"] = r["manifest_sha256"] or have
    circle = set(reg.affected([own])) & set(found["order"])
    bad += [f"{k} needs {own}, so they would need each other" for k in sorted(circle)]
    if before is not None:  # also what lies beneath the inputs, which they may not pin themselves
        now_held = found["manifests"]
        bad += [f"{k} changed since this work began" for k in sorted(before.keys() | now_held.keys()) if before.get(k) != now_held.get(k)]
    need(not bad, "inputs are not ready: " + "; ".join(bad))
    return rows, found["manifests"]


def expected(frames):
    """The exact file names a frame sequence must hold."""
    need(isinstance(frames, dict) and type(frames.get("start")) is int and type(frames.get("end_exclusive")) is int
         and 0 <= frames["start"] < frames["end_exclusive"], "frames need whole numbers, start before end_exclusive")
    name = frames.get("name")
    need(text(name) and not set(name) & set("/\\:") and len(re.findall("#+", name)) == 1, "frames need one file name with #### where the number goes")
    timeline.build_rate(frames.get("fps"))
    width = len(re.search("#+", name)[0])
    return {re.sub("#+", f"{n:0{width}d}", name) for n in range(frames["start"], frames["end_exclusive"])}


def begin(spec):
    project, shot = workspace.valid_id(spec["project_id"]), workspace.valid_id(spec["shot_id"])
    artifact, version, kind = workspace.valid_id(spec["artifact_id"]), spec["version"], spec["kind"]
    need(isinstance(version, str) and VERSION.fullmatch(version), "version looks like v001")
    need(kind in KINDS, "kind is one of " + ", ".join(KINDS))
    maker, taker = spec["producer"], spec["receiver"]
    need(all(who(maker.get(k)) for k in ("role_id", "agent_id", "run_id")), "producer needs role_id, agent_id and run_id")
    need(who(taker.get("role_id")), "receiver needs role_id")
    need(isinstance(spec.get("limitations", []), list), "limitations must be a list")
    host, tests = spec.get("host"), spec.get("tests")
    need(isinstance(host, dict) and text(host.get("app")) and text(host.get("version")), "host needs the app and its version")
    need(isinstance(tests, list) and tests and all(map(text, tests)), "tests: say what was run on it")
    if spec.get("frames") is not None:
        expected(spec["frames"])
    need(kind != "pass_sequence" or spec.get("frames"), "a pass sequence needs its frames")
    shot_folder = workspace.safe_local(f"Private/Projects/{project}/04_Shots/{shot}")
    need(shot_folder.is_dir(), f"{project}:{shot} has no folder yet. Run workspace.py init with --shot {project}:{shot}")
    ident = registry.publish_id(project, shot, KINDS[kind], artifact)
    needs, closure = inputs(spec["dependencies"], f"{ident}@{version}")
    parent = workspace.safe_local(f"Private/Projects/{project}/04_Shots/{shot}/{KINDS[kind]}/{artifact}")
    parent.mkdir(parents=True, exist_ok=True)
    final, work = parent / version, parent / f"{version}.partial"
    need(not final.exists(), f"{version} is already published. Versions never change: use the next number")
    try:
        work.mkdir()  # only one writer can make this folder
    except FileExistsError:
        raise ValueError(f"{version} is already reserved. Use the next number, or finish {work}")
    if final.exists():
        work.rmdir()
        raise ValueError(f"{version} was published a moment ago. Use the next number")
    write_new(work / "reservation.json", dict(
        schema_version=1, id=ident, version=version, kind=kind, producer=maker, receiver=taker,
        dependencies=needs, closure=closure, frames=spec.get("frames"), host=host, tests=tests, limitations=spec.get("limitations", []), reserved_utc=now()))
    (work / "files").mkdir()
    return work


def opened(folder):
    """A reservation in its own place on the media drive."""
    work = Path(folder).resolve()
    root = workspace.safe_local("Private/Projects")
    need(work.is_relative_to(root) and len(work.relative_to(root).parts) == 6 and work.name.endswith(".partial"), "give the .partial folder that begin printed")
    need((work / "reservation.json").is_file(), "there is no open reservation here")
    d = read(work / "reservation.json")
    parts = work.relative_to(root).parts
    need(d["id"] == registry.publish_id(parts[0], parts[2], parts[3], parts[4]) and parts[5] == d["version"] + ".partial" and KINDS[d["kind"]] == parts[3],
         "the reservation belongs to another folder")
    return work, d


def members(work, frames):
    """Every file in the work folder, hashed. Missing, extra, empty or linked files stop it."""
    found = {}
    for p in sorted((work / "files").rglob("*")):
        need(not p.is_symlink(), f"{p.name} is a link, not a file")
        if p.is_file() and not registry.junk(p.name):
            registry.inside(work, p.relative_to(work).as_posix())
            found[p.relative_to(work).as_posix()] = p
    need(found, "the files folder is empty")
    empty = [k for k, p in found.items() if not p.stat().st_size]
    need(not empty, "empty files: " + ", ".join(empty[:5]))
    if frames:
        want = {f"files/{n}" for n in expected(frames)}
        missing, extra = sorted(want - found.keys()), sorted(found.keys() - want)
        need(not missing, f"{len(missing)} frames are missing, first {missing[:1]}")
        need(not extra, f"{len(extra)} files do not belong to the sequence, first {extra[:1]}")
    extra = registry.strays(work, found)
    need(not extra, "only the files folder and its papers belong here. Move out: " + ", ".join(extra[:5]))
    return [dict(path=k, bytes=p.stat().st_size, sha256=workspace.sha256(p)) for k, p in found.items()]


def submit(folder, run_id):
    work, d = opened(folder)
    need(who(run_id) == who(d["producer"]["run_id"]), "only the run that reserved this version can submit it")
    need(not (work / "candidate.json").exists(), "already submitted. Changes need the next version number")
    needs, closure = inputs(d["dependencies"], f"{d['id']}@{d['version']}", d["closure"])
    files = members(work, d["frames"])
    d.update(files=files, dependencies=needs, closure=closure, submitted_utc=now(),
             manifest_sha256=registry.manifest(d["id"], d["version"], files, needs))
    write_new(work / "candidate.json", d)
    return d["manifest_sha256"]


def review(folder, r):
    work, d = opened(folder)
    need((work / "candidate.json").is_file(), "nothing was submitted here yet")
    c = read(work / "candidate.json")
    need(all(c.get(k) == d[k] for k in ("id", "version", "kind", "producer", "receiver", "frames", "dependencies", "closure", "host", "tests")), "the reservation changed after it was submitted")
    need(r.get("decision") in ("accept", "revise", "blocked"), "decision is accept, revise or blocked")
    need(r.get("role_id") == c["receiver"]["role_id"], f"the receiving role is {c['receiver']['role_id']}")
    need(who(r.get("reviewer_id")) and who(r["reviewer_id"]) != who(c["producer"]["agent_id"]), "the maker cannot review their own work")
    need(who(r.get("run_id")) and who(r["run_id"]) != who(c["producer"]["run_id"]), "the review must come from another run")
    need(r.get("manifest_sha256") == c["manifest_sha256"], "the review is of different files")
    date = when(r.get("date"))
    need(date and date >= when(c["submitted_utc"]), "the review needs a date with a time zone, after it was submitted and not in the future")
    need(isinstance(r.get("checked"), list) and r["checked"] and all(map(text, r["checked"])), "say what was opened and checked")
    need(isinstance(r.get("defects"), list) and (r["decision"] == "accept" or r["defects"]), "name the defects")
    if r["decision"] == "accept":  # look again at the real files and inputs, not at the earlier answer
        need(members(work, c["frames"]) == c["files"], "the files changed after they were submitted")
        needs, _ = inputs(c["dependencies"], f"{c['id']}@{c['version']}", c["closure"])
        need(registry.manifest(c["id"], c["version"], c["files"], needs) == c["manifest_sha256"], "the submission was edited")
    try:
        write_new(work / "review.json", r)
    except FileExistsError:
        need(read(work / "review.json") == r, "this version already has a review. A new one needs the next version")
    if r["decision"] != "accept":
        return None
    receipt = dict(c, state="published", review=r, published_utc=when(r["date"]).isoformat(), artist_release_status="not_requested")
    receipt["receipt_sha256"] = registry.seal(receipt)
    try:
        write_new(work / "publish.json", receipt)
    except FileExistsError:
        need(read(work / "publish.json") == receipt, "an unfinished receipt here says something else")
    final = work.with_name(c["version"])
    need(not final.exists(), f"{c['version']} is already published")
    work.rename(final)  # the whole version appears at once
    return final


def place(reg, key):
    node, trouble = reg.one(key)
    need(node, trouble and f"{key}: {trouble['detail']}")
    need(node["kind"] == "publish", f"{key} is not a published piece of a shot")
    return node["root"].parent


def chosen(folder):
    """The log of choices, oldest first. The last one is in use."""
    rows = [read(p) for p in sorted((folder / "selection").glob("[0-9]*.json")) if not p.name.startswith("._")]
    need([r["number"] for r in rows] == list(range(1, len(rows) + 1)), f"the list of choices in {folder.name} has a hole")
    return rows


def select(key, by, why):
    need(text(by) and text(why), "say who chose it and why")
    reg = registry.load()
    folder = place(reg, key)
    bad = reg.check([key])["problems"]
    need(not bad, f"{key} cannot be used: " + "; ".join(f"{p['key']} {p['code']}: {p['detail']}" for p in bad))
    log = chosen(folder)
    now_used = log[-1]["key"] if log else None
    need(now_used != key, f"{key} is already in use")
    (folder / "selection").mkdir(exist_ok=True)
    row = dict(number=len(log) + 1, key=key, manifest_sha256=reg.nodes[key][0]["manifest"], receipt_sha256=reg.nodes[key][0]["seal"], before=now_used, by=by, why=why, chosen_utc=now())
    try:
        write_new(folder / "selection" / f"{row['number']:06d}.json", row)
    except FileExistsError:
        raise ValueError("someone else just chose a version. Look again before choosing")
    return row


def status(project, shot=None):
    root = workspace.safe_local(f"Private/Projects/{workspace.valid_id(project)}/04_Shots")
    reg, out = registry.load(), []
    spot = workspace.valid_id(shot) if shot else "*"
    folders = {p.parent for p in root.glob(f"{spot}/*/*/*") if (p / "publish.json").is_file() or (p / "reservation.json").is_file()}
    folders |= {p.parent for p in root.glob(f"{spot}/*/*/selection") if p.is_dir()}  # even if every version of it is gone
    for folder in sorted(folders):
        at = folder.relative_to(root).parts
        ident = registry.publish_id(project, *at)
        try:
            last = (chosen(folder) or [None])[-1]
            used = last and last["key"]
        except (OSError, ValueError, KeyError) as e:
            out.append(dict(key=ident, state="its list of choices cannot be read", used=True, why=str(e)))
            last = used = None
        keys = []
        for p in sorted(folder.iterdir()):
            if (p / "publish.json").is_file() and not p.name.endswith(".partial"):
                key = f"{ident}@{p.name}"
                keys.append(key)
                why = [f"{b['key']} {b['code']}" for b in reg.check([key])["problems"]]
                node, _ = reg.one(key)
                if key == used and node and (last["manifest_sha256"], last["receipt_sha256"]) != (node["manifest"], node["seal"]):
                    why.append("not the version that was chosen")
                out.append(dict(key=key, state="needs a new check" if why else "published", used=key == used, why="; ".join(why)))
            elif (p / "reservation.json").is_file() and not p.name.endswith(".partial"):
                keys.append(f"{ident}@{p.name}")
                out.append(dict(key=keys[-1], state="its receipt is missing", used=keys[-1] == used, why=""))
            elif (p / "reservation.json").is_file():
                try:
                    state = "being made"
                    if (p / "review.json").is_file():
                        state = {"accept": "accepted, not finished publishing", "revise": "sent back", "blocked": "blocked"}[read(p / "review.json")["decision"]]
                    elif (p / "candidate.json").is_file():
                        state = "waiting for review"
                except (OSError, ValueError, KeyError):
                    state = "its review cannot be read"
                out.append(dict(key=f"{ident}@{p.name[:-len('.partial')]}", state=state, used=False, why=""))
        if used and used not in keys:
            out.append(dict(key=used, state="chosen, but it is not there", used=True, why=""))
    return out


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    s = p.add_subparsers(dest="what", required=True)
    s.add_parser("begin").add_argument("spec")
    c = s.add_parser("submit")
    c.add_argument("folder")
    c.add_argument("--run", required=True)
    c = s.add_parser("review")
    c.add_argument("folder")
    c.add_argument("review")
    c = s.add_parser("select")
    c.add_argument("key")
    c.add_argument("--by", required=True)
    c.add_argument("--why", required=True)
    c = s.add_parser("status")
    c.add_argument("project")
    c.add_argument("shot", nargs="?")
    a = p.parse_args()
    if a.what == "begin":
        work = begin(read(a.spec))
        print(f"{work}\nPut the finished files in {work / 'files'}")
    elif a.what == "submit":
        print(f"Waiting for review. Fingerprint {submit(a.folder, a.run)}")
    elif a.what == "review":
        done = review(a.folder, read(a.review))
        print(f"Published: {done}\nThis is a handoff, not IAMAURA's yes to release" if done else "Sent back. The next try needs the next version number")
    elif a.what == "select":
        row = select(a.key, a.by, a.why)
        print(f"In use: {row['key']}" + (f" (was {row['before']})" if row["before"] else ""))
    else:
        rows = status(a.project, a.shot)
        for r in rows:
            print(f"{'IN USE ' if r['used'] else '       '}{r['key']:<50} {r['state']}" + (f": {r['why']}" if r["why"] else ""))
        return 1 if any(r["used"] and r["state"] != "published" for r in rows) else 0
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (OSError, ValueError, KeyError, TypeError, AttributeError) as e:
        print(f"Stopped: {e!r}" if isinstance(e, (KeyError, TypeError, AttributeError)) else f"Stopped: {e}", file=sys.stderr)
        sys.exit(2)
