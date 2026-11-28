"""Extract of route_decision from original generator v0.1.1 for standalone E4 replay.
The complete original source is in the full pilot archive.
"""
PREDICATES = ("Grounded", "PathConsistent", "HazardPreserved", "Applicable")


class InputError(ValueError):
    pass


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
