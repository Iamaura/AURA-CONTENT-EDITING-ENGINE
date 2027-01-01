#!/usr/bin/env python3
"""Put the artist inside a typeworld.py shot: between the broken world and the pieces flying past the lens.

  typeworld_comp.py shot.json --render <folder from typeworld.py> --plate <folder> --matte <folder> --out shot.mov
      [--audio take.mov --audio-at 31.4667] [--still 972 --out still.png] [--clean]

plate/%04d.png and matte/m%04d.png use the same frame numbers as the shot. --clean leaves out glow and grain,
for a shot that is finished later in Resolve. ProRes for .mov, a light review copy for .mp4.
"""
import argparse
import json
from pathlib import Path
import subprocess
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import looks  # noqa: E402
import moves  # noqa: E402
import cv2  # noqa: E402
import numpy as np  # noqa: E402

SIZE = (1080, 1920)


def rgba(path):
    im = cv2.imread(str(path), cv2.IMREAD_UNCHANGED)
    if im is None:
        raise ValueError(f"Cannot read {path}")
    top = np.iinfo(im.dtype).max
    return cv2.resize(im, SIZE, interpolation=cv2.INTER_AREA if im.shape[1] > SIZE[0] else cv2.INTER_CUBIC).astype(np.float32).clip(0, top) / top


def follow(cfg, n, im):
    """Move the flat cutout as the lens sees it: bigger when close, tilted when it rolls, always around the face."""
    c = cfg.get("camera", {})
    if not c.get("path"):
        return im
    p = moves.pose(c, n)
    if p["close"] < .999:
        raise ValueError(f"Frame {n}: close is below 1, so the cropped edge of the take would show")
    m = cv2.getRotationMatrix2D(tuple(map(float, c.get("pivot", (540, 760)))), -p["roll"], p["close"])
    return cv2.warpAffine(im, m, SIZE, flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE).clip(0, 1)


def frame(cfg, a, n):
    back = rgba(Path(a.render) / "back" / f"{n:04d}.png")[..., 2::-1]
    if a.artist:  # relief.py already put the artist in front of the moving lens
        cut = rgba(Path(a.artist) / f"{n:04d}.png")
        photo, m = cut[..., 2::-1], cut[..., 3]
    else:
        photo = looks.load(Path(a.plate) / f"{n:04d}.png")
        m = looks.refine(looks.load(Path(a.matte) / f"m{n:04d}.png")[..., 0], photo)
        photo = follow(cfg, n, looks.clean_edge(photo, m))
        m = follow(cfg, n, m)
    grade = cfg.get("performance", {})
    y = looks.luma(photo)[..., None]
    photo = np.clip(y + (photo - y) * grade.get("colour", 1.05), 0, 1) ** grade.get("gamma", 1.3)
    lit = looks.relight(photo, m, back, colour=grade.get("tint", .5), level=grade.get("level", .4), rim=grade.get("rim", .6))
    im = looks.comp(lit, back, m, wrap=.25)
    over = Path(a.render) / "front" / f"{n:04d}.png"
    if over.exists():
        f = rgba(over)
        k = f[..., 3:]
        near = looks.blur(k[..., 0], 26)[..., None] * m[..., None]  # pieces close to the artist shade them
        im = looks.display(looks.linear(im) * (1 - .35 * near) * (1 - k) + looks.linear(f[..., 2::-1]) * k)
    if not a.clean:
        # Only the place glows. Bright skin and the cap are not lamps.
        glow = looks.halation(im, grade.get("glow", .16), start=.8)
        im = im + (glow - im) * (1 - looks.blur(m, 30)[..., None])
        im = looks.grain(im, n, grade.get("grain", .014))
    return np.clip(im, 0, 1)


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("shot")
    p.add_argument("--render", required=True)
    p.add_argument("--plate", required=True)
    p.add_argument("--matte", required=True)
    p.add_argument("--artist", help="folder from relief.py; replaces the flat cutout")
    p.add_argument("--out", required=True)
    p.add_argument("--audio")
    p.add_argument("--audio-at", type=float, default=0)
    p.add_argument("--still", type=int)
    p.add_argument("--clean", action="store_true")
    a = p.parse_args()
    cfg, out = json.loads(Path(a.shot).read_text()), Path(a.out)
    if out.exists():
        raise ValueError(f"{out} already exists. Use a new version number")
    if a.still is not None:
        looks.save(out, frame(cfg, a, a.still))
        print(out)
        return 0
    c = cfg["cues"]
    count = c["end"] - c["start"] + 1
    cmd = ["ffmpeg", "-nostdin", "-n", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", "1080x1920", "-r", "30", "-i", "-"]
    if a.audio:
        cmd += ["-ss", f"{a.audio_at:.5f}", "-t", f"{count / 30:.5f}", "-i", a.audio, "-map", "0:v", "-map", "1:a"]
    video = "scale=out_color_matrix=bt709:out_range=tv,format="
    cmd += ["-vf", video.replace("format=", "setparams=color_primaries=bt709:color_trc=bt709:colorspace=bt709,format=") + "yuv422p10le", "-c:v", "prores_ks", "-profile:v", "3", "-c:a", "pcm_s16le"] if out.suffix == ".mov" else \
        ["-vf", video.replace("format=", "setparams=color_primaries=bt709:color_trc=bt709:colorspace=bt709,format=") + "yuv420p", "-c:v", "libx264", "-preset", "fast", "-crf", "16", "-c:a", "aac", "-b:a", "256k", "-movflags", "+faststart"]
    enc = subprocess.Popen(cmd + ["-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709", str(out)], stdin=subprocess.PIPE)
    for n in range(c["start"], c["end"] + 1):
        enc.stdin.write(np.uint8(frame(cfg, a, n) * 255 + .5).tobytes())
    enc.stdin.close()
    if enc.wait():
        raise ValueError("Could not write the movie")
    print(f"{out}\n{count} frames")
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (OSError, ValueError) as e:
        print(f"Stopped: {e}", file=sys.stderr)
        sys.exit(2)
