"""The newer tools do what they say, on made-up pictures. Needs the media drive for OpenCV; no footage."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest import mock

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE / "effects")]
import checks  # noqa: E402
import cleanplate  # noqa: E402
import collage  # noqa: E402
import cv2  # noqa: E402
import matchmove  # noqa: E402
import numpy as np  # noqa: E402
import optics  # noqa: E402
import timeline  # noqa: E402
import timeplay  # noqa: E402

RNG = np.random.default_rng(4)
WALL = np.clip(cv2.resize(np.float32(RNG.random((32, 18, 3))), (180, 320), interpolation=cv2.INTER_CUBIC), 0, 1)


def person(x):
    m = np.zeros((320, 180), np.float32)
    m[120:300, x:x + 50] = 1
    return np.where(m[..., None] > 0, np.float32([.8, .2, .1]), WALL), m


class Glass(unittest.TestCase):
    def test_each_kind_bends_the_place_and_none_bends_the_artist(self):
        im, m = person(60)
        for k, f in optics.KINDS.items():
            out = f(im, 1, n=5)
            self.assertEqual(out.shape, im.shape, k)
            self.assertGreater(np.abs(out - im).mean(), .005, k)
            kept = optics.protect(im, out, m)
            self.assertLess(np.abs(kept - im)[150:270, 75:95].max(), .02, k)

    def test_the_lens_leaves_the_middle_and_darkens_the_corners(self):
        grey = np.full((320, 180, 3), .5, np.float32)
        out = optics.lens(grey)
        self.assertLess(abs(out[160, 90, 0] - .5), .02)
        self.assertLess(out[2, 2, 0], .45)


class Time(unittest.TestCase):
    def test_the_artist_stays_live_while_the_world_bends(self):
        world = [np.full((320, 180, 3), i / 20, np.float32) for i in range(20)]
        self.assertAlmostEqual(float(timeplay.freeze(world, 15, 4).mean()), .2, 5)
        self.assertAlmostEqual(float(timeplay.step(world, 11, 4).mean()), .4, 5)
        s = timeplay.slit(world, 15, 8)
        self.assertGreater(s[0].mean(), s[-1].mean() + .3)
        im, m = person(60)
        self.assertTrue(np.allclose(timeplay.live(im, world[3], m)[m > 0], im[m > 0]))

    def test_freeze_refuses_a_world_with_the_artist_in_it(self):
        r = subprocess.run([sys.executable, str(HERE / "effects/timeplay.py"), "freeze", "--in", "a.mov", "--out", "never.mov", "--mattes", "m"], capture_output=True, text=True)
        self.assertIn("--place", r.stderr)


class Place(unittest.TestCase):
    def test_the_wall_comes_back_where_it_was_seen(self):
        shots = [person(x) for x in (10, 70, 125)]
        plate, guess = cleanplate.rebuild([a for a, _ in shots], [m for _, m in shots])
        self.assertEqual(guess.mean(), 0)
        self.assertLess(np.abs(plate - WALL).max(), .01)

    def test_what_was_never_seen_is_marked(self):
        im, m = person(60)
        _, guess = cleanplate.rebuild([im, im], [m, m])
        self.assertTrue(guess[150, 80] and not guess[20, 20])

    def test_a_moving_wall_is_followed(self):
        big = np.uint8(np.clip(cv2.resize(np.float32(RNG.random((60, 40))), (480, 720), interpolation=3), 0, 1) * 255)
        true = [np.array([[1 + .001 * i, .0006 * i, .7 * i], [-.0006 * i, 1 + .001 * i, -.4 * i], [0, 0, 1]]) for i in range(20)]
        got = matchmove.follow([cv2.warpPerspective(big, h, (480, 720), borderMode=cv2.BORDER_REFLECT) for h in true], [np.full((720, 480), 255, np.uint8)] * 20)
        p = np.float32([[[100, 100]], [[380, 600]]])
        for (a, _), b in zip(got, true):
            self.assertLess(np.abs(cv2.perspectiveTransform(p, a) - cv2.perspectiveTransform(p, b)).max(), .5)

    def test_a_blank_wall_is_refused(self):
        with self.assertRaises(ValueError):
            matchmove.follow([np.full((200, 200), 90, np.uint8)] * 2, [np.full((200, 200), 255, np.uint8)] * 2)

    def test_paper_has_an_edge_and_arrives_on_its_frame(self):
        im, m = person(60)
        for kind in ("scissors", "torn"):
            paper, ink = collage.cut(m, kind)
            self.assertGreater(paper.sum(), m.sum(), kind)
        with tempfile.TemporaryDirectory() as d:
            cv2.imwrite(d + "/a.png", np.uint8(im * 255))
            spec = {"size": [180, 320], "pieces": [{"image": "a.png", "at": [90, 160], "height": 160, "cut": "torn", "enter": {"frame": 4, "from": [-300, 0]}}]}
            before, after = (collage.make(spec, Path(d), f) for f in (3, 20))
        self.assertLess(before.std(), .1)
        self.assertGreater(np.abs(after - before)[120:200, 60:120].mean(), .05)


class Guards(unittest.TestCase):
    KEEP = "/Volumes/X/AURA/Projects/p/07_Delivery/a.mov"

    def test_kept_versions_cannot_be_lost(self):
        for c in (f"rm {self.KEEP}", f"cd /tmp && rm -f '{self.KEEP}'", f"D=/Volumes/X/AURA/Projects/p/07_Delivery\nrm $D/a.mov", f"mv {self.KEEP} /tmp/"):
            self.assertTrue(checks.guard(c), c)
        for c in ("rm /tmp/a.mov", f"ls {self.KEEP}", f"mv /tmp/a.mov {self.KEEP}", "echo hi"):
            self.assertEqual(checks.guard(c), [], c)

    def test_feedback_is_noticed_and_ordinary_talk_is_not(self):
        say = lambda t: subprocess.run([sys.executable, str(HERE / "checks.py"), "hook"], input=json.dumps({"hook_event_name": "UserPromptSubmit", "prompt": t}),
                                       capture_output=True, text=True).stdout
        self.assertIn("learn.py", say("good stuff on that, too fast though"))
        self.assertEqual(say("list all the agents"), "")

    def test_a_black_movie_is_caught_by_itself(self):
        with tempfile.TemporaryDirectory() as d:
            c = f"ffmpeg -f lavfi -i color=black:s=180x320:r=30:d=1 {d}/x.mp4"
            subprocess.run(c.split() + ["-v", "error"], check=True, stdin=subprocess.DEVNULL, capture_output=True)
            with mock.patch.object(checks, "first_use", lambda p: []):
                self.assertIn("Black picture", " ".join(checks.made(c, d)))


class Sound(unittest.TestCase):
    """A made-up 30 second song with different left and right sides, changed in ways the old check could not hear."""

    def test_late_and_one_sided_changes_are_heard(self):
        t = np.arange(30 * 44100) / 44100
        rng = np.random.default_rng(2)
        beat = np.repeat(rng.uniform(.3, 1, 120), 44100 // 4)[:len(t)]
        song = np.stack([np.sin(2 * np.pi * (200 + 40 * np.sin(t)) * t) * beat, np.sin(2 * np.pi * (330 + 25 * np.cos(t * .7)) * t) * beat], 1) * .4
        late, mute, flip, swap, quiet = (song.copy() for _ in range(5))
        late[25 * 44100:27 * 44100] = late[5 * 44100:7 * 44100]
        mute[24 * 44100:, 1] = 0
        flip[:, 1] *= -1
        swap = swap[:, ::-1]
        quiet[22 * 44100:] *= .5
        with tempfile.TemporaryDirectory() as d:
            def save(name, x, *how):
                p = f"{d}/{name}"
                subprocess.run(["ffmpeg", "-v", "error", "-f", "s16le", "-ar", "44100", "-ac", "2", "-i", "-", *how, p], check=True, input=np.int16(x * 32767).tobytes())
                return p
            real = save("real.wav", song)
            self.assertEqual(checks.sound(save("same.wav", song), real, 0), [])
            self.assertEqual(checks.sound(save("phone.m4a", song, "-c:a", "aac", "-b:a", "256k"), real, 0), [])
            self.assertEqual(checks.sound(save("part.wav", song[10 * 44100:]), real, 10), [])
            for name, x, word in (("late", late, "differs"), ("mute", mute, "Right side is missing"), ("flip", flip, "upside down"), ("swap", swap, "does not match"),
                                  ("quiet", quiet, "changes level")):
                self.assertIn(word, " ".join(checks.sound(save(name + ".wav", x), real, 0)), name)


class Timeline(unittest.TestCase):
    def test_build_check_and_compare(self):
        with tempfile.TemporaryDirectory() as d:
            clip = d + "/a.mov"
            subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-f", "lavfi", "-i", "testsrc=s=180x320:r=30:d=2", "-f", "lavfi", "-i", "sine=d=2", "-shortest", clip], check=True)
            cut = lambda n, at: {"fps": 30, "name": "t", "audio": {"file": clip, "in": at}, "shots": [{"id": "S01", "file": clip, "in": 0, "frames": n}]}
            for name, c in (("a", cut(50, 0)), ("b", cut(40, 0)), ("c", cut(50, 5))):
                timeline.otio.adapters.write_to_file(timeline.build(c), f"{d}/{name}.otio")
            self.assertEqual(timeline.check(d + "/a.otio"), [])
            self.assertNotIn("file:/", Path(d, "a.otio").read_text())  # PE-003-B: Resolve 21.2.2 refuses a timeline with file:// media
            self.assertIn("S01: frames 50 to 40", timeline.compare(d + "/a.otio", d + "/b.otio"))
            self.assertTrue(any("SONG CHANGED" in x for x in timeline.compare(d + "/a.otio", d + "/c.otio")))
            with self.assertRaises(ValueError):
                timeline.build(cut(500, 0))

    def test_pe003a_build_counts_real_frames(self):
        with tempfile.TemporaryDirectory() as d:
            def film(name, rate, *how):
                p = f"{d}/{name}.mov"
                subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-f", "lavfi", "-i", f"testsrc=s=96x96:r={rate}:d=2.002", *how, p], check=True)
                return p

            def cut(file, n, fps, **more):
                return {"fps": fps, "name": "t", "shots": [dict(id="S01", file=file, **{"in": 0}, frames=n, **more)]}
            slow = film("slow", "24000/1001")
            p = f"{d}/slow.otio"
            timeline.otio.adapters.write_to_file(timeline.build(cut(slow, 48, "24000/1001")), p)
            self.assertEqual(timeline.check(p), [])
            r = timeline.Reader(p)
            self.assertEqual((str(r.rate), r.tracks[0]["items"][0]["spare"], r.notes), ("24000/1001", (0, 0), []))
            for bad in (cut(slow, 49, "24000/1001"), cut(slow, 48, 23.976), cut(slow, 47.5, "24000/1001"),
                        cut(slow, 48, "24000/1001", markers=[dict(at=48, name="late")])):
                with self.assertRaises(ValueError):
                    timeline.build(bad)
            jumpy = film("jumpy", 30, "-vf", "select='lt(n,20)+not(mod(n,3))'", "-fps_mode", "vfr")
            with self.assertRaisesRegex(ValueError, "changes its frame rate"):
                timeline.build(cut(jumpy, 20, 30))
            p = f"{d}/jumpy.otio"
            timeline.otio.adapters.write_to_file(timeline.build(cut(jumpy, 20, 30, uneven=True)), p)
            self.assertIn(("mapped", "S01", "the clip's own frame rate changes"), timeline.Reader(p).notes)


if __name__ == "__main__":
    unittest.main()
