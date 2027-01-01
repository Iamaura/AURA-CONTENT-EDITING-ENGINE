#!/usr/bin/env python3
"""Read a shell command before it runs and stop it if it would lose an original or a version someone has already seen.

Kept places are any 07_Delivery, 02_Media or 06_Review folder. This reads the command's words: variables set in the command, wildcards,
loops, pipes, wrappers and nested shells. It cannot see what a script, a program's own code or a hand in Finder does.
"""
import glob
import itertools
import os
from pathlib import Path
import re
import shlex

KEPT = re.compile(r"/(07_Delivery|02_Media|06_Review)/", re.I)  # a Mac treats big and small letters as the same folder
NAMES = {"07_delivery", "02_media", "06_review"}
CRUMBS = re.compile(r"(\.DS_Store|\._.*|\.partial-.*)$")
SHELLS = {"sh", "bash", "zsh", "dash", "ksh"}
WRAPPERS = {"sudo", "command", "builtin", "exec", "nohup", "env", "time", "nice", "timeout", "gtimeout", "caffeinate", "xargs", "stdbuf"}
LEADS = {"do", "then", "else", "elif", "if", "while", "until", "!", "{", "}"}
LOSE = {"rm", "unlink", "trash", "rmdir", "shred", "srm", "truncate"}
COPY = {"cp", "mv", "ditto", "rsync", "install", "ln"}
KNOWN = LOSE | COPY | SHELLS | {"find", "tee", "dd", "sed", "perl", "ffmpeg", "git", "eval", "cd", "pushd"}
MOST = 20000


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
    return command if re.search(r"(^|[\s|;&(/])(sh|bash|zsh|dash|ksh|eval|source|ssh|xargs)(\s|$)", short) else short


def fill(word, names):
    """Put known variables into a word. A loop variable gives one word for each value."""
    found = [m for m in re.finditer(r"\$(?:\{(\w+)[^}]*\}|(\w+))", word) if (m[1] or m[2]) in names]
    out = []
    for values in itertools.islice(itertools.product(*[names[m[1] or m[2]] for m in found]), 500):
        text, at = "", 0
        for m, v in zip(found, values):
            text, at = text + word[at:m.start()] + v, m.end()
        out.append(text + word[at:])
    return out


def parts(command):
    """Each simple command as (words, files it writes to with > ), with quotes, line ends and variables understood."""
    text = spoken(command).replace("\\\n", " ")
    try:
        lex = shlex.shlex(text, posix=True, punctuation_chars=";|&()<>\n")
        lex.whitespace, lex.whitespace_split, lex.commenters = " \t\r", True, ""
        raw = list(lex)
    except ValueError:  # an unclosed quote: read it the blunt way rather than not at all
        raw = re.findall(r"[;|&()<>\n]+|[^\s;|&()<>]+", text.replace("'", "").replace('"', ""))
    names = {k: [os.environ[k]] for k in ("HOME", "TMPDIR") if os.environ.get(k)}
    out, now, writes, i = [], [], [], 0

    def close():
        nonlocal now, writes
        while now and now[0] in LEADS:
            now = now[1:]
        if len(now) > 2 and now[0] == "for" and now[2] == "in":
            names[now[1]] = now[3:] or [""]
            now = []
        while now and (now[0] in ("export", "local", "readonly", "declare") or re.fullmatch(r"\w+=.*", now[0], re.S)):
            if "=" in now[0]:
                k, _, v = now[0].partition("=")
                names[k] = [v]
            now = now[1:]
        if now or writes:
            out.append((now, writes))
        now, writes = [], []
    while i < len(raw):
        t = raw[i]
        if re.fullmatch(r"[;|&()<>\n]+", t):
            if "<" in t or ">" in t:
                if now and re.fullmatch(r"\d", now[-1]):
                    now.pop()
                target = raw[i + 1] if i + 1 < len(raw) else ""
                if ">" in t and not (t.endswith("&") and re.fullmatch(r"[\d-]+", target)):
                    writes += fill(target, names)
                i += 1
                if re.search(r"[;\n]", t):
                    close()
            else:
                close()
        else:
            now += fill(t, names)
        i += 1
    close()
    return out


def words(command):
    return [w for w, _ in parts(command) if w]


def plain(w):
    """Take off sudo, env, xargs and the like, with their own options."""
    while w and Path(w[0]).name in WRAPPERS:
        nxt = next((i for i, x in enumerate(w[1:], 1) if Path(x).name in KNOWN | WRAPPERS), None)
        w = w[nxt:] if nxt else w[1:]
    return w


def kept_in(path):
    """Is this, or anything inside it, a file in a kept folder? A place too big to look through counts as yes."""
    if CRUMBS.match(path.name):
        return False
    if KEPT.search(str(path) + "/"):
        return True
    seen = 0
    if path.is_dir() and not path.is_symlink():
        for at, dirs, files in os.walk(path):
            seen += len(files) + len(dirs)
            if KEPT.search(at + "/") and any(not CRUMBS.match(f) for f in files):
                return True
            dirs[:] = [d for d in dirs if d not in ("node_modules", ".git")]
            if seen > MOST:
                return True
    return False


def guard(command, cwd=".", deep=0):
    """Reasons to stop, or nothing."""
    if deep > 4:
        return ["Too many shells inside each other to read"]
    bad, here, before = [], Path(cwd), []

    def reach(x):
        """Every real file a word can mean, as written and with links followed."""
        text = os.path.normpath(here / Path(x).expanduser())
        found = (glob.glob(text) if re.search(r"[*?\[]", text) else []) or [text]
        out = []
        for f in found:
            p = Path(f)
            out += [p, Path(os.path.realpath(p.parent)) / p.name]
        return list(dict.fromkeys(out))

    def spread(args):
        """{a,b} written out."""
        out = []
        for a in args:
            m = re.search(r"\{([^{}]*,[^{}]*)\}", a)
            out += spread([a[:m.start()] + x + a[m.end():] for x in m[1].split(",")]) if m else [a]
        return out

    def lose(args):
        for x in args:
            if any(kept_in(p) for p in reach(x)):
                bad.append(f"{x} is or holds a delivered file, a review copy or an original. Keep it, and ask IAMAURA before removing or moving it")

    def over(p, name):
        real = Path(os.path.realpath(p))
        if real.is_file() and not CRUMBS.match(p.name) and (KEPT.search(str(p)) or KEPT.search(str(real))):
            bad.append(f"{name} already exists. Save a new version number")

    def landing(sources, dest):
        """Existing files that a copy would land on."""
        for d in reach(dest):
            if not d.is_dir():
                over(d, dest)
                continue
            for s in sources:
                for q in reach(s):
                    over(d / q.name, f"{dest} ({q.name})")
                    if q.is_dir():
                        for n, (at, _, files) in enumerate(os.walk(q)):
                            if n > 2000:
                                bad.append(f"{s} is too big to compare with {dest}. Copy it into a new folder")
                                break
                            for f in files:
                                rel = os.path.relpath(os.path.join(at, f), q)
                                over(d / rel, f"{dest} ({f})")
                                over(d / q.name / rel, f"{dest} ({f})")

    for whole, writes in parts(command):
        for x in writes:
            for p in reach(x):
                over(p, x)
        for x in whole:
            for inner in re.findall(r"\$\((.*)\)", x, re.S) + re.findall(r"`([^`]*)`", x):
                bad += guard(inner, str(here), deep + 1)
        piped = any(Path(x).name == "xargs" for x in whole[:1])
        w = plain(whole)
        if not w:
            continue
        tool, rest = Path(w[0]).name, spread(w[1:])
        args = [x for x in rest if not x.startswith("-")]
        flags = "".join(x[1:] for x in rest if re.fullmatch(r"-[A-Za-z]+", x))
        if tool in SHELLS and "c" in flags or tool == "eval":
            bad += guard(" ".join(args) if tool == "eval" else args[0] if args else "", str(here), deep + 1)
        elif tool in ("cd", "pushd") and args:
            here = reach(args[0])[0]
        elif tool in LOSE:
            lose(args + (before if piped else []))
        elif tool == "find":
            roots = list(itertools.takewhile(lambda x: not x.startswith(("-", "(", "!")), rest))
            only = [rest[i + 1] for i, x in enumerate(rest[:-1]) if x in ("-name", "-iname")]
            if ("-delete" in rest or any(Path(x).name in LOSE | {"mv"} for x in rest)) and not (only and all(CRUMBS.match(x) for x in only)):
                lose(roots or ["."])
        elif tool in COPY and len(args) > 1:
            asks = "n" in flags or "i" in flags and "f" not in flags or "--ignore-existing" in rest or "--no-clobber" in rest
            dry = tool == "rsync" and ("n" in flags or "--dry-run" in rest)
            if tool == "mv":
                lose(args[:-1])
            if tool == "rsync" and not dry:
                if any(x.startswith("--delete") for x in rest):
                    lose(args[-1:])
                if "--remove-source-files" in rest:
                    lose(args[:-1])
                asks = "--ignore-existing" in rest
            if not asks and not dry and not (tool == "ln" and "f" not in flags):
                landing(args[:-1], args[-1])
        elif tool == "tee":
            for x in args:
                for p in reach(x):
                    over(p, x)
        elif tool == "dd":
            for x in args:
                if x.startswith("of="):
                    for p in reach(x[3:]):
                        over(p, x[3:])
        elif tool in ("sed", "perl") and any(re.match(r"-\w*i", x) for x in rest):
            for x in args:
                for p in reach(x):
                    over(p, x)
        elif tool == "ffmpeg" and "-y" in rest:
            for a, x in zip(["", *rest], rest):
                if a != "-i" and not x.startswith("-"):
                    for p in reach(x):
                        over(p, x)
        elif tool == "git" and "clean" in args and re.search("[xX]", flags) and "n" not in flags:
            at = rest[rest.index("-C") + 1] if "-C" in rest[:-1] else "."
            lose([at])
        before = args if not piped else before
    return list(dict.fromkeys(bad))


def pushes(command, cwd="."):
    """Every `git push` in a command, as (folder, all its words). Words such as push in a message or `stash push` do not count."""
    out, here = [], Path(cwd)
    for w in words(command):
        w = plain(w)
        if not w:
            continue
        tool = Path(w[0]).name
        if tool in SHELLS or tool == "eval":
            for x in w[1:]:
                out += pushes(x, str(here)) if "push" in x and x != command else []
        elif tool == "cd" and len(w) > 1:
            here = here / Path(w[1]).expanduser()
        elif tool == "git":
            i, at = 1, here
            while i < len(w) and w[i].startswith("-"):
                if w[i] == "-C" and i + 1 < len(w):
                    at = here / Path(w[i + 1]).expanduser()
                i += 2 if w[i] in ("-C", "-c", "--git-dir", "--work-tree", "--namespace") else 1
            if i < len(w) and w[i] == "push":
                out.append((at, w))
    return out
