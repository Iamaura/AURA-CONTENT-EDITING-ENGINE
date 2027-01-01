"""The artist as a 3D character that repeats the recorded performance, so the camera can pull all the way out and go all the way round.

  Blender -b --factory-startup --disable-autoexec --python-exit-code 1 --python Production/effects/double.py -- \
      double.json --out <folder> [--frames 1-90 | 1,45,90] [--scale 50] [--samples 32] [--save]

double.json: {"pose": "pose.json", "first": 944, "frames": 90, "match": 944, "finish": "chrome",
              "model": "scan.usdz", "rest": "scan-pose.json",          (leave both out to use a sculpted stand-in)
              "light": "polyhaven:studio_small_05", "turn": 0, "strength": 1, "floor": "ambientcg:Asphalt025C", "wet": 0.8,
              "word": "RISE", "font": "fonts:anton", "word_colour": [.8,.05,.01],
              "camera": [{"at": 1, "match": true, "why": "..."}, {"at": 50, "distance": 6, "arc": 120, "height": 1.2, "why": "..."}]}

pose.json comes from pose3d.swift. "match" puts the lens exactly where the phone was, by lining up the joints, so the real take can
hand over to the character on that frame. finish: chrome, stone, gold, glass, ink, or scan (the scan's own colours).
The performance is never invented: joints come from the take. Legs the phone did not see stand still.
"""
import argparse
import json
import math
from pathlib import Path
import sys

import bpy
import numpy as np
from mathutils import Matrix, Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
import moves  # noqa: E402
import rooms  # noqa: E402
import world  # noqa: E402

HALF, WIDE = .4, 1080 / 1920
BONES = [("root", "spine"), ("spine", "neck"), ("neck", "head"), ("head", "crown"), ("neck", "l_shoulder"), ("l_shoulder", "l_elbow"),
         ("l_elbow", "l_wrist"), ("neck", "r_shoulder"), ("r_shoulder", "r_elbow"), ("r_elbow", "r_wrist"), ("root", "l_hip"),
         ("l_hip", "l_knee"), ("l_knee", "l_ankle"), ("root", "r_hip"), ("r_hip", "r_knee"), ("r_knee", "r_ankle")]
GIRTH = {"root": .15, "spine": .135, "neck": .085, "head": .1, "crown": .07, "shoulder": .07, "elbow": .047, "wrist": .034, "hip": .095, "knee": .062, "ankle": .042}
FINISH = {"chrome": ((.9, .9, .92), 1, .06, 0), "gold": ((1, .68, .25), 1, .2, 0), "stone": ((.55, .52, .48), 0, .75, 0),
          "glass": ((.9, .97, 1), 0, .03, 1), "ink": ((.012, .012, .015), 0, .18, 0)}


def joints(data, first, count):
    """Joint positions per frame in Blender axes, filled, steadied, with unseen legs standing."""
    rows, names = data["frames"], [b for _, b in BONES] + ["root"]
    got = sorted(int(k) for k in rows)
    if not got:
        raise SystemExit("The pose file is empty")
    near = lambda n: rows[str(min(got, key=lambda g: abs(g - n)))]
    out = {k: np.array([[near(first + i)[k][0], -near(first + i)[k][2], near(first + i)[k][1]] for i in range(count)], float) for k in names}
    for s in "lr":
        for k, drop in (("knee", .43), ("ankle", .86)):
            j = f"{s}_{k}"
            hidden = np.array([near(first + i).get(j + "_2d", [0, 2])[1] > 1 or near(first + i).get(f"{s}_hip_2d", [0, 2])[1] > .8 for i in range(count)])
            out[j][hidden] = out[f"{s}_hip"][hidden] + np.array([.02 if s == "l" else -.02, 0, -drop])
    k = np.array([.06, .24, .4, .24, .06])
    for j in out:  # take the shake out without softening the gesture
        p = np.pad(out[j], ((2, 2), (0, 0)), "edge")
        out[j] = np.stack([np.convolve(p[:, a], k, "valid") for a in range(3)], 1)
    low = min(out["l_ankle"][:, 2].min(), out["r_ankle"][:, 2].min()) - .07
    for j in out:
        out[j][:, 2] -= low
    return out


def find_lens(j, row, frame):
    """Where the phone was: the place that lines the 3D joints up with where they were seen."""
    use = [k for k in ("crown", "head", "neck", "l_shoulder", "r_shoulder", "l_elbow", "r_elbow", "l_wrist", "r_wrist", "spine")
           if k + "_2d" in row and 0 <= row[k + "_2d"][0] <= 1 and 0 <= row[k + "_2d"][1] <= 1]
    if len(use) < 5:
        raise SystemExit("Too few joints in view to match the phone. Use a frame that shows head, shoulders and one arm")
    world_p = np.array([j[k][frame] for k in use])
    seen = np.array([row[k + "_2d"] for k in use])
    mid = world_p.mean(0)

    def see(v):
        cam = mid + v[2] * np.array([math.sin(v[0]) * math.cos(v[1]), -math.cos(v[0]) * math.cos(v[1]), math.sin(v[1])])
        f = np.array([-math.sin(v[0] + v[3]) * math.cos(v[1] + v[4]), math.cos(v[0] + v[3]) * math.cos(v[1] + v[4]), -math.sin(v[1] + v[4])])
        r = np.cross(f, [0, 0, 1])
        r /= np.linalg.norm(r)
        u = np.cross(r, f)
        r, u = r * math.cos(v[5]) + u * math.sin(v[5]), u * math.cos(v[5]) - r * math.sin(v[5])
        d = world_p - cam
        z = np.maximum(d @ f, .05)
        return np.stack([(d @ r) / z / HALF / WIDE / 2 + .5, .5 - (d @ u) / z / HALF / 2], 1), cam, r, u, f
    best = None
    for start in range(0, 360, 30):
        v = np.array([math.radians(start), .05, 1.6, 0., 0., 0.])
        lam, err = .01, 1e9
        for _ in range(60):
            e = np.concatenate([((see(v)[0] - seen) * [WIDE, 1]).ravel(), [v[5] * .05, v[1] * .02]])
            J = np.stack([(np.concatenate([((see(v + h)[0] - seen) * [WIDE, 1]).ravel(), [(v + h)[5] * .05, (v + h)[1] * .02]]) - e) / 1e-4 for h in np.eye(6) * 1e-4], 1)
            new = v - np.linalg.solve(J.T @ J + lam * np.eye(6), J.T @ e)
            new[2] = np.clip(new[2], .5, 6)
            n = np.abs((see(new)[0] - seen) * [WIDE, 1]).mean()
            if n < err:
                v, err, lam = new, n, lam * .6
            else:
                lam *= 3
        if best is None or err < best[0]:
            best = (err, v)
    err, v = best
    _, cam, r, u, f = see(v)
    return Matrix([[r[0], u[0], -f[0], cam[0]], [r[1], u[1], -f[1], cam[1]], [r[2], u[2], -f[2], cam[2]], [0, 0, 0, 1]]), err


def skeleton(rest):
    d = bpy.data.armatures.new("bones")
    o = bpy.data.objects.new("bones", d)
    bpy.context.collection.objects.link(o)
    bpy.context.view_layer.objects.active = o
    bpy.ops.object.mode_set(mode="EDIT")
    made = {}
    for a, b in BONES:
        e = d.edit_bones.new(b)
        e.head, e.tail = Vector(rest[a]), Vector(rest[b])
        if a in made:
            e.parent = made[a]
        made[b] = e
    bpy.ops.object.mode_set(mode="OBJECT")
    return o


def perform(rig, j, count):
    """Turn every bone to point where the take says. Bone lengths stay those of the body, so nothing stretches."""
    for p in rig.pose.bones:
        p.rotation_mode = "QUATERNION"
    order = [b for _, b in BONES]
    start = {a: b for b, a in BONES}
    for i in range(count):
        root = Vector(j["root"][i])
        mats = {}
        for b in order:
            a, bone = start[b], rig.data.bones[b]
            rest = bone.matrix_local
            parent = bone.parent
            base = mats[parent.name] @ parent.matrix_local.inverted() @ rest if parent else Matrix.Translation(root - rest.translation) @ rest
            want = (Vector(j[b][i]) - Vector(j[a][i])).normalized()
            q = base.to_3x3().col[1].normalized().rotation_difference(want)
            mats[b] = Matrix.Translation(base.translation) @ q.to_matrix().to_4x4() @ Matrix.Translation(-base.translation) @ base
            rig.pose.bones[b].matrix_basis = base.inverted() @ mats[b]
            for path in ("location", "rotation_quaternion") if not parent else ("rotation_quaternion",):
                rig.pose.bones[b].keyframe_insert(path, frame=i + 1)


def stand_in(rest, rig):
    """A plain sculpted figure, clearly CGI. It carries the gesture, not a likeness."""
    me = bpy.data.meshes.new("figure")
    names = ["root"] + [b for _, b in BONES]
    me.from_pydata([Vector(rest[n]) for n in names], [(names.index(a), names.index(b)) for a, b in BONES], [])
    o = bpy.data.objects.new("figure", me)
    bpy.context.collection.objects.link(o)
    bpy.context.view_layer.objects.active = o
    o.select_set(True)
    m = o.modifiers.new("skin", "SKIN")
    m.use_smooth_shade = True
    for n, v in zip(names, me.skin_vertices[0].data):
        g = GIRTH[n.split("_")[-1]]
        v.radius, v.use_root = (g, g * .8), n == "root"
    o.modifiers.new("round", "SUBSURF").render_levels = 2
    o.modifiers["round"].levels = 2
    for name in ("skin", "round"):
        bpy.ops.object.modifier_apply(modifier=name)
    return [o]


def scanned(path, rest):
    before = set(bpy.data.objects)
    if Path(path).suffix.lower().startswith(".usd"):
        bpy.ops.wm.usd_import(filepath=str(Path(path).resolve()))
    else:
        bpy.ops.import_scene.gltf(filepath=str(Path(path).resolve()))
    meshes = [o for o in bpy.data.objects if o not in before and o.type == "MESH"]
    if not meshes:
        raise SystemExit("No mesh in the scan")
    bpy.context.view_layer.update()
    pts = np.array([o.matrix_world @ v.co for o in meshes for v in o.data.vertices])
    lo, hi = pts.min(0), pts.max(0)
    k = rest["crown"][2] / (hi[2] - lo[2])  # the scan takes the height of the skeleton
    fix = Matrix.Scale(k, 4) @ Matrix.Translation(-Vector(((lo[0] + hi[0]) / 2, (lo[1] + hi[1]) / 2, lo[2])))
    for o in meshes:
        o.matrix_world = fix @ o.matrix_world
    return meshes


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("shot")
    p.add_argument("--out", required=True)
    p.add_argument("--frames")
    p.add_argument("--scale", type=int, default=100)
    p.add_argument("--samples", type=int, default=40)
    p.add_argument("--save", action="store_true")
    a = p.parse_args(sys.argv[sys.argv.index("--") + 1:])
    here = Path(a.shot).resolve().parent
    c = json.loads(Path(a.shot).read_text())
    for o in list(bpy.data.objects):
        bpy.data.objects.remove(o)
    data, n = json.loads((here / c["pose"]).read_text()), c["frames"]
    j = joints(data, c["first"], n)
    if c.get("model"):
        rest = {k: v[0] for k, v in joints(json.loads((here / c["rest"]).read_text()), 0, 1).items()}
    else:
        rest = {k: v[0] for k, v in j.items()}
    rig = skeleton(rest)
    body = scanned(here / c["model"], rest) if c.get("model") else stand_in(rest, rig)
    bpy.ops.object.select_all(action="DESELECT")
    for o in body:
        o.select_set(True)
    rig.select_set(True)
    bpy.context.view_layer.objects.active = rig
    bpy.ops.object.parent_set(type="ARMATURE_AUTO")
    perform(rig, j, n)
    if c.get("finish", "chrome") != "scan":
        colour, metal, rough, clear = FINISH[c.get("finish", "chrome")]
        m = rooms.tint(colour, rough, metal)
        m.node_tree.nodes["Principled BSDF"].inputs["Transmission Weight"].default_value = clear
        for o in body:
            o.data.materials.clear()
            o.data.materials.append(m)
    world.light(c["light"], c.get("turn", 0), c.get("strength", 1))
    if c.get("floor"):
        bpy.ops.mesh.primitive_plane_add(size=60)
        bpy.context.object.data.materials.append(world.material(c["floor"], c.get("tile", 24), c.get("wet", 0)))
    if c.get("word"):
        w = rooms.letters(c["word"], c["font"], c.get("word_width", 4), c.get("word_colour", (.8, .05, .01)), .3)
        w.rotation_euler.x = math.pi / 2
        w.location = (0, c.get("word_back", 2), .02)
    cam = rooms.lens()
    cam.rotation_mode = "QUATERNION"
    chest = Vector(j["neck"][0]) * .6 + Vector(j["root"][0]) * .4
    keys = c["camera"]
    for k in keys:
        if not k.get("why"):
            raise SystemExit(f"Camera key {k['at']}: say why the camera moves here")
    first = None
    if any(k.get("match") for k in keys):
        i = c["match"] - c["first"]
        near = data["frames"].get(str(c["match"]))
        if not near:
            raise SystemExit("The match frame has no body in the pose file")
        first, err = find_lens(j, near, i)
        print(f"MATCH joints line up within {err * 100:.1f}% of the picture height")
        if err > .05:
            print("MATCH is loose. Hide the handover inside the break, or pick a frame with both shoulders clear")
        f = first.translation - chest
        here_ = {"distance": f.length, "arc": math.degrees(math.atan2(f.x, -f.y)), "height": first.translation.z}
        for k in keys:
            if k.get("match"):
                k.update(here_)
    path = lambda name, f: moves.curve([(k["at"], float(k[name]), k.get("hold", False)) for k in keys], f)
    last = None
    for f in range(1, n + 1):
        r, arc, z = path("distance", f), math.radians(path("arc", f)), path("height", f)
        flat = math.sqrt(max(r * r - (z - chest.z) ** 2, .04))
        at = Vector((chest.x + flat * math.sin(arc), chest.y - flat * math.cos(arc), max(z, .1)))
        q = (chest - at).to_track_quat("-Z", "Y")
        if first:  # ease from the phone's exact aim to a centred one
            k0 = next(k["at"] for k in keys if k.get("match"))
            away = min(1, abs(f - k0) / 20)
            centred = (chest - first.translation).to_track_quat("-Z", "Y")
            offset = centred.inverted() @ first.to_quaternion()  # how the phone's aim differs from a centred one
            q = (q @ offset).slerp(q, rooms.ease(away))
        if c.get("word") and abs(at.y - w.location.y) < .8 and abs(at.x) < w.dimensions.x / 2 + .5:
            raise SystemExit(f"Frame {f}: the camera runs into the word. Change distance or arc there, or move word_back")
        if last:
            q.make_compatible(last)
        last = q.copy()
        cam.location, cam.rotation_quaternion = at, q
        cam.keyframe_insert("location", frame=f)
        cam.keyframe_insert("rotation_quaternion", frame=f)
    rooms.render(a, n)


if __name__ == "__main__":
    main()
