#!/usr/bin/env python3
"""Read a shell command before it runs and stop it if it would lose an original or a version someone has already seen.

Kept places are any 07_Delivery, 02_Media or 06_Review folder. This follows quotes, comments, variables set in the command, wildcards, loops,
pipes, wrappers and nested shells. When a command that removes things names a file this cannot work out, it stops and asks for the real path.

A safety net against mistakes, not a lock: it cannot see what a script, a program's own code or a hand in Finder does.
"""
import fnmatch
import glob
import itertools
import os
from pathlib import Path
import re

KEPT = re.compile(r"/(07_Delivery|02_Media|06_Review)/", re.I)  # a Mac treats big and small letters as the same folder
CRUMBS = re.compile(r"(\.DS_Store|\._.*|\.partial-.*)$")
SHELLS = {"sh", "bash", "zsh", "dash", "ksh"}
WRAPPERS = {"sudo", "command", "builtin", "exec", "nohup", "env", "time", "nice", "timeout", "gtimeout", "caffeinate", "xargs", "stdbuf"}
LEADS = {"do", "then", "else", "elif", "if", "while", "until", "!", "{", "}"}
LOSE = {"rm", "unlink", "trash", "rmdir", "shred", "srm", "truncate"}
COPY = {"cp", "mv", "ditto", "rsync", "install", "ln"}
KNOWN = LOSE | COPY | SHELLS | {"find", "tee", "dd", "sed", "perl", "ffmpeg", "git", "eval", "cd", "pushd"}
MOST = 200000
UNKNOWN, PLAIN = "\x01", "\x02"  # a part nobody can know yet; a dollar sign that is only a dollar sign
VAR = re.compile(r"\$(?:\{(\w+)(?::?-([^}]*))?[^}]*\}|(\w+|[@*]))")
WRITES_TO = {"curl": "-o", "sort": "-o", "pandoc": "-o", "cc": "-o", "clang": "-o", "swiftc": "-o", "wget": "-O"}


def inside(text, i):
    """The text of a ( ... ) that opens just before i, and where it ends."""
    depth, start = 1, i
    while i < len(text):
        c = text[i]
        if c == "\\":
            i += 1
        elif c == "'":
            i = text.index("'", i + 1)
        elif c == '"':
            i += 1
            while text[i] != '"':
                i += 2 if text[i] == "\\" else 1
        elif c in "()":
            depth += 1 if c == "(" else -1
            if not depth:
                return text[start:i], i + 1
        i += 1
    raise ValueError("unclosed (")


def scan(text):
    """Split a command the way a shell does. Gives [(kind, text)] with kind word, break, open, close, write or read; commands inside $( ); saved texts."""
    out, subs, saved, waiting = [], [], [], []
    word, i, n = None, 0, len(text)

    def end():
        nonlocal word
        if word is not None:
            out.append(("word", word))
            word = None

    def known(body):
        return "$PWD" if body.strip() == "pwd" else "/tmp/.made-by-mktemp" if body.split()[:1] == ["mktemp"] else UNKNOWN

    def dollar(i):
        """What a $ at i stands for, and where it ends."""
        if text.startswith("$((", i):
            _, j = inside(text, i + 2)
            return UNKNOWN, j
        if text.startswith("$(", i):
            body, j = inside(text, i + 2)
            subs.append(body)
            return known(body), j
        return "$", i + 1

    def tick(i):
        j = text.index("`", i + 1)
        subs.append(text[i + 1:j])
        return known(text[i + 1:j]), j + 1
    while i < n:
        c = text[i]
        if c == "\\":
            if text[i + 1:i + 2] != "\n":
                word = (word or "") + text[i + 1:i + 2].replace("$", PLAIN)
            i += 2
        elif c == "'":
            j = text.index("'", i + 1)
            word = (word or "") + text[i + 1:j].replace("$", PLAIN)
            i = j + 1
        elif c == '"':
            word, i = word or "", i + 1
            while text[i:i + 1] != '"':
                if i >= n:
                    raise ValueError("unclosed quote")
                if text[i] == "\\" and text[i + 1:i + 2] in ('"', "\\", "$", "`", "\n"):
                    word += "" if text[i + 1] == "\n" else text[i + 1].replace("$", PLAIN)
                    i += 2
                elif text[i] in "$`":
                    part, i = dollar(i) if text[i] == "$" else tick(i)
                    word += part
                else:
                    word, i = word + text[i], i + 1
            i += 1
        elif c in "$`":
            part, i = dollar(i) if c == "$" else tick(i)
            word = (word or "") + part
        elif c == "#" and word is None:
            i = text.find("\n", i) if "\n" in text[i:] else n
        elif c in "<>" and text[i + 1:i + 2] == "(":
            body, i = inside(text, i + 2)
            subs.append(body)
            word = (word or "") + UNKNOWN
        elif text.startswith("<<", i) and not text.startswith("<<<", i):
            end()
            m = re.compile(r"<<(-?)[ \t]*(?:'([^']*)'|\"([^\"]*)\"|\\?([^\s;|&()<>]+))").match(text, i)
            if not m:
                raise ValueError("unreadable <<")
            waiting.append((next(g for g in m.groups()[1:] if g is not None), m[4] is None or "\\" in m[0], bool(m[1])))
            i = m.end()
        elif c in "<>" or c == "&" and text[i + 1:i + 2] == ">":
            if word is not None and re.fullmatch(r"\d", word):
                word = None  # the 2 of 2>
            end()
            m = re.compile(r"<<<|<&|<>|<|&>>|&>|>>|>\||>&|>").match(text, i)
            i = m.end()
            out.append(("write" if ">" in m[0] else "read", m[0]))
        elif c == "\n":
            end()
            out.append(("break", c))
            i += 1
            for stop, quoted, tabs in waiting:
                body = []
                while i < n:
                    j = text.find("\n", i) if "\n" in text[i:] else n
                    line, i = text[i:j], j + 1
                    if (line.lstrip("\t") if tabs else line) == stop:
                        break
                    body.append(line)
                saved.append("\n".join(body))
                if not quoted:  # the shell still runs $( ) while saving
                    for m in re.finditer(r"\$\((?!\()", saved[-1]):
                        try:
                            subs.append(inside(saved[-1], m.end())[0])
                        except (ValueError, IndexError):
                            subs.append(saved[-1][m.end():])
                    subs += re.findall(r"`([^`]*)`", saved[-1])
            waiting = []
        elif c in ";|&":
            end()
            out.append(("pipe" if c == "|" and text[i + 1:i + 2] != "|" and text[i - 1:i] != "|" else "break", c))
            i += 1
        elif text.startswith("((", i) and word is None and re.fullmatch(r"\(.*\)", inside(text, i + 1)[0], re.S):
            i = inside(text, i + 1)[1]  # arithmetic
        elif c in "()":
            end()
            out.append(("open" if c == "(" else "close", c))
            i += 1
        elif c in " \t\r":
            end()
            i += 1
        else:
            word, i = (word or "") + c, i + 1
    end()
    return out, subs, saved


def fill(word, names):
    """Put known variables into a word. A loop variable gives one word for each value; an unknown one leaves a mark."""
    found = list(VAR.finditer(word))
    values = []
    for m in found:
        k = m[1] or m[3]
        values.append(names.get(k) or ([os.environ[k]] if k in os.environ else [m[2]] if m[2] else [UNKNOWN]))
    out = []
    for some in itertools.islice(itertools.product(*values), 2000):
        text, at = "", 0
        for m, v in zip(found, some):
            text, at = text + word[at:m.start()] + v, m.end()
        out.append((text + word[at:]).replace(PLAIN, "$"))
    return out


def plain(w):
    """Take off sudo, env, xargs and the like, with their own options."""
    while w and Path(w[0]).name in WRAPPERS:
        nxt = next((i for i, x in enumerate(w[1:], 1) if Path(x).name in KNOWN | WRAPPERS), None)
        w = w[nxt:] if nxt else w[1:]
    return w


def done(tokens, i):
    """Where the loop whose `do` follows i comes to its `done`."""
    deep = 0
    for n in range(i + 1, len(tokens)):
        kind, t = tokens[n]
        if kind == "word" and t in ("do", "done") and (tokens[n - 1][0] != "word" or tokens[n - 1][1] in LEADS):
            deep += 1 if t == "do" else -1
            if not deep:
                return n
    return None


def walk(command, cwd="."):
    """Each simple command in order as (words, files it writes to, folder it runs in, the command that started the pipe)."""
    try:
        tokens, subs, saved = scan(command)
    except (ValueError, IndexError):  # a quote or bracket that never closes: read it the blunt way rather than not at all
        raw = re.findall(r"[;|&()<>\n]|[^\s;|&()<>]+", command.replace("\\\n", " ").replace("'", "").replace('"', ""))
        tokens, subs, saved = [("word", t) if t not in ";|&()<>\n" else ("write" if t == ">" else "read" if t == "<" else "break", t) for t in raw], [], []
    names, here, back, stack, piped = {}, Path(cwd), Path(cwd), [], []
    now, writes, out = [], [], []

    def close(pipe=False):
        nonlocal now, writes, here, back, piped
        while now and now[0] in LEADS:
            now = now[1:]
        if len(now) > 2 and now[0] == "for" and now[2] == "in":  # too many turns to follow one by one: all values at once
            names[now[1]] = [v for x in now[3:] for v in spread(here, x)] or [UNKNOWN]
            now = []
        while now and (now[0] in ("export", "local", "readonly", "declare") or re.fullmatch(r"\w+=.*", now[0], re.S)):
            if "=" in now[0]:
                k, _, v = now[0].partition("=")
                names[k] = [v]
            now = now[1:]
        w = plain(now)
        if w and w[0] == "read":
            names.update({x: [UNKNOWN] for x in w[1:] if not x.startswith("-")})
        if w[:2] == ["set", "--"]:
            names["@"] = names["*"] = [v for x in w[2:] for v in spread(here, x)] or [UNKNOWN]
            names.update({str(k): [v] for k, v in enumerate(names["@"], 1)})
        if now and now[0] and re.fullmatch(r"\w+=" + UNKNOWN + "?", now[0]):
            now = now[1:]
        if now or writes:
            out.append((now, writes, here, list(piped)))
        if w and w[0] in ("cd", "pushd", "popd"):
            to = [x for x in w[1:] if not x.startswith("-") or x == "-"]
            here, back = (back if to == ["-"] or w[0] == "popd" else Path(os.path.normpath(here / Path(to[0]).expanduser())) if to else Path.home()), here
            names["PWD"] = [str(here)]
        piped = (piped or w) if pipe else []
        now, writes = [], []
    names["PWD"] = [os.path.abspath(here)]

    def run(tokens):
        nonlocal now, writes, here, back
        i = 0
        while i < len(tokens):
            kind, t = tokens[i]
            if kind == "word":
                now += fill(t, names)
            elif kind in ("write", "read"):
                target = tokens[i + 1][1] if i + 1 < len(tokens) and tokens[i + 1][0] == "word" else None
                if target is not None:
                    i += 1
                    if kind == "write" and not (t.endswith("&") and re.fullmatch(r"[\d-]+", target)):
                        writes += fill(target, names)
            else:
                w = now[next((n for n, x in enumerate(now) if x not in LEADS), 0):]
                stop = done(tokens, i) if kind == "break" and len(w) > 2 and w[0] == "for" and w[2] == "in" else None
                if stop:
                    values = [v for x in w[3:] for v in spread(here, x)] or [UNKNOWN]
                    if len(values) <= 300 and len(out) < 3000:  # one turn for each value, as the shell does
                        now = []
                        for v in values:
                            names[w[1]] = [v]
                            run(tokens[i + 1:stop] + [("break", ";")])
                        i = stop + 1
                        continue
                if kind == "open" and now and re.fullmatch(r"\w+=", now[-1]):
                    names[now.pop()[:-1]] = [UNKNOWN]  # a list; too rare to follow
                close(kind == "pipe")
                if kind == "open":
                    stack.append((here, back))
                elif kind == "close" and stack:
                    here, back = stack.pop()
                    names["PWD"] = [str(here)]
            i += 1
        close()
    run(tokens)
    return out, subs, saved


def words(command):
    return [[x.replace(UNKNOWN, "$") for x in w] for w, *_ in walk(command)[0] if w]


def spread(here, word):
    """Wildcards and {a,b} written out, as the shell would."""
    m = re.search(r"\{([^{}]*,[^{}]*)\}", word)
    if m:
        return [y for x in m[1].split(",") for y in spread(here, word[:m.start()] + x + word[m.end():])]
    if re.search(r"[*?\[]", word) and UNKNOWN not in word:
        return sorted(glob.glob(os.path.normpath(here / Path(word).expanduser()))) or [word]
    return [word]


def kept_in(path, names=()):
    """The kept file this is or holds, if any. names: only files matching these patterns count."""
    fits = lambda f: not CRUMBS.match(f) and (not names or any(fnmatch.fnmatch(f.casefold(), p.casefold()) for p in names))
    if path.is_dir() and not path.is_symlink():
        if path.name in ("node_modules", ".git"):
            return None
        if KEPT.search(str(path) + "/") and not names:
            return path
        seen = 0
        for at, dirs, files in os.walk(path):
            if KEPT.search(at + "/"):
                hit = next((f for f in files if fits(f)), None)
                if hit:
                    return Path(at, hit)
            for d in dirs if names else ():  # a matching folder goes with everything in it
                if fits(d) and (hit := kept_in(Path(at, d))):
                    return hit
            dirs[:] = [d for d in dirs if d not in ("node_modules", ".git")]
            seen += len(files) + len(dirs)
            if seen > MOST:
                return "too big"
        return None
    return path if KEPT.search(str(path) + "/") and fits(path.name) else None


def guard(command, cwd=".", deep=0):
    """Reasons to stop, or nothing."""
    if deep > 5:
        return ["Too many shells inside each other to read"]
    bad = []
    steps, subs, saved = walk(command, cwd)
    places = list(dict.fromkeys([str(cwd)] + [str(h) for _, _, h, _ in steps]))[:20]
    firsts = [Path(x).name for w, *_ in steps for x in plain(w)[:1]]
    if any(x in SHELLS | {"eval", "source", ".", "ssh"} or x.endswith(".sh") for x in firsts):
        subs = subs + saved  # a shell may run this text
    for x in subs:
        for at in places:
            bad += guard(x, at, deep + 1)

    for whole, writes, here, piped in steps:
        def reach(x):
            """Every real file a word can mean, as written and with links followed."""
            out = []
            for s in spread(here, re.sub(r"%0?\d*d", "*", x)):
                if UNKNOWN in s:
                    lead = re.sub(UNKNOWN + "+", "*", s)
                    found = glob.glob(os.path.normpath(here / lead)) if not lead.startswith("*") else []
                else:
                    found = [os.path.normpath(here / Path(s).expanduser())]
                for f in found:
                    p = Path(f)
                    out += [p, Path(os.path.realpath(p.parent)) / p.name] + ([Path(os.path.realpath(p))] if s.endswith("/") else [])
            return list(dict.fromkeys(out))

        def lose(args, names=()):
            for x in args:
                full = x if x.startswith(("/", "~")) else f"{here}/{x}"
                if UNKNOWN in full:
                    lead = full[:full.index(UNKNOWN)]  # the part that is known may already show that nothing kept can be meant
                    near = glob.glob(glob.escape(os.path.expanduser(lead)) + "*") if lead.strip("/~") and not x.startswith(UNKNOWN) and UNKNOWN not in str(here) else None
                    if near is None or KEPT.search(lead) or any(kept_in(Path(p)) for p in near):
                        bad.append("This removes something whose name or folder cannot be worked out beforehand. Write the real path")
                    continue
                for p in reach(x):
                    hit = kept_in(p, names)
                    if hit == "too big":
                        bad.append(f"{x} is too big to look through. Remove the smaller folders inside it instead")
                    elif hit:
                        bad.append(f"{x} is or holds a delivered file, a review copy or an original ({hit.name}). Keep it, and ask IAMAURA before removing or moving it")

        def over(p, name):
            real = Path(os.path.realpath(p))
            if real.is_file() and not CRUMBS.match(p.name) and (KEPT.search(str(p)) or KEPT.search(str(real))):
                bad.append(f"{name} already exists ({p.name}). Save a new version number")

        def landing(sources, dest):
            """Existing files that a copy would land on."""
            for d in reach(dest):
                if not d.is_dir():
                    over(d, "The copy's target")
                    continue
                for s in sources:
                    for q in reach(s):
                        over(d / q.name, dest)
                        if q.is_dir() and KEPT.search(str(d) + "/"):
                            for n, (at, _, files) in enumerate(os.walk(q)):
                                if n > 2000:
                                    bad.append(f"{s} is too big to compare with {dest}. Copy it into a new folder")
                                    break
                                for f in files:
                                    rel = os.path.relpath(os.path.join(at, f), q)
                                    over(d / rel, dest)
                                    over(d / q.name / rel, dest)

        def each(args):
            for x in args:
                for p in reach(x):
                    over(p, x)
        def search(rest):
            """Where a find looks, and the names it looks for."""
            roots = list(itertools.takewhile(lambda x: not x.startswith(("-", "(", "!")), rest)) or ["."]
            names = [rest[i + 1] for i, x in enumerate(rest[:-1]) if x in ("-name", "-iname") and rest[i - 1:i] not in (["!"], ["-not"])]
            return roots, names if not {"-o", "-or"} & set(rest) else ()
        each(writes)
        w = plain(whole)
        if not w:
            continue
        tool, rest = Path(w[0]).name, [y for x in w[1:] for y in spread(here, x)]
        args = [x for x in rest if not x.startswith("-")]
        flags = "".join(x[1:] for x in rest if re.fullmatch(r"-[A-Za-z]+", x))
        each([b for a, b in zip(rest, rest[1:]) if a in ("--output", "--out", WRITES_TO.get(tool))])
        if tool == "eval":
            bad += guard(" ".join(rest), str(here), deep + 1)
        elif tool in SHELLS:
            at = next((i for i, x in enumerate(rest) if re.fullmatch(r"-\w*c", x)), None)
            if at is not None:
                bad += guard(next((x for x in rest[at + 1:] if not x.startswith("-")), ""), str(here), deep + 1)
        elif tool in LOSE:
            lose(args)
            if Path(whole[0]).name == "xargs":
                first = Path(piped[0]).name if piped else ""
                if first == "find":
                    lose(*search([y for x in piped[1:] for y in spread(here, x)]))
                elif first in ("ls", "echo", "printf", "grep", "rg", "fd", "git"):
                    lose([y for x in piped[1:] for y in spread(here, x) if (here / y).exists() or UNKNOWN in y] or ["."])
                else:
                    bad.append("This removes a list of files that cannot be worked out beforehand. Write the real paths")
        elif tool == "find":
            runs = {Path(y).name for x in rest for y in x.split()}
            if "-delete" in rest or runs & (LOSE | {"mv"}):
                lose(*search(rest))
        elif tool in COPY and len(args) > 1:
            dry = tool == "rsync" and ("n" in flags or "--dry-run" in rest)
            asks = "--ignore-existing" in rest or "--no-clobber" in rest or tool in ("cp", "mv") and ("n" in flags or "i" in flags and "f" not in flags)
            if tool == "mv" or "--remove-source-files" in rest and not dry:
                lose(args[:-1])
            if tool == "rsync" and not dry and any(x.startswith("--del") for x in rest):
                lose(args[-1:])
            if not asks and not dry and not (tool == "ln" and "f" not in flags):
                landing(args[:-1], args[-1])
        elif tool == "tee" or tool in ("sed", "perl") and any(re.match(r"-\w*i", x) for x in rest):
            each(args)
        elif tool in ("tar", "bsdtar", "unzip"):
            to = next((b for a, b in zip(rest, rest[1:]) if a == ("-d" if tool == "unzip" else "-C")), ".")
            opens = tool == "unzip" and not re.search("[nlt]", flags) or tool != "unzip" and re.search(r"^-?\w*x", " ".join(rest[:1]))
            if opens and any(KEPT.search(str(p) + "/") and p.is_dir() and any(not CRUMBS.match(q.name) for q in p.iterdir()) for p in reach(to)):
                bad.append(f"{to} already holds kept files. Unpack into a new folder")
        elif tool == "dd":
            each([x[3:] for x in args if x.startswith("of=")])
        elif tool == "ffmpeg" and "-y" in rest:
            each([x for a, x in zip(["", *rest], rest) if a != "-i" and not x.startswith("-")])
        elif tool == "git" and "clean" in args and re.search("[xX]", flags) and "n" not in flags:
            lose([rest[rest.index("-C") + 1] if "-C" in rest[:-1] else "."])
    return list(dict.fromkeys(bad))


def unhooks(command, deep=0):
    """Does any word of the command itself, not of a message or saved text, point Git's hooks somewhere else?"""
    try:
        tokens, subs, _ = scan(command)
    except (ValueError, IndexError):
        return "hookspath" in command.casefold()
    w = [t for k, t in tokens if k == "word"]
    return any(re.fullmatch(r"(\w+=)?core\.hookspath(=.*)?", x, re.I) and w[i + 1:i + 2] != [".githooks"] for i, x in enumerate(w)) or \
        deep < 5 and any(unhooks(x, deep + 1) for x in subs + [x for x in w if " " in x and re.search(r"\bgit\b.*hookspath", x, re.I)])


def pushes(command, cwd=".", deep=0):
    """Every command that sends Git work out or switches off Git's push check, as (folder, its words). Words in a message do not count."""
    out = []
    if deep > 5:
        return out
    steps, subs, saved = walk(command, cwd)
    places = list(dict.fromkeys([str(cwd)] + [str(h) for _, _, h, _ in steps]))[:20]
    for x in subs + (saved if any(Path(x).name in SHELLS for w, *_ in steps for x in w) else []):
        for at in places:
            out += pushes(x, at, deep + 1)
    for w, _, here, _ in steps:
        w = plain(w)
        if not w:
            continue
        tool = Path(w[0]).name
        if tool in SHELLS or tool == "eval":
            for x in w[1:]:
                out += pushes(x, str(here), deep + 1) if " " in x else []
            if tool == "eval":
                out += pushes(" ".join(w[1:]), str(here), deep + 1)
        elif tool == "git":
            i, at = 1, here
            while i < len(w) and w[i].startswith("-"):
                name, _, value = w[i].partition("=")
                value = value or (w[i + 1] if i + 1 < len(w) else "")
                if name == "-C":
                    at = here / Path(value).expanduser()
                elif name == "--git-dir":
                    at = (here / Path(value).expanduser()).parent
                elif name == "--work-tree":
                    at = here / Path(value).expanduser()
                i += 2 if "=" not in w[i] and w[i] in ("-C", "-c", "--git-dir", "--work-tree", "--namespace") else 1
            sub = w[i] if i < len(w) else ""
            if sub in ("push", "send-pack", "http-push") or sub == "config" and any("hookspath" in x.casefold() for x in w):
                out.append((at, w))
    return out
