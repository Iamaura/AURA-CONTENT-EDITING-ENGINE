"""PE-002: one writer, whole versions, exact inputs, a real second person, and a way back. Made-up files only."""
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta, timezone
import json
import os
import unittest

import publish
import registry
import workspace as w
from test_registry import Drive


class Publish(Drive):
    def setUp(self):
        super().setUp()
        self.assertEqual(self.cli(w, "init", "--project", "demo", "--shot", "demo:sh-010")[0], 0)
        self.wood = self.asset("ast-wood")

    def spec(self, version="v001", **more):
        return dict(dict(project_id="demo", shot_id="sh-010", artifact_id="beauty", version=version, kind="pass_sequence",
                         producer=dict(role_id="07", agent_id="builder", run_id="run-1"), receiver=dict(role_id="08"), dependencies=["ast-wood@v1"],
                         frames=dict(start=0, end_exclusive=3, name="beauty_####.exr", fps="24000/1001"),
                         host=dict(app="Blender", version="4.5"), tests=["opened the sequence"]), **more)

    def work(self, version="v001", **more):
        folder = publish.begin(self.spec(version, **more))
        for i in range(3):
            (folder / f"files/beauty_{i:04d}.exr").write_bytes(f"{version} {i}".encode())
        return folder

    def note(self, seal, **more):
        return dict(dict(role_id="08", reviewer_id="compositor", run_id="run-2", decision="accept", manifest_sha256=seal, checked=["opened all three frames"],
                         defects=[], date=(datetime.now(timezone.utc) + timedelta(seconds=1)).isoformat()), **more)

    def done(self, version="v001", **more):
        folder = self.work(version, **more)
        return publish.review(folder, self.note(publish.submit(folder, "run-1")))

    def refuses(self, words, f, *args):
        with self.assertRaises(ValueError) as e:
            f(*args)
        self.assertIn(words, str(e.exception))

    def test_pe002a_a_version_appears_whole_and_can_be_found(self):
        folder = self.work()
        self.assertEqual(registry.load().versions("demo.sh-010.passes.beauty"), [])  # unfinished work is invisible
        seal = publish.submit(folder, "run-1")
        self.assertEqual(registry.load().versions("demo.sh-010.passes.beauty"), [])
        final = publish.review(folder, self.note(seal))
        self.assertEqual((final.name, folder.exists()), ("v001", False))
        reg = registry.load()
        self.assertEqual(reg.check(["demo.sh-010.passes.beauty@v001"])["order"], ["ast-wood@v1", "demo.sh-010.passes.beauty@v001"])
        self.assertEqual(reg.affected(["ast-wood@v1"]), ["demo.sh-010.passes.beauty@v001"])
        receipt = json.loads((final / "publish.json").read_text())
        self.assertEqual((receipt["artist_release_status"], receipt["manifest_sha256"], list(receipt["closure"])), ("not_requested", seal, ["ast-wood@v1"]))

    def test_pe002a_only_one_writer_gets_a_version(self):
        def go(i):
            try:
                return publish.begin(self.spec())
            except ValueError as e:
                return str(e)
        with ThreadPoolExecutor(8) as pool:
            got = list(pool.map(go, range(8)))
        self.assertEqual(sum(not isinstance(g, str) for g in got), 1)
        self.assertTrue(all("already reserved" in g for g in got if isinstance(g, str)))
        folder = next(g for g in got if not isinstance(g, str))
        self.refuses("only the run that reserved", publish.submit, folder, "run-9")

    def test_pe002a_published_versions_are_never_written_again(self):
        final = self.done()
        before = self.files_now()
        self.refuses("already published", publish.begin, self.spec())
        self.refuses(".partial", publish.submit, final, "run-1")
        self.assertEqual(self.files_now(), before)

    def test_pe002a_broken_sequences_stop(self):
        f = self.work()
        files = f / "files"
        (files / "beauty_0001.exr").rename(files / "beauty_0007.exr")
        self.refuses("1 frames are missing", publish.submit, f, "run-1")
        (files / "beauty_0001.exr").write_bytes(b"x")
        self.refuses("do not belong", publish.submit, f, "run-1")
        (files / "beauty_0007.exr").unlink()
        (files / "beauty_0002.exr").write_bytes(b"")
        self.refuses("empty files", publish.submit, f, "run-1")
        (files / "beauty_0002.exr").unlink()
        (files / "beauty_0002.exr").symlink_to(files / "beauty_0001.exr")
        self.refuses("is a link", publish.submit, f, "run-1")
        self.assertFalse((f / "candidate.json").exists())
        self.refuses("start before end", publish.begin, self.spec("v002", frames=dict(start=3, end_exclusive=3, name="a_#.exr")))
        self.refuses("needs its frames", publish.begin, self.spec("v002", frames=None))

    def test_pe002a_stale_or_uncleared_inputs_stop_at_every_step(self):
        self.asset("ast-check", rights="check")
        self.refuses("rights", publish.begin, self.spec(dependencies=["ast-check@v1"]))
        self.refuses("no_version", publish.begin, self.spec(dependencies=["ast-wood"]))
        file, first, second = self.wood / "original/a.bin", self.work("v001"), self.work("v002")
        good = file.read_bytes()
        seal = publish.submit(second, "run-1")
        file.write_bytes(good + b"!")
        self.refuses("changed", publish.submit, first, "run-1")
        self.refuses("changed", publish.review, second, self.note(seal))
        self.assertFalse((second / "review.json").exists())
        data = json.loads((self.wood / "asset.json").read_text())  # a quiet rewrite of file and record together
        data["files"][0].update(sha256=w.sha256(file), bytes=len(good) + 1)
        (self.wood / "asset.json").write_text(json.dumps(data))
        self.refuses("changed since this work began", publish.submit, first, "run-1")
        self.refuses("changed since this work began", publish.review, second, self.note(seal))

    def test_pe002a_absent_or_invalid_reviews_publish_nothing(self):
        folder = self.work()
        self.refuses("nothing was submitted", publish.review, folder, self.note("0" * 64))
        seal = publish.submit(folder, "run-1")
        for words, change in (("maker cannot", dict(reviewer_id="Builder ")), ("another run", dict(run_id="RUN 1")), ("different files", dict(manifest_sha256="0" * 64)),
                              ("receiving role", dict(role_id="07")), ("date", dict(date="2020-01-01T00:00:00+00:00")), ("date", dict(date="2099-01-01T00:00:00+00:00")),
                              ("date", dict(date=None)), ("opened and checked", dict(checked=[])), ("decision", dict(decision="fine")), ("defects", dict(decision="revise"))):
            self.refuses(words, publish.review, folder, self.note(seal, **change))
        (folder / "files/beauty_0000.exr").write_bytes(b"swapped after submitting")
        self.refuses("files changed", publish.review, folder, self.note(seal))
        self.assertFalse((folder / "review.json").exists())
        self.assertEqual(registry.load().versions("demo.sh-010.passes.beauty"), [])

    def test_pe002a_sent_back_work_needs_a_new_number(self):
        folder = self.work()
        seal = publish.submit(folder, "run-1")
        self.assertIsNone(publish.review(folder, self.note(seal, decision="revise", defects=["edge flickers at frame 2"])))
        self.refuses("already has a review", publish.review, folder, self.note(seal))
        self.refuses("already submitted", publish.submit, folder, "run-1")
        self.refuses("already reserved", publish.begin, self.spec())
        self.assertEqual([r["state"] for r in publish.status("demo")], ["sent back"])
        self.assertEqual(self.done("v002").name, "v002")

    def test_pe002a_an_interrupted_publish_finishes(self):
        folder = self.work()
        n = self.note(publish.submit(folder, "run-1"))
        publish.write_new(folder / "review.json", n)  # the power went out right here
        self.assertEqual(publish.status("demo")[0]["state"], "accepted, not finished publishing")
        self.assertEqual(publish.review(folder, n).name, "v001")

    def test_pe002a_choosing_and_going_back(self):
        self.done("v001")
        self.done("v002")
        a, b = "demo.sh-010.passes.beauty@v001", "demo.sh-010.passes.beauty@v002"
        publish.select(a, "editor", "first good one")
        publish.select(b, "editor", "better edge")
        self.refuses("already in use", publish.select, b, "editor", "again")
        before = {k: v for k, v in self.files_now().items() if "/selection/" not in k}
        self.assertEqual(publish.select(a, "editor", "go back")["before"], b)
        self.assertEqual({k: v for k, v in self.files_now().items() if "/selection/" not in k}, before)
        self.assertEqual([(r["key"], r["used"]) for r in publish.status("demo", "sh-010")], [(a, True), (b, False)])
        self.assertEqual(len(list(self.drive.rglob("selection/*.json"))), 3)
        self.refuses("no record", publish.select, "demo.sh-010.passes.beauty@v009", "editor", "x")
        self.refuses("not a published", publish.select, "ast-wood@v1", "editor", "x")

    def test_pe002a_a_changed_input_marks_its_users_and_edits_nothing(self):
        final = self.done()
        key = "demo.sh-010.passes.beauty@v001"
        publish.select(key, "editor", "good")
        kept = (final / "publish.json").read_bytes()
        (self.wood / "original/a.bin").write_bytes(b"other")
        row = publish.status("demo")[0]
        self.assertEqual((row["state"], row["used"], row["why"]), ("needs a new check", True, "ast-wood@v1 changed"))
        self.assertEqual(self.cli(publish, "status", "demo")[0], 1)
        self.assertEqual((final / "publish.json").read_bytes(), kept)

    def test_pe002a_an_edited_receipt_is_noticed(self):
        final = self.done()
        d = json.loads((final / "publish.json").read_text())
        (final / "files/beauty_0000.exr").write_bytes(b"new")
        d["files"][0].update(bytes=3, sha256=w.sha256(final / "files/beauty_0000.exr"))
        (final / "publish.json").write_text(json.dumps(d))
        self.assertEqual(self.codes("demo.sh-010.passes.beauty@v001"), ["record_changed"])
        self.refuses("record_changed", publish.select, "demo.sh-010.passes.beauty@v001", "editor", "x")

    def rewrite(self, folder, data):
        """Change a file and its record together, so the record alone looks fine."""
        (folder / "original/a.bin").write_bytes(data)
        d = json.loads((folder / "asset.json").read_text())
        d["files"][0].update(sha256=w.sha256(folder / "original/a.bin"), bytes=len(data))
        (folder / "asset.json").write_text(json.dumps(d))

    def test_pe002a_a_quiet_change_far_below_is_seen_everywhere(self):
        self.asset("ast-table", needs=["ast-wood@v1"])  # the table does not pin its wood
        first = self.work("v001", dependencies=["ast-table@v1"])
        second = self.work("v002", dependencies=["ast-table@v1"])
        publish.review(first, self.note(publish.submit(first, "run-1")))
        key = "demo.sh-010.passes.beauty@v001"
        publish.select(key, "editor", "good")
        self.rewrite(self.wood, b"different wood")
        self.assertEqual(self.codes("ast-table@v1"), [])
        self.refuses("ast-wood@v1 changed since", publish.submit, second, "run-1")
        self.assertEqual(self.codes(key), ["changed_since_pinned"])
        self.assertEqual(self.cli(publish, "status", "demo")[0], 1)

    def test_pe002a_an_optional_input_that_turns_up_later(self):
        folder = self.work(dependencies=[dict(key="ast-lamp@v1", required=False)])
        self.asset("ast-lamp")
        self.refuses("ast-lamp@v1 changed since", publish.submit, folder, "run-1")

    def test_pe002a_a_wrong_fingerprint_in_the_request(self):
        self.refuses("changed since", publish.begin, self.spec(dependencies=[dict(key="ast-wood@v1", manifest_sha256="0" * 64)]))

    def test_pe002a_one_name_for_two_kinds(self):
        self.done()
        folder = publish.begin(self.spec(kind="comp", frames=None))
        (folder / "files/a.comp").write_bytes(b"c")
        publish.review(folder, self.note(publish.submit(folder, "run-1")))
        for k in ("passes", "fusion"):
            self.assertEqual(self.codes(f"demo.sh-010.{k}.beauty@v001"), [])

    def test_pe002a_nothing_unusable_is_published(self):
        for words, needs in (("exact version", [dict(key="ast-lamp", required=False)]), ("cannot need itself", [dict(key="demo.sh-010.passes.beauty@v001", required=False)])):
            self.refuses(words, publish.begin, self.spec(dependencies=needs))
        for change in (dict(host={}), dict(tests=[]), dict(frames=dict(start=0, end_exclusive=3, name="a_#.exr", fps=23.976)), dict(frames=dict(start=0, end_exclusive=3, name="a:_#.exr", fps=24))):
            with self.assertRaises(ValueError):
                publish.begin(self.spec(**change))
        folder = publish.begin(self.spec(kind="comp", frames=None))
        (folder / "files/a:b.comp").write_bytes(b"c")
        self.refuses("unsafe", publish.submit, folder, "run-1")

    def test_pe002a_strays_stop_before_publishing(self):
        folder = self.work()
        (folder / "notes.txt").write_text("x")
        self.refuses("notes.txt", publish.submit, folder, "run-1")
        (folder / "notes.txt").unlink()
        n = self.note(publish.submit(folder, "run-1"))
        (folder / "later.txt").write_text("x")
        self.refuses("later.txt", publish.review, folder, n)
        (folder / "later.txt").unlink()
        final = publish.review(folder, n)
        (final / "files/more").symlink_to(self.wood)
        self.assertEqual(self.codes("demo.sh-010.passes.beauty@v001"), ["extra_file"])

    def test_pe002a_shut_folders_are_named_and_hide_nothing(self):
        self.done("v001")
        bad = self.work("v002")
        (bad / "files/sub").mkdir()
        (bad / "files/sub").chmod(0)
        final = self.done("v003")
        try:
            with self.assertRaises(OSError):
                publish.submit(bad, "run-1")
            bad.chmod(0)
            final.chmod(0)
            self.assertEqual([r["state"] for r in publish.status("demo")], ["published", "cannot be read", "cannot be read"])
        finally:
            bad.chmod(0o755)
            final.chmod(0o755)
            (bad / "files/sub").chmod(0o755)

    def test_pe002a_an_optional_input_that_was_used_and_is_gone(self):
        self.done(dependencies=[dict(key="ast-wood@v1", required=False)])
        self.wood.rename(self.drive / "gone")
        self.assertEqual(self.codes("demo.sh-010.passes.beauty@v001"), ["missing"])

    def test_pe002a_two_versions_cannot_need_each_other(self):
        self.done("v001", dependencies=[dict(key="demo.sh-010.passes.beauty@v002", required=False)])
        self.refuses("need each other", publish.begin, self.spec("v002", dependencies=["demo.sh-010.passes.beauty@v001"]))

    def test_pe002a_a_lost_receipt_is_named(self):
        (self.done() / "publish.json").unlink()
        self.assertEqual([(r["key"], r["state"]) for r in publish.status("demo")], [("demo.sh-010.passes.beauty@v001", "its receipt is missing")])

    def test_pe002a_a_reservation_that_was_moved_or_edited(self):
        folder = self.work()
        seal = publish.submit(folder, "run-1")
        d = json.loads((folder / "reservation.json").read_text())
        (folder / "reservation.json").write_text(json.dumps(dict(d, producer=dict(d["producer"], agent_id="someone"))))
        self.refuses("reservation changed", publish.review, folder, self.note(seal))
        (folder / "reservation.json").write_text(json.dumps(d))
        moved = folder.rename(folder.with_name("v005.partial"))
        self.refuses("another folder", publish.review, moved, self.note(seal))

    def test_pe002a_records_are_whole_or_absent(self):
        folder = self.work()
        n = self.note(publish.submit(folder, "run-1"))

        def cut(*_):
            raise OSError("power cut")
        real = os.fsync
        os.fsync = cut
        try:
            with self.assertRaises(OSError):
                publish.review(folder, n)
        finally:
            os.fsync = real
        self.assertFalse((folder / "review.json").exists())
        (folder / ".review.json.lock").mkdir()  # left by a crash, long ago
        self.refuses(".review.json.lock", publish.review, folder, n)  # named, never cleared by itself
        (folder / ".review.json.lock").rmdir()
        self.assertEqual(publish.review(folder, n).name, "v001")

    def test_pe002a_two_writers_one_record(self):
        def go(i):
            try:
                publish.write_new(self.drive / "r.json", dict(i=i))
                return i
            except FileExistsError:
                return None
        with ThreadPoolExecutor(8) as pool:
            won = [i for i in pool.map(go, range(8)) if i is not None]
        self.assertEqual([json.loads((self.drive / "r.json").read_text())["i"]], won)
        self.assertEqual(sorted(p.name for p in self.drive.iterdir() if "r.json" in p.name), ["r.json"])

    def test_pe002a_the_choice_is_held_to_its_exact_files(self):
        final, key = self.done(), "demo.sh-010.passes.beauty@v001"
        publish.select(key, "editor", "good")
        d = json.loads((final / "publish.json").read_text())
        (final / "files/beauty_0000.exr").write_bytes(b"new")  # redo every fingerprint too
        d["files"][0].update(bytes=3, sha256=w.sha256(final / "files/beauty_0000.exr"))
        d["manifest_sha256"] = d["review"]["manifest_sha256"] = registry.manifest(d["id"], d["version"], d["files"], d["dependencies"])
        d["receipt_sha256"] = registry.seal(d)
        (final / "publish.json").write_text(json.dumps(d))
        self.assertEqual(self.codes(key), [])
        self.assertEqual(publish.status("demo")[0]["why"], "not the version that was chosen")
        final.rename(self.drive / "gone")
        self.assertEqual([(r["state"], r["used"]) for r in publish.status("demo")], [("chosen, but it is not there", True)])
        self.assertEqual(self.cli(publish, "status", "demo")[0], 1)

    def test_pe002a_a_hole_or_damage_in_the_choices(self):
        self.done("v001")
        self.done("v002")
        for v in ("v001", "v002"):
            publish.select(f"demo.sh-010.passes.beauty@{v}", "editor", "x")
        log = next(self.drive.rglob("selection"))
        (log / "000002.json").write_text("{")
        self.assertIn("cannot be read", publish.status("demo")[0]["state"])
        (log / "000002.json").rename(log / "000003.json")
        (log / "000003.json").write_text("{\"number\": 3}")
        self.refuses("has a hole", publish.select, "demo.sh-010.passes.beauty@v001", "editor", "x")

    def test_pe002a_any_edit_to_a_receipt_or_folder_shows(self):
        final, key = self.done(), "demo.sh-010.passes.beauty@v001"
        kept = (final / "publish.json").read_text()
        for change in (dict(state="revise"), dict(artist_release_status="approved_exact_version"), dict(frames=None), dict(review=dict(json.loads(kept)["review"], reviewer_id="builder"))):
            (final / "publish.json").write_text(json.dumps(dict(json.loads(kept), **change)))
            self.assertEqual(self.codes(key), ["record_changed"], change)
        d = json.loads(kept)
        d["review"]["decision"] = "blocked"
        (final / "publish.json").write_text(json.dumps(dict(d, receipt_sha256=registry.seal(d))))
        self.assertEqual(self.codes(key), ["record_changed"])
        (final / "publish.json").write_text(json.dumps(dict(json.loads(kept), id="demo.sh-010.passes.other")))
        self.assertEqual(len(registry.load().bad), 1)
        (final / "publish.json").write_text(kept)
        (final / "files/.DS_Store").write_bytes(b"finder")
        self.assertEqual(self.codes(key), [])
        (final / "files/late.exr").write_bytes(b"x")
        self.assertEqual(self.codes(key), ["extra_file"])


if __name__ == "__main__":
    unittest.main()
