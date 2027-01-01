#!/usr/bin/env python3
"""Follow how the camera moved, so words and objects stick to the real place.

  matchmove.py track --in take.mov --out track.json [--mattes <folder %04d.png>] [--box x0,y0,x1,y1]
  matchmove.py stick --in take.mov --track track.json --art sign.png --corners x,y,x,y,x,y,x,y --out out.mov [--mattes <folder>]
  matchmove.py steady --in take.mov --track track.json --out steady.mov

track follows one flat surface (a wall, a floor, a sign; choose it with --box) and ignores the artist. Each frame gets its
position against frame 0 and a doubt in pixels. Over 1.5 pixels it will slip on screen. corners go clockwise from top left.
For a camera that walks through a room use Blender's own tracker; this tool is for surfaces.
"""
import argparse
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import looks  # noqa: E402
import joins  # noqa: E402
import optics  # noqa: E402
import transition  # noqa: E402
import cv2  # noqa: E402
import numpy as np  # noqa: E402


def follow(grays, allow):
    """Surface position of every frame against the first. grays uint8; allow: where points may be taken, per frame."""
    find = lambda g, m: cv2.goodFeaturesToTrack(g, 600, .01, 8, mask=m)
    total, out, first = np.eye(3), [(np.eye(3), 0.0)], find(grays[0], allow[0])
    for i in range(1, len(grays)):
        p = find(grays[i - 1], allow[i - 1])
        if p is None or len(p) < 12:
            raise ValueError(f"Too little detail to follow at frame {i}. Choose a surface with texture")
        q, ok, _ = cv2.calcOpticalFlowPyrLK(grays[i - 1], grays[i], p, None, winSize=(25, 25), maxLevel=4)
        r, ok2, _ = cv2.calcOpticalFlowPyrLK(grays[i], grays[i - 1], q, None, winSize=(25, 25), maxLevel=4)
        good = (ok.ravel() == 1) & (ok2.ravel() == 1) & (np.linalg.norm((p - r).reshape(-1, 2), axis=1) < .7)
        if good.sum() < 10:
            raise ValueError(f"Lost the surface at frame {i}")
        a, b = p[good].reshape(-1, 2), q[good].reshape(-1, 2)
        m, keep = cv2.findHomography(a, b, cv2.RANSAC, 1.5)
        if m is None or keep.sum() < 8:
            raise ValueError(f"Lost the surface at frame {i}")
        k = keep.ravel() == 1
        err = float(np.median(np.linalg.norm(cv2.perspectiveTransform(a[k][:, None], m)[:, 0] - b[k], axis=1)))
        total = m @ total
        total /= total[2, 2]
        if first is not None:  # look again from frame 0, so small errors do not add up
            guess = np.float32(cv2.perspectiveTransform(first, total))
            q, ok, _ = cv2.calcOpticalFlowPyrLK(grays[0], grays[i], first, guess.copy(), winSize=(25, 25), maxLevel=1, flags=cv2.OPTFLOW_USE_INITIAL_FLOW)
            near = (ok.ravel() == 1) & (np.linalg.norm((q - guess).reshape(-1, 2), axis=1) < 4)
            if near.sum() >= 25:
                m, keep = cv2.findHomography(first[near], q[near], cv2.RANSAC, 1.5)
                if m is not None and keep.sum() >= 20:
                    k = keep.ravel() == 1
                    err = float(np.median(np.linalg.norm((cv2.perspectiveTransform(first[near][k], m) - q[near][k]).reshape(-1, 2), axis=1)))
                    total = m
        out.append((total.copy(), err))
    return out


def stick(im, art, corners, m, mask=None):
    """art: float RGBA. Lit by the place's own brightness, behind the artist."""
    h, w = im.shape[:2]
    ah, aw = art.shape[:2]
    start = cv2.getPerspectiveTransform(np.float32([[0, 0], [aw, 0], [aw, ah], [0, ah]]), np.float32(corners))
    a = cv2.warpPerspective(art, m @ start, (w, h), flags=cv2.INTER_AREA)
    k = a[..., 3:] * (1 if mask is None else 1 - mask[..., None])
    lamp = np.clip(looks.blur(looks.luma(looks.linear(im)), h / 30)[..., None] * 2.2 + .12, 0, 1.4)
    return looks.display(looks.linear(im) * (1 - k) + looks.linear(a[..., :3]) * lamp * k)


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("job", choices=("track", "stick", "steady"))
    p.add_argument("--in", dest="src", required=True)
    p.add_argument("--out", required=True)
    for k in ("mattes", "box", "track", "art", "corners"):
        p.add_argument("--" + k)
    a = p.parse_args()
    if Path(a.out).exists():
        raise ValueError(f"{a.out} already exists")
    count, w, h, fps = optics.frames_of(a.src)
    matte = lambda i: looks.load(Path(a.mattes) / f"{i:04d}.png", (w, h))[..., 0] if a.mattes else None
    if a.job == "track":
        k = min(1, 960 / max(w, h))
        size = (round(w * k), round(h * k))
        gray, allow = [], []
        box = [int(float(v) * k) for v in a.box.split(",")] if a.box else [0, 0, *size]
        for n in range(0, count, 60):
            for i, f in enumerate(joins.read(a.src, n / fps, min(60, count - n), size, fps), n):
                gray.append(np.uint8(looks.luma(f) * 255))
                ok = np.zeros(size[::-1], np.uint8)
                ok[box[1]:box[3], box[0]:box[2]] = 255
                if a.mattes:
                    ok[cv2.dilate(np.uint8(cv2.resize(matte(i), size) > .05), np.ones((15, 15), np.uint8)) > 0] = 0
                allow.append(ok)
        z = np.diag([k, k, 1])
        rows = [{"matrix": (np.linalg.inv(z) @ m @ z).tolist(), "doubt_px": round(e / k, 2)} for m, e in follow(gray, allow)]
        Path(a.out).write_text(json.dumps({"size": [w, h], "fps": fps, "frames": rows}))
        worst = max(r["doubt_px"] for r in rows)
        print(f"{count} frames, worst doubt {worst} px" + (". This will slip: choose a better surface" if worst > 1.5 else ""))
        return
    if not a.track or a.job == "stick" and not (a.art and a.corners):
        raise ValueError("stick needs --track, --art and --corners. steady needs --track")
    rows = [np.array(r["matrix"]) for r in json.loads(Path(a.track).read_text())["frames"]]
    if len(rows) != count:
        raise ValueError("The track was made from a clip of a different length")
    if a.job == "stick":
        art = cv2.imread(a.art, cv2.IMREAD_UNCHANGED)
        if art is None or art.ndim < 3 or art.shape[2] != 4:
            raise ValueError("--art must be a PNG with transparency")
        art = np.float32(art[..., [2, 1, 0, 3]]) / np.iinfo(art.dtype).max
        corners = np.float32([float(v) for v in a.corners.split(",")]).reshape(4, 2)
    enc = transition.encoder(a.out, w, h, str(fps))
    for n in range(0, count, 30):
        for i, im in enumerate(joins.read(a.src, n / fps, min(30, count - n), (w, h), fps), n):
            im = stick(im, art, corners, rows[i], matte(i)) if a.job == "stick" else \
                cv2.warpPerspective(im, np.linalg.inv(rows[i]), (w, h), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
            enc.stdin.write(np.uint8(np.clip(im, 0, 1) * 255 + .5).tobytes())
    enc.stdin.close()
    if enc.wait():
        raise ValueError("Could not write the movie")
    print(a.out)


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError) as e:
        sys.exit(f"Stopped: {e}")
