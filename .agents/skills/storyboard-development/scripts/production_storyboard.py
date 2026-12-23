"""Deterministic P11 storyboard structure and atomic state-event checks.

This module validates explicit references and state transitions only. It does not
infer story facts, camera geometry, blocking quality, or creative correctness.
"""
import re
from copy import deepcopy
from decimal import Decimal
from math import isfinite

try:
    from production_gate_contract import contract_result
except ImportError:
    def contract_result(function):
        return function




def _diag(code, detail, ref=None):
    item = {"code": code, "detail": detail}
    if ref is not None:
        item["ref"] = ref
    return item


def _index(rows, kind, diagnostics):
    result = {}
    if not isinstance(rows, list):
        diagnostics.append(_diag("INVALID_COLLECTION", kind))
        return result
    for row in rows:
        if not isinstance(row, dict) or not isinstance(row.get("id"), str) or not row["id"].strip():
            diagnostics.append(_diag("INVALID_ID", kind))
            continue
        if row["id"] in result:
            diagnostics.append(_diag("DUPLICATE_ID", kind, row["id"]))
            continue
        result[row["id"]] = row
    return result


def _refs(row, field, known, kind, diagnostics):
    values = row.get(field, [])
    if not isinstance(values, list):
        diagnostics.append(_diag("INVALID_REFERENCE_LIST", field, row.get("id")))
        return
    for value in values:
        if not isinstance(value, str) or value not in known:
            diagnostics.append(_diag("UNRESOLVED_REFERENCE", kind, {"owner": row.get("id"), "value": value}))


def _valid_seconds(value):
    return (type(value) is int or (isinstance(value, float) and isfinite(value))) and value >= 0


def _timing_error(code, detail, ref, field, actual, limit):
    return {**_diag(code, detail, ref), "field": field, "actual": actual, "limit": limit,
            "gate_id": "P11-" + code.replace("_", "-"),
            "requirement_source": "storyboard-development/references/storyboard-and-state-templates.md#N2D-P11-M07",
            "required_method": "按 N2D-P11-M07 核独立镜头秒数与相位毫秒窗，回原镜复验"}


def _check_phase_window(phase, shots, diagnostics):
    if "interval" not in phase:
        return
    window = phase["interval"]
    if not isinstance(window, dict):
        diagnostics.append(_timing_error("INVALID_INTERVAL", "interval must be an object", phase["id"],
                                         "phases[].interval", type(window).__name__, "object"))
        return
    if "start_ms" not in window and "end_ms" not in window:
        return
    start, end = window.get("start_ms"), window.get("end_ms")
    if type(start) is not int or type(end) is not int or not 0 <= start < end:
        diagnostics.append(_timing_error("INVALID_INTERVAL", "invalid millisecond window", phase["id"],
                                         "phases[].interval", [start, end], "integer 0 <= start_ms < end_ms"))
        return

    # Check each endpoint, never sum overlapping phases or copy a shared span into every shot.
    refs = phase.get("shot_refs")
    if not isinstance(refs, list):
        return
    domain = window.get("domain")
    if isinstance(domain, str) and domain.startswith("shot:"):
        owner = domain[5:]
        if owner not in refs:
            diagnostics.append(_timing_error("INVALID_INTERVAL", "shot domain outside shot_refs", phase["id"],
                                             "phases[].interval.domain", owner, refs))
            return
    elif domain is None and len(refs) == 1 and isinstance(refs[0], str):
        owner = refs[0]
    else:
        return
    seconds = shots.get(owner, {}).get("planned_duration")
    if _valid_seconds(seconds) and seconds > 0 and end > Decimal(str(seconds)) * 1000:
        diagnostics.append(_timing_error("INVALID_DURATION", "phase end exceeds planned_duration",
                                         {"shot": owner, "phase": phase["id"]},
                                         "phases[].interval.end_ms", end, {"planned_seconds": seconds}))


@contract_result
def validate(payload):
    """Return deterministic structure diagnostics without mutating payload."""
    diagnostics = []
    if not isinstance(payload, dict) or payload.get("schema_version") != 1:
        return {"status": "ERROR", "diagnostics": [_diag("INVALID_SCHEMA", "schema_version must be 1")],
                "coverage": {}}
    scope = payload.get("scope")
    if not isinstance(scope, dict) or not isinstance(scope.get("project"), str) or not isinstance(scope.get("workline"), str):
        diagnostics.append(_diag("MISSING_SCOPE", "project and workline are required"))
    scenes = _index(payload.get("scenes", []), "scenes", diagnostics)
    beats = _index(payload.get("beats", []), "beats", diagnostics)
    shots = _index(payload.get("shots", []), "shots", diagnostics)
    phases = _index(payload.get("phases", []), "phases", diagnostics)
    instances = _index(payload.get("instances", []), "instances", diagnostics)
    events = _index(payload.get("state_events", []), "state_events", diagnostics)
    panels = _index(payload.get("panels", []), "panels", diagnostics)
    action_ids = set()
    actions = payload.get("actions", [])
    if not isinstance(actions, list):
        diagnostics.append(_diag("INVALID_COLLECTION", "actions"))
    else:
        for action in actions:
            if isinstance(action, str) and action.strip():
                action_ids.add(action)
            elif isinstance(action, dict) and isinstance(action.get("id"), str) and action["id"].strip():
                action_ids.add(action["id"])
            else:
                diagnostics.append(_diag("INVALID_ACTION_ID", "actions entry"))
    if not scenes or not beats or not shots:
        diagnostics.append(_diag("EMPTY_STORYBOARD_COVERAGE", "at least one scene, beat and shot are required"))

    for beat in beats.values():
        scene = beat.get("scene_ref")
        if scene not in scenes:
            diagnostics.append(_diag("UNRESOLVED_SCENE", "beat scene_ref", beat["id"]))
        refs = beat.get("script_refs", [])
        if not isinstance(refs, list) or not refs:
            diagnostics.append(_diag("MISSING_SCRIPT_MAPPING", "beat requires explicit script_refs", beat["id"]))
        elif any(not isinstance(ref, str) or not ref.strip() for ref in refs):
            diagnostics.append(_diag("INVALID_SCRIPT_MAPPING", "beat script_refs must be nonempty strings", beat["id"]))
        if not isinstance(beat.get("narrative_function"), str) or not beat["narrative_function"].strip():
            diagnostics.append(_diag("MISSING_NARRATIVE_FUNCTION", "beat requires a narrative task", beat["id"]))
        _refs(beat, "action_refs", action_ids, "action", diagnostics)

    for shot in shots.values():
        if shot.get("scene_ref") not in scenes:
            diagnostics.append(_diag("UNRESOLVED_SCENE", "shot scene_ref", shot["id"]))
        _refs(shot, "beat_refs", set(beats), "beat", diagnostics)
        beat_refs = shot.get("beat_refs", [])
        if isinstance(beat_refs, list):
            for beat_id in beat_refs:
                beat = beats.get(beat_id) if isinstance(beat_id, str) else None
                if beat is not None and beat.get("scene_ref") != shot.get("scene_ref"):
                    diagnostics.append(_diag(
                        "SHOT_BEAT_SCENE_MISMATCH",
                        "shot and referenced beat must belong to the same scene",
                        {"shot": shot["id"], "beat": beat_id,
                         "shot_scene": shot.get("scene_ref"), "beat_scene": beat.get("scene_ref")}))
        if not shot.get("beat_refs"):
            diagnostics.append(_diag("MISSING_BEAT_MAPPING", "shot requires explicit beat mapping", shot["id"]))
        if not isinstance(shot.get("camera"), dict) or not shot["camera"]:
            diagnostics.append(_diag("MISSING_CAMERA_PROJECTION", "shot requires an explicit camera projection", shot["id"]))
        if "planned_duration" in shot:
            value = shot["planned_duration"]
            if not _valid_seconds(value):
                diagnostics.append(_timing_error("INVALID_DURATION", "invalid planned_duration", shot["id"],
                                                 "shots[].planned_duration", repr(value), "finite seconds >= 0"))
        _refs(shot, "state_event_refs", set(events), "state_event", diagnostics)
        shot_event_refs = shot.get("state_event_refs", [])
        if isinstance(shot_event_refs, list):
            for event_id in shot_event_refs:
                event = events.get(event_id) if isinstance(event_id, str) else None
                view = event.get("shot_or_phase_ref") if event is not None else None
                if event is not None and (not isinstance(view, dict) or
                                          view.get("kind") != "shot" or view.get("id") != shot["id"]):
                    diagnostics.append(_diag(
                        "EVENT_OWNER_MISMATCH",
                        "state event reference must point back to its owning shot",
                        {"owner": shot["id"], "event": event_id, "event_view": view}))
        camera = shot.get("camera")
        if camera is not None and not isinstance(camera, dict):
            diagnostics.append(_diag("INVALID_CAMERA", "camera must be an object", shot["id"]))

    for phase in phases.values():
        _refs(phase, "shot_refs", set(shots), "shot", diagnostics)
        if not phase.get("shot_refs"):
            diagnostics.append(_diag("MISSING_PHASE_SHOT_MAPPING", "phase requires explicit shot mapping", phase["id"]))
        _refs(phase, "state_event_refs", set(events), "state_event", diagnostics)
        phase_event_refs = phase.get("state_event_refs", [])
        if isinstance(phase_event_refs, list):
            for event_id in phase_event_refs:
                event = events.get(event_id) if isinstance(event_id, str) else None
                view = event.get("shot_or_phase_ref") if event is not None else None
                if event is not None and (not isinstance(view, dict) or
                                          view.get("kind") != "phase" or view.get("id") != phase["id"]):
                    diagnostics.append(_diag(
                        "EVENT_OWNER_MISMATCH",
                        "state event reference must point back to its owning phase",
                        {"owner": phase["id"], "event": event_id, "event_view": view}))
        if phase.get("action_ref") is not None and phase["action_ref"] not in action_ids:
            diagnostics.append(_diag("UNRESOLVED_ACTION", "phase action_ref", phase["id"]))
        _check_phase_window(phase, shots, diagnostics)

    for event in events.values():
        if not isinstance(event.get("instance_ref"), str):
            diagnostics.append(_diag("INVALID_REFERENCE_LIST", "state event instance_ref", event["id"]))
        elif event.get("instance_ref") not in instances:
            diagnostics.append(_diag("UNRESOLVED_INSTANCE", "state event instance_ref", event["id"]))
        if not isinstance(event.get("changes"), dict) or not event["changes"]:
            diagnostics.append(_diag("INVALID_STATE_EVENT", "changes must be a nonempty object", event["id"]))
        locator = event.get("source_locator")
        if not isinstance(locator, dict) or not locator:
            diagnostics.append(_diag("MISSING_SOURCE_LOCATOR", "state event needs source locator", event["id"]))
        order = event.get("story_order")
        if isinstance(order, bool) or not isinstance(order, int) or order < 0:
            diagnostics.append(_diag("INVALID_STORY_ORDER", "state event requires a nonnegative integer story_order", event["id"]))
        view = event.get("shot_or_phase_ref")
        if not isinstance(view, dict) or view.get("kind") not in {"shot", "phase"} or not isinstance(view.get("id"), str):
            diagnostics.append(_diag("INVALID_EVENT_VIEW_REF", "state event requires an explicit shot or phase reference", event["id"]))
        elif view["id"] not in (shots if view["kind"] == "shot" else phases):
            diagnostics.append(_diag("UNRESOLVED_EVENT_VIEW_REF", "state event view reference", event["id"]))
        else:
            owner = shots[view["id"]] if view["kind"] == "shot" else phases[view["id"]]
            backrefs = owner.get("state_event_refs", [])
            if not isinstance(backrefs, list):
                diagnostics.append(_diag("INVALID_REFERENCE_LIST", "state_event_refs must be a list", event["id"]))
            elif event["id"] not in backrefs:
                diagnostics.append(_diag("EVENT_VIEW_BACKREF_MISSING", "shot/phase must reference the state event", event["id"]))

    for panel in panels.values():
        refs = panel.get("source_refs", [])
        if not isinstance(refs, list) or not refs:
            diagnostics.append(_diag("MISSING_PANEL_SOURCE", "panel requires explicit source_refs", panel["id"]))
            continue
        for ref in refs:
            if not isinstance(ref, dict) or ref.get("kind") not in {"shot", "phase", "beat"} or not isinstance(ref.get("id"), str):
                diagnostics.append(_diag("INVALID_PANEL_SOURCE", "source ref requires kind and id", panel["id"]))
                continue
            target = {"shot": shots, "phase": phases, "beat": beats}[ref["kind"]]
            if ref["id"] not in target:
                diagnostics.append(_diag("UNRESOLVED_PANEL_SOURCE", "exact source ID required; no range inference", panel["id"]))
        projection = panel.get("projection_ref")
        if projection is not None:
            if not isinstance(projection, dict) or projection.get("kind") not in {"shot", "phase"} or not isinstance(projection.get("id"), str):
                diagnostics.append(_diag("INVALID_PROJECTION_REF", "projection_ref requires kind and id", panel["id"]))
            elif projection["id"] not in (shots if projection["kind"] == "shot" else phases):
                diagnostics.append(_diag("UNRESOLVED_PROJECTION_REF", "projection_ref", panel["id"]))
        if panel.get("selection_kind") not in {"production", "story_deduction", "manual_previs", "line_art", "action_previs"}:
            diagnostics.append(_diag("INVALID_PANEL_KIND", "unknown selection_kind", panel["id"]))
        # A panel is a visual view, not an edit point.
        if panel.get("creates_cut") is True:
            diagnostics.append(_diag("PANEL_IMPLICIT_CUT", "panel boundary cannot create a cut", panel["id"]))

    status = "ERROR" if diagnostics else "OK"
    return {"status": status, "diagnostics": diagnostics,
            "coverage": {"scenes": len(scenes), "beats": len(beats), "shots": len(shots),
                         "phases": len(phases), "instances": len(instances),
                         "state_events": len(events), "panels": len(panels)}}


def apply_events(initial_states, events):
    """Apply ordered events atomically per event; return new state and diagnostics.

    Each event uses {instance_ref, changes:{field:{from: old, to: new}}}.
    A missing/unknown current value is not guessed and yields UNVERIFIED.
    """
    states = deepcopy(initial_states)
    diagnostics = []
    if not isinstance(states, dict) or not isinstance(events, list):
        return {"states": states, "diagnostics": [_diag("INVALID_STATE_INPUT", "expected state map and event list")]}
    last_order = None
    for event in events:
        if not isinstance(event, dict) or not isinstance(event.get("instance_ref"), str) or not isinstance(event.get("changes"), dict) or not event.get("changes"):
            diagnostics.append(_diag("INVALID_STATE_EVENT", "event shape"))
            continue
        order = event.get("story_order")
        if isinstance(order, bool) or not isinstance(order, int) or order < 0:
            diagnostics.append(_diag("INVALID_STORY_ORDER", "event requires nonnegative integer story_order", event.get("id")))
            continue
        if last_order is not None and order < last_order:
            diagnostics.append(_diag("EVENT_ORDER_MISMATCH", "events must be supplied in story order", event.get("id")))
            continue
        last_order = order
        instance = event["instance_ref"]
        current = states.get(instance)
        if not isinstance(current, dict):
            diagnostics.append(_diag("UNRESOLVED_INSTANCE", "initial state missing", instance))
            continue
        conflicts, unknown, missing = [], [], []
        for field, transition in event["changes"].items():
            if not isinstance(transition, dict) or "to" not in transition:
                conflicts.append(field)
                continue
            if field not in current or current[field] is None:
                unknown.append(field)
            elif "from" not in transition:
                missing.append(field)
            elif current[field] != transition["from"]:
                conflicts.append(field)
        if unknown:
            diagnostics.append(_diag("STATE_PRECONDITION_UNVERIFIED", "event not applied; current state unknown", {
                "event": event.get("id"), "instance": instance, "fields": unknown}))
            continue
        if conflicts:
            diagnostics.append(_diag("STATE_PRECONDITION_CONFLICT", "event not applied; pre-state mismatch", {
                "event": event.get("id"), "instance": instance, "fields": conflicts}))
            continue
        if missing:
            diagnostics.append(_diag("STATE_PRECONDITION_MISSING", "event not applied; explicit from pre-state required", {
                "event": event.get("id"), "instance": instance, "fields": missing}))
            continue
        # Commit all field updates only after every precondition passed.
        updated = dict(current)
        for field, transition in event["changes"].items():
            updated[field] = transition["to"]
        states[instance] = updated
    return {"states": states, "diagnostics": diagnostics}


SHOT_FIELDS = ("时间预算", "叙事任务", "摄影", "构图", "调度", "表演与动作", "光影", "声音", "台词", "剪辑")
SCENE_FIELDS = ("导演意图", "节拍", "资产", "空间与初始站位", "白模", "光影基准", "声线来源")
_LABEL = re.compile(r"^(" + "|".join(SHOT_FIELDS + SCENE_FIELDS + ("场出口与衔接",)) + r")[：:] *(.*)$")
_EMPTY = re.compile(r"(?:同上|略|待定|待补|占位|沿用(?:已确认)?设计|见上|无|[-—…]+|N/A)[。！ ]*", re.I)


def storyboard_body(source, row, *, returns=None):
    """Read the scene file independently of the scene locator's section depth."""
    from production_records import markdown_index
    from production_state import Error
    loc, board = row["source_locator"], row["payload"]
    scene, shots = board["scene_id"], board["ordered_shots"]
    shot_id, line = None, loc.get("line", 1)

    def reject(field, actual, expected, task="N2D-P11-T04"):
        evidence = dict(path=loc["path"], record_id=row["id"], revision=row["version"]["revision"],
                        scene=scene, shot=shot_id, line=line, task=task)
        message = f"{scene} {shot_id or '场头'} {field} L{line} → {task}"
        raise Error("STORYBOARD_BODY_INVALID", message,
                    diagnostic=dict(field=field, actual=actual, limit=expected, evidence=evidence,
                                    reason=message, responsible_owner="storyboard-development",
                                    required_method=f"按 N2D-P11-TPL-SHOT 修复并复验，返回 {task}"))

    def substantive(name, value):
        if not value or re.search(r"<!--|\[REF:|〔|〕|\{\{|N2D-RECORD", value):
            reject(name, value, "本场本镜的实际内容")
        if (_EMPTY.fullmatch(value) and not (name in ("声音", "台词") and value == "无")):
            reject(name, value, "本场本镜的实际内容")

    lines, headings, fences = markdown_index(source, scene)
    hidden = {i for start, end, _ in fences for i in range(start, end+1)}
    titles = [(n, h) for n, _, h in headings if re.match(r"SC\d{6}(?!-SH)", h)]
    if (len(titles) != 1 or not loc["path"].endswith("/" + scene + ".md")
            or not re.fullmatch(scene + r"[｜|]\s*\S.*", titles[0][1])
            or loc["locator"] != {"heading": titles[0][1], "block": 0}):
        reject("场号与剧情标题", titles, scene, "N2D-P11-T01")
    start, title = titles[0]
    substantive("剧情标题", title[9:].strip())
    marks = [(n, h, h[:15]) for n, _, h in headings if re.match(r"SC\d{6}-SH\d{4}(?!\d)", h)]
    expected = [shot["shot_id"] for shot in shots]
    actual = [mark[2] for mark in marks]
    sequence = [f"{scene}-SH{i+1:04d}" for i in range(len(expected))]
    if not expected or actual != expected or expected != sequence:
        if expected != sequence:
            shot_id = next(a for a, b in zip(expected, sequence) if a != b)
            reject("镜序", expected, sequence)
        i = next((i for i, pair in enumerate(zip(expected, actual)) if pair[0] != pair[1]),
                 min(len(expected), len(actual)))
        shot_id = expected[i] if i < len(expected) else actual[i] if i < len(actual) else None
        line = marks[i][0]+1 if i < len(marks) else len(lines)
        reject("镜序", actual, expected)
    if start >= marks[0][0]:
        reject("场头", title, "先场后镜")

    def labels(begin, end):
        return [(i, m[1], m[2].strip()) for i in range(begin, end)
                if i not in hidden and (m := _LABEL.fullmatch(lines[i].strip()))]

    header = labels(start+1, marks[0][0])
    if tuple(k for _, k, _ in header) != SCENE_FIELDS:
        reject("场头", [k for _, k, _ in header], SCENE_FIELDS, "N2D-P11-T01")
    facts = {}
    for index, name, value in header:
        line = index+1
        substantive(name, value)
        facts[name] = value
    if not re.search(r"图[1-9]\d*\s*[^\W\d_]", facts["资产"]):
        reject("资产", facts["资产"], "固定图号和主体", "N2D-P11-T01")
    if board["white_block_check"]["required"] and not re.search(r"图[1-9]\d*", facts["白模"]):
        reject("白模", facts["白模"], "命中时须有匹配图号", "N2D-P11-T02")

    consumed = set()
    for i, (shot, (begin, heading, shot_id)) in enumerate(zip(shots, marks)):
        line = begin+1
        if shot["locator"] != {"heading": heading, "block": 0}:
            reject("locator", shot["locator"], heading)
        end = marks[i+1][0] if i+1 < len(marks) else len(lines)
        boundary = next((n for n, _, _ in headings if begin < n < end), end)
        fields = labels(begin+1, boundary)
        required = SHOT_FIELDS + (("场出口与衔接",) if i+1 == len(shots) else ())
        for j, name in enumerate(required):
            if j >= len(fields) or fields[j][1] != name:
                reject(name, [k for _, k, _ in fields], required)
            line = fields[j][0]+1
            substantive(name, fields[j][2])
        if len(fields) != len(required):
            reject("重复栏", [k for _, k, _ in fields], required)
        values = {k: v for _, k, v in fields}
        line = fields[0][0]+1
        timing = re.match(r"^(\d+(?:\.\d+)?)\s*(毫秒|ms|秒|s)(?![a-z])", values["时间预算"])
        if not timing or Decimal(timing[1]) * (1 if timing[2] in ("毫秒", "ms") else 1000) != shot["duration_budget_ms"]:
            reject("时间预算", values["时间预算"], shot["duration_budget_ms"], "N2D-P11-T03")
        phases = shot["phase_ids"]
        declared = values["时间预算"].partition("相位")
        if (declared[2].strip().split("、") if declared[1] else []) != phases:
            reject("相位", values["时间预算"], phases, "N2D-P11-T03")
        for ref in shot["professional_refs"]:
            if not isinstance(ref, dict) or not all(isinstance(ref.get(k), str) and ref[k].strip()
                                                    for k in ("task_id", "instance_id", "field", "excerpt")):
                reject("professional_refs", ref, "任务、实例、镜栏和正文摘句")
            key = ref["task_id"], ref["instance_id"], shot_id, ref["field"], ref["excerpt"]
            if (ref["field"] not in SHOT_FIELDS or ref["excerpt"] not in values[ref["field"]]
                    or key in consumed or (returns is not None and key not in returns)):
                reject("professional_refs", key, "同一实例回传至本镜实际栏位", ref["task_id"])
            consumed.add(key)
    if returns is not None and returns != consumed:
        missing = next(iter(returns - consumed))
        shot_id = missing[2]
        reject("professional_refs", missing, "原任务尚未落到正文", missing[0])
    return "".join(lines[start:]).strip()
