"""What a shape change will cost, how it moves through time, and what is wrong with the result. D04-02, issue #16.

Plain Python, so it runs anywhere, before anything large is allocated. morphfield.py does the work; melt.py films it.
"""
import hashlib
import json
import math

VERSION = 1  # raise it whenever the same input would give different geometry; old cache files then stop matching
# Peak bytes above Blender's own, set from morphlab.py cost on the M1 with Blender 5.3.1 and OpenVDB 13 and rounded up.
# OpenVDB fills the whole band, also outside the grid, so a wide band costs far more than the grid itself.
GRID_BYTES, BAND_BYTES = 30, 11
LIMITS = {"end_cells": 2.0, "volume_off": .05, "volume_dip": .10, "speed": 3.0}


def number(v):
    return type(v) in (int, float) and math.isfinite(v)


def plan(low, high, cell, pad, memory_mb, band=None):
    """The grid, and its cost. Too big is refused here. It never makes the grid coarser to fit."""
    if not (number(cell) and cell > 0 and number(pad) and pad >= 0 and number(memory_mb) and memory_mb > 0):
        raise ValueError("cell, pad and memory_mb must be real numbers above 0")
    if not all(number(float(v)) for v in (*low, *high)) or any(b <= a for a, b in zip(low, high)):
        raise ValueError("the shape has no size, or is not finite")
    start = [math.floor((a - pad) / cell) for a in low]  # whole cells from the world origin, so every grid lines up
    size = [math.ceil((b + pad) / cell) - s + 1 for s, b in zip(start, high)]
    cells = math.prod(size)
    band = min(band or max(size), max(size))
    reach = math.prod((b - a) / cell + 2 * band for a, b in zip(low, high))
    need = (cells * GRID_BYTES + reach * BAND_BYTES) / 2 ** 20
    out = {"low": [s * cell for s in start], "size": size, "cell": cell, "cells": cells, "band": band, "one_field_mb": round(cells * 4 / 2 ** 20, 2), "peak_mb": round(need, 1)}
    if need > memory_mb:
        fits = cell * (need / memory_mb) ** (1 / 3) * 1.01
        raise ValueError(f"needs about {need:.0f} MB for {cells:,} cells and a band of {band}, the limit is {memory_mb:g} MB. "
                         f"Raise memory_mb, make the scene smaller, or choose a cell near {fits:.3f} m yourself")
    return out


def key(**parts):
    """One name for one exact result: any change of input gives another name."""
    return hashlib.sha256(json.dumps({"version": VERSION, **parts}, sort_keys=True, allow_nan=False).encode()).hexdigest()


def settle(f, a, b, over=.07, peak=4):
    """0 to 1 with no jump in speed: eases out of rest, lands without a knock, swells past the end once and comes back."""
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
    """rows: one record a frame from morphfield.measure plus step, edge, target. ends: the two shapes alone."""
    bad = []
    pieces = max(e["pieces"] for e in ends)
    small = min(e["volume"] for e in ends)
    for r in rows:
        at = f"u {r['u']:.3f}"
        if not r["pieces"] or not r["volume"] > 0:
            bad.append(f"{at}: the object is gone")
            continue
        if r.get("bubbles"):
            bad.append(f"{at}: {r['bubbles']} pockets inside. Glass would show them")
        if r["open_edges"]:
            bad.append(f"{at}: {r['open_edges']} open edges, so it has no inside")
        if r.get("edge"):
            bad.append(f"{at}: it is cut off by the edge of the grid")
        if r["pieces"] > pieces:
            bad.append(f"{at}: breaks into {r['pieces']} pieces, the ends have {pieces} at most")
        if r["volume"] < small * (1 - limits["volume_dip"]):
            bad.append(f"{at}: shrinks to {r['volume'] / small:.0%} of the smaller end")
        if r.get("target") and abs(r["volume"] / r["target"] - 1) > limits["volume_off"]:
            bad.append(f"{at}: volume is {r['volume'] / r['target'] - 1:+.0%} from its target")
    if topology == "fixed" and len({(r["pieces"], r["holes"]) for r in rows}) > 1:
        bad.append("the number of pieces or holes changes, and this shape was promised fixed")
    steps = [r["step"] for r in rows if r.get("step") is not None]
    if steps and sum(steps) > 0:
        mean = sum(steps) / len(steps)
        worst = max(steps)
        if worst > limits["speed"] * mean and worst > 2 * cell:
            bad.append(f"u {next(r['u'] for r in rows if r.get('step') == worst):.3f}: jumps {worst / mean:.1f} times the average step")
    for name, k in (("first", 0), ("last", -1)):
        if (rows[k]["pieces"], rows[k]["holes"]) != (ends[k]["pieces"], ends[k]["holes"]):
            bad.append(f"the {name} frame has {rows[k]['pieces']} pieces and {rows[k]['holes']} holes, the real shape {ends[k]['pieces']} and {ends[k]['holes']}. Use a smaller cell")
        gap = rows[k].get("gap")
        if gap is not None and gap > limits["end_cells"] * cell:
            bad.append(f"the {name} frame is {gap / cell:.1f} cells away from the real shape, so the swap will show")
    return bad
