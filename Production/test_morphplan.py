"""Shape-change planning, timing and judging, on invented numbers. Needs nothing but Python. D04-02."""
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parent / "effects"))
import morphplan as m  # noqa: E402

BALL = {"pieces": 1, "holes": 0, "volume": .1}
RING = {"pieces": 1, "holes": 1, "volume": .04}


def rows(**change):
    out = []
    for i in range(11):
        u = i / 10
        out.append({"u": u, "pieces": 1, "holes": int(u > .5), "volume": .1 - .06 * u, "target": .1 - .06 * u, "open_edges": 0,
                    "step": .01 if i else None, "dust": 0, "under_floor": 0, **({"gap": .001} if i in (0, 10) else {})})
    for i, v in change.items():
        out[int(i[1:])].update(v)
    return out


class Plan(unittest.TestCase):
    def test_d0402_size_and_memory_are_known_before_anything_is_made(self):
        g = m.plan((0, 0, 0), (1, 1, 1), .1, .2, 100, 2)
        self.assertEqual((g["size"], g["cells"]), ([15] * 3, 3375))
        self.assertAlmostEqual(m.plan((0, 0, 0), (2.55, 2.55, 2.55), .01, 0, 4096, 2)["one_field_mb"], 64, delta=1)  # 256 cubed, 4 bytes each
        half = m.plan((0, 0, 0), (1, 1, 1), .005, 0, 4096, 8)["cells"] / m.plan((0, 0, 0), (1, 1, 1), .01, 0, 4096, 8)["cells"]
        self.assertAlmostEqual(half, 8, delta=.2)  # half the cell, eight times the cost

    def test_d0402_too_big_is_refused_and_never_made_coarser(self):
        with self.assertRaisesRegex(ValueError, "limit is 256 MB.*choose a cell of") as e:
            m.plan((0, 0, 0), (1, 1, 1), .002, .1, 256, 16)
        near = float(str(e.exception).split("cell of ")[1].split(" m")[0])
        self.assertLessEqual(m.plan((0, 0, 0), (1, 1, 1), near, .1, 256, 16)["peak_mb"], 256)
        self.assertEqual(m.plan((0, 0, 0), (1, 1, 1), .02, .1, 256, 16)["cell"], .02)

    def test_d0402_a_wide_band_costs_more(self):
        a, b = (m.plan((0, 0, 0), (1, 1, 1), .02, .1, 4096, k)["peak_mb"] for k in (8, 60))
        self.assertGreater(b, 2 * a)

    def test_d0402_a_dense_mesh_counts_too(self):
        self.assertGreater(m.plan((0, 0, 0), (.6, .6, .6), .03, .12, 1024, 16, 655360)["peak_mb"], 141.5)  # measured by the reviewer
        with self.assertRaisesRegex(ValueError, "lighter mesh"):
            m.plan((0, 0, 0), (.6, .6, .6), .03, .12, 64, 16, 655360)
        for band in (-5, .5, float("nan")):
            with self.assertRaises(ValueError):
                m.plan((0, 0, 0), (1, 1, 1), .05, .1, 99, band)

    def test_d0402_the_estimate_covers_what_was_measured(self):
        # cell, size in cells without the edge, band, MB once measured above Blender's own; test_morphhost.py measures afresh (morphlab.py cost, M1, Blender 5.3.1)
        for cell, box, band, seen in ((.007, (1.6, .3322, .8), 64, 229.8), (.01, (1.6, .3322, .8), 32, 54.4), (.012, (1.6, .3322, .8), 32, 89.7), (.014, (1.6, .3322, .8), 133, 298.7), (.02, (1.6, .3322, .8), 94, 133)):
            self.assertGreaterEqual(m.plan((0, 0, 0), box, cell, .12, 4096, band)["peak_mb"], seen, cell)

    def test_d0402_nonsense_is_refused(self):
        nan = float("nan")
        for low, high, cell, pad, mb in (((0, 0, 0), (1, 1, 1), 0, .1, 9), ((0, 0, 0), (1, 1, 1), nan, .1, 9), ((0, 0, 0), (1, 1, 1), .1, -1, 9),
                                         ((0, 0, 0), (1, nan, 1), .1, .1, 9), ((0, 0, 0), (1, 0, 1), .1, .1, 9), ((0, 0, 0), (1, 1, 1), .1, .1, True)):
            with self.assertRaises(ValueError):
                m.plan(low, high, cell, pad, mb)

    def test_d0402_every_change_gives_another_cache_name(self):
        base = dict(mesh="a", grid=[[0, 0, 0], [9, 9, 9], .01], band=16, openvdb=[13, 0, 0])
        names = {m.key(**base)} | {m.key(**{**base, k: v}) for k, v in (("mesh", "b"), ("grid", [[0, 0, 0], [9, 9, 9], .02]), ("band", 32), ("openvdb", [13, 0, 1]))}
        self.assertEqual(len(names), 5)
        self.assertEqual(m.key(**base), m.key(**dict(reversed(base.items()))))
        old, m.VERSION = m.VERSION, m.VERSION + 1
        try:
            self.assertNotIn(m.key(**base), names)
        finally:
            m.VERSION = old


class Time(unittest.TestCase):
    def test_d0402_the_new_clock_lands_without_a_knock(self):
        c = lambda f: m.settle(f, 18, 42)
        self.assertEqual((c(0), c(18), c(42)), (0, 0, 1))
        self.assertLess(m.knock(c, 18, 42), 1e-3)
        peak = max(range(43, 70), key=c)
        self.assertAlmostEqual(c(peak), 1.07, places=6)
        self.assertLess(abs(c(70) - 1), .001)

    def test_d0402_a_sudden_start_is_measured(self):
        self.assertAlmostEqual(m.knock(lambda f: min(max((f - 18) / 24, 0), 1), 18, 42), 1 / 24, places=4)


class Judge(unittest.TestCase):
    def test_d0402_a_sound_change_has_no_faults(self):
        self.assertEqual(m.faults(rows(), .02, (BALL, RING)), [])

    def test_d0402_each_fault_is_named(self):
        for change, why in ((dict(r5={"pieces": 0, "volume": 0}), "gone"), (dict(r5={"volume": -.05}), "gone"), (dict(r5={"pieces": 3}), "breaks into 3"),
                            (dict(r8={"volume": .03, "target": None}), "shrinks to 75%"), (dict(r5={"volume": .08}), r"\+14% from its target"),
                            (dict(r5={"open_edges": 4}), "no inside"), (dict(r5={"holes": 12}), "12 holes"), (dict(r5={"volume": 1, "target": None}), "swells"), (dict(r5={"dust": 500}), "specks"),
                            (dict(r5={"under_floor": .3}), "15.0 cells into the floor"), (dict(r0={"gap": None}), "not compared"),
                            ({f"r{i}": {"step": .3} for i in (2, 4, 6, 8)}, "jumps"), (dict(r8={"volume": .034, "target": None}), "shrinks to 85%"), (dict(r5={"volume": .0756}), r"\+8%"), (dict(r5={"bubbles": 2}), "pockets"),
                            (dict(r5={"step": .3}), "jumps"), (dict(r0={"gap": .09}), "first frame is 4.5 cells"), (dict(r10={"gap": .09}), "landing frame"),
                            (dict(r0={"holes": 2}), "first frame has 1 pieces and 2 holes")):
            self.assertRegex("\n".join(m.faults(rows(**change), .02, (BALL, RING))), why)

    def test_d0402_joined_pieces_must_stay_joined(self):
        four = {**BALL, "pieces": 4}
        r = rows(r0={"pieces": 4}, r1={"pieces": 4}, r6={"pieces": 3})
        self.assertRegex("\n".join(m.faults(r, .02, (four, RING))), "comes apart again, from 1 to 3")

    def test_d0402_a_planned_hole_is_not_a_fault_but_a_broken_promise_is(self):
        self.assertEqual(m.faults(rows(), .02, (BALL, RING), "may-change"), [])
        self.assertIn("promised fixed", m.faults(rows(), .02, (BALL, RING), "fixed")[0])


if __name__ == "__main__":
    unittest.main()
