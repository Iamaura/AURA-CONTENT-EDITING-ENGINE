#!/usr/bin/env python3
"""Checks that should never depend on someone remembering. Each one only reads, and says what to fix.

  checks.py source <clip>                     can we use it: size, frame rate, sound, steady timing
  checks.py frames <folder> --range 944-1008  missing, empty, odd-sized or frozen frames in a render
  checks.py movie <file> [--frames 65]        black, frozen or flashing moments in a finished shot
  checks.py sound <master> <original> --at 31.4667   the song in the master is the untouched original
  checks.py kept <new.mov> <old.mov>          the last version still exists and is a different file
  checks.py export <master>                   ready to deliver: size, codec, colour tags, sound
  checks.py repo                              nothing private or broken is about to go public
  checks.py preview <before> <after> --out sheet.jpg [--at 31.4667]   the same moments before and after an effect
  checks.py hook                              used by .claude/settings.json; reads the event from stdin

Exit 0 means clean, 1 means fix something, 2 means the check could not run. Passing is not approval.
"""
import argparse
import ast
import json
from pathlib import Path
import re
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
MEDIA = {".mp4", ".mov", ".m4v", ".avi", ".mkv", ".wav", ".mp3", ".m4a", ".aif", ".aiff", ".png", ".jpg", ".jpeg", ".webp", ".gif",
         ".exr", ".heic", ".blend", ".drp", ".psd", ".ttf", ".otf", ".glb"}
SECRET = re.compile(r"(AKIA[0-9A-Z]{16}|gh[pousr]_[A-Za-z0-9]{30,}|sk-[A-Za-z0-9_-]{24,}|xox[abp]-[A-Za-z0-9-]{20,}|-----BEGIN [A-Z ]*PRIVATE KEY)")


def run(*cmd):
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode:
        raise ValueError((r.stderr or r.stdout).strip()[-300:] or f"{cmd[0]} failed")
    return r


def probe(path):
    d = json.loads(run("ffprobe", "-v", "error", "-show_streams", "-show_format", "-of", "json", str(path)).stdout)
    v = next((s for s in d["streams"] if s["codec_type"] == "video"), None)
    return v, next((s for s in d["streams"] if s["codec_type"] == "audio"), None), d["format"]


def rate(text):
    a, _, b = text.partition("/")
    return float(a) / float(b or 1) if float(b or 1) else 0


def source(path):
    v, a, _ = probe(path)
    bad = []
    if not v:
        return ["No picture in this file"]
    if min(v["width"], v["height"]) < 1080:
        bad.append(f"Small picture: {v['width']}x{v['height']}. Ask for the camera original")
    if abs(rate(v["r_frame_rate"]) - rate(v["avg_frame_rate"])) > .02:
        bad.append("The frame rate changes inside the clip. Make a steady-rate copy before marking words")
    if not a:
        bad.append("No sound. Words cannot be matched by ear")
    return bad


def frames(folder, first, last):
    bad, sizes, prints = [], set(), {}
    import hashlib
    for n in range(first, last + 1):
        p = Path(folder) / f"{n:04d}.png"
        if not p.is_file():
            bad.append(f"Frame {n} is missing")
            continue
        data = p.read_bytes()
        if data[:8] != b"\x89PNG\r\n\x1a\n" or b"IEND" not in data[-16:]:
            bad.append(f"Frame {n} is damaged or half written")
            continue
        sizes.add((int.from_bytes(data[16:20], "big"), int.from_bytes(data[20:24], "big")))
        prints.setdefault(hashlib.sha256(data).hexdigest(), []).append(n)
    if len(sizes) > 1:
        bad.append(f"Frames have different sizes: {sorted(sizes)}")
    bad += [f"Frames {g[0]}-{g[-1]} are identical" for g in prints.values() if len(g) > 2]
    return bad


def movie(path, count=None):
    v, _, _ = probe(path)
    n = int(v.get("nb_frames") or 0)
    bad = [f"Expected {count} frames, found {n}"] if count and n != count else []
    log = subprocess.run(["ffmpeg", "-nostdin", "-hide_banner", "-i", str(path), "-vf", "blackdetect=d=0.1:pix_th=0.06,freezedetect=n=0.0005:d=0.3",
                          "-an", "-f", "null", "-"], capture_output=True, text=True).stderr
    bad += [f"Black picture at {t}s" for t in re.findall(r"black_start:([\d.]+)", log)]
    bad += [f"Picture freezes at {t}s" for t in re.findall(r"freeze_start: ([\d.]+)", log)]
    lum = [float(x) for x in re.findall(r"YAVG=([\d.]+)", run("ffmpeg", "-nostdin", "-hide_banner", "-v", "error", "-i", str(path), "-vf",
           "scale=64:-2,signalstats,metadata=print:key=lavfi.signalstats.YAVG:file=-", "-an", "-f", "null", "-").stdout)]
    bad += [f"One-frame flash at frame {i}" for i in range(1, len(lum) - 1)
            if abs(lum[i] - lum[i - 1]) > 25 and abs(lum[i] - lum[i + 1]) > 25 and abs(lum[i - 1] - lum[i + 1]) < 10]
    return bad


def pcm(path, at, seconds):
    """Left and right, 8000 samples a second."""
    r = subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-ss", f"{at:.5f}", "-i", str(path), "-t", f"{seconds:.5f}", "-vn", "-ac", "2", "-ar", "8000",
                        "-f", "s16le", "-"], capture_output=True)
    if r.returncode or len(r.stdout) < 3200:
        raise ValueError(f"No usable sound in {path} at {at}s")
    import array
    a = array.array("h", r.stdout[:len(r.stdout) // 4 * 4])
    return a[0::2], a[1::2]


def alike(x, y):
    """Likeness -1 to 1, and how loud x is against y."""
    xy, xx, yy = (sum(p * q for p, q in zip(u, w)) for u, w in ((x, y), (x, x), (y, y)))
    return xy / ((xx * yy) ** .5 or 1), (xx / (yy or 1)) ** .5, max(xx, yy) / max(len(x), 1)


def sound(master, original, at):
    """The same song for the whole length, on both sides, at the same level and place. Allows for the small loss of a compressed copy."""
    seconds = float(probe(master)[2]["duration"])
    a, b = pcm(master, 0, seconds), pcm(original, at, seconds)
    rate_, slack = 8000, 200
    loud = max(range(0, max(1, min(len(a[0]), len(b[0])) - 3 * rate_), rate_), key=lambda i: sum(v * v for v in b[0][i:i + 2 * rate_:7]), default=0)
    n = min(len(a[0]), len(b[0]), loud + 4 * rate_) - loud - 2 * slack
    best = max((max(alike(c[loud + slack + s:loud + slack + s + n:3], o[loud + slack:loud + slack + n:3])[0] for c, o in zip(a, b)), -abs(s), s)
               for s in range(-slack, slack + 1, 4))  # up to 25 ms either way
    likeness, _, s = best
    if likeness < .9:
        return [f"The sound does not match the original here (likeness {likeness:.2f})"]
    bad = [f"Sound is {abs(s) / 8:.0f} ms off. That is half a frame or more"] if abs(s) > 130 else []
    if abs(len(a[0]) - len(b[0])) > 1600:
        bad.append(f"The song is {len(a[0]) / rate_:.1f}s here and {len(b[0]) / rate_:.1f}s in the original")
    faults = {}
    for side, c, o in zip(("Left", "Right"), a, b):
        for t in range(0, min(len(c), len(o)) - rate_ // 2, rate_ // 2):  # every half second
            x, y = c[max(0, t + s):max(0, t + s) + rate_ // 2], o[t + max(0, -(t + s)):t + rate_ // 2]
            m = min(len(x), len(y))
            like, level, power = alike(x[:m], y[:m])
            if power < 900:  # both silent
                continue
            word = "is upside down" if like < -.9 else "is missing or silent" if level < .05 else "differs from the original" if like < .93 else \
                f"changes level to {level:.0%}" if not .85 < level < 1.18 else None
            if word:
                faults.setdefault((side, word.split(" to ")[0]), []).append((t / rate_, word))
    return bad + [f"{side} side {v[0][1]} from {v[0][0]:.1f}s to {v[-1][0] + .5:.1f}s" for (side, _), v in faults.items()]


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
    git = lambda *a: run("git", "-C", str(ROOT), *a).stdout
    names = set(git("diff", "--name-only", "--diff-filter=d", "HEAD", "-z").split("\0")) | set(git("ls-files", "-o", "--exclude-standard", "-z").split("\0"))
    try:
        names |= set(git("diff", "--name-only", "--diff-filter=d", "-z", "@{u}", "HEAD").split("\0"))
    except ValueError:
        pass
    bad = []
    for n in sorted(x for x in names if x):
        p = ROOT / n
        if p.suffix.lower() in MEDIA:
            bad.append(f"{n} is media. It belongs on the drive, not in a public repo")
        elif n.startswith("Private/"):
            bad.append(f"{n} is private")
        elif p.is_file() and p.stat().st_size < 2_000_000:
            if SECRET.search(p.read_text(encoding="utf-8", errors="ignore")):
                bad.append(f"{n} looks like it holds a password or key")
            bad += one(p)
    return bad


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


def words(command):
    """The command as separate parts, with simple NAME=value variables filled in."""
    import shlex
    out, names = [], {}
    for line in re.split(r"&&|\|\||[;|\n&]", command):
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


def guard(command):
    """Stop a command that would lose an original or a version someone has already seen."""
    bad = []
    for w in words(command):
        tool = Path(w[0]).name
        losing = w[1:] if tool in ("rm", "unlink", "trash") else w[1:-1] if tool == "mv" else []
        bad += [f"{x} is a delivered file, a review copy or an original. Keep it, and ask IAMAURA before removing or moving it" for x in losing if KEPT.search(x)]
        if tool == "ffmpeg" and "-y" in w and KEPT.search(w[-1]) and Path(w[-1]).exists():
            bad.append(f"{w[-1]} already exists. Save a new version number")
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
    if event == "PreToolUse":
        bad = guard(command)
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
                       ("kept", ["new", "old"]), ("export", ["path"]), ("preview", ["before", "after"]), ("repo", []), ("hook", [])):
        q = s.add_parser(name)
        for a in args:
            q.add_argument(a)
    s.choices["frames"].add_argument("--range", required=True)
    s.choices["movie"].add_argument("--frames", type=int)
    s.choices["sound"].add_argument("--at", type=float, required=True)
    s.choices["preview"].add_argument("--out", required=True)
    s.choices["preview"].add_argument("--at", type=float, default=0)
    a = p.parse_args()
    bad = {"source": lambda: source(a.path), "movie": lambda: movie(a.path, a.frames), "export": lambda: export(a.path),
           "frames": lambda: frames(a.folder, *map(int, a.range.split("-"))), "sound": lambda: sound(a.master, a.original, a.at),
           "kept": lambda: kept(a.new, a.old), "preview": lambda: preview(a.before, a.after, a.out, a.at), "repo": repo, "hook": hook}[a.what]()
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
