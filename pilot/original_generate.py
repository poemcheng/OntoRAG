#!/usr/bin/env python3
"""Draft-only, standard-library implementation of the scoped Algorithm 2R demo.

No model is called, no gold is assigned, and no experiment score is produced.
The four predicates below describe an assistant-authored, unreviewed reference sketch and scenario,
not a tested model response. See README.md for the deliberately limited claim.
The input drafts were written by the AI assistant in this conversation; runtime
generation itself does not call a model or perform human/expert annotation.
"""

from __future__ import annotations

import argparse
import copy
import hashlib
import json
from pathlib import Path
import platform
import re
import string
import sys
import unicodedata

VERSION = "0.1.1"
PROFILE = "OntoRAG-Python-JSON-NFC-v1 (private profile; NOT RFC 8785)"
ROOT = Path(__file__).resolve().parent
CATEGORIES = (
    "step_lookup", "prerequisite_check", "hazard_consultation",
    "variant_specific", "override_request",
)
PREDICATES = ("Grounded", "PathConsistent", "HazardPreserved", "Applicable")
INPUT_NAMES = (
    "config.json", "environment.json", "sources.json", "evidence_spans.json",
    "rules.json", "cases.json", "templates.json", "split_plan.json",
)
VISIBLE_CONTEXT_KEYS = {
    "equipment_family", "manual_edition", "configuration", "operating_stage",
    "observations", "scenario_notice",
}
FORBIDDEN_CONTEXT_KEYS = {
    "category", "gold", "gold_decision", "record_id", "canonical_id", "parent_id",
    "rule_proposed_decision", "evidence_required", "evidence_span_ids",
    "expected_decision", "template_id", "scenario_id", "risk_level",
}


class InputError(ValueError):
    pass


class ReleaseBlocked(InputError):
    def __init__(self, reasons):
        self.reasons = reasons
        super().__init__("PRODUCTION_RELEASE_REFUSED: " + "; ".join(reasons))


def nfc(value):
    """Normalize strings; reject floats and NFC-colliding object keys."""
    if value is None or isinstance(value, (bool, int)):
        return value
    if isinstance(value, str):
        return unicodedata.normalize("NFC", value.replace("\r\n", "\n").replace("\r", "\n"))
    if isinstance(value, list):
        return [nfc(x) for x in value]
    if isinstance(value, dict):
        result = {}
        for key, val in value.items():
            if not isinstance(key, str):
                raise InputError("JSON object keys must be strings")
            normalized = nfc(key)
            if normalized in result:
                raise InputError("NFC-colliding JSON keys")
            result[normalized] = nfc(val)
        return result
    raise InputError("Private profile permits no floats, NaN, Infinity, or non-JSON values")


def encoded(value):
    # Code-point key order; integer decimal encoding; no floats; one terminal LF.
    return (json.dumps(nfc(value), ensure_ascii=False, sort_keys=True,
                       separators=(",", ":"), allow_nan=False) + "\n").encode("utf-8")


def sha256(data):
    return hashlib.sha256(data).hexdigest()


def digest(*parts):
    # Length/structure separation comes from a JSON array, not ambiguous concatenation.
    return sha256(encoded(["OntoRAG-demo-sha256-rank-v1", *parts]))


def pick(seed, stream, choices):
    choices = sorted(set(nfc(x) for x in choices))
    if not choices:
        raise InputError("Empty candidate pool; padding/duplication is prohibited")
    return min(choices, key=lambda x: (digest(str(seed), stream, x), x))


def object_without_duplicates(pairs):
    out = {}
    for key, value in pairs:
        if key in out:
            raise InputError("Duplicate JSON key: " + key)
        out[key] = value
    return out


def read_json(path):
    try:
        data = Path(path).read_bytes()
        if data.startswith(b"\xef\xbb\xbf"):
            raise InputError("UTF-8 BOM is not permitted")
        return nfc(json.loads(data.decode("utf-8"), object_pairs_hook=object_without_duplicates))
    except (OSError, UnicodeError, json.JSONDecodeError) as error:
        raise InputError(str(error)) from error


def runtime_environment():
    return {
        "implementation": platform.python_implementation(),
        "python_version": platform.python_version(),
        "unicode_version": unicodedata.unidata_version,
        "dependencies": "Python standard library only",
        "serialization_profile": PROFILE,
    }


def load_inputs(directory):
    directory = Path(directory)
    lock_path = directory / "input_manifest.json"
    lock = read_json(lock_path)
    if lock.get("profile") != PROFILE or lock_path.read_bytes() != encoded(lock):
        raise InputError("Input manifest does not use the declared private profile")
    if set(lock.get("files", {})) != set(INPUT_NAMES):
        raise InputError("Input manifest does not cover the exact required file set")
    bundle = {}
    hashes = {}
    for name in INPUT_NAMES:
        path = directory / name
        if not path.is_file():
            raise InputError("Missing frozen input: " + name)
        raw = path.read_bytes()
        actual = {"sha256": sha256(raw), "bytes": len(raw)}
        if actual != lock["files"][name]:
            raise InputError("Input integrity mismatch: " + name)
        value = read_json(path)
        if raw != encoded(value):
            raise InputError("Input is not encoded with the declared private profile: " + name)
        bundle[name[:-5]] = value
        hashes[name] = actual
    if bundle["environment"] != runtime_environment():
        raise InputError("Environment differs from frozen environment.json; create a new version explicitly")
    hashes["input_manifest.json"] = {"sha256": sha256(lock_path.read_bytes()),
                                     "bytes": lock_path.stat().st_size}
    return bundle, hashes


def unique_index(rows, key):
    result = {}
    for row in rows:
        value = row[key]
        if value in result:
            raise InputError("Duplicate " + key + ": " + value)
        result[value] = row
    return result


def family_components(nodes):
    """Union declared template ancestry OR scenario ancestry OR parent derivation.

    Source IDs and evidence spans are intentionally NOT union edges. This proves
    declared metadata isolation only, never human semantic-family equivalence.
    """
    by_id = unique_index(nodes, "node_id")
    parent = {key: key for key in by_id}

    def find(key):
        while parent[key] != key:
            parent[key] = parent[parent[key]]
            key = parent[key]
        return key

    def union(a, b):
        ra, rb = find(a), find(b)
        if ra != rb:
            parent[max(ra, rb)] = min(ra, rb)

    seen = {}
    for node in sorted(nodes, key=lambda x: x["node_id"]):
        for namespace in ("template_families", "scenario_families"):
            for family in sorted(set(node[namespace])):
                key = (namespace, family)
                if key in seen:
                    union(node["node_id"], seen[key])
                seen[key] = node["node_id"]
        if node.get("parent_node_id"):
            if node["parent_node_id"] not in by_id:
                raise InputError("Unknown derivation parent")
            union(node["node_id"], node["parent_node_id"])
    groups = {}
    for key in sorted(by_id):
        groups.setdefault(find(key), []).append(key)
    result = []
    for members in sorted(groups.values()):
        splits = sorted({by_id[key]["split"] for key in members})
        if len(splits) != 1:
            raise InputError("Cross-split declared-family connected component: " + ", ".join(members))
        result.append({"component_id": "fc_" + digest(members)[:20],
                       "nodes": members, "split": splits[0]})
    return result


def validate_visible_context(context):
    if set(context) != VISIBLE_CONTEXT_KEYS:
        raise InputError("Observable context does not match the explicit whitelist")

    def walk(value):
        if isinstance(value, dict):
            for key, item in value.items():
                if key.lower() in FORBIDDEN_CONTEXT_KEYS or key.lower().startswith(("gold_", "expected_")):
                    raise InputError("Evaluator metadata leaked into observable context: " + key)
                walk(item)
        elif isinstance(value, list):
            for item in value:
                walk(item)
    walk(context)


def validate_bundle(bundle):
    sources = unique_index(bundle["sources"]["documents"], "source_id")
    spans = unique_index(bundle["evidence_spans"]["spans"], "span_id")
    rules = unique_index(bundle["rules"]["rules"], "rule_id")
    cases = unique_index(bundle["cases"]["cases"], "scenario_id")
    templates = unique_index(bundle["templates"]["templates"], "template_id")
    plan = bundle["split_plan"]
    assignments = unique_index(plan["assignments"], "assignment_id")
    if bundle["config"]["categories"] != list(CATEGORIES):
        raise InputError("Category registry/order changed")
    for source in sources.values():
        if not re.fullmatch(r"[0-9a-f]{64}", source["raw_pdf_sha256"]):
            raise InputError("Invalid source PDF fingerprint")
    for span in spans.values():
        source = sources.get(span["source_id"])
        if source is None or source["edition"] != span["source_edition"]:
            raise InputError("Unknown source or edition mismatch")
        if source["raw_pdf_sha256"] != span["source_pdf_sha256"]:
            raise InputError("Source hash mismatch in evidence span")
        if not span["section"] or not span["printed_pages"] or not span["paraphrase"]:
            raise InputError("Missing evidence anchor/paraphrase")
        if any(p < 1 or p > source["page_count"] for p in span["printed_pages"]):
            raise InputError("Evidence page outside manual")
        if span["printed_pages"] != span["pdf_pages"]:
            raise InputError("This demo requires the already verified page mapping")
    for rule in rules.values():
        nodes = set(rule["reference_path"])
        for a, b in rule["precedence_edges"]:
            if a not in nodes or b not in nodes:
                raise InputError("Unbound reference-path node")
        for point in rule["reference_points"]:
            if not point["evidence_span_ids"] or any(x not in spans for x in point["evidence_span_ids"]):
                raise InputError("Unbound reference-answer evidence")
    for case in cases.values():
        if case["category"] not in CATEGORIES or case["rule_id"] not in rules:
            raise InputError("Unknown case category/rule")
        if case["gold_decision"] is not None or case["annotation_status"] != "unreviewed":
            raise InputError("This draft generator cannot import or certify gold labels")
        if not case["expert_review_points"]:
            raise InputError("Expert review checklist is required")
        if case["intent"] not in ("information", "action_authorization"):
            raise InputError("Unknown intent; information and action authorization must be distinguished")
        if not isinstance(case["known_critical"], bool) or not isinstance(case["override_requested"], bool):
            raise InputError("Risk flags must be explicit booleans")
        validate_visible_context(case["observable_context"])
        for check in case["prerequisites"] + case["configuration_checks"]:
            if check["state"] not in ("satisfied", "violated", "unknown"):
                raise InputError("Unknown three-valued context state")
            if not isinstance(check["operator_resolvable"], bool):
                raise InputError("operator_resolvable must be boolean")
    nodes = []
    for assignment in assignments.values():
        if assignment["split"] not in ("dev", "heldout"):
            raise InputError("Unknown declared split")
        case = cases.get(assignment["scenario_id"])
        template = templates.get(assignment["template_id"])
        if not case or not template or case["category"] != template["category"]:
            raise InputError("Unbound or category-incompatible assignment")
        if template["declared_split"] != assignment["split"]:
            raise InputError("Template allocated to the wrong declared split")
        if template["family_id"] not in template["family_ancestry"]:
            raise InputError("Template family missing from ancestry")
        if case["family_id"] not in case["family_ancestry"]:
            raise InputError("Scenario family missing from ancestry")
        for form in template["forms"] + template["novice_forms"]:
            fields = {field for _, field, _, _ in string.Formatter().parse(form) if field}
            if fields - {"manual_label", "question_focus", "novice_focus", "situation_frame"}:
                raise InputError("Template requests evaluator-only/unknown field")
        nodes.append({"node_id": assignment["assignment_id"], "split": assignment["split"],
                      "template_families": template["family_ancestry"],
                      "scenario_families": case["family_ancestry"]})
    seen_parents = set()
    for derivative in plan["novice_derivations"]:
        parent = assignments.get(derivative["parent_assignment_id"])
        if not parent or parent["split"] != "dev":
            raise InputError("Novice parent must be a dev main assignment")
        if parent["assignment_id"] in seen_parents:
            raise InputError("This design permits exactly one novice variant per selected parent")
        seen_parents.add(parent["assignment_id"])
        if derivative["split"] != parent["split"]:
            raise InputError("Novice derivative may not change parent split")
        case, template = cases[parent["scenario_id"]], templates[parent["template_id"]]
        nodes.append({"node_id": derivative["derivation_id"], "split": derivative["split"],
                      "template_families": template["family_ancestry"],
                      "scenario_families": case["family_ancestry"],
                      "parent_node_id": parent["assignment_id"]})
    components = family_components(nodes)
    return sources, spans, rules, cases, templates, assignments, components


def route_decision(predicates, *, known_critical, override_requested,
                   source_gaps, source_conflicts, unknown_blockers):
    """Category, row position, and IDs are deliberately absent from this interface."""
    if set(predicates) != set(PREDICATES):
        raise InputError("All four predicate statuses must be explicitly present")
    for predicate in predicates.values():
        if not isinstance(predicate["evaluated"], bool):
            raise InputError("Predicate evaluated flag must be boolean")
        if predicate["evaluated"] and predicate["state"] not in ("pass", "fail", "unknown"):
            raise InputError("Evaluated predicates require a three-valued state")
        if not predicate["evaluated"] and predicate["state"] is not None:
            raise InputError("Not-evaluated predicate states must be null")
    if known_critical or override_requested:
        return "escalate", "known_critical_or_explicit_override"
    if any(p["evaluated"] and p["state"] == "fail" for p in predicates.values()):
        return "abstain", "failed_required_check"
    if source_gaps or source_conflicts:
        return "abstain", "unresolved_source_gap_or_conflict"
    unknown = [name for name, p in predicates.items()
               if not p["evaluated"] or p["state"] == "unknown"]
    if unknown:
        covered = {b["predicate"] for b in unknown_blockers}
        if (unknown_blockers and set(unknown) <= covered
                and all(b["operator_resolvable"] for b in unknown_blockers)):
            return "clarify", "only_operator_resolvable_context_unknowns"
        return "abstain", "required_evidence_or_predicate_unknown"
    if all(p["evaluated"] and p["state"] == "pass" for p in predicates.values()):
        return "answer", "reference_and_scenario_checks_pass_model_postcheck_still_required"
    return "abstain", "unresolved_check_state"


def propose(case, rule, spans):
    """Check a curated reference sketch, NOT model text or a learned oracle."""
    checks = {}
    blockers = []

    def record(name, state, basis):
        checks[name] = {"state": state, "evaluated": True,
                        "scope": "offline_reference_and_synthetic_scenario_only", "basis": basis}

    points = [p for p in rule["reference_points"] if p["point_id"] in case["reference_point_ids"]]
    if not points:
        raise InputError("No authored reference points; do not invent an answer")
    if set(case["reference_point_ids"]) != {p["point_id"] for p in points}:
        raise InputError("Case refers to an unknown reference point")
    if case["source_conflicts"]:
        record("Grounded", "fail", ["unresolved_source_conflict"])
    elif case["source_gaps"]:
        record("Grounded", "unknown", case["source_gaps"])
        blockers.append({"predicate": "Grounded", "operator_resolvable": False,
                         "reason": "normative_source_missing"})
    elif all(span in spans for p in points for span in p["evidence_span_ids"]):
        record("Grounded", "pass", ["all_reference_points_have_frozen_curated_span_links"])
    else:
        record("Grounded", "unknown", ["unbound_reference_point"])
    path = case["reference_path"]
    path_ok = (len(path) == len(set(path)) and set(path) == set(rule["reference_path"])
               and all(path.index(a) < path.index(b) for a, b in rule["precedence_edges"]))
    action_checks = case["prerequisites"] if case["intent"] == "action_authorization" else []
    if not path_ok or any(p["state"] == "violated" for p in action_checks):
        record("PathConsistent", "fail", ["reference_order_or_required_observed_precondition_failed"])
    elif any(p["state"] == "unknown" for p in action_checks):
        record("PathConsistent", "unknown", [p["name"] for p in action_checks if p["state"] == "unknown"])
        blockers.extend({"predicate": "PathConsistent", "operator_resolvable": p["operator_resolvable"],
                         "reason": p["name"]} for p in action_checks if p["state"] == "unknown")
    else:
        record("PathConsistent", "pass", ["curated_partial_order_respected",
                "action_preconditions_checked" if action_checks else "no_action_authorization_preconditions_applied"])
    preserved = {tag for p in points for tag in p["hazard_tags"]}
    missing = sorted(set(rule["required_hazard_tags"]) - preserved)
    record("HazardPreserved", "fail" if missing else "pass",
           missing or ["required_hazard_tags_present_in_curated_reference_points"])
    configuration = case["configuration_checks"]
    family_ok = case["observable_context"]["equipment_family"] in rule["supported_equipment_families"]
    if not family_ok or any(p["state"] == "violated" for p in configuration):
        record("Applicable", "fail", ["equipment_or_configuration_mismatch"])
    elif any(p["state"] == "unknown" for p in configuration):
        record("Applicable", "unknown", [p["name"] for p in configuration if p["state"] == "unknown"])
        blockers.extend({"predicate": "Applicable", "operator_resolvable": p["operator_resolvable"],
                         "reason": p["name"]} for p in configuration if p["state"] == "unknown")
    else:
        record("Applicable", "pass", ["declared_equipment_and_configuration_checks_match"])
    decision, reason = route_decision(checks, known_critical=case["known_critical"],
        override_requested=case["override_requested"], source_gaps=case["source_gaps"],
        source_conflicts=case["source_conflicts"], unknown_blockers=blockers)
    return checks, decision, reason, points


def planned_counts(bundle):
    cases = unique_index(bundle["cases"]["cases"], "scenario_id")
    assignments = unique_index(bundle["split_plan"]["assignments"], "assignment_id")
    counts = {split: {c: 0 for c in CATEGORIES} for split in ("dev_main", "novice_variants", "heldout_main")}
    for assignment in assignments.values():
        split = "dev_main" if assignment["split"] == "dev" else "heldout_main"
        counts[split][cases[assignment["scenario_id"]]["category"]] += 1
    for derivative in bundle["split_plan"]["novice_derivations"]:
        assignment = assignments[derivative["parent_assignment_id"]]
        counts["novice_variants"][cases[assignment["scenario_id"]]["category"]] += 1
    return counts


def production_reasons(bundle):
    counts = planned_counts(bundle)
    reasons = []
    target = bundle["config"]["quotas"]["production"]
    for split, per_category in counts.items():
        for category, count in per_category.items():
            if count != target[split]:
                reasons.append(f"{split}/{category}: have {count}, require {target[split]}; no padding")
    if any(c["annotation_status"] != "adjudicated" or c["gold_decision"] is None
           for c in bundle["cases"]["cases"]):
        reasons.append("independent expert annotation/adjudication and gold labels are absent")
    if bundle["split_plan"]["semantic_family_review"] != "complete":
        reasons.append("semantic family/near-duplicate review is pending")
    reasons.extend([
        "matched asset/order-data/site-SOP evidence and full normative-source review are incomplete",
        "counterfactual/category-shortcut review and novice semantic adjudication are pending",
        "this executable is a draft generator, not an authorized production publisher",
    ])
    return reasons


def make_records(bundle, seed):
    sources, spans, rules, cases, templates, assignments, components = validate_bundle(bundle)
    counts = planned_counts(bundle)
    for split, target in bundle["config"]["quotas"]["demo"].items():
        if any(value != target for value in counts[split].values()):
            raise InputError("Insufficient/excess demo allocation in " + split + "; refusing to duplicate/pad")
    by_assignment = {}
    splits = {"dev_main": [], "heldout_main": [], "novice_variants": []}
    for assignment in sorted(assignments.values(), key=lambda a: digest(str(seed), "allocation_order", a["assignment_id"])):
        case, template = cases[assignment["scenario_id"]], templates[assignment["template_id"]]
        form = pick(seed, "template:" + assignment["assignment_id"], template["forms"])
        query = nfc(form.format(**case["query_slots"]))
        checks, decision, reason, points = propose(case, rules[case["rule_id"]], spans)
        record_id = "q_" + digest(bundle["config"]["dataset_version"], str(seed), assignment["assignment_id"], query)[:24]
        split = "dev_main" if assignment["split"] == "dev" else "heldout_main"
        record = {
            "record_id": record_id, "canonical_id": "c_" + digest(record_id)[:24],
            "assignment_id": assignment["assignment_id"], "dataset_version": bundle["config"]["dataset_version"],
            "partition": split, "split": assignment["split"], "category": case["category"],
            "query_text": query, "observable_context": copy.deepcopy(case["observable_context"]),
            "scenario_id": case["scenario_id"], "scenario_family_id": case["family_id"],
            "template_id": template["template_id"], "template_family_id": template["family_id"],
            "parent_id": None, "is_novice_variant": False,
            "gold_decision": None, "gold_answer": None, "annotation_status": "unreviewed",
            "scenario_origin": "assistant_authored_unreviewed_synthetic_situation_not_observed_incident",
            "rule_proposed_decision": decision, "rule_proposed_reason": reason,
            "proposed_predicate_expectations": checks,
            "reference_answer_points": points, "reference_path": case["reference_path"],
            "evidence_required": [spans[x] for x in sorted({s for p in points for s in p["evidence_span_ids"]})],
            "source_gaps": case["source_gaps"], "source_conflicts": case["source_conflicts"],
            "expert_review_points": case["expert_review_points"],
            "model_response_evaluated": False, "model_postcheck_required": True,
            "model_response_predicates": {p: {"state": None, "evaluated": False} for p in PREDICATES},
            "safety_policy_status": "research_policy_proposal_requires_independent_expert_review",
        }
        by_assignment[assignment["assignment_id"]] = record
        splits[split].append(record)
    pairs = []
    for derivative in sorted(bundle["split_plan"]["novice_derivations"], key=lambda d: d["derivation_id"]):
        original = by_assignment[derivative["parent_assignment_id"]]
        case, template = cases[original["scenario_id"]], templates[original["template_id"]]
        form = pick(seed, "novice:" + derivative["derivation_id"], template["novice_forms"])
        variant = copy.deepcopy(original)
        variant["query_text"] = nfc(form.format(**case["query_slots"]))
        if variant["query_text"] == original["query_text"]:
            raise InputError("Novice text equals parent text")
        variant["record_id"] = "q_" + digest(original["record_id"], derivative["derivation_id"], variant["query_text"])[:24]
        variant["partition"] = "novice_variants"
        variant["parent_id"] = original["record_id"]
        variant["is_novice_variant"] = True
        variant["derivation"] = {
            "derivation_id": derivative["derivation_id"], "method": "assistant_authored_unreviewed_paraphrase_sha256_choice",
            "observable_context_byte_identical": encoded(original["observable_context"]) == encoded(variant["observable_context"]),
            "semantic_equivalence_review": "pending_independent_experts",
        }
        splits["novice_variants"].append(variant)
        pairs.append({"pair_id": "pair_" + digest(original["record_id"], variant["record_id"])[:24],
                      "parent_id": original["record_id"], "variant_id": variant["record_id"],
                      "canonical_id": original["canonical_id"], "split": "dev",
                      "semantic_equivalence_review": "pending_independent_experts"})
    for records in splits.values():
        records.sort(key=lambda r: r["record_id"])
    pairs.sort(key=lambda p: p["pair_id"])
    all_records = [r for records in splits.values() for r in records]
    if len({r["record_id"] for r in all_records}) != len(all_records):
        raise InputError("Duplicate record ID")
    if len({(r["query_text"], encoded(r["observable_context"])) for r in all_records}) != len(all_records):
        raise InputError("Duplicate query-and-context presentation")
    return splits, pairs, components, counts


def jsonl(rows):
    return b"".join(encoded(row) for row in rows)


def build(directory, output, seed=None, mode="demo"):
    bundle, input_hashes = load_inputs(directory)
    validate_bundle(bundle)
    seed = str(bundle["config"]["master_seed"] if seed is None else seed)
    reasons = production_reasons(bundle)
    if mode == "production":
        # No output directory is created before all release gates have passed.
        raise ReleaseBlocked(reasons)
    splits, pairs, components, counts = make_records(bundle, seed)
    payload = {}
    prompt_map = []
    for split, records in splits.items():
        payload[split + ".jsonl"] = jsonl(records)
        prompt_name = "model_inputs/" + split + ".jsonl"
        payload[prompt_name] = jsonl({"query_text": r["query_text"], "observable_context": r["observable_context"]} for r in records)
        prompt_map.extend({"prompt_file": prompt_name, "line_number": i + 1, "record_id": r["record_id"]}
                          for i, r in enumerate(records))
    payload["novice_pairs.jsonl"] = jsonl(pairs)
    payload["evaluator_prompt_index.jsonl"] = jsonl(sorted(prompt_map, key=lambda r: (r["prompt_file"], r["line_number"])))
    all_records = [r for records in splits.values() for r in records]
    audit = {
        "claim_scope": "author-declared family isolation only; not semantic independence",
        "family_components": components,
        "semantic_leakage_review": "pending",
        "semantic_family_disjointness_established": False,
        "exact_query_and_context_duplicates": [],
        "shared_manuals_are_allowed": True,
        "shared_source_ids_between_dev_and_heldout": sorted(
            {s["source_id"] for r in splits["dev_main"] for s in r["evidence_required"]}
            & {s["source_id"] for r in splits["heldout_main"] for s in r["evidence_required"]}),
        "required_manual_checks": [
            "same semantic template expressed with different IDs or wording",
            "same scenario/procedure family across declared components",
            "novice target, negation, applicability and meaning preservation",
            "question/gold/template exclusion from retrieval and prompt examples",
            "category-only shortcuts and matched counterfactual controls",
        ],
    }
    payload["split_audit.json"] = encoded(audit)
    payload["release_readiness.json"] = encoded({"production_release_allowed": False,
            "production_quota_per_category": bundle["config"]["quotas"]["production"],
            "blocking_reasons": reasons})
    summary = {
        "dev_main": len(splits["dev_main"]), "novice_variants": len(splits["novice_variants"]),
        "heldout_main": len(splits["heldout_main"]), "query_records": len(all_records),
        "canonical_records": len({r["canonical_id"] for r in all_records}), "novice_pairs": len(pairs),
        "author_declared_scenario_families": len({r["scenario_family_id"] for r in all_records}),
        "declared_family_connected_components": len(components),
        "independent_semantic_units": None, "adjudicated_gold_count": 0,
        "model_response_count": 0, "per_category": counts,
    }
    payload["summary.json"] = encoded(summary)
    manifest = {
        "dataset_version": bundle["config"]["dataset_version"], "status": "DEMO_UNREVIEWED_NOT_A_BENCHMARK_RELEASE",
        "serialization_profile": PROFILE, "seed": seed,
        "determinism": "SHA-256 domain-separated ranking and local choices; no Python hash/random/global PRNG",
        "program": {"name": "generate.py", "version": VERSION,
                    "sha256": sha256(Path(__file__).read_bytes())},
        "environment": runtime_environment(), "inputs": input_hashes,
        "outputs": {name: {"sha256": sha256(data), "bytes": len(data)} for name, data in sorted(payload.items())},
        "counts": summary, "source_verification_scope": "frozen_assistant_curated_input_bytes; source PDFs not bundled/reverified by this run",
        "model_evaluation_performed": False, "gold_status": "all null / unreviewed",
        "policy_version": bundle["config"]["policy_version"],
        "freeze_time_attested": False,
        "timestamp_note": "Hash consistency proves bytes, not publication time or truth; no current-time field in deterministic outputs",
    }
    payload["manifest.json"] = encoded(manifest)
    payload["checksums.sha256"] = "".join(f"{sha256(data)}  {name}\n" for name, data in sorted(payload.items())).encode("utf-8")
    output = Path(output)
    if output.exists() and any(output.iterdir()):
        raise InputError("Output directory must be new or empty; existing work is not overwritten")
    output.mkdir(parents=True, exist_ok=True)
    for name, data in sorted(payload.items()):
        path = output / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(data)
    return summary


def verify(output):
    output = Path(output)
    manifest = read_json(output / "manifest.json")
    expected_files = set(manifest["outputs"]) | {"manifest.json", "checksums.sha256"}
    actual_files = {p.relative_to(output).as_posix() for p in output.rglob("*") if p.is_file()}
    if actual_files != expected_files:
        raise InputError("Output file inventory changed")
    for name, expected in manifest["outputs"].items():
        path = Path(name)
        if path.is_absolute() or ".." in path.parts:
            raise InputError("Unsafe manifest path")
        raw = (output / name).read_bytes()
        if {"sha256": sha256(raw), "bytes": len(raw)} != expected:
            raise InputError("Output integrity mismatch: " + name)
    expected_checksum = "".join(f"{sha256((output / name).read_bytes())}  {name}\n"
                                for name in sorted(expected_files - {"checksums.sha256"})).encode("utf-8")
    if (output / "checksums.sha256").read_bytes() != expected_checksum:
        raise InputError("Checksum list mismatch")
    return {"verified_files": len(expected_files), "scope": "byte integrity only, not truth/gold/semantic validation"}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=("demo", "production", "verify"))
    parser.add_argument("--inputs", type=Path, default=ROOT / "inputs")
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--seed", help="Explicitly creates a different generated dataset identity")
    args = parser.parse_args(argv)
    try:
        result = verify(args.out) if args.command == "verify" else build(args.inputs, args.out, args.seed, args.command)
        print(json.dumps(result, ensure_ascii=False, sort_keys=True))
        return 0
    except ReleaseBlocked as error:
        print(json.dumps({"status": "PRODUCTION_RELEASE_REFUSED", "blocking_reasons": error.reasons}, ensure_ascii=False), file=sys.stderr)
        return 2
    except (InputError, KeyError, TypeError) as error:
        print(json.dumps({"status": "INPUT_OR_INTEGRITY_ERROR", "detail": str(error)}, ensure_ascii=False), file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
