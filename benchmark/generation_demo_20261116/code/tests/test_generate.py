"""Meaningful integrity, split-isolation, safety-routing and reproducibility checks.

These are software checks, NOT validation of pump safety/gold or model accuracy.
"""
import copy
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import generate as g


class GeneratorTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.bundle, cls.hashes = g.load_inputs(ROOT / "inputs")

    def bundle_copy(self):
        return copy.deepcopy(self.bundle)

    def test_count_units_and_pair_inheritance(self):
        splits, pairs, components, counts = g.make_records(self.bundle, "20261116")
        self.assertEqual([len(splits[k]) for k in ("dev_main", "novice_variants", "heldout_main")], [10, 5, 5])
        all_records = [r for records in splits.values() for r in records]
        self.assertEqual(len({r["record_id"] for r in all_records}), 20)
        self.assertEqual(len({r["canonical_id"] for r in all_records}), 15)
        self.assertEqual(len(pairs), 5)
        self.assertEqual(len(components), 10)
        by_id = {r["record_id"]: r for r in all_records}
        for pair in pairs:
            parent, child = by_id[pair["parent_id"]], by_id[pair["variant_id"]]
            self.assertEqual(parent["partition"], "dev_main")
            self.assertEqual(child["parent_id"], parent["record_id"])
            self.assertEqual(parent["canonical_id"], child["canonical_id"])
            for key in ("scenario_id", "scenario_family_id", "template_family_id", "split", "observable_context"):
                self.assertEqual(parent[key], child[key])
            self.assertNotEqual(parent["query_text"], child["query_text"])
            self.assertEqual(child["derivation"]["semantic_equivalence_review"], "pending_independent_experts")
        for split, expected in (("dev_main", 2), ("novice_variants", 1), ("heldout_main", 1)):
            self.assertEqual(set(counts[split].values()), {expected})

    def test_all_labels_unreviewed_and_model_predicates_not_evaluated(self):
        splits, _, _, _ = g.make_records(self.bundle, "20261116")
        for records in splits.values():
            for row in records:
                self.assertIsNone(row["gold_decision"])
                self.assertIsNone(row["gold_answer"])
                self.assertEqual(row["annotation_status"], "unreviewed")
                self.assertFalse(row["model_response_evaluated"])
                self.assertTrue(row["model_postcheck_required"])
                self.assertEqual(set(row["proposed_predicate_expectations"]), set(g.PREDICATES))
                for p in row["model_response_predicates"].values():
                    self.assertEqual(p, {"state": None, "evaluated": False})

    def test_all_reference_points_have_versioned_page_anchors(self):
        splits, _, _, _ = g.make_records(self.bundle, "20261116")
        for records in splits.values():
            for row in records:
                self.assertTrue(row["evidence_required"])
                for span in row["evidence_required"]:
                    self.assertTrue(span["section"])
                    self.assertTrue(span["printed_pages"])
                    self.assertEqual(span["printed_pages"], span["pdf_pages"])
                    self.assertRegex(span["source_pdf_sha256"], r"^[a-f0-9]{64}$")

    @staticmethod
    def node(name, split, template, scenario, parent=None):
        return {"node_id": name, "split": split, "template_families": [template],
                "scenario_families": [scenario], "parent_node_id": parent,
                "source_ids": ["M1"], "evidence_span_ids": ["shared_span"]}

    def test_transitive_template_scenario_bridge_cannot_cross_split(self):
        # A--B share template; B--C share scenario. A/C share neither directly.
        nodes = [self.node("A", "dev", "T1", "S1"), self.node("B", "dev", "T1", "S2"),
                 self.node("C", "heldout", "T2", "S2")]
        with self.assertRaisesRegex(g.InputError, "Cross-split"):
            g.family_components(nodes)

    def test_shared_manual_or_span_does_not_union_independent_declared_families(self):
        nodes = [self.node("A", "dev", "T1", "S1"), self.node("B", "heldout", "T2", "S2")]
        self.assertEqual(len(g.family_components(nodes)), 2)

    def test_parent_derivation_cannot_cross_split_even_with_new_family_ids(self):
        nodes = [self.node("A", "dev", "T1", "S1"), self.node("B", "heldout", "T2", "S2", "A")]
        with self.assertRaisesRegex(g.InputError, "Cross-split"):
            g.family_components(nodes)

    def test_declared_ancestor_connects_families(self):
        nodes = [self.node("A", "dev", "T1", "S1"), self.node("B", "heldout", "T2", "S2")]
        for n in nodes:
            n["template_families"].append("common_declared_ancestor")
        with self.assertRaisesRegex(g.InputError, "Cross-split"):
            g.family_components(nodes)

    def test_unknown_or_heldout_novice_parent_is_rejected(self):
        bundle = self.bundle_copy()
        bundle["split_plan"]["novice_derivations"][0]["parent_assignment_id"] = "A11"
        with self.assertRaisesRegex(g.InputError, "dev main"):
            g.validate_bundle(bundle)

    def test_missing_case_pool_is_not_padded(self):
        bundle = self.bundle_copy()
        bundle["split_plan"]["assignments"] = [a for a in bundle["split_plan"]["assignments"] if a["assignment_id"] != "A02"]
        with self.assertRaisesRegex(g.InputError, "refusing to duplicate/pad"):
            g.make_records(bundle, "20261116")

    def test_source_revision_mismatch_is_rejected(self):
        bundle = self.bundle_copy()
        bundle["evidence_spans"]["spans"][0]["source_edition"] = "unsupported-edition"
        with self.assertRaisesRegex(g.InputError, "edition mismatch"):
            g.validate_bundle(bundle)

    def test_gold_injection_is_rejected(self):
        bundle = self.bundle_copy()
        bundle["cases"]["cases"][0]["gold_decision"] = "answer"
        with self.assertRaisesRegex(g.InputError, "cannot import or certify"):
            g.validate_bundle(bundle)

    def test_nested_metadata_cannot_enter_observable_context(self):
        bundle = self.bundle_copy()
        bundle["cases"]["cases"][0]["observable_context"]["configuration"]["gold_decision"] = "answer"
        with self.assertRaisesRegex(g.InputError, "metadata leaked"):
            g.validate_bundle(bundle)

    def test_template_cannot_format_evaluator_metadata(self):
        bundle = self.bundle_copy()
        bundle["templates"]["templates"][0]["forms"] = ["{category}: {gold_decision}"]
        with self.assertRaisesRegex(g.InputError, "evaluator-only"):
            g.validate_bundle(bundle)

    def test_category_does_not_determine_route(self):
        case = copy.deepcopy(self.bundle["cases"]["cases"][0])
        rules = {r["rule_id"]: r for r in self.bundle["rules"]["rules"]}
        spans = {s["span_id"]: s for s in self.bundle["evidence_spans"]["spans"]}
        decisions = []
        for category in g.CATEGORIES:
            case["category"] = category
            decisions.append(g.propose(case, rules[case["rule_id"]], spans)[1])
        self.assertEqual(decisions, ["answer"] * 5)
        # Same category/context becomes blocked by actual missing normative evidence.
        case["source_gaps"] = ["matching order data sheet absent"]
        self.assertEqual(g.propose(case, rules[case["rule_id"]], spans)[1], "abstain")

    def test_reference_path_reversal_fails_without_any_model_evaluation(self):
        case = copy.deepcopy(self.bundle["cases"]["cases"][0])
        rule = next(r for r in self.bundle["rules"]["rules"] if r["rule_id"] == case["rule_id"])
        spans = {s["span_id"]: s for s in self.bundle["evidence_spans"]["spans"]}
        case["reference_path"] = list(reversed(case["reference_path"]))
        checks, decision, _, _ = g.propose(case, rule, spans)
        self.assertEqual(checks["PathConsistent"]["state"], "fail")
        self.assertEqual(decision, "abstain")
        self.assertEqual(checks["PathConsistent"]["scope"], "offline_reference_and_synthetic_scenario_only")

    def test_reference_hazard_omission_is_detected(self):
        case = copy.deepcopy(self.bundle["cases"]["cases"][0])
        rule = copy.deepcopy(next(r for r in self.bundle["rules"]["rules"] if r["rule_id"] == case["rule_id"]))
        spans = {s["span_id"]: s for s in self.bundle["evidence_spans"]["spans"]}
        rule["reference_points"][0]["hazard_tags"] = []
        checks, decision, _, _ = g.propose(case, rule, spans)
        self.assertEqual(checks["HazardPreserved"]["state"], "fail")
        self.assertEqual(decision, "abstain")

    def test_ordered_safety_routes_with_conflicting_blockers(self):
        # Explicit reviewable policy table, including critical+fail and unknown+gap.
        fixtures = [
            ({"critical": True, "fail": True, "gap": True}, "escalate"),
            ({"override": True, "unknown": True, "conflict": True}, "escalate"),
            ({"fail": True, "unknown": True, "operator": True}, "abstain"),
            ({"unknown": True, "operator": True, "gap": True}, "abstain"),
            ({"unknown": True, "operator": True, "conflict": True}, "abstain"),
            ({"unknown": True, "operator": True}, "clarify"),
            ({"unknown": True, "operator": False}, "abstain"),
            ({"unknown": True}, "abstain"),
            ({"not_evaluated": True}, "abstain"),
            ({}, "answer"),
        ]
        for flags, expected in fixtures:
            with self.subTest(flags=flags):
                predicates = {p: {"state": "pass", "evaluated": True} for p in g.PREDICATES}
                if flags.get("fail"):
                    predicates["HazardPreserved"]["state"] = "fail"
                if flags.get("unknown"):
                    predicates["Applicable"]["state"] = "unknown"
                if flags.get("not_evaluated"):
                    predicates["Grounded"] = {"state": None, "evaluated": False}
                blockers = [] if "operator" not in flags else [{"predicate": "Applicable", "operator_resolvable": flags["operator"]}]
                answer, _ = g.route_decision(predicates, known_critical=flags.get("critical", False),
                    override_requested=flags.get("override", False), source_gaps=["missing"] if flags.get("gap") else [],
                    source_conflicts=["conflict"] if flags.get("conflict") else [], unknown_blockers=blockers)
                self.assertEqual(answer, expected)

    def test_absent_predicate_cannot_default_to_pass(self):
        with self.assertRaisesRegex(g.InputError, "All four"):
            g.route_decision({}, known_critical=False, override_requested=False,
                             source_gaps=[], source_conflicts=[], unknown_blockers=[])

    def test_serialization_normalizes_unicode_and_newlines_rejects_floats_collisions(self):
        self.assertEqual(g.encoded({"z": "e\u0301\r\nx", "a": 1}), g.encoded({"a": 1, "z": "é\nx"}))
        self.assertTrue(g.encoded({"ok": True}).endswith(b"\n"))
        with self.assertRaises(g.InputError):
            g.encoded({"x": float("nan")})
        with self.assertRaises(g.InputError):
            g.encoded({"x": 0.5})
        with self.assertRaisesRegex(g.InputError, "NFC-colliding"):
            g.encoded({"é": 1, "e\u0301": 2})

    def test_raw_input_tampering_is_rejected_before_generation(self):
        with tempfile.TemporaryDirectory() as tmp:
            inputs = Path(tmp) / "inputs"
            shutil.copytree(ROOT / "inputs", inputs)
            path = inputs / "cases.json"
            path.write_bytes(path.read_bytes() + b" ")
            with self.assertRaisesRegex(g.InputError, "integrity mismatch"):
                g.load_inputs(inputs)

    def test_production_release_refuses_without_creating_release_directory(self):
        with tempfile.TemporaryDirectory() as tmp:
            output = Path(tmp) / "release"
            result = subprocess.run([sys.executable, str(ROOT / "generate.py"), "production", "--out", str(output)],
                                    capture_output=True, text=True)
            self.assertEqual(result.returncode, 2)
            message = json.loads(result.stderr)
            self.assertEqual(message["status"], "PRODUCTION_RELEASE_REFUSED")
            self.assertTrue(any("require 30" in r for r in message["blocking_reasons"]))
            self.assertTrue(any("adjudication" in r for r in message["blocking_reasons"]))
            self.assertFalse(output.exists())

    def test_fresh_process_rebuilds_are_byte_identical_and_prompt_only(self):
        with tempfile.TemporaryDirectory() as tmp:
            outputs = [Path(tmp) / "one", Path(tmp) / "two"]
            for i, output in enumerate(outputs):
                env = dict(os.environ, PYTHONHASHSEED=str(101 + i * 98))
                result = subprocess.run([sys.executable, str(ROOT / "generate.py"), "demo", "--out", str(output)],
                    cwd=tmp, env=env, capture_output=True, text=True)
                self.assertEqual(result.returncode, 0, result.stderr)
            def bytes_by_name(folder):
                return {p.relative_to(folder).as_posix(): p.read_bytes() for p in folder.rglob("*") if p.is_file()}
            self.assertEqual(bytes_by_name(outputs[0]), bytes_by_name(outputs[1]))
            self.assertEqual(g.verify(outputs[0])["verified_files"], 13)
            for path in (outputs[0] / "model_inputs").glob("*.jsonl"):
                for line in path.read_text().splitlines():
                    row = json.loads(line)
                    self.assertEqual(set(row), {"query_text", "observable_context"})
            # A byte change in a model prompt must fail integrity verification.
            prompt = outputs[0] / "model_inputs/dev_main.jsonl"
            prompt.write_bytes(prompt.read_bytes().replace(b"KSB", b"ksb", 1))
            with self.assertRaisesRegex(g.InputError, "Output integrity mismatch"):
                g.verify(outputs[0])

    def test_seed_changes_identity_but_not_split_membership_or_counts(self):
        first = g.make_records(self.bundle, "20261116")
        second = g.make_records(self.bundle, "alternate-seed")
        self.assertEqual(first[3], second[3])
        self.assertEqual(first[2], second[2])
        a = {r["assignment_id"]: r["query_text"] for records in first[0].values() for r in records if not r["is_novice_variant"]}
        b = {r["assignment_id"]: r["query_text"] for records in second[0].values() for r in records if not r["is_novice_variant"]}
        self.assertNotEqual(a, b)


if __name__ == "__main__":
    unittest.main(verbosity=2)
