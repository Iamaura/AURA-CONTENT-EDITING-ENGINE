#!/usr/bin/env python3
"""The empty place, rebuilt from a steady take: each pixel comes from the moments when the artist was not in front of it.

  cleanplate.py --in take.mov --mattes <folder %04d.png> --out plate.png [--every 3]

Also writes plate-guess.png: white marks what was never seen and had to be painted in. Do not show those areas sharp or large.
The camera must be locked. Steady it with matchmove.py first if it drifts.
"""
import argparse
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import looks  # noqa: E402
import joins  # noqa: E402
import optics  # noqa: E402
import cv2  # noqa: E402
import numpy as np  # noqa: E402


def rebuild(frames, masks, room=9):
    """frames float RGB, masks 0-1. Returns the plate and where it is a guess."""
    wide = np.ones((room, room), np.uint8)
    hide = np.stack([cv2.dilate(np.uint8(m > .1), wide) for m in masks]).astype(bool)
    stack = np.stack(frames)
    plate = np.ma.median(np.ma.array(stack, mask=np.repeat(hide[..., None], 3, -1)), 0)
    guess = hide.all(0)
    out = np.float32(plate.filled(0))
    if guess.any():
        out = cv2.inpaint(np.uint8(np.clip(out, 0, 1) * 255 + .5), np.uint8(guess) * 255, 7, cv2.INPAINT_TELEA).astype(np.float32) / 255 * guess[..., None] \
            + out * ~guess[..., None]
    return np.float32(out), guess


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--in", dest="src", required=True)
    p.add_argument("--mattes", required=True)
    p.add_argument("--out", required=True)
    p.add_argument("--every", type=int, default=3)
    a = p.parse_args()
    out = Path(a.out)
    if out.exists():
        raise ValueError(f"{out} already exists")
    count, w, h, fps = optics.frames_of(a.src)
    pick = list(range(0, count, a.every))
    pick = pick[::max(1, len(pick) // 40 + (len(pick) % 40 > 0))]  # at most 40 moments fit in memory
    frames = [joins.read(a.src, i / fps, 1, (w, h), fps)[0] for i in pick]
    masks = [looks.load(Path(a.mattes) / f"{i:04d}.png", (w, h))[..., 0] for i in pick]
    plate, guess = rebuild(frames, masks)
    looks.save(out, plate)
    looks.save(out.with_name(out.stem + "-guess.png"), np.repeat(np.float32(guess)[..., None], 3, -1))
    print(f"{out}\n{guess.mean():.0%} of the picture was never seen and is a guess")


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError) as e:
        sys.exit(f"Stopped: {e}")
