#!/usr/bin/env python3
"""A camera move with a reason, for a performance filmed standing still. Plain maths, so Blender and the composite agree.

  moves.py shot.json          print the move and say what is wrong with it

In shot.json: "camera": {..., "pivot": [520, 760], "breath": 0.15, "path": [
   {"at": 944, "close": 1.35, "why": "start on the thought"},
   {"at": 971, "close": 1.0, "arc": 0, "why": "pull back: the word is bigger than the artist"},
   {"at": 992, "close": 1.1, "arc": 9, "rise": -4, "why": "swing low: the new word towers"}]}

The camera turns around `pivot`, a point on the artist (the face) in the picture, so the face never drifts.
  close   artist size against the original take. 1 is as filmed. Below 1 would show where the take was cropped
  arc     degrees around the artist, right is positive. The world slides behind; stay within 12 with real footage, then use double.py
  rise    degrees up, or down when negative. Low makes a word tower
  roll    tilt in degrees
Add "hold": true to let the camera settle on a key. Otherwise it passes through without stopping.
"""
import json
import math
from pathlib import Path
import sys

KINDS = {"close": 1.0, "arc": 0.0, "rise": 0.0, "roll": 0.0}
LIMIT = {"arc": 12, "rise": 12, "roll": 8, "close": 1.9}


def curve(keys, f):
    """Smooth through every key without overshoot (monotone cubic). keys: [(frame, value, hold)]."""
    if f <= keys[0][0]:
        return keys[0][1]
    if f >= keys[-1][0]:
        return keys[-1][1]
    n = len(keys)
    d = [(keys[i + 1][1] - keys[i][1]) / (keys[i + 1][0] - keys[i][0]) for i in range(n - 1)]
    m = [0.0] * n  # first and last key settle
    for i in range(1, n - 1):
        if not keys[i][2] and d[i - 1] * d[i] > 0:
            m[i] = 2 * d[i - 1] * d[i] / (d[i - 1] + d[i])
    i = max(j for j in range(n - 1) if keys[j][0] <= f)
    h = keys[i + 1][0] - keys[i][0]
    t = (f - keys[i][0]) / h
    return ((2 * t ** 3 - 3 * t * t + 1) * keys[i][1] + (t ** 3 - 2 * t * t + t) * h * m[i]
            + (3 * t * t - 2 * t ** 3) * keys[i + 1][1] + (t ** 3 - t * t) * h * m[i + 1])


def pose(camera, f):
    """{close, arc, rise, roll} at this frame."""
    path = camera.get("path") or [{"at": 0}]
    out = {k: curve([(p["at"], float(p.get(k, v)), p.get("hold", False)) for p in path], f) for k, v in KINDS.items()}
    b = camera.get("breath", 0)  # an operator's hand: slow, small, never a repeating shake
    out["arc"] += b * (math.sin(f * .117) + .6 * math.sin(f * .271 + 1))
    out["rise"] += b * .7 * (math.sin(f * .149 + 2) + .6 * math.sin(f * .233))
    return out


def faults(cfg):
    """What would spoil this move."""
    c, q = cfg.get("camera", {}), cfg["cues"]
    path, bad = c.get("path"), []
    if not path:
        return ["No camera path. A stand-still take needs a move, or a written reason to stay locked"]
    at = [p["at"] for p in path]
    if at != sorted(set(at)):
        return ["Camera keys must be in order, one per frame"]
    for p in path:
        if not p.get("why"):
            bad.append(f"Frame {p['at']}: say why the camera moves here, or remove the key")
        if p.get("close", 1) < 1:
            bad.append(f"Frame {p['at']}: close is below 1, so the cropped edge of the take would show")
        for k, v in LIMIT.items():
            if abs(p.get(k, 0)) > v:
                bad.append(f"Frame {p['at']}: {k} is past {v}. Real footage gives itself away there. Hand over to double.py")
    frames = range(q["start"], q["end"] + 1)
    w = [pose(c, f) for f in frames]
    # how fast the face grows, and how fast the background slides, per frame
    for a, b, f in zip(w, w[1:], frames):
        if abs(math.log(b["close"] / a["close"])) > .045:
            bad.append(f"Frame {f}: the push is faster than a hand could make. Give it more frames")
            break
    sizes = [x["close"] for x in w]
    if max(sizes) / min(sizes) < 1.08 and max(x["arc"] for x in w) - min(x["arc"] for x in w) < 3:
        bad.append("The move is too small to feel. Change the size by 8% or the angle by 3 degrees at least")
    for need, name in ((q.get("hit"), "hit"),):
        if need and not any(abs(p["at"] - need) <= 3 or abs(p["at"] - q.get("lit", need)) <= 3 for p in path):
            bad.append(f"No camera key lands on the sung word or the {name} (frame {need}). Tie the move to the music")
    return bad


def main():
    if len(sys.argv) != 2:
        print(__doc__)
        return 2
    cfg = json.loads(Path(sys.argv[1]).read_text())
    c = cfg.get("camera", {})
    for p in c.get("path", []):
        print(p["at"], {k: round(v, 2) for k, v in pose(c, p["at"]).items()}, p.get("why", ""))
    bad = faults(cfg)
    print("\n".join(["Fix: " + b for b in bad]) or "The move is sound")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
