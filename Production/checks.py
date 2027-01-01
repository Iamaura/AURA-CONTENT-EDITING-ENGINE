#!/usr/bin/env python3
"""Checks that should never depend on someone remembering. Each one only reads, and says what to fix.

  checks.py source <clip>                     can we use it: size, frame rate, sound, steady timing
  checks.py frames <folder> --range 944-1008  missing, empty, odd-sized or frozen frames in a render
  checks.py movie <file> [--frames 65]        black, frozen or flashing moments in a finished shot
  checks.py sound <master> <original> --at 31.4667   the song in the master is the untouched original
  checks.py kept <new.mov> <old.mov>          the last version still exists and is a different file
  checks.py export <master>                   ready to deliver: size, codec, colour tags, sound
  checks.py repo                              nothing private or broken is about to go public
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
    r = subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-ss", f"{at:.5f}", "-i", str(path), "-t", f"{seconds:.5f}", "-vn", "-ac", "1", "-ar", "8000",
                        "-f", "s16le", "-"], capture_output=True)
    if r.returncode or len(r.stdout) < 1600:
        raise ValueError(f"No usable sound in {path} at {at}s")
    import array
    return array.array("h", r.stdout[:len(r.stdout) // 2 * 2])


def sound(master, original, at):
    """Same wave, same level, same place. Allows for the small loss of a compressed copy."""
    seconds = min(float(probe(master)[2]["duration"]), 20)
    a, b = pcm(master, 0, seconds), pcm(original, at, seconds)
    n = min(len(a), len(b)) - 400
    best = (-2, 0, 0)
    for s in range(-200, 201, 4):  # up to 25 ms either way
        i, j = (200 + s, 200)
        x, y = a[i:i + n:3], b[j:j + n:3]
        xy, xx, yy = (sum(p * q for p, q in zip(u, w)) for u, w in ((x, y), (x, x), (y, y)))
        c = xy / ((xx * yy) ** .5 or 1)
        if c > best[0]:
            best = (c, s, (xx / (yy or 1)) ** .5)
    c, s, level = best
    bad = []
    if c < .97:
        bad.append(f"The sound does not match the original here (likeness {c:.2f})")
    else:
        if abs(s) > 130:
            bad.append(f"Sound is {abs(s) / 8:.0f} ms off. That is half a frame or more")
        if not .9 < level < 1.1:
            bad.append(f"Sound level changed to {level:.0%} of the original")
    return bad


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


def hook():
    """Before a push: the repo check. After an edit: is that file sound? Anything else passes."""
    e = json.load(sys.stdin)
    data = e.get("tool_input") or {}
    if e.get("hook_event_name") == "PreToolUse":
        if re.search(r"\bgit\b[^|;&]*\bpush\b", data.get("command", "")):
            return repo()
    elif e.get("hook_event_name") == "PostToolUse" and data.get("file_path"):
        return one(data["file_path"])
    return []


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    s = p.add_subparsers(dest="what", required=True)
    for name, args in (("source", ["path"]), ("frames", ["folder"]), ("movie", ["path"]), ("sound", ["master", "original"]),
                       ("kept", ["new", "old"]), ("export", ["path"]), ("repo", []), ("hook", [])):
        q = s.add_parser(name)
        for a in args:
            q.add_argument(a)
    s.choices["frames"].add_argument("--range", required=True)
    s.choices["movie"].add_argument("--frames", type=int)
    s.choices["sound"].add_argument("--at", type=float, required=True)
    a = p.parse_args()
    bad = {"source": lambda: source(a.path), "movie": lambda: movie(a.path, a.frames), "export": lambda: export(a.path),
           "frames": lambda: frames(a.folder, *map(int, a.range.split("-"))), "sound": lambda: sound(a.master, a.original, a.at),
           "kept": lambda: kept(a.new, a.old), "repo": repo, "hook": hook}[a.what]()
    if a.what == "hook":
        if bad:
            print("\n".join(bad), file=sys.stderr)
        return 2 if bad else 0  # 2 is how a hook hands the message back to the agent
    print("\n".join("Fix: " + b for b in bad) or "Clean")
    return 1 if bad else 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (OSError, ValueError, KeyError, TypeError) as e:
        print(f"Could not check: {e}", file=sys.stderr)
        sys.exit(0 if sys.argv[1:] == ["hook"] else 2)
