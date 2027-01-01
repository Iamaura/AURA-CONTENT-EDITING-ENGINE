#!/usr/bin/env python3
"""Creative memory: what IAMAURA said about real work, kept with its evidence and easy to find again.

  learn.py add --said "..." --about camera,type --shot type-morph-v001 --evidence <file on the drive> [--verdict approved|rejected|note]
               [--scope look|treatment|release]   an approval says what it covers; only "release" lets a master out
               [--lesson "..."]            said: IAMAURA's own words. lesson: our reading, kept apart
  learn.py find camera                     lessons on a subject, newest first
  learn.py recent [--count 5]

Records live on the media drive in Private/Library/Published/lessons. They are never edited or deleted; a change of mind is a new record.
Only IAMAURA's words make a verdict. A critic's or maker's view is a note.
"""
import argparse
from datetime import datetime, timezone
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import workspace  # noqa: E402

FOLDER = "Private/Library/Published/lessons"


def folder():
    return workspace.safe_local(FOLDER)


def records():
    f = folder()
    files = [p for p in sorted(f.glob("*.json"), reverse=True) if not p.name.startswith("._")] if f.is_dir() else []
    return [json.loads(p.read_text(encoding="utf-8")) for p in files]  # file names hold the time to the microsecond, newest first


SCOPES = ("look", "treatment", "release")


def add(said, about, shot, evidence, verdict="note", lesson="", scope=""):
    if verdict not in ("approved", "rejected", "note"):
        raise ValueError("verdict is approved, rejected or note")
    if not said.strip():
        raise ValueError("Write what IAMAURA actually said")
    if not Path(evidence).exists():
        raise ValueError(f"No evidence at {evidence}. A lesson needs the picture or video it came from")
    proof = Path(evidence)
    if verdict == "approved" and not proof.is_file():
        raise ValueError("An approval is for one exact file. Give that file as the evidence")
    if verdict == "approved" and scope not in SCOPES:
        raise ValueError("Say what the yes covers: --scope look, treatment or release. Liking a shot is a note, not a release")
    now = datetime.now(timezone.utc)
    row = {"date": now.isoformat(timespec="seconds"), "verdict": verdict, "scope": scope, "about": sorted({a.strip().lower() for a in about if a.strip()}),
           "said": said.strip(), "our_reading": lesson.strip(), "shot": shot, "evidence": str(evidence),
           "sha256": workspace.sha256(proof) if proof.is_file() else None}
    f = folder()
    f.mkdir(parents=True, exist_ok=True)
    p = f / f"{now.strftime('%Y%m%dT%H%M%S%f')}.json"
    with p.open("x", encoding="utf-8") as h:
        json.dump(row, h, indent=1, ensure_ascii=False)
    return p


def approved(path):
    """When IAMAURA said yes to releasing this exact file, if that is the latest word on it. Otherwise nothing."""
    digest = workspace.sha256(Path(path))
    last = next((r for r in records() if r.get("sha256") == digest and r["verdict"] != "note"), None)
    return last["date"] if last and last["verdict"] == "approved" and last.get("scope") == "release" else None


def find(word):
    w = word.lower()
    return [r for r in records() if any(w in a for a in r["about"]) or w in (r["said"] + r["our_reading"] + r["shot"]).lower()]


def show(rows):
    for r in rows:
        print(f"{r['date'][:10]}  {r['verdict']:8}  {r['shot']}  [{', '.join(r['about'])}]\n  IAMAURA: {r['said']}"
              + (f"\n  Our reading: {r['our_reading']}" if r["our_reading"] else "") + f"\n  {r['evidence']}")
    if not rows:
        print("Nothing recorded")


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    s = p.add_subparsers(dest="what", required=True)
    a = s.add_parser("add")
    for k in ("said", "about", "shot", "evidence"):
        a.add_argument("--" + k, required=True)
    a.add_argument("--verdict", default="note")
    a.add_argument("--lesson", default="")
    a.add_argument("--scope", default="")
    s.add_parser("find").add_argument("word")
    s.add_parser("recent").add_argument("--count", type=int, default=5)
    x = p.parse_args()
    if x.what == "add":
        print(add(x.said, x.about.split(","), x.shot, x.evidence, x.verdict, x.lesson, x.scope))
    else:
        show(find(x.word) if x.what == "find" else records()[:x.count])
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (OSError, ValueError) as e:
        print(f"Stopped: {e}", file=sys.stderr)
        sys.exit(2)
