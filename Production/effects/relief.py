"""Give the real footage a body: the cutout becomes a shallow 3D relief, so the camera can lean, arc and push with true parallax.

  Blender -b --factory-startup --disable-autoexec --python-exit-code 1 --python Production/effects/relief.py -- \
      shot.json --plate <folder> --matte <folder> --depth <folder> --out <folder> [--frames 944-1008] [--scale 50]

Uses the same camera path as typeworld.py (see moves.py), so the relief drops straight into that shot in place of the flat cutout.
plate/%04d.png, matte/m%04d.png and depth/m%04d.png share the shot's frame numbers. depth comes from depth.swift.
Writes artist/%04d.png: the artist alone, with alpha, in the plate's own colours. Stay within 12 degrees: at 22 the nose and profile visibly change
shape, which alters the artist's face. Past 12, hand over to double.py.
In shot.json: "relief": {"thick": 0.28}  depth of the body in metres.
"""
import argparse
import json
from pathlib import Path
import sys

import bpy
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import typeworld  # noqa: E402

GX, GY = 180, 320


def pixels(path, size):
    im = bpy.data.images.load(str(path))
    im.colorspace_settings.name = "Non-Color"
    im.scale(*size)
    a = np.empty(size[0] * size[1] * 4, np.float32)
    im.pixels.foreach_get(a)
    bpy.data.images.remove(im)
    return a.reshape(size[1], size[0], 4)[::-1, :, 0]  # top row first


def soft(a, n):
    for _ in range(n):
        p = np.pad(a, 1, "edge")
        a = (p[:-2, 1:-1] + p[2:, 1:-1] + p[1:-1, :-2] + p[1:-1, 2:] + 2 * a) / 6
    return a


def shape(depth, mask, last):
    """0 back to 1 front inside the artist, steadied from frame to frame, rounded away at the outline."""
    on = mask > .5
    if on.sum() < 50:
        raise SystemExit("The cutout is empty on this frame")
    lo, hi = np.percentile(depth[on], (4, 98))
    d = np.clip((depth - lo) / max(hi - lo, 1e-4), 0, 1)
    d[~on] = 0
    w = on.astype(np.float32)  # spread the body's own depth outward so the edge does not fold
    k = soft(w, 12)
    d = np.where(on, d, soft(d * w, 12) / np.maximum(k, 1e-3))
    d = soft(d, 2) * (.55 + .45 * np.clip(soft(w, 10) * 2 - 1, 0, 1))
    return d if last is None else last * .45 + d * .55


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("shot")
    for k in ("plate", "matte", "depth", "out"):
        p.add_argument("--" + k, required=True)
    p.add_argument("--frames")
    p.add_argument("--scale", type=int, default=100)
    a = p.parse_args(sys.argv[sys.argv.index("--") + 1:])
    cfg = json.loads(Path(a.shot).read_text())
    q = cfg["cues"]
    first, end = map(int, a.frames.split("-")) if a.frames else (q["start"], q["end"])
    for o in list(bpy.data.objects):
        bpy.data.objects.remove(o)
    s, view = bpy.context.scene, typeworld.View(cfg.get("camera", {}))
    near, thick = cfg["artist"], cfg.get("relief", {}).get("thick", .28)
    xs, ys = np.linspace(0, typeworld.W, GX + 1), np.linspace(0, typeworld.H, GY + 1)
    rays = np.array([view.ray(x, y) for y in ys for x in xs], np.float32)
    me = bpy.data.meshes.new("relief")
    idx = lambda i, k: k * (GX + 1) + i
    me.from_pydata((np.array(view.at) + rays * near).tolist(), [], [(idx(i, k + 1), idx(i + 1, k + 1), idx(i + 1, k), idx(i, k)) for k in range(GY) for i in range(GX)])
    uv = me.uv_layers.new()
    loops = np.empty(len(me.loops), np.int32)
    me.loops.foreach_get("vertex_index", loops)
    uv.data.foreach_set("uv", np.stack([(loops % (GX + 1)) / GX, 1 - (loops // (GX + 1)) / GY], 1).astype(np.float32).ravel())
    o = bpy.data.objects.new("relief", me)
    s.collection.objects.link(o)
    m = bpy.data.materials.new("take")
    m.use_nodes = True
    m.surface_render_method = "BLENDED"
    n, l = m.node_tree.nodes, m.node_tree.links
    n.clear()
    skin, cut, em, clear, mix, out = (n.new("ShaderNode" + k) for k in ("TexImage", "TexImage", "Emission", "BsdfTransparent", "MixShader", "OutputMaterial"))
    for x, y, i, j in ((skin, em, "Color", "Color"), (cut, mix, "Color", 0), (clear, mix, 0, 1), (em, mix, 0, 2), (mix, out, 0, "Surface")):
        l.new(x.outputs[i], y.inputs[j])
    skin.extension = cut.extension = "EXTEND"
    me.materials.append(m)
    typeworld.camera(s, view, 0, q, cfg)
    typeworld.setup(s, a.scale, 8)
    s.render.use_motion_blur = False  # the take already has its own
    s.view_settings.view_transform, s.view_settings.look = "Standard", "None"
    dest = Path(a.out).resolve()
    dest.mkdir(parents=True, exist_ok=True)
    last, held = None, []
    for f in range(first, end + 1):
        depth, mask = (pixels(Path(d) / f"m{f:04d}.png", (GX + 1, GY + 1)) for d in (a.depth, a.matte))
        last = shape(depth, mask, last)
        me.vertices.foreach_set("co", (np.array(view.at, np.float32) + rays * (near + thick * (.5 - last)).reshape(-1, 1)).astype(np.float32).ravel())
        me.update()
        for im in held:
            bpy.data.images.remove(im)
        held = [bpy.data.images.load(str(Path(a.plate).resolve() / f"{f:04d}.png")), bpy.data.images.load(str(Path(a.matte).resolve() / f"m{f:04d}.png"))]
        held[1].colorspace_settings.name = "Non-Color"
        skin.image, cut.image = held
        typeworld.render(s, dest / f"{f:04d}.png", f, alpha=True)


if __name__ == "__main__":
    main()
