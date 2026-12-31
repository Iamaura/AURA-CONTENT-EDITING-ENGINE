import contextlib
import hashlib
import io
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest
from unittest import mock
import director_gate
import workspace as w

class StorageTests(unittest.TestCase):
    def setUp(self):
        self.temp = TemporaryDirectory()
        base = Path(self.temp.name).resolve()
        self.repo, self.drive = base / "repo", base / "drive"
        self.repo.mkdir(); self.drive.mkdir()
        subprocess.run(["git", "init", "-q", str(self.repo)], check=True)
        (self.repo / ".gitignore").write_text("Private/\n")
        private = self.repo / "Private"
        for name, value in (("ROOT", self.repo), ("PRIVATE", private),
                            ("CONFIG", private / "Admin/LocalConfig/storage.json")):
            patch = mock.patch.object(w, name, value); patch.start(); self.addCleanup(patch.stop)
        self.addCleanup(self.temp.cleanup)
    def run_cli(self, *args):
        out = io.StringIO()
        with mock.patch.object(sys, "argv", ["workspace.py", *map(str, args)]), \
             contextlib.redirect_stdout(out), contextlib.redirect_stderr(out):
            code = w.main()
        return code, out.getvalue()
    def register(self):
        self.assertEqual(self.run_cli("storage", "--set", self.drive)[0], 0)
    def test_unset_storage_stops(self):
        self.assertEqual(self.run_cli("init")[0], 2)
        self.assertFalse((self.repo / "Private").exists())
    def test_media_on_drive_admin_on_computer(self):
        self.register()
        self.assertEqual(self.run_cli("init", "--project", "off-trends")[0], 0)
        self.assertTrue((self.drive / "Projects/off-trends/07_Delivery/Masters").is_dir())
        self.assertTrue((self.repo / "Private/Admin/Inventory").is_dir())
        self.assertFalse((self.repo / "Private/Projects").exists())
        self.assertFalse((self.drive / "Admin").exists())
    def test_missing_drive_never_falls_back(self):
        self.register()
        self.drive.rename(self.drive.with_name("unplugged"))
        code, out = self.run_cli("init")
        self.assertEqual(code, 2); self.assertIn("not found", out)
        self.assertFalse(self.drive.exists())
        self.assertFalse((self.repo / "Private/Projects").exists())
    def test_wrong_drive_and_bad_paths_refused(self):
        self.register()
        for bad in ("Private/../x", "Private/library/x", "/tmp/x", "Other/x"):
            with self.assertRaises(ValueError): w.safe_local(bad)
        (self.drive / "Library").symlink_to(self.repo)
        with self.assertRaises(ValueError): w.safe_local("Private/Library/x")
        (self.drive / w.MARKER).write_text('{"id": "other"}')
        with self.assertRaises(ValueError): w.media_root()
    def test_copy_verifies_and_keeps_original(self):
        self.register()
        src = self.repo / "take.mov"; src.write_bytes(b"take")
        dest = "Private/Library/Media/Footage/med-000001/original/take.mov"
        plan = self.repo / "plan.json"
        plan.write_text(json.dumps({"schema_version": 1, "reviewed_for_copy": True, "files": [
            {"source": str(src), "destination": dest, "sha256": hashlib.sha256(b"take").hexdigest()}]}))
        self.assertEqual(self.run_cli("copy", "--plan", plan)[0], 0)
        self.assertFalse(w.safe_local(dest).exists())
        self.assertEqual(self.run_cli("copy", "--plan", plan, "--apply")[0], 0)
        self.assertEqual(w.safe_local(dest).read_bytes(), b"take"); self.assertTrue(src.exists())
        self.assertEqual(w.logical(w.safe_local(dest)), dest)
    def test_inventory_covers_drive_without_sidecars(self):
        self.register()
        (self.drive / "Library").mkdir()
        (self.drive / "Library/a.mp4").write_bytes(b"a"); (self.drive / "Library/._a.mp4").write_bytes(b"x")
        self.assertEqual(self.run_cli("inventory")[0], 0)
        report = next((self.repo / "Private/Admin/Inventory").glob("*.json"))
        rows = json.loads(report.read_text())["entries"]
        self.assertEqual([(Path(r["source"]).name, r["location"]) for r in rows], [("a.mp4", "canonical")])
    def test_director_gate_reads_drive(self):
        self.register()
        with mock.patch.object(director_gate, "ROOT", self.repo):
            self.assertEqual(director_gate.locate(self.repo, "Private/Projects/off-trends/a"),
                             self.drive / "Projects/off-trends/a")

if __name__ == "__main__":
    unittest.main()
