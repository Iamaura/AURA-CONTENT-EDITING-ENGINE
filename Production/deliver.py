#!/usr/bin/env python3
"""Put a finished piece on the media drive and prove the copy is exact.

  deliver.py <project-id> <file> [<file> ...]                     a preview or review copy
  deliver.py --master <packet.json> <project-id> <file>           the release master

Previews go to Private/Projects/<project-id>/07_Delivery. They are never called master, final or release.
A master goes to 07_Delivery/Masters, and only when the Director's Room packet passes at the delivery stage for this exact file
and IAMAURA's latest recorded word on this exact file is a yes to release it (learn.py add --verdict approved --scope release).
It must also pass the export, movie and sound checks. Planned black, freezes or flashes go in --allow.
Never overwrites, and never deletes the copy on the Mac: Resolve may be linked to it. Every delivery is listed in delivered.json.
"""
import argparse
from datetime import datetime, timezone
import json
from pathlib import Path
import re
import shutil
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import workspace  # noqa: E402

RELEASE = re.compile(r"(?i)(master|final|release)")


def cleared(project, path, digest, packet, allow):
    """Every reason this file may not go out as a master."""
    import checks
    import director_gate
    import learn
    data = json.loads(Path(packet).read_text(encoding="utf-8"))
    if not isinstance(data, dict):
        raise ValueError("The packet is not a record")
    bad = director_gate.validate(data)
    if data.get("stage") != "delivery":
        bad.append("the packet is not at the delivery stage")
    if data.get("project_id") != project:
        bad.append("the packet is for another project")
    if not isinstance(data.get("master"), dict) or data["master"].get("sha256") != digest:
        bad.append("the packet's master is a different file")
    if not learn.approved(path):
        bad.append("IAMAURA has no recorded yes to release this exact file")
    return bad or checks.export(path) + checks.movie(path, None, allow)


def copy(path, dest, digest):
    if dest.exists():
        if workspace.sha256(dest) == digest:
            return "already there"
        raise ValueError(f"A different {dest.name} is already delivered. Give this one a new version number")
    temp = dest.with_name(f".partial-{dest.name}")
    if temp.exists():
        raise ValueError(f"{temp.name} is left from an unfinished copy. Look at it before trying again")
    try:
        shutil.copyfile(path, temp)
        if workspace.sha256(temp) != digest:
            raise ValueError(f"{dest.name} changed or did not copy correctly")
        if dest.exists():
            raise ValueError(f"{dest.name} appeared during the copy. Nothing was replaced")
        temp.rename(dest)
    finally:
        temp.unlink(missing_ok=True)
    return "delivered"


def deliver(project, path, packet=None, allow=None):
    if not re.fullmatch(r"[a-z0-9][a-z0-9-]*", project):
        raise ValueError(f"Project ids use small letters, numbers and dashes. Got {project!r}")
    path = Path(path).resolve(strict=True)
    digest = workspace.sha256(path)
    folder = workspace.safe_local(f"Private/Projects/{project}/07_Delivery")
    if packet:
        bad = cleared(project, path, digest, packet, allow)
        if bad:
            raise ValueError("Not released: " + "; ".join(bad))
        folder = folder / "Masters"
    elif RELEASE.search(path.stem):
        raise ValueError(f"{path.name} is named as a release. Use --master with its packet, or name it as a preview")
    folder.mkdir(parents=True, exist_ok=True)
    dest = folder / path.name
    state = copy(path, dest, digest)
    if state == "delivered":
        log = folder / "delivered.json"
        rows = json.loads(log.read_text(encoding="utf-8")) if log.is_file() else []
        rows.append(dict(file=dest.name, kind="master" if packet else "preview", sha256=digest, bytes=path.stat().st_size, came_from=str(path),
                         date=datetime.now(timezone.utc).isoformat(timespec="seconds")))
        log.write_text(json.dumps(rows, indent=1) + "\n", encoding="utf-8")
    return state, dest


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--master", metavar="PACKET")
    p.add_argument("--allow")
    p.add_argument("project")
    p.add_argument("files", nargs="+")
    a = p.parse_args()
    bad = 0
    for f in a.files:
        try:
            print("%s: %s" % deliver(a.project, f, a.master, a.allow), flush=True)
        except Exception as e:  # anything unclear stops this file
            bad = 1
            print(f"failed: {f}: {e}", file=sys.stderr, flush=True)
    return bad


if __name__ == "__main__":
    sys.exit(main())
