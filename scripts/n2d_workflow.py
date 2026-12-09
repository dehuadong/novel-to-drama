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
        item["status"] = status
        item["updated_at"] = datetime.now(timezone.utc).isoformat()
        if note is not None:
            item["note"] = str(note)
        return {"task_id": task_id, **scope, "previous_status": previous, "status": status}
    return _mutate(config, apply)


def suspend_task(config, task_id, by_task, reason, resume_condition, resume_locator,
                 workline=None, range_id=None, recovery_context=None):
    task_id, by_task = _task_id(task_id), _task_id(by_task)
    if task_id == by_task:
        raise ConfigError("INVALID_SUSPENSION", "A task cannot suspend itself")
    if not all(isinstance(v, str) and v.strip() for v in (reason, resume_condition, resume_locator)):
        raise ConfigError("MISSING_FIELD", "reason, resume_condition and resume_locator are required")
    if recovery_context is not None:
        if not isinstance(recovery_context, dict):
            raise ConfigError("INVALID_RECOVERY_CONTEXT", "recovery_context must be an object")
        allowed = {"issue_phase", "issue_description", "change_target", "scope_limit",
                   "source_refs", "updated_refs", "affected_record_ids", "recheck_scope", "upstream_review"}
        if set(recovery_context) - allowed:
            raise ConfigError("INVALID_RECOVERY_CONTEXT", "unknown recovery context fields")
        for key in ("issue_phase", "issue_description", "change_target", "scope_limit",
                    "recheck_scope", "upstream_review"):
            value = recovery_context.get(key)
            if value is not None and (not isinstance(value, str) or not value.strip()):
                raise ConfigError("INVALID_RECOVERY_CONTEXT", key)
        if recovery_context.get("issue_phase") not in (None, "P10", "P11", "P12", "P13", "P14"):
            raise ConfigError("INVALID_RECOVERY_CONTEXT", "issue_phase")
        if recovery_context.get("issue_phase") is not None:
            routed_phase = by_task.split("-")[1]
            if routed_phase != recovery_context["issue_phase"]:
                raise ConfigError("RECOVERY_ROUTE_PHASE_MISMATCH", by_task)
        for key in ("source_refs", "updated_refs", "affected_record_ids"):
            value = recovery_context.get(key, [])
            if not isinstance(value, list):
                raise ConfigError("INVALID_RECOVERY_CONTEXT", key)
            if key in ("source_refs", "updated_refs") and any(not isinstance(item, dict) for item in value):
                raise ConfigError("INVALID_RECOVERY_CONTEXT", key)
            if key == "affected_record_ids" and any(not isinstance(item, str) or not item.strip() for item in value):
                raise ConfigError("INVALID_RECOVERY_CONTEXT", key)
        recovery_context = dict(recovery_context)
    def apply(state, _root):
        workflow = _workflow(state)
        scope = _scope(state, workline, range_id)
        key = _task_key(task_id, scope)
        tasks = workflow["tasks"]
        current = tasks.setdefault(key, {"task_id": task_id, **scope, "status": "in_progress"})
        if current.get("status") not in ("in_progress", "blocked", "ready_for_review"):
            raise ConfigError("TASK_NOT_SUSPENDABLE", f"{task_id}: {current.get('status')}")
        if any(item.get("task_id") == task_id and item.get("status") == "open"
               and item.get("workline") == scope["workline"] and item.get("range") == scope["range"]
               for item in workflow["suspensions"]):
            raise ConfigError("TASK_ALREADY_SUSPENDED", task_id)
        sequence = 1 + sum(item.get("task_id") == task_id and item.get("workline") == scope["workline"]
                           and item.get("range") == scope["range"] for item in workflow["suspensions"])
        suspension_id = f"{task_id}::{scope['workline']}::{scope['range']}::S{sequence:02d}"
        current["status"] = "suspended"
        current["suspension_id"] = suspension_id
        current["resume_locator"] = resume_locator
        if recovery_context is not None:
            current["recovery_context"] = recovery_context
        current["updated_at"] = datetime.now(timezone.utc).isoformat()
        workflow["suspensions"].append({
            "suspension_id": suspension_id, "task_id": task_id, "by_task": by_task,
            "reason": reason, "resume_condition": resume_condition,
            "resume_locator": resume_locator,
            **({"recovery_context": recovery_context} if recovery_context is not None else {}),
            **scope, "status": "open",
            "created_at": datetime.now(timezone.utc).isoformat()
        })
        return {"suspension_id": suspension_id, "task_id": task_id, "by_task": by_task,
                **scope, "status": "suspended"}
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
        item["status"] = "resumed"
        item["resumed_at"] = datetime.now(timezone.utc).isoformat()
        if note:
            item["resume_note"] = note
        task["status"] = "in_progress"
        task["updated_at"] = datetime.now(timezone.utc).isoformat()
        task.pop("suspension_id", None)
        return {"suspension_id": item["suspension_id"], "task_id": task_id, **scope,
                "resume_locator": item["resume_locator"],
                **({"recovery_context": item["recovery_context"]} if "recovery_context" in item else {}),
                "status": "in_progress", "resumed": True}
    return _mutate(config, apply)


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
            if phase == "P12":
                expected = {"reference_plan": "N2D-P12-T02",
                            "generation_segments": "N2D-P12-T03"}
                artifact_range = item.get("range")
                if item.get("kind") not in expected:
                    raise ConfigError("P12_HANDOFF_REQUIRES_P12_SOURCES", artifact_ref)
                if item.get("owner_task") != expected[item["kind"]]:
                    raise ConfigError("P12_ARTIFACT_OWNER_TASK_REQUIRED", artifact_ref)
                if (artifact_range != scope["range"] and artifact_range != "all"
                        and scope["range"] not in item.get("shared_with_ranges", [])):
                    raise ConfigError("P12_ARTIFACT_RANGE_MISMATCH", artifact_ref)
            if not isinstance(item.get("revision"), str) or not item["revision"].strip():
                raise ConfigError("PHASE_ARTIFACT_REVISION_MISSING", artifact_ref)
            artifact_path = inside(root, item.get("path"))
            if not artifact_path.is_file():
                raise ConfigError("PHASE_ARTIFACT_FILE_MISSING", artifact_ref)
            artifact_versions.append({"artifact_id": artifact_ref, "revision": item["revision"],
                                      "sha256": hashlib.sha256(artifact_path.read_bytes()).hexdigest()})
            item["status"] = "ready_for_review"
        if (existing.get("status") == "accepted"
                and existing.get("report_sha256") == report_sha256
                and existing.get("artifact_refs") == list(artifact_refs)
                and existing.get("artifact_versions") == artifact_versions):
            raise ConfigError("PHASE_ALREADY_ACCEPTED", phase)
        handoff = {"phase": phase, "status": "awaiting_user_confirmation", **scope,
                   "report_path": report_path, "report_sha256": report_sha256,
                   "artifact_refs": list(artifact_refs), "artifact_versions": artifact_versions,
                   "task_refs": task_refs,
                   "submitted_at": datetime.now(timezone.utc).isoformat()}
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
    if owner_phase == "P12":
        expected = {"reference_plan": "N2D-P12-T02",
                    "generation_segments": "N2D-P12-T03"}
        if kind not in expected:
            raise ConfigError("P12_ARTIFACT_KIND_UNSUPPORTED", kind)
        if owner_task != expected[kind] or range_id is None or not isinstance(range_id, str) or not range_id.strip():
            raise ConfigError("P12_ARTIFACT_OWNER_AND_RANGE_REQUIRED", artifact_id)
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
        p12_source = None
        if owner_phase == "P12":
            from n2d_project import validate_p12_source
            data, _ = load_config(config)
            p12_source = validate_p12_source(target, data["project_id"], workline, range_id, kind)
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
            if same_content_version:
                entry["status"] = previous.get("status", "draft")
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
        if p12_source is not None:
            result["p12_validation"] = p12_source
        return result
    return _mutate(config, apply)


def workflow_status(config):
    _, _, _, state = _state_target(config)
    workflow = _workflow(state)
    return {"project_id": state["project_id"], "current_phase": state.get("current_phase"),
            "default_scope": {"workline": state.get("workline"), "range": state.get("range")},
            "tasks": workflow["tasks"], "suspensions": workflow["suspensions"],
            "phase_handoffs": workflow["phase_handoffs"]}
