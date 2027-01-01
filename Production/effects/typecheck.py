#!/usr/bin/env python3
"""Can the words be read? Measures a typeworld.py shot and says what to fix. It cannot judge taste or the feel of the music.

  typecheck.py shot.json --render <folder> --matte <folder> [--movie shot.mov]

Checks for each word: how long it is whole and still, how close it lands to the sung word, how much of every letter
the artist covers, and how far it stands out from the picture. Also checks that pieces stay off the face.
"""
import argparse
import json
from pathlib import Path
import subprocess
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import looks  # noqa: E402
import cv2  # noqa: E402
import numpy as np  # noqa: E402

W, H, S = 1080, 1920, 3  # measured at one third size, about how a phone shows it
LIMITS = {"read_frames": 8, "late_frames": 6, "letter_seen": .5, "contrast": .12, "face": .02}


def letters(word, font):
    """One mask per letter, in the word's box."""
    from PIL import Image, ImageDraw, ImageFont
    f = ImageFont.truetype(str(font), 400)
    x0, y0, x1, y1 = word["box"]
    full = f.getbbox(word["text"])
    out = []
    for i, ch in enumerate(word["text"]):
        if ch == " ":
            continue
        im = Image.new("L", (full[2] - full[0], full[3] - full[1]))
        ImageDraw.Draw(im).text((f.getlength(word["text"][:i]) - full[0], -full[1]), ch, 255, font=f)
        m = np.zeros((H // S, W // S), np.float32)
        box = np.array(im.resize(((x1 - x0) // S, (y1 - y0) // S)), np.float32) / 255
        m[y0 // S:y0 // S + box.shape[0], x0 // S:x0 // S + box.shape[1]] = box[:H // S - y0 // S, :W // S - x0 // S]
        out.append((ch, m))
    return out


def grow(m, k, horizon):
    """Follow the camera push."""
    a = np.float32([[k, 0, W / S / 2 * (1 - k)], [0, k, horizon / S * (1 - k)]])
    return cv2.warpAffine(m, a, m.shape[::-1])


def see(m, box, quad):
    """Put the letter where the moving camera sees it."""
    x0, y0, x1, y1 = box
    a = np.float32([[x0, y0], [x1, y0], [x1, y1], [x0, y1]]) / S
    return cv2.warpPerspective(m, cv2.getPerspectiveTransform(a, np.float32(quad) / S), m.shape[::-1])


def longest(flags):
    best = run = end = 0
    for i, f in enumerate(flags):
        run = run + 1 if f else 0
        if run > best:
            best, end = run, i
    return best, end - best + 1


def contrast(im, word, hidden):
    """Lightness and colour difference between the letters and a band around them, where the artist is not in front."""
    free = hidden < .2
    ring = (cv2.dilate(word, np.ones((21, 21))) > .5) & (cv2.dilate(word, np.ones((5, 5))) < .1) & free
    ink = (word > .9) & free
    if ink.sum() < 50 or ring.sum() < 50:
        return 0.0
    lab = looks.oklab(im)
    return float(np.linalg.norm(np.median(lab[ink], 0) - np.median(lab[ring], 0)))


def report(cfg, words, hidden, picture, front, fonts):
    """hidden(n), picture(n) and front(n) give the artist cutout, final frame and near layer at one third size."""
    c, rows, bad = cfg["cues"], [], []
    frames = range(c["start"], c["end"] + 1)
    for w, font in zip(cfg["words"], fonts):
        whole = [(words["complete"][str(n)][w["text"]] or 0) >= .97 for n in frames]
        count, at = longest(whole)
        first = frames[at] if count else None
        row = {"word": w["text"], "read_frames": count, "from": first}
        if count:
            n = frames[at + count // 2]
            quad = words.get("quads", {}).get(w["text"], {}).get(str(n)) if cfg.get("camera", {}).get("path") else None
            push = words["complete"][str(n)]["push"]
            k = words["distance"][w["text"]] / (words["distance"][w["text"]] - push)
            glyphs = [(ch, grow(m, k, cfg.get("camera", {}).get("horizon", 500))) for ch, m in letters(w, font)] if quad is None else \
                [(ch, see(m, w["box"], quad)) for ch, m in letters(w, font)]
            if quad and (min(x for x, _ in quad) < 0 or max(x for x, _ in quad) > W):
                bad.append(f"{w['text']}: the camera pushes it out of the frame. Set seen_at to the frame it is read")
            row["seen"] = {f"{i}{ch}": round(float((m * (1 - hidden(n))).sum() / m.sum()), 2) for i, (ch, m) in enumerate(glyphs, 1)}
            row["contrast"] = round(contrast(picture(n), np.max([m for _, m in glyphs], 0), hidden(n)), 3)
            if min(row["seen"].values()) < LIMITS["letter_seen"]:
                bad.append(f"{w['text']}: the artist covers too much of {min(row['seen'], key=row['seen'].get)}. Move or raise the word")
            if row["contrast"] < LIMITS["contrast"]:
                bad.append(f"{w['text']}: too close to its background. Change its light or colour")
            if "sung" in w:
                row["after_sung"] = first - w["sung"]
                if row["after_sung"] > LIMITS["late_frames"]:
                    bad.append(f"{w['text']}: whole {row['after_sung']} frames after it is sung. Lock it earlier")
        if count < LIMITS["read_frames"]:
            bad.append(f"{w['text']}: whole for only {count} frames. Hold it longer")
        rows.append(row)
    face = cfg.get("face")
    worst = 0.0
    if face:
        x0, y0, x1, y1 = (v // S for v in face)
        for n in frames:
            f = front(n)
            if f is not None:
                worst = max(worst, float(f[y0:y1, x0:x1].mean()))
        if worst > LIMITS["face"]:
            bad.append(f"Pieces cover {worst:.0%} of the face. Widen the face box")
    return {"words": rows, "face_covered": round(worst, 3), "fix": bad}


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("shot")
    p.add_argument("--render", required=True)
    p.add_argument("--matte", required=True)
    p.add_argument("--movie", help="finished shot; without it the picture behind the artist is measured")
    a = p.parse_args()
    import source
    cfg, r = json.loads(Path(a.shot).read_text()), Path(a.render)
    words = json.loads((r / "words.json").read_text())
    size = (W // S, H // S)
    lib = {x["ref"]: x for x in source.library()}
    fonts = []
    for w in cfg["words"]:
        x = lib[w["font"]]
        ps = [Path(x["root"]) / f[x["key"]] for f in x["files"]]
        ps = [q for q in ps if q.suffix == ".ttf"]
        fonts.append(next((q for q in ps if "regular" in q.name.lower()), ps[0]))

    def artist(n):
        import typeworld_comp
        m = typeworld_comp.follow(cfg, n, looks.load(Path(a.matte) / f"m{n:04d}.png", (W, H))[..., 0])
        return cv2.resize(m, size, interpolation=cv2.INTER_AREA)

    def picture(n):
        if not a.movie:
            return looks.load(r / "back" / f"{n:04d}.png", size)
        d = subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-ss", f"{(n - cfg['cues']['start']) / 30:.4f}", "-i", a.movie, "-frames:v", "1",
                            "-vf", f"scale={size[0]}:{size[1]}", "-pix_fmt", "rgb24", "-f", "rawvideo", "-"], capture_output=True, check=True)
        return np.frombuffer(d.stdout, np.uint8).reshape(size[1], size[0], 3).astype(np.float32) / 255

    def front(n):
        q = r / "front" / f"{n:04d}.png"
        if not q.exists():
            return None
        im = cv2.imread(str(q), cv2.IMREAD_UNCHANGED)
        return cv2.resize(im[..., 3].astype(np.float32) / np.iinfo(im.dtype).max, size, interpolation=cv2.INTER_AREA)
    out = report(cfg, words, artist, picture, front, fonts)
    print(json.dumps(out, indent=1))
    return 1 if out["fix"] else 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (OSError, ValueError, KeyError) as e:
        print(f"Stopped: {e}", file=sys.stderr)
        sys.exit(2)
