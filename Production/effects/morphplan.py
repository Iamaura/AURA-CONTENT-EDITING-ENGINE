"""What a shape change will cost, how it moves through time, and what is wrong with the result. D04-02, issue #16.

Plain Python, so it runs anywhere, before anything large is allocated. morphfield.py does the work; melt.py films it.
"""
import hashlib
import json
import math

VERSION = 1  # raise it whenever the same input would give different geometry; old cache files then stop matching
# Peak bytes above Blender's own, set from morphlab.py cost on the M1 with Blender 5.3.1 and OpenVDB 13 and rounded up.
# OpenVDB fills the whole band, also outside the grid, so a wide band costs far more than the grid itself.
# Repeated runs of one job differ by tens of MB, so there is a fixed allowance too.
FIXED_MB, GRID_BYTES, BAND_BYTES, TRIANGLE_BYTES = 48, 40, 16, 260
LIMITS = {"end_cells": 2.0, "volume_off": .05, "volume_dip": .10, "speed": 3.0, "floor_cells": 1.0, "dust": 10}


def number(v):
    try:
        return type(v) in (int, float) and math.isfinite(v)
    except OverflowError:  # a whole number too long to be a real one
        return False


def plan(low, high, cell, pad, memory_mb, band=None, triangles=0):
    """The grid, and its cost. Too big is refused here. It never makes the grid coarser to fit."""
    if not (number(cell) and cell > 0 and number(pad) and pad >= 0 and number(memory_mb) and memory_mb > 0):
        raise ValueError("cell, pad and memory_mb must be real numbers above 0")
    if not all(number(float(v)) for v in (*low, *high)) or any(b <= a for a, b in zip(low, high)):
        raise ValueError("the shape has no size, or is not finite")
    if band is not None and not (type(band) is int and band >= 2):
        raise ValueError("band must be 2 whole cells or more")
    band0 = band

    def size_up(cell):
        start = [math.floor((a - pad) / cell) for a in low]  # whole cells from the world origin, so every grid lines up
        size = [math.ceil((b + pad) / cell) - s + 1 for s, b in zip(start, high)]
        cells = math.prod(size)
        band = min(band0 or max(size), max(size))
        reach = math.prod((b - a) / cell + 2 * band for a, b in zip(low, high))
        need = (cells * GRID_BYTES + reach * BAND_BYTES + triangles * TRIANGLE_BYTES) / 2 ** 20 + FIXED_MB
        out = {"low": [s * cell for s in start], "size": size, "cell": cell, "cells": cells, "band": band, "one_field_mb": round(cells * 4 / 2 ** 20, 2), "peak_mb": round(need, 1)}
        return out, need

    out, need = size_up(cell)
    if need > memory_mb:
        fits, room, widest = cell, False, max(b - a for a, b in zip(low, high))
        while not room and fits < widest:
            fits = math.ceil(fits * 1.02 * 1e4) / 1e4
            room = size_up(fits)[1] <= memory_mb
        raise ValueError(f"needs about {need:.0f} MB for {out['cells']:,} cells and a band of {out['band']}, the limit is {memory_mb:g} MB. "
                         f"Raise memory_mb, make the scene smaller"
                         + (f", or choose a cell of {fits:.4f} m yourself" if room else ", or use a lighter mesh"))
    return out


def key(**parts):
    """One name for one exact result: any change of input gives another name."""
    return hashlib.sha256(json.dumps({"version": VERSION, **parts}, sort_keys=True, allow_nan=False).encode()).hexdigest()


def settle(f, a, b, over=.07, peak=4):
    """0 to 1 with no jump in speed: eases out of rest, lands without a knock, goes a little past the end once and comes back.
    It needs 12 frames after b to come to rest."""
    if f <= a:
        return 0.0
    if f < b:
        x = (f - a) / (b - a)
        return x * x * x * (x * (6 * x - 15) + 10)
    x = (f - b) / peak
    return 1 + over * x * x * math.exp(2 * (1 - x))


def knock(clock, a, b, step=1e-4):
    """Biggest sudden change of speed at the two joins, as a share of a whole move per frame."""
    rate = lambda f, d: (clock(f + d) - clock(f)) / d
    return max(abs(rate(f, step) - rate(f, -step)) for f in (a, b))


def faults(rows, cell, ends, topology="may-change", limits=LIMITS):
    """rows: one record a frame from morphfield.measure plus step, gap, target, dust, under_floor. ends: the two shapes alone."""
    bad = []
    pieces, holes = (max(e[k] for e in ends) for k in ("pieces", "holes"))
    small, large = (f(e["volume"] for e in ends) for f in (min, max))
    fewest = pieces
    for r in rows:
        at = f"u {r['u']:.3f}"
        if not r["pieces"] or not r["volume"] > 0:
            bad.append(f"{at}: the object is gone")
            continue
        if r.get("bubbles"):
            bad.append(f"{at}: {r['bubbles']} pockets inside. Glass would show them")
        if r["open_edges"]:
            bad.append(f"{at}: {r['open_edges']} open edges, so it has no inside")
        if r["holes"] > holes:
            bad.append(f"{at}: has {r['holes']} holes, the ends have {holes} at most")
        if r["volume"] > large * (1 + limits["volume_dip"]):
            bad.append(f"{at}: swells to {r['volume'] / large:.0%} of the larger end")
        if r.get("dust", 0) and r["dust"] > limits["dust"]:
            bad.append(f"{at}: {r['dust']} specks had to be dropped")
        if r.get("under_floor", 0) > limits["floor_cells"] * cell:
            bad.append(f"{at}: sinks {r['under_floor'] / cell:.1f} cells into the floor")
        if r["pieces"] > pieces:
            bad.append(f"{at}: breaks into {r['pieces']} pieces, the ends have {pieces} at most")
        elif ends[0]["pieces"] >= ends[1]["pieces"] and r["pieces"] > fewest:
            bad.append(f"{at}: comes apart again, from {fewest} to {r['pieces']} pieces")
        fewest = min(fewest, r["pieces"])
        if r["volume"] < small * (1 - limits["volume_dip"]):
            bad.append(f"{at}: shrinks to {r['volume'] / small:.0%} of the smaller end")
        if r.get("target") and abs(r["volume"] / r["target"] - 1) > limits["volume_off"]:
            bad.append(f"{at}: volume is {r['volume'] / r['target'] - 1:+.0%} from its target")
    if topology == "fixed" and len({(r["pieces"], r["holes"]) for r in rows}) > 1:
        bad.append("the number of pieces or holes changes, and this shape was promised fixed")
    steps = [r["step"] for r in rows if r.get("step") is not None]
    if steps and sum(steps) > 0:
        mean = sorted(steps)[len(steps) // 2]  # the middle one, so several jumps cannot hide each other
        worst = max(steps)
        if worst > 2 * cell and worst > limits["speed"] * mean:
            bad.append(f"u {next(r['u'] for r in rows if r.get('step') == worst):.3f}: jumps {worst / cell:.0f} cells, the usual step is {mean / cell:.1f}")
    landed = next((i for i, r in enumerate(rows) if r["u"] == 1), len(rows) - 1)
    for name, k, end in (("first", 0, ends[0]), ("landing", landed, ends[1])):
        if (rows[k]["pieces"], rows[k]["holes"]) != (end["pieces"], end["holes"]):
            bad.append(f"the {name} frame has {rows[k]['pieces']} pieces and {rows[k]['holes']} holes, the real shape {end['pieces']} and {end['holes']}. The cell is too large, or the shape touches itself")
        gap = rows[k].get("gap")
        if gap is None:
            bad.append(f"the {name} frame was not compared with the real shape")
        elif gap > limits["end_cells"] * cell:
            bad.append(f"the {name} frame is {gap / cell:.1f} cells away from the real shape, so the swap will show")
    return bad
