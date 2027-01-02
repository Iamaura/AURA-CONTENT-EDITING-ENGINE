"""Issue #22: every piece of research is used by some command, and every pointer is real. Needs no media drive."""
import copy
import unittest
from unittest import mock

import connect

LESSON = {"date": "2027-01-01", "verdict": "note", "shot": "demo", "said": "move the camera", "our_reading": "", "about": ["camera", "type", "performance", "edit"]}
ASSET = {"ref": "demo:gold-foil", "type": "material", "title": "Gold Foil"}
HELD = ([ASSET], [LESSON], "")


class Connected(unittest.TestCase):
    def setUp(self):
        self.plan, self.real = copy.deepcopy(connect.data("connections.json")), connect.data

    def found(self, **more):
        with mock.patch.object(connect, "data", lambda n: self.plan if n == "connections.json" else self.real(n)):
            return connect.check(**more)

    def test_everything_is_connected(self):
        self.assertEqual(connect.check(), [])

    def test_every_brief_opens(self):
        for name in connect.briefs():
            text = "\n".join(connect.brief(name, HELD))
            self.assertIn("READ FIRST" if self.plan["briefs"][name].get("read") else name, text, name)

    def test_unused_research_is_noticed(self):
        for b in self.plan["briefs"].values():
            b["read"] = [r for r in b["read"] if not r.startswith("human-perception/")]
        self.assertTrue(any("nobody reads human-perception/README.md" in x for x in self.found()))

    def test_unused_cards_are_noticed(self):
        self.plan["briefs"]["physics"]["effects"] = []
        self.assertEqual(self.found(), ["nobody uses the effects card real-weight"])

    def test_wrong_pointers_are_noticed(self):
        b = self.plan["briefs"]["physics"]
        b["read"] += ["no-such.md", "cinematography/README.md#No such part", "cinematography/README.md#Re", "README.md#"]
        b["effects"].append("invented")
        b["divisions"] = ["09"]
        b["asets"] = []
        text = "\n".join(self.found())
        for want in ("no file no-such.md", "0 parts called 'No such part'", "parts called 'Re'", "no effects card called invented", "needs a real division", "unknown field asets",
                     "README.md needs a reason, and must not also be in a brief"):
            self.assertIn(want, text)

    def test_missing_and_invented_briefs_are_noticed(self):
        self.plan["briefs"]["ghost"] = self.plan["briefs"].pop("whip-chain")
        text = "\n".join(self.found())
        self.assertIn("whip-chain: no entry", text)
        self.assertIn("ghost: in connections.json but there is no such", text)

    def test_a_brief_that_skips_the_tool_is_noticed(self):
        real = connect.briefs()
        with mock.patch.object(connect, "briefs", lambda: {**real, "physics": real["world"]}):
            self.assertEqual(connect.check(), ["physics: its file does not tell anyone to run connect.py brief physics"])

    def test_critics_never_see_lessons(self):
        for name in connect.FRESH:
            self.plan["briefs"][name]["lessons"] = ["camera", "performance", "edit"]
        with mock.patch.object(connect, "data", lambda n: self.plan if n == "connections.json" else self.real(n)):
            for name in connect.FRESH:
                text = "\n".join(connect.brief(name, HELD))
                self.assertNotIn(LESSON["said"], text, name)
                self.assertIn("Held back on purpose", text)
        self.assertIn(LESSON["said"], "\n".join(connect.brief("camera-move", HELD)))

    def test_owned_assets_are_offered(self):
        self.assertIn("demo:gold-foil", "\n".join(connect.brief("liquid-world", HELD)))
        self.assertNotIn("demo:gold-foil", "\n".join(connect.brief("time-play", HELD)))
        with mock.patch.object(connect, "drive", lambda: ([dict(ASSET, type="sculpture")], [], "")):
            self.assertTrue(any("nobody would be shown demo:gold-foil" in x for x in connect.check(library=True)))

    def test_search_covers_every_kind(self):
        def kinds(q):
            return set(connect.find(q, HELD)[0])
        self.assertLessEqual({"owned material", "effect"}, kinds("foil"))
        self.assertLessEqual({"lesson", "skill", "command", "agent", "research", "reference", "fusion node", "resolve", "open tool"}, kinds("camera"))
        self.assertLessEqual({"exercise"}, kinds("creativity"))
        self.assertEqual(connect.find("zzqqx", HELD)[0], {})
        with self.assertRaises(ValueError):
            connect.find("!!", HELD)

    def test_no_drive_is_said_aloud(self):
        text = "\n".join(connect.brief("world", ([], [], "the media drive is not connected")))
        self.assertIn("NOT READ", text)
        self.assertIn("the media drive is not connected", text)


if __name__ == "__main__":
    unittest.main()
