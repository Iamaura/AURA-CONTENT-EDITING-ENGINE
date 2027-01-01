"""Every join must begin exactly on A and end exactly on B. Uses drawn frames, no footage. Needs the media drive."""
import sys
from pathlib import Path
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parent / "effects"))
import joins as j  # noqa: E402
import numpy as np  # noqa: E402

W, H = 180, 320


class Joins(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        y, x = np.mgrid[0:H, 0:W].astype(np.float32)
        cls.a = np.stack([x / W, y / H, np.full_like(x, .15)], -1)
        cls.b = np.stack([np.full_like(x, .1), x / W, 1 - y / H], -1)
        cls.font = j.font()
        cls.word = j.text("GOLD", [10, 60, 170, 130], (W, H), cls.font)
        cls.glyph = j.text("L", [40, 60, 140, 260], (W, H), cls.font)

    def run_move(self, name, t):
        return j.MOVES[name](self.a, self.b, t, word=self.word, glyph=self.glyph, n=0)

    def test_ends_are_exact(self):
        for name in j.MOVES:
            self.assertLess(np.abs(self.run_move(name, 0.) - self.a).max(), .01, name)
            self.assertLess(np.abs(self.run_move(name, 1.) - self.b).max(), .01, name)

    def test_nothing_jumps_at_the_ends(self):
        for name in j.MOVES:
            self.assertLess(np.abs(self.run_move(name, .01) - self.a).mean(), .06, name)
            self.assertLess(np.abs(self.run_move(name, .99) - self.b).mean(), .06, name)

    def test_the_middle_is_a_real_picture(self):
        for name in j.MOVES:
            m = self.run_move(name, .5)
            self.assertEqual(m.shape, self.a.shape, name)
            self.assertTrue(np.isfinite(m).all(), name)
            self.assertGreater(np.abs(m - self.a).mean(), .03, name)
            self.assertGreater(np.abs(m - self.b).mean(), .03, name)

    def test_portal_refuses_a_word_without_a_hole(self):
        with self.assertRaises(ValueError):
            j.hole(j.text("FULL", [10, 60, 170, 130], (W, H), self.font))

    def test_letter_refuses_a_shape_that_cannot_hide_the_change(self):
        with self.assertRaises(ValueError):
            j.stem(j.text("S", [40, 60, 140, 260], (W, H), self.font))

    def test_still_changes_only_on_the_cue(self):
        m = np.zeros((H, W), np.float32)
        m[100:, 50:130] = 1
        f = [j.still(self.a, m, [self.a, self.b], n, [5]) for n in (0, 4, 5)]
        self.assertLess(np.abs(f[0] - f[1]).max(), 1e-6)
        self.assertGreater(np.abs(f[1][:60] - f[2][:60]).mean(), .1)


if __name__ == "__main__":
    unittest.main()
