"""Measure shape changes inside Blender. Geometry only: it never renders a picture. D04-02, issue #16.

  Blender -b --factory-startup --disable-autoexec --python-exit-code 1 --python Production/effects/morphlab.py -- JOB ...

  trial PAIR WAY [--cell .02] [--frames 24] [--clock legacy|settle]   every frame of one change, measured, with its faults
        PAIR  same, balls (apart), ring (ball to ring), word (GOLD to ring; needs the media drive for the font)
        WAY   champion (melt.py as it is), or align+level, such as box+volume, none+volume, box+zero, none+zero
  cost --cell .014                     peak memory and time of one field pair on the word's grid
  camera                               this engine's projection against Blender's own
  film MELT.PY [--add '{"solver": ...}']  fingerprints of the shapes melt.py, or a copy of it, makes. Proves nothing moved
  cache, refuse, band, heavy           stored fields, bad shapes, a narrow band against a full one, memory of a dense mesh

Prints one line starting LAB with the result as JSON.
"""
import argparse
import importlib.util
import json
import math
from pathlib import Path
import resource
import sys
import tempfile
import time

import bmesh
import bpy
from mathutils.bvhtree import BVHTree
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import melt  # noqa: E402
import morphfield as mf  # noqa: E402
import morphplan  # noqa: E402
import rooms  # noqa: E402
import scene_state  # noqa: E402
import simulate  # noqa: E402


def mb():
    return round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / (2 ** 20 if sys.platform == "darwin" else 1024), 1)


def taken(make):
    """A Blender primitive as world-space points and triangles."""
    had = set(bpy.data.objects)
    make()
    new = [o for o in bpy.data.objects if o not in had]
    out = mf.weld(*melt.triangles(new))
    for o in new:
        bpy.data.objects.remove(o)
    return out


def ball(at, r):
    return taken(lambda: bpy.ops.mesh.primitive_uv_sphere_add(segments=64, ring_count=32, radius=r, location=at))


def ring(high=.8):
    return taken(lambda: bpy.ops.mesh.primitive_torus_add(major_segments=96, minor_segments=32, major_radius=high * .41, minor_radius=high * .09,
                                                          location=(0, 0, high / 2), rotation=(math.pi / 2, 0, math.radians(25))))


def word(text="GOLD"):
    return taken(lambda: simulate.glyphs({"word": text, "font": "fonts:anton"}, rooms.tint((1, 1, 1))))


PAIRS = {"same": lambda: (ball((0, 0, .4), .3), ball((0, 0, .4), .3)), "balls": lambda: (ball((-.5, 0, .3), .2), ball((.5, 0, .3), .2)),
         "ring": lambda: (ball((0, 0, .4), .3), ring()), "word": lambda: (word(), ring())}


def closest(tree, p, most=40000):
    """How far points sit from a surface: the largest and the middle distance."""
    d = [tree.find_nearest(v)[3] for v in p[::max(1, len(p) // most)].tolist()]
    return max(d), float(np.median(d))


def trial(a):
    first, second = PAIRS[a.pair]()
    ends = [mf.measure(*x) for x in (first, second)]
    begin = time.time()
    if a.way == "champion":
        melt.CELL = a.cell
        both = np.concatenate([first[0], second[0]])
        low = both.min(0) - .12
        size = tuple(int(v) for v in np.ceil((both.max(0) + .12 - low) / a.cell))
        goal, middle = melt.field(*second, low, size), second[0].mean(0)
        grid = {"size": size, "cells": math.prod(size)}
        made = lambda u, f: (*melt.between(*first, goal, middle, low, size, u, f), None, {})
    else:
        align, level = a.way.split("+")
        morph = mf.Morph(first, second, align, level, a.cell, memory_mb=a.memory_mb)
        grid, made = morph.grid, lambda u, f: morph.frame(u)
    clock = {"legacy": melt.when, "settle": morphplan.settle, "even": lambda f, a, b: min(max((f - a) / (b - a), 0.0), 1.0)}[a.clock]  # (frame, start, end)
    start, n = 4, a.frames
    frames = [*range(start, start + n + 1), start + n + 3, start + n + 6, start + n + 12]
    rows, last, tree = [], None, None
    for f in frames:
        u = clock(f, start, start + n)
        try:
            p, t, q, share, facts = made(u, f)
        except ValueError as e:
            rows.append({"frame": f, "u": u, "pieces": 0, "volume": 0, "holes": 0, "stopped": str(e)})
            tree = None
            continue
        t = mf.flat(t, q)
        r = {"frame": f, "u": u, "shape": mf.fingerprint(p, t)[:16], **mf.measure(p, t), "target": facts.get("target"), "band": facts.get("band"), "dust": facts.get("dust")}
        below = float(p[:, 2].min()) if len(p) else 0.0
        r["under_floor"] = max(0.0, -below)
        if len(t):
            now = BVHTree.FromPolygons(p.tolist(), t.tolist())
            if tree and f <= start + n and not a.quick:  # both ways, so a part that appears or disappears counts too
                r["step"] = max(closest(tree, p)[0], closest(now, last)[0])
            for name, k, shape in (("first", start, first), ("second", start + n, second)):
                if f == k:
                    other = BVHTree.FromPolygons(shape[0].tolist(), shape[1].tolist())
                    r["gap"] = max(closest(other, p)[0], closest(now, shape[0])[0])
            if share is not None:
                r["share"] = [float(share.min()), float(share.max())]
            tree, last = now, p
        else:
            tree = None
        rows.append(r)
    allowed = morphplan.faults(rows, a.cell, ends)
    vols = [r["volume"] for r in rows if r["frame"] <= start + n]
    steps = [r["step"] for r in rows if "step" in r]
    return {"pair": a.pair, "way": a.way, "clock": a.clock, "cell": a.cell, "grid": grid, "ends": [[round(e["volume"], 5), e["pieces"], e["holes"]] for e in ends],
            "least_volume": round(min(vols) / min(e["volume"] for e in ends), 3), "gone_frames": sum(not r["pieces"] for r in rows if r["frame"] <= start + n),
            "most_pieces": max(r["pieces"] for r in rows), "most_bubbles": max(r.get("bubbles", 0) for r in rows),
            "least_piece_cells": round(min(r["least"] for r in rows if r["pieces"]) / a.cell ** 3, 1), "worst_step_over_mean": round(max(steps) / (sum(steps) / len(steps)), 2) if steps and sum(steps) else None,
            "start_gap_cells": rows[0].get("gap") and round(rows[0]["gap"] / a.cell, 2),
            "end_gap_cells": next((round(r["gap"] / a.cell, 2) for r in rows[1:] if "gap" in r), None),
            "under_floor_cells": round(max(r.get("under_floor", 0) for r in rows) / a.cell, 2),
            "knock": round(morphplan.knock(lambda f: clock(f, start, start + n), start, start + n), 4), "seconds_per_frame": round((time.time() - begin) / len(frames), 2), "peak_mb": mb(),
            "faults": allowed, "rows": rows}


def cost(a):
    first, second = PAIRS["word"]()
    before, t = mb(), time.time()
    morph = mf.Morph(first, second, a.align, cell=a.cell, memory_mb=a.memory_mb)
    built, t2 = time.time() - t, time.time()
    for u in (.3, .6, .9):
        morph.frame(u)
    used = mb() - before
    return {"cell": a.cell, "cells": morph.grid["cells"], "size": morph.grid["size"], "before_mb": before, "added_mb": round(used, 1),
            "align": a.align, "band": morph.band, "planned_mb": morph.grid["peak_mb"],
            "build_s": round(built, 2), "frame_s": round((time.time() - t2) / 3, 2)}


def camera(a):
    """Blender's answer is the reference here."""
    from bpy_extras.object_utils import world_to_camera_view
    from mathutils import Euler
    s, rng, worst = bpy.context.scene, np.random.default_rng(4), 0.0
    cam = rooms.lens()
    for w, h in ((1080, 1920), (1920, 1080), (1080, 1080)):
        s.render.resolution_x, s.render.resolution_y = w, h
        for _ in range(20):
            cam.location = rng.uniform(-3, 3, 3)
            cam.rotation_euler = Euler(rng.uniform(-3, 3, 3))
            cam.data.lens = float(rng.uniform(18, 85))
            bpy.context.view_layer.update()
            k, view = scene_state.blender_camera([list(r) for r in cam.matrix_world], w, h, cam.data.lens, cam.data.sensor_height)
            p = cam.matrix_world @ __import__("mathutils").Vector((*rng.uniform(-.3, .3, 2), -float(rng.uniform(1, 9))))
            there = world_to_camera_view(s, cam, p)
            x, y, z = scene_state.project(k, view, p)
            worst = max(worst, abs(x - there.x * w), abs(y - (1 - there.y) * h), abs(z - there.z) * 1000)
    return {"views": 60, "worst_px": worst}


def film(a):
    """Run melt.py, or an exact copy of it, up to but never into its render."""
    spec = importlib.util.spec_from_file_location("copy_of_melt", a.file)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    me, out = None, {"host": [bpy.app.version_string, ".".join(map(str, m.vdb.LIBRARY_VERSION))], "shapes": {}}

    def collect(_, count):
        for f in map(int, a.at.split(",")):
            bpy.context.scene.frame_set(f)
            me = bpy.data.objects["melt"].data
            p, q = np.empty(len(me.vertices) * 3, np.float32), np.empty(len(me.loops), np.int32)
            me.vertices.foreach_get("co", p)
            me.loops.foreach_get("vertex_index", q)
            b = bmesh.new()
            b.from_mesh(me)
            out["shapes"][f] = [mf.fingerprint(p, q)[:16], round(b.calc_volume(signed=True), 5), len(me.vertices)]  # below 0: the faces point inward
            b.free()
        out["share"] = "aura_share" in me.attributes
    m.rooms.render = collect
    m.world.light = lambda *_: None
    m.world.material = lambda *_: rooms.tint((.1, .1, .1))
    with tempfile.TemporaryDirectory() as d:
        shot = {"word": "GOLD", "font": "fonts:anton", "object": "ring", "height": .8, "frames": 60, "melt": [18, 42], "light": "x", "floor": "x"}
        shot.update(json.loads(a.add))
        if "ball" in shot:
            del shot["word"], shot["font"]
        (Path(d) / "shot.json").write_text(json.dumps(shot))
        sys.argv = ["melt", "--", d + "/shot.json", "--out", d, "--scale", "50"]
        try:
            m.main()
        except SystemExit as e:
            out["stopped"] = str(e)
        state = Path(d) / "scene-state.json"
        out["state"] = scene_state.validate(scene_state.read(state)) if state.exists() else None
        if state.exists():
            out["size"], out["made_with"] = [scene_state.read(state)["raster"][k] for k in ("width", "height")], scene_state.read(state)["made_with"]
    return out


def cache(a):
    """A stored field must give the same shape, a changed setting must not find it, and a damaged one must stop the work."""
    first, second = PAIRS["ring"]()
    with tempfile.TemporaryDirectory() as d:
        ways = {"none": None, "cold": d, "warm": d}
        made = {k: mf.fingerprint(*mf.Morph(first, second, "none", cell=.04, cache=v).frame(.5)[:2]) for k, v in ways.items()}
        kept = sorted(Path(d).glob("*.npz"))
        mf.Morph(first, second, "none", cell=.05, cache=d)
        after = len(list(Path(d).glob("*.npz")))
        for path in kept:
            b = bytearray(path.read_bytes())
            b[len(b) // 2] ^= 255
            path.write_bytes(b)
        try:
            mf.Morph(first, second, "none", cell=.04, cache=d)
            stopped = None
        except Exception as e:
            stopped = f"{type(e).__name__}: {e}"
    return {"same": len(set(made.values())) == 1, "files": len(kept), "files_after_new_cell": after, "damaged": stopped}


def band(a):
    """A narrow band must give exactly the shape a full one gives."""
    first, second = PAIRS["ring"]()
    thin, full = (mf.Morph(first, second, cell=.04) for _ in range(2))
    full.grid = full.plan(full.full)
    full.band = full.grid["band"]
    return {"same": [mf.fingerprint(*thin.frame(u)[:2]) == mf.fingerprint(*full.frame(u)[:2]) for u in (.3, .6, .9)], "bands": [thin.band, full.band]}


def heavy(a):
    """A dense mesh on a small grid: most of the memory is the mesh."""
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=7, radius=.3)
    shape = melt.triangles([bpy.context.object])
    before = mb()
    m = mf.Morph(shape, shape, cell=.03, memory_mb=1024)
    m.frame(.5)
    return {"planned_mb": m.grid["peak_mb"], "added_mb": round(mb() - before, 1), "triangles": len(shape[1])}


def refuse(a):
    """Bad shapes must be named, not filmed."""
    good, out = ball((0, 0, .4), .3), {}
    p, t = good
    for name, shape, more in (("open", (p, t[:-9]), {}), ("inside_out", (p, t[:, ::-1]), {}), ("nan", (np.where(np.arange(len(p))[:, None] == 5, np.nan, p), t), {}),
                              ("empty", (p, t[:0]), {}), ("twisted", (p, np.where(np.arange(len(t))[:, None] % 3 == 0, t[:, ::-1], t)), {}), ("missing_point", (p, np.where(t == 4, 99999, t)), {}),
                              ("half_inside_out", (np.concatenate([p, p + np.float32([1, 0, 0])]), np.concatenate([t, t[:, ::-1] + len(p)])), {}),
                              ("overlap", (np.concatenate([p, p + np.float32([.1, 0, 0])]), np.concatenate([t, t + len(p)])), {}), ("too_big", good, {"cell": .002}), ("apart", ball((2, 0, .4), .3), {"align": "none", "level": "zero"})):
        try:
            mf.Morph(good, shape, **{"cell": .05, "memory_mb": 256, **more}).frame(.5)
            out[name] = None
        except ValueError as e:
            out[name] = str(e)
    return out


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    s = p.add_subparsers(dest="job", required=True)
    t = s.add_parser("trial")
    t.add_argument("pair", choices=PAIRS)
    t.add_argument("way")
    t.add_argument("--frames", type=int, default=24)
    t.add_argument("--clock", choices=("legacy", "settle", "even"), default="legacy")
    t.add_argument("--quick", action="store_true", help="skip the distance between frames")
    c = s.add_parser("cost")
    c.add_argument("--align", choices=("none", "box"), default="box")
    for x in (t, c):
        x.add_argument("--cell", type=float, default=.02)
        x.add_argument("--memory-mb", type=float, default=1024)
    s.add_parser("camera")
    f = s.add_parser("film")
    f.add_argument("file")
    f.add_argument("--add", default="{}")
    f.add_argument("--at", default="24,36")
    s.add_parser("cache")
    s.add_parser("refuse")
    s.add_parser("band")
    s.add_parser("heavy")
    a = p.parse_args(sys.argv[sys.argv.index("--") + 1:])
    print("LAB " + json.dumps({"trial": trial, "cost": cost, "camera": camera, "film": film, "cache": cache, "refuse": refuse, "band": band, "heavy": heavy}[a.job](a)))


if __name__ == "__main__":
    main()
