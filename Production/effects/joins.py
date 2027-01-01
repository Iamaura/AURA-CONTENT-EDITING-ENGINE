#!/usr/bin/env python3
"""Seven ways to take the artist from one world to the next, with the word built into the move.

  joins.py portal --a a.mov --a-out 12.4 --b b.mov --b-in 3.0 --word GOLD --out join.mov
      [--word-b HOME] [--frames 24] [--font fonts:anton] [--colour D9160A] [--box 90,300,990,800]
      [--mattes <folder of %04d.png, one per frame of A then B>] [--size 1080x1920] [--sheet proof.jpg]

  portal   push through the hole of a letter (A B D O P Q R); the next world is inside it
  whip     a fast pan smears both worlds and their words; the eye lands in B
  split    two worlds share the frame and one word; the line slides until B is whole
  letter   one giant letter passes the lens; the world behind it has changed
  sheet    the shot shrinks into a contact sheet, the strip slides, and we enter another frame
  open     the letters fill with liquid and the next world grows out of them
  still    the artist holds while the world behind changes on each cue (needs --mattes; --cues 6,12,16)

The word sits in the picture before the move starts, behind the artist when mattes are given, so world and word always
share one motion. Frame 0 is exactly A and the last frame is exactly B. Each move takes t from 0 to 1.
"""
import argparse
import math
from pathlib import Path
import subprocess
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import looks  # noqa: E402
import cv2  # noqa: E402
import numpy as np  # noqa: E402


def font(ref="fonts:anton"):
    import source
    a = next((x for x in source.library() if x["ref"] == ref), None)
    if not a:
        raise ValueError(f"{ref} is not in the library. Run: source.py get {ref}")
    ps = [p for p in (Path(a["root"]) / f[a["key"]] for f in a["files"]) if p.suffix.lower() in (".ttf", ".otf")]
    return next((p for p in ps if "regular" in p.name.lower()), ps[0])


def text(word, box, size, path):
    """The word stretched to fill box, as a 0-1 mask."""
    from PIL import Image, ImageDraw, ImageFont
    w, h = size
    f = ImageFont.truetype(str(path), 600)
    l, t, r, b = f.getbbox(word)
    im = Image.new("L", (r - l, b - t))
    ImageDraw.Draw(im).text((-l, -t), word, 255, font=f)
    x0, y0, x1, y1 = (round(v) for v in box)
    if x0 < 0 or y0 < 0 or x1 > w or y1 > h or x1 <= x0 or y1 <= y0:
        raise ValueError("The word's box must be inside the picture")
    out = np.zeros((h, w), np.float32)
    out[y0:y1, x0:x1] = np.asarray(im.resize((x1 - x0, y1 - y0), Image.LANCZOS), np.float32) / 255
    return out


def paint(im, word, colour, artist=None):
    """Put the word into the world: lit by it, with a soft contact shadow, behind the artist."""
    if word is None:
        return im
    h = im.shape[0]
    shade = looks.blur(np.roll(word, (h // 110, h // 160), (0, 1)), h / 120)[..., None] * .55 * (1 - word[..., None])
    place = looks.linear(im)
    lamp = .55 + .9 * looks.blur(looks.luma(place), h / 24)[..., None]
    k = word[..., None] * (1 if artist is None else 1 - artist[..., None])
    s = shade * (1 if artist is None else 1 - artist[..., None])
    return looks.display(place * (1 - s) * (1 - k) + looks.linear(np.float32(colour)) * lamp * k)


def distance(mask):
    """Signed distance to the edge in pixels, so a letter stays sharp at any size."""
    b = (mask > .5).astype(np.uint8)
    return cv2.distanceTransform(b, cv2.DIST_L2, 5) - cv2.distanceTransform(1 - b, cv2.DIST_L2, 5)


def zoom(im, k, centre, to=None, edge=cv2.BORDER_REFLECT_101):
    """Scale by k about centre, moving that point to `to`."""
    to = to or centre
    m = np.float32([[k, 0, to[0] - k * centre[0]], [0, k, to[1] - k * centre[1]]])
    return cv2.warpAffine(im, m, im.shape[1::-1], flags=cv2.INTER_LINEAR, borderMode=edge)


def hole(word):
    """The roomiest enclosed hole in the word: its mask, centre and radius."""
    empty = (word < .5).astype(np.uint8)
    n, lab, st, _ = cv2.connectedComponentsWithStats(empty, connectivity=4)
    best = None
    for i in range(1, n):
        x, y, w, h, area = st[i]
        if x == 0 or y == 0 or x + w == word.shape[1] or y + h == word.shape[0]:
            continue  # touches the frame, so it is outside the letters
        d = cv2.distanceTransform(np.pad((lab == i).astype(np.uint8), 1), cv2.DIST_L2, 5)[1:-1, 1:-1]
        r = float(d.max())
        if best is None or r > best[2]:
            cy, cx = np.unravel_index(int(d.argmax()), d.shape)
            best = ((lab == i).astype(np.float32), (float(cx), float(cy)), r)
    if best is None or best[2] < 4:
        raise ValueError("No hole to go through. Use a word with A, B, D, O, P, Q or R")
    return best


def portal(a, b, t, word, **k):
    """a already carries the word. The camera speeds up into the letter and lands."""
    h, w = a.shape[:2]
    m, c, r = hole(word)
    far = math.hypot(w, h) / 2 / r * 1.25
    e = t * t * (3 - 2 * t)
    s = far ** e
    to = (c[0] + (w / 2 - c[0]) * e, c[1] + (h / 2 - c[1]) * e)
    world = zoom(a, s, c, to)
    d = zoom(distance(m), s, c, to, cv2.BORDER_REPLICATE) * s
    inside = np.clip(d + .5, 0, 1)[..., None] * looks.smooth(0, .18, t)
    nxt = zoom(b, 1 + .35 * (1 - e), (w / 2, h / 2))
    out = world * (1 - inside) + nxt * inside
    return out if t < 1 else b


def whip(a, b, t, side=1, shutter=.5, step=1 / 24, **k):
    """One long picture: A, the two worlds mirrored into each other, B. The lens runs along it."""
    w = a.shape[1]
    if side < 0:
        return whip(a[:, ::-1], b[:, ::-1], t, 1, shutter, step)[:, ::-1]
    mix = looks.smooth(.3, .7, np.linspace(0, 1, w, dtype=np.float32))[None, :, None]
    strip = np.concatenate([a, a[:, ::-1] * (1 - mix) + b[:, ::-1] * mix, b], 1)
    at = lambda q: 2 * w * float(np.clip(q, 0, 1)) ** 3 * (np.clip(q, 0, 1) * (6 * np.clip(q, 0, 1) - 15) + 10)
    x0, x1 = at(t - shutter * step), at(t + shutter * step)
    if t <= 0 or t >= 1:
        return a if t <= 0 else b
    n = int(np.clip((x1 - x0) / 6, 1, 64))
    out = np.zeros_like(a)
    for i in range(n):
        x = x0 + (x1 - x0) * (i + .5) / n
        j = int(x)
        f = np.float32(x - j)
        j2 = min(j + 1, strip.shape[1] - w)
        out += looks.linear(strip[:, j:j + w] * (1 - f) + strip[:, j2:j2 + w] * f)
    return looks.display(out / n)


def split(a, b, t, lean=.18, hold=.35, **k):
    """B slides in, rests at the middle while both worlds play, then takes the frame."""
    h, w = a.shape[:2]
    if t <= 0 or t >= 1:
        return a if t <= 0 else b
    p = .5 - hold / 2
    q = .5 * looks.smooth(0, p, t) + .5 * looks.smooth(1 - p, 1, t)
    y, x = np.mgrid[0:h, 0:w].astype(np.float32)
    reach = w + lean * h
    line = w + lean * h / 2 - q * reach - lean * (y - h / 2)
    d = x - line
    k = np.clip(d + .5, 0, 1)[..., None]
    shade = 1 - .35 * np.exp(-np.maximum(-d, 0) / (w * .03))[..., None] * (1 - k)  # B sits just above A
    return a * shade * (1 - k) + b * k


def stem(glyph):
    """The column of a letter that is solid from top to bottom."""
    ys, xs = np.where(glyph > .5)
    g = glyph[ys.min():ys.max() + 1, xs.min():xs.max() + 1] > .5
    full = g[int(g.shape[0] * .12):int(g.shape[0] * .88)].mean(0) > .995
    run, best = 0, (0, 0)
    for i, f in enumerate(list(full) + [False]):
        if f:
            run += 1
        else:
            best = max(best, (run, i - run))
            run = 0
    if best[0] < 4:
        raise ValueError("This letter has no upright stem to hide the change. Use B D E F H I K L M N P R or T")
    return g.astype(np.float32), best[1] + best[0] / 2


def letter(a, b, t, glyph, colour=(.85, .09, .04), side=1, step=1 / 24, **k):
    """The stem hides the join: A ahead of it, B behind it."""
    h, w = a.shape[:2]
    if t <= 0 or t >= 1:
        return a if t <= 0 else b
    if side < 0:
        return letter(a[:, ::-1], b[:, ::-1], t, glyph[:, ::-1], colour, 1, step)[:, ::-1]
    g, mid = stem(glyph)
    z = 1.5 * h / g.shape[0]  # top and bottom leave the frame
    big = cv2.resize(g, None, fx=z, fy=z, interpolation=cv2.INTER_LINEAR)
    oy, gw, mid = (big.shape[0] - h) // 2, big.shape[1], mid * z
    big = big[oy:oy + h]
    run = lambda q: w + mid + 40 - q * (w + gw + 80)  # where the stem is, right to left
    ink, n = np.zeros((h, w), np.float32), 12
    for i in range(n):
        x = int(round(run(t + (i / (n - 1) - .5) * step * .5) - mid))
        l, r = max(x, 0), min(x + gw, w)
        if r > l:
            ink[:, l:r] += big[:, l - x:r - x] / n
    xs = np.arange(w, dtype=np.float32)[None, :, None]
    past = np.clip(xs - run(t) + .5, 0, 1)
    world = a * (1 - past) + b * past
    lamp = .35 + .65 * np.linspace(1, .5, h, dtype=np.float32)[:, None, None]
    k = ink[..., None]
    return looks.display(looks.linear(world) * (1 - k) + looks.linear(np.float32(colour)) * lamp * k)


def sheet(a, b, t, out_to=3.2, cells=(0, 2), **k):
    """A lens over a strip of film. a and b may also be lists, so each frame can show another moment."""
    first = a[0] if isinstance(a, (list, tuple)) else a
    last = b[0] if isinstance(b, (list, tuple)) else b
    if t <= 0 or t >= 1:
        return first if t <= 0 else last
    h, w = first.shape[:2]
    gx, gy = w * .16, h * .035  # film base around each frame
    px, py = w + gx, h + gy
    up = looks.smooth(0, .38, t) * (1 - looks.smooth(.62, 1, t))
    z = out_to ** up
    go = looks.smooth(.22, .78, t)
    cx, cy = w / 2, h / 2 + go * (cells[1] - cells[0]) * py
    y, x = np.mgrid[0:h, 0:w].astype(np.float32)
    sx, sy = (x - w / 2) * z + cx, (y - h / 2) * z + cy
    col, row = np.floor((sx + gx / 2) / px), np.floor((sy + gy / 2) / py)
    lx, ly = np.float32(sx - col * px), np.float32(sy - row * py)
    picture = (lx >= 0) & (lx < w) & (ly >= 0) & (ly < h)
    film = np.float32([.035, .022, .016])
    out = np.broadcast_to(film, first.shape).copy()
    # sprocket holes run down both edges of the film
    ex = np.where(lx < 0, lx + gx / 2, lx - w - gx / 2)
    pitch = h / 8
    hy = np.mod(sy, pitch) - pitch / 2
    punched = (np.abs(ex) < gx * .17) & (np.abs(hy) < pitch * .2) & ~picture & ((lx < 0) | (lx >= w))
    out[punched] = (.82, .8, .74)
    goal = cells[1] - cells[0]
    for c in np.unique(col).astype(int):
        for r in np.unique(row).astype(int):
            sel = picture & (col == c) & (row == r)
            if not sel.any():
                continue
            pool = b if (r >= goal and c == 0) or (r + c) % 2 and r > 0 else a
            if isinstance(pool, (list, tuple)):
                im = pool[0] if (c, r) in ((0, 0), (0, goal)) else pool[(abs(r) * 3 + abs(c)) % len(pool)]
            else:
                im = pool
            pic = cv2.remap(im, lx, ly, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE) if z < 1.3 else \
                cv2.remap(looks.blur(im, z * .35), lx, ly, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
            out[sel] = pic[sel]
    return out


def opening(a, b, t, word, n=0, **k):
    """The letters are the first openings into B."""
    if t <= 0 or t >= 1:
        return a if t <= 0 else b
    out = looks.aperture(a, b, t, n / 30, letters=word)[0]
    keep = looks.smooth(.9, 1, t)  # lands on B exactly
    return out * (1 - keep) + b * keep


def still(photo, mask, worlds, n, cues, light=.45):
    """Hard changes of place on each cue. The artist stays; the light on them changes with the place."""
    i = sum(n >= c for c in cues)
    place = worlds[min(i, len(worlds) - 1)]
    return looks.comp(looks.relight(photo, mask, place, colour=light), place, mask)


MOVES = {"portal": portal, "whip": whip, "split": split, "letter": letter, "sheet": sheet, "open": opening}


def read(path, start, count, size, fps):
    w, h = size
    cmd = ["ffmpeg", "-nostdin", "-v", "error", "-ss", f"{start:.5f}", "-i", str(path), "-frames:v", str(count), "-r", str(fps),
           "-vf", f"scale={w}:{h}:force_original_aspect_ratio=increase,crop={w}:{h}", "-pix_fmt", "rgb24", "-f", "rawvideo", "-"]
    d = subprocess.run(cmd, capture_output=True, check=True).stdout
    f = np.frombuffer(d, np.uint8).reshape(-1, h, w, 3)
    if not len(f):
        raise ValueError(f"No frames in {path} at {start}s")
    return [np.float32(f[min(i, len(f) - 1)]) / 255 for i in range(count)]


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("move", choices=[*MOVES, "still"])
    p.add_argument("--a", required=True)
    p.add_argument("--a-out", type=float, default=0, help="second where the move starts in A")
    p.add_argument("--b", action="append", required=True, help="next world; repeat for still")
    p.add_argument("--b-in", type=float, default=0)
    p.add_argument("--word", help="in world A; the letter itself for the letter move")
    p.add_argument("--word-b", help="in world B; the same box as the first word")
    p.add_argument("--font", default="fonts:anton")
    p.add_argument("--colour", default="D9160A")
    p.add_argument("--box")
    p.add_argument("--side", type=int, choices=(-1, 1), default=1)
    p.add_argument("--frames", type=int, default=24)
    p.add_argument("--fps", type=float, default=30)
    p.add_argument("--size", default="1080x1920")
    p.add_argument("--mattes")
    p.add_argument("--cues", default="")
    p.add_argument("--out", required=True)
    p.add_argument("--sheet", help="also save six frames side by side")
    a = p.parse_args()
    out = Path(a.out)
    if out.exists():
        raise ValueError(f"{out} already exists. Use a new version number")
    if out.suffix not in (".mov", ".mp4"):
        raise ValueError("Write a .mov or .mp4")
    if a.move in ("portal", "open", "letter") and not a.word:
        raise ValueError(f"{a.move} needs --word")
    if a.move == "still" and not (a.mattes and a.cues):
        raise ValueError("still needs --mattes and --cues")
    size = tuple(map(int, a.size.split("x")))
    w, h = size
    colour = [int(a.colour[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    box = [float(v) for v in a.box.split(",")] if a.box else [w * .08, h * .16, w * .92, h * .42]
    path = font(a.font)
    A = read(a.a, a.a_out, a.frames, size, a.fps)
    B = [read(x, a.b_in, a.frames, size, a.fps) for x in a.b]
    matte = lambda i: looks.load(Path(a.mattes) / f"{i:04d}.png", size)[..., 0] if a.mattes else None
    mask = text(a.word, box, size, path) if a.word and a.move != "letter" else None
    mask_b = text(a.word_b, box, size, path) if a.word_b else None
    glyph = text(a.word[0], [w * .2, h * .2, w * .8, h * .8], size, path) if a.move == "letter" else None
    cmd = ["ffmpeg", "-nostdin", "-n", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{w}x{h}", "-r", str(a.fps), "-i", "-"]
    tone = "scale=out_color_matrix=bt709:out_range=tv,format="
    cmd += ["-vf", tone.replace("format=", "setparams=color_primaries=bt709:color_trc=bt709:colorspace=bt709,format=") + "yuv422p10le", "-c:v", "prores_ks", "-profile:v", "3"] if out.suffix == ".mov" else \
        ["-vf", tone.replace("format=", "setparams=color_primaries=bt709:color_trc=bt709:colorspace=bt709,format=") + "yuv420p", "-c:v", "libx264", "-crf", "16"]
    enc = subprocess.Popen(cmd + ["-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709", str(out)], stdin=subprocess.PIPE)
    keep = {round(i * (a.frames - 1) / 5) for i in range(6)}
    proof = []
    for i in range(a.frames):
        t = i / max(a.frames - 1, 1)
        if a.move == "still":
            im = still(A[i], matte(i), [A[i]] + [x[i] for x in B], i, [int(c) for c in a.cues.split(",")])
        else:
            fa = paint(A[i], mask, colour, matte(i))
            fb = paint(B[0][i], mask_b if a.word_b else mask if a.move == "split" else None, colour)
            if a.move == "sheet":
                fa, fb = [fa] + A[::5], [fb] + B[0][::5]
            im = MOVES[a.move](fa, fb, t, word=mask, glyph=glyph, colour=colour, side=a.side, n=i, step=1 / a.frames)
        im = np.clip(im, 0, 1)
        enc.stdin.write(np.uint8(im * 255 + .5).tobytes())
        if i in keep:
            proof.append(cv2.resize(im, (w * 480 // h, 480), interpolation=cv2.INTER_AREA))
    enc.stdin.close()
    if enc.wait():
        raise ValueError("Could not write the movie")
    if a.sheet:
        looks.save(a.sheet, np.concatenate(proof, 1))
    print(f"{out}\n{a.frames} frames")
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (OSError, ValueError, subprocess.CalledProcessError) as e:
        print(f"Stopped: {e}", file=sys.stderr)
        sys.exit(2)
