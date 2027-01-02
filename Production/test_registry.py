"""PE-001: exact versions, what they need, and what depends on them. Made-up files in a throwaway folder."""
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

import registry
import workspace as w


def sha(data):
    return hashlib.sha256(data).hexdigest()


class Drive(unittest.TestCase):
    """A pretend repo and a pretend media drive."""
    def setUp(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        base = Path(temp.name).resolve()
        self.repo, self.drive = base / "repo", base / "drive"
        self.repo.mkdir()
        self.drive.mkdir()
        subprocess.run(["git", "init", "-q", str(self.repo)], check=True)
        (self.repo / ".gitignore").write_text("Private/\n")
        private = self.repo / "Private"
        for name, value in (("ROOT", self.repo), ("PRIVATE", private), ("CONFIG", private / "Admin/LocalConfig/storage.json")):
            patch = mock.patch.object(w, name, value)
            patch.start()
            self.addCleanup(patch.stop)
        self.assertEqual(self.cli(w, "storage", "--set", self.drive)[0], 0)

    def cli(self, module, *args):
        out = io.StringIO()
        with mock.patch.object(sys, "argv", [module.__name__, *map(str, args)]), contextlib.redirect_stdout(out), contextlib.redirect_stderr(out):
            try:
                code = module.main()
            except (OSError, ValueError, KeyError) as e:  # what each file's last lines do
                print(f"Stopped: {e}")
                code = 2
        return code, out.getvalue()

    def asset(self, ident, version="v1", needs=(), data=None, rights="clear", group="Materials", **more):
        data = data if data is not None else f"{ident} {version}".encode()
        folder = self.drive / "Library/Assets" / group / ident / version
        (folder / "original").mkdir(parents=True)
        (folder / "original/a.bin").write_bytes(data)
        record = dict(schema_version=1, asset_id=ident, source_version=version, title=ident, production_clearance=rights, dependencies=list(needs),
                      files=[dict(relative_path="original/a.bin", sha256=sha(data), bytes=len(data))])
        record.update(more)
        (folder / "asset.json").write_text(json.dumps(record))
        return folder

    def shot(self, project, rows):
        folder = self.drive / "Projects" / project / "00_Admin"
        folder.mkdir(parents=True)
        (folder / "project.json").write_text(json.dumps(dict(project_id=project, shots=rows)))

    def files_now(self):
        return {p.relative_to(self.drive).as_posix(): p.read_bytes() for p in self.drive.rglob("*") if p.is_file()}

    def codes(self, *keys, **how):
        return sorted({p["code"] for p in registry.load().check(list(keys), **how)["problems"]})


class Resolve(Drive):
    def chain(self):
        """wood -> table -> room -> shot, with a lamp the room can live without."""
        self.asset("ast-wood")
        self.asset("ast-table", needs=["ast-wood@v1"])
        self.asset("ast-room", needs=["ast-table@v1", dict(key="ast-lamp@v1", role="light", required=False)])
        self.asset("ast-other")
        self.shot("demo", [dict(shot_id="sh-010", asset_version_ids=["ast-room@v1"]), dict(shot_id="sh-020", asset_version_ids=["ast-other@v1"])])

    def test_pe001a_closure_and_reverse_are_exact(self):
        self.chain()
        before, reg = self.files_now(), registry.load()
        r = reg.check(["demo.sh-010@working"])
        self.assertEqual((r["status"], r["order"]), ("ok", ["ast-wood@v1", "ast-table@v1", "ast-room@v1", "demo.sh-010@working"]))
        self.assertEqual([n["key"] for n in r["notes"]], ["ast-lamp@v1"])
        self.assertEqual(reg.affected(["ast-wood@v1"]), ["ast-room@v1", "ast-table@v1", "demo.sh-010@working"])
        self.assertEqual(reg.affected(["ast-lamp@v1"]), ["ast-room@v1", "demo.sh-010@working"])
        self.assertEqual(reg.affected(["ast-other@v1"]), ["demo.sh-020@working"])
        self.assertEqual(self.files_now(), before)  # reading writes nothing

    def test_pe001a_changed_byte_blocks_everything_above_it(self):
        self.chain()
        f = self.drive / "Library/Assets/Materials/ast-wood/v1/original/a.bin"
        f.write_bytes(f.read_bytes()[:-1] + b"9")  # same size
        self.assertEqual(self.codes("demo.sh-010@working"), ["changed"])
        self.assertEqual(self.codes("demo.sh-020@working"), [])
        fast = registry.load().check(["demo.sh-010@working"], hashes=False)
        self.assertEqual((fast["status"], fast["hashes_checked"]), ("ok", False))
        code, out = self.cli(registry, "check", "--fast", "ast-wood@v1")
        self.assertIn("not proof", out)
        self.assertEqual(self.cli(registry, "check", "ast-wood@v1")[0], 1)

    def test_pe001a_missing_file_record_and_version(self):
        self.chain()
        self.assertEqual(self.codes("ast-nothing@v1"), ["missing"])
        self.assertEqual(self.codes("ast-wood"), ["no_version"])
        self.assertIn("ast-wood@v1", self.cli(registry, "check", "ast-wood")[1])
        (self.drive / "Library/Assets/Materials/ast-wood/v1/original/a.bin").unlink()
        self.assertEqual(self.codes("ast-room@v1"), ["missing_member"])
        self.asset("ast-empty", files=[])
        self.assertEqual(self.codes("ast-empty@v1"), ["missing_member"])

    def test_pe001a_two_records_for_one_version_are_never_chosen_between(self):
        self.asset("ast-wood")
        self.asset("ast-wood", group="Textures")
        self.asset("ast-table", needs=[dict(key="ast-wood@v1", required=False)])
        self.assertEqual(self.codes("ast-wood@v1"), ["ambiguous"])
        self.assertEqual(self.codes("ast-table@v1"), ["ambiguous"])

    def test_pe001a_circles_are_found_and_end(self):
        self.asset("ast-a", needs=["ast-b@v1"])
        self.asset("ast-b", needs=["ast-c@v1"])
        self.asset("ast-c", needs=["ast-a@v1"])
        self.asset("ast-self", needs=["ast-self@v1"])
        reg = registry.load()
        found = reg.check(["ast-a@v1"])["problems"]
        self.assertEqual([p["code"] for p in found], ["cycle"])
        self.assertIn("ast-a@v1 needs ast-b@v1 needs ast-c@v1 needs ast-a@v1", found[0]["detail"])
        self.assertEqual(self.codes("ast-self@v1"), ["cycle"])
        self.assertEqual(reg.affected(["ast-a@v1"]), ["ast-b@v1", "ast-c@v1"])

    def test_pe001a_a_shared_part_is_not_a_circle(self):
        self.asset("ast-wood")
        self.asset("ast-x", needs=["ast-wood@v1"])
        self.asset("ast-y", needs=["ast-wood@v1", "ast-x@v1"])
        r = registry.load().check(["ast-y@v1", "ast-x@v1"])
        self.assertEqual((r["status"], r["order"]), ("ok", ["ast-wood@v1", "ast-x@v1", "ast-y@v1"]))

    def test_pe001a_names_that_lead_outside(self):
        secret = self.repo / "secret.bin"
        secret.write_bytes(b"s")
        for i, bad in enumerate(("../../../../../../repo/secret.bin", str(secret), "a\\b", "C:/x", "", "original/./a.bin")):
            self.asset(f"ast-bad{i}", files=[dict(relative_path=bad, sha256=sha(b"s"), bytes=1)])
            self.assertEqual(self.codes(f"ast-bad{i}@v1"), ["unsafe_path"], bad)
        folder = self.asset("ast-link")
        (folder / "original/a.bin").unlink()
        (folder / "original/a.bin").symlink_to(secret)
        self.assertEqual(self.codes("ast-link@v1"), ["unsafe_path"])

    def test_pe001a_a_linked_folder_is_not_ours(self):
        real = self.asset("ast-wood")
        away = self.repo / "away"
        real.rename(away)
        real.symlink_to(away)
        reg = registry.load()
        self.assertEqual((len(reg.nodes), [p["code"] for p in reg.bad]), (0, ["bad_record"]))

    def test_pe001a_offline_and_wrong_drive_stop(self):
        self.chain()
        (self.drive / w.MARKER).write_text('{"id": "other"}')
        with self.assertRaises(w.WrongDrive):
            registry.load()
        self.assertEqual(self.cli(registry, "list")[0], 2)
        self.drive.rename(self.drive.with_name("unplugged"))
        with self.assertRaises(w.DriveOffline):
            registry.load()
        code, out = self.cli(registry, "check", "ast-wood@v1")
        self.assertEqual(code, 2)
        self.assertIn("not found", out)
        self.assertFalse(self.drive.exists())
        self.assertFalse((self.repo / "Private/Library").exists())

    def test_pe001a_unclear_rights_block(self):
        self.asset("ast-check", rights="check")
        self.asset("ast-none", rights=None)
        self.asset("ast-room", needs=["ast-check@v1"])
        for k in ("ast-check@v1", "ast-none@v1", "ast-room@v1"):
            self.assertEqual(self.codes(k), ["rights"])
            self.assertEqual(self.codes(k, rights=False), [])

    def test_pe001a_a_pinned_input_that_changed(self):
        self.asset("ast-wood")
        pin = registry.load().nodes["ast-wood@v1"][0]["manifest"]
        self.asset("ast-good", needs=[dict(key="ast-wood@v1", manifest_sha256=pin)])
        self.asset("ast-old", needs=[dict(key="ast-wood@v1", manifest_sha256="0" * 64)])
        self.assertEqual(self.codes("ast-good@v1"), [])
        self.assertEqual(self.codes("ast-old@v1"), ["changed_since_pinned"])
        self.assertEqual(self.codes("ast-good@v1", "ast-old@v1"), ["changed_since_pinned"])  # seen before, still checked

    def test_pe001a_records_that_cannot_be_trusted_are_named(self):
        self.asset("ast-wrong", asset_id="ast-someone-else")
        self.asset("ast-version", source_version="v2")
        self.asset("ast-needs", dependencies=[dict(key="ast-x@v1", required="yes")])
        folder = self.asset("ast-broken")
        (folder / "asset.json").write_text("{")
        (folder / "._asset.json").write_bytes(b"\0")
        reg = registry.load()
        self.assertEqual(sorted(p["key"] for p in reg.bad), ["v1"] * 4)
        self.assertEqual(len(reg.nodes), 0)
        self.assertIn("could not be read", reg.check(["ast-broken@v1"])["problems"][0]["detail"])

    def test_pe001a_versions_as_they_are_really_written(self):
        self.asset("ast-comp", "v4.1.0", source_version="4.1.0 at 0304d95b")
        self.asset("ast-font", "2k-jpg", source_version="2K-JPG")
        self.asset("ast-almost", "v4.1.0", source_version="4.1.01")
        self.assertEqual(sorted(registry.load().nodes), ["ast-comp@v4.1.0", "ast-font@2k-jpg"])

    def test_pe001a_old_library_and_takes(self):
        old = self.drive / "Library/BlenderAssets/models/boombox"
        old.mkdir(parents=True)
        (old / "a.gltf").write_bytes(b"g")
        row = dict(id="boombox", name="Boombox", resolution="2k", license="CC0 1.0", commercial=True, acquired="2026-12-30",
                   files=[dict(path="models/boombox/a.gltf", sha256=sha(b"g"), size=1)])
        (self.drive / "Library/BlenderAssets/registry.json").write_text(json.dumps([row, dict(row, id="paid", commercial=False)]))
        (old / "source.json").write_text(json.dumps(row))  # the same asset listed again is not a second one
        take = self.drive / "Library/Media/Footage/med-000001/original"
        take.mkdir(parents=True)
        (take / "take.mov").write_bytes(b"t")
        media = dict(media_id="med-000001", canonical_relative_path="Private/Library/Media/Footage/med-000001/original/take.mov", sha256=sha(b"t"),
                     bytes=1, rights_evidence_local="own performance")
        (take.parent / "media.json").write_text(json.dumps(media))
        self.shot("demo", [dict(shot_id=None), dict(shot_id="sh-010", source_media_ids=["med-000001"], asset_version_ids=["ast-polyhaven-boombox@2k"])])
        self.assertEqual(self.codes("demo.sh-010@working"), [])
        self.assertEqual(self.codes("ast-polyhaven-paid@2k"), ["rights"])
        self.assertEqual(registry.load().affected(["med-000001@original"]), ["demo.sh-010@working"])

    def test_pe001a_places_that_cannot_be_read_are_named(self):
        self.asset("ast-wood")
        group = self.drive / "Library/Assets/Materials"
        (group / "ast-wood/asset.json").write_text("{}")
        shut = self.drive / "Library/Assets/Shut"
        shut.mkdir()
        real = registry.os.scandir

        def scan(p):
            if Path(p) == shut:
                raise PermissionError(13, "Permission denied")
            return real(p)
        with mock.patch.object(registry.os, "scandir", scan):
            self.assertEqual(sorted(p["code"] for p in registry.load().bad), ["bad_record", "unreadable"])

    def test_pe001a_one_shut_folder_hides_nothing_else(self):
        shut = self.asset("ast-mmm")
        self.asset("ast-zzz")
        self.asset("ast-deep")
        deep = self.drive / "Library/Assets/Materials/ast-deep/v2/v9"
        deep.mkdir(parents=True)
        (deep / "asset.json").write_text("{}")
        shut.chmod(0)
        try:
            code, out = self.cli(registry, "list")
        finally:
            shut.chmod(0o755)
        self.assertEqual(code, 0)
        self.assertIn("ast-zzz@v1", out)
        self.assertIn("ast-mmm/v1", out)
        self.assertIn("v2/v9/asset.json", out)

    def test_pe001a_a_misspelled_name_is_not_unused(self):
        self.asset("ast-wood")
        self.assertEqual(self.cli(registry, "affected", "ast-wood@v1")[0], 0)
        self.assertEqual(self.cli(registry, "affected", "ast-wodo@v1")[0], 2)

    def test_pe001a_a_file_listed_twice_and_a_take_kept_elsewhere(self):
        row = dict(relative_path="original/a.bin", sha256="0" * 64, bytes=1)
        self.asset("ast-twice", files=[row, dict(row, relative_path="original/A.bin")])
        home = self.drive / "Library/Media/Footage/med-000001"
        home.mkdir(parents=True)
        (home / "media.json").write_text(json.dumps(dict(media_id="med-000001", canonical_relative_path="Private/Library/Media/Footage/other/t.mov", sha256="0" * 64, bytes=1)))
        reg = registry.load()
        self.assertEqual((len(reg.nodes), len(reg.bad)), (0, 2))


if __name__ == "__main__":
    unittest.main()
