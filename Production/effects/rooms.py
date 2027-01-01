"""Two camera moves that need a real 3D set: a train of rooms, and an arc from overhead to street level.

  Blender -b --factory-startup --disable-autoexec --python-exit-code 1 --python Production/effects/rooms.py -- \
      set.json --out <folder> [--frames 1-72 | 1,36,72] [--scale 50] [--samples 32] [--save]

train: {"kind": "train", "frames": 72, "font": "fonts:anton", "rooms": [
         {"wall": "ambientcg:Bricks075A", "floor": "ambientcg:Asphalt025C", "light": [1,.6,.3], "word": "HOME", "plate": "room.png"}, ...]}
  The lens slides past real wall edges. Every room has its own light, surfaces and word. plate (optional) fills the back wall.

orbit: {"kind": "orbit", "frames": 72, "font": "fonts:anton", "word": "RISE", "colour": [.8,.05,.01],
         "a": {"floor": "...", "light": "polyhaven:...", "turn": 0, "strength": 1}, "b": {... "wet": .8}}
  The word lies on the ground of A. The lens swings from straight above down to the street while the word stands up with it.
  A becomes B while only the ground is in view, in a ring that grows from the word.

Frames that exist are kept. The artist goes on top afterwards, lit by these frames (looks.relight, looks.comp).
"""
import argparse
import json
import math
from pathlib import Path
import sys

import bpy
from mathutils import Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
import world  # noqa: E402

ease = lambda t: t * t * t * (t * (6 * t - 15) + 10)


def tint(colour, rough=.35, metal=0.0):
    m = bpy.data.materials.new("letters")
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*colour, 1)
    b.inputs["Roughness"].default_value, b.inputs["Metallic"].default_value = rough, metal
    return m


def letters(text, font, width, colour, depth=.1):
    c = bpy.data.curves.new("word", "FONT")
    c.body, c.align_x, c.extrude, c.bevel_depth = text, "CENTER", depth / 2, .006
    c.font = bpy.data.fonts.load(str(world.pick(world.files(font), "regular", "", ext=(".ttf", ".otf"))))
    o = bpy.data.objects.new("word", c)
    bpy.context.collection.objects.link(o)
    bpy.context.view_layer.update()
    o.scale = (width / max(o.dimensions.x, .01),) * 3
    c.materials.append(tint(colour))
    return o


def slab(name, lo, hi, mat):
    """A solid block with texture in metres."""
    bpy.ops.mesh.primitive_cube_add(size=1, location=(Vector(lo) + Vector(hi)) / 2)
    o = bpy.context.object
    o.name, o.scale = name, Vector(hi) - Vector(lo)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.uv.cube_project(cube_size=1)
    bpy.ops.object.mode_set(mode="OBJECT")
    o.data.materials.append(mat)
    return o


def lens():
    d = bpy.data.cameras.new("lens")
    d.sensor_fit, d.sensor_height, d.lens = "VERTICAL", 24, 30
    o = bpy.data.objects.new("lens", d)
    bpy.context.collection.objects.link(o)
    bpy.context.scene.camera = o
    return o


def train(cfg):
    rooms, wide, deep, high, thick = cfg["rooms"], 2.6, 3.0, 4.2, .28
    if len(rooms) < 2:
        raise SystemExit("A train needs two rooms or more")
    w = bpy.data.worlds.new("dark")
    bpy.context.scene.world = w
    w.use_nodes = True
    w.node_tree.nodes["Background"].inputs["Strength"].default_value = .01
    step, edge = wide + thick, tint((.02, .02, .022), .8)
    for i, r in enumerate(rooms):
        x = i * step
        wall, floor = world.material(r["wall"], r.get("tile", .6)), world.material(r["floor"], r.get("tile", .6), r.get("wet", 0))
        slab("floor", (x - wide / 2, 0, -.1), (x + wide / 2, deep, 0), floor)
        back = slab("back", (x - wide / 2, deep, 0), (x + wide / 2, deep + .1, high), wall)
        slab("ceiling", (x - wide / 2, 0, high), (x + wide / 2, deep, high + .1), wall)
        for side in (-1, 1):
            a = x + side * wide / 2
            slab("side", (min(a, a + side * .02), 0, 0), (max(a, a + side * .02), deep, high), wall)
        slab("edge", (x + wide / 2 + .02, -.25, -1), (x + wide / 2 + thick - .02, deep, high + 1), edge)
        slab("edge", (x - wide / 2 - thick + .02, -.25, -1), (x - wide / 2 - .02, deep, high + 1), edge)
        for lo, hi in ((-2, -.1), (high + .1, high + 2)):
            slab("lip", (x - step / 2, -.25, lo), (x + step / 2, deep, hi), edge)
        if r.get("plate"):
            m = bpy.data.materials.new("plate")
            m.use_nodes = True
            n, l = m.node_tree.nodes, m.node_tree.links
            t, e = n.new("ShaderNodeTexImage"), n.new("ShaderNodeEmission")
            t.image = bpy.data.images.load(str(Path(r["plate"]).resolve()))
            l.new(t.outputs[0], e.inputs[0])
            l.new(e.outputs[0], n["Material Output"].inputs["Surface"])
            bpy.ops.mesh.primitive_plane_add(size=1, location=(x, deep - .02, high / 2), rotation=(math.pi / 2, 0, 0))
            p = bpy.context.object
            p.scale = (wide * .98, high * .98, 1)
            p.data.materials.append(m)
        if r.get("word"):
            o = letters(r["word"], cfg["font"], wide * .84, r.get("colour", (.8, .05, .01)))
            o.rotation_euler.x = math.pi / 2
            o.location = (x, deep - .75, r.get("height", .02))
        a = bpy.data.lights.new("lamp", "AREA")
        a.energy, a.color, a.size = r.get("watts", 160), r.get("light", (1, .9, .8)), 1.2
        q = bpy.data.objects.new("lamp", a)
        q.location = (x + .5, .7, high - .15)
        q.rotation_euler = (math.radians(20), 0, 0)
        bpy.context.collection.objects.link(q)
    cam = lens()
    cam.rotation_euler = (math.radians(90), 0, 0)
    n = cfg["frames"]
    for f in range(1, n + 1):
        t = (f - 1) / max(n - 1, 1) * (len(rooms) - 1)
        i = min(int(t), len(rooms) - 2)
        u = t - i
        cam.location = ((i + .35 * u + .65 * ease(u)) * step, -2.5, 1.75)  # never quite stops between rooms
        cam.keyframe_insert("location", frame=f)


def orbit(cfg):
    a, b, n = cfg["a"], cfg["b"], cfg["frames"]
    s = bpy.context.scene
    w = bpy.data.worlds.new("sky")
    s.world = w
    w.use_nodes = True
    wn, wl = w.node_tree.nodes, w.node_tree.links
    wn.clear()
    out, mix = wn.new("ShaderNodeOutputWorld"), wn.new("ShaderNodeMixShader")
    for i, c in enumerate((a, b), 1):
        e, g, co, mp = (wn.new(k) for k in ("ShaderNodeTexEnvironment", "ShaderNodeBackground", "ShaderNodeTexCoord", "ShaderNodeMapping"))
        e.image = bpy.data.images.load(str(world.pick(world.files(c["light"]), "", ext=(".exr", ".hdr"))))
        mp.inputs["Rotation"].default_value[2] = math.radians(c.get("turn", 0))
        g.inputs["Strength"].default_value = c.get("strength", 1)
        wl.new(co.outputs["Generated"], mp.inputs["Vector"])
        wl.new(mp.outputs[0], e.inputs["Vector"])
        wl.new(e.outputs[0], g.inputs["Color"])
        wl.new(g.outputs[0], mix.inputs[i])
    wl.new(mix.outputs[0], out.inputs["Surface"])
    # one floor with both grounds; the ring decides which is seen
    m = world.material(a["floor"], a.get("tile", 30), a.get("wet", 0))
    other = world.material(b["floor"], b.get("tile", 30), b.get("wet", 0))
    bpy.ops.mesh.primitive_plane_add(size=80)
    ground = bpy.context.object
    ground.data.materials.append(m)
    bpy.ops.mesh.primitive_plane_add(size=80, location=(0, 0, .004))
    over = bpy.context.object
    over.data.materials.append(other)
    nn, nl = other.node_tree.nodes, other.node_tree.links
    geo, ln, less, mx, clear = (nn.new(k) for k in ("ShaderNodeNewGeometry", "ShaderNodeVectorMath", "ShaderNodeMath", "ShaderNodeMixShader", "ShaderNodeBsdfTransparent"))
    ln.operation, less.operation = "LENGTH", "LESS_THAN"
    nl.new(geo.outputs["Position"], ln.inputs[0])
    nl.new(ln.outputs["Value"], less.inputs[0])
    nl.new(less.outputs[0], mx.inputs[0])
    nl.new(clear.outputs[0], mx.inputs[1])
    nl.new(nn["Principled BSDF"].outputs[0], mx.inputs[2])
    nl.new(mx.outputs[0], nn["Material Output"].inputs["Surface"])
    word = letters(cfg["word"], cfg["font"], cfg.get("width", 2.1), cfg.get("colour", (.8, .05, .01)), .22)
    bpy.context.view_layer.update()
    tall = word.dimensions.y
    cam = lens()
    cam.rotation_mode = word.rotation_mode = "XYZ"
    far, low = cfg.get("distance", 5.2), math.radians(cfg.get("end", 9))
    for f in range(1, n + 1):
        t = (f - 1) / max(n - 1, 1)
        up = math.pi / 2 + (low - math.pi / 2) * ease(t)  # lens height angle: overhead to street
        aim = Vector((0, tall * .5 * math.sin(up) ** 2, tall * .5 * (1 - math.sin(up) ** 2) + .02))
        cam.location = aim + Vector((0, -math.cos(up), math.sin(up))) * far
        cam.rotation_euler = (math.pi / 2 - up, 0, 0)
        word.rotation_euler.x = min(math.pi / 2, (math.pi / 2 - up) * 90 / (90 - math.degrees(low)))
        word.location = (0, 0, .02 + .11 * math.cos(word.rotation_euler.x))
        ring = min(max((t - .25) / .27, 0), 1)
        less.inputs[1].default_value = .01 if ring <= 0 else 70 if ring >= 1 else .2 + 9 * ring ** 1.6
        mix.inputs[0].default_value = ring * ring * (3 - 2 * ring)
        for o, k in ((cam, "location"), (cam, "rotation_euler"), (word, "rotation_euler"), (word, "location")):
            o.keyframe_insert(k, frame=f)
        less.inputs[1].keyframe_insert("default_value", frame=f)
        mix.inputs[0].keyframe_insert("default_value", frame=f)


def render(a, count):
    """Shared render settings for every set: EEVEE, motion blur, AgX, 1080x1920 at 30."""
    s = bpy.context.scene
    r = s.render
    names = [i.identifier for i in r.bl_rna.properties["engine"].enum_items]
    r.engine = "BLENDER_EEVEE" if "BLENDER_EEVEE" in names else "BLENDER_EEVEE_NEXT"
    s.eevee.taa_render_samples, s.eevee.use_raytracing = a.samples, True
    r.use_motion_blur, r.motion_blur_shutter = True, .5
    r.resolution_x, r.resolution_y, r.resolution_percentage, r.fps = 1080, 1920, a.scale, 30
    r.image_settings.file_format = "PNG"
    s.view_settings.view_transform = "AgX"
    out = Path(a.out).resolve()
    out.mkdir(parents=True, exist_ok=True)
    if a.save:
        bpy.ops.wm.save_as_mainfile(filepath=str(out / "set.blend"), check_existing=False)
    todo = range(1, count + 1)
    if a.frames:
        x = a.frames
        todo = range(int(x.split("-")[0]), int(x.split("-")[1]) + 1) if "-" in x else [int(v) for v in x.split(",")]
    for f in todo:
        dest = out / f"{f:04d}.png"
        if dest.exists():
            continue
        s.frame_set(f)
        r.filepath = str(dest)
        bpy.ops.render.render(write_still=True)


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("set")
    p.add_argument("--out", required=True)
    p.add_argument("--frames")
    p.add_argument("--scale", type=int, default=100)
    p.add_argument("--samples", type=int, default=40)
    p.add_argument("--save", action="store_true")
    a = p.parse_args(sys.argv[sys.argv.index("--") + 1:])
    cfg = json.loads(Path(a.set).read_text())
    for o in list(bpy.data.objects):
        bpy.data.objects.remove(o)
    {"train": train, "orbit": orbit}[cfg["kind"]](cfg)
    render(a, cfg["frames"])


if __name__ == "__main__":
    main()
