"""Checks for the effects tools that need no footage. Needs the media drive for the libraries."""
import sys
from pathlib import Path
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parent / "effects"))
import looks  # noqa: E402
import transition  # noqa: E402
import numpy as np  # noqa: E402


class Effects(unittest.TestCase):
    def setUp(self):
        y, x = np.mgrid[0:96, 0:54].astype(np.float32)
        self.a = np.stack([x / 53, y / 95, np.full_like(x, .2)], -1)
        self.b = self.a[::-1, ::-1] * .6

    def test_a_neutral_table_changes_nothing(self):
        g = np.linspace(0, 1, 33, dtype=np.float32)
        b, gr, r = np.meshgrid(g, g, g, indexing="ij")
        self.assertLess(np.abs(looks.use_table(self.a, np.stack([r, gr, b], -1)) - self.a).max(), 1e-3)

    def test_film_looks_load_as_tables(self):
        t = looks.hald_to_cube(looks.film("Portra 400")[0])
        self.assertEqual(t.shape, (33, 33, 33, 3))
        self.assertGreater(t[32, 32, 32].mean(), .8)  # white stays bright
        self.assertGreater(t[0, 0, 32, 0], t[0, 0, 32, 2])  # red stays red, so the axes are the right way round

    def test_focus_keeps_the_sharp_part_and_does_not_glow(self):
        im = np.zeros((96, 96, 3), np.float32)
        im[:, :48] = 1
        depth = np.zeros((96, 96), np.float32)
        depth[:, :48] = .6
        out = looks.focus(im, depth, at=.6, size=8)
        self.assertLess(np.abs(out[:, :44] - 1).max(), .01)
        self.assertLess(out[:, 56:].max(), .1)

    def test_transitions_start_and_end_on_the_clips(self):
        for name in ("Fade", "LiquidFill", "WhipPan", "InkBleed"):
            p = transition.Player(name, 54, 96)
            self.assertLess(np.abs(p.frame(self.a, self.b, 0.) - self.a).mean(), .02, name)
            self.assertLess(np.abs(p.frame(self.a, self.b, 1.) - self.b).mean(), .02, name)

    def test_temporal_matte_rejects_reveals_and_limits_correction(self):
        plate = np.ascontiguousarray(self.a)
        good = np.zeros(plate.shape[:2], np.float32)
        good[:, :27] = 1
        good[:, 27] = .5
        noisy = good.copy()
        noisy[:, 27] = .7
        stable = looks.stabilize_matte([plate]*3, [good, noisy, good])
        self.assertLess(stable[48, 27], .65)
        self.assertLessEqual(np.max(np.abs(stable - noisy)), .10001)
        np.testing.assert_array_equal(stable[good != .5], good[good != .5])
        cut = looks.stabilize_matte([1-plate, plate, plate], [good, noisy, good])
        np.testing.assert_array_equal(cut, noisy)
        # Opposing neighbours at a moving boundary must not erase the gesture.
        reveal = looks.stabilize_matte([plate]*3, [good*0, noisy, good*0+1])
        np.testing.assert_array_equal(reveal, noisy)
        with self.assertRaises(ValueError):
            looks.stabilize_matte([plate]*3, [good, noisy, good[:-1]])

    def test_incised_type_obeys_tool_travel_and_stays_local(self):
        surface = np.full_like(self.a, .3)
        text = np.zeros(surface.shape[:2], np.float32)
        text[40:60, 6:48] = 1
        sweep = self.a[..., 0]
        np.testing.assert_array_equal(looks.incise(surface, text, sweep, 0), surface)
        half = looks.incise(surface, text, sweep, .5)
        self.assertGreater(half[49, 15, 0], .7)
        np.testing.assert_array_equal(half[:, 40:], surface[:, 40:])
        done = looks.incise(surface, text, sweep, 1)
        self.assertGreater(done[49, 41, 0], .7)
        self.assertLess(done[39, 19, 0], surface[39, 19, 0])
        self.assertGreater(done[60, 19, 0], surface[60, 19, 0])
        with self.assertRaises(ValueError):
            looks.incise(surface, text, sweep[:-1], .5)

    def test_boundary_keeps_identity_and_thin_edges(self):
        mask = np.zeros(self.a.shape[:2], np.float32)
        mask[:, :30] = 1
        mask[:, 30:32] = .5
        mask[:, 38] = .15
        rgb, alpha = looks.boundary_pass(self.a, mask, self.b, width=8)
        np.testing.assert_array_equal(rgb[:, :20], self.a[:, :20])
        np.testing.assert_array_equal(alpha[mask == 0], 0)
        self.assertTrue((alpha[:, 38] > .075).all())
        self.assertGreater(np.abs(rgb[:, 29] - self.a[:, 29]).mean(), .001)
        dark, original = looks.boundary_pass(self.a, mask, self.b * 0, clean=False)
        np.testing.assert_array_equal(dark, self.a)
        np.testing.assert_array_equal(original, mask)
        with self.assertRaises(ValueError):
            looks.boundary_pass(self.a, mask[::2], self.b)

    def test_unknown_names_are_refused(self):
        with self.assertRaises(ValueError):
            transition.shader("../../etc/passwd")
        with self.assertRaises(ValueError):
            transition.Player("Fade", 54, 96, {"nope": "1"})


if __name__ == "__main__":
    unittest.main()
