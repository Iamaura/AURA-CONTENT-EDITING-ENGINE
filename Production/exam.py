#!/usr/bin/env python3
"""The final exam: our shots beside the A$AP Rocky storyboards, scored by someone who did not make them.

  exam.py list                                         the 12 challenges and where each stands
  exam.py enter <challenge> <our shot.mov> --at 0.4,1.1,1.8 --maker <who built it> --run <their run id>   entry, peak and landing in seconds; makes the board for the critic
  exam.py score <challenge> --critic <name> --run <their run id> --scores 4,3,4,4,3,4,4,3,4,4 --weak "..." [--stop "..."]
  exam.py verdict <challenge> yes|no --said "..."       IAMAURA's own words, never an agent's
  exam.py status                                       the percentage, and what stands between us and 100

A score or a yes belongs to one exact file. Change the file, or score it again, and IAMAURA has to be asked again. Names are typed in, not
proven: this stops mistakes, not someone who means to cheat.

Boards, entries and scores stay on the media drive: the reference stills are other people's work.
The boards compare still frames. Motion and music are judged by playing our shot, then the linked original, at full speed.
"""
import argparse
from datetime import datetime, timezone
import json
import unicodedata
from pathlib import Path
import subprocess
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import workspace  # noqa: E402

HERE = Path(__file__).resolve().parent
EXAM = json.loads((HERE / "benchmark/exam.json").read_text(encoding="utf-8"))
HOME = "Private/Projects/effects-lab/06_Review/Exam"
STILLS = "Private/Projects/world-morphing-research/01_Preproduction/References/IAMAURA-Visual-Research/World-Morphing"


def challenge(name):
    c = next((c for c in EXAM["challenges"] if name in (c["id"], c["skill"])), None)
    if not c:
        raise ValueError("Unknown challenge. Use one of: " + ", ".join(c["id"] for c in EXAM["challenges"]))
    return c


def log(name):
    return workspace.safe_local(f"{HOME}/{name}.json")


def read(name):
    p = log(name)
    return json.loads(p.read_text(encoding="utf-8")) if p.is_file() else {"entries": []}


def write(name, d):
    p = log(name)
    p.parent.mkdir(parents=True, exist_ok=True)
    t = p.with_suffix(".partial")
    t.write_text(json.dumps(d, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    t.replace(p)


def now():
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def points(entry):
    """One challenge is worth 1: nine tenths from the independent score, the last tenth is IAMAURA's yes."""
    if not entry or not entry.get("score") or entry["score"]["stops"]:
        return 0.0
    mine = sum(entry["score"]["points"]) / (4 * len(EXAM["categories"]))
    yes = (entry.get("verdict") or {}).get("yes")
    return 0.0 if yes is False else mine * .9 + (.1 if yes else 0)


def who(name):
    return "".join(ch for ch in unicodedata.normalize("NFKC", name).casefold() if ch.isalnum())


def same_file(entry):
    p = Path(entry["shot"])
    return p.is_file() and workspace.sha256(p) == entry["sha256"]


def current(d):
    if not d["entries"]:
        raise ValueError("Enter a shot first")
    if not same_file(d["entries"][-1]):
        raise ValueError("The shot is missing or has changed since it was entered. Enter it again")
    return d["entries"][-1]


def enter(c, shot, times, maker, run):
    from PIL import Image, ImageDraw
    shot = Path(shot).resolve(strict=True)
    if len(times) != 3:
        raise ValueError("Give three times: entry, peak, landing")
    if not who(maker) or not who(run):
        raise ValueError("Say who built the shot and in which run, so someone else can judge it")
    frames = json.loads((HERE / "visual-research/world-morphing/manifest.json").read_text(encoding="utf-8"))["frames"]
    root = workspace.safe_local(STILLS)
    rows = []
    for ref in c["references"]:
        got = {f["state"]: f for f in frames if f["sequence"] == ref}
        row = []
        for s in ("origin", "transformation", "destination"):
            im = Image.open(root / got[s]["file"]).convert("RGB")
            row.append(im.resize((round(im.width * 300 / im.height), 300)))
        rows.append((f"{ref}  {got['origin']['video']}", row))
    ours = []
    for t in times:
        d = subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-ss", f"{t:.4f}", "-i", str(shot), "-frames:v", "1", "-vf", "scale=-2:900",
                            "-f", "image2pipe", "-c:v", "png", "-"], capture_output=True, check=True).stdout
        if not d:
            raise ValueError(f"No frame at {t}s")
        import io
        ours.append(Image.open(io.BytesIO(d)).convert("RGB"))
    d = read(c["id"])
    n = len(d["entries"]) + 1
    wide = max(sum(i.width for i in r) + 20 for _, r in rows)
    left = sum(i.width for i in ours) + 20
    high = max(960, len(rows) * 330 + 30)
    board = Image.new("RGB", (left + 40 + wide, high), (18, 18, 18))
    pen, x = ImageDraw.Draw(board), 0
    pen.text((4, 8), f"OURS  {c['name']}", "white")
    for im in ours:
        board.paste(im, (x, 30))
        x += im.width + 10
    for i, (name, row) in enumerate(rows):
        x = left + 40
        pen.text((x, i * 330 + 8), name, "white")
        for im in row:
            board.paste(im, (x, i * 330 + 30))
            x += im.width + 10
    out = log(c["id"]).with_name(f"{c['id']}-v{n:03d}.jpg")
    out.parent.mkdir(parents=True, exist_ok=True)
    if out.exists():
        raise ValueError(f"{out} already exists")
    board.save(out, quality=90)
    digest = workspace.sha256(shot)
    no = next((x["verdict"] for x in d["entries"][::-1] if x["sha256"] == digest and x.get("verdict") and not x["verdict"]["yes"]), None)
    d["entries"].append({**({"verdict": no} if no else {}), "version": n, "date": now(), "shot": str(shot), "maker": maker, "maker_run": run, "sha256": digest, "times": times, "board": str(out)})
    write(c["id"], d)
    return out


def score(c, critic, run, marks, weak, stops):
    d = read(c["id"])
    e = current(d)
    if len(marks) != len(EXAM["categories"]) or any(type(m) is not int or m not in range(5) for m in marks):
        raise ValueError("Give ten scores from 0 to 4, in this order: " + ", ".join(EXAM["categories"]))
    if who(critic) in ("", "maker", "self", "lead", who(e["maker"])):
        raise ValueError("The maker cannot score the exam")
    if who(run) in ("", who(e.get("maker_run", ""))):
        raise ValueError("The score must come from a different run than the build. A new name in the same run is still the maker")
    if min(marks) < 4 and not weak:
        raise ValueError("Name what is weak. Points were lost")
    if e.get("score"):  # a new score needs a new yes; a no stands until IAMAURA says otherwise
        e.setdefault("earlier", []).append({"score": e.pop("score"), "verdict": e.get("verdict")})
        if (e.get("verdict") or {}).get("yes"):
            e.pop("verdict")
    e["score"] = {"date": now(), "critic": critic, "run": run, "points": marks, "weak": weak, "stops": stops}
    write(c["id"], d)
    return points(e)


def verdict(c, yes, said):
    d = read(c["id"])
    e = current(d)
    if not e.get("score"):
        raise ValueError("IAMAURA judges after the independent score")
    if not said.strip():
        raise ValueError("Write IAMAURA's own words")
    if e.get("verdict"):
        e.setdefault("earlier", []).append({"verdict": e["verdict"]})
    e["verdict"] = {"date": now(), "yes": yes, "said": said}
    write(c["id"], d)


def standing():
    rows = []
    for c in EXAM["challenges"]:
        e = (read(c["id"])["entries"] or [None])[-1]
        rows.append((c, e, points(e) if e and same_file(e) else 0.0))
    return rows


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    s = p.add_subparsers(dest="what", required=True)
    s.add_parser("list")
    s.add_parser("status")
    a = s.add_parser("enter")
    a.add_argument("challenge"), a.add_argument("shot"), a.add_argument("--at", required=True), a.add_argument("--maker", required=True), a.add_argument("--run", required=True)
    b = s.add_parser("score")
    b.add_argument("challenge"), b.add_argument("--critic", required=True), b.add_argument("--run", required=True), b.add_argument("--scores", required=True)
    b.add_argument("--weak", default=""), b.add_argument("--stop", action="append", default=[])
    v = s.add_parser("verdict")
    v.add_argument("challenge"), v.add_argument("answer", choices=("yes", "no")), v.add_argument("--said", required=True)
    x = p.parse_args()
    if x.what == "enter":
        print(enter(challenge(x.challenge), x.shot, [float(t) for t in x.at.split(",")], x.maker, x.run))
    elif x.what == "score":
        print(f"{score(challenge(x.challenge), x.critic, x.run, [int(m) for m in x.scores.split(',')], x.weak, x.stop):.0%}")
    elif x.what == "verdict":
        verdict(challenge(x.challenge), x.answer == "yes", x.said)
        print("Recorded")
    else:
        rows = standing()
        for c, e, pts in rows:
            state = "not entered" if not e else "file changed, enter again" if not same_file(e) else "waiting for a critic" if not e.get("score") else "waiting for IAMAURA" if not e.get("verdict") else \
                "approved" if e["verdict"]["yes"] else "IAMAURA said no"
            print(f"{pts:5.0%}  {c['name']:22} {state:22} " + (c["prove"] if x.what == "list" else (e or {}).get("score", {}).get("weak", "")))
        print(f"\n{sum(r[2] for r in rows) / len(rows):.0%} of the exam")
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (OSError, ValueError, KeyError, subprocess.CalledProcessError) as e:
        print(f"Stopped: {e}", file=sys.stderr)
        sys.exit(2)
