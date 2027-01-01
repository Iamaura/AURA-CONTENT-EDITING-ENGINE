import hashlib
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from director_gate import validate, CRITERIA, HARD_STOPS

class GateTests(unittest.TestCase):
    def setUp(self):
        self.temp = TemporaryDirectory()
        self.root = Path(self.temp.name)
        self.project = self.root / "Private/Projects/off-trends"
        self.project.mkdir(parents=True)
        self.counter = 0
    def tearDown(self):
        self.temp.cleanup()
    def art(self):
        self.counter += 1
        p = self.project / f"evidence-{self.counter}.txt"
        p.write_text("synthetic fixture only")
        return {"path": p.relative_to(self.root).as_posix(), "sha256": hashlib.sha256(p.read_bytes()).hexdigest()}
    def rec(self, data):
        self.counter += 1
        p = self.project / f"record-{self.counter}.json"
        p.write_text(json.dumps(data))
        return {"path": p.relative_to(self.root).as_posix(), "sha256": hashlib.sha256(p.read_bytes()).hexdigest()}
    def review(self, target, shot="sh-010", date="2026-12-22T10:00:00+00:00", **change):
        """An accepted review and its own record, which must agree."""
        r = {"reviewer_id":"reviewer","run_id":"run-review","decision":"accept","scores":{k:4 for k in CRITERIA},"hard_stops_passed":{k:True for k in HARD_STOPS}, **change}
        return {**r, "record": self.rec({**r, "shot_id": shot, "artifact_sha256": target, "date": date, "defects": [{"time": "0:01", "seen": "fixture", "fix": "fixture"}]})}
    def packet(self):
        motion = self.art()
        return {"schema_version":1,"project_id":"off-trends","run_id":"test","stage":"motion",
                "baseline":self.art(),"source_inspection":self.art(),"concept_mode":"parallel",
                "concepts":[{"id":str(i),"author_id":str(i),"thesis":"test", "motion_grammar":"test",
                             "visuals":[self.art(),self.art()]} for i in range(3)],
                "treatment_approval":{"status":"approved","selected_concept":"0","artist_decision_id":"fixture","record":self.rec({"decision":"approved","selected_concept":"0","artist_decision_id":"fixture","said":"fixture words"})},
                "planned_shot_ids":["sh-010"],
                "shots":[{"shot_id":"sh-010","builder_id":"builder","builder_run_id":"run-build","entry_peak_exit":"test","material_camera_plan":"test",
                          **{key:self.art() for key in ("reference_notes","entry_still","peak_still","exit_still","cue_map","comparison")},
                          "motion_proof":motion,"independent_review":self.review(motion["sha256"])}]}
    def delivery(self):
        """A complete made-up release."""
        p, master = self.packet(), self.art()
        self.song = self.rec({"song": "made up"})
        p.update(stage="delivery", master=master, editable_project_manifest=self.art(), artist_delivery_status="approved",
                 source_audio_check=self.rec({"master_sha256": master["sha256"], "original_sha256": self.song["sha256"], "at": 0, "mode": "exact", "faults": []}),
                 release_review=self.review(master["sha256"], None),
                 artist_delivery_approval=self.rec({"verdict":"approved","scope":"release","said":"fixture words","sha256":master["sha256"],"date":"2026-12-23T10:00:00+00:00"}))
        return p
    def test_valid_motion(self):
        self.assertEqual(validate(self.packet(),self.root),[])
    def test_reject_self_review(self):
        p=self.packet();p["shots"][0]["independent_review"]["reviewer_id"]="builder"
        self.assertTrue(any("reviewer" in e for e in validate(p,self.root)))
    def test_reject_low_score(self):
        p=self.packet();p["shots"][0]["independent_review"]["scores"]["performance"]=2
        self.assertTrue(any("rubric" in e for e in validate(p,self.root)))
    def test_reject_missing_proof_hash_and_hard_stop(self):
        p=self.packet();p["shots"][0]["motion_proof"]["sha256"]="0"*64
        p["shots"][0]["independent_review"]["hard_stops_passed"]["actual_review"]=False
        errors=validate(p,self.root)
        self.assertTrue(any("digest" in e for e in errors))
        self.assertTrue(any("hard stop" in e for e in errors))
    def test_reject_absent_approval_and_concepts(self):
        p=self.packet();p["treatment_approval"]={};p["concepts"].pop()
        errors=validate(p,self.root)
        self.assertTrue(any("selection" in e for e in errors))
        self.assertTrue(any("three concept" in e for e in errors))
    def test_delivery_needs_all_planned(self):
        p=self.packet();p["stage"]="delivery";p["planned_shot_ids"].append("sh-020")
        self.assertTrue(any("every planned" in e for e in validate(p,self.root)))
    def test_reject_external_path(self):
        p=self.packet();p["baseline"]["path"]="../elsewhere.txt"
        self.assertTrue(any("repo-relative" in e for e in validate(p,self.root)))

if __name__ == "__main__":
    unittest.main()
