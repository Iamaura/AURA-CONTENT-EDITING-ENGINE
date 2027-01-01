#!/usr/bin/env python3
"""Checks that should never depend on someone remembering. Each one only reads, and says what to fix.

  checks.py source <clip>                     can we use it: size, frame rate, sound, steady timing
  checks.py frames <folder> --range 944-1008  missing, empty, odd-sized or frozen frames in a render
  checks.py movie <file> [--frames 65] [--allow planned.json]   every frame: count, timing, black, frozen, repeated, flashing, damaged
  checks.py sound <master> <original> --at 31.4667   the whole song, both sides, against the original [--exact] [--report out.json]
  checks.py kept <new.mov> <old.mov>          the last version still exists and is a different file
  checks.py export <master>                   ready to deliver: size, codec, colour tags, sound
  checks.py repo                              nothing private or broken is about to go public
  checks.py preview <before> <after> --out sheet.jpg [--at 31.4667]   the same moments before and after an effect
  checks.py push                              used by .githooks/pre-push; reads what Git is about to send
  checks.py hook                              used by .claude/settings.json; reads the event from stdin

Exit 0 means clean, 1 means fix something, 2 means the check could not run. Passing is not approval.
"""
import argparse
import ast
import json
import os
from pathlib import Path
import re
import subprocess
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import av  # noqa: E402
import gitguard  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]


def run(*cmd):
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode:
        raise ValueError((r.stderr or r.stdout).strip()[-300:] or f"{cmd[0]} failed")
    return r


probe = av.probe


def source(path):
    v, a, _ = probe(path)
    bad = []
    if not v:
        return ["No picture in this file"]
    if min(v["width"], v["height"]) < 1080:
        bad.append(f"Small picture: {v['width']}x{v['height']}. Ask for the camera original")
    bad += [f["text"] + ". Mark words by time, not by counting frames" for f in av.uneven(av.clock(path), av.Fraction(v["time_base"]))]
    if not a:
        bad.append("No sound. Words cannot be matched by ear")
    return bad


def whole_png(data):
    """Every part of the picture is there and its checksum is right."""
    import zlib
    if data[:8] != b"\x89PNG\r\n\x1a\n":
        return False
    i, body = 8, False
    while i + 12 <= len(data):
        n = int.from_bytes(data[i:i + 4], "big")
        part = data[i + 4:i + 8 + n]
        if len(part) != n + 4 or zlib.crc32(part) != int.from_bytes(data[i + 8 + n:i + 12 + n], "big"):
            return False
        body = body or part[:4] == b"IDAT"
        if part[:4] == b"IEND":
            return body
        i += 12 + n
    return False


def frames(folder, first, last, allow=None):
    import hashlib
    found, sizes, before = [], {}, None
    for n in range(first, last + 1):
        p = Path(folder) / f"{n:04d}.png"
        data = p.read_bytes() if p.is_file() else None
        if data is None or not whole_png(data):
            found.append(dict(kind="file", a=n, b=n, text=f"Frame {n} is " + ("missing" if data is None else "damaged or half written")))
            before = None
            continue
        sizes.setdefault((int.from_bytes(data[16:20], "big"), int.from_bytes(data[20:24], "big")), n)
        h = hashlib.sha256(data).digest()
        if h == before:
            if found and found[-1]["kind"] == "freeze" and found[-1]["b"] == n - 1:
                found[-1]["b"] = n
            else:
                found.append(dict(kind="freeze", a=n - 1, b=n))
            found[-1]["text"] = f"Frames {found[-1]['a']}-{n} are identical"
        before = h
    if len(sizes) > 1:
        found.append(dict(kind="file", a=first, b=last, text=f"Frames have different sizes: {sorted(sizes)}"))
    extra = [p.name for p in Path(folder).glob("[0-9]*.png") if p.stem.isdigit() and not first <= int(p.stem) <= last]
    if extra:
        found.append(dict(kind="file", a=first, b=last, text=f"{len(extra)} frames outside {first}-{last}, such as {sorted(extra)[0]}"))
    return av.excuse(found, allowed(allow))


def allowed(path):
    """Planned black, freezes, repeats or flashes: [{"kind": "flash", "from": 12, "to": 12, "why": "...", "approved_by": "..."}]"""
    if not path:
        return []
    x = json.loads(Path(path).read_text(encoding="utf-8"))
    if not isinstance(x, list):
        raise ValueError("The exceptions file is a list")
    return x


def movie(path, count=None, allow=None):
    return av.excuse(av.picture(path, count), allowed(allow))


def sound(master, original, at, exact=False, report=None):
    """The same song for the whole length, on both sides. Limits are at the top of av.py."""
    r = av.sound_report(master, original, at, exact)
    if report:
        with open(report, "x", encoding="utf-8") as h:
            json.dump(r, h, indent=1)
    return r["faults"]


def kept(new, old):
    import hashlib
    for p in (new, old):
        if not Path(p).is_file():
            return [f"{p} is not there. Keep every shown version"]
    h = [hashlib.sha256(Path(p).read_bytes()).hexdigest() for p in (new, old)]
    return ["Both files are the same. The new version was not written"] if h[0] == h[1] else []


def export(path):
    v, a, _ = probe(path)
    bad = []
    if (v["width"], v["height"]) not in ((1080, 1920), (2160, 3840), (1920, 1080), (3840, 2160)):
        bad.append(f"Unusual size {v['width']}x{v['height']}")
    if v.get("color_space") != "bt709" or v.get("color_transfer") != "bt709":
        bad.append("Colour is not tagged Rec.709. It can look washed out on phones")
    if v["codec_name"] not in ("h264", "hevc", "prores"):
        bad.append(f"Unusual codec {v['codec_name']}")
    if v["codec_name"] == "h264" and v.get("pix_fmt") != "yuv420p":
        bad.append("This h264 file will not play on every phone. Use yuv420p")
    if not a:
        bad.append("No sound in the master")
    return bad


def links(md):
    bad = []
    text = re.sub(r"```.*?```|`[^`]*`", "", md.read_text(encoding="utf-8"), flags=re.S)
    for l in re.findall(r"\]\(([^)\s]+)\)", text):
        l = l.split("#")[0].replace("%20", " ")
        if l and not re.match(r"[a-z]+:", l) and not (md.parent / l).exists():
            bad.append(f"{md.relative_to(ROOT)} links to {l}, which is not there")
    return bad


def one(path):
    """Is this text file sound?"""
    path = Path(path).resolve()
    if not path.is_file() or ROOT not in path.parents:
        return []
    bad, name = [], path.relative_to(ROOT)
    try:
        if path.suffix == ".json":
            json.loads(path.read_text(encoding="utf-8"))
        elif path.suffix == ".py":
            ast.parse(path.read_text(encoding="utf-8"))
        elif path.suffix == ".md":
            bad += links(path)
    except (ValueError, SyntaxError) as e:
        bad.append(f"{name} is broken: {e}")
    return bad


def repo():
    """Staged files, unsent commits, and whatever is lying unsaved in the folder."""
    git = lambda *a: run("git", "-C", str(ROOT), *a).stdout
    bad = gitguard.about_to_go(ROOT)
    names = set(git("diff", "--name-only", "--diff-filter=d", "HEAD", "-z").split("\0")) | set(git("ls-files", "-o", "--exclude-standard", "-z").split("\0"))
    allowed = gitguard.galleries(ROOT)
    for n in sorted(x for x in names if x):
        p = ROOT / n
        if p.is_symlink():
            why = gitguard.judge(n, "120000", str(p.readlink()).encode(), allowed)
        elif p.is_file():
            why = gitguard.judge(n, "100644", p.read_bytes(), allowed)
            bad += one(p)
        else:
            continue
        bad += [f"{n} {why}"] if why else []
    return sorted(set(bad))


def preview(before, after, out, at=0.0):
    """Five moments of a shot: before on top, after below."""
    v, _, f = probe(after)
    n, w = float(f["duration"]), round(420 * v["width"] / v["height"] / 2) * 2
    pick = f"fps={5 / n:.6f}:start_time=0,scale={w}:420:force_original_aspect_ratio=increase,crop={w}:420,setsar=1,tile=5x1"
    run("ffmpeg", "-nostdin", "-v", "error", "-n", "-ss", f"{at:.5f}", "-t", f"{n:.5f}", "-i", str(before), "-i", str(after), "-filter_complex",
        f"[0:v]{pick}[a];[1:v]{pick}[b];[a][b]vstack", "-frames:v", "1", "-update", "1", str(out))
    return []


KEPT = re.compile(r"/(07_Delivery|02_Media|06_Review)/")
REACT = re.compile(r"(?i)\b(i (love|like|hate|don'?t like)|good stuff|looks? (good|bad|off|fake|cheap|amazing)|approved?|that'?s (it|fire|hard|trash|wack)|"
                   r"too (fast|slow|dark|bright|much|big|small)|not feeling)\b")


def spoken(command):
    """The command without text that is only being saved to a file. Kept whole if any shell could run that text."""
    out, lines = [], iter(command.split("\n"))
    for line in lines:
        out.append(line)
        for quote, end in re.findall(r"<<-?\s*(['\"]?)(\w+)\1", line):
            body = []
            for x in lines:
                if x.strip() == end:
                    break
                body.append(x)
            if not quote and re.search(r"\$\(|`", "\n".join(body)):
                out += body  # the shell runs these parts while saving
    short = "\n".join(out)
    return command if re.search(r"\b(sh|bash|zsh|dash|ksh|eval|source|ssh|xargs)\b", short) else short


def words(command):
    """The command as separate parts, with simple NAME=value variables filled in."""
    import shlex
    out, names = [], {}
    for line in re.split(r"&&|\|\||[;|\n&]", spoken(command)):
        try:
            w = shlex.split(line)
        except ValueError:
            w = line.split()
        w = [re.sub(r"\$\{?(\w+)[^}/\s]*\}?" if "${" in x else r"\$(\w+)", lambda m: names.get(m[1], m[0]), x) for x in w]
        while w and (m := re.fullmatch(r"(\w+)=(.*)", w[0])):  # only at the front; later ones belong to the command
            names[m[1]] = m[2]
            w = w[1:]
        out.append(w)
    return [w for w in out if w]


def holds(path):
    """Is this, or anything just inside it, a place where shown versions or originals are kept?"""
    return bool(KEPT.search(str(path) + "/")) or path.is_dir() and any(
        (q / d).exists() for d in ("07_Delivery", "02_Media", "06_Review") for q in [path, *[x for x in list(path.iterdir())[:400] if x.is_dir()]])


def guard(command, cwd="."):
    """Stop a command that would lose an original or a version someone has already seen."""
    bad, here = [], Path(cwd)
    reach = lambda x: Path(os.path.normpath(here / Path(x).expanduser()))
    for w in words(command):
        while w and Path(w[0]).name in ("sudo", "command", "exec", "nohup", "env", "time", "nice"):
            w = w[1:]
        if not w:
            continue
        tool, args = Path(w[0]).name, [x for x in w[1:] if not x.startswith("-")]
        if tool == "cd" and args:
            here = reach(args[0])
            continue
        losing = args if tool in ("rm", "unlink", "trash", "rmdir", "shred", "truncate") else args[:-1] if tool == "mv" else \
            args[:1] if tool == "find" and ({"-delete"} & set(w) or "rm" in w) else []
        bad += [f"{x} is or holds a delivered file, a review copy or an original. Keep it, and ask IAMAURA before removing or moving it"
                for x in losing if holds(reach(x))]
        over = [w[i + 1] for i, x in enumerate(w[:-1]) if re.fullmatch(r"\d?>\|?", x)] + [x.lstrip(">") for x in w if re.match(r">[^>&]", x)]
        over += [w[-1]] if tool == "ffmpeg" and "-y" in w or tool in ("cp", "mv", "ditto") and "-n" not in w else []
        for x in over:
            p = reach(x)
            if p.is_dir() and tool in ("cp", "mv") and args:
                p = p / Path(args[0]).name
            if KEPT.search(str(p)) and p.is_file():
                bad.append(f"{x} already exists. Save a new version number")
    return bad


def first_use(path):
    """Look at a clip the first time it is used and remember its details on the media drive."""
    import hashlib
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    import workspace
    try:
        folder = workspace.safe_local("Private/Library/Media/Checked")
    except ValueError:
        return []
    s = path.stat()
    note = folder / (hashlib.sha256(f"{path}|{s.st_size}|{int(s.st_mtime)}".encode()).hexdigest()[:20] + ".json")
    if note.exists():
        return []
    v, a, f = probe(path)
    bad = source(path)
    folder.mkdir(parents=True, exist_ok=True)
    v = v or {}
    note.write_text(json.dumps({"file": str(path), "bytes": s.st_size, "width": v.get("width"), "height": v.get("height"), "codec": v.get("codec_name"),
                                "rate": v.get("r_frame_rate"), "seconds": f.get("duration"), "sound": bool(a), "fix": bad}, indent=1), encoding="utf-8")
    return bad


def made(command, cwd, since=900):
    """After a command: check each movie, frame folder or timeline it wrote, and each clip it used for the first time."""
    import time
    bad, now = [], time.time()
    for w in words(command):
        after = {w[i]: w[i + 1] for i in range(len(w) - 1) if w[i].startswith("-")}
        before = after.get("--in") or after.get("--a") or after.get("-i")
        before = Path(cwd, before) if before else None
        if before and before.is_file() and before.suffix.lower() in (".mov", ".mp4", ".m4v"):
            bad += [f"{before.name}, first use: {b}" for b in first_use(before)]
        target = after.get("--out") or (w[-1] if Path(w[0]).name == "ffmpeg" else None)
        if not target:
            continue
        p = Path(cwd, target)
        if not p.exists() or p == before or now - p.stat().st_mtime > since:
            continue
        if p.is_file() and p.suffix.lower() in (".mov", ".mp4"):
            bad += [f"{p.name}: {b}" for b in movie(p)]
            if before and before.is_file():
                sheet = p.with_name(p.stem + "-before-after.jpg")
                if not sheet.exists():
                    try:
                        preview(before, p, sheet, float(after.get("--audio-at") or after.get("-ss") or 0))
                    except ValueError as e:
                        bad.append(f"{p.name}: no before-and-after sheet ({str(e)[-80:]})")
        elif p.suffix == ".otio":
            older = sorted((q for q in p.parent.glob("*.otio") if q != p and not q.name.startswith("._")), key=lambda q: q.stat().st_mtime)
            tool = str(Path(__file__).with_name("timeline.py"))
            jobs = [["check", str(p)]] + ([["compare", str(older[-1]), str(p)]] if older else [])
            for job in jobs:
                t = subprocess.run(["python3.12", tool, *job], capture_output=True, text=True)
                if t.returncode:
                    bad += [f"{p.name}: {x}" for x in (t.stdout or t.stderr).strip().splitlines()]
        elif p.is_dir():
            nums = sorted(int(q.stem) for q in p.glob("[0-9][0-9][0-9][0-9].png"))
            if len(nums) > 20:  # a handful is a test, not a render
                bad += [f"{p.name}: {b}" for b in frames(p, nums[0], nums[-1])]
    return bad


def hook():
    """Runs by itself. Before a command: protect kept versions, check a push. After: check what was made. On a message: catch feedback."""
    e = json.load(sys.stdin)
    if not isinstance(e, dict) or not isinstance(e.get("tool_input") or {}, dict):
        raise ValueError("unreadable event")
    data, event = e.get("tool_input") or {}, e.get("hook_event_name")
    command = data.get("command", "")
    if event not in ("PreToolUse", "PostToolUse", "UserPromptSubmit") or not isinstance(command, str):
        raise ValueError("unknown event")
    if event == "PreToolUse":
        bad = guard(command, e.get("cwd") or ".")
        if not bad and re.search(r"\bgit\b[^|;&]*\bpush\b", command) and ours(command, e.get("cwd") or "."):
            bad = repo()
        return bad
    if event == "PostToolUse":
        return one(data["file_path"]) if data.get("file_path") else made(command, e.get("cwd") or ".")
    if event == "UserPromptSubmit" and REACT.search(e.get("prompt", "")[:2000]):
        print("This may be a reaction to real work. If it is, save IAMAURA's exact words and the file they saw with Production/learn.py add "
              "(aura-learn skill). Praise with a note is a note, not an approval.")
    return []


def ours(command, cwd):
    """A push from this repo, not from another project."""
    return ROOT in [Path(cwd).resolve(), *Path(cwd).resolve().parents] or ROOT.name in command


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    s = p.add_subparsers(dest="what", required=True)
    for name, args in (("source", ["path"]), ("frames", ["folder"]), ("movie", ["path"]), ("sound", ["master", "original"]),
                       ("kept", ["new", "old"]), ("export", ["path"]), ("preview", ["before", "after"]), ("repo", []), ("push", []), ("hook", [])):
        q = s.add_parser(name)
        for a in args:
            q.add_argument(a)
    s.choices["frames"].add_argument("--range", required=True)
    s.choices["movie"].add_argument("--frames", type=int)
    s.choices["sound"].add_argument("--at", type=float, required=True)
    s.choices["sound"].add_argument("--exact", action="store_true")
    s.choices["sound"].add_argument("--report")
    for k in ("movie", "frames"):
        s.choices[k].add_argument("--allow")
    s.choices["preview"].add_argument("--out", required=True)
    s.choices["preview"].add_argument("--at", type=float, default=0)
    a = p.parse_args()
    bad = {"source": lambda: source(a.path), "movie": lambda: movie(a.path, a.frames, a.allow), "export": lambda: export(a.path),
           "frames": lambda: frames(a.folder, *map(int, a.range.split("-")), a.allow), "sound": lambda: sound(a.master, a.original, a.at, a.exact, a.report),
           "kept": lambda: kept(a.new, a.old), "preview": lambda: preview(a.before, a.after, a.out, a.at), "repo": repo, "push": lambda: gitguard.push(ROOT, sys.stdin.read().splitlines()), "hook": hook}[a.what]()
    if a.what == "hook":
        if bad:
            print("\n".join(bad), file=sys.stderr)
        return 2 if bad else 0  # 2 is how a hook hands the message back to the agent
    print("\n".join("Fix: " + b for b in bad) or "Clean")
    return 1 if bad else 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except Exception as e:  # a check that breaks must stop the work, not wave it through
        print(f"Could not check, so this is not cleared: {type(e).__name__}: {e}", file=sys.stderr)
        sys.exit(2)
