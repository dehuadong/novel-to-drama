"""Frozen phase checks shared by the two locked state writers."""
from production_state import Error
from production_decisions import decision_for, project_readiness


def _reject(reason, evidence):
    raise Error("ACCEPTED_STATE_CHANGED", reason, diagnostic={
        "code": "ACCEPTED_STATE_CHANGED", "field": "phases",
        "actual": evidence, "limit": "separate authorized reopen before revision",
        "reason": reason, "evidence": evidence,
    })


def _check_reopen(old, new, frozen):
    after = {p["phase"]: p for p in new["phases"]}
    previous = {d["decision_id"]: d for d in old.get("decisions", [])}
    decisions = new.get("decisions", [])
    current = {d["decision_id"]: d for d in decisions}
    # Removing an earlier withdrawal or consumed grant must not make its ID reusable.
    for key, record in previous.items():
        if record["key"].startswith("reopen_") and current.get(key) != record:
            _reject("retain reopen history and append any withdrawal", {"decision_id": key})
    reopened = []
    for phase, before in frozen.items():
        target = after.get(phase)
        if target == before:
            continue
        scope = {"project": old["production_project_id"], "phase": phase,
                 "workline": old.get("workline"), "revision": before.get("revision")}
        grant = decision_for(decisions, "reopen_" + phase, scope)
        if (not target or target.get("lifecycle") == "accepted" or not grant
                or grant["decision_id"] in previous or grant["source"] != "user"
                or any(scope[axis] and grant["scope"].get(axis) != scope[axis]
                       for axis in ("workline", "revision"))
                or grant["value"] != {"phase": phase, "from": before, "to": target}):
            _reject("explicit user reopen decision required for " + phase, scope)
        reopened.append(phase)
    return sorted(reopened)


def _check_write_authority(data, old, state, phase, line):
    # Re-evaluate current decisions even after a successful earlier reopen.
    readiness = project_readiness(data, state, phase, line)
    if readiness["missing"]:
        _reject("current scope and authorization required for " + phase, readiness["scope"])
    key = "reopen_" + phase
    decisions = state.get("decisions", [])
    # Repeated reopen cycles may have different from/to states. Only the
    # latest live decision in the original domain authorizes this write.
    for record in old.get("decisions", []):
        if record["key"] != key:
            continue
        value = record["value"]
        if not isinstance(value, dict) or not isinstance(value.get("from"), dict):
            continue
        scope = dict(readiness["scope"], revision=value["from"].get("revision"))
        if any(scope.get(axis) != expected for axis, expected in record["scope"].items()):
            continue
        grant = decision_for(decisions, key, scope)
        if (not grant or not isinstance(grant["value"], dict)
                or grant["value"].get("phase") != phase
                or not isinstance(grant["value"].get("from"), dict)
                or not isinstance(grant["value"].get("to"), dict)):
            _reject("reopen authorization withdrawn or unresolved for " + phase, scope)


def plan_change(old, new, *, data=None, old_config=None, candidate_config=None):
    """Compare two validated snapshots. Call under the project lock, also for previews."""
    frozen = {p["phase"]: p for p in old["phases"] if p["lifecycle"] == "accepted"}
    has_history = any(d["key"].startswith("reopen_") for d in old.get("decisions", []))
    if frozen or has_history:
        for field in ("production_project_id", "workline", "range", "script_input"):
            if old.get(field) != new.get(field):
                _reject("frozen project scope changed: " + field, {"field": field})
    reopened = _check_reopen(old, new, frozen)
    plan = {"reopened": reopened, "changed": [], "affected": []}
    if old.get("artifacts") == new.get("artifacts"):
        return plan

    def index(state):
        return {(a["workline"], a["artifact_id"]): a for a in state.get("artifacts", [])}

    before, after = index(old), index(new)
    changed = {key for key in before.keys() | after.keys() if before.get(key) != after.get(key)}
    if not changed:
        return plan
    for key in sorted(changed):
        plan["changed"].append({"workline": key[0], "artifact_id": key[1],
                                "from": before.get(key, {}).get("revision"),
                                "to": after.get(key, {}).get("revision")})

    if not frozen and not has_history:
        return plan

    # A phase flag covers its governed line(s), including additions to that scope.
    # Evaluate both snapshots so a removed edge cannot hide an old consumer.
    from production_project import publication_impact
    if not old_config or not candidate_config:
        _reject("registered snapshots required for revision review", plan)
    affected = publication_impact(old_config, old, candidate_config, new, changed)
    blocked = set()
    for key in sorted(affected):
        for snapshot in (before, after):
            item = snapshot.get(key)
            if not item:
                continue
            phase = item["phase_anchor"].removeprefix("N2D-")
            if phase in frozen and old.get("workline") in (None, key[0]):
                blocked.add(phase)
        plan["affected"].append({"workline": key[0], "artifact_id": key[1]})
    if blocked or reopened:
        phases = sorted(blocked.union(reopened))
        delta = ", ".join(f"{d['workline']}/{d['artifact_id']} {d['from']} -> {d['to']}"
                          for d in plan["changed"])
        _reject(f"reopen {', '.join(phases)} separately before publishing: {delta}",
                dict(plan, protected_phases=phases))
    for phase, line in sorted({(after[k]["phase_anchor"].removeprefix("N2D-"), k[0])
                               for k in changed if k in after}):
        _check_write_authority(data, old, new, phase, line)
    return plan
