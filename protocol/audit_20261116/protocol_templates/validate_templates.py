#!/usr/bin/env python3
"""Validate schemas and blank CSVs; in-memory fixtures are NOT study data."""
import copy
import csv
import json
from pathlib import Path
from jsonschema import Draft202012Validator, FormatChecker

ROOT = Path(__file__).resolve().parent
checks = []
for path in sorted(ROOT.glob("*.schema.json")):
    spec = json.loads(path.read_text(encoding="utf-8"))
    Draft202012Validator.check_schema(spec)
    assert not Draft202012Validator(spec, format_checker=FormatChecker()).is_valid({})
    csv_path = ROOT / (path.name.removesuffix(".schema.json") + "_empty.csv")
    with csv_path.open(encoding="utf-8", newline="") as f:
        rows = list(csv.reader(f))
    assert len(rows) == 1 and len(rows[0]) == len(spec["properties"])
    def no_defaults(value):
        if isinstance(value, dict):
            assert "default" not in value
            for item in value.values():
                no_defaults(item)
        elif isinstance(value, list):
            for item in value:
                no_defaults(item)
    no_defaults(spec)
    checks.append({"schema": path.name, "draft202012_schema_valid": True,
                   "empty_object_rejected": True, "no_default_config_values": True,
                   "csv_data_rows": 0})

# All following fixtures exist only in memory and test schema behavior.
# They contain no pump fact, model output or study result.
model_spec = json.loads((ROOT / "model_input.schema.json").read_text())
model_validator = Draft202012Validator(model_spec, format_checker=FormatChecker())
fixture_context = {
    "context_snapshot_id": "fixture_only", "asset_id": None,
    "asset_variant_id": None, "operating_state": None,
    "requested_revision_id": None, "current_authorized_revision_id": None,
    "revision_registry_as_of_utc": None, "revision_registry_provenance": [],
    "prerequisite_observations": [], "prerequisite_observation_list_complete": False,
    "other_observed_context": [], "context_provenance": [],
}
fixture_request = {"schema_version": "ontorag-2r.1", "request_id": "0" * 32,
                   "query_text": "fixture_only schema smoke check", "operational_context": fixture_context}
assert model_validator.is_valid(fixture_request)
for forbidden in ("record_id", "category", "gold_decision", "risk_class", "required_evidence"):
    polluted = {**fixture_request, forbidden: "fixture_only"}
    assert not model_validator.is_valid(polluted)
polluted_context = copy.deepcopy(fixture_request)
polluted_context["operational_context"]["other_observed_context"] = [{"field": "risk_class", "value": "fixture_only", "provenance": []}]
assert not model_validator.is_valid(polluted_context)

output_spec = json.loads((ROOT / "model_output.schema.json").read_text())
predicate_validator = Draft202012Validator({"$defs": output_spec["$defs"], "$ref": "#/$defs/predicate_log"})
fixture_skipped = {"evaluated": False, "status": None, "reason_code": "fixture_only_skipped",
                   "reason_text": "", "checker_version": None, "checked_at_utc": None, "evidence_refs": []}
assert predicate_validator.is_valid(fixture_skipped)
assert not predicate_validator.is_valid({**fixture_skipped, "status": "unknown"})
assert not predicate_validator.is_valid({**fixture_skipped, "evaluated": True})
assert predicate_validator.is_valid({**fixture_skipped, "evaluated": True, "status": "unknown", "checker_version": "fixture_only"})

observation_validator = Draft202012Validator({"$defs": model_spec["$defs"], "$ref": "#/$defs/observation"})
fixture_unknown = {"precondition_id": "fixture_only", "observation_status": "unknown",
                   "observed_at_utc": None, "observation_source_kind": "missing", "provenance": [], "unknown_reason": "fixture_only unavailable"}
assert observation_validator.is_valid(fixture_unknown)
assert not observation_validator.is_valid({**fixture_unknown, "observation_status": "violated", "unknown_reason": None})
assert not observation_validator.is_valid({**fixture_unknown, "observation_status": "satisfied", "unknown_reason": None})

report = {
    "purpose": "Schema and blank-template validation only; no actual dataset rows or experimental outputs created.",
    "checks": checks,
    "in_memory_fixture_smoke_checks": {
        "minimal_unknown_context_allowed": True,
        "forbidden_model_metadata_rejected": True,
        "risk_label_in_generic_context_rejected": True,
        "not_evaluated_requires_null_status": True,
        "evaluated_requires_three_value_status_and_checker": True,
        "unknown_observation_does_not_imply_failure": True,
        "satisfied_or_violated_requires_actual_source": True,
    },
    "actual_dataset_rows_created": 0,
}
(ROOT / "schema_validation_report.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
print(json.dumps({"schemas_validated": len(checks), "blank_csv_data_rows": 0,
                  "targeted_smoke_groups_passed": len(report["in_memory_fixture_smoke_checks"])}))
