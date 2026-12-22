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


def phase_scope(config, state, phase, workline=None):
    """Use the consuming phase's revision, never the decision's own revision."""
    records = [p for p in state.get("phases", []) if p.get("phase") == phase]
    record = records[0] if len(records) == 1 else {}
    return {"project": config["production_project_id"], "phase": phase,
            "workline": workline or config.get("scope", {}).get("workline") or state.get("workline"),
            "revision": record.get("revision")}


def _required_axes(key):
    if key == "storyboard_artifact":
        return {"project", "phase", "workline"}
    if key.startswith("reopen_"):
        return {"project", "phase"}
    return {"project"}


def _covers(key, recorded, target):
    # A phase-wide check has no object authority. Never discard an unfamiliar
    # restriction, or treat two missing/empty values as a positive match.
    return (isinstance(recorded, dict) and _required_axes(key) <= recorded.keys()
            and all(isinstance(value, str) and value.strip() and target.get(axis) == value
                    for axis, value in recorded.items()))


def decision_for(decisions, key, scope):
    """Resolve within each applicable domain before comparing overlapping grants."""
    latest = {}
    for item in validate_decisions(decisions):
        if item.get("key") != key or not _covers(key, item.get("scope"), scope):
            continue
        domain = frozenset(item["scope"].items())
        when = datetime.fromisoformat(item["decided_at"].replace("Z", "+00:00"))
        if domain not in latest or when > latest[domain][0]:
            latest[domain] = (when, [item])
        elif when == latest[domain][0]:
            latest[domain][1].append(item)
    # Never break a tie using the input array order or an arbitrary decision ID.
    if not latest or any(len(group) != 1 for _, group in latest.values()):
        return None
    current = [group[0] for _, group in latest.values()]
    if any(item["value"] != current[0]["value"] for item in current):
        return None  # A conflicting local decision or withdrawal needs resolution.
    newest = max(when for when, _ in latest.values())
    winners = [group[0] for when, group in latest.values() if when == newest]
    # Same-value overlapping scopes can reuse the most specific applicable record.
    most_specific = [d for d in winners if all(other["scope"].keys() <= d["scope"].keys()
                                              for other in winners)]
    return most_specific[0] if len(most_specific) == 1 else None


def standalone_storyboard_scope(decisions):
    """A no-config, read-only resource request can name one unambiguous domain."""
    scopes = [d["scope"] for d in decisions if d["key"] == "storyboard_artifact"
              and d["scope"].get("phase") == "P11"]
    if not scopes or any(scope != scopes[0] for scope in scopes):
        return {}
    return {k: scopes[0].get(k) for k in ("project", "phase", "workline")}


def video_model_decision_problem(project_config, decisions, *, workline=None, state=None):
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
    target = phase_scope(project_config, state or {}, "P12", workline)
    latest = decision_for(decisions, "video_model", target)
    if latest is None or latest.get("decision_id") != decision_id:
        return "the referenced video_model decision, not the latest project decision, is configured"
    return None


def require_video_model_decision(project_config, decisions, *, workline=None, state=None):
    """Fail closed when the project model is not bound to a live user decision."""
    problem = video_model_decision_problem(project_config, decisions, workline=workline, state=state)
    if problem is not None:
        raise Error("NEEDS_DECISION", "video_model: " + problem)
    return decisions
