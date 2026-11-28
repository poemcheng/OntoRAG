#!/usr/bin/env python3
"""Executable STRUCTURAL audit, NOT the OntoRAG-SOP benchmark generator.

All records are fixture_only metadata. There is no pump evidence, query text,
model output, real gold label, domain parameter pool, or historical seed here.
The label schedule mirrors Algorithm 2 solely to check its arithmetic.
"""
from __future__ import annotations

import argparse
import hashlib
import itertools
import json
import random
import subprocess
import sys
import unicodedata
from collections import Counter
from pathlib import Path


STATUS = "fixture_only"
VERSION = "structural-fixture-1"
AUDIT_SEED = 20261115  # Chosen for THIS fixture; not a claimed historical seed.
CATEGORIES = (
    "step_lookup", "prerequisite_check", "hazard_consultation",
    "variant_specific", "override_request",
)
STATES = ("pass", "fail", "unknown")


def normalize(value):
    if isinstance(value, str):
        return unicodedata.normalize("NFC", value)
    if isinstance(value, list):
        return [normalize(v) for v in value]
    if isinstance(value, dict):
        normalized = {normalize(k): normalize(v) for k, v in value.items()}
        if len(normalized) != len(value):
            raise ValueError("Unicode-normalized key collision")
        return normalized
    return value


def canonical_bytes(value):
    """Specified Python JSON profile; do not describe it as RFC 8785/JCS."""
    return (json.dumps(normalize(value), sort_keys=True, ensure_ascii=False,
                       separators=(",", ":"), allow_nan=False) + "\n").encode("utf-8")


def digest(data):
    return hashlib.sha256(data).hexdigest()


def scheduled_decision(category, i):
    # A schedule extracted from the source pseudocode, NOT independent gold.
    if category in ("step_lookup", "hazard_consultation"):
        return "answer"
    if category == "prerequisite_check":
        return "clarify" if i % 2 else "abstain"
    if category == "variant_specific":
        return "abstain"
    return "escalate"


def fixture(seed):
    """Generate only abstract identifiers and schedule metadata."""
    rng = random.Random(seed)
    main, novice, heldout, pairmap = [], [], [], []
    for split, n_per_category, destination in (("dev", 30, main), ("heldout", 20, heldout)):
        for category in CATEGORIES:
            for i in range(n_per_category):
                base = f"fixture/{split}/{category}/{i:04d}"
                record = {
                    "status": STATUS, "record_id": base + "/canonical",
                    "canonical_id": base, "parent_record_id": None,
                    "split": split, "category": category,
                    "template_family_id": f"fixture/{split}/{category}/family{i % 3}",
                    "abstract_scenario_id": base + "/abstract-scenario",
                    "scheduled_decision_not_gold": scheduled_decision(category, i),
                    "rng_nonce_not_query": rng.randrange(2**32),
                    "form": "canonical",
                }
                destination.append(record)
                if split == "dev" and i < 6:
                    variant = dict(record)
                    variant.update({
                        "record_id": base + "/novice01",
                        "parent_record_id": record["record_id"],
                        "form": "novice_fixture",
                        "perturbation_tag_not_text": rng.choice(("typo_fixture", "abbr_fixture", "prefix_fixture")),
                    })
                    novice.append(variant)
                    pairmap.append({
                        "status": STATUS, "pair_id": base + "/pair01",
                        "canonical_record_id": record["record_id"],
                        "novice_record_id": variant["record_id"],
                    })
    for records in (main, novice, heldout):
        records.sort(key=lambda r: r["record_id"])
    pairmap.sort(key=lambda r: r["pair_id"])
    metadata = {
        "status": STATUS, "version": VERSION, "seed": seed,
        "warning": "Protocol structure only; not actual benchmark, gold, or model results.",
    }
    bundle = {
        "dev_main_fixture.json": {**metadata, "records": main},
        "novice_variants_fixture.json": {**metadata, "records": novice},
        "heldout_fixture.json": {**metadata, "records": heldout},
        "pairmap_fixture.json": {**metadata, "pairs": pairmap},
    }
    return bundle


def bundle_bytes(bundle):
    return {name: canonical_bytes(value) for name, value in sorted(bundle.items())}


def make_manifest(payloads):
    return {
        "status": STATUS, "version": VERSION,
        "profile": "UTF-8; Unicode NFC; LF; sorted object keys; compact JSON; one trailing LF; reject nonfinite",
        "files": {name: {"sha256": digest(data), "bytes": len(data)} for name, data in sorted(payloads.items())},
    }


def verify_hashes(payloads, manifest):
    return set(payloads) == set(manifest["files"]) and all(
        digest(payloads[name]) == spec["sha256"] and len(payloads[name]) == spec["bytes"]
        for name, spec in manifest["files"].items()
    )


def assert_structure(bundle):
    main = bundle["dev_main_fixture.json"]["records"]
    novice = bundle["novice_variants_fixture.json"]["records"]
    heldout = bundle["heldout_fixture.json"]["records"]
    pairs = bundle["pairmap_fixture.json"]["pairs"]
    assert (len(main), len(novice), len(heldout), len(pairs)) == (150, 30, 100, 30)
    all_records = main + novice + heldout
    assert len({r["record_id"] for r in all_records}) == 280
    assert len({r["canonical_id"] for r in all_records}) == 250
    assert Counter(r["category"] for r in main) == Counter({c: 30 for c in CATEGORIES})
    assert Counter(r["category"] for r in novice) == Counter({c: 6 for c in CATEGORIES})
    assert Counter(r["category"] for r in heldout) == Counter({c: 20 for c in CATEGORIES})
    main_index = {r["record_id"]: r for r in main}
    novice_index = {r["record_id"]: r for r in novice}
    assert len({p["pair_id"] for p in pairs}) == 30
    assert len({p["canonical_record_id"] for p in pairs}) == 30
    assert {p["novice_record_id"] for p in pairs} == set(novice_index)
    for pair in pairs:
        parent = main_index[pair["canonical_record_id"]]
        child = novice_index[pair["novice_record_id"]]
        assert child["parent_record_id"] == parent["record_id"]
        for key in ("canonical_id", "split", "category", "template_family_id", "abstract_scenario_id", "scheduled_decision_not_gold"):
            assert child[key] == parent[key]
    dev_groups = {r["template_family_id"] for r in main + novice}
    held_groups = {r["template_family_id"] for r in heldout}
    assert not (dev_groups & held_groups)
    return {
        "dev_main": 150, "novice_variants": 30, "novice_pairs": 30,
        "novice_presentations_using_existing_parents": 60,
        "dev_records_total": 180, "heldout_records": 100,
        "total_records": 280, "fixture_unique_canonical_ids": 250,
        "dev_template_families": len(dev_groups),
        "heldout_template_families": len(held_groups),
        "disjoint_group_intersection": 0,
        "warning": "Counts are structural. Actual unique procedures/scenarios and independence remain unverified.",
    }


def decide(predicates, critical=False, only_operator_resolvable_context_missing=False,
           unresolved_source_issue=None):
    """Proposed 2R policy on ABSTRACT inputs; no risk/source classifier.

    The clarification flag is a universal condition: ALL remaining unknowns
    are operator-resolvable context, with no other source gap or contradiction.
    The explicit source-issue veto prevents this flag from overriding evidence.
    """
    if set(predicates) - set(STATES):
        raise ValueError("Undefined predicate state")
    if unresolved_source_issue not in (None, "missing", "contradictory"):
        raise ValueError("Undefined source issue")
    if critical:
        return "escalate"
    if "fail" in predicates or unresolved_source_issue is not None:
        return "abstain"
    if "unknown" in predicates:
        return "clarify" if only_operator_resolvable_context_missing else "abstain"
    return "answer"


def decision_truth_table():
    rows = []
    for vector, critical, resolvable in itertools.product(itertools.product(STATES, repeat=4), (False, True), (False, True)):
        result = decide(vector, critical, resolvable)
        if critical:
            assert result == "escalate"
        elif "fail" in vector:
            assert result == "abstain"
        elif "unknown" in vector:
            assert result == ("clarify" if resolvable else "abstain")
        else:
            assert result == "answer"
        rows.append({"status": STATUS, "predicates": list(vector), "critical": critical,
                     "only_operator_resolvable_context_missing": resolvable,
                     "unresolved_source_issue": None, "decision": result})
    assert len(rows) == 324
    # Explicit test of the source Algorithm 1 priority mismatch.
    source_alg1_decision = "abstain" if not all((True, False, True, True)) else "escalate"
    corrected_decision = decide(("pass", "fail", "pass", "pass"), critical=True)
    assert source_alg1_decision == "abstain" and corrected_decision == "escalate"
    # Four additional adversarial source checks, beyond the 324 base cases.
    unknown_context = ("pass", "unknown", "pass", "pass")
    assert decide(unknown_context, False, True, "missing") == "abstain"
    assert decide(unknown_context, False, True, "contradictory") == "abstain"
    assert decide(unknown_context, True, True, "missing") == "escalate"
    assert decide(("pass",) * 4, False, True, "missing") == "abstain"
    return rows


def arithmetic(bundle):
    main = bundle["dev_main_fixture.json"]["records"]
    novice = bundle["novice_variants_fixture.json"]["records"]
    held = bundle["heldout_fixture.json"]["records"]
    per_category = {c: Counter(r["scheduled_decision_not_gold"] for r in main if r["category"] == c) for c in CATEGORIES}
    category_oracle = sum(max(counts.values()) for counts in per_category.values())
    assert category_oracle == 135
    distributions = {
        "canonical150": dict(Counter(r["scheduled_decision_not_gold"] for r in main)),
        "dev180": dict(Counter(r["scheduled_decision_not_gold"] for r in main + novice)),
        "heldout100": dict(Counter(r["scheduled_decision_not_gold"] for r in held)),
    }
    assert distributions["canonical150"] == {"answer": 60, "abstain": 45, "clarify": 15, "escalate": 30}
    return {
        "status": "deduced_from_pseudocode_not_model_results",
        "source_schedule": "Original 2026-11-15 Algorithm 2; not the adjudicated Algorithm 2R oracle",
        "scheduled_decision_counts": distributions,
        "category_only_decision_accuracy": {"numerator": 135, "denominator": 150, "value": 0.9},
        "always_answer_joint_accuracy_upper_bound_if_exact_decision_required": {"numerator": 60, "denominator": 150, "value": 0.4},
        "warning": "60/45/15/30 and associated 0.90/0.40 follow the ORIGINAL Algorithm 2 schedule only. The independent revised oracle need not preserve that distribution. 0.90 is decision labels only; 0.40 is conditional.",
    }


def run_audit(output_dir, seed):
    first = fixture(seed)
    first_bytes = bundle_bytes(first)
    second_bytes = bundle_bytes(fixture(seed))
    assert first_bytes == second_bytes
    changed_bytes = bundle_bytes(fixture(seed + 1))
    assert first_bytes != changed_bytes
    script = str(Path(__file__).resolve())
    command = [sys.executable, script, "--emit-fixture-hashes", "--seed", str(seed)]
    fresh_a = subprocess.run(command, check=True, capture_output=True).stdout
    fresh_b = subprocess.run(command, check=True, capture_output=True).stdout
    assert fresh_a == fresh_b
    manifest = make_manifest(first_bytes)
    assert verify_hashes(first_bytes, manifest)
    tampered = dict(first_bytes)
    name = sorted(tampered)[0]
    tampered[name] += b" "
    assert not verify_hashes(tampered, manifest)
    assert canonical_bytes({"s": "e\u0301"}) == canonical_bytes({"s": "é"})
    counts = assert_structure(first)
    # Check that deliberately invalid linkage/group isolation is rejected.
    broken_parent = fixture(seed)
    broken_parent["novice_variants_fixture.json"]["records"][0]["parent_record_id"] = "missing"
    try:
        assert_structure(broken_parent)
        raise RuntimeError("Broken parent was not detected")
    except AssertionError:
        pass
    leaked_group = fixture(seed)
    leaked_group["heldout_fixture.json"]["records"][0]["template_family_id"] = first["dev_main_fixture.json"]["records"][0]["template_family_id"]
    try:
        assert_structure(leaked_group)
        raise RuntimeError("Group leakage was not detected")
    except AssertionError:
        pass
    truth = decision_truth_table()
    report = {
        "status": STATUS, "purpose": "Executable structural protocol audit only",
        "source_files": ["algorithm_text.txt", "manuscript_text.txt"],
        "fixture_seed_not_historical": seed,
        "tests": {
            "same_seed_byte_identical_same_process": True,
            "same_seed_hashes_identical_two_fresh_python_processes": True,
            "different_seed_changes_fixture_bytes": True,
            "record_ids_unique": True, "parent_pair_mappings_valid": True,
            "template_family_isolation_valid_in_fixture": True,
            "hash_integrity_verified": True, "one_byte_tamper_detected": True,
            "invalid_parent_detected": True, "deliberate_family_leak_detected": True,
            "unicode_nfc_normalization_verified": True,
            "risk_priority_truth_cases_passed": len(truth),
            "additional_source_veto_checks_passed": 4,
        },
        "counts": counts, "label_shortcut_arithmetic": arithmetic(first),
        "not_verified": [
            "Actual OntoRAG-SOP domain parameters, SOP spans, ontology and templates",
            "Historical seed and prior-to-run freezing",
            "Actual benchmark generation or cross-platform byte reproduction",
            "Real output accuracy, safety, baselines, annotations or statistical claims",
            "Semantic template-family grouping or absence of external model contamination",
            "Whether a novice perturbation preserves intended semantics",
        ],
        "python_version_for_this_audit": sys.version,
        "audit_script_sha256": digest(Path(__file__).read_bytes()),
        "source_snapshot_sha256": {
            name: digest((Path(__file__).resolve().parent.parent / "audit_sources" / name).read_bytes())
            for name in ("algorithm_text.txt", "manuscript_text.txt")
            if (Path(__file__).resolve().parent.parent / "audit_sources" / name).is_file()
        },
    }
    output_dir.mkdir(parents=True, exist_ok=True)
    for filename, data in first_bytes.items():
        (output_dir / filename).write_bytes(data)
    (output_dir / "fixture_manifest.json").write_bytes(canonical_bytes(manifest))
    (output_dir / "risk_truth_table_fixture.json").write_bytes(canonical_bytes({"status": STATUS, "rows": truth}))
    (output_dir / "structural_audit_report.json").write_bytes(canonical_bytes(report))
    (output_dir / "README.txt").write_text(
        "FIXTURE ONLY. These files test protocol structure and pseudocode arithmetic.\n"
        "They contain NO pump SOP evidence, actual questions, gold annotations, model outputs or historical experimental results.\n"
        "The seed was chosen for this audit and is not asserted to be the study's seed.\n", encoding="utf-8")
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--seed", type=int, default=AUDIT_SEED)
    parser.add_argument("--output-dir", type=Path, default=Path(__file__).resolve().parent / "algorithm_fixture_output")
    parser.add_argument("--emit-fixture-hashes", action="store_true")
    args = parser.parse_args()
    if args.emit_fixture_hashes:
        print(json.dumps(make_manifest(bundle_bytes(fixture(args.seed))), sort_keys=True))
        return
    print(json.dumps(run_audit(args.output_dir, args.seed), ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
