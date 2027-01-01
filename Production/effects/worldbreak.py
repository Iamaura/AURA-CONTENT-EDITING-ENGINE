#!/usr/bin/env python3
"""Break one clip into another: the old shot's colours are dragged by the new shot's movement, in blocks.

  worldbreak.py --a one.mov --a-out 12.4 --b two.mov --b-in 3.0 --out break_v001.mov
      [--style both|drag|corruption] [--before 10] [--after 36] [--fps 30] [--size 1080x1920]
      [--mattes folder]   cutouts of clip B (m0000.png = first frame after the cut) keep the artist solid
      [--clock 1]         corruption pattern; try 1 to 60 and keep the best. Below 1 it turns to static

The cut lands `--before` frames in. Put the word in the clips first, so it breaks with the world.
Output is ProRes without sound: lay it over the join in Resolve and keep the original audio.
"""
import argparse
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

sys.path.insert(0, str(Path(__file__).resolve().parent))
import looks  # noqa: E402
import cv2  # noqa: E402
import numpy as np  # noqa: E402

BLENDER = "/Applications/Blender.app/Contents/MacOS/Blender"
PACK = "Private/Library/Assets/Motion-Elements/ast-github-mp-comp/v4.1.0/original/MP_Composite.blend"


def decode(path, start, count, fps, w, h):
    fit = f"fps={fps},scale={w}:{h}:force_original_aspect_ratio=increase:flags=lanczos,crop={w}:{h}"
    p = subprocess.Popen(["ffmpeg", "-nostdin", "-v", "error", "-ss", f"{max(0, start):.4f}", "-i", str(path), "-an", "-vf", fit,
                          "-frames:v", str(count), "-pix_fmt", "rgb24", "-f", "rawvideo", "-"], stdout=subprocess.PIPE)
    got = 0
    while len(data := p.stdout.read(w * h * 3)) == w * h * 3:
        got += 1
        yield np.frombuffer(data, np.uint8).reshape(h, w, 3).astype(np.float32) / 255
    if p.wait() or got != count:
        raise ValueError(f"{Path(path).name}: wanted {count} frames from {start:.2f}s, got {got}")


def corrupt(src, dst, last, clock, pace):
    pack = looks.workspace.safe_local(PACK)
    log = subprocess.run([BLENDER, "-b", "--factory-startup", "--disable-autoexec", "--python-exit-code", "1", "--python",
                          str(Path(__file__).with_name("mp_fx.py")), "--", "--lib", str(pack), "--fx", "MP_Corruption",
                          "--clock", str(clock), "--set", f"Master Speed={pace}", "--in", f"{src}/%04d.png", "--out", f"{dst}/%04d.png",
                          "--start", "0", "--end", str(last)], capture_output=True, text=True)
    if log.returncode:
        raise ValueError("Blender failed: " + log.stdout[-400:] + log.stderr[-400:])


def head(mask):
    """The top of the cutout, softly: cap, face and neck on a chest-up shot."""
    rows = np.flatnonzero((mask > .5).sum(1) > mask.shape[1] * .03)
    if not len(rows):
        return mask * 0
    top, span = rows[0], min(len(rows), mask.shape[0]) * .3
    y = np.arange(mask.shape[0], dtype=np.float32)[:, None]
    return looks.blur(mask * (1 - looks.smooth(top + span * .85, top + span * 1.1, y)), 4)


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--a", required=True)
    p.add_argument("--a-out", type=float, required=True, help="second where clip A ends")
    p.add_argument("--b", required=True)
    p.add_argument("--b-in", type=float, required=True, help="second where clip B starts")
    p.add_argument("--out", required=True)
    p.add_argument("--style", choices=("both", "drag", "corruption"), default="both")
    p.add_argument("--before", type=int, default=10)
    p.add_argument("--after", type=int, default=36)
    p.add_argument("--fps", default="30")
    p.add_argument("--size", default="1080x1920")
    p.add_argument("--drag", type=float, default=1.6)
    p.add_argument("--mattes")
    p.add_argument("--clock", type=int)
    p.add_argument("--pace", type=float, default=.15, help="how fast the pattern changes; high turns to static")
    a = p.parse_args()
    out = Path(a.out).resolve()
    if out.exists():
        raise ValueError(f"{out} already exists. Use a new version number")
    if a.before < 2 or a.after < 8:
        raise ValueError("Use at least 2 frames before and 8 after the cut")
    w, h = map(int, a.size.split("x"))
    fps = eval_rate(a.fps)
    total = a.before + a.after
    clock = a.clock if a.clock is not None else 1
    work = Path(tempfile.mkdtemp(prefix=".break-", dir=out.parent))
    try:
        (work / "in").mkdir()
        (work / "fx").mkdir()
        old = None
        for i, f in enumerate(decode(a.a, a.a_out - a.before / fps, a.before, a.fps, w, h)):
            looks.save(work / "in" / f"{i:04d}.png", f)
            old = f
        order = cv2.resize(looks.cluster((h // 16, w // 16), 8), (w, h), interpolation=cv2.INTER_NEAREST)
        heads = []
        mosh = None
        for i, f in enumerate(decode(a.b, a.b_in, a.after, a.fps, w, h)):
            keep = None
            if a.mattes:
                m = looks.load(Path(a.mattes) / f"m{i:04d}.png")[..., 0]
                solid = looks.refine(m, f)
                heads.append(head(solid) * float(looks.smooth(0, 5, i)))
                # Head stays whole; clothes and arms still break in clusters.
                keep = solid * np.maximum(heads[-1] > .5, order < .5 * looks.smooth(2, 12, i))
            if a.style != "corruption":
                if mosh is None:
                    mosh = looks.Mosh(old, f)
                f = mosh.step(f, heal=float(looks.smooth(1, a.after - 3, i)), keep=keep, drag=a.drag)
            looks.save(work / "in" / f"{a.before + i:04d}.png", f)
        if a.style != "drag":
            corrupt(work / "in", work / "fx", total - 1, clock, a.pace)
        enc = subprocess.Popen(["ffmpeg", "-nostdin", "-n", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{w}x{h}",
                                "-r", a.fps, "-i", "-", "-vf", "scale=out_color_matrix=bt709:out_range=tv,setparams=color_primaries=bt709:color_trc=bt709:colorspace=bt709,format=yuv422p10le",
                                "-c:v", "prores_ks", "-profile:v", "3", "-color_primaries", "bt709", "-color_trc", "bt709",
                                "-colorspace", "bt709", str(out)], stdin=subprocess.PIPE)
        tail = a.after * (.45 if a.style == "both" else .9)
        for i in range(total):
            f = looks.load(work / "in" / f"{i:04d}.png")
            if a.style != "drag":
                k = float(looks.smooth(-1, a.before - 1, i) * (1 - looks.smooth(a.before + 3, a.before + tail, i)))
                face = heads[i - a.before] if heads and i >= a.before else 0
                x = looks.load(work / "fx" / f"{i:04d}.png")
                f = f + (x - f) * np.float32(order < k * (1 - face))[..., None]
            enc.stdin.write(np.uint8(np.clip(f, 0, 1) * 255 + .5).tobytes())
        enc.stdin.close()
        if enc.wait():
            raise ValueError("Could not write the movie")
    finally:
        shutil.rmtree(work, ignore_errors=True)
    print(f"{out}\n{total} frames at {a.fps} fps. The cut is at frame {a.before}.")
    return 0


def eval_rate(text):
    n, _, d = text.partition("/")
    return float(n) / float(d or 1)


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (OSError, ValueError) as e:
        print(f"Stopped: {e}", file=sys.stderr)
        sys.exit(2)
