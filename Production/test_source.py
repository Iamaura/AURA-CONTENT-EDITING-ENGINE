"""Offline checks for the asset scout and effect catalog."""
import json
from pathlib import Path
import re
import sys
import tempfile
import unittest
import zipfile

sys.path.insert(0, str(Path(__file__).resolve().parent))
import source


class Source(unittest.TestCase):
    def test_every_word_must_match(self):
        self.assertEqual(source.score("wet asphalt", "Dry Asphalt", "road"), 0)
        self.assertGreater(source.score("scratches", "Scratch 01"), source.score("scratches", "Metal", "scratch"))

    def test_bad_paths_are_refused(self):
        for bad in ("../x", "/etc/x", "a/../../x", "c:\\x"):
            with self.assertRaises(ValueError):
                source.safe_name(bad)

    def test_only_https(self):
        for bad in ("http://example.com/a", "file:///etc/passwd"):
            with self.assertRaises(ValueError):
                source.open_url(bad)

    def test_zip_cannot_escape_or_explode(self):
        with tempfile.TemporaryDirectory() as t:
            t = Path(t)
            with zipfile.ZipFile(t / "a.zip", "w") as z:
                z.writestr("../evil.txt", "x")
            with self.assertRaises(ValueError):
                source.unpack(t / "a.zip", t / "out", 10**6)
            self.assertFalse((t / "evil.txt").exists())
            with zipfile.ZipFile(t / "b.zip", "w", zipfile.ZIP_DEFLATED) as z:
                z.writestr("big", b"\0" * 5_000_000)
            with self.assertRaises(ValueError):
                source.unpack(t / "b.zip", t / "out", 10**6)

    def test_unknown_source_is_refused(self):
        for bad in ("stock:1", "polyhaven:../x", "polyhaven"):
            with self.assertRaises(ValueError):
                source.get(bad)

    def test_effect_catalog(self):
        root = Path(__file__).resolve().parent
        data = json.loads((root / "effects" / "effects.json").read_text(encoding="utf-8"))
        known = {s["id"] for s in json.loads((root / "visual-research/world-morphing/sequences.json").read_text(encoding="utf-8"))["sequences"]}
        seen = set()
        self.assertEqual(len({e["id"] for e in data["effects"]}), len(data["effects"]))
        for e in data["effects"]:
            seen |= set(e["seen_in"])
            self.assertTrue(e["words"], e["id"])
            self.assertIn(e["status"], data["status_key"])
            for ref in e["assets"]:
                self.assertRegex(ref, r"^(" + "|".join(source.PROVIDERS) + r"):[A-Za-z0-9_.-]+$")
        self.assertEqual(seen, known)

    def test_museum_scans_need_a_cc0_record(self):
        def fake(access):
            def api(url, **_):
                if url.endswith("document.json"):
                    return {"metas": [{"collection": {"edanRecordId": "edanmdm:x"}}]}
                if "openaccess" in url:
                    return {"response": {"title": "T", "content": {"descriptiveNonRepeating": {
                        "metadata_usage": {"access": "CC0"},
                        "online_media": {"media": [{"type": "3d_voyager", "usage": {"access": access}}]}}}}}
                return {"rows": [{"content": {"quality": "Medium", "uri": "https://3d-api.si.edu/a/b.glb"}}]}
            return api
        real = source.api
        try:
            source.api = fake("Usage conditions apply")
            with self.assertRaises(ValueError):
                source.smithsonian_get("x", "2k")
            source.api = fake("CC0")
            self.assertEqual(source.smithsonian_get("x", "2k")["files"][0]["path"], "b.glb")
        finally:
            source.api = real


if __name__ == "__main__":
    unittest.main()
