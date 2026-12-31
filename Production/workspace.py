#!/usr/bin/env python3
"""AURA local production workspace: scaffold, audit, and verified copy-only migration.

No automatic moves, deletion, application changes, media uploads, or source edits.
All generated folders/reports are inside Git-ignored Private/.
"""
import argparse
from collections import Counter, defaultdict
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import re
import shutil
import stat
import subprocess
import sys

ROOT = Path(__file__).resolve().parent.parent
PRIVATE = ROOT / "Private"
LAYOUT = ROOT / "Production" / "workspace" / "layout.json"
ID = re.compile(r"[a-z0-9][a-z0-9-]{0,63}")
SKIP_DIRS = {".git", ".venv", "node_modules", "__pycache__", ".Spotlight-V100",
             ".Trashes", ".fseventsd", "$RECYCLE.BIN", "System Volume Information"}
ASSET_TYPES = {
    "video_candidate": ".mp4 .mov .avi .mkv .mxf .braw .r3d .ari .arx .crm .mpg .mpeg .m4v .webm .mts .m2ts",
    "audio_candidate": ".wav .aif .aiff .aifc .flac .m4a .aac .mp3 .ogg .opus",
    "image_candidate": ".jpg .jpeg .png .tif .tiff .heic .heif .webp .dng .cr2 .cr3 .nef .arw .psd .gif .bmp .svg",
    "render_or_hdr_candidate": ".exr .hdr .dpx .cin",
    "blender_scene_candidate": ".blend .blend1 .blend2",
    "geometry_candidate": ".obj .mtl .fbx .glb .gltf .abc .usd .usda .usdc .usdz .ply .stl .bin",
    "resolve_project_candidate": ".drp .dra .drt .drb .drx",
    "editorial_exchange_candidate": ".otio .otioz .aaf .edl .fcpxml",
    "fusion_preset_or_comp_candidate": ".setting .comp .drfx .fuse .dctl",
    "archive_candidate": ".zip .7z .rar .tar .gz",
    "font_candidate": ".otf .ttf .ttc .woff .woff2",
    "color_candidate": ".cube .3dl .look .ocio",
}
BY_EXT = {ext: category for category, vals in ASSET_TYPES.items() for ext in vals.split()}

def sha256(path):
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()

def safe_local(relative):
    if not isinstance(relative, str) or "\\" in relative or ":" in relative:
        raise ValueError(f"Invalid forward-slash workspace path: {relative!r}")
    p = PurePosixPath(relative)
    if p.is_absolute() or any(part in (".", "..", "") for part in relative.split("/")):
        raise ValueError(f"Unsafe workspace path: {relative!r}")
    if not p.parts or p.parts[0] != "Private":
        raise ValueError("Workspace writes must begin with Private/")
    candidate = ROOT.joinpath(*p.parts)
    if candidate.resolve() != candidate:
        raise ValueError(f"Refusing symlink or redirected path: {candidate}")
    return candidate

def require_ignored():
    if shutil.which("git") is None:
        raise ValueError("Git is required to verify this is an ignored local workspace.")
    r = subprocess.run(["git", "-C", str(ROOT), "check-ignore", "--no-index",
                        "--quiet", "--", "Private/"], check=False)
    if r.returncode != 0:
        raise ValueError("Private/ must be ignored in a valid AURA Git checkout. No write made.")
    safe_local("Private")

def layout():
    data = json.loads(LAYOUT.read_text(encoding="utf-8"))
    if data["schema_version"] != 1:
        raise ValueError("Unsupported workspace layout version.")
    return data

def valid_id(value):
    if not ID.fullmatch(value):
        raise ValueError(f"Use a lower-case stable project/shot ID: {value!r}")
    return value

def timestamp():
    return datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")

def report(folder, name, data):
    path = safe_local(f"Private/Admin/{folder}/{name}-{timestamp()}.json")
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("x", encoding="utf-8") as handle:
        json.dump(data, handle, indent=2, ensure_ascii=True)
        handle.write("\n")
    print(f"Local report: {path.relative_to(ROOT).as_posix()}")
    return path

def init(args):
    spec = layout()
    ids = list(dict.fromkeys(args.project or [p["id"] for p in spec["projects"]]))
    for project in ids:
        valid_id(project)
    shots = []
    for value in args.shot:
        project, sep, shot = value.partition(":")
        if not sep or project not in ids:
            raise ValueError("--shot must be project-id:shot-id for an initialized project.")
        shots.append((valid_id(project), valid_id(shot)))
    dirs = [f"Private/{d}" for d in spec["global_dirs"]]
    dirs += [f"Private/Projects/{p}/{d}" for p in ids for d in spec["project_dirs"]]
    dirs += [f"Private/Cache/{p}" for p in ids]
    dirs += [f"Private/Projects/{p}/04_Shots/{s}/{d}" for p, s in shots for d in spec["shot_dirs"]]
    paths = [safe_local(d) for d in dirs]
    if args.dry_run:
        print("\n".join(str(p.relative_to(ROOT)) for p in paths))
        print(f"Planned {len(paths)} directory slots. No writes.")
        return 0
    require_ignored()
    for path in paths:
        path.mkdir(parents=True, exist_ok=True)
    print(f"Initialized {len(ids)} project workspaces and {len(shots)} shot workspaces; {len(paths)} required directories present.")
    return 0

def git_tracked():
    r = subprocess.run(["git", "-C", str(ROOT), "ls-files", "-z"],
                       check=True, capture_output=True)
    return {ROOT / os.fsdecode(p) for p in r.stdout.split(b"\0") if p}

def canonical(path):
    try:
        rel = path.relative_to(PRIVATE)
    except ValueError:
        return False
    return bool(rel.parts and rel.parts[0] in ("Projects", "Library", "Archive"))

def inventory(args):
    require_ignored()
    tracked = git_tracked()
    scan_roots = [ROOT] + [Path(p).expanduser().resolve() for p in args.scan_root]
    errors = []
    entries = []
    seen = set()
    counts = Counter()
    skipped = Counter()
    excludes = {PRIVATE / d for d in ("Admin", "Upstream", "Cache")}

    def onerror(err):
        errors.append({"path": str(getattr(err, "filename", "")), "error": str(err)})

    def add(path, kind, directory=False):
        if path in seen or path in tracked or path.is_symlink():
            skipped["tracked_or_duplicate_or_symlink"] += 1
            return
        seen.add(path)
        try:
            info = path.stat()
            if not directory and not stat.S_ISREG(info.st_mode):
                skipped["not_regular_file"] += 1
                return
            size = None if directory else info.st_size
            row = {"source": str(path), "kind": kind, "bytes": size,
                   "modified_ns": info.st_mtime_ns,
                   "location": "canonical" if canonical(path) else "legacy_or_external",
                   "status": "unclassified_needs_human_review",
                   "sha256": sha256(path) if args.hash and not directory else None}
            entries.append(row)
            counts[kind] += 1
        except (OSError, ValueError) as err:
            errors.append({"path": str(path), "error": str(err)})

    for root in dict.fromkeys(scan_roots):
        if not root.is_dir():
            errors.append({"path": str(root), "error": "Not an accessible directory"})
            continue
        if root in excludes or any(parent in excludes for parent in root.parents):
            skipped["excluded_cache_or_admin"] += 1
            continue
        for directory, dirs, files in os.walk(root, topdown=True, followlinks=False, onerror=onerror):
            base = Path(directory)
            for name in sorted(dirs):
                path = base / name
                if name in SKIP_DIRS or path.is_symlink() or path in excludes:
                    dirs.remove(name)
                    skipped["excluded_directory"] += 1
                elif path.suffix.lower() == ".dra":
                    dirs.remove(name)
                    add(path, "resolve_archive_directory_manual_review", directory=True)
            for name in sorted(files):
                path = base / name
                kind = BY_EXT.get(path.suffix.lower())
                if not kind:
                    skipped["other_extension"] += 1
                    continue
                add(path, kind)

    byhash = defaultdict(list)
    for item in entries:
        if item["sha256"]:
            byhash[item["sha256"]].append(item["source"])
    dupes = {k: v for k, v in byhash.items() if len(v) > 1}
    payload = {"schema_version": 1, "generated_utc": timestamp(), "scan_roots": list(map(str, dict.fromkeys(scan_roots))),
               "hashes_computed": args.hash, "candidate_count": len(entries),
               "candidate_bytes": sum(x["bytes"] or 0 for x in entries), "categories": dict(counts),
               "by_location": dict(Counter(x["location"] for x in entries)),
               "duplicate_hashes": dupes, "skipped_counts": dict(skipped),
               "errors": errors, "entries": entries,
               "warning": "Filename/type hints are not provenance, approval or project ownership. No file moved."}
    report("Inventory", "media-inventory", payload)
    print(f"{len(entries)} media/asset candidates; {len(dupes)} exact-byte duplicate groups; {len(errors)} scan errors.")
    print(" ".join(f"{k}={v}" for k, v in sorted(counts.items())))
    return 1 if errors else 0

def copy_plan(args):
    require_ignored()
    plan = json.loads(Path(args.plan).expanduser().read_text(encoding="utf-8"))
    if plan.get("schema_version") != 1 or not isinstance(plan.get("files"), list):
        raise ValueError("Expected a schema_version=1 plan with a files array.")
    if args.apply and plan.get("reviewed_for_copy") is not True:
        raise ValueError("Set reviewed_for_copy: true only once the explicit mapping has been reviewed.")
    rows = []
    unique_destinations = set()
    total = 0
    for f in plan["files"]:
        raw = Path(f["source"]).expanduser()
        if not raw.is_absolute() or raw.is_symlink():
            raise ValueError(f"Specify a real absolute source file: {raw}")
        source = raw.resolve(strict=True)
        if not source.is_file() or not stat.S_ISREG(source.stat().st_mode):
            raise ValueError(f"Only regular files can be copied. Archive directories require manual review: {source}")
        dest_rel = f["destination"]
        dest = safe_local(dest_rel)
        rel = dest.relative_to(PRIVATE)
        if len(rel.parts) < 3 or rel.parts[0] not in ("Library", "Projects"):
            raise ValueError(f"Copy only into Library/ or Projects/ production paths: {dest_rel}")
        ident = str(dest).casefold()
        if ident in unique_destinations:
            raise ValueError(f"Duplicate or case-colliding destination: {dest_rel}")
        unique_destinations.add(ident)
        digest = f["sha256"].lower()
        if not re.fullmatch(r"[0-9a-f]{64}", digest):
            raise ValueError(f"Expected a verified SHA-256: {source}")
        if sha256(source) != digest:
            raise ValueError(f"Source hash changed or incorrect; no copy: {source}")
        if dest.is_symlink():
            raise ValueError(f"Destination symlink: {dest}")
        if dest.exists():
            if not dest.is_file() or sha256(dest) != digest:
                raise FileExistsError(f"Destination conflict; no copy: {dest}")
            state = "identical_already_present"
        else:
            state = "pending"
            total += source.stat().st_size
        rows.append((source, dest, digest, state))
    free = shutil.disk_usage(ROOT).free
    if total > free:
        raise ValueError("Insufficient free bytes on the workspace volume for this copy.")
    print(f"Preflight: {len(rows)} verified mappings, {total} new bytes, workspace volume free {free} bytes.")
    for source, dest, _, state in rows:
        print(f"{state}: {source} -> {dest.relative_to(ROOT)}")
    if not args.apply:
        print("Dry-run only. Nothing copied. Review per-volume free space and all mappings before --apply.")
        return 0
    results = []
    for source, dest, digest, state in rows:
        row = {"source": str(source), "destination": dest.relative_to(ROOT).as_posix(), "sha256": digest, "state": state}
        created = False
        try:
            safe_local(row["destination"])
            if state == "pending":
                dest.parent.mkdir(parents=True, exist_ok=True)
                with source.open("rb") as src:
                    with dest.open("xb") as dst:
                        created = True
                        shutil.copyfileobj(src, dst, length=1024 * 1024)
                        dst.flush()
                        os.fsync(dst.fileno())
                if sha256(dest) != digest:
                    raise ValueError("Destination checksum mismatch")
                row["state"] = "copied_verified"
            elif not dest.is_file() or sha256(dest) != digest:
                raise ValueError("Existing destination changed after preflight")
        except (OSError, ValueError) as exc:
            if created:
                try:
                    dest.unlink()  # only an incomplete new file created by this invocation
                except OSError as cleanup:
                    row["cleanup_error"] = str(cleanup)
            row["state"] = "failed"
            row["error"] = str(exc)
            results.append(row)
            break  # keep already verified copies, stop on first failure
        results.append(row)
    failed = any(r["state"] == "failed" for r in results)
    report("Migration", "copy-receipt", {"schema_version": 1, "created_utc": timestamp(),
           "planned": len(rows), "completed": len(results), "files": results,
           "status": "stopped_on_failure" if failed else "verified_copies_only",
           "originals_retained": True})
    print("Original sources retained. Relink/validate application copies separately. No move or delete command.")
    return 1 if failed else 0

def main():
    p = argparse.ArgumentParser(description=__doc__)
    sub = p.add_subparsers(dest="command", required=True)
    a = sub.add_parser("init", help="Create the canonical ignored folder structure")
    a.add_argument("--project", action="append", help="Project ID; repeat to select. Default: all known projects.")
    a.add_argument("--shot", action="append", default=[], help="project-id:shot-id; repeat after confirming shot IDs")
    a.add_argument("--dry-run", action="store_true")
    a.set_defaults(fn=init)
    b = sub.add_parser("inventory", help="Read-only scan; write private report")
    b.add_argument("--scan-root", action="append", default=[], help="Additional explicitly authorized media folder; repeat as needed")
    b.add_argument("--hash", action="store_true", help="Compute full-file SHA-256 and duplicate groups (can take time)")
    b.set_defaults(fn=inventory)
    c = sub.add_parser("copy", help="Preflight a manually reviewed plan; verify copies only on --apply")
    c.add_argument("--plan", required=True)
    c.add_argument("--apply", action="store_true")
    c.set_defaults(fn=copy_plan)
    args = p.parse_args()
    try:
        return args.fn(args)
    except (OSError, ValueError, KeyError, TypeError, subprocess.CalledProcessError) as err:
        print(f"Stopped safely: {err}", file=sys.stderr)
        return 2

if __name__ == "__main__":
    sys.exit(main())
