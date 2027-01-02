"""A solid word melts and settles into an object, as one piece of material with weight.

  Blender -b --factory-startup --disable-autoexec --python-exit-code 1 --python Production/effects/melt.py -- \
      melt.json --out <folder> [--frames 1-60 | 1,20,40] [--scale 25] [--samples 16] [--save]

melt.json: {"word": "GOLD", "font": "fonts:anton", "object": "sphere" | "ring" | "<library model id>", "height": 0.8, "frames": 60, "melt": [18, 42],
            "colour": [.8,.45,.08], "to_colour": [.8,.45,.08], "rough": .2, "metal": 1, "turn_object": 0,
            "light": "polyhaven:studio_small_05", "floor": "ambientcg:Asphalt025C", "wet": .5}
Instead of "word" and "font", "ball": <radius in metres> starts from a ball on the floor, for tests. Before melt[0] the true letters stand. Between, they soften, run together and pull toward the object. At melt[1] it lands with a small
overshoot. A library model then takes over with its own surface: put a light hit or a letter pass on that frame.

Optional, still a study (issue #16): "solver": {"align": "box", "level": "volume", "clock": "settle", "cell": .014, "memory_mb": 1024, "cache": "<folder>"}
keeps the object's weight while it travels. Every frame is worked out and judged before the first is filmed; any fault stops the job.
To film with the faults you know about, add "accept": "<why>" to solver. It also needs "scope" (see scene_state.py), writes
scene-state.json and melt-report.json, and wants a new folder for each version. Without "solver" nothing changes.
"""
import argparse
import json
import math
from pathlib import Path
import sys

import bpy
import numpy as np
import openvdb as vdb

sys.path.insert(0, str(Path(__file__).resolve().parent))
import morphfield  # noqa: E402
import morphplan  # noqa: E402
import rooms  # noqa: E402
import scene_state  # noqa: E402
import simulate  # noqa: E402
import world  # noqa: E402

CELL = .014


def triangles(objects):
    """World-space points and triangles of several objects as one."""
    points, tris, base = [], [], 0
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    for o in objects:
        e = o.evaluated_get(dg)
        me = e.to_mesh()
        me.calc_loop_triangles()
        p = np.empty(len(me.vertices) * 3, np.float32)
        me.vertices.foreach_get("co", p)
        t = np.empty(len(me.loop_triangles) * 3, np.int32)
        me.loop_triangles.foreach_get("vertices", t)
        m = np.array(o.matrix_world, np.float32)
        points.append(p.reshape(-1, 3) @ m[:3, :3].T + m[:3, 3])
        tris.append(t.reshape(-1, 3) + base)
        base += len(points[-1])
        e.to_mesh_clear()
    return np.concatenate(points), np.concatenate(tris)


def solid(objects, cell=CELL):
    """Close a model's holes so it has an inside."""
    p, t = triangles(objects)
    me = bpy.data.meshes.new("solid")
    me.from_pydata(p.tolist(), [], t.tolist())
    o = bpy.data.objects.new("solid", me)
    bpy.context.collection.objects.link(o)
    m = o.modifiers.new("close", "REMESH")
    m.mode, m.voxel_size = "VOXEL", cell
    out = triangles([o])
    bpy.data.objects.remove(o)
    return out


def field(points, tris, low, size):
    """Distance to the surface at every cell, negative inside."""
    x = vdb.createLinearTransform(voxelSize=CELL)
    x.postTranslate([float(v) for v in low])
    g = vdb.FloatGrid.createLevelSetFromPolygons(points, triangles=tris.astype(np.uint32), transform=x, halfWidth=float(max(size)))
    a = np.empty(size, np.float32)
    g.copyToArray(a)
    return a


def skin(a, low):
    g = vdb.FloatGrid(CELL)
    g.copyFromArray(a)
    p, t, q = g.convertToPolygons(isovalue=0.0, adaptivity=0.0)
    return p * CELL + low, t, q


def between(p, tris, goal, middle, low, size, t, f):
    """The moving shape at progress t, as it has always been."""
    q, k = p.copy(), min(t, 1)
    q[:, 0] += (middle[0] - q[:, 0]) * .55 * k
    q[:, 2] *= 1 - .3 * k  # it sags before it gathers
    q[:, 0] += .035 * k * np.sin(q[:, 2] * 9 + f * .35)
    return skin(field(q, tris, low, size) * (1 - t) + goal * t - .03 * math.sin(math.pi * k), low)


def when(f, a, b):
    """0 to 1: holds back, runs, then lands a little too far and comes back."""
    if f <= a:
        return 0.0
    if f >= b:
        return 1 + .07 * math.exp(-(f - b) / 3.5) * math.sin((f - b) * .9)
    x = (f - a) / (b - a)
    return x * x * (3 - 2 * x)


def describe(c, n, start, cam, shapes, colour, scale, made):
    """This shot in the shared terms, so the composite and the checks need not guess. Stops if anything does not add up."""
    size = 1080 * scale // 100, 1920 * scale // 100
    k, view = scene_state.blender_camera([list(r) for r in cam.matrix_world], *size, cam.data.lens, cam.data.sensor_height)
    state = {
        "schema": scene_state.NAME, "version": scene_state.VERSION, "id": c.get("id", "melt"), "scope": c.get("scope"), "source": None, "made_with": made, "space": scene_state.SPACE,
        "clock": {"fps": [30, 1], "timebase": [1, 30], "first": 1, "last": n, "pts": None},
        "raster": {"width": size[0], "height": size[1], "pixel_aspect": [1, 1], "pixel_center": .5, "origin": "top-left"},
        "color": {"primaries": "rec709", "transfer": "agx", "range": "full"},
        "camera": {"k": k, "distortion": "none", "doubt_px": 0, "poses": [{"frame": f, "world_to_camera": view} for f in range(1, n + 1)]},
        "materials": [{"id": f"{x}-metal", "base_color": list(v), "roughness": c.get("rough", .2), "metallic": c.get("metal", 1), "values": "scene-linear"}
                      for x, v in zip(("word", "object"), colour)],
        "objects": [{"id": x, "kind": kind, "material": f"{x}-metal", "to_world": scene_state.IDENTITY, "sha256": morphfield.fingerprint(*shape),
                     "topology": "may-change", "volume": "follow" if made["level"] == "volume" else "free", "seed": 0} for (x, kind), shape in zip((("word", "word"), ("object", "mesh")), shapes)],
        "layers": [], "cues": c.get("cues") or [{"id": "melt", "kind": "placeholder", "frame": start, "moves": ["word", "object"], "checked_by": None}],
        "intervals": c.get("intervals"), "unknown": {"source": "all made in Blender, no footage", **({} if c.get("intervals") else {"intervals": "no frame plan was given"})}}
    if "ball" in c:
        state["objects"][0].update(id="ball", kind="mesh", material="ball-metal")
        state["materials"][0]["id"] = "ball-metal"
        for cue in state["cues"] if not c.get("cues") else []:
            cue["moves"] = ["ball", "object"]
    bad = scene_state.validate(state)
    if bad:
        raise SystemExit("The shot does not add up: " + "; ".join(bad))
    return state


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("melt")
    p.add_argument("--out", required=True)
    p.add_argument("--frames")
    p.add_argument("--scale", type=int, default=100)
    p.add_argument("--samples", type=int, default=40)
    p.add_argument("--save", action="store_true")
    a = p.parse_args(sys.argv[sys.argv.index("--") + 1:])
    c = json.loads(Path(a.melt).read_text())
    n, (start, end), high, s = c["frames"], c["melt"], c.get("height", .8), bpy.context.scene
    if not 8 <= start < end - 7 or end > n - 6:
        raise SystemExit("Give the word 8 frames to be read, the melt 8 or more, and the object 6 to settle")
    new, clock = dict(c.get("solver") or {}), when
    if set(new) - {"align", "level", "cell", "memory_mb", "cache", "clock", "accept"} or new.get("clock", "legacy") not in ("legacy", "settle"):
        raise SystemExit("solver takes align, level, cell, memory_mb, cache, accept, and clock (legacy or settle)")
    if new.pop("clock", "legacy") == "settle":
        clock = morphplan.settle
        if end > n - 12:
            raise SystemExit("The settle clock needs 12 frames after the melt to come to rest")
    accept = new.pop("accept", None)
    if "solver" in c and not {"align", "level"} <= set(new):
        raise SystemExit("solver needs align and level, so the record says what was used")
    for o in list(bpy.data.objects):
        bpy.data.objects.remove(o)
    world.light(c["light"], c.get("turn", 0), c.get("strength", 1))
    bpy.ops.mesh.primitive_plane_add(size=40)
    bpy.context.object.data.materials.append(world.material(c["floor"], c.get("tile", 20), c.get("wet", 0)))
    first, last = c.get("colour", (.8, .45, .08)), c.get("to_colour", c.get("colour", (.8, .45, .08)))
    mat = rooms.tint(first, c.get("rough", .2), c.get("metal", 1))
    shader = mat.node_tree.nodes["Principled BSDF"]
    if "ball" in c:
        if "word" in c:
            raise SystemExit("Start from a word or a ball, not both")
        bpy.ops.mesh.primitive_uv_sphere_add(segments=96, ring_count=48, radius=c["ball"], location=(0, 0, c["ball"]))
        bpy.ops.object.shade_smooth()
        letters = [bpy.context.object]
        letters[0].data.materials.append(mat)
    else:
        letters = simulate.glyphs(c, mat)
    had = set(bpy.data.objects)
    kind, real = c["object"], []
    if kind == "sphere":
        bpy.ops.mesh.primitive_uv_sphere_add(segments=96, ring_count=48, radius=high / 2, location=(0, 0, high / 2))
    elif kind == "ring":
        bpy.ops.mesh.primitive_torus_add(major_segments=128, minor_segments=40, major_radius=high * .41, minor_radius=high * .09,
                                         location=(0, 0, high / 2), rotation=(math.pi / 2, 0, math.radians(c.get("turn_object", 25))))
    else:
        world.prop(kind, (0, 0, 0), high, c.get("turn_object", 0))
        real = [o for o in bpy.data.objects if o not in had and o.type == "MESH"]
    thing = [o for o in bpy.data.objects if o not in had and o.type == "MESH"]
    b_points, b_tris = solid(thing, new.get("cell", CELL))
    a_points, a_tris = triangles(letters)
    morph = low = size = goal = middle = None
    if new:
        morph = morphfield.Morph((a_points, a_tris), (b_points, b_tris), **new)
        shots, rows, found = morphfield.film(morph, [(f, clock(f, start, end)) for f in range(start, n + 1)])
        made = {"tool": "melt.py", "solver": morphplan.VERSION, "blender": bpy.app.version_string, "openvdb": ".".join(map(str, vdb.LIBRARY_VERSION)),
                "align": morph.align, "level": morph.level, "clock": "settle" if clock is morphplan.settle else "legacy", "cell": morph.grid["cell"],
                "band": morph.band, "samples": a.samples, "accepted": accept or "", "takes_over": kind if real else ""}
        print("MELT " + json.dumps({"grid": morph.grid, "faults": found}))
        if found and not (isinstance(accept, str) and accept.strip()):
            raise SystemExit("Nothing was filmed: " + "; ".join(found))
    else:
        both = np.concatenate([a_points, b_points])
        low = both.min(0) - .12
        size = tuple(int(v) for v in np.ceil((both.max(0) + .12 - low) / CELL))
        goal = field(b_points, b_tris, low, size)
        middle = b_points.mean(0)
    me = bpy.data.meshes.new("melt")
    body = bpy.data.objects.new("melt", me)
    bpy.context.collection.objects.link(body)
    if not real:
        for o in thing:
            o.hide_render = True

    def update(scene, *_):
        f = scene.frame_current
        t = clock(f, start, end)
        melting = f > start and not (real and f >= end)
        for o in letters:
            o.hide_render = f > start
        for o in real:
            o.hide_render = f < end
        body.hide_render = not melting
        shader.inputs["Base Color"].default_value = (*(x + (y - x) * min(t, 1) for x, y in zip(first, last)), 1)
        if not melting:
            return
        share = None
        if morph:
            v, tri, quad, share, _ = shots[f]
            tri, quad = tri[:, ::-1], quad[:, ::-1]  # turned back below, so these faces point outward
        else:
            v, tri, quad = between(a_points, a_tris, goal, middle, low, size, t, f)
        if not morph:
            v[:, 2] = np.maximum(v[:, 2], .002)
        if len(v) == len(body.data.vertices):
            # With as many points as the frame before, Blender 5.3.1 draws some of that frame's faces on these points: a cracked frame.
            # One more point, used by no face, makes it start afresh.
            v = np.concatenate([v, v[:1]])
            share = None if share is None else np.append(share, share[0])
        m = bpy.data.meshes.new("melt")
        m.from_pydata(v.tolist(), [], tri[:, ::-1].tolist() + quad[:, ::-1].tolist())
        m.materials.append(mat)
        if share is not None:  # how far each point has changed material, for a shader to use
            m.attributes.new("aura_share", "FLOAT", "POINT").data.foreach_set("value", share.astype(np.float32))
        m.shade_smooth()
        was, body.data = body.data, m
        bpy.data.meshes.remove(was)
    bpy.app.handlers.frame_change_post.append(update)
    cam = rooms.lens()
    cam.location, cam.rotation_euler = (0, -4.6, 1.0), (math.radians(87), 0, 0)
    if new:
        bpy.context.view_layer.update()
        state = describe(c, n, start, cam, (morph.a, morph.b), (first, last), a.scale, made)
        Path(a.out).mkdir(parents=True, exist_ok=True)
        for name, data in (("scene-state.json", state), ("melt-report.json", {"faults": found, "accepted": accept, "grid": morph.grid, "rows": rows})):
            path, text = Path(a.out) / name, json.dumps(data, indent=1) + "\n"
            if path.exists() and path.read_text() != text:
                raise SystemExit(f"{path} describes other frames. Use a new folder")
            path.write_text(text)
    shot = rooms.render
    s.render.use_motion_blur = False
    shot(a, n)


if __name__ == "__main__":
    main()
