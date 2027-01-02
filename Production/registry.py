#!/usr/bin/env python3
"""Find the exact version of any asset, take or publish, prove its files, and say what depends on it. Reads only.

  registry.py list [words]                 every exact version we hold
  registry.py check ID@VERSION ...         it and everything it needs: files, hashes, rights
  registry.py affected ID@VERSION ...      everything that needs a new check if this one changes

Add --fast to compare sizes but not hashes: quick, and never proof. Add --json for the full answer.
An ID without a version is refused and the versions are listed. Nothing is guessed, replaced or downloaded.
Reads the records already beside the files: asset.json, media.json, project.json, publish.json and the
original BlenderAssets lists. Exit 0 clean, 1 blocked, 2 could not look (drive missing, wrong drive, bad request).
"""
import argparse
from collections import defaultdict, deque
import hashlib
import json
from pathlib import Path, PurePosixPath
import re
import sys
import time

sys.path.insert(0, str(Path(__file__).resolve().parent))
import workspace  # noqa: E402

NAME = re.compile(r"[a-z0-9][a-z0-9._-]*")
HASH = re.compile(r"[0-9a-f]{64}")
RIGHTS = {"clear": "cleared", "cleared": "cleared", "not_applicable": "not_applicable", "restricted": "restricted"}
ORIGINAL = "original"  # a camera or song file never changes, so this is its only version


def slug(text, keep=""):
    return re.sub(rf"[^a-z0-9{keep}]+", "-", str(text).lower()).strip("-")


def split(key):
    ident, _, version = str(key).partition("@")
    return ident, version


def problem(code, key, detail, path=None):
    return {k: v for k, v in dict(code=code, key=key, path=path, detail=detail).items() if v is not None}


def manifest(ident, version, files, needs):
    """One fingerprint for a version: its files and the exact versions it was made from."""
    body = dict(id=ident, version=version, files=sorted([f["path"], f["bytes"], f["sha256"]] for f in files),
                needs=sorted([n["key"], n["role"], n["required"], n.get("manifest_sha256") or ""] for n in needs))
    return hashlib.sha256(json.dumps(body, sort_keys=True, separators=(",", ":"), ensure_ascii=True).encode()).hexdigest()


def inside(root, relative):
    """The real place of a listed file, or a refusal if the name leads anywhere else."""
    if not isinstance(relative, str) or "\\" in relative or ":" in relative or PurePosixPath(relative).is_absolute() \
            or any(x in ("", ".", "..") for x in relative.split("/")):
        raise ValueError("unsafe file name")
    path = root.joinpath(*relative.split("/"))
    if path.resolve() != root.resolve().joinpath(*relative.split("/")):
        raise ValueError("leads somewhere else through a link")
    return path


def needs_of(rows):
    """Dependencies written as "id@version" or as an object, in one shape."""
    out = []
    if not isinstance(rows, list):
        raise ValueError("dependencies must be a list")
    for r in rows:
        r = {"key": r} if isinstance(r, str) else dict(r)
        key = r.get("key") or f"{r.get('id', '')}@{r.get('version') or ''}"
        if not isinstance(key, str) or not NAME.fullmatch(split(key)[0]):
            raise ValueError(f"dependency without a usable id: {key!r}")
        pin = r.get("manifest_sha256")
        if pin is not None and not HASH.fullmatch(str(pin)):
            raise ValueError(f"{key}: bad fingerprint")
        if not isinstance(r.get("required", True), bool):
            raise ValueError(f"{key}: required must be true or false")
        out.append(dict(key=key, role=str(r.get("role") or "other"), required=r.get("required", True), manifest_sha256=pin))
    return out


class Registry:
    def __init__(self):
        self.nodes, self.bad = defaultdict(list), []

    def add(self, kind, ident, version, root, files, needs=(), rights="unknown", title="", recorded=None, extra=None):
        if not NAME.fullmatch(str(ident)) or not NAME.fullmatch(str(version)):
            raise ValueError(f"unusable id or version: {ident!r} {version!r}")
        rows = []
        for f in files:
            if not HASH.fullmatch(str(f["sha256"])) or type(f["bytes"]) is not int or f["bytes"] < 0:
                raise ValueError(f"{f['path']}: size or hash missing")
            rows.append(dict(path=f["path"], bytes=f["bytes"], sha256=f["sha256"]))
        if len({str(r["path"]).casefold() for r in rows}) != len(rows):
            raise ValueError("the same file is listed twice")
        needs = needs_of(list(needs))
        self.nodes[f"{ident}@{version}"].append(dict(
            key=f"{ident}@{version}", kind=kind, root=root, files=rows, needs=needs, rights=RIGHTS.get(rights, "pending"),
            title=title, manifest=manifest(ident, version, rows, needs), recorded=recorded, **(extra or {})))

    def versions(self, ident):
        return sorted(k for k in self.nodes if split(k)[0] == ident)

    def one(self, key):
        """(node, None) for exactly one exact version, otherwise (None, problem)."""
        ident, version = split(key)
        if not version:
            have = ", ".join(self.versions(ident)) or "none"
            return None, problem("no_version", key, f"name an exact version. We hold: {have}")
        found = self.nodes.get(key, [])
        if len(found) > 1:
            return None, problem("ambiguous", key, f"{len(found)} records claim this version: " + ", ".join(sorted(str(n["root"]) for n in found)))
        if not found:
            hint = f" ({len(self.bad)} records could not be read)" if self.bad else ""
            return None, problem("missing", key, "no record of this version" + hint)
        return found[0], None

    def files(self, node, hashes=True):
        out = []
        if node["recorded"] and node["recorded"] != node["manifest"]:
            out.append(problem("record_changed", node["key"], "the record was edited after it was published"))
        if not node["files"] and node["kind"] != "shot":
            out.append(problem("missing_member", node["key"], "the record lists no files"))
        for f in node["files"]:
            try:
                path = inside(node["root"], f["path"])
                if not path.is_file():
                    out.append(problem("missing_member", node["key"], "file is not there", f["path"]))
                elif path.stat().st_size != f["bytes"]:
                    out.append(problem("changed", node["key"], f"{path.stat().st_size} bytes, the record says {f['bytes']}", f["path"]))
                elif hashes and workspace.sha256(path) != f["sha256"]:
                    out.append(problem("changed", node["key"], "the contents differ from the record", f["path"]))
            except ValueError as e:
                out.append(problem("unsafe_path", node["key"], str(e), str(f["path"])))
            except OSError as e:
                out.append(problem("unreadable", node["key"], e.strerror or "cannot read", f["path"]))
        return out

    def check(self, keys, hashes=True, rights=True):
        """These versions and everything they need, makers first. Any problem blocks."""
        order, problems, notes, done, seen_cycles = [], [], [], {}, set()
        for start in keys:
            stack = [(start, True, None, None)]
            path = []
            while stack:
                key, required, pin, leave = stack.pop()
                if leave:
                    path.pop()
                    done[key] = "done"
                    order.append(key)
                    continue
                if done.get(key) == "open":
                    loop = path[path.index(key):] + [key]
                    if frozenset(loop) not in seen_cycles:
                        seen_cycles.add(frozenset(loop))
                        problems.append(problem("cycle", key, " needs ".join(loop)))
                    continue
                node, trouble = self.one(key)
                if trouble:
                    if done.get(key) != "missing" or required:
                        # An optional part may be absent, but two records for one version are never fine.
                        (problems if required or trouble["code"] != "missing" else notes).append(trouble)
                    done[key] = "missing"
                    continue
                if pin and pin != node["manifest"]:
                    problems.append(problem("changed_since_pinned", key, "not the fingerprint its user was made with"))
                if done.get(key) == "done":
                    continue
                done[key] = "open"
                path.append(key)
                stack.append((key, required, None, True))
                problems += self.files(node, hashes)
                if rights and node["rights"] not in ("cleared", "not_applicable"):
                    problems.append(problem("rights", key, f"rights are {node['rights']}"))
                stack += [(n["key"], n["required"], n["manifest_sha256"], None) for n in reversed(node["needs"])]
        problems = list({json.dumps(p, sort_keys=True): p for p in problems}.values())
        return dict(status="blocked" if problems else "ok", hashes_checked=hashes, order=order, problems=problems, notes=notes,
                    manifests={k: self.nodes[k][0]["manifest"] for k in order})

    def affected(self, keys):
        """Everything that was made from these, directly or not. The keys themselves are not listed."""
        users = defaultdict(set)
        for key, found in self.nodes.items():
            for node in found:
                for n in node["needs"]:
                    users[n["key"]].add(key)
        seen, queue = set(keys), deque(keys)
        while queue:
            for u in sorted(users[queue.popleft()] - seen):
                seen.add(u)
                queue.append(u)
        return sorted(seen - set(keys))


def same(given, folder, what):
    if given != folder:
        raise ValueError(f"{what} {given!r} does not match its folder {folder!r}")


def add_asset(reg, p, a):
    version = p.parent.name
    same(a["asset_id"], p.parent.parent.name, "asset_id")
    full, short = slug(a["source_version"], "."), re.sub(r"^v(?=\d)", "", slug(version, "."))
    if full != slug(version, ".") and full != short and not full.startswith(short + "-"):  # v4.1.0 holds "4.1.0 at <commit>"
        raise ValueError(f"source_version {a['source_version']!r} does not match its folder {version!r}")
    reg.add("asset", a["asset_id"], version, p.parent, [dict(f, path=f["relative_path"]) for f in a["files"]],
            a.get("dependencies") or [], a.get("production_clearance"), a.get("title", ""))


def add_legacy(reg, root, a):
    version = a.get("resolution") or f"acquired-{a['acquired']}"
    free = a.get("commercial") is True and str(a.get("license", "")).startswith("CC0")
    reg.add("asset", f"ast-polyhaven-{slug(a['id'])}", slug(version, "."), root, [dict(f, bytes=f["size"]) for f in a["files"]],
            [], "clear" if free else "unknown", a.get("name") or a["id"])


def add_media(reg, p, m):
    same(m["media_id"], p.parent.name, "media_id")
    where = workspace.safe_local(m["canonical_relative_path"])
    if not where.is_relative_to(p.parent):
        raise ValueError("the file must be in the folder of its record")
    reg.add("media", m["media_id"], ORIGINAL, p.parent,
            [dict(path=where.relative_to(p.parent).as_posix(), sha256=m["sha256"], bytes=m["bytes"])], [],
            "clear" if m.get("rights_evidence_local") else "unknown", m.get("original_filename") or "")


def add_project(reg, p, d):
    same(d["project_id"], p.parent.parent.name, "project_id")
    for s in d.get("shots") or []:
        if s.get("shot_id") is None:
            continue  # the blank row of the template
        needs = [dict(key=f"{m}@{ORIGINAL}", role="media") for m in s.get("source_media_ids") or []]
        needs += needs_of(s.get("asset_version_ids") or [])
        reg.add("shot", f"{d['project_id']}.{s['shot_id']}", "working", p.parent, [], needs, "not_applicable", s.get("legacy_shot_name") or "")


def add_publish(reg, p, d):
    same(d["version"], p.parent.name, "version")
    reg.add("publish", d["id"], d["version"], p.parent, d["files"], d["dependencies"], "not_applicable", d.get("kind", ""),
            recorded=d["manifest_sha256"], extra=dict(receipt=d))


def load():
    """Read every record on the media drive. A record that cannot be trusted is listed in .bad, never skipped quietly."""
    reg = Registry()
    library, projects = workspace.safe_local("Private/Library"), workspace.safe_local("Private/Projects")

    def read(paths, add):
        for p in sorted(paths):
            if p.name.startswith("._") or p.parent.name.endswith(".partial") or p.parent.name.startswith(".partial"):
                continue
            try:
                if p.resolve() != p:
                    raise ValueError("reached through a link")
                add(reg, p, json.loads(p.read_text(encoding="utf-8")))
            except (OSError, ValueError, KeyError, TypeError, AttributeError) as e:
                reg.bad.append(problem("bad_record", p.parent.name, f"{type(e).__name__}: {e}", workspace.logical(p)))
    read(library.glob("Assets/*/*/*/asset.json"), add_asset)
    read(library.glob("Published/*/*/*/asset.json"), add_asset)
    read(library.glob("Media/*/*/media.json"), add_media)
    read(projects.glob("*/00_Admin/project.json"), add_project)
    read(projects.glob("*/04_Shots/*/*/*/*/publish.json"), add_publish)
    old, known = library / "BlenderAssets", set()

    def add_list(reg, p, rows):
        for a in rows:
            known.add(a["id"])
            add_legacy(reg, old, a)
    read([p for p in [old / "registry.json"] if p.is_file()], add_list)
    read(old.glob("*/*/source.json"), lambda reg, p, a: None if a["id"] in known else add_legacy(reg, old, a))
    return reg


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    s = p.add_subparsers(dest="what", required=True)
    s.add_parser("list").add_argument("words", nargs="*")
    c = s.add_parser("check")
    c.add_argument("key", nargs="+")
    c.add_argument("--fast", action="store_true")
    c.add_argument("--json", action="store_true")
    s.add_parser("affected").add_argument("key", nargs="+")
    a = p.parse_args()
    start = time.perf_counter()
    reg = load()
    read = time.perf_counter() - start
    if a.what == "list":
        for key, found in sorted(reg.nodes.items()):
            n = found[0]
            if all(w.lower() in f"{key} {n['title']} {n['kind']}".lower() for w in a.words):
                print(f"{key:<60} {n['kind']:<8} {n['rights']:<14} {n['title']}" + ("  TWO RECORDS" if len(found) > 1 else ""))
    elif a.what == "affected":
        for k in a.key:
            _, trouble = reg.one(k)
            if trouble and trouble["code"] == "no_version":
                raise ValueError(f"{k}: {trouble['detail']}")
        print("\n".join(reg.affected(a.key)) or "Nothing on record was made from it")
    else:
        r = reg.check(a.key, not a.fast)
        if a.json:
            print(json.dumps(dict(r, unreadable_records=reg.bad), indent=1))
        else:
            for x in r["problems"]:
                print(f"BLOCKED  {x['key']}  {x['code']}: {x.get('path', '')} {x['detail']}".replace(":  ", ": "))
            for x in r["notes"]:
                print(f"note     {x['key']}  optional, {x['detail']}")
            print(f"{r['status']}: {len(r['order'])} versions" + (", sizes only, not proof" if a.fast else ", every hash checked"))
    for x in reg.bad:
        print(f"UNREADABLE RECORD  {x['path']}: {x['detail']}", file=sys.stderr)
    print(f"{len(reg.nodes)} versions read in {read:.2f} s, total {time.perf_counter() - start:.2f} s", file=sys.stderr)
    return 1 if a.what == "check" and r["problems"] else 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (OSError, ValueError, KeyError) as e:
        print(f"Stopped: {e}", file=sys.stderr)
        sys.exit(2)
