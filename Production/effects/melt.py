"""A solid word melts and settles into an object, as one piece of material with weight.

  Blender -b --factory-startup --disable-autoexec --python-exit-code 1 --python Production/effects/melt.py -- \
      melt.json --out <folder> [--frames 1-60 | 1,20,40] [--scale 25] [--samples 16] [--save]

melt.json: {"word": "GOLD", "font": "fonts:anton", "object": "sphere" | "ring" | "<library model id>", "height": 0.8, "frames": 60, "melt": [18, 42],
            "colour": [.8,.45,.08], "to_colour": [.8,.45,.08], "rough": .2, "metal": 1, "turn_object": 0,
            "light": "polyhaven:studio_small_05", "floor": "ambientcg:Asphalt025C", "wet": .5}
Before melt[0] the true letters stand. Between, they soften, run together and pull toward the object. At melt[1] it lands with a small
overshoot. A library model then takes over with its own surface: put a light hit or a letter pass on that frame.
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
import rooms  # noqa: E402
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


def solid(objects):
    """Close a model's holes so it has an inside."""
    p, t = triangles(objects)
    me = bpy.data.meshes.new("solid")
    me.from_pydata(p.tolist(), [], t.tolist())
    o = bpy.data.objects.new("solid", me)
    bpy.context.collection.objects.link(o)
    m = o.modifiers.new("close", "REMESH")
    m.mode, m.voxel_size = "VOXEL", CELL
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


def when(f, a, b):
    """0 to 1: holds back, runs, then lands a little too far and comes back."""
    if f <= a:
        return 0.0
    if f >= b:
        return 1 + .07 * math.exp(-(f - b) / 3.5) * math.sin((f - b) * .9)
    x = (f - a) / (b - a)
    return x * x * (3 - 2 * x)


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
    for o in list(bpy.data.objects):
        bpy.data.objects.remove(o)
    world.light(c["light"], c.get("turn", 0), c.get("strength", 1))
    bpy.ops.mesh.primitive_plane_add(size=40)
    bpy.context.object.data.materials.append(world.material(c["floor"], c.get("tile", 20), c.get("wet", 0)))
    first, last = c.get("colour", (.8, .45, .08)), c.get("to_colour", c.get("colour", (.8, .45, .08)))
    mat = rooms.tint(first, c.get("rough", .2), c.get("metal", 1))
    shader = mat.node_tree.nodes["Principled BSDF"]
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
    b_points, b_tris = solid(thing)
    a_points, a_tris = triangles(letters)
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
        t = when(f, start, end)
        melting = f > start and not (real and f >= end)
        for o in letters:
            o.hide_render = f > start
        for o in real:
            o.hide_render = f < end
        body.hide_render = not melting
        shader.inputs["Base Color"].default_value = (*(x + (y - x) * min(t, 1) for x, y in zip(first, last)), 1)
        if not melting:
            return
        q, k = a_points.copy(), min(t, 1)
        q[:, 0] += (middle[0] - q[:, 0]) * .55 * k
        q[:, 2] *= 1 - .3 * k  # it sags before it gathers
        q[:, 0] += .035 * k * np.sin(q[:, 2] * 9 + f * .35)
        mix = field(q, a_tris, low, size) * (1 - t) + goal * t - .03 * math.sin(math.pi * k)
        v, tri, quad = skin(mix, low)
        v[:, 2] = np.maximum(v[:, 2], .002)
        m = bpy.data.meshes.new("melt")
        m.from_pydata(v.tolist(), [], tri[:, ::-1].tolist() + quad[:, ::-1].tolist())
        m.materials.append(mat)
        m.shade_smooth()
        was, body.data = body.data, m
        bpy.data.meshes.remove(was)
    bpy.app.handlers.frame_change_post.append(update)
    cam = rooms.lens()
    cam.location, cam.rotation_euler = (0, -4.6, 1.0), (math.radians(87), 0, 0)
    shot = rooms.render
    s.render.use_motion_blur = False
    shot(a, n)


if __name__ == "__main__":
    main()
