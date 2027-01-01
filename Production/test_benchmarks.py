"""Synthetic registry tests for #8. No artist records, exam credit or host qualification."""
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parent))
import benchmarks as b


class Benchmarks(unittest.TestCase):
    def test_wm01_original_challenges(self):
        catalog = b.catalog()
        self.assertTrue({c["id"] for c in b.exam.EXAM["challenges"]} < set(catalog))
        for key, row in catalog.items():
            self.assertEqual(key, row["benchmark_id"])
            self.assertTrue(row["novelty"] and row["independent_criteria"])
            for skill in row["skills"]:
                self.assertTrue((b.HERE.parent / ".claude/skills" / skill / "SKILL.md").is_file(), skill)
            for agent in row["agents"]:
                self.assertTrue((b.HERE.parent / ".claude/agents" / (agent + ".md")).is_file(), agent)
            self.assertFalse(row["champion"])
        self.assertIn('The Aura Times', str(catalog['aura-press']))

    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name).resolve()
        m = patch.object(b.workspace, "media_root", return_value=self.root)
        m.start()
        self.addCleanup(m.stop)
        self.src = self.root / "Library" / "example.mp4"
        self.src.parent.mkdir()
        self.src.write_bytes(b"fixture")
        self.plan = self.root / "Projects" / "demo" / "plan.json"
        self.plan.parent.mkdir(parents=True)
        self.approval = self.plan.with_name('decision.txt')
        self.approval.write_text("Synthetic fixture only")
        self.snapshot = self.plan.with_name("freeze.txt")
        self.snapshot.write_text("Illustrative test code")
        self.data = dict(run_id="run-1", benchmark_id="aura-press", version=1,
                         source=str(self.src), source_version="plate-1", authorization=str(self.approval),
                         maker="synthetic-editor", hypothesis="Delay the reveal until pressure lands",
                         baseline="revision 1 settings", novelty="Use a shoulder crease to lift the ink")
        probe = patch.object(b, 'measure', return_value=dict(fps="24/1", width=320, height=180, frames=24))
        probe.start()
        self.addCleanup(probe.stop)
        self.probe = probe

    def planfile(self, **changes):
        self.plan.write_text(json.dumps(dict(self.data, **changes)))
        return self.plan

    def test_wm01_metadata_control(self):
        path = b.bind(self.planfile())
        self.assertEqual(b.verify_binding(path)['source_sha256'], b.workspace.sha256(self.src))
        with self.assertRaises(FileExistsError):
            b.bind(self.plan)
        self.src.write_bytes(b"other")
        with self.assertRaises(ValueError):
            b.verify_binding(path)

    def test_wm01_receipt_and_plan(self):
        path = b.bind(self.planfile())
        self.planfile(hypothesis="Moved goal posts")
        with self.assertRaises(ValueError):
            b.verify_binding(path)
        self.planfile()
        self.approval.write_bytes(b"")
        with self.assertRaises(ValueError):
            b.verify_binding(path)

    def test_wm01_no_scope_or_missing(self):
        for bad in [dict(version=2), dict(run_id="../bad"), dict(benchmark_id="no-such"),
                    dict(source="/etc/passwd"), dict(authorization=""), dict(hypothesis=" ")]:
            with self.assertRaises(ValueError):
                b.bind(self.planfile(**bad))

    def test_wm01_holdout(self):
        private = dict(custodian="synthetic-critic", unseen_case="new angle and tempo")
        with self.assertRaises(ValueError):
            b.reserve(self.planfile(**dict(private, custodian="Synthetic EDITOR")))
        path = b.reserve(self.planfile(**private))
        self.assertNotIn("new angle", path.read_text())
        with self.assertRaises(ValueError):
            b.bind(self.planfile())
        with self.assertRaises(ValueError):
            b.unlock(self.planfile(**dict(private, unseen_case="substituted")), self.snapshot)
        proof = b.unlock(self.planfile(**private), self.snapshot)
        self.assertEqual("holdout", b.verify_binding(proof)['split'])
        with self.assertRaises(FileExistsError):
            b.unlock(self.plan, self.snapshot)
        self.snapshot.write_text('changed')
        with self.assertRaises(ValueError):
            b.verify_binding(proof)

    def test_wm01_no_development_reuse(self):
        b.bind(self.planfile())
        with self.assertRaises(ValueError):
            b.reserve(self.planfile(custodian="other", unseen_case="already seen"))

    @unittest.skipUnless(shutil.which("ffmpeg") and shutil.which("ffprobe"), "needs FFmpeg")
    def test_wm01_synthetic_probe(self):
        self.probe.stop()
        subprocess.run(["ffmpeg", "-nostdin", "-y", "-v", "error", "-f", "lavfi", "-i",
                        "testsrc2=s=64x48:r=24:d=1", "-f", "lavfi", "-i", "anullsrc=d=1",
                        "-c:v", "mpeg4", "-c:a", "aac", str(self.src)], check=True)
        path = b.bind(self.planfile())
        self.assertEqual(24, b.verify_binding(path)['format']['frames'])

    def test_wm01_unearned_history(self):
        binding = b.bind(self.planfile())
        self.assertIsNone(b.history(binding)["champion"])
        control = b.verify_binding(binding)
        plan = dict(binding=control["binding_sha256"], proposal=dict(candidate=dict(version="v2")))
        b.store("comparisons/run-1", "plan", plan)
        with self.assertRaises(FileNotFoundError):
            b.history(binding)
        b.store("receipts/run-1", "plan", dict(plan_sha256=b.digest(plan)))
        b.store("comparisons/run-1", "assessment", dict(assessment=dict(
            state="rejected", results=[{"pass": False, "regressions":["typography"]}])))
        hist = b.history(binding)
        self.assertEqual(hist["known_weaknesses"][0]["regressions"], ["typography"])
        self.assertEqual(hist["candidates"][0]["state"], "rejected")
        self.assertEqual([], hist["artist_feedback"])
        self.assertIsNone(hist["champion"])

    def test_wm01_redirects_and_wrong_versions(self):
        binding = b.bind(self.planfile())
        wrong = binding.with_name("copy.json")
        shutil.copyfile(binding, wrong)
        with self.assertRaises(ValueError):
            b.verify_binding(wrong)
        altered = json.loads(binding.read_text())
        altered["format"]["fps"] = "50/1"
        binding.write_text(json.dumps(altered))
        with self.assertRaises(ValueError):
            b.verify_binding(binding)
        link = self.src.with_name("indirect.mov")
        link.symlink_to(self.src)
        with self.assertRaises(ValueError):
            b.bind(self.planfile(source=str(link), run_id="new-run"))

    def test_wm01_refuse_ambiguous_clock(self):
        self.probe.stop()
        video = dict(time_base="1/100", avg_frame_rate="10/1")
        with patch.object(b.av, "probe", return_value=(video, dict(channels=2), {})), \
                patch.object(b.av, "clock", return_value=[0, .1, .5]):
            with self.assertRaisesRegex(ValueError, "constant-rate"):
                b.bind(self.planfile())

    @unittest.skipUnless(shutil.which("ffmpeg") and shutil.which("ffprobe"), "needs FFmpeg")
    def test_wm02_controlled_screening(self):
        import comparison
        self.probe.stop()
        self.src = self.src.with_suffix(".mov")
        proposal = dict(hypothesis=self.data["hypothesis"], target="typography", run_id="run-1",
                        champion=dict(path="Private/Projects/demo/control.mov", builder_id="first",
                                      builder_run_id="first-run", version="v1"),
                        candidate=dict(path="Private/Projects/demo/test.mov", builder_id=self.data["maker"],
                                       builder_run_id="screen-run", version="v2"))

        def motion(path, vf):
            subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-f", "lavfi", "-i",
                            "testsrc2=size=160x120:r=24:d=1", "-f", "lavfi", "-i", "anullsrc=d=1:r=48000",
                            "-vf", vf, "-c:v", "mpeg4", "-c:a", "pcm_s16le", str(path)], check=True)
        motion(self.src, "null")
        control = comparison.render_path(proposal["champion"])
        shutil.copyfile(self.src, control)
        proposal["champion"]["sha256"] = b.workspace.sha256(control)
        path = b.bind(self.planfile(source=str(self.src)))
        bound = b.verify_binding(path)
        comparison.plan(bound, proposal)
        self.assertEqual(b.history(path)["candidates"][0]["state"], "planned")
        motion(comparison.render_path(proposal["candidate"]), "hflip")
        folder = comparison.run_dir("run-1")
        comparison.blind(bound, folder, comparison.load(folder / "plan.json"))
        self.assertEqual(b.history(path)["candidates"][0]["state"], "screening")
        self.assertIsNone(b.history(path)["champion"])
