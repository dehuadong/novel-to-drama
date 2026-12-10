"""Explicit production workflow state and artifact registration operations.

This module records user-authorized state changes; it never advances phases automatically.
"""
import hashlib
import json
import os
import re
import tempfile
from datetime import datetime, timezone
from pathlib import Path

from n2d_core import ConfigError, inside, load_config, read_json, select_part

TASK_STATES = {
    "pending", "in_progress", "suspended", "blocked", "ready_for_review",
    "awaiting_user_confirmation", "completed", "cancelled",
}
PHASE_HANDOFF_STATES = {"awaiting_user_confirmation", "accepted", "changes_requested", "not_applicable"}
PHASES = {f"P{i}" for i in range(10, 15)}
ARTIFACT_KIND_PATTERN = re.compile(r"[a-z][a-z0-9_]{1,63}")


def _state_target(config):
    data, root = load_config(config)
    part = select_part(data, "production")
    target = inside(root, part["state_path"])
    state = read_json(target)
    if state.get("project_id") != data["project_id"] or state.get("part") != "production":
        raise ConfigError("STATE_SCOPE_MISMATCH", str(target))
    if not isinstance(state.get("artifacts", []), list):
        raise ConfigError("INVALID_ARTIFACT_REGISTRY", str(target))
    return data, root, target, state


def _workflow(state):
    value = state.setdefault("workflow", {})
    if not isinstance(value, dict):
        raise ConfigError("INVALID_WORKFLOW_STATE", "workflow must be an object")
    value.setdefault("tasks", {})
    value.setdefault("suspensions", [])
    value.setdefault("phase_handoffs", {})
    if not isinstance(value["tasks"], dict) or not isinstance(value["suspensions"], list) or not isinstance(value["phase_handoffs"], dict):
        raise ConfigError("INVALID_WORKFLOW_STATE", "invalid tasks, suspensions, or phase_handoffs")
    return value


def _write_state(target, state, original_digest):
    raw = json.dumps(state, ensure_ascii=False, indent=2) + "\n"
    lock_key = hashlib.sha256(os.fsencode(target.resolve())).hexdigest()
    lock = Path(tempfile.gettempdir()) / ("n2d-state-" + lock_key + ".lock")
    try:
        stream = lock.open("x", encoding="utf-8")
    except FileExistsError as exc:
        raise ConfigError("STATE_LOCKED", str(target)) from exc
    temporary = None
    try:
        with stream:
            stream.write(json.dumps({"path": str(target.resolve())}))
            stream.flush()
            os.fsync(stream.fileno())
        current = target.read_bytes()
        if hashlib.sha256(current).hexdigest() != original_digest:
            raise ConfigError("STATE_CHANGED", str(target))
        with tempfile.NamedTemporaryFile(mode="w", encoding="utf-8", dir=target.parent,
                                         delete=False) as output:
            temporary = Path(output.name)
            output.write(raw)
            output.flush()
            os.fsync(output.fileno())
        if hashlib.sha256(target.read_bytes()).hexdigest() != original_digest:
            raise ConfigError("STATE_CHANGED", str(target))
        os.replace(temporary, target)
        temporary = None
    finally:
        if temporary is not None:
            temporary.unlink(missing_ok=True)
        lock.unlink(missing_ok=True)


def _mutate(config, callback):
    _, root, target, state = _state_target(config)
    original_digest = hashlib.sha256(target.read_bytes()).hexdigest()
    result = callback(state, root)
    _write_state(target, state, original_digest)
    return {"state_path": str(target), "result": result, "workflow": state.get("workflow", {})}


def _task_id(value):
    if not isinstance(value, str) or not re.fullmatch(r"N2D-P1[0-4]-T[0-9]{2}", value):
        raise ConfigError("INVALID_TASK_ID", str(value))
    from n2d_resources import ROOT, index
    entries = index(ROOT, "task-definitions.json", "tasks")
    if value not in entries:
        raise ConfigError("TASK_NOT_FOUND", value)
    return value


def _phase(value):
    if value not in PHASES:
        raise ConfigError("INVALID_PHASE", str(value))
    return value


def _scope(state, workline=None, range_id=None):
    workline = workline or state.get("workline") or "default"
    range_id = range_id or state.get("range") or "default"
    if not isinstance(workline, str) or not workline.strip() or not isinstance(range_id, str) or not range_id.strip():
        raise ConfigError("INVALID_WORKFLOW_SCOPE", str((workline, range_id)))
    return {"workline": workline, "range": range_id}


def _task_key(task_id, scope):
    return f"{task_id}::{scope['workline']}::{scope['range']}"


def _handoff_key(phase, scope):
    return f"{phase}::{scope['workline']}::{scope['range']}"


def _phase_task_ids(phase):
    from n2d_resources import ROOT, index
    entries = index(ROOT, "task-definitions.json", "tasks")
    selected = sorted(task_id for task_id, entry in entries.items() if entry.get("phase") == phase)
    if not selected:
        raise ConfigError("PHASE_TASK_REGISTRY_EMPTY", phase)
    return selected


def set_task_status(config, task_id, status, note=None, workline=None, range_id=None):
    task_id = _task_id(task_id)
    if status not in TASK_STATES or status == "suspended":
        raise ConfigError("INVALID_TASK_STATUS", str(status))
    if status == "cancelled" and (not isinstance(note, str) or not note.strip()):
        raise ConfigError("CANCELLATION_REASON_REQUIRED", task_id)
    def apply(state, _root):
        workflow = _workflow(state)
        scope = _scope(state, workline, range_id)
        key = _task_key(task_id, scope)
        item = workflow["tasks"].setdefault(key, {"task_id": task_id, **scope})
        item["workline"] = scope["workline"]
        item["range"] = scope["range"]
        previous = item.get("status", "pending")
        if previous == "suspended":
            raise ConfigError("TASK_RESUME_REQUIRED", task_id)
        item["status"] = status
        item["updated_at"] = datetime.now(timezone.utc).isoformat()
        if note is not None:
            item["note"] = str(note)
        return {"task_id": task_id, **scope, "previous_status": previous, "status": status}
    return _mutate(config, apply)


def suspend_task(config, task_id, by_task, reason, resume_condition, resume_locator,
                 workline=None, range_id=None, recovery_refs=None, require_local_confirmation=False, recovery_workline=None, recovery_range=None):
    task_id, by_task = _task_id(task_id), _task_id(by_task)
    if task_id == by_task:
        raise ConfigError("INVALID_SUSPENSION", "A task cannot suspend itself")
    if not all(isinstance(v, str) and v.strip() for v in (reason, resume_condition, resume_locator)):
        raise ConfigError("MISSING_FIELD", "reason, resume_condition and resume_locator are required")
    def apply(state, _root):
        workflow = _workflow(state)
        scope = _scope(state, workline, range_id)
        recovery_scope = _scope(state, recovery_workline or scope["workline"], recovery_range or scope["range"])
        key = _task_key(task_id, scope)
        tasks = workflow["tasks"]
        current = tasks.setdefault(key, {"task_id": task_id, **scope, "status": "in_progress"})
        if current.get("status") not in ("in_progress", "blocked", "ready_for_review"):
            raise ConfigError("TASK_NOT_SUSPENDABLE", f"{task_id}: {current.get('status')}")
        if any(item.get("task_id") == task_id and item.get("status") == "open"
               and item.get("workline") == scope["workline"] and item.get("range") == scope["range"]
               for item in workflow["suspensions"]):
            raise ConfigError("TASK_ALREADY_SUSPENDED", task_id)
        # Follow open recovery links across actual task scopes.
        links = {_task_key(item["task_id"], item): _task_key(item["by_task"], item.get("recovery_scope", item))
                 for item in workflow["suspensions"] if item.get("status") == "open"}
        cursor, visited = _task_key(by_task, recovery_scope), {key}
        while True:
            if cursor in visited:
                raise ConfigError("RECOVERY_TASK_CYCLE", cursor)
            visited.add(cursor)
            if cursor not in links:
                break
            cursor = links[cursor]
        sequence = 1 + sum(item.get("task_id") == task_id and item.get("workline") == scope["workline"]
                           and item.get("range") == scope["range"] for item in workflow["suspensions"])
        suspension_id = f"{task_id}::{scope['workline']}::{scope['range']}::S{sequence:02d}"
        if recovery_refs is not None and (not isinstance(recovery_refs, list)
                or not recovery_refs or any(not isinstance(v, str) or not v.strip() for v in recovery_refs)):
            raise ConfigError("INVALID_RECOVERY_REFS", task_id)
        if require_local_confirmation and not recovery_refs:
            raise ConfigError("RECOVERY_TARGETS_REQUIRED", task_id)
        if recovery_scope != scope:
            if not recovery_refs:
                raise ConfigError("RECOVERY_TARGETS_REQUIRED", task_id)
            registered = {a["artifact_id"]: a for a in state.get("artifacts", [])}
            for aid in recovery_refs:
                artifact = registered.get(aid, {})
                if (artifact.get("owner_task") != by_task
                        or artifact.get("workline") != recovery_scope["workline"]
                        or artifact.get("range") != recovery_scope["range"]
                        or (scope["workline"] != recovery_scope["workline"]
                            and scope["workline"] not in artifact.get("shared_with", []))
                        or (scope["range"] != recovery_scope["range"]
                            and scope["range"] not in artifact.get("shared_with_ranges", [])
                            and recovery_scope["range"] != "all")):
                    raise ConfigError("RECOVERY_TARGET_NOT_SHARED_IN_SCOPE", aid)
        recovery_artifacts = [
            {"artifact_id": a["artifact_id"], "revision": a.get("revision"), "sha256": a.get("sha256")}
            for a in state.get("artifacts", [])
            if a.get("owner_task") == by_task and a.get("workline") == recovery_scope["workline"]
            and a.get("range") == recovery_scope["range"]
            and (recovery_refs is None or a["artifact_id"] in recovery_refs)
        ]
        current["status"] = "suspended"
        current["suspension_id"] = suspension_id
        current["resume_locator"] = resume_locator
        current["updated_at"] = datetime.now(timezone.utc).isoformat()
        workflow["suspensions"].append({
            "suspension_id": suspension_id, "task_id": task_id, "by_task": by_task,
            "reason": reason, "resume_condition": resume_condition,
            "resume_locator": resume_locator, "recovery_baseline": recovery_artifacts, "recovery_refs": recovery_refs, "require_local_confirmation": require_local_confirmation, "recovery_scope": recovery_scope, **scope, "status": "open",
            "created_at": datetime.now(timezone.utc).isoformat()
        })
        return {"suspension_id": suspension_id, "task_id": task_id, "by_task": by_task,
                **scope, "status": "suspended"}
    return _mutate(config, apply)


def confirm_recovery_artifacts(config, task_id, note, workline=None, range_id=None, review_only=False):
    task_id = _task_id(task_id)
    if not isinstance(note, str) or not note.strip():
        raise ConfigError("MISSING_FIELD", "professional review or explicit user confirmation note is required")
    def apply(state, root):
        scope = _scope(state, workline, range_id)
        workflow = _workflow(state)
        items = [s for s in workflow["suspensions"] if s.get("task_id") == task_id
                 and s.get("status") == "open" and s.get("workline") == scope["workline"]
                 and s.get("range") == scope["range"]]
        if len(items) != 1 or not items[0].get("recovery_refs"):
            raise ConfigError("RECOVERY_TARGETS_REQUIRED", task_id)
        item = items[0]
        recovery_scope = item.get("recovery_scope", scope)
        recovery_task = workflow["tasks"].get(_task_key(item["by_task"], recovery_scope), {})
        if recovery_task.get("status") != "completed":
            raise ConfigError("RECOVERY_TASK_NOT_COMPLETED", item["by_task"])
        if recovery_task.get("updated_at", "") < item["created_at"]:
            raise ConfigError("RECOVERY_TASK_COMPLETION_STALE", item["by_task"])
        registered = {a["artifact_id"]: a for a in state.get("artifacts", [])}
        versions = []
        for aid in item["recovery_refs"]:
            artifact = registered.get(aid, {})
            if (artifact.get("owner_task") != item["by_task"] or artifact.get("workline") != recovery_scope["workline"]
                    or artifact.get("range") != recovery_scope["range"]):
                raise ConfigError("RECOVERY_TARGET_NOT_REGISTERED_IN_SCOPE", aid)
            if recovery_scope != scope and (
                    (scope["workline"] != recovery_scope["workline"]
                     and scope["workline"] not in artifact.get("shared_with", []))
                    or (scope["range"] != recovery_scope["range"]
                        and scope["range"] not in artifact.get("shared_with_ranges", [])
                        and recovery_scope["range"] != "all")):
                raise ConfigError("RECOVERY_TARGET_NOT_SHARED_IN_SCOPE", aid)
            target = inside(root, artifact["path"])
            if not target.is_file() or hashlib.sha256(target.read_bytes()).hexdigest() != artifact.get("sha256"):
                raise ConfigError("RECOVERY_ARTIFACT_CONTENT_MISMATCH", aid)
            versions.append({"artifact_id": aid, "revision": artifact["revision"], "sha256": artifact["sha256"]})
        evidence_key = "professional_review" if review_only else "local_confirmation"
        item[evidence_key] = {"versions": versions, "note": note,
                              "confirmed_at": datetime.now(timezone.utc).isoformat()}
        return {"task_id": task_id, **scope, evidence_key: item[evidence_key]}
    return _mutate(config, apply)


def resume_task(config, task_id, condition_met=False, note=None, workline=None, range_id=None):
    task_id = _task_id(task_id)
    if condition_met is not True:
        raise ConfigError("RESUME_CONDITION_NOT_CONFIRMED", task_id)
    def apply(state, _root):
        workflow = _workflow(state)
        scope = _scope(state, workline, range_id)
        key = _task_key(task_id, scope)
        open_items = [item for item in workflow["suspensions"]
                      if item.get("task_id") == task_id and item.get("status") == "open"
                      and item.get("workline") == scope["workline"] and item.get("range") == scope["range"]]
        if len(open_items) != 1:
            raise ConfigError("SUSPENSION_NOT_FOUND_OR_AMBIGUOUS", task_id)
        item = open_items[0]
        task = workflow["tasks"].get(key, {})
        if task.get("status") != "suspended" or task.get("suspension_id") != item["suspension_id"]:
            raise ConfigError("TASK_RESUME_STATE_MISMATCH", task_id)
        recovery_scope = item.get("recovery_scope", scope)
        recovery_task = workflow["tasks"].get(_task_key(item["by_task"], recovery_scope), {})
        if recovery_task.get("status") != "completed":
            raise ConfigError("RECOVERY_TASK_NOT_COMPLETED", item["by_task"])
        if recovery_task.get("updated_at", "") < item["created_at"]:
            raise ConfigError("RECOVERY_TASK_COMPLETION_STALE", item["by_task"])
        registered = {a["artifact_id"]: a for a in state.get("artifacts", [])}
        baselines = {a["artifact_id"]: a for a in item.get("recovery_baseline", [])}
        for aid in baselines:
            if aid not in registered:
                raise ConfigError("RECOVERY_ARTIFACT_MISSING", aid)
        targets = item.get("recovery_refs")
        if targets is not None:
            for aid in targets:
                artifact = registered.get(aid, {})
                if (artifact.get("owner_task") != item["by_task"]
                        or artifact.get("workline") != recovery_scope["workline"]
                        or artifact.get("range") != recovery_scope["range"]):
                    raise ConfigError("RECOVERY_TARGET_NOT_REGISTERED_IN_SCOPE", aid)
        for aid, artifact in registered.items():
            if targets is not None and aid not in targets:
                continue
            if (artifact.get("owner_task") != item["by_task"]
                    or artifact.get("workline") != recovery_scope["workline"]
                    or artifact.get("range") != recovery_scope["range"]):
                continue
            if recovery_scope != scope and (
                    (scope["workline"] != recovery_scope["workline"]
                     and scope["workline"] not in artifact.get("shared_with", []))
                    or (scope["range"] != recovery_scope["range"]
                        and scope["range"] not in artifact.get("shared_with_ranges", [])
                        and recovery_scope["range"] != "all")):
                raise ConfigError("RECOVERY_TARGET_NOT_SHARED_IN_SCOPE", aid)
            target = inside(_root, artifact["path"])
            if not target.is_file() or hashlib.sha256(target.read_bytes()).hexdigest() != artifact.get("sha256"):
                raise ConfigError("RECOVERY_ARTIFACT_CONTENT_MISMATCH", aid)
            if item.get("require_local_confirmation"):
                evidence = {"artifact_id": aid, "revision": artifact.get("revision"), "sha256": artifact.get("sha256")}
                if evidence not in item.get("local_confirmation", {}).get("versions", []):
                    raise ConfigError("RECOVERY_LOCAL_CONFIRMATION_REQUIRED", aid)
            baseline = baselines.get(aid, {})
            if (artifact.get("revision"), artifact.get("sha256")) != (baseline.get("revision"), baseline.get("sha256")):
                evidence = {"artifact_id": aid, "revision": artifact.get("revision"), "sha256": artifact.get("sha256")}
                local_versions = item.get("local_confirmation", {}).get("versions", [])
                review_versions = item.get("professional_review", {}).get("versions", [])
                if artifact.get("status") != "accepted" and evidence not in local_versions and evidence not in review_versions:
                    raise ConfigError("RECOVERY_ARTIFACT_NOT_ACCEPTED", aid)
        item["status"] = "resumed"
        item["resumed_at"] = datetime.now(timezone.utc).isoformat()
        if note:
            item["resume_note"] = note
        task["status"] = "in_progress"
        task["updated_at"] = datetime.now(timezone.utc).isoformat()
        task.pop("suspension_id", None)
        return {"suspension_id": item["suspension_id"], "task_id": task_id, **scope,
                "resume_locator": item["resume_locator"], "status": "in_progress", "resumed": True}
    return _mutate(config, apply)


def _validate_p12_handoff(config, scope, artifact_refs, registered):
    """Require indexed P12 generation segments to resolve their exact P10/P11/P12 inputs."""
    required_kinds = {"generation_segments", "reference_plan"}
    selected = []
    for artifact_ref in artifact_refs:
        item = registered.get(artifact_ref)
        if item is None or item.get("owner_phase") != "P12":
            raise ConfigError("P12_HANDOFF_ARTIFACT_OWNER_MISMATCH", artifact_ref)
        expected_task = {"generation_segments": "N2D-P12-T03",
                         "reference_plan": "N2D-P12-T02"}.get(item.get("kind"))
        if expected_task is None or item.get("owner_task") != expected_task:
            raise ConfigError("P12_HANDOFF_ARTIFACT_KIND_OR_TASK_INVALID", artifact_ref)
        selected.append(item)
    kinds = {item.get("kind") for item in selected}
    if not required_kinds.issubset(kinds):
        raise ConfigError("P12_HANDOFF_ARTIFACT_KINDS_REQUIRED",
                          ", ".join(sorted(required_kinds - kinds)))
    from n2d_project import records
    from n2d_video import validate_segment_sources
    _, _, indexed, index_diagnostics = records(config, scope["workline"], scope["range"])
    selected_ids = {item["artifact_id"] for item in selected}
    segments = [row for row in indexed
                if row.get("kind") == "generation_segment"
                and row.get("source_locator", {}).get("artifact_id") in selected_ids]
    if not segments:
        raise ConfigError("P12_HANDOFF_GENERATION_SEGMENTS_EMPTY",
                          "No indexed generation_segment records found in the submitted P12 artifacts")
    for item in selected:
        expected_kind = "generation_segment" if item["kind"] == "generation_segments" else "reference_plan"
        if not any(row.get("kind") == expected_kind and
                   row.get("source_locator", {}).get("artifact_id") == item["artifact_id"] for row in indexed):
            raise ConfigError("P12_HANDOFF_ARTIFACT_RECORDS_EMPTY", item["artifact_id"])
    plan_ids = {item["artifact_id"] for item in selected if item["kind"] == "reference_plan"}
    results = []
    for row in segments:
        plan_ref = row.get("payload", {}).get("segment", {}).get("reference_plan_ref", {})
        if not isinstance(plan_ref, dict) or plan_ref.get("artifact_id") not in plan_ids:
            raise ConfigError("P12_HANDOFF_REFERENCE_PLAN_NOT_SUBMITTED", row["id"])
        result = validate_segment_sources(row.get("payload"), indexed, index_diagnostics)
        results.append({"segment_id": row.get("id"), "status": result["status"],
                        "diagnostics": result["diagnostics"], "coverage": result["coverage"]})
        if result["status"] != "OK":
            codes = sorted({item.get("code", "UNKNOWN") for item in result["diagnostics"]})
            raise ConfigError("P12_HANDOFF_SOURCE_VALIDATION_FAILED",
                              row.get("id") + ": " + ", ".join(codes))
    return {"status": "OK", "segments": results, "segment_count": len(segments),
            "artifact_kinds": sorted(kinds)}


def _validate_p12_prerequisite(config, state, scope):
    """P13 can start only after the same scoped P12 handoff was explicitly accepted."""
    workflow = _workflow(state)
    handoff = workflow["phase_handoffs"].get(_handoff_key("P12", scope))
    if not isinstance(handoff, dict) or handoff.get("status") != "accepted":
        raise ConfigError("P13_UPSTREAM_P12_NOT_ACCEPTED", "P12 must be accepted before P13")
    root = load_config(config)[1]
    report = inside(root, handoff.get("report_path"))
    if not report.is_file() or hashlib.sha256(report.read_bytes()).hexdigest() != handoff.get("report_sha256"):
        raise ConfigError("P13_UPSTREAM_P12_REPORT_CHANGED", "P12 handoff report")
    refs = handoff.get("artifact_refs", [])
    versions = {item.get("artifact_id"): item for item in handoff.get("artifact_versions", [])
                if isinstance(item, dict)}
    registered = {item.get("artifact_id"): item for item in state.get("artifacts", [])
                  if isinstance(item, dict) and item.get("artifact_id")}
    if not isinstance(refs, list) or not refs or len(versions) != len(refs):
        raise ConfigError("P13_UPSTREAM_P12_ARTIFACTS_INVALID", "P12 handoff artifacts")
    for artifact_ref in refs:
        item, expected = registered.get(artifact_ref), versions.get(artifact_ref)
        if item is None or expected is None or item.get("owner_phase") != "P12" or item.get("status") != "accepted":
            raise ConfigError("P13_UPSTREAM_P12_ARTIFACT_INVALID", artifact_ref)
        path = inside(root, item.get("path"))
        if (item.get("revision") != expected.get("revision") or not path.is_file()
                or hashlib.sha256(path.read_bytes()).hexdigest() != expected.get("sha256")):
            raise ConfigError("P13_UPSTREAM_P12_ARTIFACT_CHANGED", artifact_ref)
    _validate_p12_handoff(config, scope, refs, registered)
    return {"status": "accepted", "artifact_count": len(refs)}


def _validate_p13_handoff(config, scope, artifact_refs, registered):
    """Validate P13-owned audio records and their explicit P12 sound links."""
    selected = []
    allowed_tasks = {"N2D-P13-T01", "N2D-P13-T02", "N2D-P13-T03", "N2D-P13-T04"}
    for artifact_ref in artifact_refs:
        item = registered.get(artifact_ref)
        if item is None or item.get("owner_phase") != "P13":
            raise ConfigError("P13_HANDOFF_ARTIFACT_OWNER_MISMATCH", artifact_ref)
        if item.get("kind") != "audio_editing_plan" or item.get("owner_task") not in allowed_tasks:
            raise ConfigError("P13_HANDOFF_ARTIFACT_KIND_OR_TASK_INVALID", artifact_ref)
        if item.get("workline") != scope["workline"] or item.get("range") != scope["range"]:
            raise ConfigError("P13_HANDOFF_ARTIFACT_SCOPE_MISMATCH", artifact_ref)
        selected.append(item)
    if not selected:
        raise ConfigError("P13_HANDOFF_ARTIFACTS_REQUIRED", "P13 acceptance requires audio_editing_plan artifacts")
    from n2d_project import records
    from n2d_audio import validate_audio_sources, KINDS
    data, _, indexed, index_diagnostics = records(config, scope["workline"], scope["range"])
    selected_ids = {item["artifact_id"] for item in selected}
    relevant = [row for row in indexed if
                row.get("source_locator", {}).get("artifact_id") in selected_ids
                or row.get("kind") == "generation_segment"]
    audio_rows = [row for row in relevant if row.get("kind") in KINDS]
    if not audio_rows:
        raise ConfigError("P13_HANDOFF_AUDIO_RECORDS_EMPTY",
                          "No indexed P13 voice/audio/edit records found in the submitted artifacts")
    for item in selected:
        if not any(row.get("source_locator", {}).get("artifact_id") == item["artifact_id"] for row in audio_rows):
            raise ConfigError("P13_HANDOFF_ARTIFACT_RECORDS_EMPTY", item["artifact_id"])
    payload = {"schema_version": 1,
               "scope": {"project": data["project_id"], "workline": scope["workline"]},
               "records": audio_rows}
    result = validate_audio_sources(payload, relevant, index_diagnostics)
    if result["status"] != "OK":
        codes = sorted({item.get("code", "UNKNOWN") for item in result["diagnostics"]})
        raise ConfigError("P13_HANDOFF_SOURCE_VALIDATION_FAILED", ", ".join(codes))
    return {"status": "OK", "coverage": result["coverage"],
            "artifact_ids": sorted(selected_ids),
            "p12_source_ids": sorted(row.get("id", "") for row in result.get("p12_sources", []))}


def _validate_p14_upstream_handoffs(config, state, scope):
    """Require accepted P10/P11/P12 and accepted-or-explicitly-skipped P13 inputs."""
    workflow = _workflow(state)
    registered = {item.get("artifact_id"): item for item in state.get("artifacts", [])
                  if isinstance(item, dict) and item.get("artifact_id")}
    summaries = {}
    for upstream in ("P10", "P11", "P12", "P13"):
        handoff = workflow["phase_handoffs"].get(_handoff_key(upstream, scope))
        allowed = {"accepted", "not_applicable"} if upstream == "P13" else {"accepted"}
        if not isinstance(handoff, dict) or handoff.get("status") not in allowed:
            raise ConfigError("P14_UPSTREAM_HANDOFF_NOT_ACCEPTED",
                              upstream + " must be accepted" +
                              (" or explicitly not_applicable" if upstream == "P13" else ""))
        report = inside(load_config(config)[1], handoff.get("report_path"))
        if not report.is_file() or hashlib.sha256(report.read_bytes()).hexdigest() != handoff.get("report_sha256"):
            raise ConfigError("P14_UPSTREAM_REPORT_CHANGED", upstream)
        refs = handoff.get("artifact_refs", [])
        if upstream == "P13" and handoff.get("status") == "not_applicable":
            if refs:
                raise ConfigError("P14_P13_NOT_APPLICABLE_HAS_ARTIFACTS", upstream)
            summaries[upstream] = {"status": "not_applicable", "artifact_count": 0}
            continue
        if not isinstance(refs, list) or not refs:
            raise ConfigError("P14_UPSTREAM_ARTIFACTS_REQUIRED", upstream)
        versions = {item.get("artifact_id"): item for item in handoff.get("artifact_versions", [])
                    if isinstance(item, dict)}
        if len(versions) != len(refs):
            raise ConfigError("P14_UPSTREAM_VERSION_RECORDS_INVALID", upstream)
        for artifact_ref in refs:
            item, expected = registered.get(artifact_ref), versions.get(artifact_ref)
            if item is None or expected is None or item.get("owner_phase") != upstream:
                raise ConfigError("P14_UPSTREAM_ARTIFACT_OWNER_INVALID", artifact_ref)
            if item.get("status") != "accepted" or item.get("revision") != expected.get("revision"):
                raise ConfigError("P14_UPSTREAM_ARTIFACT_STALE", artifact_ref)
            if item.get("workline") != scope["workline"] and scope["workline"] not in item.get("shared_with", []):
                raise ConfigError("P14_UPSTREAM_ARTIFACT_SCOPE_MISMATCH", artifact_ref)
            artifact_range = item.get("range")
            if (artifact_range != scope["range"]
                    and not (upstream == "P10" and artifact_range == "all")
                    and scope["range"] not in item.get("shared_with_ranges", [])):
                raise ConfigError("P14_UPSTREAM_ARTIFACT_RANGE_MISMATCH", artifact_ref)
            path = inside(load_config(config)[1], item.get("path"))
            if not path.is_file() or hashlib.sha256(path.read_bytes()).hexdigest() != expected.get("sha256"):
                raise ConfigError("P14_UPSTREAM_ARTIFACT_CHANGED", artifact_ref)
        if upstream == "P12":
            _validate_p12_handoff(config, scope, refs, registered)
        elif upstream == "P13":
            _validate_p13_handoff(config, scope, refs, registered)
        summaries[upstream] = {"status": handoff["status"], "artifact_count": len(refs)}
    return summaries


def _validate_p14_packages(config, state, scope, refs, registered):
    """Validate the registered package request against current accepted sources."""
    from n2d_package import resolve_project_package, validate_package, apply_project_index_diagnostics
    root = load_config(config)[1]
    accepted = set()
    for phase in ("P10", "P11", "P12", "P13"):
        handoff = _workflow(state)["phase_handoffs"][_handoff_key(phase, scope)]
        if handoff["status"] == "accepted":
            accepted.update(handoff["artifact_refs"])
    script = load_config(config)[0].get("inputs", {}).get("script_ref", {})
    script_id = script.get("artifact_id", "script-input")
    from n2d_project import records
    _, _, rows, _ = records(config, scope["workline"], scope["range"])
    required_segments = {(r["source_locator"]["artifact_id"], r["id"]) for r in rows
                         if r["kind"] == "generation_segment"
                         and r["source_locator"]["artifact_id"] in accepted}
    delivered_segments = set()
    for artifact_id in refs:
        item = registered[artifact_id]
        if item["kind"] != "production_prompt_package":
            continue
        try:
            package = json.loads(inside(root, item["path"]).read_text(encoding="utf-8"))
        except (ValueError, OSError) as exc:
            raise ConfigError("P14_PACKAGE_REQUEST_INVALID", artifact_id) from exc
        if not isinstance(package, dict) or not isinstance(package.get("scope"), dict):
            raise ConfigError("P14_PACKAGE_REQUEST_INVALID", artifact_id)
        if package["scope"].get("range", scope["range"]) != scope["range"]:
            raise ConfigError("P14_PACKAGE_SCOPE_MISMATCH", artifact_id)
        resolve_project_package(package, config, scope["workline"], scope["range"])
        validation = apply_project_index_diagnostics(validate_package(package), package["project_index_diagnostics"])
        if validation["status"] != "OK":
            raise ConfigError("P14_PACKAGE_INCOMPLETE", artifact_id + ": " +
                              ", ".join(d["code"] for d in validation["diagnostics"]))
        for batch in package["ordered_batches"]:
            for entry in batch.get("artifact_refs", []):
                ref = entry["ref"]
                if ref["artifact_id"] not in accepted and not (
                        ref["artifact_id"] == script_id and not ref["scope"].get("workline")):
                    raise ConfigError("P14_PACKAGE_SOURCE_NOT_ACCEPTED", ref["artifact_id"])
                delivered_segments.add((ref["artifact_id"], ref.get("record_id")))
    missing_segments = required_segments - delivered_segments
    if missing_segments:
        raise ConfigError("P14_PACKAGE_SEGMENT_COVERAGE_INCOMPLETE",
                          ", ".join(a + "/" + r for a, r in sorted(missing_segments)))


def _validate_current_build_refs(config, scope, artifact_refs):
    """Reject known stale build references for selected artifacts only."""
    from n2d_project import records, build_graph
    data, _, rows, _ = records(config, scope["workline"], scope["range"])
    diagnostics = []
    graph = build_graph(rows, data["project_id"], diagnostics)
    selected = {(r["scope"]["workline"], r["id"]) for r in rows
                if r["source_locator"]["artifact_id"] in artifact_refs}
    pending = list(selected)
    while pending:
        for target in graph[pending.pop()]:
            if target not in selected:
                selected.add(target)
                pending.append(target)
    for diagnostic in diagnostics:
        if diagnostic["code"] in ("STALE_REFERENCE", "UNRESOLVED_REFERENCE", "REFERENCE_ARTIFACT_MISMATCH", "AMBIGUOUS_REFERENCE") and (
                diagnostic.get("workline"), diagnostic.get("id")) in selected:
            raise ConfigError("PHASE_BUILD_REFERENCE_STALE" if diagnostic["code"] == "STALE_REFERENCE"
                              else "PHASE_BUILD_REFERENCE_UNRESOLVED", diagnostic["id"])


def submit_phase(config, phase, report_path, artifact_refs=None, workline=None, range_id=None):
    phase = _phase(phase)
    if not isinstance(report_path, str) or not report_path.strip():
        raise ConfigError("MISSING_FIELD", "report_path")
    artifact_refs = artifact_refs or []
    if not isinstance(artifact_refs, list) or any(not isinstance(v, str) or not v.strip() for v in artifact_refs):
        raise ConfigError("INVALID_ARTIFACT_REFS", phase)
    if len(set(artifact_refs)) != len(artifact_refs):
        raise ConfigError("DUPLICATE_ARTIFACT_REFS", phase)
    if phase != "P13" and not artifact_refs:
        raise ConfigError("PHASE_ARTIFACTS_REQUIRED", phase)
    def apply(state, root):
        report = inside(root, report_path)
        if not report.is_file():
            raise ConfigError("PHASE_REPORT_NOT_FOUND", str(report))
        report_sha256 = hashlib.sha256(report.read_bytes()).hexdigest()
        workflow = _workflow(state)
        scope = _scope(state, workline, range_id)
        handoff_key = _handoff_key(phase, scope)
        existing = workflow["phase_handoffs"].get(handoff_key, {})
        task_refs = []
        if phase != "P13" or artifact_refs:
            task_refs = _phase_task_ids(phase)
            unfinished = [task_id for task_id in task_refs
                          if workflow["tasks"].get(_task_key(task_id, scope), {}).get("status")
                          not in ("completed", "cancelled")]
            if unfinished:
                raise ConfigError("PHASE_TASKS_INCOMPLETE", ", ".join(unfinished))
        registered = {item.get("artifact_id"): item for item in state.get("artifacts", [])
                      if isinstance(item, dict) and item.get("artifact_id")}
        artifact_versions = []
        for artifact_ref in artifact_refs:
            item = registered.get(artifact_ref)
            if item is None:
                raise ConfigError("PHASE_ARTIFACT_NOT_REGISTERED", artifact_ref)
            if item.get("owner_phase") != phase:
                raise ConfigError("PHASE_ARTIFACT_OWNER_MISMATCH", artifact_ref)
            if phase == "P10":
                if item.get("kind") not in ("asset_inventory", "asset_supplement"):
                    raise ConfigError("P10_HANDOFF_REQUIRES_ASSET_SOURCES", artifact_ref)
                if not isinstance(item.get("owner_task"), str) or not item["owner_task"].startswith("N2D-P10-"):
                    raise ConfigError("P10_ASSET_OWNER_TASK_REQUIRED", artifact_ref)
            active_workline = scope["workline"]
            if item.get("workline") != active_workline and active_workline not in item.get("shared_with", []):
                raise ConfigError("PHASE_ARTIFACT_SCOPE_MISMATCH", artifact_ref)
            if phase == "P10":
                artifact_range = item.get("range")
                if artifact_range != scope["range"] and artifact_range != "all" and scope["range"] not in item.get("shared_with_ranges", []):
                    raise ConfigError("P10_ASSET_RANGE_MISMATCH", artifact_ref)
            if phase == "P13" and (item.get("kind") != "audio_editing_plan"
                    or item.get("owner_task") not in {"N2D-P13-T01", "N2D-P13-T02", "N2D-P13-T03", "N2D-P13-T04"}
                    or item.get("range") != scope["range"]):
                raise ConfigError("P13_HANDOFF_ARTIFACT_SCOPE_MISMATCH", artifact_ref)
            if phase == "P14" and (
                    item.get("owner_task") not in {"N2D-P14-T01", "N2D-P14-T02", "N2D-P14-T03", "N2D-P14-T04", "N2D-P14-T05"}
                    or item.get("range") != scope["range"]):
                raise ConfigError("P14_HANDOFF_ARTIFACT_OWNER_OR_SCOPE_INVALID", artifact_ref)
            if phase == "P14" and item.get("kind") == "production_prompt_package" and item.get("owner_task") != "N2D-P14-T05":
                raise ConfigError("P14_HANDOFF_PACKAGE_OWNER_INVALID", artifact_ref)
            if not isinstance(item.get("revision"), str) or not item["revision"].strip():
                raise ConfigError("PHASE_ARTIFACT_REVISION_MISSING", artifact_ref)
            artifact_path = inside(root, item.get("path"))
            if not artifact_path.is_file():
                raise ConfigError("PHASE_ARTIFACT_FILE_MISSING", artifact_ref)
            artifact_versions.append({"artifact_id": artifact_ref, "revision": item["revision"],
                                      "sha256": hashlib.sha256(artifact_path.read_bytes()).hexdigest()})
            item["status"] = "ready_for_review"
        if phase == "P13" and artifact_refs:
            _validate_p12_prerequisite(config, state, scope)
            p13_validation = _validate_p13_handoff(config, scope, artifact_refs, registered)
        else:
            p13_validation = None
        if phase == "P13" and artifact_refs and any(
                registered.get(ref, {}).get("kind") != "audio_editing_plan" for ref in artifact_refs):
            raise ConfigError("P13_HANDOFF_REQUIRES_AUDIO_SOURCES", "P13 handoff accepts audio_editing_plan artifacts only")
        if phase == "P14":
            upstream_validation = _validate_p14_upstream_handoffs(config, state, scope)
            if not any(registered.get(ref, {}).get("kind") == "production_prompt_package"
                       and registered.get(ref, {}).get("owner_task") == "N2D-P14-T05"
                       for ref in artifact_refs):
                raise ConfigError("P14_HANDOFF_PACKAGE_REQUIRED",
                                  "P14 handoff requires a production_prompt_package owned by N2D-P14-T05")
            _validate_p14_packages(config, state, scope, artifact_refs, registered)
        else:
            upstream_validation = None
        p12_validation = _validate_p12_handoff(config, scope, artifact_refs, registered) if phase == "P12" else None
        if (existing.get("status") == "accepted"
                and existing.get("report_sha256") == report_sha256
                and existing.get("artifact_refs") == list(artifact_refs)
                and existing.get("artifact_versions") == artifact_versions):
            raise ConfigError("PHASE_ALREADY_ACCEPTED", phase)
        handoff = {"phase": phase, "status": "awaiting_user_confirmation", **scope,
                   "report_path": report_path, "report_sha256": report_sha256,
                   "artifact_refs": list(artifact_refs), "artifact_versions": artifact_versions,
                   **({"p12_source_validation": p12_validation} if p12_validation is not None else {}),
                   **({"p13_source_validation": p13_validation} if p13_validation is not None else {}),
                   **({"upstream_validation": upstream_validation} if upstream_validation is not None else {}),
                   "task_refs": task_refs,
                   "submitted_at": datetime.now(timezone.utc).isoformat()}
        history = list(existing.get("acceptance_history", []))
        if existing.get("status") in ("accepted", "not_applicable"):
            history.append({k: v for k, v in existing.items() if k != "acceptance_history"})
        if history:
            handoff["acceptance_history"] = history
        workflow["phase_handoffs"][handoff_key] = handoff
        return handoff
    return _mutate(config, apply)


def confirm_phase(config, phase, decision, note=None, workline=None, range_id=None):
    phase = _phase(phase)
    if decision not in ("accepted", "changes_requested", "not_applicable"):
        raise ConfigError("INVALID_PHASE_DECISION", str(decision))
    if decision == "not_applicable" and phase != "P13":
        raise ConfigError("PHASE_CANNOT_BE_SKIPPED", phase)
    if not isinstance(note, str) or not note.strip():
        raise ConfigError("MISSING_FIELD", "confirmation note is required")
    def apply(state, root):
        workflow = _workflow(state)
        scope = _scope(state, workline, range_id)
        handoff = workflow["phase_handoffs"].get(_handoff_key(phase, scope))
        if not isinstance(handoff, dict) or handoff.get("status") != "awaiting_user_confirmation":
            raise ConfigError("PHASE_NOT_AWAITING_CONFIRMATION", phase)
        refs = handoff.get("artifact_refs", [])
        task_refs = handoff.get("task_refs", [])
        for task_ref in task_refs:
            task = workflow["tasks"].get(_task_key(task_ref, scope), {})
            if task.get("status") not in ("completed", "cancelled"):
                raise ConfigError("PHASE_TASK_STATE_CHANGED_AFTER_SUBMISSION", task_ref)
        if phase == "P13" and decision == "accepted" and not refs:
            raise ConfigError("P13_ACCEPTANCE_REQUIRES_ARTIFACTS", phase)
        if phase == "P12" and decision == "accepted":
            _validate_p12_handoff(config, scope, refs,
                                  {item.get("artifact_id"): item for item in state.get("artifacts", [])
                                   if isinstance(item, dict) and item.get("artifact_id")})
        registered = {item.get("artifact_id"): item for item in state.get("artifacts", [])
                      if isinstance(item, dict) and item.get("artifact_id")}
        if phase == "P13" and decision == "accepted":
            _validate_p12_prerequisite(config, state, scope)
            _validate_p13_handoff(config, scope, refs, registered)
        if phase == "P14" and decision == "accepted":
            _validate_p14_upstream_handoffs(config, state, scope)
            if not any(registered.get(ref, {}).get("kind") == "production_prompt_package"
                       and registered.get(ref, {}).get("owner_task") == "N2D-P14-T05"
                       for ref in refs):
                raise ConfigError("P14_HANDOFF_PACKAGE_REQUIRED", "P14 package artifact is required")
            _validate_p14_packages(config, state, scope, refs, registered)
        if decision == "accepted":
            _validate_current_build_refs(config, scope, refs)
        if phase == "P13" and decision == "not_applicable" and refs:
            raise ConfigError("P13_NOT_APPLICABLE_HAS_ARTIFACTS", phase)
        report = inside(root, handoff.get("report_path"))
        if not report.is_file() or hashlib.sha256(report.read_bytes()).hexdigest() != handoff.get("report_sha256"):
            raise ConfigError("PHASE_REPORT_CHANGED_AFTER_SUBMISSION", phase)
        artifacts = {item.get("artifact_id"): item for item in state.get("artifacts", [])
                     if isinstance(item, dict) and item.get("artifact_id")}
        versions = {item.get("artifact_id"): item for item in handoff.get("artifact_versions", [])}
        for artifact_ref in refs:
            item = artifacts.get(artifact_ref)
            expected = versions.get(artifact_ref)
            if item is None or expected is None:
                raise ConfigError("PHASE_ARTIFACT_NOT_REGISTERED", artifact_ref)
            artifact_path = inside(root, item.get("path"))
            if (item.get("owner_phase") != phase or item.get("revision") != expected.get("revision")
                    or not artifact_path.is_file()
                    or hashlib.sha256(artifact_path.read_bytes()).hexdigest() != expected.get("sha256")):
                raise ConfigError("PHASE_ARTIFACT_CHANGED_AFTER_SUBMISSION", artifact_ref)
            item["status"] = "accepted" if decision == "accepted" else "needs_revalidation" if decision == "changes_requested" else item.get("status", "draft")
        handoff["status"] = decision
        handoff["confirmation_note"] = note
        handoff["confirmed_at"] = datetime.now(timezone.utc).isoformat()
        return {"phase": phase, **scope, "status": decision, "advanced": False}
    return _mutate(config, apply)


def register_artifact(config, artifact_id, owner_phase, path, revision, kind, workline,
                     shared_with=None, owner_task=None, range_id=None, shared_with_ranges=None):
    owner_phase = _phase(owner_phase)
    if not isinstance(artifact_id, str) or not re.fullmatch(r"A-" + owner_phase + r"-[A-Za-z0-9_.-]+", artifact_id):
        raise ConfigError("INVALID_ARTIFACT_ID", str(artifact_id))
    if not isinstance(kind, str) or not ARTIFACT_KIND_PATTERN.fullmatch(kind):
        raise ConfigError("INVALID_ARTIFACT_KIND", str(kind))
    if not all(isinstance(v, str) and v.strip() for v in (path, revision, workline)):
        raise ConfigError("MISSING_FIELD", "path, revision and workline are required")
    shared_with = shared_with or []
    if not isinstance(shared_with, list) or any(not isinstance(v, str) or not v.strip() for v in shared_with):
        raise ConfigError("INVALID_SHARED_SCOPE", artifact_id)
    shared_with_ranges = shared_with_ranges or []
    if not isinstance(shared_with_ranges, list) or any(not isinstance(v, str) or not v.strip() for v in shared_with_ranges):
        raise ConfigError("INVALID_SHARED_RANGE_SCOPE", artifact_id)
    if owner_task is not None:
        owner_task = _task_id(owner_task)
        if not owner_task.startswith("N2D-" + owner_phase + "-"):
            raise ConfigError("ARTIFACT_TASK_OWNER_MISMATCH", owner_task)
    if owner_phase == "P10" and kind in ("asset_inventory", "asset_supplement"):
        if owner_task is None or range_id is None or not isinstance(range_id, str) or not range_id.strip():
            raise ConfigError("P10_ASSET_OWNER_AND_RANGE_REQUIRED", artifact_id)
    if owner_phase == "P11" and kind == "storyboard":
        if owner_task != "N2D-P11-T04" or range_id is None or not isinstance(range_id, str) or not range_id.strip():
            raise ConfigError("P11_STORYBOARD_OWNER_AND_RANGE_REQUIRED", artifact_id)
    p12_owner_tasks = {"generation_segments": "N2D-P12-T03", "reference_plan": "N2D-P12-T02"}
    if owner_phase == "P12" and kind in p12_owner_tasks:
        if owner_task != p12_owner_tasks[kind] or range_id is None or not isinstance(range_id, str) or not range_id.strip():
            raise ConfigError("P12_ARTIFACT_OWNER_AND_RANGE_REQUIRED", artifact_id)
    if owner_phase == "P13" and kind == "audio_editing_plan":
        if owner_task not in {"N2D-P13-T01", "N2D-P13-T02", "N2D-P13-T03", "N2D-P13-T04"} or range_id is None or not isinstance(range_id, str) or not range_id.strip():
            raise ConfigError("P13_ARTIFACT_OWNER_AND_RANGE_REQUIRED", artifact_id)
    if owner_phase == "P14":
        if owner_task not in {"N2D-P14-T01", "N2D-P14-T02", "N2D-P14-T03", "N2D-P14-T04", "N2D-P14-T05"} or range_id is None or not isinstance(range_id, str) or not range_id.strip():
            raise ConfigError("P14_ARTIFACT_OWNER_AND_RANGE_REQUIRED", artifact_id)
        if kind == "production_prompt_package" and owner_task != "N2D-P14-T05":
            raise ConfigError("P14_PACKAGE_OWNER_AND_RANGE_REQUIRED", artifact_id)
    def apply(state, root):
        target = inside(root, path)
        if not target.is_file():
            raise ConfigError("ARTIFACT_FILE_NOT_FOUND", path)
        asset_source = None
        if owner_phase == "P10" and kind in ("asset_inventory", "asset_supplement"):
            from n2d_project import validate_p10_asset_source
            asset_source = validate_p10_asset_source(target)
        storyboard_source = None
        if owner_phase == "P11" and kind == "storyboard":
            from n2d_project import validate_p11_storyboard_source
            data, _ = load_config(config)
            storyboard_source = validate_p11_storyboard_source(target, data["project_id"], workline)
        artifacts = state.setdefault("artifacts", [])
        if not isinstance(artifacts, list):
            raise ConfigError("INVALID_ARTIFACT_REGISTRY", str(artifacts))
        matches = [item for item in artifacts if item.get("artifact_id") == artifact_id]
        if len(matches) > 1:
            raise ConfigError("DUPLICATE_ARTIFACT_ID", artifact_id)
        raw_digest = hashlib.sha256(target.read_bytes()).hexdigest()
        entry = {"artifact_id": artifact_id, "owner_phase": owner_phase, "owner_task": owner_task,
                 "path": path, "revision": revision, "sha256": raw_digest,
                 "kind": kind, "workline": workline, "range": range_id,
                 "shared_with": list(shared_with), "shared_with_ranges": list(shared_with_ranges),
                 "status": "draft"}
        if matches:
            previous = matches[0]
            if previous.get("owner_phase", owner_phase) != owner_phase:
                raise ConfigError("ARTIFACT_OWNER_IMMUTABLE", artifact_id)
            previous_path = inside(root, previous.get("path"))
            previous_digest = previous.get("sha256")
            if previous_digest is None and previous_path.is_file():
                previous_digest = hashlib.sha256(previous_path.read_bytes()).hexdigest()
            if previous_digest != raw_digest and previous.get("revision") == revision:
                raise ConfigError("ARTIFACT_REVISION_NOT_ADVANCED", artifact_id)
            if previous.get("owner_task") not in (None, owner_task) and owner_task is not None:
                raise ConfigError("ARTIFACT_TASK_OWNER_IMMUTABLE", artifact_id)
            if previous.get("workline") not in (None, workline) or previous.get("range") not in (None, range_id):
                raise ConfigError("ARTIFACT_SCOPE_IMMUTABLE", artifact_id)
            if previous.get("kind") not in (None, kind):
                raise ConfigError("ARTIFACT_KIND_IMMUTABLE", artifact_id)
            same_content_version = previous.get("revision") == revision and previous_digest == raw_digest
            impacted = set()
            if same_content_version:
                entry["status"] = previous.get("status", "draft")
            elif kind in ("asset_inventory", "asset_supplement", "storyboard",
                          "generation_segments", "reference_plan", "audio_editing_plan"):
                from n2d_project import affected_worklines
                old_revision = previous["revision"]
                previous.update(entry)
                impact = affected_worklines(config, artifact_id, old_revision, previous_digest, state_override=state)
                impacted = {r["artifact_id"] for r in impact["review_candidates"]}
                for downstream in artifacts:
                    if downstream.get("artifact_id") in impacted and downstream.get("status") in ("accepted", "ready_for_review"):
                        downstream["status"] = "needs_revalidation"
            if not same_content_version:
                invalidated = {artifact_id} | impacted
                # P14 is a derived package, not a professional indexed record.
                # Follow its explicit consumed artifact references, not its directory.
                for package_item in artifacts:
                    if package_item.get("kind") != "production_prompt_package":
                        continue
                    try:
                        package = json.loads(inside(root, package_item["path"]).read_text(encoding="utf-8"))
                        consumed = {entry["ref"]["artifact_id"]
                                    for batch in package["ordered_batches"]
                                    for entry in batch["artifact_refs"]}
                    except (OSError, ValueError, KeyError, TypeError, ConfigError):
                        # An unreadable accepted package cannot establish its dependencies.
                        # Restrict conservative invalidation to the affected scope.
                        if package_item.get("status") in ("accepted", "ready_for_review") and any(
                                source.get("artifact_id") in invalidated
                                and (source.get("workline") == package_item.get("workline")
                                     or package_item.get("workline") in source.get("shared_with", []))
                                and (source.get("range") in ("all", package_item.get("range"))
                                     or package_item.get("range") in source.get("shared_with_ranges", []))
                                for source in artifacts):
                            invalidated.add(package_item["artifact_id"])
                            package_item["status"] = "needs_revalidation"
                        continue
                    if consumed.intersection(invalidated):
                        invalidated.add(package_item["artifact_id"])
                        if package_item.get("status") in ("accepted", "ready_for_review"):
                            package_item["status"] = "needs_revalidation"
                for handoff in _workflow(state)["phase_handoffs"].values():
                    if (handoff.get("status") in ("accepted", "awaiting_user_confirmation", "ready_for_review")
                            and invalidated.intersection(handoff.get("artifact_refs", []))):
                        if handoff["status"] == "accepted":
                            history = handoff.setdefault("acceptance_history", [])
                            history.append({k: v for k, v in handoff.items() if k != "acceptance_history"})
                        handoff["status"] = "needs_revalidation"
            previous.clear()
            previous.update(entry)
            operation = "updated"
        else:
            artifacts.append(entry)
            operation = "registered"
        result = {"operation": operation, **entry}
        if asset_source is not None:
            result["index_validation"] = asset_source
        if storyboard_source is not None:
            result["storyboard_validation"] = storyboard_source
        return result
    return _mutate(config, apply)


def workflow_status(config):
    _, _, _, state = _state_target(config)
    workflow = _workflow(state)
    return {"project_id": state["project_id"], "current_phase": state.get("current_phase"),
            "default_scope": {"workline": state.get("workline"), "range": state.get("range")},
            "tasks": workflow["tasks"], "suspensions": workflow["suspensions"],
            "phase_handoffs": workflow["phase_handoffs"]}
