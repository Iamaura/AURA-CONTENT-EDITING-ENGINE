"""Public-safe Division 06 controls. No private source, reviewer or creative credit."""
import copy
import contextlib
import io
import json
from pathlib import Path
import tempfile
import unittest

import creative_evaluation as d


class Studies(unittest.TestCase):
    def critic_fixture(self):
        return {"tolerance_frames": 2, "cases": [
            {"case_id": "defective", "artifact_sha256": "a"*64, "frames": 100,
             "known": [{"kind": "timing", "frame": 20}, {"kind": "occlusion", "frame": 40}],
             "observed": [{"kind": "timing", "frame": 22}, {"kind": "occlusion", "frame": 60}]},
            {"case_id": "clean", "artifact_sha256": "b"*64, "frames": 100,
             "known": [], "observed": [{"kind": "lighting", "frame": 10}]}]}

    def test_rv04_missed_and_false_controls(self):
        r = d.critic(self.critic_fixture())
        self.assertEqual((r["true_positive"], r["false_positive"], r["false_negative"]), (1, 2, 1))
        self.assertEqual(r["recall"], .5)
        self.assertEqual(r["clean_false_alarm_rate"], 1)
        self.assertEqual(r["approval"], "not_granted")

    def test_rv04_repeated_and_out_of_bounds_rejected(self):
        for invalid in ("repeat", "outside", "no_clean", "float"):
            f = self.critic_fixture()
            if invalid == "repeat":
                f["cases"][0]["observed"] *= 2
            elif invalid == "outside":
                f["cases"][0]["observed"][0]["frame"] = 100
            elif invalid == "no_clean":
                f["cases"].pop()
            else:
                f["tolerance_frames"] = 2.5
            with self.assertRaises(ValueError):
                d.critic(f)

    def test_rv04_one_detection_never_matches_twice(self):
        self.assertEqual(d.match_annotations([("x", 1), ("x", 3)], [("x", 2)], 2), 1)

    def order_fixture(self):
        return {"pairs": [{"pair_id": "one", "reviewer_id": "reviewer",
                           "champion_sha256": "a"*64, "candidate_sha256": "b"*64,
                           "votes": [{"run_id": "r1", "candidate_label": "A", "preference": "A"},
                                     {"run_id": "r2", "candidate_label": "B", "preference": "B"}]}]}

    def test_rv05_counterbalanced_preferences(self):
        f = self.order_fixture()
        self.assertEqual(d.order(f)["consistent"], 1)
        f["pairs"][0]["votes"][1]["preference"] = "A"
        self.assertEqual(d.order(f)["changed"], 1)
        f["pairs"][0]["votes"][1]["preference"] = "tie"
        self.assertEqual(d.order(f)["tie_in_either"], 1)

    def test_cmp03_counterbalance_required(self):
        f = self.order_fixture()
        f["pairs"][0]["votes"][1]["candidate_label"] = "A"
        with self.assertRaises(ValueError):
            d.order(f)

    def test_cmp03_reused_run_fails(self):
        f = self.order_fixture()
        f["pairs"][0]["votes"][1]["run_id"] = "r1"
        with self.assertRaises(ValueError):
            d.order(f)

    def test_me04_ranked_retrieval(self):
        f = {"k": 2, "queries": [{"query_id": "one", "relevant": ["r1", "r2"], "prohibited": ["stale"],
                                "ranked": ["r2", "stale", "r1"]}]}
        r = d.retrieval(f)
        self.assertEqual((r["macro_precision_at_k"], r["macro_recall_at_k"], r["prohibited_hits"]), (.5, .5, 1))

    def test_me05_conflicting_labels_rejected(self):
        f = {"k": 2, "queries": [{"query_id": "one", "relevant": ["r1"], "prohibited": ["r1"], "ranked": ["r1"]}]}
        with self.assertRaises(ValueError):
            d.retrieval(f)

    def test_me04_no_relevant_or_duplicate_ranks_rejected(self):
        for relevant, ranked in (([], ["r1"]), (["r1"], ["r1", "r1"])):
            with self.assertRaises(ValueError):
                d.retrieval({"k": 1, "queries": [{"query_id": "a", "relevant": relevant,
                             "prohibited": [], "ranked": ranked}]})

    def split_fixture(self):
        return {"cases": [{"case_id": str(i), "take_family": str(i), "source_sha256": str(i)*64,
                           "partition": part} for i, part in enumerate(("development", "calibration", "holdout"))]}

    def test_cmp02_family_leakage(self):
        f = self.split_fixture()
        self.assertFalse(d.splits(f)["declared_leakage"])
        f["cases"][2]["take_family"] = "0"
        with self.assertRaisesRegex(ValueError, "take-family leakage"):
            d.splits(f)

    def test_cmp02_exact_source_leakage_and_missing_partition(self):
        f = self.split_fixture()
        f["cases"][2]["source_sha256"] = "0"*64
        with self.assertRaisesRegex(ValueError, "source digest leakage"):
            d.splits(f)
        f["cases"].pop()
        with self.assertRaises(ValueError):
            d.splits(f)

    def control_fixture(self):
        fixed = {"source_sha256": "a"*64, "audio_sha256": "b"*64, "clock": "24/1",
                 "duration_frames": 48, "raster": "1920x1080", "color_pipeline": "declared"}
        plan = {"run_id": "r1", "hypothesis": "compare relief", "target": "typography", "implementation_sha256": "e"*64, "fixed": fixed}
        return {"plan": plan, "frozen_plan_sha256": d.canonical(plan), "champion_controls": copy.deepcopy(fixed),
                "candidate_controls": copy.deepcopy(fixed), "champion_sha256": "c"*64, "candidate_sha256": "d"*64,
                "candidate_implementation_sha256": "e"*64}

    def test_cmp01_changed_hypothesis(self):
        f = self.control_fixture()
        self.assertEqual(d.controls(f)["matched_controls"], 6)
        f["plan"]["hypothesis"] = "post-hoc new hypothesis"
        with self.assertRaisesRegex(ValueError, "changed frozen plan"):
            d.controls(f)

    def test_cmp01_changed_control(self):
        f = self.control_fixture()
        f["candidate_controls"]["clock"] = "30/1"
        with self.assertRaisesRegex(ValueError, "changed control"):
            d.controls(f)

    def test_cmp01_changed_implementation(self):
        f = self.control_fixture()
        f["candidate_implementation_sha256"] = "f"*64
        with self.assertRaisesRegex(ValueError, "changed implementation"):
            d.controls(f)

    def test_public_examples(self):
        path = d.CATALOG.parent / "study-examples.json"
        for mode, payload in json.loads(path.read_text()).items():
            self.assertEqual(d.STUDIES[mode](payload)["qualification"], "unassessed", mode)

    def test_sk04_catalog_has_all_existing_agents_and_programs(self):
        r = d.catalog()
        self.assertEqual((len(r["programs"]), len(r["exams"])), (12, 16))
        self.assertEqual(r["qualification"], "unassessed")

    def test_study_dispatch_read_only(self):
        import evaluate
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp)/"control.json"
            p.write_text(json.dumps(self.control_fixture()))
            before = p.read_bytes()
            with contextlib.redirect_stdout(io.StringIO()) as out:
                self.assertEqual(evaluate.main(["study", "controls", str(p)]), 0)
            self.assertEqual(json.loads(out.getvalue())["approval"], "not_granted")
            self.assertEqual(p.read_bytes(), before)


if __name__ == "__main__":
    unittest.main()
