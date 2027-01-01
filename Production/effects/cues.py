#!/usr/bin/env python3
"""Suggest beats as frame numbers, for a person to check by ear.

Tested on Different against 121 hand-marked words: the vocal hits were no better than chance
(86 within two frames; 83 expected by luck). Use the beats as a starting grid. Mark words by hand.

  cues.py song-or-take.mov [--fps 30] [--start 0] [--seconds 40] [--out cues.csv]

Reads the audio only. Suggestions are not decisions: pick-up syllables and mouth shapes still need eyes and ears.
"""
import argparse
import csv
from pathlib import Path
import subprocess
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import workspace  # noqa: E402

sys.path.append(str(workspace.safe_local("Private/Library/Tools/python")))
import librosa  # noqa: E402
import numpy as np  # noqa: E402

RATE, HOP = 22050, 256


def cues(path, fps=30, start=0.0, seconds=None):
    cmd = ["ffmpeg", "-nostdin", "-v", "error", "-ss", str(start), *(["-t", str(seconds)] if seconds else []), "-i", str(path),
           "-vn", "-ac", "1", "-ar", str(RATE), "-f", "f32le", "-"]
    y = np.frombuffer(subprocess.run(cmd, check=True, capture_output=True).stdout, np.float32)
    if len(y) < RATE // 2:
        raise ValueError("No usable audio found")
    rows = []
    tempo, beats = librosa.beat.beat_track(y=y, sr=RATE, hop_length=HOP)
    rows += [("beat", t, 1.0) for t in librosa.frames_to_time(beats, sr=RATE, hop_length=HOP)]
    for name, lo, hi in (("voice", 200, 4000), ("low", 20, 160)):
        mel = librosa.feature.melspectrogram(y=y, sr=RATE, hop_length=HOP, n_fft=2048, n_mels=40, fmin=lo, fmax=hi)
        env = librosa.onset.onset_strength(S=librosa.power_to_db(mel), sr=RATE, hop_length=HOP)
        hits = librosa.onset.onset_detect(onset_envelope=env, sr=RATE, hop_length=HOP)
        top = env.max() or 1
        rows += [(name, t, float(env[k] / top)) for k, t in zip(hits, librosa.frames_to_time(hits, sr=RATE, hop_length=HOP))]
    return float(np.atleast_1d(tempo)[0]), sorted((t + start, round((t + start) * fps), k, round(s, 2)) for k, t, s in rows)


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("media")
    p.add_argument("--fps", type=float, default=30)
    p.add_argument("--start", type=float, default=0)
    p.add_argument("--seconds", type=float)
    p.add_argument("--out")
    a = p.parse_args()
    tempo, rows = cues(a.media, a.fps, a.start, a.seconds)
    out = open(a.out, "x", newline="", encoding="utf-8") if a.out else sys.stdout
    w = csv.writer(out)
    w.writerow(("seconds", "frame", "kind", "strength"))
    w.writerows((f"{t:.3f}", f, k, s) for t, f, k, s in rows)
    print(f"about {tempo:.1f} beats per minute, {len(rows)} suggestions", file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main())
