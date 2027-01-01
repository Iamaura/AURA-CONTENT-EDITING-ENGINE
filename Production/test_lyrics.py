"""LY: times are measured or missing, never made up. Every word and sound here is invented for the test."""
from fractions import Fraction as F
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parent))
import av  # noqa: E402
import lyrics as ly  # noqa: E402

WRITTEN = "[Verse]\nSilver river running under seven quiet bridges\nhold the lantern higher"
TRUE = [(w, 1 + i * .5) for i, w in enumerate("silver river running under seven quiet bridges hold the lantern higher".split())]


def heard(change=None, drop=(), add=()):
    rows = [dict(word=w, start=t, end=t + .4, sure=.9) for w, t in TRUE if w not in drop]
    for r in rows:
        r.update((change or {}).get(r["word"], {}))
    return {"words": [*rows, *add]}


class Align(unittest.TestCase):
    def test_ly01_a_clean_take_lines_up(self):
        c = ly.align(heard(), WRITTEN)
        self.assertEqual([w["word"].casefold() for w in c["words"]], [w for w, _ in TRUE])
        self.assertEqual([w["start"] for w in c["words"]], [t for _, t in TRUE])
        self.assertTrue(all(not w["flags"] for w in c["words"]))

    def test_ly01_a_missing_word_gets_no_time(self):
        c = ly.align(heard(drop=("under", "lantern")), WRITTEN)
        gone = [w for w in c["words"] if w["start"] is None]
        self.assertEqual([w["word"] for w in gone], ["under", "lantern"])
        self.assertTrue(all(w["flags"] == ["not heard"] and w["end"] is None for w in gone))
        self.assertIn("no time", ly.ready(c, [gone[0]["id"]])[0])

    def test_ly01_ad_libs_overlaps_and_doubt_are_flagged(self):
        d = heard({"seven": {"sure": .3}, "quiet": {"word": "quite"}, "the": {"start": 4.6}})
        d["words"].insert(3, dict(word="woah", start=2.42, end=2.5, sure=.8))
        by = {w["word"]: w for w in ly.align(d, WRITTEN)["words"]}
        self.assertIn("not in the written lyrics", by["woah"]["flags"])
        self.assertIn("unsure", by["seven"]["flags"])
        self.assertIn("heard as something else", by["quiet"]["flags"])
        self.assertIn("overlaps the word before", by["the"]["flags"])

    def test_ly01_a_different_word_is_never_called_a_match(self):
        c = ly.align(heard({"lantern": {"word": "money"}}), WRITTEN)
        self.assertIsNone(next(w for w in c["words"] if w["word"] == "lantern")["start"])

    def test_ly01_numbers_and_punctuation(self):
        c = ly.align(heard({"seven": {"word": "7,"}}), WRITTEN)
        self.assertEqual([w["flags"] for w in c["words"] if w["word"] == "seven"], [[]])

    def test_ly01_only_a_person_can_clear_a_word(self):
        for source in (WRITTEN, None):
            c = ly.add_frames(ly.align(heard(), source), ly.steady(30, 300))
            self.assertIn("not been checked", ly.ready(c, [1])[0])
            with self.assertRaises(ValueError):
                ly.mark(c, 1, 1.02, " ")
            ly.mark(c, 1, 1.02, "listener")
            self.assertIn("no frame", ly.ready(c, [1])[0])  # the old frame is gone with the old time
            ly.add_frames(c, ly.steady(30, 300))
            self.assertEqual(ly.ready(c, [1]), [])
            self.assertEqual(c["words"][0]["history"][0]["start"], 1)
            self.assertTrue(ly.ready(c, [1, 2]) and ly.ready(c, []) and ly.ready(c, [99]))

    def test_ly01_a_broken_draft_is_refused(self):
        for bad in ({"start": None}, {"start": "1"}, {"end": 0}, {"start": True}, {"start": float("nan")}):
            with self.assertRaises(ValueError):
                ly.align(heard({"river": bad}), WRITTEN)


class Time(unittest.TestCase):
    def test_ly02_exact_at_every_rate_after_an_hour(self):
        for rate in ("24000/1001", "24", "25", "30000/1001", "30", "48", "50", "60000/1001", "60"):
            r = F(rate)
            n0 = int(r * 3600)
            times = [n / r for n in range(n0 - 50, n0 + 50)]  # the hour mark; the count from zero is added back
            for n in (n0 - 50, n0, n0 + 49):
                for start in (n / r, float(n / r), n / r + 1 / r - F(1, 10000)):
                    self.assertEqual(av.frame_at(times, start) + n0 - 50, n, rate)
            self.assertEqual(ly.steady(rate, 1000)[999], 999 / r)

    def test_ly02_a_rounded_rate_would_drift(self):
        """Why rates stay fractions: calling 30000/1001 thirty is more than a hundred frames out after an hour."""
        self.assertGreater(3600 * 30 - int(3600 * F(30000, 1001)), 100)

    def test_ly02_uneven_clips_use_their_own_times(self):
        times = [F(n, 30) if n < 20 else F(20, 30) + F(n - 20, 15) for n in range(60)]
        c = ly.add_frames({"words": [dict(start=t, flags=[]) for t in (.5, 1.0, 2.0, 99.0, -1, None)]}, times)
        self.assertEqual([w["frame"] for w in c["words"]], [15, 25, 40, None, None, None])
        self.assertIn("outside the clip", c["words"][3]["flags"])

    def test_ly02_distance_from_hand_marks(self):
        r = ly.compare(ly.align(heard(), WRITTEN), [(w, F(str(t))) for w, t in TRUE])
        self.assertTrue(r["complete"] and r["worst"] == 0)
        r = ly.compare(ly.align(heard({"seven": {"start": 3.2, "end": 3.6}, "hold": {"start": 4.45}}), WRITTEN), TRUE)
        self.assertFalse(r["complete"])
        self.assertEqual([(x["mark"], x["frames"]) for x in r["outside"]], [(5, 6.0)])  # six frames late; hold is 1.5 and allowed
        r = ly.compare(ly.align(heard(drop=("hold",)), WRITTEN), TRUE)
        self.assertEqual((r["not_found"], r["complete"]), (1, False))

    @unittest.skipUnless(shutil.which("ffmpeg"), "FFmpeg is not on this machine")
    def test_ly02_frames_from_a_real_uneven_file(self):
        with tempfile.TemporaryDirectory() as d:
            p = d + "/v.mp4"
            subprocess.run(["ffmpeg", "-v", "error", "-f", "lavfi", "-i", "testsrc=s=96x160:r=30:d=2", "-vf", "setpts='(N+gte(N,20)*3)/30/TB'", "-fps_mode", "vfr", "-c:v", "libx264", p],
                           check=True, stdin=subprocess.DEVNULL, capture_output=True)
            t = av.clock(p)
            self.assertEqual((av.frame_at(t, 19 / 30), av.frame_at(t, 22 / 30), av.frame_at(t, 23 / 30), av.frame_at(t, 1.5)), (19, 19, 20, 42))


@unittest.skipUnless(shutil.which("ffmpeg"), "FFmpeg is not on this machine")
class Brief(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.t = tempfile.TemporaryDirectory()
        cls.clip = Path(cls.t.name) / "take.wav"
        subprocess.run(["ffmpeg", "-v", "error", "-f", "lavfi", "-i", "sine=d=10", str(cls.clip)], check=True, stdin=subprocess.DEVNULL)

    @classmethod
    def tearDownClass(cls):
        cls.t.cleanup()

    def good(self, **change):
        obs = [dict(id=i, kind=k, **{"from": i, "to": i + 1}, what="made up", by="test") for i, k in enumerate(("heard", "seen", "seen", "measured"))]
        return {"source": {"path": str(self.clip), "sha256": av.fingerprint(self.clip)}, "observations": obs, "readings": [{"from": [0], "means": "made up"}],
                "concepts": [dict(id="a", rule="nothing has weight until he names it", uses=[0, 1]), dict(id="b", rule="each lamp is a word switching on", uses=[0, 2]),
                             dict(id="c", rule="the lens only goes where a hand has pointed", uses=[1, 3])], **change}

    def test_ly03_a_brief_that_stands_on_the_take(self):
        self.assertEqual(ly.brief(self.good()), [])
        self.assertIn("has not chosen", " ".join(ly.brief(self.good(), "chosen")))
        self.assertEqual(ly.brief(self.good(choice=dict(concept="b", said="that one", date="2027-01-01")), "chosen"), [])

    def test_ly03_a_brief_that_does_not(self):
        g = self.good()
        for change, text in (({"source": {"path": str(self.clip), "sha256": "0"}}, "different version"), ({"source": {"path": "/nowhere"}}, "not there"),
                             ({"observations": g["observations"][:1]}, "one thing seen"), ({"concepts": g["concepts"][:2]}, "Three concepts"),
                             ({"concepts": [*g["concepts"][:2], dict(id="c", rule="nothing has weight until she names it", uses=[0, 1])]}, "nearly the same"),
                             ({"concepts": [*g["concepts"][:2], dict(id="c", rule="a fresh idea entirely", uses=[0, 77])]}, "real observations"),
                             ({"observations": [*g["observations"], dict(id=9, kind="seen", what="x", by="t", **{"from": 50, "to": 60})]}, "inside the take"),
                             ({"readings": [{"from": [], "means": "x"}]}, "which observations")):
            self.assertIn(text, " ".join(ly.brief(self.good(**change))), change)

    def test_ly03_what_is_printed_has_no_lyrics_in_it(self):
        d = Path(self.t.name)
        (d / "draft.json").write_text(json.dumps(heard(drop=("under",))))
        (d / "w.txt").write_text(WRITTEN)
        (d / "m.csv").write_text("word,seconds\n" + "\n".join(f"{w},{t + .2}" for w, t in TRUE))
        out = ""
        for a in (["align", d / "draft.json", "--lyrics", d / "w.txt", "--out", d / "cues.json"], ["compare", d / "cues.json", d / "m.csv", "--all"], ["ready", d / "cues.json", "--words", "1,4"]):
            r = subprocess.run([sys.executable, ly.__file__, *map(str, a)], capture_output=True, text=True)
            self.assertLess(r.returncode, 2, r.stderr)
            out += r.stdout + r.stderr
        for w, _ in TRUE:
            if w != "the":
                self.assertNotIn(w, out.casefold())


if __name__ == "__main__":
    unittest.main()
