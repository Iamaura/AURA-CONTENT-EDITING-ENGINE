#!/usr/bin/env python3
"""Bend time in the picture while the song runs on untouched.

  timeplay.py echo --in shot.mov --out out.mov --mattes <folder %04d.png> [--amount 8]
  timeplay.py slit | step | freeze --in shot.mov --place world.mov --mattes <folder> --out out.mov [--amount 8] [--at 20]
  timeplay.py slit --in world.mov --out out.mov [--amount 8]      a place alone, with no artist in it

echo    earlier moments of the artist hang behind them, fading      (--amount = frames between ghosts)
slit    each row of the place comes from a different moment         (--amount = frames from top to bottom)
step    the place moves in held steps while the artist stays live   (--amount = frames each picture is held)
freeze  the place stops at --at and the artist keeps going
--place is the world WITHOUT the artist. Without it a second, frozen artist would show behind the live one.
The artist's own frames are never retimed, so lips stay with the song.
"""
import argparse
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import looks  # noqa: E402
import joins  # noqa: E402
import optics  # noqa: E402
import transition  # noqa: E402
import numpy as np  # noqa: E402


def live(im, place, mask):
    k = mask[..., None]
    return im * k + place * (1 - k)


def echo(frames, masks, n, gap=8, ghosts=3):
    im = frames[n].copy()
    for g in range(ghosts, 0, -1):
        i = n - g * gap
        if i >= 0:
            k = (masks[i] * .62 ** g)[..., None]
            im = looks.display(looks.linear(im) * (1 - k) + looks.linear(frames[i]) * k)
    return live(frames[n], im, masks[n])


def slit(world, n, span=8):
    back = np.linspace(0, span, world[0].shape[0])
    out = world[n].copy()
    for y in range(len(back)):
        t = max(0., n - back[y])
        i, f = int(t), np.float32(t % 1)
        out[y] = world[i][y] * (1 - f) + world[min(i + 1, n)][y] * f
    return out


def step(world, n, hold=4):
    return world[n // max(int(hold), 1) * max(int(hold), 1)]


def freeze(world, n, at=0):
    return world[min(n, at)]


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("kind", choices=["echo", "slit", "step", "freeze"])
    p.add_argument("--in", dest="src", required=True)
    p.add_argument("--out", required=True)
    p.add_argument("--mattes")
    p.add_argument("--place")
    p.add_argument("--amount", type=int, default=8)
    p.add_argument("--at", type=int, default=0)
    a = p.parse_args()
    if Path(a.out).exists():
        raise ValueError(f"{a.out} already exists. Use a new version number")
    if a.kind == "echo" and not a.mattes or a.kind in ("step", "freeze") and not (a.mattes and a.place) or bool(a.place) and not a.mattes:
        raise ValueError("echo needs --mattes. The others need --place and --mattes, so the artist stays live and single")
    count, w, h, fps = optics.frames_of(a.src)
    if count * w * h * 12 * (2 if a.place else 1) > 2.5e9:
        raise ValueError(f"Too long for this Mac's memory. Keep it under {int(2.5e9 / (w * h * 12 * (2 if a.place else 1)))} frames at this size")
    frames = joins.read(a.src, 0, count, (w, h), fps)
    world = joins.read(a.place, 0, count, (w, h), fps) if a.place else frames
    masks = [looks.load(Path(a.mattes) / f"{i:04d}.png", (w, h))[..., 0] for i in range(count)] if a.mattes else None
    enc = transition.encoder(a.out, w, h, str(fps))
    for n in range(count):
        if a.kind == "echo":
            im = echo(frames, masks, n, a.amount)
        else:
            im = freeze(world, n, a.at) if a.kind == "freeze" else {"slit": slit, "step": step}[a.kind](world, n, a.amount)
            im = live(frames[n], im, masks[n]) if a.place else im
        enc.stdin.write(np.uint8(np.clip(im, 0, 1) * 255 + .5).tobytes())
    enc.stdin.close()
    if enc.wait():
        raise ValueError("Could not write the movie")
    print(f"{a.out}\n{count} frames. Picture only: add the original sound in the edit")


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError) as e:
        sys.exit(f"Stopped: {e}")
