"""Let real physics move the word: it drops, gets knocked down, or is covered and revealed by cloth.

  Blender -b --factory-startup --disable-autoexec --python-exit-code 1 --python Production/effects/simulate.py -- \
      sim.json --out <folder> [--frames 1-60 | 1,20,40] [--scale 25] [--samples 16] [--save]

sim.json: {"kind": "drop" | "strike" | "cloth", "frames": 60, "word": "FALL", "font": "fonts:anton", "colour": [.8,.05,.01],
           "material": "stone" | "rubber" | "steel", "light": "polyhaven:studio_small_05", "turn": 0, "strength": 1,
           "floor": "ambientcg:Asphalt025C", "wet": .5, "hit": 14, "from": "left", "tumble": .2}
drop    each letter falls in reading order and lands with its own weight     strike  a force hits the standing word on frame "hit"
        tumble 0 to 1: how crooked they fall. Over .4 the landed word can no longer be read
cloth   a sheet falls over the word and takes its shape
The whole movement is worked out from frame 1 each time, so any frame can be rendered alone and always matches.
"""
import argparse
import json
import math
from pathlib import Path
import sys

import bpy
from mathutils import Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
import rooms  # noqa: E402
import world  # noqa: E402

STUFF = {"stone": (.75, 0, 40, .12, .9), "rubber": (.5, 0, 4, .62, .9), "steel": (.22, 1, 90, .22, .45)}  # rough, metal, weight, bounce, grip


def body(o, kind, weight=1, bounce=.1, grip=.8, shape="CONVEX_HULL"):
    bpy.ops.object.select_all(action="DESELECT")
    o.select_set(True)
    bpy.context.view_layer.objects.active = o
    bpy.ops.rigidbody.object_add(type=kind)
    r = o.rigid_body
    r.mass, r.restitution, r.friction, r.collision_shape = weight, bounce, grip, shape
    r.use_margin, r.collision_margin = True, .002
    return r


def glyphs(c, mat, width=1.6):
    """One solid object per letter, standing on the floor, centred, the whole word exactly this wide."""
    parts, x = [], 0
    font = str(world.pick(world.files(c["font"]), "regular", "", ext=(".ttf", ".otf")))
    for ch in c["word"]:
        if ch == " ":
            x += .25
            continue
        d = bpy.data.curves.new(ch, "FONT")
        d.body, d.extrude, d.bevel_depth = ch, .11, .008
        d.font = bpy.data.fonts.load(font, check_existing=True)
        o = bpy.data.objects.new(ch, d)
        bpy.context.collection.objects.link(o)
        bpy.context.view_layer.update()
        me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()))
        bpy.data.objects.remove(o)
        xs, ys = [v.co.x for v in me.vertices], [v.co.y for v in me.vertices]
        parts.append((ch, me, min(xs), max(xs), min(ys), max(ys), x))
        x += max(xs) - min(xs) + .045
    k, made = width / (x - .045), []
    for ch, me, x0, x1, y0, y1, at in parts:
        mid = Vector(((x0 + x1) / 2, (y0 + y1) / 2, 0))
        for v in me.vertices:
            p = (v.co - mid) * k
            v.co = Vector((p.x, -p.z, p.y))
        me.materials.clear()
        me.materials.append(mat)
        o = bpy.data.objects.new(ch, me)
        bpy.context.collection.objects.link(o)
        o.location = ((at + (x1 - x0) / 2) * k - width / 2, 0, (y1 - y0) / 2 * k + .004)
        made.append(o)
    return made


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("sim")
    p.add_argument("--out", required=True)
    p.add_argument("--frames")
    p.add_argument("--scale", type=int, default=100)
    p.add_argument("--samples", type=int, default=40)
    p.add_argument("--save", action="store_true")
    a = p.parse_args(sys.argv[sys.argv.index("--") + 1:])
    c = json.loads(Path(a.sim).read_text())
    s, n, hit = bpy.context.scene, c["frames"], c.get("hit", 10)
    for o in list(bpy.data.objects):
        bpy.data.objects.remove(o)
    s.render.fps, s.frame_start, s.frame_end = 30, 1, n
    rough, metal, weight, bounce, grip = STUFF[c.get("material", "stone")]
    world.light(c["light"], c.get("turn", 0), c.get("strength", 1))
    bpy.ops.mesh.primitive_plane_add(size=40)
    floor = bpy.context.object
    floor.data.materials.append(world.material(c["floor"], c.get("tile", 20), c.get("wet", 0)))
    tip = c.get("tumble", .2)
    made = glyphs(c, rooms.tint(c.get("colour", (.8, .05, .01)), rough, metal))
    if c["kind"] in ("drop", "strike"):
        bpy.ops.rigidbody.world_add()
        w = s.rigidbody_world
        w.point_cache.frame_start, w.point_cache.frame_end = 1, n
        w.substeps_per_frame, w.solver_iterations = 20, 30
        body(floor, "PASSIVE", bounce=bounce, grip=grip, shape="MESH")
        for i, o in enumerate(made):
            r = body(o, "ACTIVE", weight, bounce, grip)
            r.angular_damping = .25
            if c["kind"] == "drop":  # held in the air, then let go in reading order
                o.location.z += 2.6
                o.rotation_euler = (math.radians(4 * tip * (-1) ** i), math.radians(7 * tip * (-1) ** i), 0)
                go = 2 + i * 3
                r.kinematic = True
                r.keyframe_insert("kinematic", frame=go - 1)
                r.kinematic = False
                r.keyframe_insert("kinematic", frame=go)
            else:
                r.use_deactivation = r.use_start_deactivated = True
        if c["kind"] == "strike":
            side = -1 if c.get("from", "left") == "left" else 1
            bpy.ops.mesh.primitive_uv_sphere_add(radius=.28, location=(side * 4, -.5, .75))
            ball = bpy.context.object
            ball.hide_render = True  # the blow is the artist's gesture, so nothing is seen doing it
            body(ball, "PASSIVE", shape="SPHERE").kinematic = True
            for f in range(1, n + 2):  # one steady push, touching the first letter on the hit frame, then it pulls away
                gone = min(f - hit, 7) - 2 * max(0, f - hit - 7)
                ball.location = (side * (1.08 - gone * .11 * c.get("force", 1)), -.12, .5)
                ball.keyframe_insert("location", frame=f)
    elif c["kind"] == "cloth":
        for o in made:
            bpy.context.view_layer.objects.active = o
            o.modifiers.new("hit", "COLLISION")
            o.collision.thickness_outer = .012
        floor.modifiers.new("hit", "COLLISION")
        bpy.ops.mesh.primitive_grid_add(x_subdivisions=110, y_subdivisions=80, size=1, location=(0, 0, 1.75))
        sheet = bpy.context.object
        sheet.scale = (3.4, 2.2, 1)
        bpy.ops.object.transform_apply(scale=True)
        for v in sheet.data.vertices:  # a hand never lets go perfectly flat
            v.co.z += .03 * math.sin(v.co.x * 5) * math.cos(v.co.y * 4)
        m = sheet.modifiers.new("cloth", "CLOTH")
        m.settings.quality, m.settings.mass, m.settings.tension_stiffness, m.settings.bending_stiffness = 8, .25, 15, .4
        m.settings.air_damping = 1.5
        m.collision_settings.distance_min, m.collision_settings.use_self_collision = .01, True
        m.point_cache.frame_start, m.point_cache.frame_end = 1, n
        sheet.modifiers.new("round", "SUBSURF").render_levels = 1
        bpy.ops.object.shade_smooth()
        sheet.data.materials.append(rooms.tint(c.get("cloth_colour", (.75, .74, .7)), .7))
    else:
        raise SystemExit("kind is drop, strike or cloth")
    cam = rooms.lens()
    cam.location = (0, -4.6, 1.15)
    cam.rotation_euler = (math.radians(87), 0, 0)
    for f in range(1, n + 1):  # physics has to run through every frame in order
        s.frame_set(f)
    bpy.ops.ptcache.bake_all(bake=True)
    top = max(o.matrix_world.translation.z for o in made)
    print(f"SIM done, highest letter at {top:.2f} m on the last frame")
    rooms.render(a, n)


if __name__ == "__main__":
    main()
