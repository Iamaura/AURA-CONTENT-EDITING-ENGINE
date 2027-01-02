#!/usr/bin/env python3
"""AURA looks: make the artist belong to the world, and match a reference's colour.

As a module, frames are float32 RGB 0-1 in display space and mattes are float32 0-1.
As a command:
  looks.py film portra [--plate still.png --out sheet.jpg | --out look.cube --strength .7]
  looks.py match --ref still.png --plate ours.png --out look.cube   colour match, for Resolve or FFmpeg
  looks.py grain --out grain.mp4 --seconds 4                        our own grain plate, for Overlay
  looks.py stats still.png [...]                                    measure contrast, colour and grain

OpenCV loads from Private/Library/Tools/python on the media drive.
"""
import argparse
import math
from pathlib import Path
import subprocess
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import workspace  # noqa: E402

sys.path.append(str(workspace.safe_local("Private/Library/Tools/python")))
import cv2  # noqa: E402
import numpy as np  # noqa: E402

LUMA = np.float32([.2126, .7152, .0722])


def load(path, size=None):
    im = cv2.imread(str(path), cv2.IMREAD_COLOR)
    if im is None:
        raise ValueError(f"Cannot read image {path}")
    if size:
        im = cv2.resize(im, size, interpolation=cv2.INTER_AREA)
    return im[..., ::-1].astype(np.float32) / 255


def save(path, im):
    if not cv2.imwrite(str(path), np.uint8(np.clip(im, 0, 1)[..., ::-1] * 255 + .5)):
        raise OSError(f"Could not write {path}")


def blur(im, s):
    return cv2.GaussianBlur(im, (0, 0), s)


def luma(im):
    return im @ LUMA


def smooth(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def linear(c):
    return np.where(c <= .04045, c / 12.92, ((np.maximum(c, 0) + .055) / 1.055) ** 2.4).astype(np.float32)


def display(c):
    c = np.maximum(c, 0)
    return np.where(c <= .0031308, c * 12.92, 1.055 * c ** (1 / 2.4) - .055).astype(np.float32)


# --- cutout -------------------------------------------------------------------------------

def refine(mask, photo, radius=7, eps=4e-4):
    """Pull a matte onto the real edges in the photo (guided filter)."""
    h, w = photo.shape[:2]
    p = cv2.resize(mask, (w, h), interpolation=cv2.INTER_CUBIC).clip(0, 1)
    g = luma(photo)
    k = (2 * radius + 1,) * 2
    mg, mp = cv2.blur(g, k), cv2.blur(p, k)
    a = (cv2.blur(g * p, k) - mg * mp) / (cv2.blur(g * g, k) - mg * mg + eps)
    return smooth(.12, .9, cv2.blur(a, k) * g + cv2.blur(mp - a * mg, k)).astype(np.float32)


def clean_edge(photo, mask, s=5):
    """Replace the old background's colour in the soft edge with colour from just inside the artist."""
    core = smooth(.9, 1, mask)
    inside = blur(photo * core[..., None], s) / (blur(core, s)[..., None] + 1e-3)
    have = smooth(.02, .15, blur(core, s)) * (1 - core)
    return photo + (inside - photo) * have[..., None]


# --- light --------------------------------------------------------------------------------

def shape(mask, photo, reach=170):
    """Rough surface direction: round from the outline, detailed from the photo. Not measured depth."""
    h, w = mask.shape
    small = (w // 4, h // 4)
    m = cv2.resize(mask, small, interpolation=cv2.INTER_AREA)
    d = cv2.distanceTransform(np.uint8(m > .5), cv2.DIST_L2, 5) * 4 / reach
    dome = blur(np.sqrt(np.maximum(0, 1 - (1 - np.minimum(d, 1)) ** 2)).astype(np.float32), 5)
    lum = cv2.resize(luma(photo), small, interpolation=cv2.INTER_AREA)
    z = dome * 42 + blur(lum, 5) * 9
    nx, ny = -cv2.Sobel(z, cv2.CV_32F, 1, 0, ksize=3) / 8, -cv2.Sobel(z, cv2.CV_32F, 0, 1, ksize=3) / 8
    n = np.dstack((nx, ny, np.ones_like(nx)))
    n /= np.linalg.norm(n, axis=2, keepdims=True)
    return cv2.resize(blur(n, 1.5), (w, h), interpolation=cv2.INTER_LINEAR)


def relight(photo, mask, world, colour=.42, level=.35, rim=.8, toward=None):
    """Light the artist with the world behind them. `toward` (x, y) overrides the brightest direction."""
    h, w = mask.shape
    if not np.any(world):
        return photo.copy()  # No direction or colour can be inferred from black.
    n = shape(mask, photo)
    env = linear(blur(cv2.resize(world, (w // 20, h // 20), interpolation=cv2.INTER_AREA), 8))
    eh, ew = env.shape[:2]
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    light = cv2.remap(env, xx / 20 + n[..., 0] * ew * .55, yy / 20 + n[..., 1] * eh * .4,
                      cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    mean = float(luma(env).mean()) + 1e-4
    lum = luma(light)[..., None]
    tint = light / (lum + .02 * mean + 1e-5)
    tint /= np.maximum(luma(tint)[..., None], .25)
    if toward is None:
        l = luma(env)
        gy, gx = np.mgrid[-1:1:eh * 1j, -1:1:ew * 1j]
        toward = ((l * gx).sum() / l.sum(), (l * gy).sum() / l.sum() - .15)
    v = np.float32(toward)
    v /= max(float(np.hypot(*v)), 1e-3)
    facing = np.clip(n[..., 0] * v[0] + n[..., 1] * v[1], 0, 1)
    edge = smooth(.25, .85, np.hypot(n[..., 0], n[..., 1]))
    base = linear(photo)
    lit = base * (1 + colour * (tint.clip(0, 2.4) - 1)) * (1 + level * ((lum / mean).clip(.35, 2) - 1))
    glow = (edge * facing)[..., None] * np.minimum(light / mean, 3) * (.05 + .55 * base)
    return display(lit + rim * glow)


def stabilize_matte(plates, masks):
    """Correct isolated alpha fluctuations using two registered neighbours.

    Input is three consecutive float32 RGB plates and matching 2D alpha planes,
    all 0..1 at plate resolution. Return the middle alpha. Never cross a cut.
    """
    if len(plates) != 3 or len(masks) != 3:
        raise ValueError("Three consecutive plates and masks required")
    center = masks[1]
    if center.ndim != 2 or min(center.shape) < 48:
        raise ValueError("Expected a matte at least 48 pixels on each axis")
    for rgb, a in zip(plates, masks):
        if rgb.shape != (*center.shape, 3) or a.shape != center.shape:
            raise ValueError("Align mattes and plates before stabilizing")
        for plane in (rgb, a):
            if plane.dtype != np.float32 or not (plane.min() >= 0 and plane.max() <= 1):
                raise ValueError("Expected finite float32 planes in 0..1")

    h, w = center.shape
    size = (w // 3, h // 3)
    gray = [np.uint8(luma(cv2.resize(p, size, interpolation=cv2.INTER_AREA)) * 255)
            for p in plates]
    flow = cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_FAST)
    yy, xx = np.indices(center.shape, dtype=np.float32)

    def register(i):
        delta = cv2.resize(flow.calc(gray[1], gray[i], None), (w, h))
        x = xx + delta[..., 0] * (w / size[0])
        y = yy + delta[..., 1] * (h / size[1])
        valid = (x >= 0) & (x <= w - 1) & (y >= 0) & (y <= h - 1)
        neighbour = cv2.remap(plates[i], x, y, cv2.INTER_LINEAR)
        error = np.max(np.abs(plates[1] - neighbour), axis=2)
        return cv2.remap(masks[i], x, y, cv2.INTER_LINEAR), valid * (1 - smooth(.025, .10, error))

    left, a = register(0)
    right, b = register(2)
    # Require agreement on both sides. A one-sided reveal is not a flicker.
    trust = np.minimum(a, b) * (1 - smooth(.035, .16, np.abs(left - right)))
    correction = np.clip((left + right) * .5 - center, -.10, .10)
    return center + correction * trust * (4 * center * (1 - center))


def boundary_pass(photo, mask, world, *, clean=True, light=True, width=18):
    """Return straight RGB and alpha. Keep the opaque interior and exterior intact.

    Supply a native plate and registered float matte. Restrict borrowed light to
    a narrow inward band so changing titles cannot pump exposure across a face.
    """
    if photo.shape != world.shape or photo.shape[:2] != mask.shape or width <= 0:
        raise ValueError("Expected aligned plate, matte and world with positive band width")
    rgb, alpha = photo, mask
    if clean:
        guided = refine(mask, photo)
        mixed = 4 * mask * (1 - mask)
        # Bound erosion of faint or narrow features, even against strong texture.
        alpha = mask + mixed * np.clip(guided - mask, -.12, .12)
        inside = clean_edge(photo, mask)
        rgb = photo + (inside - photo) * mixed[..., None]
    if light:
        distance = cv2.distanceTransform(np.uint8(mask >= .99), cv2.DIST_L2, 5)
        weight = (1 - smooth(0, width, distance)) * smooth(0, .25, mask)
        lit = relight(rgb, alpha, world, colour=.19, level=.16, rim=.32)
        rgb = rgb + (lit - rgb) * weight[..., None]
    return rgb, alpha


def comp(photo, world, mask, wrap=.4, size=14):
    """Artist over world in linear light, with the world's brightness spilling over the edge."""
    a = mask[..., None]
    f, b = linear(photo), linear(world)
    spill = blur(b, size) * (blur(1 - mask, size) * mask)[..., None]
    f = 1 - (1 - f) * (1 - np.minimum(wrap * spill, 1))
    return display(f * a + b * (1 - a))


# --- water --------------------------------------------------------------------------------

def noise(h, w, t, cell=90, seed=7):
    """Smooth noise that changes evenly with time and never pops."""
    gh, gw = h // cell + 3, w // cell + 3
    r = np.random.default_rng(seed).random((2, gh, gw)).astype(np.float32)
    g = .5 + .5 * np.sin(2 * math.pi * (r[0] + t * (.35 + .5 * r[1])))
    return cv2.resize(g.astype(np.float32), (w, h), interpolation=cv2.INTER_CUBIC)


def water(frame, mask, world, on, t, width=26, bend=34, shine=1.0):
    """A wet, refracting skin of water along the artist's outline.

    `on` is a 0-1 map of where the water has reached. Keep it 0 over eyes and lips.
    """
    h, w = mask.shape
    inside = cv2.distanceTransform(np.uint8(mask > .5), cv2.DIST_L2, 5)
    outside = cv2.distanceTransform(np.uint8(mask <= .5), cv2.DIST_L2, 5)
    away = blur((outside - inside).astype(np.float32), 2)
    n1, n2 = noise(h, w, t), noise(h, w, t * 1.6, 38, 11)
    thick = np.maximum(width * (.35 + .95 * n1 + .35 * n2) * blur(on, 6), 1e-3)
    r = np.clip(1 - np.abs(away + thick * .25) / thick, 0, 1)
    bead = np.sqrt(np.maximum(0, 1 - (1 - r) ** 2)) * smooth(2, 9, thick)
    z = blur(bead * np.minimum(thick, 46), 1.6)
    gx, gy = cv2.Sobel(z, cv2.CV_32F, 1, 0, ksize=3) / 8, cv2.Sobel(z, cv2.CV_32F, 0, 1, ksize=3) / 8
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    out = np.empty_like(frame)
    for c, k in enumerate((.9, 1., 1.12)):  # red bends least, blue most
        out[..., c] = cv2.remap(frame[..., c], xx - gx * bend * k, yy - gy * bend * k,
                                cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    nz = 1 / np.sqrt(1 + 2.2 * (gx * gx + gy * gy))
    fres = (1 - nz) ** 1.5
    env = cv2.resize(world, (w // 8, h // 8), interpolation=cv2.INTER_AREA)
    sky = cv2.remap(env, xx / 8 + gx * 40, yy / 8 + gy * 40 - 20, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    hot = np.clip((-.5 * gx - .8 * gy) * 1.5 * nz + .33 * nz, 0, 1) ** 9
    a = smooth(.02, .35, bead)[..., None]
    wet = linear(out) * (1 - .25 * fres[..., None]) + linear(sky) * (1.5 * fres * shine)[..., None] \
        + (2.1 * hot * shine)[..., None] * np.float32([1, .98, .94])
    return display(linear(frame) * (1 - a) + wet * a)


# --- world changes ------------------------------------------------------------------------

def aperture(a, b, progress, t, letters=None, bend=60, seed=3):
    """World B opens inside world A through liquid holes that grow and join.

    `letters` (0-1 mask) makes a word the first opening, so type and world share one move.
    Returns the frame and the opening mask.
    """
    h, w = a.shape[:2]
    field = .6 * noise(h, w, t * .5, 420, seed) + .4 * noise(h, w, t * .8, 190, seed + 1)
    field = (field - field.min()) / (np.ptp(field) + 1e-6)
    if letters is not None:
        field = np.maximum(field * .8, blur(letters, 3) * 1.25 * min(1, progress * 8))
    edge = 1 - 1.12 * progress if letters is None else 1 - 1.05 * progress ** 1.3
    f = blur(field.astype(np.float32), 5)
    m = smooth(edge - .012, edge + .012, f)
    if progress <= 0:
        m[:] = 0
    lens = 1 - smooth(0, .16, f - edge)  # strongest bending at the lip
    gx, gy = cv2.Sobel(f, cv2.CV_32F, 1, 0, ksize=5) * 3, cv2.Sobel(f, cv2.CV_32F, 0, 1, ksize=5) * 3
    k = bend * lens * (1 - progress)
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    inside = np.dstack([cv2.remap(b[..., c], xx - gx * k * q, yy - gy * k * q, cv2.INTER_LINEAR,
                                  borderMode=cv2.BORDER_REFLECT) for c, q in enumerate((.85, 1., 1.15))])
    lip = np.exp(-((f - edge - .012) / .014) ** 2) * (progress > 0) * (1 - progress)
    phase = 10 * f + 2.5 * noise(h, w, t, 120, seed + 2)
    film = np.dstack([.5 + .5 * np.cos(2 * math.pi * (phase * q)) for q in (1., 1.18, 1.38)]).astype(np.float32)
    out = linear(a) * (1 - m[..., None]) + linear(inside) * m[..., None] + .75 * lip[..., None] * film
    return display(out), m


def cluster(shape, seed, rough=.14):
    """0-1 order in which blocks change: neighbours go together, edges stay ragged."""
    r = np.random.default_rng(seed)
    f = sum(k * cv2.resize(r.random((max(2, shape[0] // c), max(2, shape[1] // c))).astype(np.float32),
                           shape[::-1], interpolation=cv2.INTER_CUBIC) for c, k in ((22, .55), (9, .3), (4, .15)))
    f = f + rough * r.random(shape).astype(np.float32)
    return ((f.argsort(axis=None).argsort().reshape(shape) + .5) / f.size).astype(np.float32)


class Mosh:
    """The moving shot drags the old shot's colours until the new world is painted in."""

    def __init__(self, old, first):
        self.h, self.w = old.shape[:2]
        self.old = old
        self.small = (self.w // 3, self.h // 3)
        self.last = self._gray(first)
        self.flow = cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_FAST)
        self.yy, self.xx = np.mgrid[0:self.h, 0:self.w].astype(np.float32)
        self.mx, self.my = self.xx.copy(), self.yy.copy()

    def _gray(self, im):
        return np.uint8(luma(cv2.resize(im, self.small, interpolation=cv2.INTER_AREA)).clip(0, 1) * 255)

    def step(self, new, heal=0.0, keep=None, block=12, drag=1.6):
        """`heal` 0-1 lets the new shot through where it moves most. `keep` protects the face."""
        g = self._gray(new)
        v = self.flow.calc(self.last, g, None)
        self.last = g
        v = cv2.resize(v, (self.w // block, self.h // block), interpolation=cv2.INTER_AREA)
        v = cv2.resize(v, (self.w, self.h), interpolation=cv2.INTER_NEAREST) * 3 * drag
        x, y = self.xx - v[..., 0], self.yy - v[..., 1]
        self.mx = cv2.remap(self.mx, x, y, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
        self.my = cv2.remap(self.my, x, y, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
        dragged = cv2.remap(self.old, self.mx, self.my, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
        # Clusters, led by what is moving now: large clean areas with ragged block edges, not confetti.
        now = np.hypot(v[..., 0], v[..., 1])
        cells = cv2.resize(now, (self.w // block, self.h // block), interpolation=cv2.INTER_AREA)
        cells = blur(cells, 2)
        self.heat = np.maximum(getattr(self, "heat", cells * 0) * .92, cells / (np.quantile(cells, .97) + 1e-3))
        order = cluster(cells.shape, 5) - .45 * np.minimum(self.heat, 1)
        show = np.float32(order < heal * 1.5 - .47) if heal > 0 else cells * 0
        m = cv2.resize(show, (self.w, self.h), interpolation=cv2.INTER_NEAREST)
        if keep is not None:
            m = np.maximum(m, keep)
        return dragged + (new - dragged) * m[..., None]


def incise(surface, letters, sweep, progress, *, bevel=2.0):
    """Light a groove cut through RGB material along a normalized travel map.

    Surface and masks use float32 0..1. A shared travel map lets the leading
    highlight and the cut follow the same curved path as the surrounding prop.
    """
    if (surface.ndim != 3 or surface.shape[2] != 3 or letters.shape != surface.shape[:2]
            or sweep.shape != letters.shape or not 0 <= progress <= 1 or not 0 < bevel <= 32):
        raise ValueError("Expected aligned RGB, coverage and travel map with bounded progress and bevel")
    for plane in (surface, letters, sweep):
        if plane.dtype != np.float32 or not (plane.min() >= 0 and plane.max() <= 1):
            raise ValueError("Expected finite float32 arrays in 0..1")
    front = progress * 1.08 - .04 - sweep
    coverage = letters * smooth(-.04, .04, front)
    relief = blur(coverage, bevel)
    slope = cv2.Sobel(relief, cv2.CV_32F, 1, 0) + cv2.Sobel(relief, cv2.CV_32F, 0, 1)
    # Preserve local material detail in the trough, with opposite bevels catching light.
    foil = np.float32([.95, .74, .39])
    glint = 1 - smooth(0, .04, np.abs(front))
    fill = surface * .20 + foil * (.8 + .35 * glint[..., None])
    base = surface + (fill - surface) * coverage[..., None]
    return np.clip(base - (.22 * bevel * slope)[..., None], 0, 1)


def engrave(photo, size, pitch=9.0, ink=(.07, .12, .09), paper=(.84, .86, .74)):
    """Redraw a picture as banknote-style lines at any output size, so a close-up stays sharp."""
    w, h = size
    y = blur(cv2.resize(luma(photo), (w, h), interpolation=cv2.INTER_CUBIC), max(1, w / photo.shape[1] * 1.5))
    lo, hi = np.quantile(y, (.02, .98))
    dark = 1 - ((y - lo) / max(hi - lo, 1e-3)).clip(0, 1)
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    relief = blur(dark, pitch * 1.5) * pitch * 5

    def lines(angle, weight):
        d = (xx * math.sin(angle) + yy * math.cos(angle) + relief) / pitch
        wave = np.abs(d - np.round(d)) * 2
        return smooth(-1.4 / pitch, 1.4 / pitch, weight - wave)
    cover = np.maximum(lines(.18, .08 + .8 * dark), lines(-.95, (dark - .55) * 1.5))[..., None]
    return np.float32(paper) * (1 - cover) + np.float32(ink) * cover


# --- film finish ---------------------------------------------------------------------------

def halation(im, amount=.28, start=.62, size=16):
    """Red-orange glow around bright areas, as light scatters in film."""
    hot = linear(im) * smooth(start, 1, luma(im))[..., None]
    return display(linear(im) + blur(hot, size) * np.float32([1, .28, .06]) * amount
                   + blur(hot, size * 3) * np.float32([.5, .1, .02]) * amount)


def grain_field(h, w, n, size=1.25, seed=1):
    """Zero-mean grain with unit spread: soft clumps plus slight colour separation."""
    r = np.random.default_rng((seed, n))
    g = blur(r.standard_normal((h, w, 1), np.float32).repeat(3, 2), size) \
        + .35 * blur(r.standard_normal((h, w, 3), np.float32), size * 1.3)
    return (g / g.std()).astype(np.float32)


def grain(im, n, amount=.022, size=1.25):
    """Strongest in the mid-tones, light in black and white."""
    y = luma(im)[..., None]
    return im + grain_field(*im.shape[:2], n, size) * amount * (.35 + 2.6 * y * (1 - y))


# --- colour match --------------------------------------------------------------------------

M1 = np.float32([[.4122214708, .5363325363, .0514459929], [.2119034982, .6806995451, .1073969566],
                 [.0883024619, .2817188376, .6299787005]])
M2 = np.float32([[.2104542553, .793617785, -.0040720468], [1.9779984951, -2.428592205, .4505937099],
                 [.0259040371, .7827717662, -.808675766]])


def oklab(rgb):
    return np.cbrt(np.maximum(linear(rgb) @ M1.T, 0)) @ M2.T


def unoklab(lab):
    return display((lab @ np.linalg.inv(M2).T.astype(np.float32)) ** 3 @ np.linalg.inv(M1).T.astype(np.float32))


QS = np.linspace(.01, .99, 25)
BANDS = np.float32([.15, .35, .55, .75, .92])


def bands(lab):
    """Average colour and colour spread at five brightness levels, steadied by the whole frame."""
    l, ab = lab[:, 0], lab[:, 1:]
    allm, alls = ab.mean(0), ab.std(0) + .004
    m, s = [], []
    for c in BANDS:
        k = np.exp(-((l - c) / .11) ** 2)
        t = k.sum()
        trust = t / (t + .02 * len(l))
        mm = (ab * k[:, None]).sum(0) / (t + 1e-6)
        ss = np.sqrt((((ab - mm) ** 2) * k[:, None]).sum(0) / (t + 1e-6)) + .004
        m.append(allm + trust * (mm - allm))
        s.append(alls + trust * (ss - alls))
    return np.array(m), np.array(s)


def match(ref, plate, strength=.75, skin=.55):
    """Build a 33-point LUT moving our footage towards a reference still's contrast and colour.

    Takes overall tone and palette only. `skin` holds back the change on skin-like colours.
    """
    def sample(im):
        im = cv2.resize(im, (320, max(1, round(320 * im.shape[0] / im.shape[1]))), interpolation=cv2.INTER_AREA)
        lab = oklab(im).reshape(-1, 3)
        bars = luma(im).reshape(-1) > .012  # ignore letterbox bars
        return lab[bars] if bars.sum() > 2000 else lab
    a, b = sample(plate), sample(ref)
    g = np.linspace(0, 1, 33, dtype=np.float32)
    bb, gg, rr = np.meshgrid(g, g, g, indexing="ij")  # .cube order: red changes fastest
    rgb = np.stack((rr, gg, bb), -1).reshape(-1, 3)
    lab = oklab(rgb)
    qa, qb = np.quantile(a[:, 0], QS), np.quantile(b[:, 0], QS)
    x = np.linspace(0, 1, 65)
    y = np.interp(x, np.r_[0, qa, 1], np.r_[min(0, qb[0]), qb, 1])
    slope = np.clip(np.diff(y) / np.diff(x), .35, 2.2)  # no crushed or torn tones
    y = np.r_[0, np.cumsum(slope * np.diff(x))]
    y += np.median(qb) - np.interp(np.median(qa), x, y)
    y = y * np.minimum(1, x / .12)  # black stays black
    new_l = np.interp(lab[:, 0], x, np.clip(y, 0, 1))
    (ma, sa), (mb, sb) = bands(a), bands(b)
    ab = np.empty((len(lab), 2), np.float32)
    for i in range(2):
        f = lambda v: np.interp(lab[:, 0], BANDS, v[:, i])  # noqa: E731
        ab[:, i] = (lab[:, 1 + i] - f(ma)) * np.clip(f(sb) / f(sa), .5, 1.7) + f(mb)
    hue, chroma = np.arctan2(lab[:, 2], lab[:, 1]), np.hypot(lab[:, 1], lab[:, 2])
    is_skin = np.exp(-((hue - .95) / .38) ** 2) * smooth(.02, .06, chroma) * (1 - smooth(.17, .24, chroma))
    k = strength * (1 - skin * is_skin)
    ends = smooth(0, .12, lab[:, 0]) * (1 - .6 * smooth(.93, 1, lab[:, 0]))  # neutral black, near-neutral white
    out = np.column_stack((lab[:, 0] + strength * (new_l - lab[:, 0]), lab[:, 1:] + (k * ends)[:, None] * (ab - lab[:, 1:])))
    return np.clip(unoklab(out.astype(np.float32)), 0, 1).reshape(33, 33, 33, 3)


def write_cube(path, table, title):
    with Path(path).open("x", encoding="ascii") as f:
        f.write(f'TITLE "{title}"\nLUT_3D_SIZE 33\n')
        np.savetxt(f, table.reshape(-1, 3), fmt="%.6f")


def hald_to_cube(path, n=33):
    """Turn a HaldCLUT picture into a table any editor can read."""
    im = load(path)
    size = round((im.shape[0] * im.shape[1]) ** (1 / 3))
    if size ** 3 != im.shape[0] * im.shape[1]:
        raise ValueError(f"{path} is not a HaldCLUT")
    t = im.reshape(size, size, size, 3)
    for axis in range(3):
        x = np.linspace(0, size - 1, n)
        i = np.minimum(x.astype(int), size - 2)
        f = np.float32(x - i).reshape([-1 if k == axis else 1 for k in range(4)])
        t = np.take(t, i, axis) * (1 - f) + np.take(t, i + 1, axis) * f
    return t


def label(im, text, size=.38):
    """Write a name on a small proof picture."""
    t = np.ascontiguousarray(np.uint8(np.clip(im, 0, 1) * 255 + .5))
    for c, w in (((0, 0, 0), 3), ((255, 255, 255), 1)):
        cv2.putText(t, text, (5, 17), cv2.FONT_HERSHEY_SIMPLEX, size, c, w, cv2.LINE_AA)
    return t.astype(np.float32) / 255


FILM = "Private/Library/Assets/Looks/ast-rawtherapee-film-simulation/2015-09-20/original"


def film(word=""):
    """Film-stock looks we hold (RawTherapee collection, CC BY-SA 4.0: credit it if the look files are shared)."""
    found = (f for f in workspace.safe_local(FILM).rglob("*.png") if not f.name.startswith("._") and "identity" not in f.name.lower())
    return sorted(f for f in found if word.lower() in f.stem.lower())


def use_table(im, t):
    """Apply a colour table made by match() or hald_to_cube(), blending between its steps."""
    n = t.shape[0] - 1
    x = np.clip(im, 0, 1) * n
    i = np.minimum(x.astype(int), n - 1)
    f = np.float32(x - i)
    out = np.zeros_like(im)
    for c in range(8):
        r, g, b = c & 1, c >> 1 & 1, c >> 2 & 1
        w = np.prod([f[..., k] if on else 1 - f[..., k] for k, on in enumerate((r, g, b))], axis=0)
        out += w[..., None] * t[i[..., 2] + b, i[..., 1] + g, i[..., 0] + r]
    return out


def fog(im, depth, colour=(.45, .5, .6), amount=.8, near=.45):
    """Haze that thickens with distance. depth: 1 near, 0 far, from depth.swift."""
    k = amount * (1 - smooth(0, near, depth))[..., None]
    return display(linear(im) * (1 - k) + linear(np.float32(colour)) * k)


def focus(im, depth, at=.6, width=.12, size=14):
    """Throw the background out of focus. at: the sharp distance, 1 near to 0 far.

    Blurs only what is out of focus, so sharp skin does not glow into the background. Blurring something
    near the lens still leaves it a hard outline; do that in Blender or on set.
    """
    lin, far = linear(im), np.clip((np.abs(depth - at) - width) / .35, 0, 1)
    free = smooth(.02, .2, cv2.erode(far, np.ones((5, 5), np.uint8)))[..., None] + 1e-4
    out = lin
    for lo, s in ((0, size * .3), (.33, size * .65), (.66, size)):
        soft = blur(lin * free, s) / np.maximum(blur(np.repeat(free, 3, 2), s), 1e-4)
        k = smooth(lo, lo + .33, far)[..., None]
        out = out * (1 - k) + soft * k
    return display(out)


def stats(im):
    lab = oklab(im)
    y = luma(im)
    fine = y - blur(y, 2)
    flat = np.abs(blur(y, 2) - blur(y, 8)) < .01
    q = np.quantile(y, (.02, .5, .98))
    return dict(black=q[0], middle=q[1], white=q[2], colour=np.hypot(lab[..., 1], lab[..., 2]).mean(),
                warm=lab[..., 2].mean(), grain=float(fine[flat].std()) if flat.sum() > 500 else float("nan"))


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    s = p.add_subparsers(dest="cmd", required=True)
    m = s.add_parser("match")
    m.add_argument("--ref", required=True)
    m.add_argument("--plate", required=True)
    m.add_argument("--out", required=True)
    m.add_argument("--strength", type=float, default=.75)
    m.add_argument("--skin", type=float, default=.55, help="0 changes skin fully, 1 leaves it alone")
    g = s.add_parser("grain")
    g.add_argument("--out", required=True)
    g.add_argument("--seconds", type=float, default=4)
    g.add_argument("--size", type=float, default=1.25)
    fl = s.add_parser("film")
    fl.add_argument("word", nargs="?", default="")
    fl.add_argument("--plate", help="try the looks on this still")
    fl.add_argument("--out", help="sheet.jpg to compare up to 24 looks, or look.cube for the first one found")
    fl.add_argument("--strength", type=float, default=1)
    st = s.add_parser("stats")
    st.add_argument("image", nargs="+")
    a = p.parse_args()
    if a.cmd == "match":
        write_cube(a.out, match(load(a.ref), load(a.plate), a.strength, a.skin), Path(a.out).stem[:60])
        print(a.out)
    elif a.cmd == "film":
        found = film(a.word)
        if not found:
            raise ValueError(f"No film look matches {a.word!r}")
        if not a.out:
            print("\n".join(f.stem for f in found))
        elif a.out.endswith(".cube"):
            exact = next((f for f in found if f.stem.lower() == a.word.lower()), found[0])
            t, g = hald_to_cube(exact), np.linspace(0, 1, 33, dtype=np.float32)
            b, gr, r = np.meshgrid(g, g, g, indexing="ij")
            write_cube(a.out, np.stack([r, gr, b], -1) * (1 - a.strength) + t * a.strength, exact.stem[:60])
            print(a.out, "from", exact.stem)
        else:
            if not a.plate:
                raise ValueError("A comparison sheet needs --plate")
            im, tiles = load(a.plate, (216, 384)), []
            for f in found[:24]:
                tiles.append(label(use_table(im, hald_to_cube(f)), f.stem[:30]))
            cols = min(8, len(tiles))
            tiles += [im * 0] * (-len(tiles) % cols)
            save(a.out, np.vstack([np.hstack(tiles[i:i + cols]) for i in range(0, len(tiles), cols)]))
            print(a.out)
    elif a.cmd == "grain":
        r = subprocess.Popen(["ffmpeg", "-nostdin", "-n", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", "1080x1920",
                              "-r", "30", "-i", "-", "-c:v", "libx264", "-preset", "fast", "-crf", "14", "-pix_fmt", "yuv420p",
                              "-movflags", "+faststart", a.out], stdin=subprocess.PIPE)
        for n in range(round(a.seconds * 30)):
            r.stdin.write(np.uint8(np.clip(.5 + .09 * grain_field(1920, 1080, n, a.size), 0, 1) * 255).tobytes())
        r.stdin.close()
        if r.wait():
            return 1
        print(a.out)
    else:
        for path in a.image:
            print(Path(path).name, {k: round(float(v), 4) for k, v in stats(load(path)).items()})
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (OSError, ValueError) as e:
        print(f"Stopped: {e}", file=sys.stderr)
        sys.exit(2)
