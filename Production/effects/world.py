"""Build a place from library assets and film it: lighting environment, floor, props, a solid word, a camera move.

  Blender -b --factory-startup --disable-autoexec --python-exit-code 1 --python Production/effects/world.py -- \
      --light polyhaven:mosaic_tunnel --floor ambientcg:Asphalt025C --prop polyhaven:street_lamp_01 --word OUT --font fonts:anton \
      --move push --frames 60 --out <folder>/%04d.png [--still 30] [--save scene.blend]
      [--wet 0.8] [--metal] [--turn 90] [--strength 1] [--size 1080x1920]

Moves: push, pull, orbit, rise, roll (the world turns over), slide.
Leaves the middle open for the artist. Save the .blend to art-direct it by hand: this is a start, not a finished set.
"""
import argparse
import json
import math
from pathlib import Path
import sys

import bpy
from mathutils import Vector

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "Production"))
import source  # noqa: E402


def files(ref):
    a = next((x for x in source.library() if x["ref"] == ref), None)
    if not a:
        raise SystemExit(f"{ref} is not in the library. Run: source.py get {ref}")
    return [Path(a["root"]) / f[a["key"]] for f in a["files"]]


def pick(paths, *words, ext=(".jpg", ".png", ".exr")):
    return next((p for w in words for p in paths if w in p.name.lower() and p.suffix.lower() in ext), None)


def image(nodes, path, data):
    n = nodes.new("ShaderNodeTexImage")
    n.image = bpy.data.images.load(str(path))
    if data:
        n.image.colorspace_settings.name = "Non-Color"
    return n


def material(ref, scale, wet=0.0):
    ps = files(ref)
    m = bpy.data.materials.new(ref)
    m.use_nodes = True
    n, l = m.node_tree.nodes, m.node_tree.links
    b = n["Principled BSDF"]
    uv, mp = n.new("ShaderNodeTexCoord"), n.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (scale,) * 3
    l.new(uv.outputs["UV"], mp.inputs["Vector"])

    def tex(path, data):
        t = image(n, path, data)
        l.new(mp.outputs["Vector"], t.inputs["Vector"])
        return t.outputs["Color"]
    if p := pick(ps, "_color", "_diff", "diffuse"):
        l.new(tex(p, False), b.inputs["Base Color"])
    if p := pick(ps, "rough"):
        r = n.new("ShaderNodeMath")
        r.operation = "MULTIPLY"
        r.inputs[1].default_value = 1 - .85 * wet
        l.new(tex(p, True), r.inputs[0])
        l.new(r.outputs[0], b.inputs["Roughness"])
    if p := pick(ps, "metal"):
        if "metalness" in p.name.lower() or "_metal_" in p.name.lower():
            l.new(tex(p, True), b.inputs["Metallic"])
    if p := pick(ps, "normalgl", "nor_gl"):
        nm = n.new("ShaderNodeNormalMap")
        nm.inputs["Strength"].default_value = 1 - .6 * wet
        l.new(tex(p, True), nm.inputs["Color"])
        l.new(nm.outputs[0], b.inputs["Normal"])
    b.inputs["Coat Weight"].default_value = wet
    b.inputs["Coat Roughness"].default_value = .03
    return m


def light(ref, turn, strength):
    w = bpy.data.worlds.new("light")
    bpy.context.scene.world = w
    w.use_nodes = True
    n, l = w.node_tree.nodes, w.node_tree.links
    e = n.new("ShaderNodeTexEnvironment")
    e.image = bpy.data.images.load(str(pick(files(ref), "", ext=(".exr", ".hdr"))))
    c, mp = n.new("ShaderNodeTexCoord"), n.new("ShaderNodeMapping")
    mp.inputs["Rotation"].default_value[2] = math.radians(turn)
    l.new(c.outputs["Generated"], mp.inputs["Vector"])
    l.new(mp.outputs["Vector"], e.inputs["Vector"])
    l.new(e.outputs["Color"], n["Background"].inputs["Color"])
    n["Background"].inputs["Strength"].default_value = strength


def prop(ref, at, height, turn):
    path = pick(files(ref), "", ext=(".gltf", ".glb"))
    if not path:
        raise SystemExit(f"{ref} has no model file")
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=str(path))
    new = [o for o in bpy.data.objects if o not in before]
    bpy.context.view_layer.update()
    pts = [o.matrix_world @ Vector(c) for o in new if o.type == "MESH" for c in o.bound_box]
    lo, hi = (Vector(f(p[i] for p in pts) for i in range(3)) for f in (min, max))
    k = height / max(hi.z - lo.z, 1e-4) if height else 1
    hold = bpy.data.objects.new(ref, None)
    bpy.context.collection.objects.link(hold)
    for o in new:
        if o.parent is None:
            o.parent = hold
    hold.scale = (k,) * 3
    hold.rotation_euler.z = math.radians(turn)
    bpy.context.view_layer.update()
    pts = [o.matrix_world @ Vector(c) for o in new if o.type == "MESH" for c in o.bound_box]
    lo, hi = (Vector(f(p[i] for p in pts) for i in range(3)) for f in (min, max))
    hold.location = Vector(at) - Vector(((lo.x + hi.x) / 2, (lo.y + hi.y) / 2, lo.z))


def word(text, font, metal, width=1.9):
    c = bpy.data.curves.new("word", "FONT")
    c.body, c.align_x, c.extrude, c.bevel_depth, c.bevel_resolution = text, "CENTER", .07, .008, 3
    if font:
        c.font = bpy.data.fonts.load(str(pick(files(font), "regular", "", ext=(".ttf",))))
    o = bpy.data.objects.new("word", c)
    bpy.context.collection.objects.link(o)
    bpy.context.view_layer.update()
    k = width / max(o.dimensions.x, .01)
    o.scale = (k, k, k)
    o.rotation_euler.x = math.pi / 2
    o.location = (0, 1.6, .02)
    m = bpy.data.materials.new("word")
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (.9, .9, .92, 1) if metal else (.85, .1, .025, 1)
    b.inputs["Metallic"].default_value = float(metal)
    b.inputs["Roughness"].default_value = .07 if metal else .32
    c.materials.append(m)


def camera(move, frames):
    d = bpy.data.cameras.new("camera")
    d.sensor_fit, d.lens = "VERTICAL", 30
    cam, aim = bpy.data.objects.new("camera", d), bpy.data.objects.new("aim", None)
    for o in (cam, aim):
        bpy.context.collection.objects.link(o)
    d.dof.use_dof, d.dof.focus_object, d.dof.aperture_fstop = True, aim, 2.8
    aim.location = (0, 1.2, 1.25)
    path = {"push": ((0, -7.5, 1.5), (0, -4.2, 1.1)), "pull": ((0, -4.0, 1.1), (0, -7.5, 1.7)),
            "slide": ((-2.2, -4.4, 1.3), (2.2, -4.4, 1.3)), "rise": ((0, -4.8, .25), (0, -4.2, 3.4)),
            "roll": ((0, -4.8, 1.3), (0, -3.6, 1.3)), "orbit": None}[move]
    for i in range(frames):
        t = i / max(frames - 1, 1)
        t = t * t * (3 - 2 * t)
        if path:
            cam.location = Vector(path[0]).lerp(Vector(path[1]), t)
        else:
            a = math.radians(-60 + 120 * t)
            cam.location = (5 * math.sin(a), 1.2 - 5 * math.cos(a), 1.4)
        q = (aim.location - cam.location).to_track_quat("-Z", "Y")
        e = q.to_matrix().to_4x4()
        if move == "roll":
            from mathutils import Matrix
            e = e @ Matrix.Rotation(math.pi * t, 4, "Z")
        cam.rotation_mode = "QUATERNION"
        cam.rotation_quaternion = e.to_quaternion()
        if i:
            cam.rotation_quaternion.make_compatible(last)
        last = cam.rotation_quaternion.copy()
        cam.keyframe_insert("location", frame=i + 1)
        cam.keyframe_insert("rotation_quaternion", frame=i + 1)
    bpy.context.scene.camera = cam


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--light", required=True)
    p.add_argument("--floor")
    p.add_argument("--prop", action="append", default=[], help="id or id=height in metres; up to four")
    p.add_argument("--word")
    p.add_argument("--font")
    p.add_argument("--metal", action="store_true")
    p.add_argument("--wet", type=float, default=0)
    p.add_argument("--tile", type=float, default=12)
    p.add_argument("--turn", type=float, default=0)
    p.add_argument("--strength", type=float, default=1)
    p.add_argument("--move", choices=("push", "pull", "slide", "rise", "roll", "orbit"), default="push")
    p.add_argument("--frames", type=int, default=60)
    p.add_argument("--still", type=int)
    p.add_argument("--size", default="1080x1920")
    p.add_argument("--samples", type=int, default=48)
    p.add_argument("--out", required=True)
    p.add_argument("--save")
    a = p.parse_args(sys.argv[sys.argv.index("--") + 1:])
    for o in list(bpy.data.objects):
        bpy.data.objects.remove(o)
    s = bpy.context.scene
    light(a.light, a.turn, a.strength)
    if a.floor:
        bpy.ops.mesh.primitive_plane_add(size=40)
        bpy.context.object.data.materials.append(material(a.floor, a.tile, a.wet))
    spots = [(-1.5, .6, 0), (1.6, 1.5, 0), (-2.1, 3.6, 0), (2.3, 4, 0)]
    for item, at in zip(a.prop, spots):
        ref, _, height = item.partition("=")
        prop(ref, at, float(height or 0), -20 if at[0] > 0 else 20)
    if a.word:
        word(a.word, a.font, a.metal)
    camera(a.move, a.frames)
    r = s.render
    r.engine = next(e for e in ("BLENDER_EEVEE", "BLENDER_EEVEE_NEXT")
                    if e in [i.identifier for i in r.bl_rna.properties["engine"].enum_items] or e == "BLENDER_EEVEE_NEXT")
    s.eevee.taa_render_samples = a.samples
    s.eevee.use_raytracing = True
    r.use_motion_blur = True
    r.resolution_x, r.resolution_y = map(int, a.size.split("x"))
    r.image_settings.file_format = "PNG"
    r.fps = 30
    s.view_settings.view_transform = "AgX"
    if a.save:
        if Path(a.save).exists():
            raise SystemExit(f"{a.save} already exists")
        bpy.ops.wm.save_as_mainfile(filepath=str(Path(a.save).resolve()))
    for f in [a.still] if a.still else range(1, a.frames + 1):
        dest = Path(a.out % f if "%" in a.out else a.out).resolve()
        if dest.exists():
            raise SystemExit(f"{dest} already exists")
        s.frame_set(f)
        r.filepath = str(dest)
        bpy.ops.render.render(write_still=True)
    print(json.dumps({"light": a.light, "floor": a.floor, "props": a.prop, "word": a.word, "move": a.move}))


if __name__ == "__main__":
    main()
