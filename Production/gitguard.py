#!/usr/bin/env python3
"""What exactly would leave this computer. Reads the Git objects themselves, so a renamed, staged or since-deleted file is still seen.

Blocks media, private folders, anything .gitignore keeps local, common keys, unknown binary files and very large files. The one exception
is a picture in a production/visual-references folder whose exact bytes, place, open licence and source are listed in a rights record.

Cannot see: private words written in an ordinary text file, media turned into letters in small pieces, unusual kinds of key,
or whether a licence someone typed is true. Those need a person to look.
"""
import hashlib
import json
import os
from pathlib import PurePosixPath
import re
import subprocess

MANIFEST = "Production/references/visual-reference-manifest.json"
MEDIA = set(".mp4 .mov .m4v .avi .mkv .webm .mxf .braw .r3d .wav .mp3 .m4a .aac .flac .aif .aiff .png .jpg .jpeg .webp .gif .bmp .tif .tiff .heic .heif .exr .hdr "
            ".dng .psd .blend .drp .dra .drt .ttf .otf .ttc .woff .woff2 .glb .gltf .fbx .usdz .usdc .ply .zip .7z .rar .gz .tar .dmg .pdf .srt .vtt .cr2 .cr3 .nef .arw .dpx .opus .ogg .mts .m2ts .abc .avif .jxl .indd .caf .mpg .mpeg .wmv .vob".split())
MAGIC = ((b"\x89PNG", "a PNG picture"), (b"\xff\xd8\xff", "a JPEG picture"), (b"GIF8", "a GIF"), (b"RIFF", "sound or picture"), (b"ID3", "an MP3"), (b"fLaC", "sound"),
         (b"OggS", "sound"), (b"\x1aE\xdf\xa3", "a video"), (b"\x76\x2f\x31\x01", "an EXR picture"), (b"BLENDER", "a Blender file"), (b"PK\x03\x04", "a zip archive"),
         (b"\x1f\x8b", "an archive"), (b"%PDF", "a PDF"), (b"8BPS", "a Photoshop file"), (b"II*\0", "a TIFF picture"), (b"MM\0*", "a TIFF picture"), (b"FORM", "sound"),
         (b"glTF", "a 3D model"), (b"\xff\xfb", "an MP3"), (b"\xff\xf3", "an MP3"), (b"\xff\xf2", "an MP3"), (b"\xff\xf1", "sound"), (b"OTTO", "a font"), (b"\0\x01\0\0", "a font"))
SECRET = re.compile(rb"(AKIA[0-9A-Z]{16}|gh[pousr]_[A-Za-z0-9]{30,}|github_pat_[A-Za-z0-9_]{40,}|sk-[A-Za-z0-9_-]{24,}|xox[abposr]-[A-Za-z0-9-]{20,}|AIza[0-9A-Za-z_-]{35}|"
                    rb"-----BEGIN [A-Z ]*PRIVATE KEY|[sr]k_live_[0-9A-Za-z]{16,}|aws_secret_access_key\s*=\s*[A-Za-z0-9/+]{30,}|glpat-[0-9A-Za-z_-]{20,}|hooks\.slack\.com/services/T[0-9A-Z]+/|"
                    rb"eyJ[0-9A-Za-z_-]{10,}\.eyJ[0-9A-Za-z_-]{5,}\.[0-9A-Za-z_-]{20,}|(?i:aws_secret_access_key|password|passwd|api_key|client_secret)[\"']?\s*[=:]\s*[\"'](?!(?i:demo|your|example|placeholder|changeme))[^\"'\s]{8,}[\"']|"
                    rb"(?im:^[ \t]*(?:export[ \t]+)?\w*(?:password|passwd|secret|token|api_key)[ \t]*=[ \t]*(?=\S*\d)[A-Za-z0-9/+_-]{8,}[ \t]*$))")
HIDDEN = re.compile(rb"data:(image|video|audio|font)/[\w.+-]+;base64,[A-Za-z0-9+/]{200}|(?:[A-Za-z0-9+/]{60,}\r?\n){200}|[A-Za-z0-9+/]{20000}")
OPEN = re.compile(r"(?i)^\s*(cc0|cc[ -]by(-sa)?[ -]\d|public domain|author-declared public domain)")
PICTURE = ((".jpg", b"\xff\xd8\xff"), (".jpeg", b"\xff\xd8\xff"), (".png", b"\x89PNG"), (".webp", b"RIFF"))
PRIVATE = {"private", "qa", "previews", "renders", "proof", "plates", ".env", ".netrc", "02_media", "06_review", "07_delivery"}
LARGE = 2_000_000
NONE = "0" * 40


def git(root, *args, **k):
    r = subprocess.run(["git", "-C", str(root), *args], capture_output=True, env={**os.environ, "GIT_NO_REPLACE_OBJECTS": "1"}, **k)
    if r.returncode:
        raise ValueError("git: " + r.stderr.decode(errors="replace").strip()[-200:])
    return r.stdout


def entries(raw):
    """(path, mode, blob) from Git's -z raw format."""
    parts, i = raw.split(b"\0"), 0
    while i + 1 < len(parts):
        head = parts[i].strip()
        if not head.startswith(b":"):
            i += 1
            continue
        _, mode, _, blob, _ = head.split()[:5]
        yield parts[i + 1].decode("utf-8", "surrogateescape"), mode.decode(), blob.decode()
        i += 2


def outgoing(root, ranges):
    """Every version of every file added or changed in the commits that would be sent."""
    return set(entries(git(root, "log", "-m", "--root", "--no-renames", "--diff-filter=d", "--raw", "-z", "--no-abbrev", "--format=", *ranges)))


def staged(root):
    return set(entries(git(root, "diff", "--cached", "--no-renames", "--diff-filter=d", "--raw", "-z", "--no-abbrev")))


def contents(root, blobs):
    blobs = sorted(set(blobs))
    if not blobs:
        return {}
    raw, out, i = git(root, "cat-file", "--batch", input=("\n".join(blobs) + "\n").encode()), {}, 0
    for b in blobs:
        end = raw.index(b"\n", i)
        head = raw[i:end].split()
        if len(head) != 3:
            raise ValueError(f"git cannot read {b[:10]}")
        n = int(head[2])
        out[b] = raw[end + 1:end + 1 + n]
        i = end + 2 + n
    return out


def rights(path):
    """Is this one of the files that record where the public pictures came from?"""
    return path == MANIFEST or ("/" + path).endswith("/production/visual-references/manifest.json")


def gallery(path, data):
    """Pictures with a full rights record: their path to the exact bytes allowed there."""
    d, ok = json.loads(data), {}
    if not isinstance(d, dict):
        raise ValueError(f"{path} is not a rights record")
    home = str(PurePosixPath(path).parent)
    for im in (d.get("images") or []) + (d.get("records") or []):
        if OPEN.match(str(im.get("license") or "")) and all(str(im.get(k) or "").strip() for k in ("title", "creator", "sha256")) and str(im.get("source")).startswith("https://"):
            for p in im.get("project_paths", []) if path == MANIFEST else [f"{home}/{im.get('path')}"]:
                if "/production/visual-references/" in "/" + p and ".." not in p:
                    ok[p] = im["sha256"]
    return ok


def galleries(root):
    """Everything allowed by the rights records in the last commit."""
    ok = {}
    if subprocess.run(["git", "-C", str(root), "rev-parse", "-q", "--verify", "HEAD"], capture_output=True).returncode:
        return ok
    for p in git(root, "ls-tree", "-r", "--name-only", "-z", "HEAD").decode("utf-8", "surrogateescape").split("\0"):
        if rights(p):
            ok.update(gallery(p, git(root, "show", "HEAD:" + p)))
    return ok


def judge(path, mode, data, allowed):
    """Why this file may not be public, or nothing."""
    p = PurePosixPath(path)
    if mode == "100644" and allowed.get(path) == hashlib.sha256(data).hexdigest() and any(path.lower().endswith(e) and data.startswith(m) for e, m in PICTURE) and (data[:4] != b"RIFF" or data[8:12] == b"WEBP"):
        return None
    low = [x.casefold().strip() for x in p.parts]
    if mode == "160000":
        return "is another repository inside this one"
    if mode == "120000":
        t = data.decode(errors="replace")
        return "is a link that points outside the repo" if t.startswith(("/", "~")) or ".." in PurePosixPath(t).parts else None
    if any(x in PRIVATE for x in low[:-1]) or low[-1].startswith(".env") or low[-1] in PRIVATE:
        return "is private"
    suffix = next((s for s in re.findall(r"\.[a-z0-9]+", low[-1]) if s in MEDIA), "")
    if suffix:
        return "is media with no matching entry in the reference manifest" if "visual-references" in low else "is media. It belongs on the drive, not in a public repo"
    kind = next((name for m, name in MAGIC if data.startswith(m)), "a video" if data[4:8] == b"ftyp" else None)
    if kind:
        return f"is really {kind} under another name"
    if b"\0" in data:
        return "is a binary file"
    if SECRET.search(data):
        return "looks like it holds a password or key"
    if HIDDEN.search(data):
        return "has a picture, sound or other file hidden in its text"
    if len(data) > LARGE:
        return f"is very large ({len(data) // 1_000_000} MB)"
    return None


def scan(root, found):
    """found: {(path, mode, blob)}"""
    data = contents(root, [b for _, m, b in found if m != "160000"])
    allowed = galleries(root)
    for p, _, b in found:
        if rights(p):
            allowed.update(gallery(p, data[b]))
    bad = {f"{p} {why}" for p, m, b in found if (why := judge(p, m, data.get(b, b""), allowed))}
    names = sorted({p for p, _, _ in found if p not in allowed})
    if names:
        r = subprocess.run(["git", "-C", str(root), "check-ignore", "--no-index", "-z", "--stdin"], input="\0".join(names).encode("utf-8", "surrogateescape"), capture_output=True)
        kept = r.stdout.decode("utf-8", "surrogateescape").split("\0")
        if r.returncode not in (0, 1):  # one odd old path, such as a folder that is now a link, stops the whole list: ask one at a time
            one = lambda p: subprocess.run(["git", "-C", str(root), "check-ignore", "--no-index", "-q", "--", p], capture_output=True, text=True)
            asked = {p: one(p) for p in names}
            if any(x.returncode not in (0, 1) and "symbolic link" not in x.stderr for x in asked.values()):
                raise ValueError("git cannot read .gitignore")
            kept = [p for p, x in asked.items() if x.returncode == 0]
        bad |= {f"{p} is a file .gitignore keeps local" for p in kept if p and not any(b.startswith(p + " ") for b in bad)}
    return sorted(bad)


def messages(root, ranges):
    return ["A commit message looks like it holds a password or key"] if SECRET.search(git(root, "log", "--format=%an%n%B", *ranges)) else []


def unsent(root, tips, remote):
    """Commits this remote does not have. A copy on some other remote does not make it public here."""
    names = git(root, "remote").decode().split()
    return [*tips, "--not", f"--remotes={remote}"] if remote in names else list(tips)


def truly_unsent(root, tip, remote):
    """The same, asking the remote itself what it holds: this computer's memory of it can be out of date. No answer means check everything."""
    try:
        r = subprocess.run(["git", "-C", str(root), "ls-remote", "--", remote], capture_output=True, text=True, timeout=25, env={**os.environ, "GIT_TERMINAL_PROMPT": "0"})
        there = {x.split()[0] for x in r.stdout.splitlines() if x.strip()} if r.returncode == 0 else set()
    except (subprocess.TimeoutExpired, OSError):
        there = set()
    have = [x for x in there if subprocess.run(["git", "-C", str(root), "cat-file", "-e", x + "^{commit}"], capture_output=True).returncode == 0]
    return [tip, "--not", *have] if have else [tip]


def push(root, lines, remote=""):
    """Git's own pre-push list: local ref, local object, remote ref, remote object."""
    bad = []
    for line in lines:
        if not line.strip():
            continue
        try:
            name, ours, _, theirs = line.split()
        except ValueError:
            raise ValueError("unreadable push list")
        if set(ours) == {"0"}:
            continue
        kind = git(root, "cat-file", "-t", ours).decode().strip()
        if kind == "tag":
            if SECRET.search(git(root, "cat-file", "tag", ours)):
                bad.append(f"{name} has a password or key in its message")
            kind = git(root, "cat-file", "-t", ours + "^{}").decode().strip()
        if kind != "commit":
            bad.append(f"{name} sends a loose {kind}, not a commit. It cannot be checked, so it may not go")
            continue
        known = set(theirs) != {"0"} and subprocess.run(["git", "-C", str(root), "cat-file", "-e", theirs + "^{commit}"], capture_output=True).returncode == 0
        ranges = [f"{theirs}..{ours}"] if known else truly_unsent(root, ours, remote or ".")
        bad += scan(root, outgoing(root, ranges)) + messages(root, ranges)
    return sorted(set(bad))


def about_to_go(root, remote="origin"):
    """Staged files and every commit here that is not yet on GitHub."""
    found, said = staged(root), []
    if subprocess.run(["git", "-C", str(root), "rev-parse", "-q", "--verify", "HEAD"], capture_output=True).returncode == 0:
        ranges = unsent(root, ["HEAD"], remote)
        found |= outgoing(root, ranges)
        said = messages(root, ranges)
    return scan(root, found) + said
