#!/usr/bin/env python3
"""Measure a whole movie: every frame's time and picture, and the whole song against the original. Used by checks.py.

Declared limits (change them only with a reason and a new calibration, see verification/STATUS.md):
  OFFSET   half a frame of the movie        sound early or late
  DRIFT    5 ms                             sound sliding over the length
  LIKE     0.93 per half second, per side   what is heard below 4 kHz
  LEFT     -12 dB per half second, per side what is left after subtracting the original, at the full rate
  LEVEL    0.85 to 1.18                     about 1.4 dB
An exact copy is proved by identical samples. Anything else is called lossy and held to these limits.
These are machine findings. They do not replace watching and listening to the whole file.
"""
import array
from bisect import bisect_right
from fractions import Fraction
import hashlib
import json
from pathlib import Path
import re
import statistics
import subprocess

DRIFT, LIKE, LEFT, LEVEL = .005, .93, -12.0, (.85, 1.18)
LOW = 8000
EXCUSABLE = ("black", "freeze", "repeat", "flash")
LONGEST = 90  # frames one exception may cover


def call(cmd, **k):
    return subprocess.run([str(c) for c in cmd], capture_output=True, **k)


def fingerprint(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def probe(path):
    r = call(["ffprobe", "-v", "error", "-show_streams", "-show_format", "-of", "json", path], text=True)
    if r.returncode:
        raise ValueError(f"Cannot open {Path(path).name}: {r.stderr.strip()[-200:]}")
    d = json.loads(r.stdout)
    s = {k: next((x for x in d["streams"] if x["codec_type"] == k), None) for k in ("video", "audio")}
    return s["video"], s["audio"], d["format"]


# ---- time ----

def clock(path):
    """Every frame's own time in exact fractions of a second, in order."""
    v, _, _ = probe(path)
    if not v:
        raise ValueError("No picture in this file")
    r = call(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "packet=pts", "-of", "csv=p=0", path], text=True)
    raw = [x.strip(", ") for x in r.stdout.split("\n") if x.strip(", ")]
    if not raw or "N/A" in raw:
        raise ValueError("Frames without a time of their own. Make a steady-rate copy first")
    base = Fraction(v["time_base"])
    return [int(p) * base for p in sorted(raw, key=int)]


def frame_at(times, t):
    """The frame on screen at time t. None before the first."""
    i = bisect_right(times, Fraction(t).limit_denominator(10 ** 9) + Fraction(1, 10 ** 6)) - 1
    return i if i >= 0 else None


def uneven(times, base=Fraction(1, 1000)):
    steps = [b - a for a, b in zip(times, times[1:])]
    if not steps:
        return []
    usual = statistics.median_low(steps)
    slack = max(Fraction(1, 1000), base)
    odd = [(i + 1, s) for i, s in enumerate(steps) if abs(s - usual) > slack]
    if len(odd) > max(3, len(steps) // 20):
        return [dict(kind="time", a=odd[0][0], b=odd[-1][0], text=f"The frame rate changes inside the clip ({len(odd)} uneven steps, first at frame {odd[0][0]})")]
    return [dict(kind="time", a=i, b=i, text=f"Time jumps at frame {i}: {float(s) * 1000:.0f} ms where {float(usual) * 1000:.0f} ms is usual") for i, s in odd]


# ---- picture ----

def picture(path, count=None):
    """Findings as {kind, a, b, text}, frames counted from 0."""
    v, a, _ = probe(path)
    if not v:
        return [dict(kind="file", a=0, b=0, text="No picture in this file")]
    times = clock(path)
    found = uneven(times, Fraction(v["time_base"]))
    r = call(["ffmpeg", "-nostdin", "-hide_banner", "-nostats", "-loglevel", "level+info", "-i", path, "-map", "0:v:0", "-vf",
              "format=yuv420p,signalstats,metadata=print:key=lavfi.signalstats.YAVG:file=-,metadata=print:key=lavfi.signalstats.YDIF:file=-,"
              "blackdetect=d=0.001:pix_th=0.06,freezedetect=n=0.0005:d=0.3", "-fps_mode", "passthrough", "-an", "-f", "null", "-"], text=True)
    light = [float(x) for x in re.findall(r"YAVG=([\d.]+)", r.stdout)]
    change = [float(x) for x in re.findall(r"YDIF=([\d.]+)", r.stdout)]
    broken = [x for x in r.stderr.splitlines() if "[error]" in x or "[fatal]" in x]
    if broken or r.returncode:
        found.append(dict(kind="damage", a=0, b=len(light), text=f"Damaged: {len(broken) or 1} decoding errors. Export it again"))
    n = len(light)
    if n != len(times):
        found.append(dict(kind="count", a=n, b=len(times), text=f"The file lists {len(times)} frames but {n} can be seen"))
    if count is not None and n != count:
        found.append(dict(kind="count", a=n, b=count, text=f"Expected {count} frames, found {n}"))
    start = times[0]
    at = lambda t: max(0, min(n - 1, frame_at(times, Fraction(t) + (start if Fraction(t) < start else 0)) or 0))
    for s, e in re.findall(r"black_start:\s*([\d.]+) black_end:\s*([\d.]+)", r.stderr):
        x, y = at(s), at(e)
        y = max(x, y - (y < n - 1 or float(e) <= float(times[-1])))
        found.append(dict(kind="black", a=x, b=y, text=f"Black picture at {s}s, frames {x}-{y}"))
    still = []
    starts, ends = re.findall(r"freeze_start: ([\d.]+)", r.stderr), re.findall(r"freeze_end: ([\d.]+)", r.stderr)
    for i, s in enumerate(starts):
        x, y = at(s), at(ends[i]) if i < len(ends) else n - 1
        still.append((x, y))
        found.append(dict(kind="freeze", a=x, b=y, text=f"Picture freezes at {s}s, frames {x}-{y}"))
    runs, i = [], 1
    while i < n:  # short stops inside moving picture
        if change[i] < .02:
            j = i
            while j + 1 < n and change[j + 1] < .02:
                j += 1
            near = [change[k] for k in (i - 1, j + 1) if 0 < k < n]
            if near and min(near) > .25 and not any(x <= i <= y + 1 for x, y in still):
                runs.append((i, j))
            i = j
        i += 1
    if len(runs) > 8:
        found.append(dict(kind="repeat", a=runs[0][0], b=runs[-1][1], text=f"{len(runs)} repeated frames, first at {runs[0][0]}. Was it made from another frame rate?"))
    else:
        found += [dict(kind="repeat", a=x, b=y, text=f"Frame {x - 1} is shown again" + (f" until frame {y}" if y > x else f" as frame {x}")) for x, y in runs]
    for wide in (1, 2):
        for i in range(1, n - wide):
            inside, out = light[i:i + wide], (light[i - 1], light[i + wide])
            if abs(out[0] - out[1]) < 10 and all(abs(x - y) > 25 for x in inside for y in out):
                found.append(dict(kind="flash", a=i, b=i + wide - 1, text=f"Flash at frame {i}" + (f"-{i + 1}" if wide > 1 else "")))
    if a:
        va = [float(s.get("start_time") or 0) for s in (v, a)]
        step = float(statistics.median_low([q - p for p, q in zip(times, times[1:])])) if n > 1 else 1 / 30
        if abs(va[0] - va[1]) > step / 2 + 1e-4:
            found.append(dict(kind="sync", a=0, b=0, text=f"Sound and picture start {abs(va[0] - va[1]) * 1000:.0f} ms apart"))
        ends_ = (float(times[-1]) + step, va[1] + float(a.get("duration") or 0))
        if a.get("duration") and abs(ends_[0] - ends_[1]) > max(.1, 2 * step):
            found.append(dict(kind="sync", a=n, b=n, text=f"Picture ends at {ends_[0]:.2f}s and sound at {ends_[1]:.2f}s"))
    return found


def excuse(found, allow):
    """Take out findings that were planned. Each exception names what, where, why and who said yes, and must match something real."""
    left, notes = list(found), []
    for x in allow:
        if not isinstance(x, dict) or x.get("kind") not in EXCUSABLE or type(x.get("from")) is not int or type(x.get("to")) is not int:
            notes.append(f"Exception refused: needs a kind ({', '.join(EXCUSABLE)}) and whole frames from and to")
        elif not str(x.get("why") or "").strip() or not str(x.get("approved_by") or "").strip():
            notes.append(f"Exception refused at {x['from']}-{x['to']}: say why and who approved it")
        elif not 0 <= x["to"] - x["from"] < LONGEST:
            notes.append(f"Exception refused at {x['from']}-{x['to']}: one exception covers at most {LONGEST} frames")
        else:
            hit = [f for f in left if f["kind"] == x["kind"] and x["from"] <= f["a"] and f["b"] <= x["to"]]
            if not hit:
                notes.append(f"Exception for {x['kind']} at {x['from']}-{x['to']} matches nothing. Remove it or correct it")
            left = [f for f in left if f not in hit]
    return [f["text"] for f in left] + notes


# ---- sound ----

def decode(path, rate, first=0, count=None):
    """Left and right as whole numbers, cut on exact samples."""
    cut = f"aresample={rate},atrim=start_sample={first}" + (f":end_sample={first + count}" if count else "")
    r = call(["ffmpeg", "-nostdin", "-v", "error", "-i", path, "-map", "0:a:0", "-af", cut, "-ac", "2", "-f", "s16le", "-"])
    if r.returncode:
        raise ValueError(f"Cannot decode the sound in {Path(path).name}")
    a = array.array("h", r.stdout[:len(r.stdout) // 4 * 4])
    return a[0::2], a[1::2]


def alike(x, y):
    """Likeness -1 to 1, loudness of x against y, and the louder one's power."""
    m = min(len(x), len(y))
    if not m:
        return 0.0, 0.0, 0.0
    xy, xx, yy = (sum(p * q for p, q in zip(u, w)) for u, w in ((x[:m], y[:m]), (x[:m], x[:m]), (y[:m], y[:m])))
    return xy / ((xx * yy) ** .5 or 1), (xx / (yy or 1)) ** .5, max(xx, yy) / m


def slide(a, b, t, size, reach, step=1, thin=2):
    """How many samples a runs behind b around t, and how alike they are there."""
    best = (-2, 0, 0)
    for s in range(-reach, reach + 1, step):
        if t + s < 0:
            continue
        c = max(alike(p[t + s:t + s + size:thin], q[t:t + size:thin])[0] for p, q in zip(a, b))
        best = max(best, (round(c, 3), -abs(s), s))
    return best[2], best[0]


def same_samples(master, original, at, rate, deep):
    """True when every sample is the same."""
    fmt = "s32le" if deep else "s16le"
    md5 = lambda path, cut: call(["ffmpeg", "-nostdin", "-v", "error", "-i", path, "-map", "0:a:0", *cut, "-c:a", "pcm_" + fmt, "-f", "md5", "-"], text=True).stdout
    size = call(["ffmpeg", "-nostdin", "-v", "error", "-i", master, "-map", "0:a:0", "-ac", "1", "-f", "s16le", "-"]).stdout
    n, s = len(size) // 2, round(at * rate)
    return n > 0 and md5(master, []) == md5(original, ["-af", f"atrim=start_sample={s}:end_sample={s + n}"])


def left_over(master, original, rate, m0, o0, count):
    """Loudness of each half second of the original, and of what remains after taking it away from the master."""
    window = rate // 2
    tail = f"asetnsamples=n={window}:p=0,astats=metadata=1:reset=1,ametadata=print:file=-"
    trim = lambda i, s, name: f"[{i}:a:0]aresample={rate},aformat=sample_fmts=fltp:channel_layouts=stereo,atrim=start_sample={s}:end_sample={s + count},asetpts=N/SR/TB[{name}]"

    def levels(graph):
        r = call(["ffmpeg", "-nostdin", "-v", "error", "-i", master, "-i", original, "-filter_complex", graph, "-map", "[z]", "-f", "null", "-"], text=True)
        if r.returncode:
            raise ValueError("Could not compare the sound: " + r.stderr.strip()[-200:])
        return [[-120.0 if "inf" in x or "nan" in x else float(x) for x in re.findall(rf"astats\.{c}\.RMS_level=(\S+)", r.stdout)] for c in (1, 2)]
    first = trim(0, m0, "a") + ";" + trim(1, o0, "b")
    rest = levels(first + f";[a][b]amerge=inputs=2,pan=stereo|c0=c0-c2|c1=c1-c3,{tail}[z]")
    real = levels(trim(1, o0, "b") + f";[b]{tail}[z]")
    return real, rest


def sound_report(master, original, at, need_exact=False):
    """Numbers and faults for the whole length of the master's sound."""
    v, a, _ = probe(master)
    _, b, _ = probe(original)
    if not a or not b:
        raise ValueError("No sound in " + Path(master if not a else original).name)
    if a["channels"] > 2 or b["channels"] > 2:
        raise ValueError("More than two channels. This check cannot judge surround sound, so it is not cleared")
    rate, fps = int(b["sample_rate"]), float(Fraction(v["avg_frame_rate"])) if v and v["avg_frame_rate"] != "0/0" else 30.0
    out = dict(master_sha256=fingerprint(master), original_sha256=fingerprint(original), at=at, rate=int(a["sample_rate"]), original_rate=rate, channels=a["channels"], original_channels=b["channels"], codec=a["codec_name"], faults=[])
    bad = out["faults"]
    if at < 0:
        raise ValueError("The start cannot be before the song")
    if a["channels"] == b["channels"] and a["sample_rate"] == b["sample_rate"]:
        deep = int(a.get("bits_per_raw_sample") or a.get("bits_per_sample") or 16) > 16
        if same_samples(master, original, at, rate, deep):
            return {**out, "mode": "exact", "seconds": float(a.get("duration") or 0)}
    out["mode"] = "lossy"
    if need_exact:
        bad.append("The samples are not identical to the original")
    if a["channels"] != b["channels"]:
        bad.append(f"The original has {b['channels']} channel(s), this has {a['channels']}")
    picture_end = round(float(v["duration"]) * LOW) if v and v.get("duration") else None  # past the last frame is only encoder padding
    x = decode(master, LOW, 0, picture_end)
    n = len(x[0])
    y = decode(original, LOW, round(at * LOW), n)
    out["seconds"] = n / LOW
    if n < LOW // 2 or len(y[0]) < LOW // 2:
        raise ValueError("Less than half a second to compare")
    if n - len(y[0]) > LOW // 10:
        bad.append(f"The song here is {n / LOW:.1f}s, the original only has {len(y[0]) / LOW:.1f}s from this point")
    power = [sum(s * s for s in y[0][i:i + LOW:9]) + sum(s * s for s in y[1][i:i + LOW:9]) for i in range(0, max(1, len(y[0]) - LOW), LOW)]
    loud = power.index(max(power)) * LOW
    s, c = slide(x, y, max(200, loud), LOW, 400, 2, 3)  # up to 50 ms either way
    if c < .8:
        # a wrong passage, or one damaged second: try two more places before deciding
        tries = [slide(x, y, t, LOW, 400, 4, 3) for t in (n // 5, n // 2) if t > 400 and t + LOW < n]
        s, c = max([(s, c), *tries], key=lambda q: q[1])
    out["likeness"] = c
    if c < .8:
        bad.insert(0, f"The sound does not match the original here (likeness {c:.2f})")
        return out
    spots = [t for t in range(max(200, loud % (LOW * 8)), n - LOW // 2 - abs(s) - 60, LOW * 8)][:40]
    near = [(t, *slide([p[max(0, s):] for p in x], [q[max(0, -s):] for q in y], t, LOW // 2, 60, 1, 2)) for t in spots]
    near = [(t, d) for t, d, like in near if like > .9]
    if near:
        lo, hi = min(near, key=lambda q: q[1]), max(near, key=lambda q: q[1])
        out["drift_ms"] = (hi[1] - lo[1]) / LOW * 1000
        if (hi[1] - lo[1]) / LOW > DRIFT:
            bad.append(f"The sound drifts by {out['drift_ms']:.0f} ms between {min(lo[0], hi[0]) / LOW:.0f}s and {max(lo[0], hi[0]) / LOW:.0f}s")
    out["offset_ms"] = s / LOW * 1000
    if abs(s / LOW) > .5 / fps:
        bad.append(f"Sound is {abs(out['offset_ms']):.0f} ms {'late' if s > 0 else 'early'}. That is more than half a frame")
    half, named, worst = LOW // 2, {}, 1.0
    for side, p, q in zip(("Left", "Right"), x, y):
        p, q = p[max(0, s):], q[max(0, -s):]
        for t in range(0, min(len(p), len(q)) - half // 2, half):
            like, level, pw = alike(p[t:t + half], q[t:t + half])
            if pw < 900:
                continue
            worst = min(worst, like)
            word = "is upside down" if like < -.9 else "is missing or silent" if level < .05 else "differs from the original" if like < LIKE else \
                f"changes level to {level:.0%}" if not LEVEL[0] < level < LEVEL[1] else None
            if word:
                named.setdefault((side, word.split(" to ")[0]), []).append((t / LOW, word))
    out["worst_likeness"] = round(worst, 3)
    bad += [f"{side} side {w[0][1]} from {w[0][0]:.1f}s to {w[-1][0] + .5:.1f}s" for (side, _), w in named.items()]
    # the full rate, where hiss and lost treble live
    k = round(s * rate / LOW)
    wide = decode(master, rate, max(0, k) + loud * rate // LOW, rate // 3), decode(original, rate, round(at * rate) + max(0, -k) + loud * rate // LOW, rate // 3)
    fine, _ = slide([array.array("h", [0] * 12) + p for p in wide[0]], [q for q in wide[1]], 0, rate // 4, 24, 1, 3)
    k += fine - 12 if fine else 0
    real, rest = left_over(master, original, rate, max(0, k), round(at * rate) + max(0, -k), round(n * rate / LOW) - abs(k))
    over = []
    for side, r_, q_ in zip(("Left", "Right"), real, rest):
        for i, (r, q) in enumerate(zip(r_, q_)):
            gap = q - r if r > -50 else q + 38 if q > -45 else -99  # almost silent original: nothing may be added
            over.append(gap)
            if gap > LEFT and not any(sd == side and any(abs(t - i / 2) < .6 for t, _ in w) for (sd, _), w in named.items()):
                named.setdefault((side, "extra"), []).append((i / 2, ""))
    out["left_over_db"] = round(max(over, default=-99), 1)
    bad += [f"{side} side has sound added or lost (often treble) from {w[0][0]:.1f}s to {w[-1][0] + .5:.1f}s" for (side, kind), w in named.items() if kind == "extra"]
    block, hot = rate // 10, []
    full, was = decode(master, rate), decode(original, rate, round(at * rate), round(n * rate / LOW))
    for p, q in zip(full, was):
        for i in range(0, len(p), block):
            z = p[i:i + block]
            if max(z) >= 32760 or min(z) <= -32760:
                run = most = 0
                for e in z:
                    run = run + 1 if abs(e) >= 32760 else 0
                    most = max(most, run)
                o = q[max(0, i - block):i + 2 * block]
                if most >= 3 and (not o or max(max(o), -min(o)) < 32000):
                    hot.append(i / rate)
    if hot:
        bad.append(f"Clipping that is not in the original, first at {min(hot):.1f}s, {len(set(hot))} places")
    return out
