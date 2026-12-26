"""Guarded camera and placement handoffs with exact task recovery.

This is deliberately limited to the existing production-state.json contract.
It does not create a workflow engine, task ledger, or history log.
"""
import json
import os
import tempfile
from pathlib import Path

from production_state import ConfigError, inside, load_config, read_json, checked_state, lock, _managed, HORIZONTAL_KIND
from production_project import affected, build_refs, records
from production_resources import task


RECOVERY_KIND = "p11_task_recovery"
ORIGINAL_TASK = "N2D-P12-T03"
UPSTREAM_TASK = "N2D-P11-T03"


def _state(config, workline):
    data, root = load_config(config)
    state_path = inside(root, data["state_file"])
    try:
        raw = state_path.read_bytes()
    except OSError as exc:
        raise ConfigError("STATE_UNREADABLE", str(state_path)) from exc
    state = read_json(state_path)
    checked_state(data, state, root, workline)
    if state.get("workline") != workline or not isinstance(state.get("range"), str) or not state["range"].strip():
        raise ConfigError("STATE_WORKLINE_MISMATCH", workline)
    if not isinstance(state.get("open_questions"), list):
        raise ConfigError("INVALID_STATE", "open_questions must be a list")
    if not isinstance(state.get("artifacts"), list):
        raise ConfigError("INVALID_STATE", "artifacts must be a list")
    return data, root, state_path, raw, state


def _write_state(path, expected_raw, state):
    """Atomically persist one state transition and reject concurrent changes."""
    temporary = None
    try:
        with tempfile.NamedTemporaryFile(mode="w", encoding="utf-8", dir=path.parent,
                                         delete=False) as stream:
            temporary = Path(stream.name)
            json.dump(state, stream, ensure_ascii=False, indent=2)
            stream.write("\n")
            stream.flush()
            os.fsync(stream.fileno())
        if path.read_bytes() != expected_raw:
            raise ConfigError("STATE_CHANGED", str(path))
        os.replace(temporary, path)
        temporary = None
    finally:
        if temporary is not None:
            temporary.unlink(missing_ok=True)


def _artifact(state, artifact_id, workline):
    matches = [item for item in state["artifacts"]
               if item.get("artifact_id") == artifact_id and item.get("workline") == workline]
    if len(matches) != 1:
        raise ConfigError("ARTIFACT_NOT_UNIQUE", artifact_id)
    return matches[0]


def _row(rows, record_id, kind, artifact_id=None):
    matches = [row for row in rows if row["id"] == record_id and row["kind"] == kind
               and (artifact_id is None or row["source_locator"]["artifact_id"] == artifact_id)]
    if len(matches) != 1:
        raise ConfigError("RECORD_NOT_UNIQUE", record_id)
    return matches[0]


def _storyboard_for_shot(rows, shot_id):
    matches = [row for row in rows if row["kind"] == "storyboard"
               and any(isinstance(shot, dict) and shot.get("shot_id") == shot_id
                       for shot in row["payload"].get("ordered_shots", []))]
    if len(matches) != 1:
        raise ConfigError("SOURCE_SHOT_NOT_UNIQUE", shot_id)
    return matches[0]


def _recovery_entries(open_questions):
    found = []
    for value in open_questions:
        if not isinstance(value, str):
            continue
        try:
            item = json.loads(value)
        except (TypeError, ValueError):
            continue
        if isinstance(item, dict) and item.get("kind") == RECOVERY_KIND:
            found.append((value, item))
    return found


def handoff(config, workline, request, *, apply=False):
    """Pause the exact P12 task and atomically hand control to its P11 source task."""
    if isinstance(request, dict) and request.get("mode") == "rebind_entry":
        from production_rebind import rebind
        return rebind(config, workline, request, apply)
    if isinstance(request, dict) and request.get("mode") == "first_entry":
        from production_blocking import first_entry
        return first_entry(config, workline, request=request, apply=apply)
    if isinstance(request,dict) and request.get("source_task") == "N2D-P10-T04":
        if request.get("upstream_authorized") is not True:
            raise ConfigError("UPSTREAM_AUTHORIZATION_REQUIRED", "P10 增补须在授权范围内")
        return _entry_recovery(config, workline, request=request)
    if not isinstance(request, dict):
        raise ConfigError("INVALID_HANDOFF", "request must be an object")
    if request.get("upstream_authorized") is not True:
        raise ConfigError("UPSTREAM_AUTHORIZATION_REQUIRED",
                          "P11 source-task work requires explicit authorization")
    required = ("original_task", "segment_id", "source_record", "completed_boundary",
                "question", "return_condition", "p11_task_context",
                "specialist_task", "specialist_task_context", "p12_task_context")
    if any(not isinstance(request.get(key), str) or not request[key].strip()
           for key in ("original_task", "segment_id", "source_record", "completed_boundary",
                       "question", "return_condition", "specialist_task")):
        raise ConfigError("INVALID_HANDOFF", "missing required task or recovery location")
    if request["original_task"] != ORIGINAL_TASK:
        raise ConfigError("UNSUPPORTED_ORIGINAL_TASK", request["original_task"])
    if not isinstance(request["p11_task_context"], dict) or not isinstance(request["specialist_task_context"], dict):
        raise ConfigError("INVALID_TASK_CONTEXT", "P11 task contexts must be objects")
    if not isinstance(request["p12_task_context"], dict):
        raise ConfigError("INVALID_TASK_CONTEXT", "P12 task context must be an object")
    if request.get("source_task", UPSTREAM_TASK) != UPSTREAM_TASK:
        raise ConfigError("UNSUPPORTED_UPSTREAM_TASK", str(request.get("source_task")))

    # Resolve formal task entries and their complete registered resource sets before
    # changing project state. The camera specialist is an additional, explicit P11 call.
    p11 = task(UPSTREAM_TASK, context=request["p11_task_context"])
    specialist = task(request["specialist_task"], context=request["specialist_task_context"])
    p12 = task(ORIGINAL_TASK, context=request["p12_task_context"])
    if p11.get("phase") != "P11" or specialist.get("phase") != "P11" or p12.get("phase") != "P12":
        raise ConfigError("TASK_PHASE_MISMATCH", "handoff tasks must remain in P11/P12")
    if request["specialist_task"] != "N2D-P11-CAM-T02":
        raise ConfigError("SPECIALIST_TASK_MISMATCH", "this camera-projection handoff requires N2D-P11-CAM-T02")

    data, root, state_path, raw, state = _state(config, workline)
    if state.get("current_phase") != "P12" or state.get("current_task") != ORIGINAL_TASK:
        raise ConfigError("ACTIVE_TASK_MISMATCH", "expected current P12-T03")
    if state.get("status") != "in_progress":
        raise ConfigError("TASK_NOT_ACTIVE", str(state.get("status")))
    if HORIZONTAL_KIND in _managed(state):
        raise ConfigError("RECOVERY_ALREADY_PENDING", HORIZONTAL_KIND)
    if _recovery_entries(state["open_questions"]):
        raise ConfigError("RECOVERY_ALREADY_PENDING", "resolve the existing P12 recovery before another handoff")

    _, _, rows, diagnostics = records(config, workline)
    if diagnostics:
        blocking = [item for item in diagnostics if item.get("code") not in ("DEPENDENCY_COVERAGE_UNVERIFIED",)]
        if blocking:
            raise ConfigError("PROJECT_INDEX_BLOCKED", json.dumps(blocking, ensure_ascii=False))
    segment = _row(rows, request["segment_id"], "generation_segment")
    source = _storyboard_for_shot(rows, request["source_record"])
    source_artifact = _artifact(state, source["source_locator"]["artifact_id"], workline)
    segment_artifact = _artifact(state, segment["source_locator"]["artifact_id"], workline)
    shot_ids = [shot.get("shot_id") for shot in source["payload"].get("ordered_shots", []) if isinstance(shot, dict)]
    if request["source_record"] not in shot_ids:
        raise ConfigError("SOURCE_SHOT_NOT_FOUND", request["source_record"])
    if request["completed_boundary"] not in shot_ids:
        raise ConfigError("COMPLETED_BOUNDARY_NOT_FOUND", request["completed_boundary"])
    if shot_ids.index(request["completed_boundary"]) >= shot_ids.index(request["source_record"]):
        raise ConfigError("INVALID_COMPLETED_BOUNDARY", request["completed_boundary"])
    source_ref = {"artifact_id": source["source_locator"]["artifact_id"],
                  "record_id": source["id"], "scope": source["scope"]}
    linked = any(isinstance(ref, dict) and ref.get("artifact_id") == source_ref["artifact_id"]
                 and ref.get("record_id") == source_ref["record_id"]
                 and ref.get("scope") == source_ref["scope"] for ref in build_refs(segment))
    if not linked:
        raise ConfigError("P11_SOURCE_NOT_REFERENCED", request["segment_id"])

    p12_path = segment["source_locator"]["path"]
    recovery_id = f"{ORIGINAL_TASK}:{request['segment_id']}:{UPSTREAM_TASK}:{request['source_record']}"
    recovery = {
        "kind": RECOVERY_KIND,
        "schema_version": 1,
        "recovery_id": recovery_id,
        "original_task": ORIGINAL_TASK,
        "original_phase": "P12",
        "workline": workline,
        "range": state["range"],
        "path": p12_path,
        "record_path": segment["source_locator"]["record_path"],
        "artifact_id": segment_artifact["artifact_id"],
        "segment_id": segment["id"],
        "completed_boundary": request["completed_boundary"],
        "source_task": UPSTREAM_TASK,
        "source_phase": "P11",
        "source_artifact_id": source_artifact["artifact_id"],
        "source_revision": source["version"]["revision"],
        "source_sha256": source["version"]["sha256"],
        "source_record_sha256":source["record_sha256"],
        "source_record": request["source_record"],
        "question": request["question"],
        "return_condition": request["return_condition"],
        "p11_task_context": request["p11_task_context"],
        "specialist_task": request["specialist_task"],
        "specialist_task_context": request["specialist_task_context"],
        "p12_task_context": request["p12_task_context"],
    }
    state["open_questions"].append(json.dumps(recovery, ensure_ascii=False, sort_keys=True))
    state["current_phase"] = "P11"
    state["current_task"] = UPSTREAM_TASK
    state["status"] = "in_progress"
    checked_state(data, state, root, workline)
    with lock(Path(config).absolute()):
        _write_state(state_path, raw, state)
    return {
        "scope": {"project": data["production_project_id"], "workline": workline},
        "records": [source, segment],
        "coverage": {"records": 2, "assembled_resources": len(p11["resources"]) + len(specialist["resources"]) + len(p12["resources"])},
        "diagnostics": [],
        "recovery": recovery,
        "active_task": {"phase": "P11", "task": UPSTREAM_TASK},
        "assembled_resources": {
            UPSTREAM_TASK: [item["id"] for item in p11["resources"]],
            request["specialist_task"]: [item["id"] for item in specialist["resources"]],
            ORIGINAL_TASK: [item["id"] for item in p12["resources"]],
        },
        "source_locator": source["source_locator"],
        "segment_locator": segment["source_locator"],
    }


def resume(config, workline, recovery_id, *, upstream_complete=False, impact_reviewed=False, apply=False, review=None, return_incomplete=False):
    """Resume only after the named P11 source changed and its explicit consumers were reviewed."""
    if isinstance(recovery_id, str) and recovery_id.startswith("rebind:"):
        from production_rebind import rebind
        if return_incomplete or not (upstream_complete and impact_reviewed or isinstance(review, dict) and review.get("cancel") is True):
            raise ConfigError("IMPACT_REVIEW_REQUIRED", recovery_id)
        return rebind(config, workline, review, apply, recovery_id)
    if return_incomplete:
        from production_blocking import incomplete
        if upstream_complete or impact_reviewed:
            raise ConfigError("INVALID_ARGUMENTS", "return-incomplete excludes completion")
        return incomplete(config, workline, recovery_id, review, apply)
    if upstream_complete is not True:
        raise ConfigError("UPSTREAM_COMPLETION_REQUIRED", "upstream task completion must be explicitly confirmed")
    if impact_reviewed is not True:
        raise ConfigError("IMPACT_REVIEW_REQUIRED", "project affected results must be reviewed")
    if isinstance(recovery_id, str) and recovery_id.startswith("first:"):
        from production_blocking import first_entry
        return first_entry(config, workline, recovery_id=recovery_id, apply=apply, review=review)
    if isinstance(recovery_id, str) and recovery_id.startswith("entry:"):
        return _entry_recovery(config, workline, recovery_id=recovery_id)
    if not isinstance(recovery_id, str) or not recovery_id.strip():
        raise ConfigError("MISSING_RECOVERY_ID", "recovery id required")

    data, root, state_path, raw, state = _state(config, workline)
    if state.get("current_phase") != "P11" or state.get("current_task") != UPSTREAM_TASK:
        raise ConfigError("ACTIVE_TASK_MISMATCH", "expected current P11-T03")
    matches = [(raw_value, item) for raw_value, item in _recovery_entries(state["open_questions"])
               if item.get("recovery_id") == recovery_id]
    if len(matches) != 1:
        raise ConfigError("RECOVERY_CONTEXT_NOT_UNIQUE", recovery_id)
    serialized, recovery = matches[0]
    required = ("original_task", "workline", "range", "path", "artifact_id", "segment_id",
                "completed_boundary", "source_task", "source_artifact_id", "source_revision", "record_path", "source_record_sha256",
                "source_sha256", "source_record", "return_condition", "p12_task_context")
    if any(key not in recovery or recovery[key] in (None, "") for key in required):
        raise ConfigError("RECOVERY_CONTEXT_INCOMPLETE", recovery_id)
    if (recovery["original_task"] != ORIGINAL_TASK or recovery["source_task"] != UPSTREAM_TASK
            or recovery["workline"] != workline or recovery["range"] != state["range"]):
        raise ConfigError("RECOVERY_SCOPE_MISMATCH", recovery_id)

    _, _, rows, diagnostics = records(config, workline)
    if diagnostics:
        blocking = [item for item in diagnostics if item.get("code") not in (
            "DEPENDENCY_COVERAGE_UNVERIFIED", "STALE_REFERENCE")]
        if blocking:
            raise ConfigError("PROJECT_INDEX_BLOCKED", json.dumps(blocking, ensure_ascii=False))
    source = _storyboard_for_shot(rows, recovery["source_record"])
    if source["source_locator"]["artifact_id"] != recovery["source_artifact_id"]:
        raise ConfigError("RECOVERY_SOURCE_MISMATCH", recovery["source_artifact_id"])
    segment = _row(rows, recovery["segment_id"], "generation_segment", recovery["artifact_id"])
    if segment["source_locator"]["path"] != recovery["path"] or segment["source_locator"]["record_path"] != recovery["record_path"]:
        raise ConfigError("RECOVERY_PATH_MISMATCH", recovery["path"])
    shot_ids = [shot.get("shot_id") for shot in source["payload"].get("ordered_shots", []) if isinstance(shot, dict)]
    if recovery["source_record"] not in shot_ids or recovery["completed_boundary"] not in shot_ids:
        raise ConfigError("RECOVERY_RECORD_MISMATCH", recovery_id)
    if shot_ids.index(recovery["completed_boundary"]) >= shot_ids.index(recovery["source_record"]):
        raise ConfigError("RECOVERY_BOUNDARY_MISMATCH", recovery_id)
    if (source["version"]["revision"] == recovery["source_revision"]
            and source["version"]["sha256"] == recovery["source_sha256"] and source["record_sha256"] == recovery["source_record_sha256"]):
        raise ConfigError("UPSTREAM_NOT_REVISED", recovery["source_artifact_id"])

    impact = affected(config, workline, recovery["source_artifact_id"],
                      recovery["source_revision"], recovery["source_sha256"],
                      source_workline=workline)
    impact_ids = {item["id"] for item in impact["records"]}
    if recovery["segment_id"] not in impact_ids:
        raise ConfigError("ORIGINAL_SEGMENT_NOT_AFFECTED", recovery["segment_id"])
    allowed_diagnostics = {"DEPENDENCY_COVERAGE_UNVERIFIED", "STALE_REFERENCE"}
    blocking = [item for item in impact["diagnostics"] if item.get("code") not in allowed_diagnostics]
    if blocking:
        raise ConfigError("IMPACT_REVIEW_BLOCKED", json.dumps(blocking, ensure_ascii=False))

    p12 = task(recovery["original_task"], context=recovery["p12_task_context"])
    if p12.get("phase") != "P12":
        raise ConfigError("TASK_PHASE_MISMATCH", recovery["original_task"])
    state["current_phase"] = recovery["original_phase"]
    state["current_task"] = recovery["original_task"]
    state["status"] = "in_progress"
    state["open_questions"] = [value for value in state["open_questions"] if value != serialized]
    checked_state(data, state, root, workline)
    with lock(Path(config).absolute()):
        _write_state(state_path, raw, state)
    return {
        "scope": {"project": data["production_project_id"], "workline": workline},
        "records": impact["records"],
        "coverage": {"records": len(impact["records"]), "assembled_resources": len(p12["resources"])},
        "diagnostics": [],
        "recovery": recovery,
        "active_task": {"phase": "P12", "task": recovery["original_task"]},
        "resume_locator": {"path": recovery["path"], "segment_id": recovery["segment_id"],
                           "completed_boundary": recovery["completed_boundary"]},
        "upstream_version": source["version"],
        "affected_records": sorted(impact_ids),
        "impact_diagnostics": impact["diagnostics"],
        "assembled_resources": {recovery["original_task"]: [item["id"] for item in p12["resources"]]},
        "remaining_open_questions": len(state["open_questions"]),
    }


def audit_return(state, issues, due, unit, tasks):
    """Return the original checkpoint, never advance state or reopen an acceptance."""
    task_id = state.get("current_task")
    contexts = _managed(state)
    context = next((entry for raw, entry in contexts.values()), {})
    boundary = context.get("completed_boundary")
    replayed = [t for t in tasks if t["task"] == task_id]
    locator = context.get("locator")
    if context.get("kind") == RECOVERY_KIND:
        if context.get("mode") == "first_entry":
            locator = {key: context[key] for key in ("workline", "unit", "scene_id", "revision", "completed_boundary")}
        else:
            locator = {key: context.get(key) for key in ("path", "segment_id", "source_record")}
    if not context and len(replayed) == 1 and len(replayed[0]["targets"]) == 1:
        # A re-located target is not proof of how far its author had progressed.
        locator = replayed[0]["targets"][0]
    blocked = bool(state.get("open_questions")) or any(
        i["status"] == "UNVERIFIED" or i.get("owner") == "user" for i in issues)
    affected = [p for p in due if any(i["phase"] <= p for i in issues)]
    return {"unit": unit, "task": task_id, "boundary": boundary,
            "locator": locator, "original_task": context.get("original_task", task_id),
            "source_task": context.get("source_task"), "return_condition": context.get("return_condition"),
            "open_questions": state.get("open_questions", []),
            "recheck": affected, "then": "HOLD" if blocked else "REPAIR" if issues else
            "RELOCATE" if not task_id or not locator else "RETURN_TO_TASK"}


def _entry_snapshot(root, rows, workline):
    """Pin existing figure meanings even when the containing pair gains a new block."""
    import hashlib
    from production_records import locator_text
    local = [r for r in rows if r["scope"]["workline"] == workline]
    inventory = next((r["payload"] for r in local if r["kind"] == "inventory"),None)
    if not inventory:
        raise ConfigError("WHITE_BLOCK_REQUIRED","inventory")
    pinned = {}
    for row in local:
        if row["kind"] != "image_target":
            continue
        loc = row["source_locator"]
        text = inside(root,loc["path"]).read_text(encoding="utf-8")
        prompt, _ = locator_text(text,loc["locator"])
        body = json.dumps([row["payload"],loc["artifact_id"],loc["locator"],prompt],sort_keys=True)
        pinned[row["id"]] = hashlib.sha256(body.encode()).hexdigest()
    return inventory["image_figures"], pinned


def _entry_recovery(config, wl, request=None, recovery_id=None):
    """Return through the original P11 occurrence. Do not advance or accept a phase."""
    from production_compile import compile_registered
    from production_validation import board_plan
    data, root, path, raw, state = _state(config,wl)
    opening = request is not None
    pending = _recovery_entries(state["open_questions"])
    upstream = "N2D-P10-T04"
    if state["status"] != "in_progress":
        raise ConfigError("TASK_NOT_ACTIVE", state["status"])
    if opening:
        if any(p["phase"] == "P10" and p["lifecycle"] == "accepted" for p in state["phases"]):
            raise ConfigError("ACCEPTED_STATE_CHANGED", "增补前先按授权重开 P10")
        if pending or HORIZONTAL_KIND in _managed(state):
            raise ConfigError("RECOVERY_ALREADY_PENDING", wl)
        if (state["current_task"] not in ("N2D-P11-T04","N2D-P11-T05","N2D-P12-T01","N2D-P12-T03")
                or request.get("original_task") != state["current_task"]):
            raise ConfigError("ACTIVE_TASK_MISMATCH", str(state["current_task"]))
        for k in ("unit","segment_id","source_record","completed_boundary"):
            if not isinstance(request.get(k),str) or not request[k].strip():
                raise ConfigError("MISSING_FIELD",k)
        if type(request.get("occurrence")) is not int:
            raise ConfigError("MISSING_FIELD","occurrence")
        item = {k:request[k] for k in ("original_task","unit","segment_id","source_record","occurrence","completed_boundary")}
    else:
        if len(pending) != 1 or pending[0][1].get("recovery_id") != recovery_id:
            raise ConfigError("RECOVERY_CONTEXT_NOT_UNIQUE",recovery_id)
        serialized,item = pending[0]
        if (state["current_task"] != upstream or item["workline"] != wl
                or item["range"] != state["range"] or item["source_task"] != upstream):
            raise ConfigError("RECOVERY_SCOPE_MISMATCH",recovery_id)
    _,_,rows,diagnostics = records(config,wl)
    blocking = [d for d in diagnostics if d["code"] != "DEPENDENCY_COVERAGE_UNVERIFIED"]
    if blocking:
        raise ConfigError("PROJECT_INDEX_BLOCKED", str(blocking))
    local = [r for r in rows if r["scope"]["workline"] == wl]
    source = _storyboard_for_shot(local,item["source_record"])
    boards, plan = board_plan(data,state,rows,source)
    entries = plan["entries"]
    matches = [e for e in entries if e["unit"] == item["unit"] and e["segment_id"] == item["segment_id"]
               and e["occurrence"] == item["occurrence"] and e["shot_ref"] == item["source_record"]]
    if len(matches) != 1:
        raise ConfigError("RECOVERY_SCOPE_MISMATCH",str(item["source_record"]))
    point = matches[0]
    loc = source["source_locator"]
    locator = {k:point[k] for k in ("unit","scene_id","segment_id","occurrence","shot_ref","phase_refs","start_ms","revision")}
    locator.update(path=loc["path"],completed_boundary=item["completed_boundary"])
    figures, pinned = _entry_snapshot(root, rows, wl)
    protected = {a["artifact_id"]:a["record_sha256"] for a in state["artifacts"]
                 if a["workline"] == wl and a["phase_anchor"] != "N2D-P10"}
    fused = point["scheme"] == "fused"
    geometry = point["action"] == "rebuild_geometry" if opening else item["rebuild_geometry"]
    context = dict(scene_master=geometry,scene_five=False,prop_single=False,prop_four=False,
                   empty_white=geometry and not fused,scene_design=True,prop_design=False,
                   static_vfx=False,continuity_review=True,state_variant=not geometry,
                   complex_space=True,derivative_variants=not geometry,standing_white=not fused,scene_fused=fused)
    methods = task(upstream,context=context)["resources"]
    if opening:
        if point["action"] == "reuse":
            raise ConfigError("WHITE_BLOCK_ENTRY_STATE_MISMATCH","已有匹配目标，先复用")
        recovery_id = "entry:" + ":".join(map(str,(wl,item["unit"],item["segment_id"],item["occurrence"])))
        item.update(kind=RECOVERY_KIND,workline=wl,range=state["range"],source_task=upstream,
                    recovery_id=recovery_id,locator=locator,figures=figures,pinned=pinned,protected=protected,
                    rebuild_geometry=geometry)
        state["open_questions"].append(json.dumps(item,ensure_ascii=False,sort_keys=True))
        phase, tid = "P10", upstream
    else:
        if (locator != item["locator"] or protected != item["protected"]
                or any(pinned.get(key) != value for key,value in item["pinned"].items())
                or any(f not in figures for f in item["figures"])):
            raise ConfigError("RECOVERY_SCOPE_MISMATCH",recovery_id)
        if point["action"] != "reuse" or point["figure_number"] <= max(
                (f["figure_number"] for f in item["figures"]),default=0):
            raise ConfigError("WHITE_BLOCK_REQUIRED",str(locator))
        link = point["ref"]
        image, _ = compile_registered("image",config,wl,link["artifact_id"],link["record_id"])
        for pos in point["state"]["prop_positions"]:
            for field in ("position","hand") if pos["holder_ref"] else ("position",):
                if pos[field] not in image["prompt"]:
                    raise ConfigError("WHITE_BLOCK_ENTRY_STATE_MISMATCH", f"图{point['figure_number']} {field} 缺对应落点")
        # All source pairs remain pinned until control returns to the original task.
        # The new number is written by the P11 owner, never by the P10 handoff.
        from production_validation import require_entries
        require_entries(plan)
        state["open_questions"].remove(serialized)
        tid = item["original_task"]
        phase = tid.split("-")[1]
    state.update(current_phase=phase,current_task=tid)
    checked_state(data,state,root,wl)
    with lock(Path(config).absolute()):
        _write_state(path,raw,state)
    return dict(scope=source["scope"],records=boards,coverage=dict(records=len(boards),entries=len(entries)),
                diagnostics=[],recovery=item,entry=point,active_task=dict(phase=phase,task=tid),
                resume_locator=locator,checked_entries=entries,
                next_check="N2D-P11-T04: 回原镜登记图号，复核相邻入口后再交 P12",
                assembled_resources={upstream:[r["id"] for r in methods]})
