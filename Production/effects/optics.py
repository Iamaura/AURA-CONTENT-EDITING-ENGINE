#!/usr/bin/env python3
"""What real glass does to a picture, and what impossible glass could do.

  optics.py lens  --in shot.mov --out out.mov [--barrel .08 --fringe 2 --falloff .35 --breathe .02]   one lens for the whole shot
  optics.py prism | mirror | ribbed | heat | tilt  --in shot.mov --out out.mov [--amount 1] [--from 10 --to 24] [--mattes <folder %04d.png>]

lens    barrel bend, colour fringe that grows to the edge, darker corners, slight size change as focus moves
prism   the picture splits into offset colours     mirror  folds along a line      ribbed  seen through fluted glass
heat    air that shakes                            tilt    only a band is sharp, so a place looks like a model
With --mattes the artist stays true: distortion bends the place, not the face. Amount rises and falls between --from and --to.
"""
import argparse
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import looks  # noqa: E402
import joins  # noqa: E402
import transition  # noqa: E402
import cv2  # noqa: E402
import numpy as np  # noqa: E402


def grid(im):
    h, w = im.shape[:2]
    y, x = np.mgrid[0:h, 0:w].astype(np.float32)
    return x, y, w, h


def take(im, x, y):
    return cv2.remap(im, np.float32(x), np.float32(y), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT_101)


def lens(im, barrel=.08, fringe=2.0, falloff=.35, breathe=0.0):
    x, y, w, h = grid(im)
    u, v = (x - w / 2) / (h / 2), (y - h / 2) / (h / 2)
    r2 = u * u + v * v
    edge = 1 + (w / h) ** 2
    k = (1 + barrel * r2) / (1 + barrel * edge) * (1 - breathe)  # corners stay filled
    out = np.dstack([take(im[..., c], u * k * (1 + s * r2) * h / 2 + w / 2, v * k * (1 + s * r2) * h / 2 + h / 2)
                     for c, s in enumerate((-fringe / h, 0, fringe / h))])
    return looks.display(looks.linear(out) * (1 - falloff * (r2 / edge) ** 1.5)[..., None])


def prism(im, a=1.0, n=0):
    x, y, w, h = grid(im)
    d = .035 * h * a
    return np.dstack([take(im[..., c], x + d * s, y + d * s * .35) for c, s in enumerate((-1, .15, 1))])


def mirror(im, a=1.0, n=0, at=.5):
    x, y, w, h = grid(im)
    line = w * at
    return im * (1 - a) + take(im, np.where(x > line, 2 * line - x, x), y) * a


def ribbed(im, a=1.0, n=0, ribs=18):
    x, y, w, h = grid(im)
    p = w / ribs
    t = np.mod(x, p) / p - .5
    return take(im, x - t * p * 2.2 * a, y) * (1 - .18 * a * (np.abs(t) * 2)[..., None] ** 4)


def heat(im, a=1.0, n=0):
    x, y, w, h = grid(im)
    rise = lambda s: looks.noise(h, w, n / 30 * 1.6, 60, s)
    f = a * h * .012 * (.35 + .65 * y / h)
    return take(im, x + f * rise(3), y + f * .5 * rise(5))


def tilt(im, a=1.0, n=0, band=.55, width=.14):
    _, y, w, h = grid(im)
    k = looks.smooth(width, width + .35, np.abs(y / h - band))[..., None] * a
    soft = looks.display(looks.blur(looks.linear(im), h / 110))
    wide = looks.display(looks.blur(looks.linear(im), h / 45))
    far = np.clip(k * 2 - 1, 0, 1)
    return im * (1 - np.clip(k * 2, 0, 1)) + (soft * (1 - far) + wide * far) * np.clip(k * 2, 0, 1)


KINDS = {"prism": prism, "mirror": mirror, "ribbed": ribbed, "heat": heat, "tilt": tilt}


def protect(was, now, mask):
    """Keep the artist as filmed inside a soft edge."""
    k = looks.blur(mask, 3)[..., None]
    return now * (1 - k) + was * k


def frames_of(path):
    import json
    import subprocess
    s = json.loads(subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-count_packets", "-show_entries",
                                   "stream=width,height,r_frame_rate,nb_read_packets:stream_side_data=rotation", "-of", "json", str(path)],
                                  capture_output=True, text=True, check=True).stdout)["streams"][0]
    turned = any(abs(int(d.get("rotation", 0))) % 180 == 90 for d in s.get("side_data_list", []))
    w, h = (s["height"], s["width"]) if turned else (s["width"], s["height"])
    a, b = map(int, s["r_frame_rate"].split("/"))
    return int(s["nb_read_packets"]), w, h, a / b


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("kind", choices=["lens", *KINDS])
    p.add_argument("--in", dest="src", required=True)
    p.add_argument("--out", required=True)
    for k, d in (("barrel", .08), ("fringe", 2.), ("falloff", .35), ("breathe", 0.), ("amount", 1.)):
        p.add_argument("--" + k, type=float, default=d)
    p.add_argument("--from", dest="a", type=int, default=0)
    p.add_argument("--to", dest="b", type=int)
    p.add_argument("--mattes")
    a = p.parse_args()
    if Path(a.out).exists():
        raise ValueError(f"{a.out} already exists. Use a new version number")
    count, w, h, fps = frames_of(a.src)
    end = a.b if a.b is not None else count - 1
    enc = transition.encoder(a.out, w, h, str(fps))
    for n in range(0, count, 30):
        for i, im in enumerate(joins.read(a.src, n / fps, min(30, count - n), (w, h), fps), n):
            if a.kind == "lens":
                out = lens(im, a.barrel, a.fringe, a.falloff, a.breathe * i / max(count - 1, 1))
            else:
                t = (i - a.a) / max(end - a.a, 1)
                k = a.amount * (np.sin(np.pi * t) if 0 <= t <= 1 else 0)
                out = KINDS[a.kind](im, k, n=i) if k > 1e-3 else im
                if a.mattes and k > 1e-3:
                    out = protect(im, out, looks.load(Path(a.mattes) / f"{i:04d}.png", (w, h))[..., 0])
            enc.stdin.write(np.uint8(np.clip(out, 0, 1) * 255 + .5).tobytes())
    enc.stdin.close()
    if enc.wait():
        raise ValueError("Could not write the movie")
    print(f"{a.out}\n{count} frames. Picture only: add the original sound in the edit")


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError) as e:
        sys.exit(f"Stopped: {e}")
