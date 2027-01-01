#!/usr/bin/env python3
"""Cut-paper collage with real edges: torn or scissor-cut pieces, white paper core, glue shadow, print texture.

  collage.py layout.json --out page.png [--frame 12]

layout.json: {"size": [1080, 1920], "paper": [.87,.84,.77], "pieces": [
  {"image": "artist.png", "mask": "m0001.png", "at": [540, 900], "height": 1200, "turn": -4, "cut": "scissors", "print": "halftone", "lift": 14,
   "enter": {"frame": 4, "from": [-900, 200]}}]}
cut: scissors (straight facets), torn (rough, wide white core) or clean. lift is how far it sits above the page in pixels.
enter slaps a piece down on that frame. Pieces stack in order. Use only pictures we own or have cleared.
"""
import argparse
import json
import math
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import looks  # noqa: E402
import cv2  # noqa: E402
import numpy as np  # noqa: E402


def cut(mask, kind, seed=1):
    """Returns the paper's shape and, inside it, where the picture is printed."""
    m = np.uint8(mask > .5)
    h, w = m.shape
    size = max(h, w)
    if kind == "clean":
        return np.float32(mask), np.float32(mask)
    pad = max(3, size // (70 if kind == "scissors" else 45))
    wide = cv2.dilate(m, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * pad + 1,) * 2))
    if kind == "scissors":
        lines, _ = cv2.findContours(wide, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
        paper = np.zeros_like(m)
        cv2.fillPoly(paper, [cv2.approxPolyDP(c, size * .006, True) for c in lines if cv2.contourArea(c) > size], 1, cv2.LINE_8)
        return looks.blur(np.float32(paper), .7), looks.blur(np.float32(paper), .7)
    if kind != "torn":
        raise ValueError("cut is scissors, torn or clean")
    rough = np.random.default_rng(seed).normal(size=(h, w)).astype(np.float32)
    coarse = size / 60
    rough = looks.blur(rough, coarse) * coarse * 3 + looks.blur(rough, 1.5) * .5
    d = cv2.distanceTransform(wide, cv2.DIST_L2, 5) - cv2.distanceTransform(1 - wide, cv2.DIST_L2, 5)
    return np.clip(d + rough * pad * .35 + .5, 0, 1), np.clip(d - pad * .7 + rough * pad * .5 + .5, 0, 1)


def halftone(im, pitch=7):
    h, w = im.shape[:2]
    y, x = np.mgrid[0:h, 0:w].astype(np.float32)
    u, v = (x + y) / pitch * math.pi / math.sqrt(2) * 1.4142, (x - y) / pitch * math.pi / math.sqrt(2) * 1.4142
    ink = 1 - looks.luma(im)
    dots = np.clip((ink * 1.15 - (.5 + .25 * (np.cos(u) + np.cos(v)))) * 5 + .5, 0, 1)[..., None]
    return np.float32([.9, .87, .8]) * (1 - dots) + np.float32([.07, .065, .07]) * dots


def piece(page, spec, here, frame):
    im = looks.load(here / spec["image"])
    mask = looks.load(here / spec["mask"], im.shape[1::-1])[..., 0] if spec.get("mask") else np.ones(im.shape[:2], np.float32)
    h, w = page.shape[:2]
    into = spec.get("enter")
    if into and frame < into["frame"]:
        return page
    k = spec["height"] / im.shape[0]
    size = (max(1, round(im.shape[1] * k)), round(spec["height"]))
    edge = round(size[1] * .05) + 4
    im = cv2.copyMakeBorder(cv2.resize(im, size, interpolation=cv2.INTER_AREA), *[edge] * 4, cv2.BORDER_REPLICATE)
    mask = cv2.copyMakeBorder(cv2.resize(mask, size, interpolation=cv2.INTER_AREA), *[edge] * 4, cv2.BORDER_CONSTANT)
    paper, ink = cut(mask, spec.get("cut", "scissors"), spec.get("seed", 1))
    art = halftone(im) if spec.get("print") == "halftone" else im
    fibre = 1 + .03 * np.random.default_rng(3).normal(size=paper.shape).astype(np.float32)[..., None]
    art = (art * ink[..., None] + .95 * (1 - ink[..., None])) * fibre
    at, lift = np.float32(spec["at"]), spec.get("lift", 10)
    if into:  # two frames in the air, a small overshoot, then flat
        t = frame - into["frame"]
        fly = max(0, 1 - t / 2)
        at = at + np.float32(into["from"]) * fly
        lift = lift * (1 + 5 * fly + .8 * math.exp(-t) * (t > 1))
    m = cv2.getRotationMatrix2D((art.shape[1] / 2, art.shape[0] / 2), spec.get("turn", 0), 1)
    m[:, 2] += at - np.float32([art.shape[1] / 2, art.shape[0] / 2])
    art = cv2.warpAffine(art, m, (w, h), borderMode=cv2.BORDER_REPLICATE)
    a = cv2.warpAffine(paper, m, (w, h))[..., None]
    near = looks.blur(np.roll(a[..., 0], (round(lift * .25), round(lift * .15)), (0, 1)), max(1, lift * .2))
    far = looks.blur(np.roll(a[..., 0], (round(lift), round(lift * .6)), (0, 1)), lift)
    lit = looks.linear(page) * (1 - .45 * near[..., None]) * (1 - .4 * far[..., None])
    return looks.display(lit * (1 - a) + looks.linear(art) * a)


def make(spec, here, frame=10 ** 6):
    w, h = spec.get("size", [1080, 1920])
    rng = np.random.default_rng(2)
    grain = looks.blur(rng.normal(size=(h, w)).astype(np.float32), 1) * .035 + looks.blur(rng.normal(size=(h, w)).astype(np.float32), 30) * .6
    page = np.clip(np.float32(spec.get("paper", [.87, .84, .77])) + grain[..., None], 0, 1)
    for p in spec["pieces"]:
        page = piece(page, p, here, frame)
    return np.clip(page, 0, 1)


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("layout")
    p.add_argument("--out", required=True)
    p.add_argument("--frame", type=int, default=10 ** 6)
    a = p.parse_args()
    if Path(a.out).exists():
        raise ValueError(f"{a.out} already exists")
    looks.save(a.out, make(json.loads(Path(a.layout).read_text()), Path(a.layout).resolve().parent, a.frame))
    print(a.out)


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, KeyError) as e:
        sys.exit(f"Stopped: {e}")
