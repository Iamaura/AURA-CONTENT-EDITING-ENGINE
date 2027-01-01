#!/usr/bin/env python3
"""The edit as a plain file, so shots and markers can move between apps and every change can be checked. Uses OpenTimelineIO.

  timeline.py build cut.json --out cut.otio      make a timeline file (Resolve: File > Import > Timeline)
  timeline.py check cut.otio                     empty space and missing media
  timeline.py compare old.otio new.otio          what changed: length, song, every moved or trimmed clip

cut.json: {"fps": 30, "name": "...", "audio": {"file": "...", "in": 0}, "shots": [
  {"id": "S01", "file": "/full/path.mov", "in": 0, "frames": 65, "markers": [{"at": 27, "name": "OUT"}]}]}
Timelines name private files and lyrics, so they stay on the media drive. Run with python3.12.
"""
import argparse
import json
from pathlib import Path
import sys
from urllib.parse import unquote, urlparse

sys.path.insert(0, str(Path(__file__).resolve().parent))
import checks  # noqa: E402
import workspace  # noqa: E402

sys.path.append(str(workspace.safe_local("Private/Library/Tools/python")))
import opentimelineio as otio  # noqa: E402
from opentimelineio.opentime import RationalTime, TimeRange  # noqa: E402


def build(cfg):
    fps = cfg["fps"]

    def span(a, n):
        return TimeRange(RationalTime(a, fps), RationalTime(n, fps))

    def clip(name, file, start, count, need_sound=False):
        file = Path(file).resolve(strict=True)
        _, a, info = checks.probe(file)
        if need_sound and not a:
            raise ValueError(f"{file.name} has no sound")
        total = round(float(info["duration"]) * fps)
        if start < 0 or count < 1 or start + count > total:
            raise ValueError(f"{name}: wants frames {start} to {start + count}, the file has {total}")
        return otio.schema.Clip(name, otio.schema.ExternalReference(file.as_uri(), span(0, total)), span(start, count))
    t = otio.schema.Timeline(cfg["name"])
    v = otio.schema.Track("Picture", kind=otio.schema.TrackKind.Video)
    if len({s["id"] for s in cfg["shots"]}) != len(cfg["shots"]):
        raise ValueError("Every shot needs its own id")
    for s in cfg["shots"]:
        c = clip(s["id"], s["file"], s["in"], s["frames"])
        for m in s.get("markers", []):
            c.markers.append(otio.schema.Marker(m["name"], span(s["in"] + m["at"], 1)))
        v.append(c)
    t.tracks.append(v)
    if cfg.get("audio"):
        a = otio.schema.Track("Song", kind=otio.schema.TrackKind.Audio)
        a.append(clip("Song", cfg["audio"]["file"], cfg["audio"]["in"], sum(s["frames"] for s in cfg["shots"]), True))
        t.tracks.append(a)
    return t


def rows(path):
    out = []
    t = otio.adapters.read_from_file(str(path))  # keep hold of it, or its tracks vanish while being read
    for track in t.tracks:
        for c in track:
            if isinstance(c, otio.schema.Transition):
                continue
            r = track.trimmed_range_of_child(c)
            out.append({"kind": track.kind, "gap": isinstance(c, otio.schema.Gap), "name": c.name or "Gap", "at": round(r.start_time.value),
                        "frames": round(r.duration.value), "in": round(c.trimmed_range().start_time.value),
                        "file": getattr(getattr(c, "media_reference", None), "target_url", None)})
    return out


def check(path):
    bad = []
    for r in rows(path):
        where = f"{r['name']} at frame {r['at']}"
        if r["gap"]:
            bad.append(f"{where}: empty space of {r['frames']} frames")
        elif not r["file"] or not Path(unquote(urlparse(r["file"]).path)).is_file():
            bad.append(f"{where}: its media is missing")
    return bad


def compare(old, new):
    a, b, out = rows(old), rows(new), []
    for kind, word in (("Video", "Picture"), ("Audio", "Song")):
        n = [sum(r["frames"] for r in x if r["kind"] == kind) for x in (a, b)]
        if n[0] != n[1]:
            out.append(f"{word} length: {n[0]} to {n[1]} frames")
    song = [[(r["file"], r["in"], r["at"]) for r in x if r["kind"] == "Audio"] for x in (a, b)]
    if song[0] != song[1]:
        out.append("THE SONG CHANGED: another file, start or position")
    a, b = ({r["name"]: r for r in x if r["kind"] == "Video" and not r["gap"]} for x in (a, b))
    out += [f"{k} was removed" for k in a if k not in b] + [f"{k} is new" for k in b if k not in a]
    for k in [k for k in a if k in b]:
        d = [f"{w} {a[k][w]} to {b[k][w]}" for w in ("at", "in", "frames") if a[k][w] != b[k][w]]
        if a[k]["file"] != b[k]["file"]:
            d.append("different file")
        if d:
            out.append(f"{k}: " + ", ".join(d))
    return out


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    s = p.add_subparsers(dest="what", required=True)
    b = s.add_parser("build")
    b.add_argument("cut")
    b.add_argument("--out", required=True)
    s.add_parser("check").add_argument("file")
    c = s.add_parser("compare")
    c.add_argument("old")
    c.add_argument("new")
    a = p.parse_args()
    if a.what == "build":
        if Path(a.out).exists():
            raise ValueError(f"{a.out} already exists. Keep every version")
        otio.adapters.write_to_file(build(json.loads(Path(a.cut).read_text(encoding="utf-8"))), a.out)
        print(a.out)
        return 0
    found = check(a.file) if a.what == "check" else compare(a.old, a.new)
    print("\n".join(found) or ("Clean" if a.what == "check" else "No change"))
    return 1 if (found if a.what == "check" else any("SONG" in f for f in found)) else 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (OSError, ValueError, KeyError) as e:
        print(f"Stopped: {e}", file=sys.stderr)
        sys.exit(2)
