#!/usr/bin/env python3
"""The edit as a plain file, so shots and markers can move between apps and every change can be checked.

  timeline.py build cut.json --out cut.otio      make a timeline file (Resolve: File > Import > Timeline)
  timeline.py check cut.otio                     empty space, missing media, frames a file does not have, features we cannot carry
  timeline.py compare old.otio new.otio          what changed: length, song, every moved or trimmed clip, transitions, markers
  timeline.py parity sent.otio returned.otio     the same, for a trip through another app: any difference is a failure
  timeline.py report cut.otio                    the exact reading: rate, places, spare frames, what was mapped or not understood

cut.json: {"fps": 30, "name": "...", "audio": {"file": "...", "in": 0}, "shots": [
  {"id": "S01", "file": "/full/path.mov", "in": 0, "frames": 65, "markers": [{"at": 27, "name": "OUT"}]}]}
Write uneven-decimal rates as fractions: "fps": "24000/1001". Time is counted in exact fractions, never decimals. Frames count
from 0 and the end frame is not included. A clip whose own frame rate changes is refused unless its shot says "uneven": true.
Reading needs nothing installed; build uses OpenTimelineIO from the media drive (run it with python3.12).
Timelines name private files and lyrics, so they stay on the media drive.
"""
import argparse
from fractions import Fraction
import json
from pathlib import Path
import sys
from urllib.parse import unquote, urlparse

sys.path.insert(0, str(Path(__file__).resolve().parent))
import av  # noqa: E402
import workspace  # noqa: E402

NTSC = [Fraction(n * 1000, 1001) for n in (24, 30, 48, 60, 120)]
NEAR = Fraction(1, 200)  # 23.98 is a label for 24000/1001; 24 is ten times further away than this


def __getattr__(name):
    """OpenTimelineIO, only when something is built."""
    if name != "otio":
        raise AttributeError(name)
    sys.path.append(str(workspace.safe_local("Private/Library/Tools/python")))
    import opentimelineio
    globals()["otio"] = opentimelineio
    return opentimelineio


# ---- exact time ----

def exact_rate(x):
    """A frame or sample rate as an exact fraction, and how far the written number was from it."""
    if isinstance(x, bool) or x is None:
        raise ValueError(f"not a rate: {x!r}")
    if isinstance(x, (str, int, Fraction)):
        r = Fraction(x)
        if r <= 0 or isinstance(x, str) and "." in x:
            raise ValueError(f"not a rate: {x!r}")
        return r, Fraction(0)
    if x != x or x in (float("inf"), float("-inf")) or x <= 0:
        raise ValueError(f"not a rate: {x!r}")
    if x == int(x):
        return Fraction(int(x)), Fraction(0)
    best = min(NTSC, key=lambda r: abs(r - Fraction(x)))
    if abs(best - Fraction(x)) > NEAR:
        raise ValueError(f"{x} is not a rate we know exactly")
    return best, Fraction(0) if float(best) == x else abs(best - Fraction(x))


def build_rate(x):
    if isinstance(x, float) and x != int(x):
        raise ValueError(f"Write the frame rate as a fraction, like 24000/1001, not {x}")
    return exact_rate(x)[0]


def whole(x, what):
    if type(x) is not int:
        raise ValueError(f"{what} must be a whole number of frames, not {x!r}")
    return x


# ---- make ----

def build(cfg):
    otio = __getattr__("otio")
    RationalTime, TimeRange = otio.opentime.RationalTime, otio.opentime.TimeRange
    fps = build_rate(cfg["fps"])

    def span(a, n):
        return TimeRange(RationalTime(a, float(fps)), RationalTime(n, float(fps)))

    def clip(name, file, start, count, sound=False, uneven=False):
        file = Path(file).resolve(strict=True)
        v, a, info = av.probe(file)
        whole(start, f"{name} in")
        whole(count, f"{name} length")
        note = {}
        if sound:
            if not a:
                raise ValueError(f"{file.name} has no sound")
            total = round(Fraction(info["duration"]) * fps)
        else:
            if not v:
                raise ValueError(f"{file.name} has no picture")
            times = av.clock(file)
            if av.uneven(times, Fraction(v["time_base"])):
                if uneven is not True:
                    raise ValueError(f"{name}: {file.name} changes its frame rate inside the clip. Make an even copy, or say \"uneven\": true")
                note["uneven"] = True
            own = Fraction(v["r_frame_rate"])
            if own == fps and not note:
                total = len(times)  # the real number of pictures, not a rounded length
            else:
                total = int(Fraction(v.get("duration") or info["duration"]) * fps + Fraction(1, 1000))
                note["source_rate"] = str(own)
        if start < 0 or count < 1 or start + count > total:
            raise ValueError(f"{name}: wants frames {start} to {start + count}, the file has {total}")
        return otio.schema.Clip(name, otio.schema.ExternalReference(file.as_uri(), span(0, total)), span(start, count), metadata={"aura": note} if note else {})
    t = otio.schema.Timeline(cfg["name"])
    v = otio.schema.Track("Picture", kind=otio.schema.TrackKind.Video)
    if len({s["id"] for s in cfg["shots"]}) != len(cfg["shots"]):
        raise ValueError("Every shot needs its own id")
    for s in cfg["shots"]:
        c = clip(s["id"], s["file"], s["in"], s["frames"], uneven=s.get("uneven", False))
        for m in s.get("markers", []):
            if not 0 <= whole(m["at"], f"{s['id']} marker") < s["frames"]:
                raise ValueError(f"{s['id']}: marker {m['name']} is outside the shot")
            c.markers.append(otio.schema.Marker(m["name"], span(s["in"] + m["at"], 1)))
        v.append(c)
    t.tracks.append(v)
    if cfg.get("audio"):
        a = otio.schema.Track("Song", kind=otio.schema.TrackKind.Audio)
        a.append(clip("Song", cfg["audio"]["file"], cfg["audio"]["in"], sum(s["frames"] for s in cfg["shots"]), sound=True))
        t.tracks.append(a)
    return t


# ---- read ----

class Reader:
    """A timeline file in exact numbers. Anything not carried over is written down in .notes as mapped or blocked."""

    def __init__(self, path):
        self.notes, self.rate = [], None
        t = json.loads(Path(path).read_text(encoding="utf-8"))
        if not isinstance(t, dict) or self.kind(t) != "Timeline" or self.kind(t.get("tracks") or {}) != "Stack":
            raise ValueError(f"{Path(path).name} is not a timeline file")
        tracks = t["tracks"].get("children") or []
        order = sorted(tracks, key=lambda x: x.get("kind") != "Video")
        for c in (c for x in order for c in x.get("children") or [] if (c.get("source_range") or {}).get("duration")):
            self.rate = exact_rate(c["source_range"]["duration"]["rate"])[0]  # the first picture clip sets the edit's rate
            break
        if self.rate is None:
            raise ValueError(f"{Path(path).name} has no clip with a length")
        self.start = self.time(t.get("global_start_time"), "timeline start") or Fraction(0)
        self.extras(t["tracks"], "the whole edit")
        self.tracks, count = [], {}
        for x in tracks:
            kind = x.get("kind")
            count[kind] = count.get(kind, 0) + 1
            name = f"{str(kind)[:1]}{count[kind]}"
            if self.kind(x) != "Track" or kind not in ("Video", "Audio"):
                self.note("blocked", name, f"{self.kind(x)} {kind or ''} is not a picture or sound track".replace("  ", " "))
                continue
            self.extras(x, name)
            if x.get("source_range"):
                self.note("blocked", name, "the track itself is trimmed")
            self.tracks.append(dict(kind=kind, place=name, number=count[kind], items=self.items(x, name)))

    @staticmethod
    def kind(x):
        return str(x.get("OTIO_SCHEMA", "")).split(".")[0]

    def note(self, level, where, what):
        self.notes.append((level, where, what))

    def time(self, x, where):
        """Seconds, exactly."""
        if x is None:
            return None
        rate, off = exact_rate(x["rate"])
        if off:
            self.note("mapped", where, f"rate {x['rate']} read as {rate}, off by {float(off):.2g}")
        v = x["value"]
        if isinstance(v, bool) or not isinstance(v, (int, float)) or v != v or v in (float("inf"), float("-inf")):
            raise ValueError(f"{where}: not a time: {v!r}")
        near = Fraction(round(v))
        if near != Fraction(v):
            if abs(near - Fraction(v)) > Fraction(1, 10 ** 6):
                near = Fraction(v).limit_denominator(10 ** 6)
            if near != Fraction(v):
                self.note("mapped", where, f"{v!r} read as {near}")
        return near / rate

    def frames(self, x, where):
        t = self.time(x, where)
        return None if t is None else t * self.rate

    def extras(self, x, where):
        """Names of the effects on something. None of them survive as plain cuts, so each one blocks."""
        names = []
        for e in x.get("effects") or []:
            what = self.kind(e) + (f" x{e['time_scalar']}" if "time_scalar" in e else f" {e.get('effect_name') or e.get('name') or ''}".rstrip())
            names.append(what)
            self.note("blocked", where, f"effect {what}")
        if x.get("enabled") is False:
            names.append("switched off")
            self.note("blocked", where, "switched off")
        return names

    def items(self, track, place):
        out, at, seen = [], Fraction(0), {}
        children = track.get("children") or []
        for i, c in enumerate(children):
            kind, name = self.kind(c), c.get("name") or self.kind(c)
            seen[name] = seen.get(name, 0) + 1
            label = name + (f" (use {seen[name]})" if seen[name] > 1 else "") + (f" on {place}" if place not in ("V1", "A1") else "")
            row = dict(type=kind, name=name, label=label, at=at, frames=Fraction(0), extras=self.extras(c, label))
            if kind == "Transition":
                row.update(style=c.get("transition_type"), before=self.frames(c["in_offset"], label), after=self.frames(c["out_offset"], label))
                if not (0 < i < len(children) - 1 and self.kind(children[i - 1]) != "Transition" != self.kind(children[i + 1])):
                    self.note("blocked", label, "a transition that is not between two clips")
                out.append(row)
                continue
            if kind not in ("Clip", "Gap"):
                raise ValueError(f"{label}: {kind} inside a track cannot be read as a plain cut")
            refs = c.get("media_references")
            ref = (refs.get(c.get("active_media_reference_key")) if refs else c.get("media_reference")) or {}
            have = ref.get("available_range")
            use = c.get("source_range") or have
            if not use:
                raise ValueError(f"{label}: no length")
            row.update({"in": self.frames(use["start_time"], label), "frames": self.frames(use["duration"], label), "file": ref.get("target_url")})
            if row["frames"] <= 0:
                raise ValueError(f"{label}: no length")
            if track["kind"] == "Video" and row["frames"].denominator != 1:
                self.note("blocked", label, f"is {row['frames']} frames long, so it ends between frames")
            if kind == "Clip" and ref and self.kind(ref) not in ("ExternalReference", "MissingReference"):
                self.note("blocked", label, f"media is a {self.kind(ref)}")
            if have:
                row["spare"] = (row["in"] - self.frames(have["start_time"], label),
                                self.frames(have["start_time"], label) + self.frames(have["duration"], label) - row["in"] - row["frames"])
            row["markers"] = [(m.get("name") or "", self.frames(m["marked_range"]["start_time"], label) - row["in"]) for m in c.get("markers") or []]
            for k, v in ((c.get("metadata") or {}).get("aura") or {}).items():
                self.note("mapped", label, "the clip's own frame rate changes" if k == "uneven" else f"{k.replace('_', ' ')} is {v}, the edit is {self.rate}")
            at += row["frames"]
            out.append(row)
        for i, row in enumerate(out):  # a transition needs real frames past each cut
            if row["type"] == "Transition" and 0 < i < len(out) - 1:
                for side, item, want in ((1, out[i - 1], row["after"]), (0, out[i + 1], row["before"])):
                    if item["type"] == "Clip" and item.get("spare") and item["spare"][side] < want:
                        self.note("blocked", row["label"], f"needs {want} spare frames of {item['label']}, which has {item['spare'][side]}")
        return out


def check(path):
    t = Reader(path)
    bad = []
    for r in (r for x in t.tracks for r in x["items"]):
        where = f"{r['label']} at frame {r['at']}"
        if r["type"] == "Gap":
            bad.append(f"{where}: empty space of {r['frames']} frames")
        elif r["type"] == "Clip":
            url = urlparse(r["file"] or "")
            if url.scheme not in ("file", "") or url.netloc not in ("", "localhost") or not url.path or not Path(unquote(url.path)).is_file():
                bad.append(f"{where}: its media is missing")
            if r.get("spare") and min(r["spare"]) < 0:
                bad.append(f"{where}: asks for frames its file does not have")
    return bad + [f"{where}: {what}" for level, where, what in t.notes if level == "blocked"]


def pairs(a, b):
    """The same clip in both edits. Two uses of one name are told apart by file and trim first, then by order."""
    a, b, out = list(a), list(b), []
    for same in (lambda x, y: (x["file"], x["in"], x["frames"]) == (y["file"], y["in"], y["frames"]), lambda x, y: True):
        for x in list(a):
            y = next((y for y in b if y["name"] == x["name"] and same(x, y)), None)
            if y:
                out.append((x, y))
                a.remove(x)
                b.remove(y)
    return out, a, b


def compare(old, new):
    a, b, out = Reader(old), Reader(new), []
    if a.rate != b.rate:
        out.append(f"Frame rate: {a.rate} to {b.rate}")
    if a.start != b.start:
        out.append(f"Start time: {a.start} to {b.start} seconds")

    def rows(t, kind):
        return [dict(r, track=x["number"]) for x in t.tracks if x["kind"] == kind for r in x["items"]]

    def length(t, kind):
        return max([sum(r["frames"] for r in x["items"]) for x in t.tracks if x["kind"] == kind] or [0])
    for kind, word in (("Video", "Picture"), ("Audio", "Song")):
        n = [length(t, kind) for t in (a, b)]
        if n[0] != n[1]:
            out.append(f"{word} length: {n[0]} to {n[1]} frames")
        count = [sum(x["kind"] == kind for x in t.tracks) for t in (a, b)]
        if count[0] != count[1]:
            out.append(f"{word} tracks: {count[0]} to {count[1]}")
    song = [[(r["track"], r["file"], r["in"] / t.rate, r["at"] / t.rate, r["extras"]) for r in rows(t, "Audio") if r["type"] == "Clip"] for t in (a, b)]
    if song[0] != song[1]:
        out.append("THE SONG CHANGED: another file, start or position")
    clips = [[r for r in rows(t, "Video") if r["type"] == "Clip"] for t in (a, b)]
    both, gone, fresh = pairs(*clips)
    out += [f"{r['label']} was removed" for r in gone] + [f"{r['label']} is new" for r in fresh]
    for x, y in sorted(both, key=lambda p: (p[0]["track"], p[0]["at"])):
        d = [f"{w} {x[w]} to {y[w]}" for w in ("at", "in", "frames", "track") if x[w] != y[w]]
        if x["file"] != y["file"]:
            d.append("different file")
        if x["extras"] != y["extras"]:
            d.append(f"effects {', '.join(x['extras']) or 'none'} to {', '.join(y['extras']) or 'none'}")
        if x["markers"] != y["markers"]:
            d.append("markers changed")
        if d:
            out.append(f"{x['label']}: " + ", ".join(d))
    for kind, word in (("Video", "Transitions"), ("Audio", "Sound transitions")):
        moves = [[(r["track"], r["at"], r["style"], r["before"], r["after"]) for r in rows(t, kind) if r["type"] == "Transition"] for t in (a, b)]
        if moves[0] != moves[1]:
            out.append(f"{word} changed: {len(moves[0])} to {len(moves[1])}" if len(moves[0]) != len(moves[1]) else f"{word} changed")
    return out


def parity(sent, back):
    """After a trip through another app. Everything must come back, and nothing may be in a form we cannot read."""
    return compare(sent, back) + [f"{name}, {where}: {what}" for name, p in (("sent", sent), ("returned", back))
                                  for level, where, what in Reader(p).notes if level == "blocked"]


def report(path):
    t = Reader(path)
    out = [f"rate {t.rate}, starts at {t.start} s"]
    for x in t.tracks:
        for r in x["items"]:
            line = f"{x['place']} {r['label']}: at {r['at']}"
            if r["type"] == "Transition":
                line += f", {r['style']}, {r['before']} before and {r['after']} after the cut"
            else:
                line += f" to {r['at'] + r['frames']}, source {r['in']} to {r['in'] + r['frames']}"
                line += f", spare {r['spare'][0]} before and {r['spare'][1]} after" if r.get("spare") else ""
            out.append(line)
    return out + [f"{level.upper()}  {where}: {what}" for level, where, what in t.notes]


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    s = p.add_subparsers(dest="what", required=True)
    b = s.add_parser("build")
    b.add_argument("cut")
    b.add_argument("--out", required=True)
    for name in ("check", "report"):
        s.add_parser(name).add_argument("file")
    for name in ("compare", "parity"):
        c = s.add_parser(name)
        c.add_argument("old")
        c.add_argument("new")
    a = p.parse_args()
    if a.what == "build":
        if Path(a.out).exists():
            raise ValueError(f"{a.out} already exists. Keep every version")
        made = build(json.loads(Path(a.cut).read_text(encoding="utf-8")))
        __getattr__("otio").adapters.write_to_file(made, a.out)
        print(a.out)
        return 0
    if a.what == "report":
        print("\n".join(report(a.file)))
        return 0
    found = check(a.file) if a.what == "check" else (compare if a.what == "compare" else parity)(a.old, a.new)
    print("\n".join(found) or ("Clean" if a.what == "check" else "No change"))
    return 1 if (any("SONG" in f for f in found) if a.what == "compare" else found) else 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (OSError, ValueError, KeyError, TypeError, AttributeError) as e:
        print(f"Stopped: {e}", file=sys.stderr)
        sys.exit(2)
