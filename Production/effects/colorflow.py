"""Does colour survive the trip from Blender to the edit? Uses the OpenColorIO, OpenEXR and OpenImageIO that ship inside Blender.

  Blender -b --factory-startup --python-exit-code 1 --python Production/effects/colorflow.py -- --out <new folder>

Writes patches.exr (light values) and compares three readings of it: OpenColorIO, FFmpeg, and Blender's own AgX picture.
Our rule: EXR stays linear Rec.709 and becomes a picture once, in one tool. Finished shots travel as tagged Rec.709 ProRes.
"""
import argparse
import json
from pathlib import Path
import subprocess
import sys

import bpy
import numpy as np
import OpenImageIO as oiio
import PyOpenColorIO as ocio

PATCHES = [(0, 0, 0), (.02, .02, .02), (.18, .18, .18), (.5, .5, .5), (1, 1, 1), (.6, .1, .05), (.1, .4, .12), (.05, .12, .6), (.35, .2, .14), (.12, .06, .04)]
SIZE = 32


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--out", required=True)
    out = Path(p.parse_args(sys.argv[sys.argv.index("--") + 1:]).out).resolve()
    out.mkdir(parents=True)
    exr = str(out / "patches.exr")
    light = np.ascontiguousarray(np.repeat(np.repeat(np.float32(PATCHES)[None], SIZE, 0), SIZE, 1))
    f = oiio.ImageOutput.create(exr)
    f.open(exr, oiio.ImageSpec(light.shape[1], SIZE, 3, "half"))
    f.write_image(light)
    f.close()
    cfg = ocio.Config.CreateFromFile(str(Path(bpy.utils.resource_path("LOCAL")) / "datafiles/colormanagement/config.ocio"))
    linear = next(n for n in ("Linear Rec.709", "lin_rec709_scene", "Linear") if cfg.getColorSpace(n))
    display = cfg.getDefaultDisplay()

    def view(name):
        im = light.copy()
        cfg.getProcessor(linear, display, name, ocio.TRANSFORM_DIR_FORWARD).getDefaultCPUProcessor().applyRGB(im)
        return im
    mid = lambda a: np.clip(a[SIZE // 2, SIZE // 2::SIZE], 0, 1)
    raw = subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-apply_trc", "iec61966_2_1", "-i", exr, "-pix_fmt", "gbrpf32le", "-f", "rawvideo", "-"],
                         capture_output=True, check=True).stdout
    g, b, r = np.frombuffer(raw, np.float32).reshape(3, SIZE, -1)
    plain = float(np.abs(mid(view("Standard")) - mid(np.stack([r, g, b], -1))).max())
    s = bpy.context.scene
    s.display_settings.display_device = display
    s.view_settings.view_transform = "AgX"
    im = bpy.data.images.load(exr)
    im.colorspace_settings.name = linear
    s.render.image_settings.file_format, s.render.image_settings.color_depth = "PNG", "16"
    im.save_render(str(out / "agx.png"), scene=s)
    agx = oiio.ImageBuf(str(out / "agx.png")).get_pixels(oiio.FLOAT)[..., :3]
    look = float(np.abs(mid(agx) - mid(view("AgX"))).max())
    print("COLOR " + json.dumps({"display": display, "OpenColorIO": ocio.GetVersion(), "OpenImageIO": oiio.VERSION_STRING,
                                 "ffmpeg_error": round(plain, 4), "blender_agx_error": round(look, 4), "pass": plain < .01 and look < .01}))


main()
