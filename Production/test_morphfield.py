"""Distance-field maths against shapes with a known answer. Needs numpy from the media drive; no Blender. D04-02."""
import math
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parent / "effects"))
import morphfield as f  # noqa: E402
import morphplan  # noqa: E402
import numpy as np  # noqa: E402

CELL = .02
GRID = morphplan.plan((-.8, -.3, 0), (.8, .3, .8), CELL, .12, 512, 8)
P = f.points(GRID)
SPHERE = 4 / 3 * math.pi * .2 ** 3


def block(lo, hi):
    """A box of 12 triangles facing outward."""
    p = np.float32([[x, y, z] for x in (lo[0], hi[0]) for y in (lo[1], hi[1]) for z in (lo[2], hi[2])])
    return p, np.array([[0, 1, 3], [0, 3, 2], [4, 6, 7], [4, 7, 5], [0, 4, 5], [0, 5, 1], [2, 3, 7], [2, 7, 6], [0, 2, 6], [0, 6, 4], [1, 5, 7], [1, 7, 3]])


class Fields(unittest.TestCase):
    def test_d0402_known_shapes_have_their_known_volume_and_sides(self):
        for d, real in ((f.ball(P, (0, 0, .4), .2), SPHERE), (f.torus(P, (0, 0, .4), .25, .08), 2 * math.pi ** 2 * .25 * .08 ** 2),
                        (f.bar(P, (-.3, 0, .4), (.3, 0, .4), .08), math.pi * .08 ** 2 * .6 + 4 / 3 * math.pi * .08 ** 3)):
            self.assertAlmostEqual(f.volume(d, CELL) / real, 1, delta=.02)
            f.check(d, GRID["size"])
        ring = f.torus(P, (0, 0, .4), .25, .08)
        at = lambda *x: ring[tuple(int(round((v - o) / CELL)) for v, o in zip(x, GRID["low"]))]
        self.assertGreater(at(0, 0, .4), 0)  # the hole
        self.assertLess(at(.25, 0, .4), 0)  # the metal
        self.assertGreater(at(0, .25, .4), 0)  # and it stands up, not lies down

    def test_d0402_broken_fields_are_refused(self):
        good = f.ball(P, (0, 0, .4), .2)
        hurt = good.copy()
        hurt[3, 3, 3] = np.nan
        for bad, why in ((hurt, "not numbers"), (-good, "swapped"), (good + 9, "no inside"), (f.ball(P, (.9, 0, .4), .2), "edge of the grid")):
            with self.assertRaisesRegex(ValueError, why):
                f.check(bad)
        with self.assertRaisesRegex(ValueError, "the grid is"):
            f.check(good, (3, 3, 3))

    def test_d0402_the_ends_are_exact_and_the_same_shape_never_moves(self):
        a, b = f.ball(P, (-.4, 0, .3), .2), f.torus(P, (.2, 0, .4), .25, .08)
        v = [f.volume(x, CELL) for x in (a, b)]
        for level in ("zero", "volume"):
            for u, want in ((0, a), (1, b), (1.07, b)):
                got, at, _ = f.mix(a, b, u, CELL, level, v)
                self.assertLess(np.abs(got - want).max() + abs(at), 1e-5)
            for u in (.2, .5, .9):
                got, at, _ = f.mix(a, a, u, CELL, level, [v[0]] * 2)
                self.assertLess(np.abs(got - at - a).max(), 1e-5)

    def test_d0402_shapes_apart_vanish_at_zero_and_keep_their_weight_by_volume(self):
        a, b = f.ball(P, (-.5, 0, .4), .2), f.ball(P, (.5, 0, .4), .2)
        v = [f.volume(x, CELL) for x in (a, b)]
        old, _, _ = f.mix(a, b, .5, CELL, "zero", v)
        self.assertFalse((old < 0).any())  # the fault this work is about
        for u in np.linspace(0, 1, 11):
            d, at, want = f.mix(a, b, u, CELL, "volume", v)
            self.assertAlmostEqual(f.volume(d, CELL, at) / want, 1, places=4)

    def test_d0402_a_volume_that_cannot_fit_is_refused(self):
        a = f.ball(P, (0, 0, .4), .2)
        for want in (0, -1, 99, float("nan")):
            with self.assertRaises(ValueError):
                f.level_for(a, CELL, want)
        with self.assertRaises(ValueError):
            f.mix(a, a, float("nan"), CELL, "volume", [1, 1])

    def test_d0402_a_band_too_narrow_to_trust_is_noticed(self):
        a, b = f.ball(P, (-.1, 0, .4), .2), f.ball(P, (.1, 0, .4), .2)
        d = (a + b) / 2
        self.assertFalse(f.thin(a, b, d, 0, 20, CELL))
        self.assertTrue(f.thin(np.clip(a, -.06, .06), np.clip(b, -.06, .06), d, 0, 3, CELL))

    def test_d0402_material_starts_at_one_and_ends_at_the_other_without_going_back(self):
        a, b = f.ball(P, (-.2, 0, .4), .2), f.ball(P, (.2, 0, .4), .2)
        own = f.owner(a, b, .08)
        self.assertTrue((f.material(own, 0) == 0).all() and (f.material(own, 1) == 1).all())
        seen = [f.material(own, u) for u in np.linspace(0, 1, 21)]
        self.assertTrue(all((y >= x).all() for x, y in zip(seen, seen[1:])))
        self.assertLess(max(np.abs(y - x).max() for x, y in zip(seen, seen[1:])), .08)
        half = seen[8]
        self.assertGreater(half[b < a].mean(), half[a < b].mean())  # the second shape's side turns first


class Meshes(unittest.TestCase):
    def test_d0402_a_known_block_is_measured_exactly_in_any_order(self):
        p, t = block((5, 5, 5), (7, 6, 5.5))
        m = f.measure(p, t)
        self.assertAlmostEqual(m["volume"], 1, places=5)
        self.assertEqual((m["pieces"], m["bubbles"], m["holes"], m["open_edges"]), (1, 0, 0, 0))
        mix = np.random.default_rng(4).permutation(8)
        again = f.measure(p[mix], np.argsort(mix)[t[::-1]])
        self.assertAlmostEqual(again["volume"], 1, places=5)
        self.assertEqual(again["pieces"], 1)

    def test_d0402_the_order_of_the_input_does_not_matter(self):
        p, t = block((0, 0, 0), (1, 1, 1))
        rng = np.random.default_rng(4)
        mix, order = rng.permutation(8), rng.permutation(12)
        p2, t2 = p[mix], np.roll(np.argsort(mix)[t[order]], 1, axis=1)
        self.assertEqual(f.fingerprint(*f.weld(p, t)), f.fingerprint(*f.weld(p2, t2)))
        self.assertNotEqual(f.fingerprint(*f.weld(p, t)), f.fingerprint(*f.weld(p, t[:, ::-1])))  # facing still counts

    def test_d0402_pieces_pockets_openings_and_reversal_are_told_apart(self):
        a, b, inner = block((0, 0, 0), (1, 1, 1)), block((2, 0, 0), (3, 1, 1)), block((.4, .4, .4), (.6, .6, .6))
        two = np.concatenate([a[0], b[0]]), np.concatenate([a[1], b[1] + 8])
        hollow = np.concatenate([a[0], inner[0]]), np.concatenate([a[1], inner[1][:, ::-1] + 8])
        self.assertEqual(f.measure(*two)["pieces"], 2)
        m = f.measure(*hollow)
        self.assertEqual((m["pieces"], m["bubbles"]), (1, 1))
        self.assertAlmostEqual(m["volume"], .992, places=5)
        self.assertEqual(f.measure(a[0], a[1][1:])["open_edges"], 3)
        self.assertLess(f.measure(a[0], a[1][:, ::-1])["volume"], 0)
        self.assertEqual(f.measure(a[0], a[1][:0])["pieces"], 0)

    def test_d0402_a_ring_has_one_hole(self):
        n, k = 24, 8
        a, b = np.meshgrid(np.arange(n) * 2 * np.pi / n, np.arange(k) * 2 * np.pi / k, indexing="ij")
        p = np.stack([(1 + .3 * np.cos(b)) * np.cos(a), (1 + .3 * np.cos(b)) * np.sin(a), .3 * np.sin(b)], -1).reshape(-1, 3)
        i, j = (x.ravel() for x in np.meshgrid(np.arange(n), np.arange(k), indexing="ij"))
        at = lambda x, y: (x % n) * k + y % k
        t = np.concatenate([np.stack([at(i, j), at(i + 1, j), at(i + 1, j + 1)], 1), np.stack([at(i, j), at(i + 1, j + 1), at(i, j + 1)], 1)])
        m = f.measure(p, t)
        self.assertEqual((m["pieces"], m["holes"], m["open_edges"]), (1, 1, 0))

    def test_d0402_specks_are_dropped_and_counted_and_real_pieces_stay(self):
        a, speck = block((0, 0, 0), (1, 1, 1)), block((2, 0, 0), (2.1, .1, .1))
        p, t = np.concatenate([a[0], speck[0]]), np.concatenate([a[1], speck[1] + 8])
        q = np.zeros((0, 4), int)
        kept, tris, _, keep, gone = f.sweep(p, t, q, .01)
        self.assertEqual((len(kept), len(tris), int(keep.sum()), gone), (8, 12, 8, 1))
        self.assertEqual(f.sweep(p, t, q, 1e-4)[4], 0)
        with self.assertRaisesRegex(ValueError, "only specks"):
            f.sweep(*speck, q, .01)


if __name__ == "__main__":
    unittest.main()
