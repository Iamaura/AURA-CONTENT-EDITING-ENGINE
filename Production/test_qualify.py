"""#11 structural qualification, with isolated evidence files and no real decisions."""
import json
from pathlib import Path
import shutil
import subprocess
import sys
import unittest
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent))
import qualify as q
import test_review as synthetic


class Inventory(unittest.TestCase):
    def test_sk01_registry_complete(self):
        rows = q.inventory()
        self.assertTrue(rows)
        self.assertEqual([r["id"] for r in rows if r["issues"]], [])
        self.assertGreaterEqual(sum(r["kind"] == "command" for r in rows), 13)
        self.assertTrue(all(r["level"] == "L1" and r["status"] == "blocked" for r in rows))
        self.assertTrue(all(set(r["checks"].values()) == {"blocked"} for r in rows))
        self.assertTrue(all(r["contract"]["negative"] and r["contract"]["positive"] for r in rows))
        self.assertEqual({r["catalog"] for r in q.catalog()["upstream"]}, {"catalog", "extended-catalog"})
        matrix = json.loads((q.HERE / "verification/acceptance-matrix.json").read_text())
        tests = next(r for r in matrix["initiatives"] if r["issue"] == 11)["tests"]
        self.assertEqual(q.SPEC["cases"], [r["id"] for r in tests])

    def test_sk01_transitive_backend_changes_expire_receipts(self):
        key = "skill:aura-compare"
        live = q.registered()[key]
        for name in ("comparison.py", "benchmarks.py", "av.py", "director_gate.py", "evolution.py",
                     "verification/lenses.json"):
            self.assertIn("Production/" + name, live["files"])
        saved = q.workspace.sha256
        with mock.patch.object(q.workspace, "sha256", lambda p: "a"*64 if p.name == "av.py" else saved(p)):
            self.assertNotEqual(q.registered()[key]["contract_sha256"], live["contract_sha256"])

    def test_sk01_missing_tool_or_bad_header(self):
        p = q.AGENTS / "editor.md"
        text = p.read_text().replace("skills:", "tools: Unapproved\nskills:") + "\nabsent-tool.py"
        with mock.patch.object(Path, "read_text", return_value=text):
            row, _ = q.describe(p, "agent", "editor", set())
        self.assertIn("Tool outside reviewed interface", row["issues"])
        self.assertIn("Missing or ambiguous tool absent-tool.py", row["issues"])

    def test_sk02_cli_missing_proof(self):
        cmd = [sys.executable, q.__file__, "--id", "skill:aura-direct", "--summary"]
        self.assertEqual(subprocess.run(cmd, capture_output=True).returncode, 0)
        self.assertEqual(subprocess.run(cmd + ["--require", "L2"], capture_output=True).returncode, 1)
        self.assertEqual(subprocess.run(cmd + ["--id", "fake"], capture_output=True).returncode, 2)


class Evidence(synthetic.Case):
    def setUp(self):
        super().setUp()
        patch = mock.patch.object(q.workspace, "media_root", return_value=self.root.resolve() / "Private")
        patch.start()
        self.addCleanup(patch.stop)
        self.row = q.registered()["skill:camera-move"]
        self.call = dict(id=self.row["id"], contract_sha256=self.row["contract_sha256"],
                         date="2022-03-01T00:00:00Z", maker_id="builder", run_id="run-build", shot_id="sh-010",
                         implementation_commit="a"*40, authorized=True, installed_host=True, production=True,
                         command="/camera-move", host="synthetic", fixture_version="v1",
                         handoff="known input to named receiver", receipt=self.art(), exit=0, output=self.art(),
                         source=self.rec({"synthetic": "source"}), frames=15, checks={
                             c: dict(expected="expected", observed="observed", result="pass", log=self.rec({"test": c}))
                             for c in q.SPEC["checks"]})
        self.critic = dict(reviewer_id="critic", run_id="other", findings="synthetic control only",
                           date="2022-03-10T00:00:00Z", decision="accept", full_playback=True)

    def proof(self):
        inv = self.rec(self.call)
        return dict(id=self.row["id"], invocation=inv,
                    review=self.rec(dict(self.critic, invocation_sha256=inv["sha256"])))

    def check(self, *proofs):
        return q.assess(dict(self.row, issues=[]), proofs)

    def test_sk02_invocation_and_negative_control(self):
        proof = self.proof()
        del proof["review"]
        self.assertEqual(self.check(proof)["level"], "L2")
        self.call["checks"]["failure"]["result"] = "fail"
        self.assertEqual(self.check(self.proof())["status"], "fail")

    def test_sk02_backend_is_separate(self):
        self.row = q.registered()["skill:aura-qualify"]
        cmd = "python3.12 Production/evaluate.py qualify --summary"
        self.call.update(id=self.row["id"], interface="backend", command=cmd,
                         contract_sha256=self.row["contract_sha256"], output=self.rec({"fixture": 1}),
                         receipt=self.rec(dict(command=cmd, exit=0, stdout='{"fixture":1}')))
        proof = self.proof()
        self.assertEqual(self.check(proof)["status"], "fail")
        del proof["review"]
        row = self.check(proof)
        self.assertEqual((row["backend_level"], row["level"], row["status"]), ("L2", "L1", "blocked"))
        self.call["command"] = cmd.replace("qualify", "evolve")
        proof = self.proof()
        del proof["review"]
        self.assertEqual(self.check(proof)["status"], "fail")

    def test_sk03_invalid_evidence(self):
        proof = self.proof()
        (self.root / proof["invocation"]["path"]).write_text("changed")
        self.assertIn("stale", self.check(proof)["gaps"][0])
        for field, bad in (("reviewer_id", "build-er"), ("run_id", "RUN BUILD")):
            with mock.patch.dict(self.critic, {field: bad}):
                self.assertIn("Self-review", self.check(self.proof())["gaps"][0])
        self.assertIn("Motion file required", self.check(self.proof())["gaps"][0])
        self.call["contract_sha256"] = "0" * 64
        self.assertIn("Stale contract", self.check(self.proof())["gaps"][0])

    @unittest.skipUnless(shutil.which("ffmpeg") and shutil.which("ffprobe"), "FFmpeg required")
    def test_sk03_true_movement_and_disguised_still(self):
        for src in ("testsrc2", "color=red"):
            f = self.project / (src + ".mov")
            subprocess.run(["ffmpeg", "-v", "error", "-f", "lavfi", "-i",
                            src + (":" if "=" in src else "=") + "size=160x120:rate=15",
                            "-frames:v", "15", "-c:v", "mpeg4", str(f)], check=True)
            self.call["output"] = {"path": f.relative_to(self.root).as_posix(), "sha256": q.workspace.sha256(f)}
            self.assertEqual(self.check(self.proof())["level"], "L3" if src == "testsrc2" else "L1")

    @mock.patch.object(q, "motion")  # only exercise the record rules here
    def test_sk03_owner_and_distinct_productions(self, _):
        proof = self.proof()
        pack = self.packet()
        proof["packet"] = self.rec(pack)
        self.assertEqual(self.check(proof)["status"], "fail")
        owner = {k + "_sha256": v["sha256"] for k, v in proof.items() if k != "id"}
        owner.update(artist="IAMAURA", scope="qualification", decision="approved", said="synthetic fixture",
                     date="2026-12-24T10:00:00Z", signature=True, artifact_sha256=self.call["output"]["sha256"],
                     project_id=pack["project_id"], source_sha256=self.call["source"]["sha256"])
        proof["owner"] = self.rec(owner)
        self.assertEqual(self.check(proof)["level"], "L4")
        self.assertEqual(self.check(proof, proof)["level"], "L4")
        proof["owner"] = self.rec(dict(owner, artifact_sha256="0"*64))
        self.assertIn("Wrong proof", self.check(proof)["gaps"][0])
