"""RV: a review is by someone else, a yes belongs to one exact file, and a preview is never a master. Made-up files only."""
import copy
import json
from pathlib import Path
import shutil
import subprocess
import sys
import unittest
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent))
import checks  # noqa: E402
import deliver  # noqa: E402
import learn  # noqa: E402
import test_director_gate as fixture  # noqa: E402
from director_gate import validate  # noqa: E402

LATER = "2026-12-24T10:00:00+00:00"


class Case(fixture.GateTests):
    """Borrows the made-up packet, not its tests."""


for n in [n for n in dir(fixture.GateTests) if n.startswith("test_")]:
    setattr(Case, n, None)


class Review(Case):
    def says(self, p, text):
        errors = validate(p, self.root)
        self.assertTrue(any(text in e for e in errors), f"{text!r} not in {errors}")

    def test_rv01_two_different_runs_pass(self):
        self.assertEqual(validate(self.packet(), self.root), [])

    def test_rv01_the_same_person_written_differently_is_refused(self):
        for name in ("builder", "Builder ", "BUILD-ER"):
            p = self.packet()
            s = p["shots"][0]
            s["independent_review"] = self.review(s["motion_proof"]["sha256"], reviewer_id=name)
            self.says(p, "distinct actual reviewer")

    def test_rv01_a_new_name_in_the_same_run_is_refused(self):
        for run in ("run-build", "RUN BUILD", "", None):
            p = self.packet()
            s = p["shots"][0]
            s["independent_review"] = self.review(s["motion_proof"]["sha256"], reviewer_id="Somebody Else", run_id=run)
            self.says(p, "different run")

    def test_rv01_the_same_name_in_other_letters_is_the_same_name(self):
        for a, b in (("Zo\u00eb", "Zoe\u0308"), ("builder", "\uff42\uff55\uff49\uff4c\uff44\uff45\uff52")):
            p = self.packet()
            s = p["shots"][0]
            s["builder_id"] = a
            s["independent_review"] = self.review(s["motion_proof"]["sha256"], reviewer_id=b)
            self.says(p, "distinct actual reviewer")

    def test_rv01_no_builder_run_may_review_any_shot(self):
        p = self.packet()
        other = copy.deepcopy(p["shots"][0])
        other.update(shot_id="sh-020", builder_run_id="run-build-2", independent_review=self.review(other["motion_proof"]["sha256"], "sh-020"))
        p["shots"].append(other)
        p["planned_shot_ids"].append("sh-020")
        self.assertEqual(validate(p, self.root), [])
        p["shots"][0]["independent_review"] = self.review(p["shots"][0]["motion_proof"]["sha256"], reviewer_id="Somebody Else", run_id="run-build-2")
        self.says(p, "different run")
        p = self.packet()
        p["run_id"] = "run-lead"
        p["shots"][0]["independent_review"] = self.review(p["shots"][0]["motion_proof"]["sha256"], run_id="run-lead")
        self.says(p, "different run")

    def test_rv02_nothing_is_decided_in_the_future(self):
        p = self.packet()
        p["shots"][0]["independent_review"] = self.review(p["shots"][0]["motion_proof"]["sha256"], date="2098-01-01T00:00:00+00:00")
        self.says(p, "not in the future")

    def test_rv01_the_limit_is_stated(self):
        import director_gate
        self.assertIn("does not prove who typed them", director_gate.LIMIT)

    def test_rv02_a_changed_render_needs_a_new_review(self):
        p = self.packet()
        p["shots"][0]["motion_proof"] = self.art()  # a new file with an honest fingerprint
        new = self.project / "another.txt"
        new.write_text("different render")
        p["shots"][0]["motion_proof"] = {"path": new.relative_to(self.root).as_posix(), "sha256": fixture.hashlib.sha256(new.read_bytes()).hexdigest()}
        self.says(p, "different file than the one shown")

    def test_rv02_scores_changed_after_the_review_are_seen(self):
        p = self.packet()
        p["shots"][0]["independent_review"]["scores"]["narrative"] = 3
        self.says(p, "scores differs from the review record")

    def test_rv02_low_scores_bad_types_and_open_stops_block(self):
        for scores, text in (({k: 3 for k in fixture.CRITERIA}, ">=34"), ({**{k: 4 for k in fixture.CRITERIA}, "motion_transition": 2}, ">=34"),
                             ({k: True for k in fixture.CRITERIA}, ">=34"), ({k: 4.0 for k in fixture.CRITERIA}, ">=34"), ({}, ">=34")):
            p = self.packet()
            s = p["shots"][0]
            s["independent_review"] = self.review(s["motion_proof"]["sha256"], scores=scores)
            self.says(p, text)
        p = self.packet()
        s = p["shots"][0]
        s["independent_review"] = self.review(s["motion_proof"]["sha256"], hard_stops_passed={k: 1 for k in fixture.HARD_STOPS})
        self.says(p, "hard stop")

    def test_rv02_missing_or_empty_evidence_blocks(self):
        p = self.packet()
        p["shots"][0]["independent_review"]["record"] = self.art()  # a text file is not a review
        self.says(p, "must be a JSON record")
        p = self.packet()
        (self.root / p["shots"][0]["independent_review"]["record"]["path"]).unlink()
        self.says(p, "missing")
        p = self.packet()
        del p["treatment_approval"]["record"]
        self.says(p, "treatment approval record")

    def test_rv02_an_exact_release_passes_and_each_broken_part_blocks(self):
        self.assertEqual(validate(self.delivery(), self.root), [])
        good = self.delivery()
        sha = good["master"]["sha256"]
        yes = {"verdict": "approved", "scope": "release", "said": "x", "sha256": sha, "date": "2026-12-23T10:00:00+00:00"}
        for change, text in (({"sha256": "0" * 64}, "different file than this master"), ({"scope": "look"}, "not for release"), ({"verdict": "maybe"}, "approval required"),
                             ({"verdict": "rejected"}, "approval required"), ({"said": " "}, "approval required"), ({"date": "2026-12-21T00:00:00+00:00"}, "ask again"),
                             ({"date": "soon"}, "time zone"), ({"date": "2026-12-23"}, "time zone")):
            p = copy.deepcopy(good)
            p["artist_delivery_approval"] = self.rec({**yes, **change})
            self.says(p, text)
        p = copy.deepcopy(good)
        p["release_review"] = self.review(sha, None, LATER)  # scored again after the yes
        self.says(p, "ask again")
        p = copy.deepcopy(good)
        p["release_review"] = self.review(sha, None, reviewer_id="builder")
        self.says(p, "distinct actual reviewer")
        p = copy.deepcopy(good)
        p["source_audio_check"] = self.rec({"master_sha256": sha, "faults": ["Right side is missing"]})
        self.says(p, "clean sound report")
        for key in ("release_review", "artist_delivery_approval", "source_audio_check", "master"):
            p = copy.deepcopy(good)
            del p[key]
            self.assertTrue(validate(p, self.root), key)


class Delivery(Case):
    def setUp(self):
        super().setUp()
        local = lambda rel: self.root / rel
        for target, name, value in ((deliver.workspace, "safe_local", local), (learn, "folder", lambda: self.root / "lessons"), (checks, "export", lambda p: []),
                                    (checks, "probe", lambda p: ({"codec_name": "prores"}, {}, {})), (checks, "movie", lambda *a: []), (checks, "sound", lambda *a: [])):  # stand-ins; Whole below uses the real ones
            m = mock.patch.object(target, name, value)
            m.start()
            self.addCleanup(m.stop)
        import director_gate
        real = director_gate.validate
        m = mock.patch.object(director_gate, "validate", lambda d, dates=None: real(d, self.root, dates))
        m.start()
        self.addCleanup(m.stop)
        self.out = self.root / "Private/Projects/off-trends/07_Delivery"

    def release(self):
        p = self.delivery()
        f = self.root / "packet.json"
        f.write_text(json.dumps(p))
        self.original = self.root / self.song["path"]
        return self.root / p["master"]["path"], f

    def test_rv03_a_preview_goes_out_only_as_a_preview(self):
        f = self.root / "shot_v001.mov"
        f.write_text("preview")
        self.assertEqual(deliver.deliver("off-trends", f)[0], "delivered")
        self.assertEqual(json.loads((self.out / "delivered.json").read_text())[0]["kind"], "preview")
        self.assertFalse((self.out / "Masters").exists())
        for name in ("song_MASTER.mov", "final.mov", "shot-release-v2.mov", "songfinal2.mov"):
            g = self.root / name
            g.write_text("preview")
            with self.assertRaises(ValueError):
                deliver.deliver("off-trends", g)
            self.assertFalse((self.out / name).exists())

    def test_rv03_a_master_needs_the_packet_and_the_yes_for_this_file(self):
        master, packet = self.release()
        with self.assertRaisesRegex(ValueError, "no recorded yes"):
            deliver.deliver("off-trends", master, packet)
        learn.add("love the look", ["look"], "s", master, "approved", scope="look")
        with self.assertRaisesRegex(ValueError, "no recorded yes"):  # liking it is not releasing it
            deliver.deliver("off-trends", master, packet)
        learn.add("release it", ["release"], "s", master, "approved", scope="release")
        with self.assertRaisesRegex(ValueError, "--song"):
            deliver.deliver("off-trends", master, packet)
        wrong = self.root / "other-song.wav"
        wrong.write_text("another song")
        with self.assertRaisesRegex(ValueError, "different original"):
            deliver.deliver("off-trends", master, packet, None, wrong)
        self.assertEqual(deliver.deliver("off-trends", master, packet, None, self.original)[0], "delivered")
        self.assertTrue((self.out / "Masters" / master.name).is_file())
        learn.add("no, wait", ["release"], "s", master, "rejected")
        with self.assertRaisesRegex(ValueError, "no recorded yes"):
            deliver.deliver("off-trends", master, packet)

    def test_rv03_a_changed_file_wrong_project_or_early_stage_is_refused(self):
        master, packet = self.release()
        learn.add("release it", ["release"], "s", master, "approved", scope="release")
        other = self.project / "swapped.txt"
        other.write_text("swapped after approval")
        with self.assertRaisesRegex(ValueError, "different file"):
            deliver.deliver("off-trends", other, packet)
        with self.assertRaisesRegex(ValueError, "another project"):
            deliver.deliver("world-shift", master, packet)
        early = self.root / "early.json"
        early.write_text(json.dumps({**self.packet(), "master": {"sha256": deliver.workspace.sha256(master)}}))
        with self.assertRaisesRegex(ValueError, "delivery stage"):
            deliver.deliver("off-trends", master, early)
        master.write_text("changed after approval")
        with self.assertRaises(ValueError):
            deliver.deliver("off-trends", master, packet)

    def test_rv03_nothing_delivered_is_ever_replaced(self):
        f = self.root / "shot_v001.mov"
        f.write_text("one")
        _, dest = deliver.deliver("off-trends", f)
        f.write_text("two")
        with self.assertRaisesRegex(ValueError, "new version number"):
            deliver.deliver("off-trends", f)
        self.assertEqual(dest.read_text(), "one")
        for bad in ("../elsewhere", "/tmp", "A B", ""):
            with self.assertRaises(ValueError):
                deliver.deliver(bad, f)

    def test_rv02_a_score_after_the_recorded_yes_needs_a_new_yes(self):
        master, packet = self.release()
        learn.add("release it", ["release"], "s", master, "approved", scope="release")
        row = next((self.root / "lessons").glob("*.json"))
        d = json.loads(row.read_text())
        row.write_text(json.dumps({**d, "date": "2026-12-21T00:00:00+00:00"}))  # the yes came first, then the reviews
        with self.assertRaisesRegex(ValueError, "newer than IAMAURA's recorded yes"):
            deliver.deliver("off-trends", master, packet, None, self.original)

    def test_rv03_the_delivery_list_is_safe(self):
        f = self.root / "delivered.json"
        f.write_text("[]")
        with self.assertRaises(ValueError):
            deliver.deliver("off-trends", f)
        g = self.root / "shot_v001.mov"
        g.write_text("x")
        self.out.mkdir(parents=True)
        (self.out / "delivered.json").write_text("{broken")
        with self.assertRaises(ValueError):
            deliver.deliver("off-trends", g)
        self.assertFalse((self.out / g.name).exists())

    def test_rv02_an_approval_must_say_what_it_covers(self):
        f = self.root / "a.mov"
        f.write_text("x")
        with self.assertRaises(ValueError):
            learn.add("good stuff", ["look"], "s", f, "approved")


@unittest.skipUnless(shutil.which("ffmpeg"), "FFmpeg is not on this machine")
class Whole(Case):
    """A made-up film and song through the real gate, learning record, export, movie and sound checks."""
    def test_rv03_a_real_master_from_start_to_finish(self):
        import director_gate
        real = director_gate.validate
        for target, name, value in ((deliver.workspace, "safe_local", lambda rel: self.root / rel), (learn, "folder", lambda: self.root / "lessons"),
                                    (director_gate, "validate", lambda d, dates=None: real(d, self.root, dates))):
            m = mock.patch.object(target, name, value)
            m.start()
            self.addCleanup(m.stop)
        ff = lambda *a: subprocess.run(["ffmpeg", "-v", "error", *map(str, a)], check=True, stdin=subprocess.DEVNULL)
        song, film, bad = self.project / "song.wav", self.project / "film_v001.mov", self.project / "film_v002.mov"
        ff("-f", "lavfi", "-i", "aevalsrc='.3*sin(2*PI*(300+90*t)*t)|.3*sin(2*PI*(500+60*t)*t)':s=48000:d=3", song)
        other = self.project / "other.wav"
        ff("-f", "lavfi", "-i", "anoisesrc=d=3:r=48000:a=.3", "-ac", 2, other)
        tags = ("-vf", "setparams=color_primaries=bt709:color_trc=bt709:colorspace=bt709,format=yuv422p10le", "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709")
        for s, f in ((song, film), (other, bad)):
            ff("-f", "lavfi", "-i", "testsrc2=s=1080x1920:r=30:d=3", "-i", s, *tags, "-c:v", "prores_ks", "-profile:v", 3, "-c:a", "pcm_s16le", f)
        sha = deliver.workspace.sha256
        phone = self.project / "phone_v001.mp4"
        ff("-i", film, "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", 18, "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709", "-c:a", "aac", "-b:a", "256k", phone)
        for f, works in ((film, True), (phone, True), (bad, False)):
            p, at = self.delivery(), {"path": f.relative_to(self.root).as_posix(), "sha256": sha(f)}
            p.update(master=at, release_review=self.review(at["sha256"], None),
                     source_audio_check=self.rec({"master_sha256": at["sha256"], "original_sha256": sha(song), "at": 0, "faults": []}),  # the second one lies
                     artist_delivery_approval=self.rec({"verdict": "approved", "scope": "release", "said": "x", "sha256": at["sha256"], "date": "2026-12-23T10:00:00+00:00"}))
            packet = self.root / f"{f.stem}.json"
            packet.write_text(json.dumps(p))
            learn.add("release it", ["release"], "s", f, "approved", scope="release")
            if works:
                like = film if f == phone else None
                if like:
                    for wrong in (None, phone):
                        with self.assertRaises(ValueError):
                            deliver.deliver("off-trends", f, packet, None, song, wrong)
                self.assertEqual(deliver.deliver("off-trends", f, packet, None, song, like)[0], "delivered")
            else:
                with self.assertRaisesRegex(ValueError, "does not match the original"):
                    deliver.deliver("off-trends", f, packet, None, song)


class Gate(unittest.TestCase):
    def test_ci02_an_unreadable_packet_is_blocked(self):
        import tempfile
        with tempfile.TemporaryDirectory() as d:
            for i, text in enumerate(("", "{", "[]", "null", '{"project_id": 5}', '{"project_id":"a","stage":["pitch"]}', '{"project_id":"a","stage":"motion","shots":5,"concepts":{"a":1}}')):
                p = Path(d) / f"{i}.json"
                p.write_text(text)
                r = subprocess.run([sys.executable, str(Path(deliver.__file__).with_name("director_gate.py")), str(p)], capture_output=True, text=True)
                self.assertEqual(r.returncode, 1, text + r.stderr)
                self.assertIn("BLOCKED", r.stdout)


if __name__ == "__main__":
    unittest.main()
