#!/usr/bin/env python3
"""List curated upstreams and optionally clone selected Git sources for inspection.

No checkout, installation, release download, package execution, submodule fetch
or automatic update. Run from a Git checkout of AURA on the local workstation.
"""
import argparse
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
from urllib.parse import urlparse

ROOT = Path(__file__).resolve().parent.parent
CATALOG = ROOT / "Production" / "upstream-tools" / "catalog.json"
EXTENDED_CATALOG = CATALOG.with_name("extended-catalog.json")
CACHE = ROOT / "Private" / "Upstream"
HOSTS = {"github.com", "gitlab.com", "projects.blender.org"}

def validated_entries(include_extended=False):
    """Extended discovery is opt-in. The main catalog wins when both list a tool,
    because it carries the workstation status. Duplicates within a file are errors."""
    entries = {}
    catalogs = (CATALOG, EXTENDED_CATALOG) if include_extended else (CATALOG,)
    for path in catalogs:
        catalog = json.loads(path.read_text(encoding="utf-8"))
        if catalog.get("schema_version") != 1:
            raise ValueError(f"Unsupported catalog schema: {path.name}")
        seen = set()
        for entry in catalog["tools"]:
            ident = entry["id"]
            parsed = urlparse(entry["clone_url"])
            if (not re.fullmatch(r"[a-z0-9][a-z0-9-]*", ident)
                    or ident in seen):
                raise ValueError(f"Invalid or duplicate ID: {ident}")
            seen.add(ident)
            if (parsed.scheme != "https" or parsed.netloc not in HOSTS
                    or parsed.query or parsed.fragment
                    or not re.fullmatch(r"/[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+\.git", parsed.path)):
                raise ValueError(f"Invalid source URL: {entry['clone_url']}")
            entries.setdefault(ident, entry)
    return entries

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("ids", nargs="*", help="Catalog IDs; omit to display all")
    parser.add_argument("--extended", action="store_true",
                        help="Include the six optional computational cinematography candidates")
    parser.add_argument("--fetch", action="store_true",
                        help="Clone named sources only (no checkout); default is read-only list/plan")
    parser.add_argument("--timeout", type=int, default=300, help="Per-repository clone timeout in seconds (default: 300)")
    args = parser.parse_args()
    entries = validated_entries(include_extended=args.extended)
    if args.timeout <= 0:
        parser.error("--timeout must be positive")
    unknown = sorted(set(args.ids) - set(entries))
    if unknown:
        parser.error("Unknown catalog IDs: " + ", ".join(unknown))
    if args.fetch and not args.ids:
        parser.error("--fetch requires explicit IDs; bulk download is not the default")
    ids = list(dict.fromkeys(args.ids)) or list(entries)
    for ident in ids:
        item = entries[ident]
        print(f"[{ident}] {item['name']} | phase {item['phase']} | {item['license_hint']}", flush=True)
        print(f"  {item['url']}\n  {item['use']}\n  Review: {item['review_gate']}", flush=True)
    if not args.fetch:
        print("\nList/plan only. No files downloaded; add --fetch and selected IDs to acquire Git objects.")
        return 0

    git = shutil.which("git")
    if not git:
        print("Git not found; install only with owner approval.", file=sys.stderr)
        return 2
    ignored = subprocess.run([git, "-C", str(ROOT), "check-ignore", "--quiet", "Private/Upstream/"],
                             check=False)
    if ignored.returncode != 0:
        print("Refusing to fetch: Private/Upstream/ must be Git-ignored in a valid AURA checkout.", file=sys.stderr)
        return 2
    # Prevent a symlinked cache from writing outside the intended ignored directory.
    if CACHE.resolve() != CACHE or (ROOT / "Private").is_symlink() or CACHE.is_symlink():
        print("Refusing to fetch into a symlinked cache.", file=sys.stderr)
        return 2
    CACHE.mkdir(parents=True, exist_ok=True)
    env = os.environ.copy()
    env.update(GIT_TERMINAL_PROMPT="0", GIT_LFS_SKIP_SMUDGE="1")
    failed = 0
    for ident in ids:
        entry = entries[ident]
        dest = CACHE / ident
        if dest.exists() or dest.is_symlink():
            print(f"SKIP {ident}: destination already exists; inspect it manually, never overwrite.")
            continue
        # Public HTTPS only, no checkout or submodules. Filter requests minimize
        # initial transfer; servers may ignore the filter, so select repos carefully.
        cmd = [git, "-c", "credential.helper=", "-c", "protocol.allow=never",
               "-c", "protocol.https.allow=always", "-c", "http.followRedirects=false",
               "clone", "--depth", "1", "--filter=blob:none", "--no-checkout",
               "--no-tags", "--no-recurse-submodules", "--", entry["clone_url"], str(dest)]
        try:
            subprocess.run(cmd, check=True, timeout=args.timeout, env=env)
            sha = subprocess.run([git, "-C", str(dest), "rev-parse", "HEAD"],
                                 check=True, capture_output=True, text=True, timeout=30,
                                 env=env).stdout.strip()
            print(f"FETCHED {ident} | {sha} | {dest.relative_to(ROOT)} (source Git objects only)")
            print(f"Inspect: git -C Private/Upstream/{ident} ls-tree --name-only HEAD")
            print(f"         git -C Private/Upstream/{ident} show HEAD:README.md (when present)")
        except (subprocess.CalledProcessError, subprocess.TimeoutExpired, OSError) as exc:
            failed += 1
            print(f"FAILED {ident}: {exc}. Inspect any partial directory; do not delete user files.", file=sys.stderr)
    print("No dependency was installed or run. Release assets and file-level rights require separate review.")
    return 1 if failed else 0

if __name__ == "__main__":
    try:
        sys.exit(main())
    except (KeyError, ValueError, OSError) as exc:
        print(f"Catalog/access error: {exc}", file=sys.stderr)
        sys.exit(2)
