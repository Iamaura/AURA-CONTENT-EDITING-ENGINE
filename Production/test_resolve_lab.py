"""Public-safe contract tests. No Resolve, footage, private app state or external tools."""
from copy import deepcopy
import json
from pathlib import Path
import shutil
import tempfile
import unittest

import resolve_lab as lab


class Registry(unittest.TestCase):
    def test_registries_resolve_all_references(self):
        result = lab.read_registries()
        self.assertGreaterEqual(len(result["capabilities"]), 51)
        self.assertGreaterEqual(len(result["nodes"]), 49)
        self.assertGreaterEqual(len(result["benchmarks"]), 14)
        report = lab.summary(result)
        self.assertEqual(report["capability_outcomes"], {"not_run": len(result["capabilities"])})
        self.assertEqual(report["node_outcomes"], {"not_run": len(result["nodes"])})
        self.assertIsNone(report["recorded_host"])

    def changed(self, filename, mutate, message):
        with tempfile.TemporaryDirectory() as temp:
            folder = Path(temp) / "resolve"
            shutil.copytree(lab.LAB, folder)
            path = folder / filename
            data = lab.load(path)
            mutate(data)
            path.write_text(json.dumps(data), encoding="utf-8")
            with self.assertRaisesRegex(ValueError, message):
                lab.read_registries(folder)

    def test_duplicate_ids_fail(self):
        self.changed("nodes.json", lambda d: d["nodes"].append(d["nodes"][0]), "duplicate ID")

    def test_unknown_capability_fails(self):
        self.changed("nodes.json", lambda d: d["nodes"][0].update(capability_id="not-real"), "missing capability")

    def test_unknown_source_fails(self):
        self.changed("capabilities.json", lambda d: d["capabilities"][0].update(source_ids=["unknown"]), "unknown reference")

    def test_dependency_cycle_fails(self):
        self.changed("benchmarks.json", lambda d: d["benchmarks"][0].update(depends_on=["RES-001"]), "cycle")

    def test_false_public_host_pass_fails(self):
        self.changed("capabilities.json", lambda d: d["capabilities"][0].update(host_status="pass"), "baseline cannot claim")

    def test_unknown_existing_verification_case_fails(self):
        self.changed("benchmarks.json", lambda d: d["benchmarks"][0].update(verification_cases=["ABSENT-99"]), "unknown reference")

    def test_duplicate_json_keys_fail(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "duplicate.json"
            path.write_text('{"id": "a", "id": "b"}', encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "duplicate JSON key"):
                lab.load(path)


class Evidence(unittest.TestCase):
    def setUp(self):
        self.registry = lab.read_registries()
        self.record = {
            "schema_version": 1, "record_type": "actual_host", "run_id": "synthetic-fixture",
            "observed_at": "2027-01-01T12:00:00-05:00", "implementation_commit": "a" * 40,
            "host": {"edition": "Free", "version": "synthetic", "build": "test", "distribution": "synthetic",
                     "os": "synthetic", "gpu": "synthetic", "memory_gb": 16},
            "results": []
        }

    def row(self, key="fusion.merge", kind="capability", **updates):
        target = self.registry["capabilities"][key] if kind == "capability" else self.registry["capabilities"][self.registry["nodes"][key]["capability_id"]]
        row = dict(id=key, target_type=kind, outcome="pass", method="native",
                   observed="synthetic test record", log_ref="private/fixture.txt", benchmark_id=target["benchmark"])
        row.update(updates)
        return row

    def invalid(self, changes, message):
        with self.assertRaisesRegex(ValueError, message):
            lab.validate_evidence(changes, self.registry)

    def test_empty_record_never_passes(self):
        result = lab.summary(self.registry, self.record)
        self.assertEqual(result["capability_outcomes"], {"not_run": len(self.registry["capabilities"])})
        self.assertNotIn("private/fixture.txt", json.dumps(result))

    def test_actual_host_template_requires_filled_identity(self):
        self.invalid(lab.load(lab.LAB / "host-evidence.template.json"), "missing run_id")

    def test_valid_pass_does_not_promote_other_nodes_or_capabilities(self):
        self.record["results"] = [self.row()]
        result = lab.summary(self.registry, self.record)
        self.assertEqual(result["capability_outcomes"]["pass"], 1)
        self.assertEqual(result["capability_outcomes"]["not_run"], len(self.registry["capabilities"]) - 1)
        self.assertEqual(result["node_outcomes"]["not_run"], len(self.registry["nodes"]))
        self.assertNotIn("private/fixture.txt", json.dumps(result))

    def test_studio_only_free_pass_refused(self):
        self.record["results"] = [self.row("fusion.camera-tracker")]
        self.invalid(self.record, "Studio-only")
        self.record["results"][0]["method"] = "external"
        self.invalid(self.record, "Studio-only")
        self.record["results"][0]["outcome"] = "blocked"
        self.assertEqual(lab.summary(self.registry, self.record)["capability_outcomes"]["blocked"], 1)

    def test_studio_only_node_free_pass_refused(self):
        self.record["results"] = [self.row("camera-tracker", "node", internal_id="fake")]
        self.invalid(self.record, "Studio-only")

    def test_route_mismatch_refused(self):
        self.record["results"] = [self.row("external.blender", method="native")]
        self.invalid(self.record, "pass method")
        self.record["results"] = [self.row(method="external")]
        self.invalid(self.record, "pass method")

    def test_missing_evidence_and_wrong_case_refused(self):
        self.record["results"] = [self.row(log_ref="")]
        self.invalid(self.record, "missing log_ref")
        self.record["results"] = [self.row(benchmark_id="RES-001")]
        self.invalid(self.record, "incorrect benchmark")

    def test_missing_internal_id_and_wrong_id_refused(self):
        self.record["results"] = [self.row("transform", "node")]
        self.invalid(self.record, "missing internal_id")
        self.record["results"][0]["internal_id"] = "Fake"
        self.invalid(self.record, "internal ID mismatch")
        self.record["results"][0]["internal_id"] = "Transform"
        self.assertEqual(lab.summary(self.registry, self.record)["node_outcomes"]["pass"], 1)

    def test_duplicate_results_refused(self):
        self.record["results"] = [self.row(), self.row()]
        self.invalid(self.record, "duplicate target")

    def test_invalid_host_commit_timestamp(self):
        bad = deepcopy(self.record)
        bad["implementation_commit"] = "abc"
        self.invalid(bad, "full commit")
        bad = deepcopy(self.record)
        bad["observed_at"] = "2027-01-01T12:00:00"
        self.invalid(bad, "timestamp offset")
        bad = deepcopy(self.record)
        bad["host"]["memory_gb"] = True
        self.invalid(bad, "memory_gb")
