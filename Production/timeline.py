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
SONG = "THE SONG CHANGED"  # the one change that stops the work by itself
STILLS = (".png", ".jpg", ".jpeg", ".tif", ".tiff", ".webp", ".heic")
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
        try:
            r = Fraction(x)
        except ZeroDivisionError:
            raise ValueError(f"not a rate: {x!r}")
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
        # A plain path: Resolve 21.2.2 refuses the whole timeline when media is written as file://
        return otio.schema.Clip(name, otio.schema.ExternalReference(str(file), span(0, total)), span(start, count), metadata={"aura": note} if note else {})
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

def media_path(url):
    """A media address as a plain path. Apps write both /a b.mov and file:///a%20b.mov for one file. Anything else is left as written."""
    u = urlparse(url or "")
    return unquote(u.path) if u.scheme == "file" and u.netloc in ("", "localhost") and not (u.query or u.fragment) else url


def resting(e):
    """An effect Resolve lists on a clip but has switched off, such as the Dynamic Zoom it writes on every clip."""
    return Reader.kind(e) == "Effect" and ((e.get("metadata") or {}).get("Resolve_OTIO") or {}).get("Enabled") is False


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
        self.whole = self.facts(t["tracks"], "the whole edit", Fraction(0))
        self.whole["notes"].append(self.meta(t, "the whole edit"))
        self.tracks, self.odd, count = [], [], {}
        for x in tracks:
            kind = x.get("kind")
            count[kind] = count.get(kind, 0) + 1
            name = f"{str(kind)[:1]}{count[kind]}"
            if self.kind(x) != "Track" or kind not in ("Video", "Audio"):
                self.odd.append(json.dumps(x, sort_keys=True))
                self.note("blocked", name, f"{self.kind(x)} {kind or ''} is not a picture or sound track".replace("  ", " "))
                continue
            facts = self.facts(x, name, Fraction(0))
            if x.get("source_range"):
                facts["extras"].append("trimmed " + json.dumps(x["source_range"], sort_keys=True))
                self.note("blocked", name, "the track itself is trimmed")
            self.tracks.append(dict(facts, kind=kind, place=name, number=count[kind], items=self.items(x, name)))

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
            own = ((e.get("metadata") or {}).get("Resolve_OTIO") or {}).get("Effect Name")
            what = self.kind(e) + (f" x{e['time_scalar']}" if "time_scalar" in e else f" {own or e.get('effect_name') or e.get('name') or ''}".rstrip())
            if resting(e):
                self.note("mapped", where, f"effect {what} is there but switched off")
                continue
            names.append(what)
            self.note("blocked", where, f"effect {what}")
        if x.get("enabled") is False:
            names.append("switched off")
            self.note("blocked", where, "switched off")
        return names

    def meta(self, x, where):
        """Private notes other apps leave. Kept apart by app, compared, but not understood."""
        m = {k: json.dumps(v, sort_keys=True) for k, v in (x.get("metadata") or {}).items()}
        others = sorted(set(m) - {"aura"})
        if others:
            self.note("unread", where, "notes from " + ", ".join(others))
        return m

    def facts(self, x, where, zero):
        """What anything on a timeline can carry besides its place: effects, markers, notes."""
        marks = []
        for m in x.get("markers") or []:
            r = m["marked_range"]
            marks.append((m.get("name") or "", self.frames(r["start_time"], where) - zero, self.frames(r["duration"], where), m.get("color"), m.get("comment") or ""))
        live = [e for e in x.get("effects") or [] if not resting(e)]
        return dict(extras=self.extras(x, where), settings=[self.bare(e) for e in live], markers=marks,
                    resting=[json.dumps(e, sort_keys=True) for e in x.get("effects") or [] if resting(e)],
                    notes=[self.meta(x, where)] + [self.meta(m, where) for m in (x.get("markers") or []) + live])

    @staticmethod
    def bare(x):
        return json.dumps({k: v for k, v in x.items() if k != "metadata"}, sort_keys=True)

    def items(self, track, place):
        out, at, seen = [], Fraction(0), {}
        children = track.get("children") or []
        for i, c in enumerate(children):
            kind, name = self.kind(c), c.get("name") or self.kind(c)
            seen[name] = seen.get(name, 0) + 1
            label = name + (f" (use {seen[name]})" if seen[name] > 1 else "") + (f" on {place}" if place not in ("V1", "A1") else "")
            row = dict(type=kind, name=name, label=label, at=at, frames=Fraction(0))
            if kind == "Transition":
                row.update(extras=self.extras(c, label), notes=[self.meta(c, label)])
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
            row.update({"in": self.frames(use["start_time"], label), "frames": self.frames(use["duration"], label), "file": media_path(ref.get("target_url"))})
            row.update(self.facts(c, label, row["in"]))
            row["notes"].insert(0, self.meta(ref, label))
            row["media"] = [] if self.kind(ref) in ("ExternalReference", "MissingReference", "") else [self.bare(ref)]
            row["media"] += [f"{k} {self.bare(v)}" for k, v in sorted((refs or {}).items()) if v is not ref and k != c.get("active_media_reference_key")]
            row["rate"] = exact_rate(use["duration"]["rate"])[0]
            if track["kind"] == "Video" and row["rate"] != self.rate:
                self.note("mapped", label, f"its frames are counted at {row['rate']}, the edit at {self.rate}")
            if self.kind(ref) == "ExternalReference" and not have:
                self.note("blocked", label, "the length of its file is not written down, so its frames cannot be checked")
            if row["frames"] <= 0:
                raise ValueError(f"{label}: no length")
            if track["kind"] == "Video" and row["frames"].denominator != 1:
                self.note("blocked", label, f"is {row['frames']} frames long, so it ends between frames")
            if kind == "Clip" and ref and self.kind(ref) not in ("ExternalReference", "MissingReference"):
                self.note("blocked", label, f"media is a {self.kind(ref)}")
            held = Path(row["file"] or "").suffix.lower() in STILLS and have and self.frames(have["duration"], label) == 1
            if have and not held:  # one still picture can be held for any length
                row["spare"] = (row["in"] - self.frames(have["start_time"], label),
                                self.frames(have["start_time"], label) + self.frames(have["duration"], label) - row["in"] - row["frames"])
            for k, v in ((c.get("metadata") or {}).get("aura") or {}).items():
                self.note("mapped", label, "the clip's own frame rate changes" if k == "uneven" else f"{k.replace('_', ' ')} is {v}, the edit is {self.rate}")
            at += row["frames"]
            out.append(row)
        for i, row in enumerate(out):  # transitions may not use more of a clip than there is
            if row["type"] in ("Clip", "Gap"):
                taken = (out[i - 1]["after"] if i and out[i - 1]["type"] == "Transition" else 0) + \
                        (out[i + 1]["before"] if i + 1 < len(out) and out[i + 1]["type"] == "Transition" else 0)
                if taken > row["frames"]:
                    self.note("blocked", row["label"], f"is {row['frames']} frames long, but transitions use {taken} of it")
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
            if ".." in (r["file"] or "").split("/"):
                bad.append(f"{where}: unsafe media path")
            elif not r["file"] or not Path(r["file"]).is_file():
                bad.append(f"{where}: its media is missing")
            if r.get("spare") and min(r["spare"]) < 0:
                bad.append(f"{where}: asks for frames its file does not have")
    short = silence(t)
    if short >= 1:
        bad.append(f"The song ends {short} frames before the picture")
    return bad + [f"{where}: {what}" for level, where, what in t.notes if level == "blocked"]


def silence(t):
    """How many frames of picture come after the song, which is the first sound track. None when that track is empty or absent."""
    def end(kind):
        return max([r["at"] + r["frames"] for x in t.tracks if x["kind"] == kind and (kind == "Video" or x["number"] == 1)
                    for r in x["items"] if r["type"] == "Clip"] or [0])
    return max(end("Video") - end("Audio"), Fraction(0)) if end("Audio") else Fraction(0)


def heard(t):
    """What plays, and when, in seconds. Two cuts that run straight on are one sound, and silence after the end is not a change."""
    out = []
    for x in (x for x in t.tracks if x["kind"] == "Audio"):
        rows = []
        for r in (r for r in x["items"] if r["type"] in ("Clip", "Gap")):
            last, at = rows[-1] if rows else None, r["at"] / t.rate
            row = dict(file=r.get("file") if r["type"] == "Clip" else "silence", start=r["in"] / t.rate if r["type"] == "Clip" else 0, at=at, length=r["frames"] / t.rate,
                       extras=r["extras"], settings=r["settings"])
            on = last and all(last[k] == row[k] for k in ("file", "extras", "settings"))
            if on and (row["file"] == "silence" or last["start"] + last["length"] == row["start"]):
                last["length"] += row["length"]
            else:
                rows.append(row)
        while rows and rows[-1]["file"] == "silence":
            rows.pop()
        out += [(x["number"], r["file"], r["start"], r["at"], r["extras"], r["settings"]) for r in rows]
    return out


def pairs(a, b):
    """The same clip in both edits. Two uses of one name are told apart by file and trim first, then by order.
    A clip left over with the same file, trim and place under another name was renamed: Resolve names clips after their files."""
    def key(r, *more):
        return [r[k] for k in ("file", "in", "frames", *more)]
    a, b, out = list(a), list(b), []
    for same in (lambda x, y: x["name"] == y["name"] and key(x) == key(y), lambda x, y: x["name"] == y["name"],
                 lambda x, y: x["file"] and key(x, "at", "track") == key(y, "at", "track")):
        for x in list(a):
            y = next((y for y in b if same(x, y)), None)
            if y:
                out.append((x, y))
                a.remove(x)
                b.remove(y)
    return out, a, b


def lost(x, y):
    """Notes that were there and are gone or different. An app adding its own notes is no change to the edit."""
    return sorted({k for m, n in zip(x, y) for k in m if n.get(k) != m[k]})


def differ(x, y):
    d = [f"renamed to {y['name']}"] if x.get("name") != y.get("name") else []
    if x["extras"] != y["extras"]:
        d.append(f"effects {', '.join(x['extras']) or 'none'} to {', '.join(y['extras']) or 'none'}")
    elif x.get("settings") != y.get("settings"):
        d.append("effect settings changed")
    if any(e not in y.get("resting", []) for e in x.get("resting", [])):
        d.append("a switched-off effect was lost or changed")
    if x.get("markers") != y.get("markers"):
        d.append("markers changed")
    if x.get("media") != y.get("media"):
        d.append("made or second media changed")
    if lost(x["notes"], y["notes"]):
        d.append("notes lost or changed from " + ", ".join(lost(x["notes"], y["notes"])))
    return d


def compare(old, new):
    a, b, out = Reader(old), Reader(new), []
    if a.rate != b.rate:
        out.append(f"Frame rate: {a.rate} to {b.rate}")
    if a.start != b.start:
        out.append(f"Start time: {a.start} to {b.start} seconds")
    out += [f"The whole edit: {d}" for d in differ(a.whole, b.whole)]
    if a.odd != b.odd:
        out.append("Tracks we cannot read changed")

    def rows(t, kind, *types):
        return [dict(r, track=x["number"]) for x in t.tracks if x["kind"] == kind for r in x["items"] if r["type"] in types]

    def lengths(t, kind):
        return {x["place"]: sum(r["frames"] for r in x["items"]) for x in t.tracks if x["kind"] == kind}
    for kind, word in (("Video", "Picture"), ("Audio", "Song")):
        x, y = lengths(a, kind), lengths(b, kind)
        whole_cut = [max(list(n.values()) or [0]) for n in (x, y)]
        if whole_cut[0] != whole_cut[1]:
            out.append(f"{word} length: {whole_cut[0]} to {whole_cut[1]} frames")
        if len(x) != len(y):
            out.append(f"{word} tracks: {len(x)} to {len(y)}")
        out += [f"{k} length: {x[k]} to {y[k]} frames" for k in x if k in y and x[k] != y[k] and [x[k], y[k]] != whole_cut]
    there = {x["place"]: x for x in b.tracks}
    for x in a.tracks:
        if x["place"] in there:
            out += [f"{x['place']}: {d}" for d in differ(x, there[x["place"]])]
    if heard(a) != heard(b):
        out.append(SONG + ": another file, start or position")
    elif silence(b) / b.rate - silence(a) / a.rate >= 1 / b.rate:
        out.append(SONG + f": it now ends {silence(b)} frames before the picture")
    both, gone, fresh = pairs(rows(a, "Video", "Clip"), rows(b, "Video", "Clip"))
    out += [f"{r['label']} was removed" for r in gone] + [f"{r['label']} is new" for r in fresh]
    for x, y in sorted(both, key=lambda p: (p[0]["track"], p[0]["at"])):
        d = [f"{w} {x[w]} to {y[w]}" for w in ("at", "in", "frames", "track", "rate") if x[w] != y[w] and not (w == "rate" and a.rate != b.rate)]
        if x["file"] != y["file"]:
            d.append("different file")
        if x.get("spare") != y.get("spare") and "frames" not in " ".join(d) and x["in"] == y["in"]:
            d.append("the length written for its file changed")
        d += differ(x, y)
        if d:
            out.append(f"{x['label']}: " + ", ".join(d))
    both, gone, fresh = pairs(rows(a, "Audio", "Clip"), rows(b, "Audio", "Clip"))
    out += [f"Sound {r['label']} was removed" for r in gone] + [f"Sound {r['label']} is new" for r in fresh]
    for x, y in both:
        d = [f"frames {x['frames']} to {y['frames']}"] if x["frames"] / a.rate != y["frames"] / b.rate else []
        d += [q for q in differ(x, y) if not q.startswith("effects")]
        if d:
            out.append(f"Sound {x['label']}: " + ", ".join(d))
    for kind, word in (("Video", "Empty spaces"), ("Audio", "Silences")):
        gaps = [rows(t, kind, "Gap") for t in (a, b)]
        seen = [[(r["track"], r["at"] / t.rate, r["frames"] / t.rate) for r in g] for g, t in zip(gaps, (a, b))]
        if seen[0] != seen[1] or any(differ(x, y) for x, y in zip(*gaps)):
            out.append(f"{word} changed")
    for kind, word in (("Video", "Transitions"), ("Audio", "Sound transitions")):
        moves = [rows(t, kind, "Transition") for t in (a, b)]
        seen = [[(r["track"], r["at"], r["style"], r["before"], r["after"], r["extras"]) for r in m] for m in moves]
        if seen[0] != seen[1] or any(lost(x["notes"], y["notes"]) for x, y in zip(*moves)):
            out.append(f"{word} changed" + (f": {len(moves[0])} to {len(moves[1])}" if len(moves[0]) != len(moves[1]) else ""))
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
    return 1 if (any(f.startswith(SONG) for f in found) if a.what == "compare" else found) else 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (OSError, ValueError, KeyError, TypeError, AttributeError) as e:
        print(f"Stopped: {e}", file=sys.stderr)
        sys.exit(2)
