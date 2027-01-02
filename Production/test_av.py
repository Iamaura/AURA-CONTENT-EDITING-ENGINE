"""AV: the whole song and every frame. All sound and picture here is made by this file with FFmpeg."""
import array
import json
import math
from pathlib import Path
import random
import shutil
import struct
import subprocess
import sys
import tempfile
import unittest
import zlib

sys.path.insert(0, str(Path(__file__).resolve().parent))
import av  # noqa: E402
import checks  # noqa: E402

RATE, LONG = 44100, 26


def ff(*a, **k):
    subprocess.run(["ffmpeg", "-y", "-v", "error", *map(str, a)], check=True, capture_output=True, **({} if "input" in k else {"stdin": subprocess.DEVNULL}), **k)


def song():
    """26 seconds with different sides: chirping tones with soft edges and a little hiss, always below the ceiling."""
    rnd, left, right = random.Random(3), array.array("h"), array.array("h")
    pa = pb = 0.0
    for beat in range(LONG * 4):
        fa, fb, ga, gb = rnd.uniform(150, 900), rnd.uniform(200, 1400), rnd.uniform(.25, .6), rnd.uniform(.25, .6)
        n = RATE // 4
        for i in range(n):
            e = min(1, i / 600, (n - i) / 600)
            pa += 2 * math.pi * (fa + 90 * i / n) / RATE
            pb += 2 * math.pi * (fb - 70 * i / n) / RATE
            left.append(int(32767 * .9 * (ga * e * math.sin(pa) + rnd.uniform(-.02, .02))))
            right.append(int(32767 * .9 * (gb * e * math.sin(pb) + rnd.uniform(-.02, .02))))
    return left, right


@unittest.skipUnless(shutil.which("ffmpeg") and shutil.which("ffprobe"), "FFmpeg is not on this machine")
class Base(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.dir = tempfile.TemporaryDirectory()
        cls.d = Path(cls.dir.name)

    @classmethod
    def tearDownClass(cls):
        cls.dir.cleanup()


class Sound(Base):
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.l, cls.r = song()
        cls.real = cls.save("real.wav", cls.l, cls.r)

    @classmethod
    def save(cls, name, l, r, *how):
        z = array.array("h", bytes(4 * min(len(l), len(r))))
        z[0::2], z[1::2] = l[:len(z) // 2], r[:len(z) // 2]
        p = cls.d / name
        ff("-f", "s16le", "-ar", RATE, "-ac", 2, "-i", "-", *how, p, input=z.tobytes())
        return p

    def hear(self, name, l, r, at=0, *how):
        return av.sound_report(self.save(name, l, r, *how), self.real, at)

    def test_av03_an_untouched_copy_is_proved_exact(self):
        self.assertEqual((self.hear("same.wav", self.l, self.r)["mode"], self.hear("same2.wav", self.l, self.r)["faults"]), ("exact", []))
        cut = self.hear("cut.mov", self.l[7 * RATE + 11:20 * RATE], self.r[7 * RATE + 11:20 * RATE], 7 + 11 / RATE, "-c:a", "pcm_s16le")
        self.assertEqual((cut["mode"], cut["faults"]), ("exact", []))

    def test_av03_a_phone_copy_passes_the_declared_limits_and_says_it_is_lossy(self):
        for name, kind in (("a.m4a", ("-c:a", "aac", "-b:a", "256k")), ("b.m4a", ("-c:a", "aac", "-b:a", "192k"))):
            r = self.hear(name, self.l, self.r, 0, *kind)
            self.assertEqual((r["mode"], r["faults"]), ("lossy", []), r)
            self.assertTrue(r["left_over_db"] < av.LEFT and r["worst_likeness"] > av.LIKE and abs(r["offset_ms"]) < 1, r)
            self.assertTrue(av.sound_report(self.d / name, self.real, 0, True)["faults"])  # but never as exact

    def test_av01_late_changes_are_heard(self):
        l, r = self.l[:], self.r[:]
        l[24 * RATE:25 * RATE] = self.l[3 * RATE:4 * RATE]
        x = self.hear("late.wav", l, r)["faults"]
        self.assertTrue(any("Left side differs" in f and "24.0s" in f for f in x), x)
        self.assertFalse(any("Right" in f for f in x), x)

    def test_av01_one_sided_faults_are_named(self):
        zero = array.array("h", bytes(2 * len(self.l)))
        flip = array.array("h", [-s for s in self.r])
        for name, l, r, text in (("swap", self.r, self.l, "does not match"), ("mute", self.l, zero, "Right side is missing"), ("flip", self.l, flip, "Right side is upside down"),
                                 ("mono", self.l, self.l, "Right side differs")):
            x = " ".join(self.hear(name + ".wav", l, r)["faults"])
            self.assertIn(text, x, name)

    def test_av01_silence_level_clipping_and_hiss(self):
        gap = self.l[:22 * RATE] + array.array("h", bytes(2 * RATE)) + self.l[23 * RATE:]
        quiet = self.l[:23 * RATE] + array.array("h", [s // 2 for s in self.l[23 * RATE:]])
        hot = array.array("h", [max(-32768, min(32767, int(s * 1.1))) if i > 21 * RATE else s for i, s in enumerate(self.l)])
        for i in range(22 * RATE, 22 * RATE + 400):
            hot[i] = 32767
        rnd = random.Random(1)
        hiss = array.array("h", [max(-32768, min(32767, s + (3500 if i % 2 else -3500) * (i > 23 * RATE))) for i, s in enumerate(self.l)])  # above 20 kHz
        for name, l, text in (("gap", gap, "missing or silent from 22.0s"), ("quiet", quiet, "changes level to 50%"), ("hot", hot, "Clipping"), ("hiss", hiss, "added or lost")):
            x = " ".join(self.hear(name + ".wav", l, self.r)["faults"])
            self.assertIn(text, x, name)

    def test_av01_early_late_and_drifting_sound(self):
        pad = array.array("h", bytes(2 * round(.030 * RATE)))
        self.assertIn("30 ms late", " ".join(self.hear("late30.wav", pad + self.l, pad + self.r)["faults"]))
        self.assertIn("early", " ".join(self.hear("early.wav", self.l, self.r, 0.0)["faults"]) or " ".join(
            self.hear("early2.wav", self.l[round(.03 * RATE):], self.r[round(.03 * RATE):])["faults"]))
        ff("-i", self.real, "-af", "asetrate=44117,aresample=44100", self.d / "drift.wav")
        x = " ".join(av.sound_report(self.d / "drift.wav", self.real, 0)["faults"])
        self.assertIn("drifts", x)
        small = round(.004 * RATE)
        self.assertNotIn("half a frame", " ".join(self.hear("small.wav", self.l[small:], self.r[small:])["faults"]))

    def test_av02_sound_that_stops_early_or_is_missing(self):
        r = self.hear("long.wav", self.l + self.l[:3 * RATE], self.r + self.r[:3 * RATE])["faults"]
        self.assertIn("the original only has", " ".join(r))
        ff("-f", "lavfi", "-i", "testsrc=s=90x160:d=1", "-c:v", "mpeg4", self.d / "mute.mp4")
        with self.assertRaises(ValueError):
            av.sound_report(self.d / "mute.mp4", self.real, 0)

    def test_av03_a_16_bit_copy_of_a_24_bit_song_is_not_exact(self):
        ff("-f", "lavfi", "-i", "anoisesrc=d=3:a=.3:r=44100", "-af", "lowpass=5000", "-ac", 2, "-c:a", "pcm_s24le", self.d / "deep.wav")
        ff("-i", self.d / "deep.wav", "-c:a", "pcm_s16le", self.d / "flat.wav")
        r = av.sound_report(self.d / "flat.wav", self.d / "deep.wav", 0)
        self.assertEqual((r["mode"], r["faults"]), ("lossy", []))
        self.assertTrue(av.sound_report(self.d / "flat.wav", self.d / "deep.wav", 0, True)["faults"])
        self.assertEqual(av.sound_report(self.d / "deep.wav", self.d / "deep.wav", 0)["bits"], 24)

    def test_av01_a_jump_in_the_sounds_clock(self):
        ff("-i", self.real, "-af", "asetpts='PTS+gte(T,10)*0.2/TB'", "-c:a", "pcm_s16le", self.d / "hole.mkv")
        self.assertRegex(" ".join(av.sound_report(self.d / "hole.mkv", self.real, 0)["faults"]), r"clock jumps (199|200|201) ms")

    def test_av01_sound_shorter_or_later_than_its_picture(self):
        pic = ("-f", "lavfi", "-i", "testsrc=s=96x160:r=30:d=12", "-c:v", "mpeg4", "-c:a", "pcm_s16le")
        ff("-t", 8, "-i", self.real, *pic, self.d / "stops.mov")
        self.assertIn("stops at 8.00s", " ".join(av.sound_report(self.d / "stops.mov", self.real, 0)["faults"]))
        ff("-itsoffset", .5, "-t", 11.5, "-i", self.real, *pic, self.d / "waits.mov")
        self.assertIn("500 ms apart", " ".join(av.sound_report(self.d / "waits.mov", self.real, 0)["faults"]))

    def test_av01_clicks_and_tiny_gaps(self):
        t = 9 * RATE + 3000
        for name, n, value in (("gap15", round(.015 * RATE), 0), ("gap40", round(.04 * RATE), 0), ("click", 30, 32700)):
            l = self.l[:]
            l[t:t + n] = array.array("h", [value]) * n
            x = " ".join(self.hear(name + ".wav", l, self.r)["faults"])
            self.assertRegex(x, r"Left side has (a click or a tiny gap at 9\.0|sound added or lost .* from 9\.0)", name)
            self.assertNotIn("Right", x, name)

    def test_av01_a_tiny_allowed_offset_is_not_called_a_different_song(self):
        for ms in (1, 3.3, 7, 12.6):
            k = round(ms / 1000 * RATE)
            pad = array.array("h", bytes(2 * k))
            self.assertEqual(self.hear(f"late{k}.wav", pad + self.l[:15 * RATE], pad + self.r[:15 * RATE])["faults"], [], ms)
            self.assertEqual(self.hear(f"early{k}.wav", self.l[k:15 * RATE], self.r[k:15 * RATE])["faults"], [], ms)

    def test_av03_drum_hits_in_a_phone_copy_are_not_called_clicks(self):
        rnd, n = random.Random(8), 8 * RATE
        l = array.array("h", bytes(2 * n))
        for i in range(n):
            t, e = i % (RATE // 2), i % (RATE // 8)
            kick = .6 * math.exp(-t / 3000) * math.sin(2 * math.pi * 30 * (1 - math.exp(-t / 2000)) * 4)
            l[i] = int(32767 * .8 * (kick + .12 * math.exp(-e / 500) * rnd.uniform(-1, 1) + .15 * math.sin(2 * math.pi * 220 * i / RATE)))
        beat = self.save("beat.wav", l, l)
        for rate in (160, 192, 256):
            ff("-i", beat, "-c:a", "aac", "-b:a", f"{rate}k", self.d / "beat.m4a")
            self.assertFalse([f for f in av.sound_report(self.d / "beat.m4a", beat, 0)["faults"] if "click" in f], rate)
        t = 5 * RATE + 9000
        l[t:t + 900] = array.array("h", bytes(1800))  # 20 ms gone before it was compressed
        ff("-i", self.save("cutbeat.wav", l, l), "-c:a", "aac", "-b:a", "256k", self.d / "cutbeat.m4a")
        self.assertTrue(av.sound_report(self.d / "cutbeat.m4a", beat, 0)["faults"])

    def test_av03_ordinary_lengths_and_mono_songs(self):
        for n in (8.008, 5.51, 3.26):
            ff("-t", n, "-i", self.real, "-c:a", "aac", "-b:a", "256k", self.d / f"len{n}.m4a")
            self.assertEqual(av.sound_report(self.d / f"len{n}.m4a", self.real, 0)["faults"], [], n)
        ff("-t", 6, "-i", self.real, "-ac", 1, self.d / "mono_song.wav")
        ff("-i", self.d / "mono_song.wav", "-ac", 2, self.d / "both_sides.wav")
        self.assertEqual(av.sound_report(self.d / "both_sides.wav", self.d / "mono_song.wav", 0)["faults"], [])

    def test_av01_surround_is_not_waved_through(self):
        ff("-f", "lavfi", "-i", "anoisesrc=d=2:c=pink", "-ac", 6, self.d / "six.wav")
        with self.assertRaisesRegex(ValueError, "cannot judge"):
            av.sound_report(self.d / "six.wav", self.real, 0)


class Picture(Base):
    N = 60

    @classmethod
    def raw(cls, i):
        """A picture that changes everywhere on every frame."""
        return bytes((40 + (x * 3 + y * 2 + i * 5) % 150) for y in range(160) for x in range(96))

    def make(self, name, pics, rate="30", *how):
        p = self.d / name
        ff("-f", "rawvideo", "-pix_fmt", "gray", "-s", "96x160", "-r", rate, "-i", "-", *(how or ("-c:v", "prores_ks")), p, input=b"".join(pics))
        return p

    def setUp(self):
        self.pics = [self.raw(i) for i in range(self.N)]

    def see(self, name, pics, count=None, **k):
        return [f["text"] for f in av.picture(self.make(name, pics, **k), count)]

    def test_av02_a_good_movie_is_clean_at_every_rate(self):
        for i, rate in enumerate(("24000/1001", "24", "25", "30000/1001", "30", "60")):
            for ext, how in (("mov", ("-c:v", "prores_ks")), ("mp4", ("-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "14"))):
                p = self.make(f"ok{i}.{ext}", self.pics, rate, *how)
                self.assertEqual([f["text"] for f in av.picture(p, self.N)], [], (rate, ext))
                t = av.clock(p)
                self.assertLess(abs(float(t[-1] - t[0]) - (self.N - 1) / float(av.Fraction(rate))), .0011, rate)

    def test_av02_statistics_across_output_buffers(self):
        from unittest.mock import patch
        movie = self.make("long.mp4", self.pics * 20, "30", "-c:v", "libx264")
        self.assertEqual(av.picture(movie, 1200), [])
        original = av.call

        def damaged(cmd, **kwargs):
            result = original(cmd, **kwargs)
            if "signalstats" in str(cmd):
                result.stdout = result.stdout.replace("YDIF=", "YD", 1)
            return result

        with patch.object(av, "call", damaged):
            self.assertIn("damage", [f["kind"] for f in av.picture(movie, 1200)])

    def test_av02_wrong_pictures_are_found(self):
        light = bytes([235]) * (96 * 160)
        for name, pics, text in (
                ("black1", self.pics[:20] + [bytes(96 * 160)] + self.pics[21:], "Black picture"),
                ("blackend", self.pics[:50] + [bytes(96 * 160)] * 10, "Black picture"),
                ("flash", self.pics[:30] + [light] + self.pics[31:], "Flash at frame 30"),
                ("flash3", self.pics[:30] + [light] * 3 + self.pics[33:], "Flash at frame 30-32"),
                ("twice", self.pics[:25] + [self.pics[24]] + self.pics[26:], "Frame 24 is shown again as frame 25"),
                ("stuck", self.pics[:25] + [self.pics[24]] * 4 + self.pics[29:], "Frame 24 is shown again until frame 28"),
                ("freeze", self.pics[:30] + [self.pics[29]] * 15 + self.pics[45:], "freezes")):
            self.assertIn(text, " ".join(self.see(name + ".mov", pics)), name)

    def test_av02_damage_the_decoder_hides(self):
        ff("-f", "lavfi", "-i", "testsrc2=s=180x320:r=30:d=4", "-c:v", "prores_ks", self.d / "render.mov")
        ff("-i", self.d / "render.mov", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", 20, "-movflags", "+faststart", self.d / "phone.mp4")
        good = (self.d / "phone.mp4").read_bytes()
        for proof in ("phone.mp4", "copy.mp4"):
            (self.d / "copy.mp4").write_bytes(good + b"\0\0\0\x08free")
            self.assertIn("must be the render itself", " ".join(f["text"] for f in av.picture(self.d / "phone.mp4", 120, self.d / proof)))
        for name, change in (("grey", "hue=s=0"), ("swapped", "swapuv=enable='between(n,20,40)'"), ("patch", "drawbox=100:200:20:20:white:fill:enable='between(n,20,22)'")):
            ff("-i", self.d / "render.mov", "-vf", change, "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", 18, self.d / f"{name}.mp4")
            self.assertIn("do not match", " ".join(f["text"] for f in av.picture(self.d / f"{name}.mp4", 120, self.d / "render.mov")), name)
        self.assertEqual(av.picture(self.d / "phone.mp4", 120, self.d / "render.mov"), [])
        start, rnd, seen = good.index(b"mdat") + 2000, random.Random(5), 0
        for i in range(8):
            b = bytearray(good)
            at = rnd.randrange(start, len(b) - 3000)
            b[at:at + 40] = bytes(40)
            p = self.d / f"hurt{i}.mp4"
            p.write_bytes(b)
            a, c = ([subprocess.run(["ffmpeg", "-v", "quiet", "-i", str(f), "-vf", "scale=36:36:flags=area,format=gray", "-f", "rawvideo", "-"], capture_output=True,
                                    stdin=subprocess.DEVNULL).stdout for f in (self.d / "phone.mp4", p)])
            shown = len(a) != len(c) or max(abs(x - y) for x, y in zip(a, c)) > 24
            if shown:
                seen += 1
                self.assertTrue(av.picture(p, 120, self.d / "render.mov"), i)
        self.assertGreater(seen, 2)

    def test_av02_one_repeat_survives_compression(self):
        for at in (12, 27, 44):
            p = self.make(f"rep{at}.mp4", self.pics[:at] + [self.pics[at - 1]] + self.pics[at + 1:], "30", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "18")
            self.assertIn(f"Frame {at - 1} is shown again", " ".join(f["text"] for f in av.picture(p)))

    def test_av02_a_still_moment_is_settled_by_the_render(self):
        smooth = lambda k: bytes(int(110 + 50 * math.sin((x + k) / 9) + 30 * math.cos((y + k) / 13)) for y in range(160) for x in range(96))
        path = [3 * i for i in range(30)] + [87.03 + 3 * i for i in range(30)]  # the hand almost stops once
        self.make("hand.mov", [smooth(k) for k in path])
        # no lossy step: what an encoder keeps of so small a move differs between FFmpeg versions
        ff("-i", self.d / "hand.mov", "-c:v", "ffv1", "-pix_fmt", "yuv420p", self.d / "hand.mkv")
        self.assertIn("stood still", " ".join(f["text"] for f in av.picture(self.d / "hand.mkv", 60)))
        self.assertEqual(av.picture(self.d / "hand.mkv", 60, self.d / "hand.mov"), [])
        # a frame that really is wrong is still found when the render is given
        self.make("held.mov", [smooth(k) for k in path[:30] + [path[29]] + path[31:]])
        self.assertTrue(av.picture(self.d / "held.mov", 60, self.d / "hand.mov"))

    def test_av02_frame_numbers_when_the_file_starts_late(self):
        pics = self.pics[:20] + [bytes(96 * 160)] * 5 + self.pics[25:40] + [self.pics[39]] * 12 + self.pics[52:]
        self.make("zero.mkv", pics, "30", "-c:v", "ffv1")
        ff("-i", self.d / "zero.mkv", "-c", "copy", "-output_ts_offset", 1, self.d / "one.mkv")
        for name in ("zero.mkv", "one.mkv"):
            f = {x["kind"]: (x["a"], x["b"]) for x in av.picture(self.d / name)}
            self.assertEqual(f["black"], (20, 24), name)
            self.assertEqual(f["freeze"][1], 51, name)

    def test_av02_a_long_planned_hold_and_a_dark_room(self):
        found = av.picture(self.make("hold.mov", self.pics * 4 + [self.pics[-1]] * 150))
        hold = next(f for f in found if f["kind"] == "freeze")
        plan = {"kind": "freeze", "from": hold["a"], "to": hold["b"], "why": "end card", "approved_by": "test"}
        self.assertFalse(any("freezes" in x for x in av.excuse(found, [plan], 390)))
        for bad in ({**plan, "from": 0}, {**plan, "to": plan["to"] + 20}, {**plan, "from": plan["from"] - 60}):
            self.assertTrue(any("freezes" in x for x in av.excuse(found, [bad], 390)), bad)
        dark = [bytes(8 + v // 16 for v in p) for p in self.pics]
        self.assertEqual(self.see("dark.mov", dark), [])

    def test_av02_missing_cut_and_damaged_files(self):
        self.assertIn("Expected 60 frames, found 58", " ".join(self.see("short.mov", self.pics[:58], 60)))
        good = self.make("whole.mkv", self.pics).read_bytes()
        (self.d / "cutoff.mkv").write_bytes(good[:len(good) * 2 // 3])
        try:
            self.assertTrue(av.picture(self.d / "cutoff.mkv", self.N))
        except ValueError:
            pass
        mov = bytearray(self.make("whole.mov", self.pics).read_bytes())
        (self.d / "cutoff.mov").write_bytes(mov[:len(mov) // 2])
        with self.assertRaises(ValueError):
            av.picture(self.d / "cutoff.mov")
        at = mov.index(b"mdat") + len(mov) // 2
        mov[at:at + 9000] = bytes(random.Random(2).randrange(256) for _ in range(9000))
        (self.d / "hurt.mov").write_bytes(mov)
        self.assertTrue(av.picture(self.d / "hurt.mov"))
        r = subprocess.run([sys.executable, checks.__file__, "movie", str(self.d / "cutoff.mov")], capture_output=True, text=True)
        self.assertEqual(r.returncode, 2)

    def test_av01_uneven_time_is_found(self):
        ff("-f", "lavfi", "-i", "testsrc=s=96x160:r=30:d=2", "-vf", "setpts='(N+gte(N,20)*3)/30/TB'", "-fps_mode", "vfr", "-c:v", "libx264", self.d / "jump.mp4")
        self.assertIn("Time jumps at frame 20", " ".join(f["text"] for f in av.picture(self.d / "jump.mp4")))
        ff("-f", "lavfi", "-i", "testsrc=s=96x160:r=30:d=2", "-vf", "setpts='(N+floor(N/3))/30/TB'", "-fps_mode", "vfr", "-c:v", "libx264", self.d / "vfr.mp4")
        self.assertIn("frame rate changes", " ".join(f["text"] for f in av.picture(self.d / "vfr.mp4")))
        self.assertIn("frame rate changes", " ".join(checks.source(self.d / "vfr.mp4")))

    def test_av01_sound_that_starts_late_against_the_picture(self):
        for late, wrong in (("0", False), ("0.08", True)):
            p = self.d / f"start{late}.mov"
            ff("-f", "lavfi", "-i", "testsrc=s=96x160:r=30:d=2", "-itsoffset", late, "-f", "lavfi", "-i", "sine=d=2", "-c:v", "prores_ks", "-c:a", "pcm_s16le", p)
            self.assertEqual(any("ms apart" in f["text"] for f in av.picture(p)), wrong, late)

    def test_av02_planned_moments_are_named_one_by_one(self):
        light = bytes([235]) * (96 * 160)
        found = av.picture(self.make("plan.mov", self.pics[:30] + [light] + self.pics[31:45] + [bytes(96 * 160)] * 3 + self.pics[48:]))
        flash = {"kind": "flash", "from": 30, "to": 30, "why": "camera bulb", "approved_by": "test"}
        left = av.excuse(found, [flash])
        self.assertFalse(any("Flash" in x for x in left))
        self.assertTrue(any("Black" in x for x in left))  # one yes does not cover the other
        for bad, text in (({**flash, "why": ""}, "say why"), ({**flash, "approved_by": None}, "who approved"), ({**flash, "from": 0, "to": 5000}, "over 90 frames"),
                          ({**flash, "kind": "damage"}, "needs a kind"), ({**flash, "from": 10, "to": 12}, "matches nothing"), ("all", "needs a kind")):
            left = av.excuse(found, [bad])
            self.assertTrue(any("Flash" in x for x in left), bad)
            self.assertTrue(any(text in x for x in left), (bad, left))


class Frames(unittest.TestCase):
    """Rendered picture folders. No FFmpeg."""
    def png(self, shade, w=8, h=8):
        part = lambda k, d: struct.pack(">I", len(d)) + k + d + struct.pack(">I", zlib.crc32(k + d))
        return b"\x89PNG\r\n\x1a\n" + part(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 0, 0, 0, 0)) + part(b"IDAT", zlib.compress((b"\0" + bytes([shade]) * w) * h)) + part(b"IEND", b"")

    def test_av02_a_folder_of_frames(self):
        with tempfile.TemporaryDirectory() as t:
            d = Path(t)
            for n in range(1, 11):
                (d / f"{n:04d}.png").write_bytes(self.png(n * 10))
            self.assertEqual(checks.frames(d, 1, 10), [])
            (d / "0003.png").unlink()
            (d / "0006.png").write_bytes(self.png(50))  # frame 5 again
            (d / "0008.png").write_bytes(self.png(80)[:-20])
            bent = bytearray(self.png(90))
            bent[45] ^= 255
            (d / "0009.png").write_bytes(bent)
            (d / "0010.png").write_bytes(self.png(100, 9))
            (d / "0011.png").write_bytes(self.png(1))
            x = " ".join(checks.frames(d, 1, 10))
            for text in ("Frame 3 is missing", "Frames 5-6 are identical", "Frame 8 is damaged", "Frame 9 is damaged", "different sizes", "1 frames outside"):
                self.assertIn(text, x)
            plan = d / "plan.json"
            plan.write_text(json.dumps([{"kind": "freeze", "from": 5, "to": 6, "why": "hold on the word", "approved_by": "test"}]))
            x = " ".join(checks.frames(d, 1, 10, plan))
            self.assertNotIn("identical", x)
            self.assertIn("missing", x)


if __name__ == "__main__":
    unittest.main()
