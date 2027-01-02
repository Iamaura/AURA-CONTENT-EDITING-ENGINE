"""One solid becomes another by way of distance fields, keeping its weight. D04-02, issue #16. Grown from melt.py.

A field holds the distance to the surface in every cell: negative inside, 0 on the surface, positive outside.
melt.py mixes two fields where they stand and reads off 0. Where the shapes do not overlap nothing is inside, so the object
vanishes halfway. Two separate remedies, each of which can be tested alone:
  align  "none"  mix the fields where they stand
         "box"   first bring both shapes into one box that travels from the first to the second, then mix
  level  "zero"  read the surface at 0
         "volume" read it at the level that holds the planned volume, which runs evenly from the first shape's to the second's

The maths needs numpy. Turning a mesh into a field and back needs Blender's own OpenVDB, so that part runs inside Blender.
A mixed field is not a true distance any more. Only its surface is used.
"""
import hashlib
import json
import os
from pathlib import Path
import sys

try:
    import numpy as np
except ImportError:  # outside Blender numpy lives with the other tools on the media drive
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
    import workspace
    sys.path.append(str(workspace.safe_local("Private/Library/Tools/python")))
    import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import morphplan  # noqa: E402

SETTINGS = {"align": ("none", "box"), "level": ("zero", "volume")}


# ---- shapes made of pure maths, for tests with a known answer ----

def points(grid):
    return np.stack(np.meshgrid(*[np.float32(grid["low"][i] + np.arange(grid["size"][i]) * grid["cell"]) for i in range(3)], indexing="ij"), -1)


def ball(p, at, r):
    return np.linalg.norm(p - np.float32(at), axis=-1) - r


def torus(p, at, big, small):
    """Stands upright like the ring in melt.py: the hole faces the lens."""
    q = p - np.float32(at)
    return np.hypot(np.hypot(q[..., 0], q[..., 2]) - big, q[..., 1]) - small


def bar(p, a, b, r):
    """A round stroke, the building block of a letter."""
    a, b = np.float32(a), np.float32(b)
    t = np.clip(((p - a) @ (b - a)) / ((b - a) @ (b - a)), 0, 1)
    return np.linalg.norm(p - a - t[..., None] * (b - a), axis=-1) - r


# ---- fields ----

def volume(f, cell, level=0.0):
    """Cells on the surface count in part, so the volume changes smoothly with the level."""
    return float(np.clip(.5 - (f - level) / cell, 0, 1).sum(dtype=np.float64)) * cell ** 3


def level_for(f, cell, want):
    """The level whose inside holds this much."""
    lo, hi = float(f.min()) - cell, float(f.max()) + cell
    if not 0 < want < volume(f, cell, hi):
        raise ValueError("this volume does not fit in the grid")
    for _ in range(40):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if volume(f, cell, mid) < want else (lo, mid)
    return (lo + hi) / 2


def check(f, size=None):
    if not np.isfinite(f).all():
        raise ValueError("the field holds values that are not numbers")
    if size is not None and list(f.shape) != list(size):
        raise ValueError(f"the field is {f.shape}, the grid is {tuple(size)}")
    if not (f < 0).any():
        raise ValueError("the field has no inside. The mesh is open, turned inside out, or thinner than a cell")
    if touches(f, 0):
        raise ValueError("the shape reaches the edge of the grid, or inside and outside are swapped")
    return f


def touches(f, level):
    """Is the surface cut off by the edge of the grid?"""
    return any(bool((np.take(f, k, axis=i) < level).any()) for i in range(3) for k in (0, -1))


def mix(a, b, u, cell, level, volumes):
    """The field between two fields, the level to read it at, and the volume it should have."""
    u = float(u)
    if not np.isfinite(u):
        raise ValueError("progress is not a number")
    w = min(max(u, 0.0), 1.0)
    f = a * np.float32(1 - w) + b * np.float32(w)
    want = volumes[0] * (1 - w) + volumes[1] * w
    return f, level_for(f, cell, want) if level == "volume" else 0.0, want


def owner(a, b, soft):
    """0 where a point belongs to the first shape, 1 to the second, by which surface is nearer."""
    return np.clip(.5 + (a - b) / (2 * soft), 0, 1)


def material(owned, u, width=.5):
    """How far each point has changed material: exactly 0 everywhere at the start, exactly 1 at the end, the second shape's share first."""
    return np.clip(float(u) * (1 + width) - width * (1 - owned), 0, 1)


# ---- meshes ----

def flat(tris, quads):
    return np.concatenate([tris.reshape(-1, 3), quads[:, [0, 1, 2]], quads[:, [0, 2, 3]]]).astype(np.int64) if len(quads) else tris.reshape(-1, 3).astype(np.int64)


def weld(p, t, near=1e-6):
    """Join points that coincide and put everything in one fixed order. Blender lists faces differently each time it starts,
    and OpenVDB's distances depend on that order in the last digits."""
    _, first, back = np.unique(np.round(p / near).astype(np.int64), axis=0, return_index=True, return_inverse=True)
    t = back.reshape(-1)[t]
    t = t[(t[:, 0] != t[:, 1]) & (t[:, 1] != t[:, 2]) & (t[:, 2] != t[:, 0])]
    turn = (t.argmin(1)[:, None] + np.arange(3)) % 3  # smallest point first, same facing
    t = np.take_along_axis(t, turn, 1)
    return p[first], t[np.lexsort(t.T[::-1])]


def names(count, t):
    """Every point of one connected piece gets the same name."""
    e = np.concatenate([t[:, [0, 1]], t[:, [1, 2]]])
    name = np.arange(count)
    while True:  # every point takes the smallest name among its neighbours until nothing changes
        was = name.copy()
        low = np.minimum(name[e[:, 0]], name[e[:, 1]])
        np.minimum.at(name, e[:, 0], low)
        np.minimum.at(name, e[:, 1], low)
        name = name[name]
        if (name == was).all():
            return name


def cones(p, t):
    c = p - p.mean(0)
    return (c[t[:, 0]] * np.cross(c[t[:, 1]], c[t[:, 2]])).sum(1) / 6


def sweep(p, t, q, least):
    """Drop loose specks and pockets smaller than `least`. Returns what stays, which points stayed, and how many were dropped."""
    f = flat(t, q)
    name = names(len(p), f)
    size = np.abs(np.bincount(name[f[:, 0]], cones(np.float64(p), f), len(p)))
    keep = size[name] >= least
    if not keep.any():
        raise ValueError("only specks are left of the object")
    gone = len(np.unique(name[~keep]))
    to = np.cumsum(keep) - 1
    return p[keep], to[t[keep[t[:, 0]]]], to[q[keep[q[:, 0]]]], keep, gone


def measure(p, t):
    """Volume, pieces, holes and faults of a triangle mesh. Numbers that do not depend on the order of its points.

    bubbles are closed pockets inside the solid: nobody sees them in metal, but glass shows them. least is the smallest piece's volume."""
    if not len(t):
        return {"volume": 0.0, "pieces": 0, "bubbles": 0, "least": 0.0, "holes": 0, "open_edges": 0, "twisted": 0, "low": None, "high": None}
    p, t = weld(np.asarray(p, np.float64), np.asarray(t, np.int64))
    part = cones(p, t)
    e = np.concatenate([t[:, [0, 1]], t[:, [1, 2]], t[:, [2, 0]]])
    _, n = np.unique(np.sort(e, 1), axis=0, return_counts=True)
    name = names(len(p), t)
    _, back = np.unique(np.sort(e, 1), axis=0, return_inverse=True)
    twisted = int((np.bincount(back.reshape(-1), np.where(e[:, 0] < e[:, 1], 1, -1)) != 0).sum())  # neighbours that face opposite ways
    used = np.unique(t)
    each = np.bincount(np.unique(name[t[:, 0]], return_inverse=True)[1], part)
    euler = len(used) - len(n) + len(t)
    return {"volume": float(part.sum()), "pieces": int((each > 0).sum()), "bubbles": int((each <= 0).sum()), "least": float(each[each > 0].min(initial=np.inf)) if (each > 0).any() else 0.0,
            "holes": int(round(len(each) - euler / 2)), "open_edges": int((n % 2).sum()), "twisted": twisted,
            "low": p.min(0).tolist(), "high": p.max(0).tolist()}


def fingerprint(p, t):
    h = hashlib.sha256(repr((p.shape, t.shape)).encode())
    h.update(np.ascontiguousarray(p, np.float32).tobytes())
    h.update(np.ascontiguousarray(t, np.int32).tobytes())
    return h.hexdigest()


# ---- between mesh and field: Blender only ----

def distance(p, t, grid, band):
    """Exact within `band` cells of the surface. Further out every cell holds the band's own width."""
    import openvdb as vdb
    x = vdb.createLinearTransform(voxelSize=grid["cell"])
    x.postTranslate([float(v) for v in grid["low"]])
    g = vdb.FloatGrid.createLevelSetFromPolygons(np.float32(p), triangles=t.astype(np.uint32), transform=x, halfWidth=float(band))
    a = np.empty(grid["size"], np.float32)
    g.copyToArray(a)
    return a


def thin(fa, fb, f, level, band, cell):
    """Did the surface pass through a cell where either distance was cut short? Then the band was too narrow to trust."""
    edge = (band - 1.5) * cell
    return bool(((np.abs(f - level) < 2 * cell) & ((np.abs(fa) > edge) | (np.abs(fb) > edge))).any())


def surface(f, grid, level):
    """Faces point outward."""
    import openvdb as vdb
    g = vdb.FloatGrid(float(np.abs(f).max()) + 1)
    g.copyFromArray(f)
    p, t, q = g.convertToPolygons(isovalue=float(level), adaptivity=0.0)
    return p * grid["cell"] + np.float32(grid["low"]), t, q


def nearest(tree, p):
    return max(tree.find_nearest(v)[3] for v in p.tolist())


def film(morph, progress):
    """Every frame worked out, measured and judged before any is filmed. progress: [(frame, u)], starting at 0."""
    from mathutils.bvhtree import BVHTree
    tree = lambda p, t: BVHTree.FromPolygons(p.tolist(), t.tolist())
    shots, rows, last, seen = {}, [], None, {}
    for f, u in progress:
        if u not in seen:
            seen[u] = morph.frame(u)
        p, t, q, share, facts = shots[f] = seen[u]
        whole = flat(t, q)
        now = tree(p, whole)
        r = {"frame": f, "u": u, **measure(p, whole), **facts, "shape": fingerprint(p, whole)[:16]}
        if last:
            r["step"] = max(nearest(last[0], p), nearest(now, last[1]))  # both ways, so a part that appears or goes counts too
        for at, shape in ((0, morph.a), (1, morph.b)):
            if u == at and not any(x["u"] == at for x in rows):
                r["gap"] = max(nearest(tree(*shape), p), nearest(now, shape[0]))
        rows.append(r)
        last = now, p
    return shots, rows, morphplan.faults(rows, morph.grid["cell"], morph.ends)


class Morph:
    """a and b are (points, triangles) in world space, metres, closed."""

    def __init__(self, a, b, align="box", level="volume", cell=.014, pad=.12, memory_mb=1024, reach=1.1, cache=None):
        for k, v in (("align", align), ("level", level)):
            if v not in SETTINGS[k]:
                raise ValueError(f"{k} is one of {', '.join(SETTINGS[k])}")
        self.align, self.level, self.cache = align, level, Path(cache) if cache else None
        self.ends = []
        shapes = []
        for name, (p, t) in (("first", a), ("second", b)):
            p = np.asarray(p, np.float32)
            if not len(t) or not np.isfinite(p).all():
                raise ValueError(f"the {name} shape is empty or not finite")
            if np.min(t) < 0 or np.max(t) >= len(p):
                raise ValueError(f"the {name} shape has faces that name missing points")
            p, t = weld(p, np.asarray(t))
            shapes.append((p, t))
            m = measure(p, t)
            if m["open_edges"]:
                raise ValueError(f"the {name} shape has {m['open_edges']} open edges, so inside and outside are unknown. Close it first (melt.solid)")
            if m["twisted"]:
                raise ValueError(f"neighbouring faces of the {name} shape point opposite ways. Close it first (melt.solid)")
            if not m["volume"] > 0:
                raise ValueError(f"the {name} shape is turned inside out")
            if m["bubbles"]:
                raise ValueError(f"part of the {name} shape is a pocket or inside out. Close it first (melt.solid)")
            self.ends.append(m)
        self.a, self.b = shapes
        self.boxes = [np.float32([p.min(0), p.max(0)]) for p, _ in (self.a, self.b)]
        far = [self.box(u) for u in (0, 1, reach)] if align == "box" else self.boxes
        self.reach = reach
        # Shapes that stay where they are can be far apart, so their distances must reach across the whole grid
        self.plan = lambda band: morphplan.plan(np.min([v[0] for v in far], 0).tolist(), np.max([v[1] for v in far], 0).tolist(), cell, pad, memory_mb, band, sum(len(t) for _, t in shapes))
        self.grid = self.plan(None if align == "none" else 16)
        self.full, self.band = max(self.grid["size"]), self.grid["band"]
        fa, fb = self.field(*self.a), self.field(*self.b)
        self.volumes = [volume(f, cell) for f in (fa, fb)]
        for name, m, v in zip(("first", "second"), self.ends, self.volumes):
            if abs(v / m["volume"] - 1) > .1:
                raise ValueError(f"the {name} shape holds {v / m['volume']:.0%} of its own volume on this grid. It overlaps itself, or is thinner than a cell")
        self.floor = min(float(p[:, 2].min()) for p, _ in shapes)
        self.still = (fa, fb) if align == "none" else None

    def box(self, u):
        return self.boxes[0] + (self.boxes[1] - self.boxes[0]) * np.float32(u)

    def moved(self, k, u):
        """Shape k stretched to fill the travelling box."""
        p, t = (self.a, self.b)[k]
        here, there = self.boxes[k], self.box(u)
        return (p - here[0]) * ((there[1] - there[0]) / np.maximum(here[1] - here[0], 1e-6)) + there[0], t

    def field(self, p, t):
        if not self.cache:
            return check(distance(p, t, self.grid, self.band), self.grid["size"])
        import openvdb as vdb
        name = morphplan.key(mesh=fingerprint(p, t), grid=[self.grid[k] for k in ("low", "size", "cell")], band=self.band,
                             numpy=np.__version__, openvdb=list(vdb.LIBRARY_VERSION))
        path = self.cache / f"{name}.npz"
        if path.exists():
            try:
                with np.load(path, allow_pickle=False) as z:
                    f, said = z["field"], str(z["sha256"])
            except Exception:  # a damaged file can fail in many ways; all of them stop the work below
                f, said = np.empty(0), None
            if hashlib.sha256(f.tobytes()).hexdigest() != said:
                raise ValueError(f"{path.name} is damaged. Remove it and run again")
            return check(f, self.grid["size"])
        f = check(distance(p, t, self.grid, self.band), self.grid["size"])
        self.cache.mkdir(parents=True, exist_ok=True)
        part = path.with_suffix(f".{os.getpid()}.part")
        with open(part, "wb") as h:
            np.savez(h, field=f, sha256=hashlib.sha256(f.tobytes()).hexdigest())
        os.replace(part, path)
        return f

    def frame(self, u):
        """(points, triangles, quads, share of the second material per point, facts) at progress u. A little past 1 overshoots."""
        if not 0 <= u <= self.reach:
            raise ValueError(f"progress {u} is outside 0 to {self.reach}")
        while True:
            fa, fb = self.still or [self.field(*self.moved(k, u)) for k in (0, 1)]
            f, level, want = mix(fa, fb, u, self.grid["cell"], self.level, self.volumes)
            if self.band >= self.full or not thin(fa, fb, f, level, self.band, self.grid["cell"]):
                break
            self.grid = self.plan(self.band * 2)  # wider is slower and never worse; it stops here if memory would run out
            self.band = self.grid["band"]
        if not (f < level).any():
            raise ValueError(f"at progress {u:.3f} nothing is left of the object. Use align box or level volume")
        if touches(f, level):
            raise ValueError(f"at progress {u:.3f} the object reaches the edge of the grid. Give it more pad")
        p, t, q = surface(f, self.grid, level)
        i = tuple(np.clip(np.rint((p - np.float32(self.grid["low"])) / self.grid["cell"]).astype(int), 0, np.array(self.grid["size"]) - 1).T)
        share = material(owner(fa[i], fb[i], 4 * self.grid["cell"]), min(u, 1))
        p, t, q, keep, dust = sweep(p, t, q, self.grid["cell"] ** 3)
        lift = max(0.0, self.floor - float(p[:, 2].min()))  # it rests on the floor; raised whole, never squashed flat
        p = p + np.float32([0, 0, lift])
        return p, t, q, share[keep], {"lift": lift, "dust": dust, "level": level, "target": want if self.level == "volume" else None, "band": self.band}
