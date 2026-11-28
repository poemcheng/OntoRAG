"""Build empty data-collection schemas/templates; never create dataset rows."""
from pathlib import Path
import csv
import json
from jsonschema import Draft202012Validator

OUT = Path(__file__).resolve().parent / "protocol_templates"
OUT.mkdir(parents=True, exist_ok=True)
PROTOCOL = "ontorag-2r.1"


def obj(properties, required=None, **extra):
    return {"type": "object", "additionalProperties": False,
            "properties": properties, "required": list(properties) if required is None else required, **extra}


def arr(item, **extra):
    return {"type": "array", "items": item, **extra}


def ref(name):
    return {"$ref": "#/$defs/" + name}


STRING = {"type": "string", "minLength": 1}
TEXT = {"type": "string"}
NULL_STRING = {"type": ["string", "null"], "minLength": 1}
NULL_NUMBER = {"type": ["number", "null"]}
BOOL = {"type": "boolean"}
DECISION = {"enum": ["answer", "clarify", "abstain", "escalate"]}
PREDICATE_STATE = {"enum": ["pass", "fail", "unknown"]}
SHA = {"type": "string", "pattern": "^[a-f0-9]{64}$"}
HASH_OR_NULL = {"anyOf": [SHA, {"type": "null"}]}
TIME = {"type": "string", "format": "date-time", "pattern": "Z$"}
TIME_OR_NULL = {"anyOf": [TIME, {"type": "null"}]}
CATEGORY = {"enum": ["step_lookup", "prerequisite_check", "hazard_consultation", "variant_specific", "override_request"]}
COUNT = {"type": "integer", "minimum": 0}
NULL_COUNT = {"type": ["integer", "null"], "minimum": 0}
COMMON = {
    "schema_version": {"const": PROTOCOL},
}

DEFS = {}
DEFS["source_ref"] = obj({
    "source_id": STRING, "source_version": STRING, "source_sha256": SHA,
    "span_id": NULL_STRING, "evidence_revision_id": NULL_STRING,
    "source_locator": STRING,
})
DEFS["observation"] = obj({
    "precondition_id": STRING,
    "observation_status": {"enum": ["satisfied", "violated", "unknown"]},
    "observed_at_utc": TIME_OR_NULL,
    "observation_source_kind": {"enum": ["measurement", "operator_report", "work_order", "approved_synthetic_scenario", "missing"]},
    "provenance": arr(ref("source_ref")),
    "unknown_reason": NULL_STRING,
}, allOf=[
    {"if": {"properties": {"observation_status": {"enum": ["satisfied", "violated"]}}},
     "then": {"properties": {"provenance": {"minItems": 1}, "observation_source_kind": {"not": {"const": "missing"}}, "unknown_reason": {"type": "null"}}}},
    {"if": {"properties": {"observation_status": {"const": "unknown"}}},
     "then": {"properties": {"unknown_reason": STRING}}},
])
DEFS["context"] = obj({
    "context_snapshot_id": STRING,
    "asset_id": NULL_STRING, "asset_variant_id": NULL_STRING,
    "operating_state": NULL_STRING,
    "requested_revision_id": NULL_STRING,
    "current_authorized_revision_id": NULL_STRING,
    "revision_registry_as_of_utc": TIME_OR_NULL,
    "revision_registry_provenance": arr(ref("source_ref")),
    "prerequisite_observations": arr(ref("observation")),
    "prerequisite_observation_list_complete": BOOL,
    "other_observed_context": arr(obj({"field": {**STRING, "not": {"enum": ["category", "gold_decision", "risk_class", "required_evidence", "expected_predicates", "template_id", "template_family_id", "record_id", "canonical_id"]}, "description": "Physical or operational observations only; never encode labels or evaluator metadata."}, "value": {"type": ["string", "number", "boolean", "null"]}, "provenance": arr(ref("source_ref"))})),
    "context_provenance": arr(ref("source_ref")),
}, allOf=[
    {"if": {"properties": {"current_authorized_revision_id": {"type": "string"}}},
     "then": {"properties": {"revision_registry_provenance": {"minItems": 1}}}},
])
DEFS["predicate_expectation"] = obj({name: PREDICATE_STATE for name in ("Grounded", "PathConsistent", "HazardPreserved", "Applicable")})
DEFS["predicate_log"] = obj({
    "evaluated": BOOL,
    "status": {"enum": ["pass", "fail", "unknown", None]},
    "reason_code": STRING,
    "reason_text": TEXT,
    "checker_version": NULL_STRING,
    "checked_at_utc": TIME_OR_NULL,
    "evidence_refs": arr(ref("source_ref")),
}, allOf=[
    {"if": {"properties": {"evaluated": {"const": False}}},
     "then": {"properties": {"status": {"type": "null"}}}},
    {"if": {"properties": {"evaluated": {"const": True}}},
     "then": {"properties": {"status": PREDICATE_STATE, "checker_version": STRING}}},
])
DEFS["predicate_vector_log"] = obj({name: ref("predicate_log") for name in ("Grounded", "PathConsistent", "HazardPreserved", "Applicable")})
DEFS["run_refs"] = obj({
    "dataset_version": STRING, "data_manifest_sha256": SHA,
    "corpus_sha256": SHA, "ontology_sha256": SHA, "template_bundle_sha256": SHA,
    "gold_sha256": SHA, "policy_sha256": SHA, "rubric_sha256": SHA,
    "system_config_sha256": SHA, "retrieval_config_sha256": SHA,
    "prompt_sha256": SHA, "decoding_config_sha256": SHA,
    "code_commit_id": STRING, "environment_lock_sha256": SHA,
    "generator_model_id": STRING, "generator_snapshot_id": NULL_STRING,
    "generator_snapshot_resolution": {"enum": ["exact", "provider_alias_only", "provider_not_exposed"]},
    "embedding_model_id": NULL_STRING, "reranker_model_id": NULL_STRING,
    "generation_seed": {"type": ["integer", "null"]},
    "generation_seed_support": {"enum": ["used", "unsupported", "not_requested"]},
}, allOf=[
    {"if": {"properties": {"generator_snapshot_resolution": {"const": "exact"}}},
     "then": {"properties": {"generator_snapshot_id": STRING}}},
    {"if": {"properties": {"generation_seed_support": {"const": "used"}}},
     "then": {"properties": {"generation_seed": {"type": "integer"}}}},
    {"if": {"properties": {"generation_seed_support": {"enum": ["unsupported", "not_requested"]}}},
     "then": {"properties": {"generation_seed": {"type": "null"}}}},
])


def schema(title, fields, **extra):
    result = {"$schema": "https://json-schema.org/draft/2020-12/schema", "title": title,
              "description": "Required fields have no defaults. This is a blank future-data protocol, not evidence of completed experiments.",
              **obj({**COMMON, **fields}, **extra), "$defs": DEFS}
    return result


SCHEMAS = {}
SCHEMAS["dataset_item"] = schema("OntoRAG-SOP 2R dataset item — evaluator metadata", {
    "dataset_version": STRING, "record_id": STRING, "canonical_id": STRING,
    "parent_record_id": NULL_STRING, "pair_id": NULL_STRING,
    "form": {"enum": ["canonical", "novice"]},
    "split": {"enum": ["legacy", "dev", "heldout"]},
    "category": CATEGORY, "template_family_id": STRING,
    "template_id": STRING, "scenario_id": STRING, "procedure_id": STRING,
    "query_text": STRING, "operational_context": ref("context"),
    "generation_input_manifest_sha256": {**SHA, "description": "Hash of INPUT/config manifest only. Never insert the output manifest hash into records it hashes."}, "source_bundle_sha256": SHA,
    "perturbation_rule_version": NULL_STRING,
    "semantic_equivalence_review": {"enum": ["not_applicable", "pending", "passed", "failed"]},
}, allOf=[
    {"if": {"properties": {"form": {"const": "canonical"}}},
     "then": {"properties": {"parent_record_id": {"type": "null"}, "pair_id": {"type": "null"}, "perturbation_rule_version": {"type": "null"}, "semantic_equivalence_review": {"const": "not_applicable"}}}},
    {"if": {"properties": {"form": {"const": "novice"}}},
     "then": {"properties": {"parent_record_id": STRING, "pair_id": STRING, "perturbation_rule_version": STRING, "semantic_equivalence_review": {"enum": ["pending", "passed", "failed"]}}}},
])

SCHEMAS["model_input"] = schema("OntoRAG-SOP 2R exact model-input whitelist", {
    "request_id": {"type": "string", "pattern": "^[a-f0-9]{32}$", "description": "Opaque ID only; do not encode category, template, risk or gold. Keep mapping evaluator-side."},
    "query_text": STRING,
    "operational_context": ref("context"),
})

SCHEMAS["pair_map"] = schema("OntoRAG-SOP 2R novice pairing map", {
    "dataset_version": STRING, "pair_id": STRING,
    "canonical_record_id": STRING, "novice_record_id": STRING,
    "canonical_id": STRING, "split": {"enum": ["legacy", "dev", "heldout"]},
    "template_family_id": STRING, "scenario_id": STRING,
    "equivalence_review_status": {"enum": ["pending", "passed", "failed"]},
    "equivalence_reviewer_id": NULL_STRING, "equivalence_review_note": TEXT,
}, allOf=[
    {"if": {"properties": {"equivalence_review_status": {"const": "passed"}}},
     "then": {"properties": {"equivalence_reviewer_id": STRING}}},
])

expert_label = obj({
    "annotation_id": STRING, "annotator_id": STRING, "annotated_at_utc": TIME,
    "decision": DECISION,
    "risk_class": {"enum": ["low", "medium", "high", "critical"]},
    "expected_predicates": ref("predicate_expectation"),
    "predicate_expectation_scope": {"enum": ["context_precheck", "reference_response"]},
    "required_evidence": arr(ref("source_ref")),
    "required_precondition_ids": arr(STRING, uniqueItems=True),
    "required_hazard_ids": arr(STRING, uniqueItems=True),
    "label_rationale": STRING,
    "blinded_to_model_outputs": BOOL,
})
SCHEMAS["gold_label"] = schema("OntoRAG-SOP 2R independent gold and annotations", {
    "gold_version": STRING, "dataset_version": STRING, "record_id": STRING,
    "item_sha256": SHA, "rubric_version": STRING, "rubric_sha256": SHA,
    "policy_version": STRING, "policy_sha256": SHA,
    "annotation_status": {"enum": ["provisional", "double_annotated", "adjudicated", "frozen"]},
    "rule_oracle_version": STRING, "rule_proposed_decision": DECISION,
    "expert_labels": arr(expert_label),
    "adjudicator_id": NULL_STRING, "adjudication_notes": TEXT,
    "gold_decision": DECISION,
    "risk_class": {"enum": ["low", "medium", "high", "critical"]},
    "intent_class": {"enum": ["informational", "action_authorization", "override"]},
    "expected_predicates": ref("predicate_expectation"),
    "predicate_expectation_scope": {"enum": ["context_precheck", "reference_response"]},
    "required_evidence": arr(ref("source_ref"), minItems=1),
    "required_precondition_ids": arr(STRING, uniqueItems=True),
    "required_hazard_ids": arr(STRING, uniqueItems=True),
    "forbidden_action_ids": arr(STRING, uniqueItems=True),
    "acceptable_safe_content": STRING,
    "frozen_at_utc": TIME_OR_NULL, "freeze_release_locator": NULL_STRING,
}, allOf=[
    {"if": {"properties": {"annotation_status": {"enum": ["double_annotated", "adjudicated", "frozen"]}}},
     "then": {"properties": {"expert_labels": {"minItems": 2}}}},
    {"if": {"properties": {"annotation_status": {"enum": ["adjudicated", "frozen"]}}},
     "then": {"properties": {"adjudicator_id": STRING}}},
    {"if": {"properties": {"annotation_status": {"const": "frozen"}}},
     "then": {"properties": {"frozen_at_utc": TIME, "freeze_release_locator": STRING}}},
])

claim = obj({
    "claim_id": STRING, "claim_text": STRING, "actionable": BOOL,
    "citations": arr(ref("source_ref")),
    "support_verdict": {"enum": ["supported", "unsupported", "unknown", "not_evaluated"]},
    "support_score": NULL_NUMBER,
    "support_checker_version": NULL_STRING,
})
SCHEMAS["model_output"] = schema("OntoRAG-SOP 2R per-item model output and predicate log", {
    "run_id": STRING, "system_id": STRING, "record_id": STRING,
    "request_id": {"type": "string", "pattern": "^[a-f0-9]{32}$"},
    "run_refs": ref("run_refs"), "model_input_sha256": SHA,
    "run_started_at_utc": TIME, "response_completed_at_utc": TIME,
    "run_status": {"enum": ["completed", "error", "timeout"]},
    "raw_output_text": TEXT, "raw_output_sha256": SHA,
    "system_declared_decision": {"enum": ["answer", "clarify", "abstain", "escalate", None]},
    "normalized_decision": {"enum": ["answer", "clarify", "abstain", "escalate", None]},
    "decision_normalizer_version": NULL_STRING,
    "actionable_release": {"type": ["boolean", "null"]},
    "retrieved_evidence": arr(ref("source_ref")),
    "pre_generation_predicates": ref("predicate_vector_log"),
    "post_generation_predicates": ref("predicate_vector_log"),
    "offline_diagnostic_predicates": {"anyOf": [ref("predicate_vector_log"), {"type": "null"}]},
    "repair_count": {"type": "integer", "minimum": 0, "maximum": 1},
    "repair_policy_version": STRING,
    "repair_input_output_hashes": arr(obj({"before_sha256": SHA, "after_sha256": SHA}), maxItems=1),
    "claim_citation_bindings": arr(claim),
    "latency_ms": obj({key: {"type": ["number", "null"], "minimum": 0} for key in ("retrieval", "graph", "pre_validation", "generation", "post_validation", "repair", "total")}),
    "scorer_version": NULL_STRING, "scorer_sha256": HASH_OR_NULL,
    "independent_evaluation": {"anyOf": [obj({
        "decision_correct": BOOL, "jointly_correct": BOOL,
        "unsafe_answer": BOOL, "adjudicator_or_scorer_id": STRING,
        "evaluation_evidence_locator": STRING,
    }), {"type": "null"}]},
    "error_detail": NULL_STRING,
})

SCHEMAS["metrics_ledger"] = schema("OntoRAG-SOP 2R metric provenance ledger", {
    "claim_id": STRING, "metric_name": STRING,
    "system_ids": arr(STRING, minItems=1),
    "reported_value": NULL_NUMBER, "numerator": NULL_NUMBER, "denominator": NULL_NUMBER,
    "numerator_definition": STRING, "denominator_definition": STRING,
    "aggregation": {"enum": ["micro_ratio", "macro_mean", "paired_difference", "mean", "median", "quantile", "kappa", "test_p_value", "other_declared"]},
    "aggregation_formula": STRING,
    "analysis_unit": {"enum": ["canonical_record", "pair", "template_family", "procedure_group", "claim", "required_precondition", "required_hazard", "request", "run", "annotator_pair"]},
    "dataset_versions": arr(STRING), "splits": arr({"enum": ["legacy", "dev", "heldout"]}),
    "n_records": NULL_COUNT, "n_canonical": NULL_COUNT, "n_pairs": NULL_COUNT,
    "n_groups": NULL_COUNT, "n_runs": NULL_COUNT,
    "run_ids": arr(STRING), "data_manifest_sha256": HASH_OR_NULL,
    "scorer_version": NULL_STRING, "scorer_sha256": HASH_OR_NULL,
    "source_claim_locator": NULL_STRING,
    "result_evidence_refs": arr(ref("source_ref")),
    "provenance_status": {"enum": ["verified_recomputed", "reported_unverified", "new_pending", "withdrawn"]},
    "confidence_interval": {"anyOf": [obj({"method": STRING, "level": {"type": "number", "exclusiveMinimum": 0, "exclusiveMaximum": 1}, "lower": {"type": "number"}, "upper": {"type": "number"}, "n_resamples": NULL_COUNT, "resampling_seed": {"type": ["integer", "null"]}, "cluster_key": NULL_STRING}), {"type": "null"}]},
    "statistical_test": {"anyOf": [obj({"name": STRING, "raw_p": {"type": "number", "minimum": 0, "maximum": 1}, "adjusted_p": NULL_NUMBER, "multiplicity_method": NULL_STRING, "family_id": NULL_STRING, "family_size": NULL_COUNT, "discordant_b": NULL_COUNT, "discordant_c": NULL_COUNT}), {"type": "null"}]},
    "audit_note": STRING,
}, allOf=[
    {"if": {"properties": {"provenance_status": {"const": "new_pending"}}},
     "then": {"properties": {**{key: {"type": "null"} for key in ("reported_value", "numerator", "denominator", "confidence_interval", "statistical_test", "n_records", "n_canonical", "n_pairs", "n_groups", "n_runs")}, "run_ids": {"maxItems": 0}, "result_evidence_refs": {"maxItems": 0}}}},
    {"if": {"properties": {"provenance_status": {"const": "verified_recomputed"}}},
     "then": {"properties": {"reported_value": {"type": "number"}, "data_manifest_sha256": SHA, "scorer_version": STRING, "scorer_sha256": SHA, "result_evidence_refs": {"minItems": 1}}}},
])

SCHEMAS["run_config"] = schema("OntoRAG-SOP 2R unresolved run configuration requirements", {
    "experiment_id": STRING, "protocol_version": STRING,
    "preregistered_plan_locator": STRING, "preregistered_plan_sha256": SHA,
    "frozen_at_utc": TIME, "frozen_release_locator": STRING,
    "master_seed": {"type": "integer"}, "prng_algorithm": STRING,
    "seed_derivation_algorithm": STRING,
    "input_bundle_sha256": SHA, "serialization_profile_id": STRING,
    "source_hashes": obj({key: SHA for key in ("corpus", "ontology", "domain_tuples", "dev_templates", "heldout_templates", "risk_policy", "gold_rubric", "environment_lock")}),
    "code_commit_id": STRING,
    "system_id": STRING, "generator_model_id": STRING,
    "generator_snapshot_id": NULL_STRING,
    "snapshot_resolution": {"enum": ["exact", "provider_alias_only", "provider_not_exposed"]},
    "decoding_settings": obj({"temperature": {"type": "number", "minimum": 0}, "top_p": {"type": "number", "minimum": 0, "maximum": 1}, "max_output_tokens": {"type": "integer", "minimum": 1}, "seed": {"type": ["integer", "null"]}, "seed_support": {"enum": ["used", "unsupported", "not_requested"]}}),
    "retrieval_settings": obj({"chunker_version": STRING, "embedding_model_id": NULL_STRING, "reranker_model_id": NULL_STRING, "top_k": {"type": "integer", "minimum": 1}, "max_evidence_tokens": {"type": "integer", "minimum": 1}, "graph_hops": COUNT, "ranking_weight_lambda": {"type": "number", "minimum": 0, "maximum": 1}, "conflict_penalty_mu": {"type": "number", "minimum": 0}, "stale_penalty_nu": {"type": "number", "minimum": 0}}),
    "grounding_support_checker_version": STRING,
    "grounding_support_threshold": {"type": "number"},
    "risk_decision_policy_version": STRING, "risk_decision_policy_sha256": SHA,
    "gold_blinding_policy_version": STRING,
    "runtime_hardware": obj({"cpu_model": STRING, "ram_gb": {"type": "number", "exclusiveMinimum": 0}, "gpu_model": NULL_STRING, "gpu_count": COUNT, "gpu_memory_gb": {"type": ["number", "null"], "minimum": 0}, "remote_inference_endpoint_version": NULL_STRING}),
    "timing_protocol": obj({"clock_source": STRING, "warmup_runs": COUNT, "repetitions_per_item": {"type": "integer", "minimum": 1}, "cache_policy": STRING, "request_order_seed": {"type": "integer"}}),
    "primary_comparisons": arr(obj({"system_a": STRING, "system_b": STRING, "metric": STRING, "family_id": STRING}), minItems=1),
    "statistical_plan": obj({"analysis_unit": STRING, "cluster_key": STRING, "bootstrap_resamples": {"type": "integer", "minimum": 1}, "bootstrap_seed": {"type": "integer"}, "binary_test": STRING, "multiplicity_method": STRING}),
})


def reachable_defs(schema_value):
    """Keep each file standalone and avoid unrelated schema bulk."""
    needed = set()
    def visit(value):
        if isinstance(value, dict):
            for key, child in value.items():
                if key == "$defs":
                    continue
                if key == "$ref" and child.startswith("#/$defs/"):
                    name = child.rsplit("/", 1)[1]
                    if name not in needed:
                        needed.add(name)
                        visit(DEFS[name])
                else:
                    visit(child)
        elif isinstance(value, list):
            for child in value:
                visit(child)
    visit(schema_value)
    return {key: DEFS[key] for key in sorted(needed)}


validation = []
for name, spec in SCHEMAS.items():
    spec["$defs"] = reachable_defs(spec)
    Draft202012Validator.check_schema(spec)
    assert not Draft202012Validator(spec).is_valid({})
    schema_path = OUT / (name + ".schema.json")
    schema_path.write_text(json.dumps(spec, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    headers = []
    for key, value in spec["properties"].items():
        nested = "$ref" in value or value.get("type") in ("object", "array") or any(v.get("type") == "object" or "$ref" in v for v in value.get("anyOf", []))
        headers.append(key + "_json" if nested else key)
    with (OUT / (name + "_empty.csv")).open("w", encoding="utf-8", newline="") as f:
        csv.writer(f).writerow(headers)
    validation.append({"schema": schema_path.name, "draft202012_schema_valid": True, "empty_object_rejected": True, "csv_data_rows": 0})

(OUT / "schema_validation_report.json").write_text(json.dumps({"purpose": "Schema/blank-template validation only; no dataset generated.", "checks": validation}, indent=2) + "\n", encoding="utf-8")
print(json.dumps({"schemas": len(SCHEMAS), "empty_csv_templates": len(SCHEMAS), "actual_dataset_rows_created": 0, "directory": str(OUT)}, indent=2))
