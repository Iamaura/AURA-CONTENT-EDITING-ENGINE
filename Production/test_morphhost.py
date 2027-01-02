"""The shape-change engine inside the real Blender. Measures geometry and never renders. Needs Blender, and the media drive for the font. D04-02."""
from concurrent.futures import ThreadPoolExecutor
import json
from pathlib import Path
import shutil
import subprocess
import unittest

HERE = Path(__file__).resolve().parent
APP = next((p for p in (shutil.which("blender"), "/Applications/Blender.app/Contents/MacOS/Blender") if p and Path(p).exists()), None)
SOLVER = {"scope": {"use": "synthetic", "reference": None, "rights": "made for this test"}, "solver": {"align": "box", "level": "volume", "clock": "settle", "cell": .025, "accept": "the letter G touches itself"}}
JOBS = {"camera": ["camera"], "cache": ["cache"], "refuse": ["refuse"], "band": ["band"], "heavy": ["heavy"], "cost": ["cost", "--cell", ".012"],
        "judged": ["film", "effects/melt.py", "--add", json.dumps({**SOLVER, "solver": {"align": "box", "level": "volume", "cell": .02}})],
        "starved": ["film", "effects/melt.py", "--add", json.dumps({**SOLVER, "solver": {**SOLVER["solver"], "cell": .02, "memory_mb": 60}})], "old": ["film", "effects/melt.py"], "new": ["film", "effects/melt.py", "--add", json.dumps(SOLVER)],
        "ball": ["film", "effects/melt.py", "--at", "41,42,43,44,55,56,57,58", "--add", json.dumps({**SOLVER, "ball": .3, "solver": {"align": "box", "level": "volume", "clock": "legacy", "cell": .014, "accept": "the hole opens fast"}})],
        "balls_old": ["trial", "balls", "champion", "--frames", "8", "--cell", ".03"], "balls": ["trial", "balls", "box+volume", "--frames", "8", "--cell", ".03"],
        "ring": ["trial", "ring", "box+volume", "--frames", "10"], "again": ["trial", "ring", "box+volume", "--frames", "10"]}
# What melt.py made before D04-02 (commit 3a52bc1) on Blender 5.3.1 with OpenVDB 13.0.0: word to ring, two frames
# as volume by Blender's own measure (the faces point inward) and number of points. The exact fingerprints matched too: 7b2e9c96568fc824, 05fcb9edd1dee83c
BEFORE = {"host": ["5.3.1", "13.0.0"], "24": (-.16905, 24274), "36": (-.04219, 7888)}


def lab(args):
    r = subprocess.run([APP, "-b", "--factory-startup", "--disable-autoexec", "--python-exit-code", "1", "--python", "effects/morphlab.py", "--", *args],
                       cwd=HERE, capture_output=True, text=True, timeout=300)
    line = next((x for x in r.stdout.splitlines() if x.startswith("LAB ")), None)
    return json.loads(line[4:]) if r.returncode == 0 and line else {"broken": (r.stdout + r.stderr)[-1500:]}


@unittest.skipUnless(APP, "needs Blender")
class Host(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        with ThreadPoolExecutor(3) as pool:  # each Blender takes about 300 MB
            cls.got = dict(zip(JOBS, pool.map(lab, JOBS.values())))

    def job(self, name):
        self.assertNotIn("broken", self.got[name], self.got[name].get("broken"))
        return self.got[name]

    def job_stopped(self, name):
        return self.got[name]

    def test_d0401_our_camera_agrees_with_blender(self):
        r = self.job("camera")
        self.assertEqual(r["views"], 60)
        self.assertLess(r["worst_px"], .01)

    def test_d0402_the_old_melt_has_not_moved(self):
        r = self.job("old")
        if r["host"] != BEFORE["host"]:
            self.skipTest(f"the old shapes were recorded on {BEFORE['host']}, this is {r['host']}")
        for k in ("24", "36"):
            _, volume, points = r["shapes"][k]
            self.assertAlmostEqual(volume, BEFORE[k][0], delta=3e-5)
            self.assertAlmostEqual(points, BEFORE[k][1], delta=2)
        self.assertFalse(r["share"])
        self.assertIsNone(r["state"])

    def test_d0402_the_new_way_faces_outward_and_describes_its_shot(self):
        r = self.job("new")
        self.assertTrue(all(v > 0 for _, v, _ in r["shapes"].values()))  # Blender's own measure
        self.assertTrue(r["share"])
        self.assertEqual(r["state"], [])
        self.assertEqual(r["size"], [540, 960])  # filmed at half size, so described at half size
        self.assertEqual([r["made_with"][k] for k in ("align", "level", "clock", "accepted")], ["box", "volume", "settle", "the letter G touches itself"])

    def test_d0402_two_frames_running_never_have_as_many_points(self):
        r = self.job("ball")  # Blender drew frames 42, 44, 56, 57 and 58 of this shot cracked when they did
        self.assertNotIn("stopped", r)
        n = [points for _, _, points in r["shapes"].values()]
        self.assertEqual(len(n), 8)
        self.assertTrue(all(a != b for a, b in zip(n, n[1:])), n)
        self.assertEqual(r["state"], [])

    def test_d0402_a_fault_or_a_failed_frame_stops_the_film(self):
        for name, why in (("judged", "Nothing was filmed"), ("starved", "limit is 60 MB")):
            r = self.job_stopped(name)
            self.assertIn(why, r["stopped"] if "stopped" in r else r["broken"])
            self.assertFalse(r.get("shapes"))

    def test_d0402_a_narrow_band_changes_nothing(self):
        self.assertEqual(self.job("band")["same"], [True] * 3)

    def test_d0402_real_memory_stays_inside_the_plan(self):
        for name in ("cost", "heavy"):
            r = self.job(name)
            self.assertLessEqual(r["added_mb"], r["planned_mb"], name)

    def test_d0402_shapes_apart_vanish_the_old_way_and_not_the_new(self):
        old, new = self.job("balls_old"), self.job("balls")
        self.assertGreater(old["gone_frames"], 0)
        self.assertEqual((new["gone_frames"], new["faults"]), (0, []))
        self.assertGreater(new["least_volume"], .95)

    def test_d0402_a_ball_becomes_a_ring_cleanly_and_the_same_way_twice(self):
        a, b = self.job("ring"), self.job("again")
        self.assertEqual(a["faults"], [])
        self.assertEqual([a["rows"][k]["holes"] for k in (0, 10)], [0, 1])
        self.assertLess(max(a["start_gap_cells"], a["end_gap_cells"]), 2)
        self.assertEqual([r["shape"] for r in a["rows"]], [r["shape"] for r in b["rows"]])

    def test_d0402_stored_fields_match_and_damage_stops_the_work(self):
        r = self.job("cache")
        self.assertEqual((r["same"], r["files"], r["files_after_new_cell"]), (True, 2, 4))
        self.assertIn("damaged", r["damaged"])

    def test_d0402_bad_shapes_are_named(self):
        r = self.job("refuse")
        for k, why in (("open", "open edges"), ("inside_out", "inside out"), ("nan", "not finite"), ("empty", "empty"), ("twisted", "opposite ways"), ("missing_point", "missing points"), ("half_inside_out", "inside out"), ("overlap", "overlaps itself"), ("too_big", "limit is 256 MB"), ("apart", "nothing is left")):
            self.assertIn(why, r[k] or "accepted", k)


if __name__ == "__main__":
    unittest.main()
