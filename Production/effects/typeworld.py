"""One force breaks the world and the word together: solid letters stand in world A, the gesture shatters both
into blocks, real world B is behind, and the letter pieces lock into the next word.

  Blender -b --factory-startup --disable-autoexec --python-exit-code 1 --python Production/effects/typeworld.py -- \
      shot.json --out <folder> [--frames 944-1008] [--scale 50] [--save]

Writes back/%04d.png (everything behind the artist), front/%04d.png (pieces in front, with alpha) and
words.json (where each word is and how complete it is, for typecheck.py). Then run typeworld_comp.py.
Existing frames are kept, so a stopped render continues. See .claude/skills/type-morph for shot.json.
"""
import argparse
import json
import math
from pathlib import Path
import random
import sys

import bpy
import bmesh
from mathutils import Euler, Matrix, Quaternion, Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
import moves  # noqa: E402
import world  # noqa: E402

W, H, HALF = 1080, 1920, .4  # HALF: half the picture height at one metre (30 mm lens on a 24 mm sensor)


def ease(a, b, x):
    t = min(1, max(0, (x - a) / (b - a)))
    return t * t * (3 - 2 * t)


class View:
    """Turns picture positions into places in the set."""

    def __init__(self, c):
        self.h, self.horizon = c.get("height", 1.5), c.get("horizon", 500)
        self.pitch = -math.atan((960 - self.horizon) / 960 * HALF)
        self.rot = Matrix.Rotation(math.pi / 2 + self.pitch, 4, "X")
        self.at = Vector((0, 0, self.h))
        self.size = 1.0

    def moved(self, cfg, f):
        """The same lens after the camera move: turned around the artist's face, then closer along the line to it."""
        c, v = cfg.get("camera", {}), View.__new__(View)
        v.h, v.horizon, v.pitch, v.rot, v.at, v.size = self.h, self.horizon, self.pitch, self.rot, self.at, 1.0
        if not c.get("path"):
            return v
        p = moves.pose(c, f)
        px, py = c.get("pivot", (W / 2, 760))
        face = self.point(px, py, cfg["artist"])
        side = self.rot.to_3x3() @ Vector((1, 0, 0))
        turn = Matrix.Rotation(math.radians(p["arc"]), 4, "Z") @ Matrix.Rotation(-math.radians(p["rise"]), 4, side)
        ray = (turn @ (face - self.at).to_4d()).to_3d()
        v.rot = Matrix.Rotation(math.radians(p["roll"]), 4, ray.normalized()) @ turn @ self.rot
        v.size = p["close"]
        v.at = face - ray / v.size
        if v.at.z < .08:
            raise SystemExit(f"Frame {f}: the camera is under the floor. Use less negative rise")
        return v

    def ray(self, px, py):
        return (self.rot @ Vector(((px / W * 2 - 1) * HALF * W / H, (1 - py / H * 2) * HALF, -1)).to_4d()).to_3d()

    def point(self, px, py, depth):
        """A point `depth` metres along the lens axis."""
        return self.at + self.ray(px, py) * depth

    def standing(self, px, py, y):
        """A point on the upright plane `y` metres away."""
        r = self.ray(px, py)
        return self.at + r * ((y - self.at.y) / r.y)

    def ground(self, py):
        """How far away the floor is at this picture height. Words stand here."""
        r = self.ray(W / 2, py)  # from this lens, wherever it has moved
        if r.z > -.02:
            raise SystemExit("The word's bottom edge must be below the horizon to stand on the floor")
        return self.at.y - self.at.z / r.z * r.y

    def pixel(self, p):
        q = self.rot.inverted() @ (p - self.at).to_4d()
        d = max(-q.z, 1e-3)
        return (q.x / d / HALF * H / W + 1) * W / 2, (1 - q.y / d / HALF) * H / 2, -q.z


def collection(scene, name):
    c = bpy.data.collections.new(name)
    scene.collection.children.link(c)
    return c


def add(coll, name, mesh, mat=None):
    o = bpy.data.objects.new(name, mesh)
    coll.objects.link(o)
    if mat:
        mesh.materials.append(mat)
    return o


# --- lettering ----------------------------------------------------------------------------

def outline(word):
    """The word as a flat mesh in picture positions, filling its box."""
    c = bpy.data.curves.new("type", "FONT")
    c.body, c.resolution_u = word["text"], 6
    c.space_character = word.get("spacing", 1.0)
    c.dimensions, c.fill_mode = "2D", "FRONT"
    c.font = bpy.data.fonts.load(str(world.pick(world.files(word["font"]), "regular", "", ext=(".ttf",))))
    o = bpy.data.objects.new("type", c)
    bpy.context.scene.collection.objects.link(o)
    bpy.context.view_layer.update()
    me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    bpy.data.objects.remove(o)
    xs, ys = [v.co.x for v in me.vertices], [v.co.y for v in me.vertices]
    x0, y0, x1, y1 = word["box"]
    for v in me.vertices:
        v.co.x = x0 + (v.co.x - min(xs)) / (max(xs) - min(xs)) * (x1 - x0)
        v.co.y = y1 - (v.co.y - min(ys)) / (max(ys) - min(ys)) * (y1 - y0)
    bm = bmesh.new()
    bm.from_mesh(me)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=.01)
    bmesh.ops.dissolve_limit(bm, angle_limit=.002, verts=bm.verts, edges=bm.edges)
    bmesh.ops.triangulate(bm, faces=bm.faces)
    return bm


def solid(flat, place, name, mats, thick, bevel=0):
    """Give a flat picture-space shape real thickness. `place` maps picture position to the set."""
    bm = flat.copy()
    for v in bm.verts:
        v.co = place(v.co.x, v.co.y)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    if sum((f.normal.y * f.calc_area() for f in bm.faces)) > 0:
        bmesh.ops.reverse_faces(bm, faces=bm.faces)
    out = bmesh.ops.extrude_face_region(bm, geom=list(bm.faces), use_keep_orig=True)
    moved = [g for g in out["geom"] if isinstance(g, bmesh.types.BMVert)]
    for v in moved:
        v.co.y += thick
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    if bevel:
        edges = [e for e in bm.edges if len(e.link_faces) == 2 and e.calc_face_angle(0) > 1]
        bmesh.ops.bevel(bm, geom=edges, offset=bevel, segments=2, profile=.6, affect="EDGES", clamp_overlap=True)
    centre = sum((v.co for v in bm.verts), Vector()) / len(bm.verts)
    for v in bm.verts:
        v.co -= centre
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    for m in mats:
        me.materials.append(m)
    return me, centre


def pieces(flat, box, cell):
    """Cut the word on a grid. Each piece is an exact part of the letter, so the rebuilt word is sharp."""
    x0, y0, x1, y1 = box
    out = []
    for i in range(math.ceil((x1 - x0) / cell)):
        strip = flat.copy()
        for x, clear in ((x0 + i * cell, "in"), (x0 + (i + 1) * cell, "out")):
            bmesh.ops.bisect_plane(strip, geom=strip.verts[:] + strip.edges[:] + strip.faces[:], plane_co=(x, 0, 0),
                                   plane_no=(1, 0, 0), clear_inner=clear == "in", clear_outer=clear == "out")
        for j in range(math.ceil((y1 - y0) / cell)):
            bm = strip.copy()
            for y, clear in ((y0 + j * cell, "in"), (y0 + (j + 1) * cell, "out")):
                bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=(0, y, 0),
                                       plane_no=(0, 1, 0), clear_inner=clear == "in", clear_outer=clear == "out")
            area = sum(f.calc_area() for f in bm.faces)
            if area > 2:
                mid = sum((f.calc_center_median() * f.calc_area() for f in bm.faces), Vector()) / area
                out.append((bm, mid.x, mid.y, area))
            else:
                bm.free()
        strip.free()
    return out


def paint(name, w):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    n, l = m.node_tree.nodes, m.node_tree.links
    b = n["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*w.get("colour", (.85, .1, .025)), 1)
    b.inputs["Metallic"].default_value = w.get("metal", 0)
    b.inputs["Roughness"].default_value = w.get("rough", .35)
    b.inputs["Coat Weight"].default_value = w.get("coat", .5)
    b.inputs["Coat Roughness"].default_value = .12
    grit, ramp = n.new("ShaderNodeTexNoise"), n.new("ShaderNodeMapRange")  # wear, so it is not clean plastic
    grit.inputs["Scale"].default_value, grit.inputs["Detail"].default_value = 9, 8
    ramp.inputs["To Min"].default_value, ramp.inputs["To Max"].default_value = w.get("rough", .35) * .6, w.get("rough", .35) * 1.6
    l.new(grit.outputs["Fac"], ramp.inputs["Value"])
    l.new(ramp.outputs[0], b.inputs["Roughness"])
    return m


# --- places -------------------------------------------------------------------------------

def sky(scene, spec, lights):
    """`lights` = [(library id, turn, strength)]: first is seen by the lens when spec['show'] is on; all light the set."""
    w = bpy.data.worlds.new(scene.name)
    scene.world = w
    w.use_nodes = True
    n, l = w.node_tree.nodes, w.node_tree.links
    out = n["World Output"]
    base = n["Background"]
    base.inputs["Color"].default_value = (*spec.get("sky", (.004, .007, .018)), 1)
    base.inputs["Strength"].default_value = 1
    total, strengths = base.outputs[0], []
    for ref, turn, strength in lights:
        e, c, mp, bg, s = (n.new("ShaderNode" + x) for x in ("TexEnvironment", "TexCoord", "Mapping", "Background", "AddShader"))
        e.image = bpy.data.images.load(str(world.pick(world.files(ref), "", ext=(".exr", ".hdr"))), check_existing=True)
        mp.inputs["Rotation"].default_value[2] = math.radians(turn)
        l.new(c.outputs["Generated"], mp.inputs["Vector"])
        l.new(mp.outputs["Vector"], e.inputs["Vector"])
        l.new(e.outputs["Color"], bg.inputs["Color"])
        bg.inputs["Strength"].default_value = strength
        l.new(total, s.inputs[0])
        l.new(bg.outputs[0], s.inputs[1])
        total = s.outputs[0]
        strengths.append(bg.inputs["Strength"])
    if not spec.get("show"):  # the lens sees only the plain sky; the place still lights the letters
        lp, mix, plain = n.new("ShaderNodeLightPath"), n.new("ShaderNodeMixShader"), n.new("ShaderNodeBackground")
        plain.inputs["Color"].default_value = base.inputs["Color"].default_value
        l.new(lp.outputs["Is Camera Ray"], mix.inputs[0])
        l.new(total, mix.inputs[1])
        l.new(plain.outputs[0], mix.inputs[2])
        total = mix.outputs[0]
    l.new(total, out.inputs["Surface"])
    return strengths


def dress(scene, coll, spec, view):
    """Floor, painted lanes, lamps and props for one place."""
    if spec.get("floor"):
        me = bpy.data.meshes.new("floor")
        me.from_pydata([(-60, -5, 0), (60, -5, 0), (60, 115, 0), (-60, 115, 0)], [], [(0, 1, 2, 3)])
        uv = me.uv_layers.new()
        for i, q in enumerate(((0, 0), (1, 0), (1, 1), (0, 1))):
            uv.data[i].uv = q
        m = world.material(spec["floor"], spec.get("tile", 40), spec.get("wet", 0))
        if spec.get("tint"):
            n, l = m.node_tree.nodes, m.node_tree.links
            b = n["Principled BSDF"]
            src = b.inputs["Base Color"].links[0].from_socket
            bw, mul = n.new("ShaderNodeRGBToBW"), n.new("ShaderNodeVectorMath")
            mul.operation = "MULTIPLY"
            mul.inputs[1].default_value = spec["tint"]
            l.new(src, bw.inputs[0])
            l.new(bw.outputs[0], mul.inputs[0])
            l.new(mul.outputs[0], b.inputs["Base Color"])
        add(coll, "floor", me, m)
    if spec.get("lanes"):
        white = paint("lane paint", {"colour": (.8, .82, .78), "rough": .6, "coat": 0})
        k = spec["lanes"]
        for i in range(-k["count"], k["count"] + 1):
            x = i * k.get("width", 1.22) + k.get("shift", 0)
            me = bpy.data.meshes.new("lane")
            lean = k.get("lean", 0)
            me.from_pydata([(x - .035, 0, .004), (x + .035, 0, .004), (x + lean + .035, 110, .004), (x + lean - .035, 110, .004)], [], [(0, 1, 2, 3)])
            add(coll, "lane", me, white)
    made = []
    for s in spec.get("lamps", []):
        d = bpy.data.lights.new("lamp", "SPOT")
        d.energy, d.color = s["watts"], s.get("colour", (1, 1, 1))
        d.spot_size, d.spot_blend, d.shadow_soft_size = math.radians(s.get("angle", 50)), .6, s.get("size", .3)
        o = bpy.data.objects.new("lamp", d)
        o.location = s["at"]
        o.rotation_euler = (Vector(s["to"]) - Vector(s["at"])).to_track_quat("-Z", "Y").to_euler()
        coll.objects.link(o)
        made.append(o)
        if s.get("seen"):
            bm = bmesh.new()
            bmesh.ops.create_circle(bm, cap_ends=True, segments=24, radius=s["seen"])
            me = bpy.data.meshes.new("bulb")
            bm.to_mesh(me)
            bm.free()
            g = bpy.data.materials.new("bulb")
            g.use_nodes = True
            b = g.node_tree.nodes["Principled BSDF"]
            b.inputs["Emission Color"].default_value = (*d.color, 1)
            b.inputs["Emission Strength"].default_value = s.get("glare", 60)
            p = add(coll, "bulb", me, g)
            p.location = o.location
            p.rotation_euler = (view.at - o.location).to_track_quat("Z", "Y").to_euler()
            p.visible_shadow = False
    for p in spec.get("props", []):
        keep = bpy.context.window.scene
        bpy.context.window.scene = scene
        before = set(scene.collection.objects)
        world.prop(p["ref"], p["at"], p.get("height", 0), p.get("turn", 0))
        for o in [o for o in scene.collection.objects if o not in before]:
            coll.objects.link(o)
            scene.collection.objects.unlink(o)
        bpy.context.window.scene = keep
    if spec.get("haze"):
        bpy.ops.mesh.primitive_cube_add(size=1)
        box = bpy.context.object
        for c in list(box.users_collection):
            c.objects.unlink(box)
        coll.objects.link(box)
        box.name, box.scale, box.location = "haze", (60, 60, 16), (0, 31, 7.9)
        m = bpy.data.materials.new("haze")
        m.use_nodes = True
        n, l = m.node_tree.nodes, m.node_tree.links
        n.remove(n["Principled BSDF"])
        v = n.new("ShaderNodeVolumeScatter")
        v.inputs["Density"].default_value = spec["haze"]
        v.inputs["Anisotropy"].default_value = .5
        l.new(v.outputs[0], n["Material Output"].inputs["Volume"])
        box.data.materials.append(m)
    return made


def camera(scene, view, push, cues, cfg):
    d = bpy.data.cameras.new("camera")
    d.sensor_fit, d.lens, d.clip_end = "VERTICAL", 30, 400
    o = bpy.data.objects.new("camera", d)
    scene.collection.objects.link(o)
    o.matrix_world = Matrix.Translation(view.at) @ view.rot
    scene.camera = o
    last = None
    for f in range(cues["start"], cues["end"] + 1):
        t = max(0, f - cues["hit"])
        k = push * (1 - math.exp(-t / 14))
        kick = .012 * math.exp(-t / 3) * math.sin(t * 2.4) if t else 0
        v = view.moved(cfg, f)
        o.location = v.at + (Vector() if cfg.get("camera", {}).get("path") else v.ray(W / 2, view.horizon) * k) + Vector((kick, 0, kick * .7))
        o.rotation_mode = "QUATERNION"
        o.rotation_quaternion = v.rot.to_quaternion()
        if last:
            o.rotation_quaternion.make_compatible(last)
        last = o.rotation_quaternion.copy()
        o.keyframe_insert("location", frame=f)
        o.keyframe_insert("rotation_quaternion", frame=f)
    return o


# --- motion -------------------------------------------------------------------------------

def animate(o, rows, first):
    """rows: one (location, quaternion, scale) per frame, straight lines between."""
    o.rotation_mode = "QUATERNION"
    o.animation_data_create()
    act = o.animation_data.action = bpy.data.actions.new(o.name)
    last = None
    for r in rows:
        if last:
            r[1].make_compatible(last)
        last = r[1]
    for path, n, get in (("location", 3, lambda r, i: r[0][i]), ("rotation_quaternion", 4, lambda r, i: r[1][i]),
                         ("scale", 3, lambda r, i: r[2])):
        for i in range(n):
            c = act.fcurve_ensure_for_datablock(o, path, index=i)
            c.keyframe_points.add(len(rows))
            c.keyframe_points.foreach_set("co", [v for k, r in enumerate(rows) for v in (first + k, get(r, i))])
            c.keyframe_points.foreach_set("interpolation", [1] * len(rows))
            c.update()


def spin(rng, axis, turns):
    return lambda t: Quaternion((axis + Vector([rng.uniform(-.5, .5)] * 3)).normalized(), turns * t * math.tau)


def blocks(rng, big=120, split=(.68, .42)):
    """Picture cut into blocks of mixed sizes, like a broken video signal."""
    todo, out = [(x, y, big, 0) for y in range(0, H, big) for x in range(0, W, big)], []
    while todo:
        x, y, s, d = todo.pop()
        if d < len(split) and rng.random() < split[d]:
            todo += [(x + a * s / 2, y + b * s / 2, s / 2, d + 1) for a in (0, 1) for b in (0, 1)]
        else:
            out.append((x, y, s))
    return out


def shell(coll, home, cfg, cues, picture, rng):
    """World A as a wall of blocks carrying its own picture, thrown outward from the hand."""
    view = home.moved(cfg, cues["hit"])  # the wall is hung exactly where the lens is when it breaks
    depth, near = cfg["wall"], cfg["artist"]
    lenses = [home.moved(cfg, f) for f in range(cues["hit"] - 1, cues["end"] + 1)]
    px0, py0 = cfg.get("camera", {}).get("pivot", (0, 0))
    unit = depth / 5  # speeds are written for a wall five metres away
    m = bpy.data.materials.new("world A")
    m.use_nodes = True
    n, l = m.node_tree.nodes, m.node_tree.links
    t, e = n.new("ShaderNodeTexImage"), n.new("ShaderNodeEmission")
    t.image = bpy.data.images.load(str(picture))
    l.new(t.outputs["Color"], e.inputs["Color"])
    l.new(e.outputs[0], n["Material Output"].inputs["Surface"])
    side = paint("world A edge", {"colour": cfg.get("edge", (.03, .02, .05)), "rough": .25, "coat": 1})
    fx, fy = cfg["force"]["from"]
    vx, vy = cfg["force"].get("push", (1, 0))
    size = math.hypot(vx, vy) or 1
    right, up = view.rot.to_3x3() @ Vector((1, 0, 0)), view.rot.to_3x3() @ Vector((0, 1, 0))
    ahead = view.rot.to_3x3() @ Vector((0, 0, -1))
    far = max(math.hypot(x - fx, y - fy) for x in (0, W) for y in (0, H))
    gone = []
    for x, y, s in blocks(rng):
        c = view.point(x + s / 2, y + s / 2, depth)
        k = s / H * 2 * HALF * depth / 2
        thick = k * rng.uniform(.5, 1.4)
        vs = [c + right * (i * k) + up * (j * k) + ahead * (d * thick) - c for d in (0, 1) for j in (-1, 1) for i in (-1, 1)]
        me = bpy.data.meshes.new("block")
        me.from_pydata(vs, [], [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)])
        uv = me.uv_layers.new()
        for q, (u, v) in zip(range(4), ((0, 1), (1, 1), (1, 0), (0, 0))):
            uv.data[q].uv = ((x + u * s) / W, 1 - (y + v * s) / H)
        o = add(coll, "block", me)
        me.materials.append(m)
        me.materials.append(side)
        me.polygons.foreach_set("material_index", [0, 1, 1, 1, 1, 1])
        dx, dy = x + s / 2 - fx, y + s / 2 - fy
        dist = math.hypot(dx, dy)
        start = cues["hit"] + (dist / far) * cfg["force"].get("spread", 9) + rng.uniform(-.8, 1.2)
        out = (right * dx - up * dy) / max(dist, 1)
        shove = (right * vx - up * vy) / size
        speed = cfg["force"].get("speed", 6) * rng.uniform(.6, 1.3) * unit
        toward = rng.random() < cfg["force"].get("toward", .14)  # some fly past the artist to the lens
        v0 = (out * (.18 if toward else .8) + shove * .45) * speed
        v0 += ahead * unit * (-rng.uniform(13, 26) if toward else rng.choice((-1, 1, 1)) * rng.uniform(.3, 2.6))
        axis = out.cross(ahead)
        turn = spin(rng, axis, rng.uniform(.6, 2.2) * rng.choice((-1, 1)))

        def path(v):
            rows = []
            for f in range(cues["hit"] - 1, cues["end"] + 1):
                t = max(0, f - start) / 30
                p = c + v * (1 - math.exp(-1.1 * t)) / 1.1 + Vector((0, 0, -4.9 * t * t)) * 1.5 * unit
                rows.append((p, turn(t * 1.6), 1.0))
            return rows
        rows = path(v0)
        for (p, _, _), eye in zip(rows, lenses):  # a piece that would cross the face in front of the artist goes away from the lens instead
            px, py, z = eye.pixel(p)
            a0, a1 = (px0 + (q - px0) * eye.size for q in cfg.get("face", (0, 0, 0, 0))[::2])
            b0, b1 = (py0 + (q - py0) * eye.size for q in cfg.get("face", (0, 0, 0, 0))[1::2])
            r = k / max(z, .05) / HALF * 960 * 1.7
            seen = z > .02 and -r < px < W + r and -r < py < H + r
            if z < near / eye.size * 1.05 and seen and r < 420 and a0 - r < px < a1 + r and b0 - r < py < b1 + r:
                v = v0 + ahead * (abs(v0.dot(ahead)) + 1.5 * unit)
                rows = path(v)
                break
        past = False
        for i, (p, q, _) in enumerate(rows):  # gone once it is at the lens, so it never fills the frame
            z = lenses[i].pixel(p)[2]
            past = past or z < .02 or k / z / HALF * 960 > 260
            if past:
                rows[i] = (p, q, 0.0)
        animate(o, rows, cues["hit"] - 1)
        gone.append(start)
    return gone


def travel(coll, view, cfg, cues, first, second, mat, rng):
    """Letter pieces of word one ride the same break and lock into word two."""
    near, unit = cfg["wall"] * .95, cfg["wall"] / 5
    cell = cfg.get("cell", 42)
    flat1, flat2 = outline(first), outline(second)
    one, two = pieces(flat1, first["box"], cell), pieces(flat2, second["box"], cell)
    fx, fy = cfg["force"]["from"]
    reach = max(math.hypot(x - fx, y - fy) for x in (0, W) for y in (0, 900))
    shrink = near / first["distance"]
    eye = view.moved(cfg, cues["hit"]).at
    shift = eye * (1 - shrink)
    last = view.moved(cfg, second["seen_at"]) if "seen_at" in second else view

    def place1(px, py):  # the same picture, moved in front of the wall of blocks
        return view.standing(px, py, first["distance"]) * shrink + shift

    def place2(px, py):
        return last.standing(px, py, second["distance"])
    one.sort(key=lambda p: p[1] + rng.uniform(-60, 60))
    two.sort(key=lambda p: p[1] + rng.uniform(-60, 60))
    n = max(len(one), len(two))
    lock = []
    for i in range(n):
        a, b = one[i * len(one) // n], two[i * len(two) // n]
        first_use = i == 0 or one[(i - 1) * len(one) // n] is not a
        last_use = i == 0 or two[(i - 1) * len(two) // n] is not b
        go = cues["hit"] + math.hypot(a[1] - fx, a[2] - fy) / reach * 3 + rng.uniform(-.3, .8)
        x0, x1 = second["box"][0], second["box"][2]
        land = cues["lock"][0] + (b[1] - x0) / (x1 - x0) * (cues["lock"][1] - cues["lock"][0]) + rng.uniform(-1, 1)
        land = max(land, go + 5)
        m1, c1 = solid(a[0], place1, "from", [mat], first["thick"] * shrink)
        m2, c2 = solid(b[0], place2, "to", [mat], second["thick"])
        p0, p3 = c1, c2
        away = Vector((a[1] - fx, 0, -(a[2] - fy))).normalized()
        p1 = p0 + away * rng.uniform(.5, 1.4) * unit + Vector((0, rng.uniform(.2, 1.5), rng.uniform(0, .8))) * unit
        p2 = p3 + Vector((rng.uniform(-1.5, 1.5), rng.uniform(-3.5, -1), rng.uniform(-.5, 2.2)))
        turns = spin(rng, away.cross(Vector((0, 1, 0))), rng.choice((-1, 1)) * rng.randint(1, 2))
        for me, mine, used in ((m1, 1, first_use), (m2, 2, last_use or True)):
            if not used and mine == 1:
                continue
            o = add(coll, "letter", me)
            rows = []
            for f in range(cues["hit"] - 1, cues["end"] + 1):
                u = min(1, max(0, (f - go) / (land - go)))
                w = u * u * (3 - 2 * u) * .45 + u * .55
                p = p0 * (1 - w) ** 3 + p1 * 3 * w * (1 - w) ** 2 + p2 * 3 * w * w * (1 - w) + p3 * w ** 3
                q = turns(w)
                if mine == 1:
                    s = (1 + w) if w < .5 else 0
                else:
                    s = .3 + .7 * (w - .5) * 2 if w >= .5 else 0
                    if u >= 1:  # a small knock as it locks
                        j = f - land
                        p = p + Vector((0, .10 * math.exp(-j / 1.6) * math.cos(j * 1.9), 0))
                rows.append((p, q, s))
            animate(o, rows, cues["hit"] - 1)
        if not any(b is x for x, _ in lock):
            lock.append((b, land))
        else:  # only one piece may fill each slot
            bpy.data.objects.remove(o)
    return [(b[3], land) for b, land in lock]


# --- the shot -----------------------------------------------------------------------------

def setup(s, scale, samples):
    r = s.render
    r.engine = "BLENDER_EEVEE"
    s.eevee.taa_render_samples = samples
    s.eevee.use_raytracing = True
    r.use_motion_blur, r.motion_blur_shutter = True, .5
    r.resolution_x, r.resolution_y, r.resolution_percentage, r.fps = W, H, scale, 30
    s.view_settings.view_transform = "AgX"
    s.view_settings.look = "AgX - Medium High Contrast"


def render(s, path, f, alpha=False, exr=False):
    if path.exists():
        return
    s.frame_set(f)
    i = s.render.image_settings
    i.file_format = "OPEN_EXR" if exr else "PNG"
    i.color_mode, i.color_depth = "RGBA" if alpha else "RGB", "16"
    s.render.film_transparent = alpha
    s.render.filepath = str(path)
    bpy.ops.render.render(write_still=True, scene=s.name)


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("shot")
    p.add_argument("--out", required=True)
    p.add_argument("--frames", help="first-last, or a comma list; default is the whole shot")
    p.add_argument("--scale", type=int, default=100)
    p.add_argument("--samples", type=int, default=32)
    p.add_argument("--save", action="store_true", help="keep the .blend for hand finishing")
    a = p.parse_args(sys.argv[sys.argv.index("--") + 1:])
    cfg = json.loads(Path(a.shot).read_text())
    cues, out = cfg["cues"], Path(a.out).resolve()
    for d in ("back", "front"):
        (out / d).mkdir(parents=True, exist_ok=True)
    frames = range(cues["start"], cues["end"] + 1)
    if a.frames:
        frames = [int(x) for x in a.frames.split(",")] if "," in a.frames or "-" not in a.frames else \
            range(int(a.frames.split("-")[0]), int(a.frames.split("-")[1]) + 1)
    rng = random.Random(cfg.get("seed", 7))
    for o in list(bpy.data.objects):
        bpy.data.objects.remove(o)
    view = View(cfg.get("camera", {}))
    at_hit = view.moved(cfg, cues["hit"])
    room = at_hit.at.z / -(at_hit.ray(W / 2, H).z)  # the floor must not cut through the wall of blocks
    if cfg["wall"] > room * .98:
        raise SystemExit(f"Set wall below {room * .98:.2f}: farther away, the floor hides its bottom edge")
    A, B = bpy.context.scene, bpy.data.scenes.new("B")
    A.name = "A"
    one, two = cfg["words"]
    for w in (one, two):
        w.setdefault("distance", (view.moved(cfg, w["seen_at"]) if "seen_at" in w else view).ground(w["box"][3]))
        if w["distance"] > 30:
            raise SystemExit(f"{w['text']} would stand {w['distance']:.0f} m away. Lower the bottom of its box, or use less negative rise")
    mat = paint("letters", one)

    # World A: the first word rises out of the ground and the key light finds it on the sung word.
    setup(A, a.scale, a.samples)
    place = collection(A, "place")
    dress(A, place, cfg["a"], view)
    sky(A, cfg["a"], [(cfg["a"]["light"], cfg["a"].get("turn", 0), cfg["a"].get("strength", 1))])
    camera(A, view, 0, cues, cfg)
    flat = outline(one)
    me, c = solid(flat, lambda x, y: view.standing(x, y, one["distance"]), "word", [mat], one["thick"], .012)
    word = add(place, "word", me)
    tall = word.dimensions.z
    r0, r1 = cues["rise"]
    for f in range(cues["start"], cues["hit"] + 1):
        u = ease(r0, r1, f)
        over = math.sin(max(0, f - r1) * 1.5) * math.exp(-max(0, f - r1) / 2.2) * .05 if f > r1 else 0
        word.location = c + Vector((0, 0, -(1 - u) * (tall + .3) + over))
        word.keyframe_insert("location", frame=f)
    for o in place.objects:
        if o.type == "LIGHT":
            full = o.data.energy
            for f in range(cues["start"], cues["hit"] + 1):
                o.data.energy = full * (.12 + .88 * ease(cues["lit"] - 2, cues["lit"], f))
                o.data.keyframe_insert("energy", frame=f)
    bpy.context.view_layer.update()
    for f in frames:
        if f < cues["hit"]:
            render(A, out / "back" / f"{f:04d}.png", f)
    after = [f for f in frames if f >= cues["hit"]]
    total = None
    if after or a.save:
        # World A without the letters but with their shadow and reflection, as light values.
        picture = out / f"world-a-{a.scale}.exr"
        word.visible_camera = False
        render(A, picture, cues["hit"], exr=True)
        word.visible_camera = True
        # World B: a real place behind the blocks.
        setup(B, a.scale, a.samples)
        bpy.context.window.scene = B
        place = collection(B, "place")
        dress(B, place, cfg["b"], view)
        moving = collection(B, "break")
        gone = shell(moving, view, cfg, cues, picture, rng)
        k = (cfg["wall"] * .95) / one["distance"]  # world A's lamps keep lighting the letters until the light changes
        old = [{**x, "at": list(at_hit.at + (Vector(x["at"]) - at_hit.at) * k), "to": list(at_hit.at + (Vector(x["to"]) - at_hit.at) * k),
                "watts": x["watts"] * k * k, "size": x.get("size", .3) * k, "seen": 0} for x in cfg["a"].get("lamps", [])]
        old = dress(B, moving, {"lamps": old}, view)
        total = travel(moving, view, cfg, cues, one, two, mat, rng)
        fill = [(cfg["a"]["light"], cfg["a"].get("turn", 0), cfg["a"].get("strength", 1))]
        if cfg["b"].get("light"):
            fill.append((cfg["b"]["light"], cfg["b"].get("turn", 0), cfg["b"].get("strength", 1)))
        power = sky(B, cfg["b"], fill)
        full = [x.default_value for x in power]
        for f in range(cues["hit"] - 1, cues["end"] + 1):  # light changes as fast as the blocks leave
            k = ease(0, 1, sum(g + 3 < f for g in gone) / len(gone))
            for i, x in enumerate(power):
                x.default_value = full[i] * (k if i else 1 - k)
                x.keyframe_insert("default_value", frame=f)
            for o, x in zip(old, cfg["a"].get("lamps", [])):
                o.data.energy = x["watts"] * ((cfg["wall"] * .95) / one["distance"]) ** 2 * (1 - k)
                o.data.keyframe_insert("energy", frame=f)
        haze = bpy.data.objects.get("haze")
        cam = camera(B, view, cfg.get("camera", {}).get("push", .35), cues, cfg)
        for f in after:
            there = cfg["artist"] / view.moved(cfg, f).size
            cam.data.clip_start, cam.data.clip_end = there, 400
            render(B, out / "back" / f"{f:04d}.png", f)
            cam.data.clip_start, cam.data.clip_end = .05, there
            if haze:
                haze.hide_render = True
            render(B, out / "front" / f"{f:04d}.png", f, alpha=True)
            if haze:
                haze.hide_render = False
    rows, quads, push = {}, {}, cfg.get("camera", {}).get("push", .35)
    for f in range(cues["start"], cues["end"] + 1):
        up = ease(r0, r1, f) if f < cues["hit"] else 0
        whole = sum(s for s, l in total if l <= f) / sum(s for s, _ in total) if total else None
        rows[f] = {one["text"]: round(up, 3), two["text"]: None if whole is None else round(whole, 3),
                   "push": 0 if cfg.get("camera", {}).get("path") else round(push * (1 - math.exp(-max(0, f - cues["hit"]) / 14)), 4)}
        eye = view.moved(cfg, f)
        for w in cfg["words"]:  # the word's four corners as the lens sees them
            lens, (x0, y0, x1, y1) = view.moved(cfg, w["seen_at"]) if "seen_at" in w else view, w["box"]
            quads.setdefault(w["text"], {})[f] = [[round(v, 1) for v in eye.pixel(lens.standing(x, y, w["distance"]))[:2]]
                                                  for x, y in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))]
    if total:
        (out / "words.json").write_text(json.dumps({"boxes": {w["text"]: w["box"] for w in cfg["words"]},
                                                    "distance": {w["text"]: round(w["distance"], 3) for w in cfg["words"]}, "complete": rows, "quads": quads}))
    if a.save:
        bpy.ops.wm.save_as_mainfile(filepath=str(out / f"{Path(a.shot).stem}.blend"))


if __name__ == "__main__":
    main()
