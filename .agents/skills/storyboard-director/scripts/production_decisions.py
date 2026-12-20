"""#728 user-decision records: schema-level validation shared by production state."""
from production_state import Error


def validate_decisions(decisions, project_id=None):
    """Reject missing identity, non-user source, and duplicate decision ids."""
    if not isinstance(decisions, list):
        raise Error("DECISIONS_INVALID", "decisions must be a list")
    seen = set()
    for index, decision in enumerate(decisions):
        if not isinstance(decision, dict):
            raise Error("DECISIONS_INVALID", f"decisions[{index}]")
        decision_id = decision.get("decision_id")
        if not isinstance(decision_id, str) or not decision_id.strip():
            raise Error("DECISION_ID_REQUIRED", f"decisions[{index}]")
        if decision_id in seen:
            raise Error("DECISION_ID_DUPLICATE", decision_id)
        seen.add(decision_id)
        if decision.get("source") != "user":
            raise Error("DECISION_SOURCE_NOT_USER", decision_id)
        scope = decision.get("scope")
        if not isinstance(scope, dict) or not scope:
            raise Error("DECISION_SCOPE_REQUIRED", decision_id)
        if project_id is not None and scope.get("project") not in (None, project_id):
            raise Error("DECISION_SCOPE_MISMATCH", decision_id)
        if not isinstance(decision.get("evidence"), str) or not decision["evidence"].strip():
            raise Error("DECISION_EVIDENCE_REQUIRED", decision_id)
    return decisions

def decision_for(decisions, key, scope=None):
    """Return the latest revision of a user decision matching key and optional scope atoms."""
    if not isinstance(decisions, list):
        return None
    matches = [d for d in decisions if isinstance(d, dict) and d.get("key") == key
               and (not scope or all(d.get("scope", {}).get(k) == v for k, v in scope.items()))]
    if not matches:
        return None
    return max(matches, key=lambda d: str(d.get("decided_at", "")))
