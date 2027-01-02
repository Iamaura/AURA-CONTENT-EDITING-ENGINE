#!/usr/bin/env python3
"""One description of a shot that Blender, the composite and the checks can all read the same way. D04-01, issue #16.

  scene_state.py state.json        exit 0 when sound, 1 with every fault named, 2 when it cannot be read

It describes; it never approves. An approval named here still has to exist in the director's packet.

Fixed conventions, so nobody has to guess:
  world     right-handed, Z up, metres. Matrices are 4x4 rows and act on column vectors: p' = M p
  camera    OpenCV axes: x right, y down, z forward. K = [fx, fy, cx, cy] in pixels, counted by the picture's own pixel_center
  picture   origin top left. pixel_center 0.5: the first pixel covers 0 to 1 (Blender, typeworld.py).
            pixel_center 0: the first pixel is at 0 (OpenCV, matchmove.py). Half a pixel apart, so it must be said
  time      fps and timebase are whole-number pairs. Frames run first to last, both included, as in shot.json.
            intervals count from 0 at `first`, as evolution.ledger does
  flow      pixels, pointing from the picture at `from_frame` to the picture at `to_frame`
Anything unknown is written as null with a reason under "unknown", never left out and never filled with a guess.
"""
from fractions import Fraction
import json
import math
from pathlib import Path
import re
import sys

NAME, VERSION = "aura-scene-state", 1
SPACE = {"handed": "right", "up": "+Z", "unit_m": 1, "vectors": "column"}
ID = re.compile(r"[a-z0-9][a-z0-9-]{0,63}")
SHA = re.compile(r"[0-9a-f]{64}")
IDENTITY = [[float(i == j) for j in range(4)] for i in range(4)]
FLIP = [[1.0, 0, 0, 0], [0, -1.0, 0, 0], [0, 0, -1.0, 0], [0, 0, 0, 1.0]]  # Blender camera axes to OpenCV and back


# ---- maths ----

def mul(a, b):
    return [[sum(a[i][k] * b[k][j] for k in range(len(b))) for j in range(len(b[0]))] for i in range(len(a))]


def apply(m, p):
    x = [sum(m[i][k] * v for k, v in enumerate((*p, 1))) for i in range(4)]
    return [v / x[3] for v in x[:3]]


def inverse(m):
    """General inverse. A matrix that squashes space flat has none and is refused."""
    n = len(m)
    a = [[float(v) for v in r] + [float(i == j) for j in range(n)] for i, r in enumerate(m)]
    size = max(abs(v) for r in m for v in r)
    for c in range(n):
        k = max(range(c, n), key=lambda i: abs(a[i][c]))
        if not abs(a[k][c]) > 1e-9 * size:
            raise ValueError("a matrix cannot be undone: it squashes space flat")
        a[c], a[k] = a[k], a[c]
        a[c] = [v / a[c][c] for v in a[c]]
        for i in range(n):
            if i != c:
                a[i] = [x - a[i][c] * y for x, y in zip(a[i], a[c])]
    return [r[n:] for r in a]


def rotation(q):
    w, x, y, z = (v / math.sqrt(sum(k * k for k in q)) for v in q)
    return [[1 - 2 * (y * y + z * z), 2 * (x * y - w * z), 2 * (x * z + w * y)],
            [2 * (x * y + w * z), 1 - 2 * (x * x + z * z), 2 * (y * z - w * x)],
            [2 * (x * z - w * y), 2 * (y * z + w * x), 1 - 2 * (x * x + y * y)]]


def trs(t=(0, 0, 0), q=(1, 0, 0, 0), s=(1, 1, 1)):
    """Scale, then turn, then move."""
    r = rotation(q)
    return [[r[i][j] * s[j] for j in range(3)] + [float(t[i])] for i in range(3)] + [[0.0, 0.0, 0.0, 1.0]]


def slerp(a, b, u):
    """The short way round between two turns, at a steady speed."""
    a, b = ([v / math.sqrt(sum(k * k for k in q)) for v in q] for q in (a, b))
    d = sum(x * y for x, y in zip(a, b))
    b, d = (b, d) if d >= 0 else ([-v for v in b], -d)
    if d > .9995:
        q = [x + (y - x) * u for x, y in zip(a, b)]
    else:
        o = math.acos(d)
        q = [(math.sin((1 - u) * o) * x + math.sin(u * o) * y) / math.sin(o) for x, y in zip(a, b)]
    n = math.sqrt(sum(v * v for v in q))
    return [v / n for v in q]


def normal(m, v):
    """Surface directions need the inverse transpose, or uneven scale tilts them."""
    i = inverse([r[:3] for r in m[:3]])
    out = [sum(i[k][j] * v[k] for k in range(3)) for j in range(3)]
    n = math.sqrt(sum(x * x for x in out))
    return [x / n for x in out]


def det3(m):
    return (m[0][0] * (m[1][1] * m[2][2] - m[1][2] * m[2][1]) - m[0][1] * (m[1][0] * m[2][2] - m[1][2] * m[2][0])
            + m[0][2] * (m[1][0] * m[2][1] - m[1][1] * m[2][0]))


def rigid(m):
    """Only turns and moves: no scale, no mirror."""
    r = [x[:3] for x in m[:3]]
    return det3(r) > 0 and all(abs(sum(r[i][k] * r[j][k] for k in range(3)) - (i == j)) < 1e-5 for i in range(3) for j in range(3))


def project(k, world_to_camera, p):
    """World point to (x, y, metres in front of the lens). Behind the lens there is no picture."""
    x, y, z = apply(world_to_camera, p)
    if z <= 1e-9:
        raise ValueError("the point is behind the camera")
    return k[0] * x / z + k[2], k[1] * y / z + k[3], z


def unproject(k, world_to_camera, px, py, z):
    return apply(inverse(world_to_camera), ((px - k[2]) / k[0] * z, (py - k[3]) / k[1] * z, z))


def blender_camera(matrix_world, width, height, lens=30, sensor_height=24):
    """A Blender camera with vertical fit, as rooms.py, world.py and typeworld.py use, in this contract's terms."""
    f = lens / sensor_height * height
    return [f, f, width / 2, height / 2], mul(FLIP, inverse(matrix_world))


def recentre(homography, have, want):
    """Restate a picture-to-picture matrix for the other pixel-centre rule."""
    d = want - have
    return mul(mul([[1, 0, d], [0, 1, d], [0, 0, 1]], homography), [[1, 0, -d], [0, 1, -d], [0, 0, 1]])


def recentre_k(k, have, want):
    """The same for a lens: only its centre moves."""
    return [k[0], k[1], k[2] + want - have, k[3] + want - have]


def seconds(clock, frame):
    """Exact time of a frame after the first one, from its own stamp when there is one."""
    if not clock["first"] <= frame <= clock["last"]:
        raise ValueError(f"frame {frame} is outside {clock['first']} to {clock['last']}")
    if clock["pts"] is not None:
        return (clock["pts"][frame - clock["first"]] - clock["pts"][0]) * Fraction(*clock["timebase"])
    return (frame - clock["first"]) / Fraction(*clock["fps"])


# ---- the contract ----

def number(v):
    try:
        return type(v) in (int, float) and math.isfinite(v)
    except OverflowError:
        return False


def matrix(v):
    return isinstance(v, list) and len(v) == 4 and all(isinstance(r, list) and len(r) == 4 and all(map(number, r)) for r in v)


def text(v):
    return isinstance(v, str) and bool(v.strip())


TOP = "schema version id scope source made_with space clock raster color camera materials objects layers cues intervals unknown".split()
VAGUE = {"unknown", "none", "n/a", "na", "tbd", "todo", "?", "-"}
COLOR = {"primaries": ("rec709", "rec2020", "p3-d65", "aces-ap0", "aces-ap1"), "range": ("full", "limited"),
         "transfer": ("scene-linear", "srgb", "rec709", "gamma24", "agx", "hlg", "pq", "apple-log")}
LAYER = {"matte": {"alpha": ("straight", "premultiplied"), "covers": ("foreground", "face", "core", "edge", "visible", "unknown")},
         "depth": {"measure": ("metric", "relative"), "grows": ("away", "toward")},
         "flow": {"unit": ("pixel",), "points": ("from_to",)}}


def validate(s):
    """Every fault in plain words. An empty list means consistent, not true, good or approved."""
    bad, asked = [], set()

    def need(ok, why):
        if not ok:
            bad.append(why)
        return bool(ok)

    def shape(v, keys, where):
        if not need(isinstance(v, dict), f"{where}: missing"):
            return False
        gone, extra = set(keys) - set(v), set(v) - set(keys)
        need(not gone, f"{where}: says nothing about {', '.join(sorted(gone))}")
        need(not extra, f"{where}: has unknown fields {', '.join(sorted(map(str, extra)))}")
        return not gone

    def rows(key):
        v = s.get(key)
        if not need(isinstance(v, list) and all(isinstance(x, dict) for x in v), f"{key}: must be a list of records"):
            return []
        ids = [x.get("id") for x in v]
        need(all(isinstance(i, str) and ID.fullmatch(i) for i in ids) and len({str(i) for i in ids}) == len(ids),
             f"{key}: every record needs its own simple id")
        return v

    if not isinstance(s, dict) or not shape(s, TOP, "state"):
        return bad or ["state: missing"]
    need(s["schema"] == NAME and type(s["version"]) is int and s["version"] == VERSION, f"state: this reads {NAME} version {VERSION} only")
    need(isinstance(s["id"], str) and ID.fullmatch(s["id"]), "state: needs a simple id")
    need(not isinstance(s["space"], dict) or not set(s["space"]) - set(SPACE), "space: says more than this contract can mean")
    for a, b in SPACE.items():
        need(isinstance(s["space"], dict) and s["space"].get(a) == b, f"space: {a} must be {b}. Convert first, never relabel")
    need(isinstance(s["unknown"], dict) and all(text(v) for v in s["unknown"].values()), "unknown: give a reason for each thing not known")
    gaps = s["unknown"] if isinstance(s["unknown"], dict) else {}

    def known(v, where):
        """A null is honest only when its reason is written down."""
        if v is None:
            asked.add(where)
            need(where in gaps, f"{where}: is null without a reason under unknown")
        return v is not None

    if shape(s["scope"], ("use", "reference", "rights"), "scope"):
        use = s["scope"]["use"]
        need(use in ("synthetic", "study", "production"), "scope: use is synthetic, study or production")
        need(text(s["scope"]["rights"]) and s["scope"]["rights"].strip().lower() not in VAGUE, "scope: say who owns the inputs or which licence covers them")
        ref = s["scope"]["reference"]
        need(text(ref) and ref.strip().lower() not in VAGUE or ref is None and use == "synthetic", "scope: real footage needs the approval it was given under")

    if known(s["source"], "source") and shape(s["source"], ("sha256", "first_frame"), "source"):
        need(isinstance(s["source"]["sha256"], str) and SHA.fullmatch(s["source"]["sha256"]), "source: sha256 is not a file fingerprint")
        need(type(s["source"]["first_frame"]) is int and s["source"]["first_frame"] >= 0, "source: first_frame is the frame of the file this shot starts on")
    need(isinstance(s["made_with"], dict) and s["made_with"] and all(isinstance(v, str) or number(v) for v in s["made_with"].values()),
         "made_with: name the tool and its settings")
    c, span = s["clock"], None
    if shape(c, ("fps", "timebase", "first", "last", "pts"), "clock"):
        for k in ("fps", "timebase"):
            v = c[k]
            if not need(isinstance(v, list) and len(v) == 2 and all(type(x) is int and x > 0 for x in v), f"clock: {k} must be two whole numbers, such as [30000, 1001]"):
                return bad
        if need(type(c["first"]) is int and type(c["last"]) is int and 0 <= c["first"] <= c["last"] < c["first"] + 200000, "clock: first and last must be frames in order, 200,000 at most"):
            span = (c["first"], c["last"])
            if c["pts"] is not None:
                p = c["pts"]
                if need(isinstance(p, list) and all(type(x) is int for x in p) and len(p) == span[1] - span[0] + 1, "clock: one time stamp per frame, no more and no fewer"):
                    need(all(a < b for a, b in zip(p, p[1:])), "clock: time stamps must run forward")
                    usual = Fraction(c["fps"][1] * c["timebase"][1], c["fps"][0] * c["timebase"][0])
                    need(all(abs(b - a - usual) <= usual / 2 + 1 for a, b in zip(p, p[1:])), "clock: a frame is missing or the rate changes inside the shot")
                    mean = (p[-1] - p[0]) * Fraction(*c["timebase"]) / max(len(p) - 1, 1)
                    slack = Fraction(4, 10000)  # 29.97 is not 30
                    if usual.denominator != 1:  # stamps had to be rounded: two ticks, and only when ticks are fine enough to tell
                        need(usual >= 10, "clock: the timebase is too coarse to show the stated fps")
                        slack += 2 / (usual * max(len(p) - 1, 1))
                    need(len(p) < 2 or abs(mean * Fraction(*c["fps"]) - 1) < slack, "clock: the time stamps do not run at the stated fps")
    inside = lambda f: type(f) is int and span is not None and span[0] <= f <= span[1]

    size = None
    r = s["raster"]
    if shape(r, ("width", "height", "pixel_aspect", "pixel_center", "origin"), "raster"):
        if need(all(type(r[k]) is int and 0 < r[k] <= 16384 for k in ("width", "height")), "raster: width and height must be whole pixels"):
            size = [r["width"], r["height"]]
        need(r["pixel_center"] in (0, .5) and not isinstance(r["pixel_center"], bool), "raster: pixel_center is 0.5 (Blender) or 0 (OpenCV)")
        need(r["origin"] == "top-left", "raster: origin must be top-left")
        need(r["pixel_aspect"] == [1, 1], "raster: only square pixels are supported")
    if shape(s["color"], ("primaries", "transfer", "range"), "color"):
        for k, v in s["color"].items():
            if known(v, f"color.{k}"):
                need(v in COLOR[k] if k in COLOR else True, f"color: {k} is one of {', '.join(COLOR.get(k, ()))}")

    cam = s["camera"]
    if known(cam, "camera") and shape(cam, ("k", "distortion", "poses", "doubt_px"), "camera"):
        k = cam["k"]
        if need(isinstance(k, list) and len(k) == 4 and all(map(number, k)), "camera: k must be four finite numbers"):
            need(k[0] > 0 and k[1] > 0 and abs(k[0] / k[1] - 1) < .02, "camera: focal lengths must be above 0 and alike, because pixels are square")
            need(size is None or (0 <= k[2] <= size[0] and 0 <= k[3] <= size[1]), "camera: the centre of the lens is outside the picture")
        if known(cam["distortion"], "camera.distortion"):
            need(cam["distortion"] == "none", "camera: only an undistorted picture is supported. Undistort it first")
        if known(cam["doubt_px"], "camera.doubt_px"):
            need(number(cam["doubt_px"]) and cam["doubt_px"] >= 0, "camera: doubt_px must be 0 or more")
        poses = cam["poses"]
        if need(isinstance(poses, list) and poses and all(isinstance(p, dict) and set(p) == {"frame", "world_to_camera"} for p in poses), "camera: needs a pose for each frame"):
            at = [p["frame"] for p in poses]
            need(span is None or at == list(range(span[0], span[1] + 1)), "camera: every frame needs exactly one pose, in order")
            for p in poses:
                if not matrix(p["world_to_camera"]):
                    need(False, f"camera: frame {p['frame']} is not a finite 4x4 matrix")
                elif not (p["world_to_camera"][3] == [0, 0, 0, 1] and rigid(p["world_to_camera"])):
                    need(False, f"camera: frame {p['frame']} scales or mirrors the world. Axes are probably swapped")

    mats = set()
    for m in rows("materials"):
        if shape(m, ("id", "base_color", "roughness", "metallic", "values"), f"material {m.get('id')}"):
            mats.add(str(m["id"]))
            col = m["base_color"]
            need(isinstance(col, list) and len(col) == 3 and all(number(v) and 0 <= v <= 1 for v in col), f"material {m['id']}: base_color is three numbers from 0 to 1")
            need(all(number(m[k]) and 0 <= m[k] <= 1 for k in ("roughness", "metallic")), f"material {m['id']}: roughness and metallic run from 0 to 1")
            need(m["values"] == "scene-linear", f"material {m['id']}: colour values must be scene-linear")
    things = set()
    for o in rows("objects"):
        w = f"object {o.get('id')}"
        if shape(o, ("id", "kind", "material", "to_world", "sha256", "topology", "volume", "seed"), w):
            things.add(str(o["id"]))
            need(o["kind"] in ("mesh", "word", "analytic"), f"{w}: kind is mesh, word or analytic")
            need(isinstance(o["material"], str) and o["material"] in mats, f"{w}: its material is not listed")
            if need(matrix(o["to_world"]) and o["to_world"][3] == [0, 0, 0, 1], f"{w}: to_world must be a finite 4x4 matrix"):
                try:
                    inverse(o["to_world"])
                    need(det3([x[:3] for x in o["to_world"][:3]]) > 0, f"{w}: is mirrored, which turns it inside out")
                except ValueError as e:
                    need(False, f"{w}: {e}")
            if known(o["sha256"], f"object.{o['id']}.sha256"):
                need(isinstance(o["sha256"], str) and SHA.fullmatch(o["sha256"]), f"{w}: sha256 is not a file fingerprint")
            need(o["topology"] in ("fixed", "may-change"), f"{w}: say if its topology is fixed or may-change")
            need(o["volume"] in ("keep", "follow", "free"), f"{w}: say if its volume should keep, follow or is free")
            need(type(o["seed"]) is int, f"{w}: needs a whole-number seed")

    for x in rows("layers"):
        w, kind = f"layer {x.get('id')}", x.get("kind")
        if not need(isinstance(kind, str) and kind in LAYER, f"{w}: kind is matte, depth or flow"):
            continue
        keys = ["id", "kind", "size", "frames", "pixel_center", "invalid", "confidence", *LAYER[kind], *(("step",) if kind == "flow" else ())]
        if not shape(x, keys, w):
            continue
        need(size is None or x["size"] == size, f"{w}: is {x['size']}, the picture is {size}. Resize it knowingly first")
        need(isinstance(r, dict) and x["pixel_center"] == r.get("pixel_center"), f"{w}: counts pixel centres differently from the picture")
        for k, allowed in LAYER[kind].items():
            need(x[k] in allowed, f"{w}: {k} is one of {', '.join(allowed)}")
        f = x["frames"]
        ok = need(isinstance(f, list) and len(f) == 2 and all(map(inside, f)) and f[0] <= f[1], f"{w}: covers frames outside the shot")
        full = f
        if kind == "flow" and need(type(x["step"]) is int and x["step"] != 0, f"{w}: step says how many frames ahead (+) or back (-) it points"):
            need(not ok or all(inside(v + x["step"]) for v in f), f"{w}: points to a frame outside the shot")
            full = [span[0] + max(0, -x["step"]), span[1] - max(0, x["step"])] if span else f
        elif kind != "flow":
            full = list(span or ())
        if ok and f != full:
            asked.add(f"layer.{x['id']}.frames")
            need(f"layer.{x['id']}.frames" in gaps, f"{w}: leaves frames uncovered without a reason under unknown")
        need(text(x["invalid"]), f"{w}: say how missing pixels are marked")
        if known(x["confidence"], f"layer.{x['id']}.confidence"):
            need(number(x["confidence"]) and 0 <= x["confidence"] <= 1, f"{w}: confidence runs from 0 to 1")
    for q in rows("cues"):
        w = f"cue {q.get('id')}"
        if shape(q, ("id", "kind", "frame", "moves", "checked_by"), w):
            need(q["kind"] in ("lyric", "gesture", "beat", "force", "placeholder"), f"{w}: kind is lyric, gesture, beat, force or placeholder")
            need(inside(q["frame"]), f"{w}: is outside the shot")
            need(isinstance(q["moves"], list) and q["moves"] and all(isinstance(m, str) and m in things for m in q["moves"]), f"{w}: names an object that is not in the scene")
            need(text(q["checked_by"]) or q["checked_by"] is None and q["kind"] == "placeholder", f"{w}: needs the person who checked it by ear or eye")
    if s["intervals"] is None:
        known(None, "intervals")
    elif span:
        sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
        import evolution  # the one place that knows what a planned frame must say
        try:
            evolution.ledger({"frames": span[1] - span[0] + 1, "intervals": s["intervals"]})
        except (ValueError, KeyError, TypeError) as e:
            need(False, f"intervals: {e}")
    for k in sorted(map(str, set(gaps) - asked)):
        need(False, f"unknown: {k} is given, or is not part of this")
    return bad


def read(path):
    def refuse(word):
        raise ValueError(f"{word} is not a number this can use")

    def once(pairs):
        if len({k for k, _ in pairs}) != len(pairs):
            raise ValueError("the same field is written twice")
        return dict(pairs)
    return json.loads(Path(path).read_text(encoding="utf-8"), parse_constant=refuse, object_pairs_hook=once)


def load(path):
    s = read(path)
    bad = validate(s)
    if bad:
        raise ValueError("; ".join(bad))
    return s


# ---- from what the engine already writes ----

def clock_from(times, fps, first=0):
    """av.clock gives exact fractions of a second. Keep them exact."""
    base = 1
    for t in times:
        base = math.lcm(base, Fraction(t).denominator)
    f = Fraction(fps)
    return {"fps": [f.numerator, f.denominator], "timebase": [1, base], "first": first, "last": first + len(times) - 1,
            "pts": [int(t * base) for t in times]}


def poses_from(matrices, first=0):
    """Blender camera matrices, one per frame, as poses."""
    return [{"frame": first + i, "world_to_camera": mul(FLIP, inverse(m))} for i, m in enumerate(matrices)]


def track_from(track, want):
    """A matchmove.py track, restated for this picture's pixel-centre rule. It follows a flat surface, not a camera."""
    return [{"matrix": recentre(r["matrix"], 0, want), "doubt_px": r["doubt_px"]} for r in track["frames"]]


def main():
    if len(sys.argv) != 2:
        print(__doc__)
        return 2
    try:
        bad = validate(read(sys.argv[1]))
    except (OSError, ValueError) as e:
        print(f"Stopped: {e}", file=sys.stderr)
        return 2
    print("\n".join("Fix: " + b for b in bad) or "Consistent. This is not an approval")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
