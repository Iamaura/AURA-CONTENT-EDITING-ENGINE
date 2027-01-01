#!/usr/bin/env python3
"""What this workstation can really do today. Read-only, and nothing is sent anywhere.

  studio.py [--json]

Words used: documented (in the tool catalog), downloaded (source or files here), installed (opens or imports here),
tested (a result is recorded). Production-ready is IAMAURA's call, so this never says it.
"""
import argparse
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
import json
import os
from pathlib import Path
import plistlib
import re
import shutil
import subprocess
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import source  # noqa: E402
import workspace  # noqa: E402

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent


def run(*cmd):
    try:
        return subprocess.run(cmd, capture_output=True, text=True, timeout=20).stdout.strip()
    except (OSError, subprocess.TimeoutExpired):
        return ""


def app(name):
    hits = sorted(Path("/Applications").glob(f"{name}*.app")) + sorted(Path("/Applications").glob(f"{name}*/{name}*.app"))
    if not hits:
        return "not installed"
    info = plistlib.loads((hits[0] / "Contents/Info.plist").read_bytes())
    return info.get("CFBundleShortVersionString", "installed")


def machine():
    memory = int(run("sysctl", "-n", "hw.memsize") or 0) / 2**30
    return {"chip": run("sysctl", "-n", "machdep.cpu.brand_string"), "memory_gb": round(memory),
            "free_on_this_mac_gb": round(shutil.disk_usage("/").free / 1e9, 1)}


def tools():
    first = (run("ffmpeg", "-version").splitlines() or [""])[0].split()
    return {"DaVinci Resolve": app("DaVinci Resolve"), "Blender": app("Blender"), "FFmpeg": first[2] if len(first) > 2 else "not installed",
            "Swift": (re.search(r"version ([\d.]+)", run("swiftc", "--version")) or [0, "not installed"])[1],
            "C++": "installed" if shutil.which("clang++") else "not installed", "Python": sys.version.split()[0]}


def libraries(drive):
    found = (p.name.removesuffix(".dist-info").rsplit("-", 1) for p in (drive / "Library/Tools/python").glob("[!.]*.dist-info"))
    return {n.lower(): v for n, v in found}


def projects(drive):
    out = {}
    for p in sorted((drive / "Projects").iterdir()):
        if p.is_dir() and not p.name.startswith("."):
            kinds = Counter()
            for folder, dirs, files in os.walk(p / "02_Media"):
                dirs[:] = [d for d in dirs if not d.startswith(".")]
                for f in files:
                    ext = f.rsplit(".", 1)[-1].lower()
                    if not f.startswith("._") and ext in ("mov", "mp4", "mxf", "wav", "aif", "aiff", "m4a", "mp3", "blend", "comp", "drp"):
                        kinds[ext] += 1
            out[p.name] = dict(kinds) or "no originals filed in 02_Media"
    return out


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--json", action="store_true")
    a = p.parse_args()
    drive = workspace.safe_local("Private/Library").resolve().parent
    with ThreadPoolExecutor(6) as pool:
        jobs = {"machine": pool.submit(machine), "apps": pool.submit(tools), "python_libraries": pool.submit(libraries, drive),
                "projects": pool.submit(projects, drive), "assets": pool.submit(source.library)}
        r = {k: j.result() for k, j in jobs.items()}
    r["assets"] = dict(Counter(x["type"] for x in r["assets"]))
    r["drive"] = {"folder": str(drive), "free_gb": round(shutil.disk_usage(drive).free / 1e9)}
    catalog = json.loads((HERE / "upstream-tools/catalog.json").read_text(encoding="utf-8"))["tools"]
    fetched = workspace.PRIVATE / "Upstream"
    libs = {re.sub(r"[-_.]", "", n) for n in r["python_libraries"]}
    alias = {"pyscenedetect": "scenedetect", "opencv": "opencvpythonheadless"}
    r["tool_catalog"] = {}
    for t in catalog:
        key = alias.get(t["id"], re.sub(r"[-_.]", "", t["id"]))
        state = [t["status"]] if t["status"] in ("tested", "built_into_host") else \
            ["installed, not tested"] if key in libs or (t["id"] == "ffmpeg" and shutil.which("ffmpeg")) else \
            ["downloaded"] if (fetched / t["id"]).is_dir() else ["documented"]
        r["tool_catalog"].setdefault(state[0].replace("_", " "), []).append(t["id"])
    effects = source.effects().values()
    r["effect_recipes"] = {s: [e["id"] for e in effects if e["status"] == s] for s in dict.fromkeys(e["status"] for e in effects)}
    r["our_titles"] = [x.get("name", x.get("id", "?")) for x in json.loads((ROOT / "AMGL-Vol1/manifest.json").read_text(encoding="utf-8"))["titles"]]
    study = HERE / "visual-research/world-morphing"
    r["references"] = {"sequences": len(json.loads((study / "sequences.json").read_text(encoding="utf-8"))["sequences"]),
                       "frames": len(json.loads((study / "manifest.json").read_text(encoding="utf-8"))["frames"])}
    r["skills"] = sorted(x.parent.name for x in (ROOT / ".claude/skills").glob("*/SKILL.md"))
    r["agents"] = sorted(x.stem for x in (ROOT / ".claude/agents").glob("*.md"))
    if a.json:
        print(json.dumps(r, indent=1, ensure_ascii=False))
        return 0
    for k, v in r.items():
        print(f"\n{k.replace('_', ' ').upper()}")
        if isinstance(v, dict):
            for n, x in v.items():
                print(f"  {n}: {', '.join(map(str, x)) if isinstance(x, list) else ' '.join(f'{c} {t}' for t, c in x.items()) if isinstance(x, dict) else x}")
        else:
            print("  " + (", ".join(map(str, v)) if isinstance(v, list) else str(v)))
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (OSError, ValueError) as e:
        print(f"Stopped: {e}", file=sys.stderr)
        sys.exit(2)
