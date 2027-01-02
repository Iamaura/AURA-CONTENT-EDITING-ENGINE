#!/usr/bin/env python3
"""One way in to everything we have: research, references, effects, Resolve notes, owned assets and past lessons.

  connect.py brief camera-move        what to read and use before starting one skill, command or agent
  connect.py find "melt gold"         one search across all of it
  connect.py map                      which commands use which research division
  connect.py check [--library]        nothing is left unconnected and every pointer is real (--library also tries the media drive)

connections.json says what belongs to what. It points at sources and never copies them. Reading a source is not proof of skill:
only a shot IAMAURA approved is. Works without the media drive, and says so when assets and lessons cannot be read.
"""
import argparse
import json
from pathlib import Path
import re
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import source  # noqa: E402

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
STUDY = "visual-research/world-morphing"
# kind in a brief: (file, list inside it)
CARDS = {"programs": ("verification/division06/curriculum.json", "programs"), "effects": ("effects/effects.json", "effects"),
         "resolve": ("resolve/capabilities.json", "capabilities"), "nodes": ("resolve/nodes.json", "nodes"),
         "roles": ("roles/role-catalog.json", "roles")}
FRESH = ("cut-critic", "technical-critic", "music-critic")  # they judge with fresh eyes, so they never see past lessons or plans


def data(name):
    return json.loads((HERE / name).read_text(encoding="utf-8"))


def briefs():
    """Every skill, command and agent, with its file."""
    out = {p.parent.name: p for p in sorted((ROOT / ".claude/skills").glob("*/SKILL.md"))}
    out.update({p.stem: p for p in sorted((ROOT / ".claude/agents").glob("*.md"))})
    return out


def cards(kind):
    if kind == "tools":
        both = data("upstream-tools/catalog.json")["tools"] + data("upstream-tools/extended-catalog.json")["tools"]
        return {t["id"]: t for t in reversed(both)}  # the first catalog wins where both list a tool
    if kind == "systems":
        return data(f"{STUDY}/systems.json")
    if kind == "lenses":
        return data("verification/lenses.json")
    file, key = CARDS[kind]
    return {x["id"]: x for x in data(file)[key]}


KINDS = ("systems", "effects", "resolve", "nodes", "programs", "lenses", "tools", "roles")


def sections(path):
    """(heading, first line, last line, text) for each part of a document. Text before the first heading belongs to the title."""
    lines, out, fence = path.read_text(encoding="utf-8").splitlines(), [], False
    for i, s in enumerate(lines, 1):
        fence ^= s.startswith("```")
        if re.match(r"#{1,4} ", s) and not fence or i == 1:
            out.append([s.lstrip("# ").strip(), i, i])
        out[-1][2] = i
    return [(h, a, b, "\n".join(lines[a - 1:b])) for h, a, b in out]


def point(ref):
    """'file.md#Heading' as (file, heading, first line, last line). The heading may be shortened, but must fit exactly one."""
    name, _, want = ref.partition("#")
    path = HERE / name
    if not path.is_file():
        raise ValueError(f"no file {name}")
    if not want:
        return name, "", 1, len(path.read_text(encoding="utf-8").splitlines())
    hits = [s for s in sections(path) if s[0].lower().startswith(want.lower())]
    if len(hits) != 1:
        raise ValueError(f"{name} has {len(hits)} parts called {want!r}")
    return name, *hits[0][:3]


def sequences(system):
    d = data(f"{STUDY}/sequences.json")
    return [dict(s, video=d["videos"][s["id"].split("_")[0]]) for s in d["sequences"] if s["system"] == system]


def breakdown(s):
    return f"{STUDY}/BREAKDOWN_{s['video']['folder']}.md"


def owned(wants, held):
    """Assets that fit 'type' or 'type:word word'. Any one of the words is enough."""
    def fits(a, want):
        kind, _, words = want.partition(":")
        name = (a["title"] + " " + a["ref"]).lower()
        return a["type"] == kind and (not words or any(w in name for w in words.split()))
    seen, out = {}, []
    for a in held:
        if any(fits(a, w) for w in wants):
            seen[a["type"]] = seen.get(a["type"], 0) + 1
            out.append((seen[a["type"]], a))
    return [a for _, a in sorted(out, key=lambda x: x[0])]  # one of each kind in turn, so fonts are not hidden behind places


def drive():
    """Owned assets and past lessons, or why they cannot be read."""
    import learn
    try:
        return source.library(), learn.records(), ""
    except (OSError, ValueError) as e:
        return [], [], str(e)


def first(text, n=170):
    text = " ".join(str(text).split())
    return text if len(text) <= n else text[:n].rsplit(" ", 1)[0] + " ..."


def brief(name, held=None):
    plan = data("connections.json")
    if name not in plan["briefs"]:
        raise ValueError(f"no brief called {name}. Try: connect.py find {name}")
    b = plan["briefs"][name]
    assets, lessons, why = held or drive()
    out = [f"{name}: " + "; ".join(f"{d} {plan['divisions'][d]['name']}" for d in b["divisions"])]

    def part(title, rows):
        if rows:
            out.extend(["", title] + [f"  {r}" for r in rows])
    rows = []
    for ref in b.get("read", []):
        file, head, a, z = point(ref)
        rows.append(f"Production/{file}" + (f" lines {a}-{z}: {head}" if head else ""))
    part("READ FIRST", rows)
    for s in b.get("systems", []):
        y = cards("systems")[s]
        part(f"HOW IT WORKS: {y['name']}", [first(y["idea"], 300), "Needs: " + first(y["need"], 300)])
        part("REFERENCES (borrow how it works, never the scene)",
             [f"{q['id']} {q['name']}: {first(q['change'], 120)} [{breakdown(q).split('/')[-1]}]" for q in sequences(s)])
    got = {k: [cards(k)[i] for i in b.get(k, [])] for k in KINDS}
    part("EFFECTS WE HAVE", [f"{e['id']} ({e['status']}): {e['tool']}." + (f" Watch: {first(e['watch'], 120)}" if e.get("watch") else "") for e in got["effects"]])
    free = {"documented_free": "free, by the manual", "studio_only": "PAID ONLY", "host_check": "test on this Mac first",
            "external_route": "done outside Resolve", "aura_development": "ours, in progress"}
    part("RESOLVE", [f"{c['name']} ({free[c['classification']]}): {first(c['route'])}" for c in got["resolve"]]
         + [f"Fusion {n['display_name']}: {first(n['principle'], 130)}" for n in got["nodes"]])
    part("PRACTISE AND PROVE", [f"{p['title']}: {p['exercise']} Fails if: {p['reject']}" for p in got["programs"]]
         + [f"{k}: {cards('lenses')[k]['question']} Try: {cards('lenses')[k]['experiment']}" for k in b.get("lenses", [])])
    part("OPEN TOOLS (most are not installed; installing needs a yes)", [f"{t['name']}: {first(t['use'], 130)}" for t in got["tools"]])
    part("ROLE", [f"{r['title']}: {r['playbook']}" for r in got["roles"]])
    fit = owned(b.get("library", []), assets)
    part(f"WE ALREADY OWN ({len(fit)})", [f"{a['ref']}  {a['title']}" for a in fit[:12]] + ([f"... {len(fit) - 12} more: source.py list"] if len(fit) > 12 else []))
    if name in FRESH:
        part("LESSONS", ["Held back on purpose. Judge only what is on screen."])
    else:
        about = set(b.get("lessons", []))
        part("WHAT IAMAURA HAS SAID", [f"{r['date'][:10]} {r['verdict']} on {r['shot']}: {r['said']}" for r in lessons if about & set(r["about"])][:5])
    if why:
        part("NOT READ", [f"Owned assets and lessons: {why}"])
    return out


def entries(held=None):
    """Everything that can be found: (kind, name, where, words to match)."""
    plan, out = data("connections.json"), []
    for name, p in briefs().items():
        t = p.read_text(encoding="utf-8")
        d = re.search(r"(?m)^description: (.+)$", t)
        kind = "agent" if p.parent.name == "agents" else "command" if name.startswith("aura-") else "skill"
        out.append((kind, name, first(d[1] if d else "", 110), t))
    for f in documents():
        if f.endswith(".md"):
            out += [("research", h, f"Production/{f} lines {a}-{b}", t) for h, a, b, t in sections(HERE / f)]
    for q in (q for s in cards("systems") for q in sequences(s)):
        out.append(("reference", f"{q['id']} {q['name']}", first(q["change"], 110), json.dumps({k: v for k, v in q.items() if k != "video"})))
    words = {"effects": ("how", "effect"), "resolve": ("route", "resolve"), "nodes": ("principle", "fusion node"), "programs": ("exercise", "exercise"),
             "tools": ("use", "open tool"), "systems": ("idea", "world change")}
    for kind, (say, label) in words.items():
        out += [(label, x.get("title") or x.get("display_name") or x["name"], first(x[say], 110), i + " " + json.dumps(x)) for i, x in cards(kind).items()]
    assets, lessons, why = held or drive()
    out += [("owned " + a["type"], a["title"], a["ref"], a["ref"]) for a in assets]
    out += [("lesson", r["shot"], first(r["said"], 110), r["said"] + r["our_reading"] + " ".join(r["about"])) for r in lessons]
    return out, why


def find(query, held=None, each=4):
    """Best matches of every kind, so a long document cannot crowd out an asset or a skill."""
    rows, why = entries(held)
    if not source.words(query):
        raise ValueError("Write at least one word to look for")
    hits = sorted(((source.score(query, n, t), k, n, w) for k, n, w, t in rows), key=lambda h: -h[0])
    out = {}
    for score, kind, name, where in hits:
        if score and len(out.setdefault(kind, [])) < each:
            out[kind].append((name, where))
    return out, why


def documents():
    """Research and method files that somebody must be using."""
    skip = ("references/", "visual-references", "benchmark/", "workspace/", "templates/")
    return sorted(str(p.relative_to(HERE)) for p in HERE.rglob("*.md") if not any(s in str(p.relative_to(HERE)) for s in skip))


def check(library=False):
    plan, bad, used = data("connections.json"), [], set()
    have = briefs()
    bad += [f"{n}: no entry in connections.json" for n in have if n not in plan["briefs"]]
    bad += [f"{n}: in connections.json but there is no such skill or agent" for n in plan["briefs"] if n not in have]
    known, taken = {k: cards(k) for k in KINDS}, {k: set() for k in KINDS}
    for name, b in plan["briefs"].items():
        if name in have and f"connect.py brief {name}`" not in have[name].read_text(encoding="utf-8"):
            bad.append(f"{name}: its file does not tell anyone to run connect.py brief {name}")
        if not b.get("divisions") or set(b["divisions"]) - plan["divisions"].keys():
            bad.append(f"{name}: needs a real division")
        odd = set(b) - {"divisions", "read", "library", "lessons", *KINDS}
        bad += [f"{name}: unknown field {x}" for x in sorted(odd)]
        for ref in b.get("read", []):
            try:
                used.add(point(ref)[0])
            except ValueError as e:
                bad.append(f"{name}: {e}")
        for k in KINDS:
            bad += [f"{name}: no {k} card called {i}" for i in b.get(k, []) if i not in known[k]]
            taken[k] |= set(b.get(k, []))
        used |= {breakdown(q) for s in b.get("systems", []) for q in sequences(s)}
        used |= {known["roles"][r]["playbook"].removeprefix("Production/") for r in b.get("roles", []) if r in known["roles"]}
    for d, x in plan["divisions"].items():
        if not (HERE / x["packet"]).is_file():
            bad.append(f"division {d}: no file {x['packet']}")
        if not any(d in b.get("divisions", []) for b in plan["briefs"].values()):
            bad.append(f"division {d}: no command uses it")
    for f, reason in plan["not_for_briefs"].items():
        if not (HERE / f).is_file():
            bad.append(f"not_for_briefs: no file {f}")
        if not reason.strip() or f in used:
            bad.append(f"not_for_briefs: {f} needs a reason, and must not also be in a brief")
    bad += [f"nobody reads {f}. Add it to a brief in connections.json" for f in documents() if f not in used and f not in plan["not_for_briefs"]]
    for k in KINDS:
        bad += [f"nobody uses the {k} card {i}" for i in known[k] if i not in taken[k]]
    if library:
        assets, _, why = drive()
        fit = {a["ref"] for b in plan["briefs"].values() for a in owned(b.get("library", []), assets)}
        bad += [why] if why else [f"nobody would be shown {a['ref']} ({a['type']}: {a['title']})" for a in assets if a["ref"] not in fit]
        wants = {(n, w) for n, b in plan["briefs"].items() for w in b.get("library", [])}
        bad += [] if why else [f"{n}: we own nothing like {w}" for n, w in sorted(wants) if not owned([w], assets)]
    return bad


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    s = p.add_subparsers(dest="what", required=True)
    s.add_parser("brief").add_argument("name")
    s.add_parser("find").add_argument("words", nargs="+")
    s.add_parser("map")
    s.add_parser("check").add_argument("--library", action="store_true")
    a = p.parse_args()
    if a.what == "brief":
        print("\n".join(brief(a.name.lstrip("/"))))
    elif a.what == "find":
        found, why = find(" ".join(a.words))
        for kind, rows in found.items():
            print(f"\n{kind.upper()}")
            for name, where in rows:
                print(f"  {name}  |  {where}")
        print("" if found else "Nothing has all of those words. Try fewer or plainer ones.")
        if why:
            print(f"Owned assets and lessons were not searched: {why}")
        return 0 if found else 1
    elif a.what == "map":
        plan = data("connections.json")
        for d, x in plan["divisions"].items():
            print(f"{d} {x['name']} (Production/{x['packet']}, issue #{x['issue']})\n  " + ", ".join(n for n, b in plan["briefs"].items() if d in b["divisions"]))
    else:
        bad = check(a.library)
        print("\n".join(bad) or "Everything is connected")
        return 1 if bad else 0
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (OSError, ValueError, KeyError) as e:
        print(f"Stopped: {e}", file=sys.stderr)
        sys.exit(2)
