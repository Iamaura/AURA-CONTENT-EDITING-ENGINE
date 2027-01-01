"""Run one MP Comp effect (CC0, by MomoPTFL) over a still or a numbered PNG sequence.

  Blender -b --factory-startup --disable-autoexec --python-exit-code 1 --python Production/effects/mp_fx.py -- \
      --lib <MP_Composite.blend> --fx MP_Halation --in shot/%04d.png --start 960 --end 999 --out out/%04d.png \
      [--mask mattes/%04d.png] [--set "Strength=0.4" --set "Color=1,0.3,0.1"]
  A number can move over time as value@frame:  --set "Effect Opacity=0@958,1@966,1@971,0@984"
  ... --fx MP_Halation --controls      list an effect's controls and stop
  ... --names                          list all effects and stop
"""
import argparse
from pathlib import Path
import sys

import bpy


def tree():
    g = bpy.data.node_groups.new("AURA", "CompositorNodeTree")
    g.interface.new_socket("Image", in_out="OUTPUT", socket_type="NodeSocketColor")
    return g


def sockets(group):
    return [s for s in group.interface.items_tree if s.item_type == "SOCKET" and s.in_out == "INPUT"]


def parse(socket, text):
    kind = type(getattr(socket, "default_value", None))
    if kind is bool:
        return text.lower() in ("1", "true", "yes", "on")
    if kind in (int, float):
        return kind(text)
    if kind is str:
        return text
    v = [float(x) for x in text.split(",")]
    n = len(socket.default_value)
    return v + [1.0] * (n - len(v))


def ease(f, frames, values):
    """Straight line between keys, held before the first and after the last."""
    if f <= frames[0]:
        return values[0]
    for i in range(1, len(frames)):
        if f <= frames[i]:
            k = (f - frames[i - 1]) / (frames[i] - frames[i - 1])
            return values[i - 1] + k * (values[i] - values[i - 1])
    return values[-1]


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--lib", required=True)
    p.add_argument("--fx")
    p.add_argument("--names", action="store_true")
    p.add_argument("--controls", action="store_true")
    p.add_argument("--in", dest="src")
    p.add_argument("--mask")
    p.add_argument("--out")
    p.add_argument("--start", type=int, default=1)
    p.add_argument("--end", type=int)
    p.add_argument("--clock", type=int, default=0,
                   help="added to the effect's own time; try several to find the best-looking moment")
    p.add_argument("--set", action="append", default=[])
    a = p.parse_args(sys.argv[sys.argv.index("--") + 1:])
    with bpy.data.libraries.load(a.lib, link=False) as (have, want):
        names = [n for n in have.node_groups if n.startswith(("MP_", "MCCL_"))]
        if not a.names:
            if a.fx not in names:
                raise SystemExit(f"No effect named {a.fx!r}")
            want.node_groups = [a.fx]
    if a.names:
        print("\n".join(names))
        return
    group = want.node_groups[0]
    if a.controls:
        for s in sockets(group):
            v = getattr(s, "default_value", "")
            print(f"{s.name} = {tuple(round(x, 3) for x in v) if hasattr(v, '__len__') and not isinstance(v, str) else v}")
        return
    scene, g = bpy.context.scene, tree()
    scene.compositing_node_group = g
    node = g.nodes.new("CompositorNodeGroup")
    node.node_tree = group

    def image(pattern, data=False):
        im = bpy.data.images.load(str(Path(pattern % a.start if "%" in pattern else pattern).resolve()))
        im.colorspace_settings.name = "Non-Color" if data else "sRGB"
        n = g.nodes.new("CompositorNodeImage")
        n.image = im
        if "%" in pattern:
            im.source = "SEQUENCE"
            n.frame_duration, n.frame_start, n.frame_offset = 100000, 1, -a.clock
        return n, im
    plate, im = image(a.src)
    colour = [s for s in node.inputs if s.type == "RGBA"]
    main_in = next((s for s in colour if "image" in s.name.lower() or "input" in s.name.lower()), None)
    if main_in:
        g.links.new(plate.outputs[0], main_in)
    else:
        print(f"{a.fx} makes its own picture; the input only sets the size")
    if a.mask:
        m, _ = image(a.mask, True)
        g.links.new(m.outputs[0], next(s for s in node.inputs if "mask" in s.name.lower()))
    moving = []
    for item in a.set:
        name, _, value = item.partition("=")
        s = next((s for s in node.inputs if s.name.lower() == name.strip().lower()), None)
        if s is None:
            raise SystemExit(f"{a.fx} has no control named {name!r}. Use --controls")
        if "@" in value:
            keys = [tuple(map(float, k.split("@"))) for k in value.split(",")]
            moving.append((s, [f for _, f in keys], [v for v, _ in keys]))
        else:
            s.default_value = parse(s, value.strip())
    out = g.nodes.new("NodeGroupOutput")
    g.links.new(next(s for s in node.outputs if s.type == "RGBA"), out.inputs[0])
    r = scene.render
    r.resolution_x, r.resolution_y = im.size
    r.resolution_percentage = 100
    r.image_settings.file_format = "PNG"
    r.image_settings.color_mode = "RGB"
    r.image_settings.compression = 15
    r.use_compositing = True
    scene.view_settings.view_transform = "Standard"  # the plate is already graded
    scene.view_settings.look = "None"
    scene.camera = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
    scene.collection.objects.link(scene.camera)
    for f in range(a.start, (a.end or a.start) + 1):
        dest = Path(a.out % f if "%" in a.out else a.out).resolve()
        if dest.exists():
            raise SystemExit(f"{dest} already exists")
        scene.frame_set(f + a.clock)
        for s, frames, values in moving:
            s.default_value = ease(f, frames, values)
        r.filepath = str(dest)
        bpy.ops.render.render(write_still=True)


main()
