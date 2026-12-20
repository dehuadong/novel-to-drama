"""User-decision records: schema checks and exact decision binding for production."""
from datetime import datetime

from production_state import Error


def _decided_at(value):
    """Require a traceable, timezone-aware decision timestamp."""
    if not isinstance(value, str) or not value.strip():
        return False
    try:
        parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError:
        return False
    return parsed.tzinfo is not None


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
        if not isinstance(decision.get("key"), str) or not decision["key"].strip():
            raise Error("DECISION_KEY_REQUIRED", decision_id)
        scope = decision.get("scope")
        if not isinstance(scope, dict) or not scope:
            raise Error("DECISION_SCOPE_REQUIRED", decision_id)
        if project_id is not None and scope.get("project") not in (None, project_id):
            raise Error("DECISION_SCOPE_MISMATCH", decision_id)
        if not isinstance(decision.get("evidence"), str) or not decision["evidence"].strip():
            raise Error("DECISION_EVIDENCE_REQUIRED", decision_id)
        if not _decided_at(decision.get("decided_at")):
            raise Error("DECISION_TIME_INVALID", decision_id)
        if not isinstance(decision.get("revision"), str) or not decision["revision"].strip():
            raise Error("DECISION_REVISION_REQUIRED", decision_id)
    return decisions


def decision_for(decisions, key, scope=None):
    """Return the latest revision of a user decision matching key and optional scope atoms."""
    if not isinstance(decisions, list):
        return None
    matches = [(index, d) for index, d in enumerate(decisions)
               if isinstance(d, dict) and d.get("key") == key
               and (not scope or all(d.get("scope", {}).get(k) == v for k, v in scope.items()))]
    if not matches:
        return None
    # The latest decision in time wins; source order resolves equal timestamps.
    def stamp(decision):
        try:
            return datetime.fromisoformat(str(decision.get("decided_at", "")).replace("Z", "+00:00")).timestamp()
        except (TypeError, ValueError):
            return float("-inf")
    return max(matches, key=lambda item: (stamp(item[1]), item[0]))[1]


def video_model_decision_problem(project_config, decisions):
    """Return a reason when project video_model lacks a live user decision record."""
    reference = (project_config.get("production_spec") or {}).get("video_model")
    if not isinstance(reference, dict):
        return "production_spec.video_model is missing"
    decision_id = reference.get("decision_id")
    if not isinstance(decision_id, str) or not decision_id.strip():
        return "production_spec.video_model.decision_id is required"
    if not isinstance(decisions, list):
        return "a state.decisions record is required"
    matches = [decision for decision in decisions
               if isinstance(decision, dict) and decision.get("decision_id") == decision_id]
    if len(matches) != 1:
        return "production_spec.video_model.decision_id does not resolve exactly once"
    decision = matches[0]
    if decision.get("key") != "video_model":
        return "the referenced decision is not a video_model decision"
    if decision.get("source") != "user":
        return "the video_model decision source must be user"
    expected = {"model_key": reference.get("model_key"), "source": reference.get("source")}
    if decision.get("value") != expected:
        return "the video_model decision value does not match production_spec.video_model"
    project_id = project_config.get("production_project_id")
    if decision.get("scope", {}).get("project") != project_id:
        return "the video_model decision scope does not match the production project"
    # A later same-key decision replaces or withdraws the referenced one. A
    # withdrawal is represented by a decision value outside the allowed shape
    # (for example null). Continue to require the latest record to be the one
    # explicitly referenced by the project configuration.
    latest = decision_for(decisions, "video_model", {"project": project_id})
    if latest is None or latest.get("decision_id") != decision_id:
        return "the referenced video_model decision, not the latest project decision, is configured"
    return None


def require_video_model_decision(project_config, decisions):
    """Fail closed when the project model is not bound to a live user decision."""
    problem = video_model_decision_problem(project_config, decisions)
    if problem is not None:
        raise Error("NEEDS_DECISION", "video_model: " + problem)
    return decisions
