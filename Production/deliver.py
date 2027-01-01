#!/usr/bin/env python3
"""Put a finished piece on the media drive and prove the copy is exact.

  deliver.py <project-id> <file> [<file> ...]                     a preview or review copy
  deliver.py --master <packet.json> --song <original> <project-id> <file>     the release master

Previews go to Private/Projects/<project-id>/07_Delivery. They are never called master, final or release.
A master goes to 07_Delivery/Masters, and only when the Director's Room packet passes at the delivery stage for this exact file
and IAMAURA's latest recorded word on this exact file is a yes to release it (learn.py add --verdict approved --scope release).
That yes must be newer than the last review. The export, movie and sound checks run again here, the sound against the original song. Planned black, freezes or flashes go in --allow.
An H.264 or HEVC master also needs --like, the render it was made from, because its damage can be invisible to the decoder.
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


def cleared(project, path, digest, packet, allow, song, like):
    """Every reason this file may not go out as a master."""
    import checks
    import director_gate
    import learn
    data = json.loads(Path(packet).read_text(encoding="utf-8"))
    if not isinstance(data, dict):
        raise ValueError("The packet is not a record")
    reviews = []
    bad = director_gate.validate(data, dates=reviews)
    if data.get("stage") != "delivery":
        bad.append("the packet is not at the delivery stage")
    if data.get("project_id") != project:
        bad.append("the packet is for another project")
    if not isinstance(data.get("master"), dict) or data["master"].get("sha256") != digest:
        bad.append("the packet's master is a different file")
    yes = learn.approved(path)
    if not yes:
        bad.append("IAMAURA has no recorded yes to release this exact file")
    elif any(d is None or director_gate.when(yes) < d for d in reviews):
        bad.append("a review is newer than IAMAURA's recorded yes; ask again")
    if bad:
        return bad
    if not song:
        return ["name the original song with --song, so the sound can be compared"]
    if digest in [workspace.sha256(Path(x)) for x in (song, like) if x]:
        return ["a master cannot be compared with itself. Name the real song and the render it was made from"]
    note = json.loads(workspace.safe_local(data["source_audio_check"]["path"]).read_text(encoding="utf-8"))
    if note.get("original_sha256") != workspace.sha256(Path(song)):
        return ["the sound report was made against a different original"]
    if not like and checks.probe(path)[0]["codec_name"] in ("h264", "hevc"):
        return ["a phone-format master can hide picture damage. Name the render it was made from with --like"]
    first = []
    if like and checks.probe(like)[1]:  # tiny gaps and clicks show in the render's own sound, not after compression
        first = ["In the render: " + x for x in checks.sound(like, song, note["at"])]
    return first + checks.export(path) + checks.movie(path, None, allow, like) + checks.sound(path, song, note["at"])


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
        try:
            dest.open("x").close()  # takes the name only if nobody else has it
        except FileExistsError:
            raise ValueError(f"{dest.name} appeared during the copy. Nothing was replaced")
        try:
            temp.replace(dest)
        except OSError:
            if dest.is_file() and not dest.stat().st_size:
                dest.unlink()  # our own empty placeholder
            raise
    finally:
        temp.unlink(missing_ok=True)
    return "delivered"


def deliver(project, path, packet=None, allow=None, song=None, like=None):
    if not re.fullmatch(r"[a-z0-9][a-z0-9-]*", project):
        raise ValueError(f"Project ids use small letters, numbers and dashes. Got {project!r}")
    path = Path(path).resolve(strict=True)
    digest = workspace.sha256(path)
    folder = workspace.safe_local(f"Private/Projects/{project}/07_Delivery")
    if packet:
        bad = cleared(project, path, digest, packet, allow, song, like)
        if bad:
            raise ValueError("Not released: " + "; ".join(bad))
        folder = folder / "Masters"
    elif RELEASE.search(path.stem):
        raise ValueError(f"{path.name} is named as a release. Use --master with its packet, or name it as a preview")
    if path.name.casefold() == "delivered.json" or path.name.startswith("."):
        raise ValueError(f"{path.name} is a name the delivery list needs. Rename it")
    folder.mkdir(parents=True, exist_ok=True)
    dest, log = folder / path.name, folder / "delivered.json"
    rows = json.loads(log.read_text(encoding="utf-8")) if log.is_file() else []  # an unreadable list stops before anything is copied
    if not isinstance(rows, list):
        raise ValueError("The delivery list is not a list. Look at delivered.json first")
    state = copy(path, dest, digest)
    if not any(r.get("file") == dest.name and r.get("sha256") == digest for r in rows):
        rows.append(dict(file=dest.name, kind="master" if packet else "preview", sha256=digest, bytes=path.stat().st_size, came_from=str(path),
                         date=datetime.now(timezone.utc).isoformat(timespec="seconds")))
        log.write_text(json.dumps(rows, indent=1) + "\n", encoding="utf-8")
    return state, dest


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--master", metavar="PACKET")
    p.add_argument("--allow")
    p.add_argument("--song")
    p.add_argument("--like")
    p.add_argument("project")
    p.add_argument("files", nargs="+")
    a = p.parse_args()
    bad = 0
    for f in a.files:
        try:
            print("%s: %s" % deliver(a.project, f, a.master, a.allow, a.song, a.like), flush=True)
        except Exception as e:  # anything unclear stops this file
            bad = 1
            print(f"failed: {f}: {e}", file=sys.stderr, flush=True)
    return bad


if __name__ == "__main__":
    sys.exit(main())
