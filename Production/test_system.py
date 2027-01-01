"""The whole system hangs together: every skill, agent, command and link points at something real. Needs no media drive."""
import json
from pathlib import Path
import re
import subprocess
import sys
import unittest

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE / "effects"))
import checks  # noqa: E402
import moves  # noqa: E402

SKILLS = {p.parent.name: p for p in (ROOT / ".claude/skills").glob("*/SKILL.md")}
AGENTS = {p.stem: p for p in (ROOT / ".claude/agents").glob("*.md")}
COMMANDS = "direct research storyboard morph lookdev build-shot dailies critique push experiment learn master audit".split()


def head(path):
    return path.read_text(encoding="utf-8").split("---")[1]


class System(unittest.TestCase):
    def test_every_skill_and_agent_is_named_and_described(self):
        for name, p in {**SKILLS, **AGENTS}.items():
            self.assertRegex(head(p), rf"(?m)^name: {re.escape(name)}$", name)
            d = re.search(r"(?m)^description: (.+)$", head(p)).group(1)
            self.assertTrue(40 < len(d) < 600, name)
            self.assertNotIn(": ", d, name)  # a colon breaks the header

    def test_all_thirteen_commands_exist(self):
        for c in COMMANDS:
            self.assertIn("aura-" + c, SKILLS)

    def test_every_craft_skill_has_its_depth(self):
        craft = [n for n in SKILLS if not n.startswith("aura-") and n != "type-morph"]  # type-morph has three guides of its own
        self.assertGreaterEqual(len(craft) + 1, 40)
        for n in craft:
            t = (SKILLS[n].parent / "depth.md").read_text(encoding="utf-8")
            for part in ("**Why it works.**", "**Start from**", "**Example.**", "| Usual cause |", "**Pass only if:**"):
                self.assertIn(part, t, n)

    def test_agents_only_use_skills_that_exist(self):
        for name, p in AGENTS.items():
            for s in re.findall(r"(?m)^  - (\S+)$", head(p)):
                self.assertIn(s, SKILLS, name)

    def test_links_and_tools_exist(self):
        for name, p in {**SKILLS, **AGENTS}.items():
            self.assertEqual(checks.links(p), [], name)
            for tool in re.findall(r"Production/[\w/-]+\.(?:py|swift|json|md)", p.read_text(encoding="utf-8")):
                self.assertTrue((ROOT / tool).is_file(), f"{name}: {tool}")

    def test_every_agent_named_in_a_command_exists(self):
        named = {a for c in COMMANDS for a in re.findall(r"`([a-z]+-(?:critic|director|builder|scout|researcher)|producer|typographer)`", SKILLS["aura-" + c].read_text())}
        self.assertTrue(named <= set(AGENTS), named - set(AGENTS))

    def test_the_exam_covers_all_48_references_once(self):
        e = json.loads((HERE / "benchmark/exam.json").read_text())
        refs = [r for c in e["challenges"] for r in c["references"]]
        self.assertEqual((len(refs), len(set(refs)), len(e["challenges"])), (48, 48, 12))
        for c in e["challenges"]:
            self.assertIn(c["skill"], SKILLS)

    def test_the_maker_cannot_reach_100_alone(self):
        import exam
        full = {"score": {"points": [4] * 10, "stops": []}}
        self.assertAlmostEqual(exam.points(full), .9)
        self.assertEqual(exam.points({**full, "verdict": {"yes": True}}), 1)
        self.assertEqual(exam.points({**full, "verdict": {"yes": False}}), 0)
        self.assertEqual(exam.points({"score": {"points": [4] * 10, "stops": ["copied"]}, "verdict": {"yes": True}}), 0)

    def test_a_yes_belongs_to_one_file_and_one_score(self):
        import exam
        import tempfile
        from unittest import mock
        with tempfile.TemporaryDirectory() as d:
            shot, c = Path(d) / "s.mov", exam.EXAM["challenges"][0]
            shot.write_text("one")
            entry = {"version": 1, "shot": str(shot), "maker": "Shot Builder", "sha256": exam.workspace.sha256(shot)}
            with mock.patch.object(exam, "log", lambda n: Path(d) / f"{n}.json"):
                exam.write(c["id"], {"entries": [entry]})
                for name in ("maker", "shot-builder", "SHOT BUILDER "):
                    with self.assertRaises(ValueError):
                        exam.score(c, name, [4] * 10, "", [])
                self.assertAlmostEqual(exam.score(c, "cut-critic", [4] * 10, "", []), .9)
                exam.verdict(c, True, "yes")
                self.assertEqual(exam.standing()[0][2], 1)
                self.assertAlmostEqual(exam.score(c, "cut-critic", [3] * 10, "flat", []), .675)  # the old yes is gone
                self.assertTrue(exam.read(c["id"])["entries"][0]["earlier"][0]["verdict"]["yes"])
                shot.write_text("two")
                self.assertEqual(exam.standing()[0][2], 0)
                with self.assertRaises(ValueError):
                    exam.verdict(c, True, "yes")


class Camera(unittest.TestCase):
    CUES = {"start": 0, "end": 60, "hit": 30, "lit": 28}

    def faults(self, path):
        return " ".join(moves.faults({"cues": self.CUES, "camera": {"path": path}}))

    def test_a_reasoned_move_passes(self):
        self.assertEqual(self.faults([{"at": 0, "close": 1.4, "why": "thought"}, {"at": 29, "close": 1, "why": "word"}, {"at": 60, "arc": 9, "why": "turn"}]), "")

    def test_bad_moves_are_refused(self):
        self.assertIn("No camera path", " ".join(moves.faults({"cues": self.CUES})))
        self.assertIn("say why", self.faults([{"at": 0, "close": 1.4}, {"at": 30, "why": "w"}]))
        self.assertIn("cropped edge", self.faults([{"at": 0, "close": .8, "why": "w"}, {"at": 30, "why": "w"}]))
        self.assertIn("double.py", self.faults([{"at": 0, "why": "w"}, {"at": 30, "arc": 25, "why": "w"}]))
        self.assertIn("too small", self.faults([{"at": 0, "why": "w"}, {"at": 30, "close": 1.01, "why": "w"}]))
        self.assertIn("faster", self.faults([{"at": 27, "close": 1.6, "why": "w"}, {"at": 30, "why": "w"}]))

    def test_the_curve_hits_its_keys_and_never_overshoots(self):
        k = [(0, 1.4, False), (20, 1.0, False), (40, 1.2, False)]
        v = [moves.curve(k, f) for f in range(41)]
        self.assertEqual((v[0], v[20], v[40]), (1.4, 1.0, 1.2))
        self.assertTrue(.999 <= min(v) and max(v) <= 1.401)


class Hooks(unittest.TestCase):
    def hook(self, event):
        r = subprocess.run([sys.executable, str(HERE / "checks.py"), "hook"], input=json.dumps(event), capture_output=True, text=True)
        return r.returncode

    def test_ordinary_work_is_never_blocked(self):
        self.assertEqual(self.hook({"hook_event_name": "PreToolUse", "tool_input": {"command": "ls -la"}}), 0)
        self.assertEqual(self.hook({"hook_event_name": "PostToolUse", "tool_input": {"file_path": "/etc/hosts"}}), 0)

    def test_a_check_that_breaks_stops_the_work(self):
        for text in ("", "{", "[]", '{"tool_input": "x"}', '{"hook_event_name": "PreToolUse", "tool_input": {"command": 5}}'):
            r = subprocess.run([sys.executable, str(HERE / "checks.py"), "hook"], input=text, capture_output=True, text=True)
            self.assertEqual(r.returncode, 2, text)

    def test_a_broken_file_is_handed_back(self):
        p = HERE / "benchmark/_broken_test.json"
        p.write_text("{")
        try:
            self.assertEqual(self.hook({"hook_event_name": "PostToolUse", "tool_input": {"file_path": str(p)}}), 2)
        finally:
            p.unlink()

    def test_missing_and_frozen_frames_are_found(self):
        import tempfile
        with tempfile.TemporaryDirectory() as d:
            png = b"\x89PNG\r\n\x1a\n" + b"\0\0\0\rIHDR" + (10).to_bytes(4, "big") + (20).to_bytes(4, "big") + b"\0" * 20 + b"IEND\xaeB`\x82"
            for n in (1, 2, 3, 5):
                (Path(d) / f"{n:04d}.png").write_bytes(png)
            (Path(d) / "0006.png").write_bytes(png[:30])
            text = " ".join(checks.frames(d, 1, 6))
        for w in ("Frame 4 is missing", "Frame 6 is damaged", "identical"):
            self.assertIn(w, text)


if __name__ == "__main__":
    unittest.main()
