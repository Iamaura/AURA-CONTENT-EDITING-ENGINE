#!/usr/bin/env python3
"""Put a finished piece on the media drive and prove the copy is exact.

  deliver.py <project-id> <file> [<file> ...]

Goes to Private/Projects/<project-id>/07_Delivery. Never overwrites, and never deletes the copy on the Mac:
Resolve may be linked to it. Every delivery is listed in delivered.json beside the files.
"""
from datetime import datetime, timezone
import json
from pathlib import Path
import re
import shutil
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import workspace  # noqa: E402


def deliver(project, path):
    if not re.fullmatch(r"[a-z0-9][a-z0-9-]*", project):
        raise ValueError(f"Project ids use small letters, numbers and dashes. Got {project!r}")
    path = Path(path).resolve(strict=True)
    folder = workspace.safe_local(f"Private/Projects/{project}/07_Delivery")
    folder.mkdir(parents=True, exist_ok=True)
    dest, digest = folder / path.name, workspace.sha256(path)
    if dest.exists():
        if workspace.sha256(dest) == digest:
            return "already there", dest
        raise ValueError(f"A different {dest.name} is already delivered. Give this one a new version number")
    temp = dest.with_name(f".partial-{dest.name}")
    try:
        shutil.copyfile(path, temp)
        if workspace.sha256(temp) != digest:
            raise ValueError(f"{dest.name} did not copy correctly")
        temp.rename(dest)
    finally:
        temp.unlink(missing_ok=True)
    log = folder / "delivered.json"
    rows = json.loads(log.read_text(encoding="utf-8")) if log.is_file() else []
    rows.append(dict(file=dest.name, sha256=digest, bytes=path.stat().st_size, came_from=str(path),
                     date=datetime.now(timezone.utc).isoformat(timespec="seconds")))
    log.write_text(json.dumps(rows, indent=1) + "\n", encoding="utf-8")
    return "delivered", dest


def main():
    if len(sys.argv) < 3:
        print(__doc__)
        return 2
    bad = 0
    for f in sys.argv[2:]:
        try:
            print("%s: %s" % deliver(sys.argv[1], f), flush=True)
        except (OSError, ValueError) as e:
            bad = 1
            print(f"failed: {f}: {e}", file=sys.stderr, flush=True)
    return bad


if __name__ == "__main__":
    sys.exit(main())
