#!/usr/bin/env python3
"""From the real recording to checked words, then to a brief that stands on them. Nothing here guesses a time.

  lyrics.py align draft.json --out cues.json [--lyrics written.txt]     draft.json comes from transcribe.swift
  lyrics.py frames cues.json --clip take.mov                            exact frame of every timed word, from the clip's own frame times
  lyrics.py mark cues.json --word 12 --start 31.47 --by <who listened>  a person's timing; the old one is kept
  lyrics.py ready cues.json --words 12,13                               may these words carry type? only when a person has checked them
  lyrics.py compare cues.json marks.csv [--fps 30] [--all]              distance from hand marks, within two frames or not
  lyrics.py brief brief.json [--stage pitch|chosen]                     is the brief built on this take

Written lyrics win over what the Mac heard. A word that was not heard has no time until a person gives one.
Words, times and briefs are private: they stay on the media drive, and what is printed here is numbers and flags only.
"""
import argparse
import csv
from datetime import datetime, timezone
from difflib import SequenceMatcher
from fractions import Fraction
import json
from pathlib import Path
import re
import statistics
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import av  # noqa: E402

SURE, CLOSE = .6, 2


class Stop(ValueError):
    """A reason that is safe to print: it never holds a word from the song."""


NUMBERS = dict(zip("0 1 2 3 4 5 6 7 8 9 10".split(), "zero one two three four five six seven eight nine ten".split()))


def plain(w):
    w = re.sub(r"[^\w]", "", str(w).casefold().replace("’", "'"))
    return NUMBERS.get(w, w)


def near(a, b):
    a, b = plain(a), plain(b)
    return 1.0 if a == b and a else SequenceMatcher(None, a, b, autojunk=False).ratio()


def pair(a, b):
    """Line two word lists up in order. Returns index pairs; None where one side has nothing."""
    n, m = len(a), len(b)
    cost = [[i + j if not i or not j else 0 for j in range(m + 1)] for i in range(n + 1)]
    for i in range(1, n + 1):
        for j in range(1, m + 1):
            like = near(a[i - 1], b[j - 1])
            change = 0 if like == 1 else 1.2 - like * .7 if like > .5 else 2.1  # unlike words are never called a match
            cost[i][j] = min(cost[i - 1][j - 1] + change, cost[i - 1][j] + 1, cost[i][j - 1] + 1)
    out, i, j = [], n, m
    while i or j:
        if i and j:
            like = near(a[i - 1], b[j - 1])
            change = 0 if like == 1 else 1.2 - like * .7 if like > .5 else 2.1
            if abs(cost[i][j] - cost[i - 1][j - 1] - change) < 1e-9:
                i, j = i - 1, j - 1
                out.append((i, j))
                continue
        if i and abs(cost[i][j] - cost[i - 1][j] - 1) < 1e-9:
            i -= 1
            out.append((i, None))
        else:
            j -= 1
            out.append((None, j))
    return out[::-1]


def align(draft, written=None):
    heard = draft["words"]
    for h in heard:
        if not all(isinstance(h.get(k), (int, float)) and not isinstance(h.get(k), bool) for k in ("start", "end")) or not 0 <= h["start"] <= h["end"] < 1e6:
            raise Stop("The draft has a word without a real start and end")
    lines = [w for w in re.findall(r"\S+", re.sub(r"\[[^\]]*\]", " ", written or "")) if plain(w)]
    rows, last = [], None
    for i, j in pair(lines, [h["word"] for h in heard]) if written else [(None, j) for j in range(len(heard))]:
        h = heard[j] if j is not None else None
        row = dict(id=len(rows) + 1, word=lines[i] if i is not None else h["word"], start=h and h["start"], end=h and h["end"], sure=h and h.get("sure", 0), flags=[],
                   checked_by=None, history=[])
        if h is None:
            row["flags"].append("not heard")
        else:
            if written and i is None:
                row["flags"].append("not in the written lyrics")
            elif written and plain(row["word"]) != plain(h["word"]):
                row["flags"].append("heard as something else")
                row["heard"] = h["word"]
            if not (row["sure"] or 0) >= SURE:
                row["flags"].append("unsure")
            if last is not None and h["start"] < last - .02:
                row["flags"].append("overlaps the word before")
            last = max(last or 0, h["end"])
        rows.append(row)
    if written:  # the same words sung twice but heard once: nobody can say which one was heard
        text = [(plain(x["word"]), x) for x in rows if "not in the written lyrics" not in x["flags"]]
        beside = lambda i: {(d, text[i + d][0]) for d in (-1, 1) if 0 <= i + d < len(text)}
        gone = [i for i, (_, x) in enumerate(text) if x["start"] is None]
        for i, (w, x) in enumerate(text):
            if x["start"] is not None and any(text[g][0] == w and (all(y["start"] is None for _, y in text[min(g, i) + 1:max(g, i)]) or beside(g) & beside(i) or all(w in {b for _, b in beside(k)} for k in (g, i))) for g in gone):
                x["flags"].append("could be another repeat")
    return dict(schema=1, status="draft: nothing may carry type until a person has checked it", lyrics="written by the artist" if written else "heard by the Mac only", words=rows)


def add_frames(cues, times, source=None):
    """The picture on screen at each start, using the clip's own frame times, whatever its rate."""
    end = times[-1] + (times[-1] - times[-2] if len(times) > 1 else 0)
    for w in cues["words"]:
        t = w["start"]
        w["flags"] = [f for f in w["flags"] if f != "outside the clip"]
        w["frame"] = None if t is None or t < 0 or Fraction(t) > end else av.frame_at(times, t)
        if t is not None and w["frame"] is None and "outside the clip" not in w["flags"]:
            w["flags"].append("outside the clip")
    cues["clip"] = dict(frames=len(times), sha256=source)
    return cues


def steady(rate, count):
    """Frame times for an exact rate such as 30000/1001."""
    r = Fraction(rate)
    if r <= 0:
        raise Stop("The rate must be above zero")
    return [n / r for n in range(count)]


def mark(cues, ident, start, by):
    w = next((w for w in cues["words"] if w["id"] == ident), None)
    if not w:
        raise Stop(f"No word {ident}")
    if not by.strip():
        raise Stop("Say who listened")
    if not 0 <= start < 36000:
        raise Stop("Give the start in seconds")
    w["history"].append({k: w.get(k) for k in ("start", "checked_by", "checked_on")})
    w.update(start=start, checked_by=by.strip(), checked_on=datetime.now(timezone.utc).isoformat(timespec="seconds"))
    if w["end"] is None or w["end"] < start:
        w["end"] = None
    w.pop("frame", None)  # the old frame belonged to the old time
    w["flags"] = [f for f in w["flags"] if f not in ("unsure", "not heard", "outside the clip", "out of order", "could be another repeat")]
    timed = [x for x in cues["words"] if x["start"] is not None]
    at = timed.index(w)
    if at and timed[at - 1]["start"] > start or at + 1 < len(timed) and timed[at + 1]["start"] < start:
        w["flags"].append("out of order")
    return w


def ready(cues, ids):
    """Reasons these words may not carry type yet."""
    bad, by = [], {w["id"]: w for w in cues["words"]}
    for i in ids or []:
        w = by.get(i)
        if not w:
            bad.append(f"Word {i} does not exist")
        elif w["start"] is None:
            bad.append(f"Word {i} has no time. It was not heard; listen and mark it")
        elif "out of order" in w["flags"]:
            bad.append(f"Word {i} starts before the word in front of it or after the next one. Listen again")
        elif not str(w["checked_by"] or "").strip():
            bad.append(f"Word {i} has not been checked by a person" + (f" ({', '.join(w['flags'])})" if w["flags"] else ""))
        elif w.get("frame") is None:
            bad.append(f"Word {i} has no frame. Run lyrics.py frames again")
    return bad or ([] if ids else ["No words named"])


def exact(t):
    """A time without the tiny rounding error a computer adds to decimals."""
    return Fraction(t).limit_denominator(10 ** 7)


def compare(cues, marks, fps=30):
    """marks: [(word, seconds)] by ear. Distances in frames; positive is late."""
    timed = [w for w in cues["words"] if w["start"] is not None]
    step, rows, lost = 1 / Fraction(fps), [], 0
    for i, j in pair([m[0] for m in marks], [w["word"] for w in timed]):
        if i is not None and j is not None:
            rows.append((i + 1, timed[j]["id"], float((exact(timed[j]["start"]) - exact(marks[i][1])) / step)))
        elif i is not None:
            lost += 1
    off = [abs(r[2]) for r in rows]
    return dict(marks=len(marks), matched=len(rows), not_found=lost, within_two=sum(x <= CLOSE + 1e-4 for x in off),
                median=round(statistics.median(off), 2) if off else None, worst=round(max(off), 1) if off else None,
                outside=[dict(mark=a, word=b, frames=round(c, 1)) for a, b, c in rows if abs(c) > CLOSE + 1e-4], complete=bool(rows) and not lost and all(x <= CLOSE + 1e-4 for x in off))


def real_date(text):
    try:
        return datetime.fromisoformat(str(text)[:10]).date() <= datetime.now().date()
    except ValueError:
        return False


def brief(b, stage="pitch", source=None):
    """A brief must point back at what was seen and heard in this exact take. It cannot tell a wise idea from an empty one."""
    if stage not in ("pitch", "chosen"):
        raise Stop("The stage is pitch or chosen")
    bad, many = [], lambda t, n: len(str(t or "").split()) >= n
    src = b.get("source") if isinstance(b.get("source"), dict) else {}
    clip = Path(source or src.get("path") or "")
    if not clip.is_file():
        return ["The take is not there, so nothing can be said to come from it"]
    if av.fingerprint(clip) != src.get("sha256"):
        bad.append("The brief was written from a different version of the take")
    length = float(av.probe(clip)[2].get("duration") or 0)
    seen = {}
    for n, o in enumerate(b.get("observations") or [], 1):
        ok = isinstance(o, dict) and o.get("kind") in ("heard", "seen", "measured") and all(isinstance(o.get(k), (int, float)) for k in ("from", "to")) and \
            0 <= o["from"] < o["to"] <= length + .05 and many(o.get("what"), 3) and str(o.get("by") or "").strip()
        if not ok or o.get("id") in (None, "", *seen):
            bad.append(f"Observation {n} needs its own id, a kind, real times inside the take, a few words of what, and by whom")
        else:
            seen[o["id"]] = o["kind"]
    if not {"heard", "seen"} <= set(seen.values()):
        bad.append("At least one thing heard and one thing seen are needed")
    if not b.get("readings"):
        bad.append("No reading of what the song means")
    for r in b.get("readings") or []:
        if not many(r.get("means"), 2) or not r.get("from") or not set(r["from"]) <= set(seen):
            bad.append("A reading of the lyric is empty or does not say which observations it comes from")
    ideas = b.get("concepts") or []
    if len(ideas) < 3:
        bad.append("Three concepts are needed")
    if len({str(c.get("id") or "").strip() for c in ideas} - {""}) != len(ideas):
        bad.append("Every concept needs its own id")
    for n, c in enumerate(ideas, 1):
        uses = [u for u in c.get("uses") or [] if u in seen]
        if not many(c.get("rule"), 4) or len(set(uses)) < 2 or len(uses) != len(c.get("uses") or []):
            bad.append(f"Concept {n} needs a full rule and two or more real observations")
    for i, x in enumerate(ideas):
        for y in ideas[i + 1:]:
            p, q = ({plain(w) for w in str(z.get("rule")).split()} for z in (x, y))
            if p and q and len(p & q) / len(p | q) > .6:
                bad.append(f"Concepts {i + 1} and {ideas.index(y) + 1} have nearly the same rule")
    if stage == "chosen":
        c = b.get("choice") if isinstance(b.get("choice"), dict) else {}
        if c.get("concept") in (None, "") or c["concept"] not in [x.get("id") for x in ideas] or not plain(c.get("said") or "") or not real_date(c.get("date")):
            bad.append("IAMAURA has not chosen: name the concept, the words and the date")
    return bad


def summary(cues):
    w = cues["words"]
    flags = {}
    for x in w:
        for f in x["flags"]:
            flags[f] = flags.get(f, 0) + 1
    return dict(words=len(w), timed=sum(x["start"] is not None for x in w), checked=sum(bool(x["checked_by"]) for x in w), flags=flags)


def save(path, data, new=False):
    path = Path(path)
    if new:
        with path.open("x", encoding="utf-8") as h:
            json.dump(data, h, indent=1, ensure_ascii=False)
    else:
        t = path.with_suffix(".partial")
        t.write_text(json.dumps(data, indent=1, ensure_ascii=False), encoding="utf-8")
        t.replace(path)


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    s = p.add_subparsers(dest="what", required=True)
    for name, extra in (("align", ["--out", "--lyrics"]), ("frames", ["--clip"]), ("mark", ["--word", "--start", "--by"]), ("ready", ["--words"]),
                        ("compare", ["marks", "--fps"]), ("brief", ["--stage"])):
        q = s.add_parser(name)
        q.add_argument("file")
        for e in extra:
            q.add_argument(e, **({} if e in ("marks", "--lyrics", "--fps", "--stage") else {"required": True}))
    s.choices["compare"].add_argument("--all", action="store_true")
    a = p.parse_args()
    d = json.loads(Path(a.file).read_text(encoding="utf-8"))
    bad = []
    if a.what == "align":
        c = align(d, Path(a.lyrics).read_text(encoding="utf-8") if a.lyrics else None)
        save(a.out, c, True)
        print(json.dumps(summary(c)))
    elif a.what == "frames":
        save(a.file, add_frames(d, av.clock(a.clip), av.fingerprint(a.clip)))
        print(json.dumps(summary(d)))
    elif a.what == "mark":
        mark(d, int(a.word), float(a.start), a.by)
        save(a.file, d)
        print(f"Word {a.word} marked. Run lyrics.py frames again")
    elif a.what == "ready":
        bad = ready(d, [int(x) for x in a.words.split(",")])
    elif a.what == "compare":
        rows = list(csv.DictReader(open(a.marks, encoding="utf-8-sig", newline="")))
        r = compare(d, [(x["word"], Fraction(x.get("seconds") or x["time_s"])) for x in rows], a.fps or 30)
        print(json.dumps(r if a.all else {k: v for k, v in r.items() if k != "outside"}))
        return 0 if r["complete"] else 1
    else:
        bad = brief(d, a.stage or "pitch")
    if a.what in ("ready", "brief"):
        print("\n".join("Fix: " + b for b in bad) or "Ready")
    return 1 if bad else 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except Stop as e:
        print(f"Stopped: {e}", file=sys.stderr)
        sys.exit(2)
    except Exception as e:  # unreadable means not ready; the details could hold lyrics, so they are not shown
        print(f"Stopped: {type(e).__name__}. Check the file's layout", file=sys.stderr)
        sys.exit(2)
