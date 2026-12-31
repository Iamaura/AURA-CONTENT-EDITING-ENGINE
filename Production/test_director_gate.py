import hashlib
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
    def packet(self):
        return {"schema_version":1,"project_id":"off-trends","run_id":"test","stage":"motion",
                "baseline":self.art(),"source_inspection":self.art(),"concept_mode":"parallel",
                "concepts":[{"id":str(i),"author_id":str(i),"thesis":"test", "motion_grammar":"test",
                             "visuals":[self.art(),self.art()]} for i in range(3)],
                "treatment_approval":{"status":"approved","selected_concept":"0","artist_decision_id":"fixture","record":self.art()},
                "planned_shot_ids":["sh-010"],
                "shots":[{"shot_id":"sh-010","builder_id":"builder","entry_peak_exit":"test","material_camera_plan":"test",
                          **{key:self.art() for key in ("reference_notes","entry_still","peak_still","exit_still","motion_proof","cue_map","comparison")},
                          "independent_review":{"reviewer_id":"reviewer","decision":"accept","record":self.art(),
                                                "scores":{k:4 for k in CRITERIA},"hard_stops_passed":{k:True for k in HARD_STOPS}}}]}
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
