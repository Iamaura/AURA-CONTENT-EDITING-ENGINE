"""The shared scene description: exact maths, and a refusal for every way it can be wrong. Invented data only. D04-01."""
from copy import deepcopy
from fractions import Fraction
import json
import math
from pathlib import Path
import random
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parent / "effects"))
import scene_state as s  # noqa: E402

FIX = Path(__file__).resolve().parent / "verification/scene-state-fixture.json"


def far(a, b):
    return max(abs(x - y) for p, q in zip(a, b) for x, y in zip(p, q))


class Maths(unittest.TestCase):
    def test_d0401_a_transform_and_its_inverse_cancel(self):
        rng = random.Random(4)
        for _ in range(50):
            m = s.trs([rng.uniform(-9, 9) for _ in range(3)], [rng.gauss(0, 1) for _ in range(4)], [rng.uniform(.2, 5) for _ in range(3)])
            self.assertLess(far(s.mul(m, s.inverse(m)), s.IDENTITY), 1e-9)

    def test_d0401_known_points_fix_the_order_and_the_hand(self):
        q = (math.cos(math.pi / 4), 0, 0, math.sin(math.pi / 4))  # a quarter turn about Z takes X to Y
        got = s.apply(s.trs((10, 0, 0), q, (2, 1, 1)), (1, 0, 0))
        self.assertLess(far([got], [[10, 2, 0]]), 1e-12)
        self.assertGreater(far([s.apply(s.inverse(s.trs((10, 0, 0), q, (2, 1, 1))), (1, 0, 0))], [[10, 2, 0]]), 1)  # the wrong way round is visible

    def test_d0401_flat_matrices_are_refused(self):
        with self.assertRaisesRegex(ValueError, "flat"):
            s.inverse(s.trs(s=(1, 1, 0)))

    def test_d0401_normals_survive_uneven_scale(self):
        m = s.trs(s=(4, 1, 1))
        along, n = (1, -1, 0), s.normal(m, (1, 1, 0))
        moved = [4, -1, 0]
        self.assertAlmostEqual(sum(a * b for a, b in zip(moved, n)), 0)
        self.assertNotAlmostEqual(sum(a * b for a, b in zip(moved, s.apply(m, (1, 1, 0)))), 0)  # the easy way is wrong
        self.assertEqual(sum(a * b for a, b in zip(along, (1, 1, 0))), 0)

    def test_d0401_turns_take_the_short_way_at_steady_speed(self):
        z = lambda d: (math.cos(math.radians(d) / 2), 0, 0, math.sin(math.radians(d) / 2))
        for b in (z(90), [-v for v in z(90)]):  # the same turn written two ways
            for u in (0, .25, .5, 1):
                x, y, _ = s.apply(s.trs(q=s.slerp(z(0), b, u)), (1, 0, 0))
                self.assertAlmostEqual(math.degrees(math.atan2(y, x)), 90 * u, places=6)

    def test_d0401_projection_matches_hand_arithmetic_and_comes_back(self):
        for w, h in ((1080, 1920), (1920, 1080)):
            # Blender lens at y=-5, 1.5 m up, looking along +Y: 90 degrees about X
            world = s.trs((0, -5, 1.5), (math.cos(math.pi / 4), math.sin(math.pi / 4), 0, 0))
            k, view = s.blender_camera(world, w, h)
            x, y, z = s.project(k, view, (1, 0, 2.5))  # right and above the lens, 5 m away
            f = 1.25 * h
            self.assertLess(far([[x, y, z]], [[w / 2 + f / 5, h / 2 - f / 5, 5]]), 1e-6)
            self.assertLess(far([s.unproject(k, view, x, y, z)], [[1, 0, 2.5]]), 1e-9)
            with self.assertRaisesRegex(ValueError, "behind"):
                s.project(k, view, (0, -9, 1))

    def test_d0401_half_a_pixel_between_tools_is_kept(self):
        zoom = [[2, 0, 0], [0, 2, 0], [0, 0, 1]]  # grows about the centre of pixel 0 in OpenCV terms
        m = s.recentre(zoom, 0, .5)
        at = [sum(a * b for a, b in zip(r, (.5, .5, 1))) for r in m]
        self.assertEqual(at, [.5, .5, 1])
        self.assertEqual(s.recentre(m, .5, 0), zoom)
        self.assertEqual(s.recentre_k([9, 9, 540, 960], .5, 0), [9, 9, 539.5, 959.5])
        self.assertEqual(s.track_from({"frames": [{"matrix": zoom, "doubt_px": .2}]}, .5), [{"matrix": m, "doubt_px": .2}])

    def test_d0401_a_longer_lens_sees_less(self):
        self.assertEqual(s.blender_camera(s.IDENTITY, 1080, 1920, 60, 24)[0], [4800, 4800, 540, 960])

    def test_d0401_every_frame_rate_keeps_exact_time(self):
        for fps in (24, 25, 30, 60, Fraction(24000, 1001), Fraction(30000, 1001), Fraction(60000, 1001)):
            c = s.clock_from([Fraction(i) / fps for i in range(301)], fps, 7)
            self.assertEqual(s.seconds(c, 307), 300 / Fraction(fps))
            self.assertEqual(s.seconds({**c, "pts": None}, 307), 300 / Fraction(fps))
            with self.assertRaises(ValueError):
                s.seconds(c, 308)


class Contract(unittest.TestCase):
    def setUp(self):
        self.good = json.loads(FIX.read_text())

    def test_d0401_the_example_is_consistent_and_loads(self):
        self.assertEqual(s.validate(self.good), [])
        self.assertEqual(s.load(FIX)["id"], self.good["id"])

    def test_d0401_each_fault_is_named(self):
        nan, mirror = float("nan"), deepcopy(s.IDENTITY)
        mirror[0][0] = -1
        flow = {"id": "motion", "kind": "flow", "size": [1080, 1920], "frames": [0, 58], "pixel_center": .5, "invalid": "nan", "confidence": .9,
                "unit": "pixel", "points": "from_to", "step": 1}
        cases = [
            (["space", "handed"], "left", "handed"), (["space", "up"], "+Y", "up must be"), (["space", "unit_m"], .01, "unit_m"),
            (["version"], 2, "version"), (["clock", "fps"], 29.97, "two whole numbers"), (["clock", "last"], 70, "exactly one pose"),
            (["clock", "pts"], list(range(59)), "one time stamp per frame"), (["clock", "pts"], [0] * 60, "run forward"),
            (["clock", "pts"], [i * 3 for i in range(60)], "stated fps"),
            (["raster", "pixel_center"], None, "pixel_center"), (["raster", "pixel_aspect"], [4, 3], "square"),
            (["camera", "k", 0], nan, "finite"), (["camera", "k", 0], -1, "focal"), (["camera", "k", 2], 4000, "outside the picture"),
            (["camera", "distortion"], "brown", "Undistort"), (["camera", "distortion"], None, "without a reason"),
            (["camera", "poses", 3, "world_to_camera", 0, 0], nan, "frame 3 is not a finite"),
            (["camera", "poses", 3, "world_to_camera"], mirror, "frame 3 scales or mirrors"),
            (["camera", "poses", 3, "frame"], 4, "exactly one pose"),
            (["objects", 0, "to_world"], mirror, "inside out"), (["objects", 0, "to_world"], s.trs(s=(1, 0, 1)), "flat"),
            (["objects", 0, "material"], "lead", "not listed"), (["objects", 0, "topology"], None, "topology"),
            (["objects", 1, "id"], "word", "its own simple id"), (["objects", 0, "sha256"], "abc", "fingerprint"),
            (["materials", 0, "values"], "srgb", "scene-linear"), (["materials", 0, "roughness"], 1.2, "0 to 1"),
            (["layers", 0, "size"], [540, 960], "Resize it knowingly"), (["layers", 0, "alpha"], "yes", "straight"),
            (["layers", 0, "frames"], [0, 30], "leaves frames uncovered"), (["layers", 0, "pixel_center"], 0, "centres differently"),
            (["layers", 1, "grows"], None, "away"), (["layers", 1, "confidence"], None, "without a reason"),
            (["layers", 0], flow | {"frames": [0, 59]}, "points to a frame outside"), (["layers", 0], flow | {"points": "to_from"}, "from_to"),
            (["cues", 0, "frame"], 99, "outside the shot"), (["cues", 0, "moves"], ["ghost"], "not in the scene"),
            (["cues", 0, "kind"], "lyric", "checked it by ear"), (["intervals", 1, "world"], None, "joint action"),
            (["intervals", 1, "first"], 14, "gap"), (["scope", "use"], "production", "approval"), (["scope", "rights"], "", "licence"),
            (["surprise"], 1, "unknown fields"), (["scope", "rights"], "Unknown", "licence"), (["color", "primaries"], "banana", "is one of"), (["space", "order"], "row-major", "more than"),
            (["camera", "k", 0], 10 ** 400, "finite"), (["camera", "k", 0], 24, "square"), (["clock", "last"], 10 ** 15, "200,000"), (["unknown", "ghost"], "x", "ghost is given"),
            (["clock", "pts"], [*range(59), 90], "missing or the rate"), (["layers", 0], flow | {"frames": [0, 5]}, "uncovered"), (["layers", 0], flow | {"step": 0}, "step says"),
            (["layers", 0, "covers"], "hair", "covers is one of"), (["source"], {"sha256": "x", "first_frame": 0}, "fingerprint"), (["made_with"], {}, "name the tool"), (["color", "transfer"], None, "without a reason"),
        ]
        for path, value, why in cases:
            broken = deepcopy(self.good)
            at = broken
            for k in path[:-1]:
                at = at[k]
            at[path[-1]] = value
            self.assertRegex("\n".join(s.validate(broken)), why, f"{path} = {value}")
        ok = deepcopy(self.good)
        ok["layers"][0] = flow
        self.assertEqual(s.validate(ok), [])

    def test_d0401_29_97_is_not_30(self):
        for fps, other in (((30000, 1001), 30), ((24, 1), Fraction(24000, 1001))):
            c = s.clock_from([Fraction(i) / other for i in range(60)], Fraction(*fps))
            self.assertRegex("\n".join(s.validate({**self.good, "clock": {**c, "fps": list(fps)}})), "stated fps")
            c = s.clock_from([Fraction(i) / Fraction(*fps) for i in range(60)], Fraction(*fps))
            self.assertEqual(s.validate({**self.good, "clock": c}), [])
        rounded = {"fps": [30000, 1001], "timebase": [1, 600], "first": 0, "last": 59, "pts": [round(i * 20.02) for i in range(60)]}
        self.assertEqual(s.validate({**self.good, "clock": rounded}), [])

    def test_d0401_every_missing_part_is_noticed(self):
        for k in self.good:
            broken = deepcopy(self.good)
            del broken[k]
            self.assertTrue(s.validate(broken), k)
        for junk in (None, [], 3, {}):
            self.assertTrue(s.validate(junk))

    def test_d0401_junk_in_any_place_is_a_fault_not_a_crash(self):
        def places(v, path=()):
            yield path
            for k, x in (v.items() if isinstance(v, dict) else enumerate(v[:2]) if isinstance(v, list) else ()):
                yield from places(x, (*path, k))
        for path in list(places(self.good))[1:]:
            for junk in ({}, [[]], True):
                broken = deepcopy(self.good)
                at = broken
                for k in path[:-1]:
                    at = at[k]
                if at[path[-1]] == junk:
                    continue
                at[path[-1]] = junk
                with self.subTest(path=path, junk=junk):
                    self.assertTrue(s.validate(broken))

    def test_d0401_not_a_number_never_gets_in_through_the_file(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "x.json"
            p.write_text(FIX.read_text().replace('"doubt_px": 0', '"doubt_px": NaN'))
            with self.assertRaisesRegex(ValueError, "NaN"):
                s.load(p)
            p.write_text(FIX.read_text().replace('"version": 1,', '"version": 1, "version": 1,'))
            with self.assertRaisesRegex(ValueError, "twice"):
                s.load(p)


if __name__ == "__main__":
    unittest.main()
