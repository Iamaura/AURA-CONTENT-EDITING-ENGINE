"""Checks for the legibility tool. Uses drawn shapes, no footage. Needs the media drive for OpenCV and the font."""
import json
import sys
from pathlib import Path
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parent / "effects"))
import typecheck as t  # noqa: E402
import numpy as np  # noqa: E402
import source  # noqa: E402

CFG = {"cues": {"start": 0, "end": 29}, "face": [360, 1200, 680, 1700],
       "words": [{"text": "OUT", "box": [150, 150, 930, 750], "sung": 10}]}


class Legibility(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        a = next(x for x in source.library() if x["ref"] == "fonts:anton")
        cls.font = next(p for p in (Path(a["root"]) / f[a["key"]] for f in a["files"]) if p.suffix == ".ttf")
        cls.word = np.max([m for _, m in t.letters(CFG["words"][0], cls.font)], 0)

    def check(self, first=8, last=29, cover=None, ink=(.8, .1, .05), front=None):
        done = {str(n): {"OUT": float(first <= n <= last), "push": 0} for n in range(30)}
        words = {"complete": done, "distance": {"OUT": 10}}
        empty = np.zeros_like(self.word)
        pic = np.float32([.05, .08, .2]) * (1 - self.word[..., None]) + np.float32(ink) * self.word[..., None]
        return t.report(CFG, words, lambda n: empty if cover is None else cover, lambda n: pic.astype(np.float32), lambda n: front, [self.font])

    def test_a_clear_word_passes(self):
        r = self.check()
        self.assertEqual(r["fix"], [])
        self.assertEqual(r["words"][0]["read_frames"], 22)

    def test_a_flash_is_too_short(self):
        self.assertIn("Hold it longer", self.check(8, 12)["fix"][0])

    def test_late_words_are_named(self):
        self.assertIn("Lock it earlier", self.check(18)["fix"][0])

    def test_a_hidden_letter_is_named(self):
        cover = np.zeros_like(self.word)
        cover[:, :130] = 1
        self.assertIn("covers too much of 1O", self.check(cover=cover)["fix"][0])

    def test_matching_colours_fail(self):
        self.assertTrue(any("too close" in x for x in self.check(ink=(.06, .09, .2))["fix"]))

    def test_pieces_over_the_face_fail(self):
        self.assertTrue(any("face" in x for x in self.check(front=np.ones_like(self.word))["fix"]))


if __name__ == "__main__":
    unittest.main()
