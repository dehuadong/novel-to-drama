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
        if panel.get("selection_kind") not in {"director_previs", "production", "story_deduction", "manual_previs", "line_art", "action_previs"}:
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


def storyboard_body(source, row, *, returns=None, bodies=None):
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
        if bodies is not None:
            values["台词"] = "\n".join([values["台词"]] + [
                lines[n].strip() for n in range(fields[8][0]+1, fields[9][0])
                if n not in hidden and lines[n].strip()])
            values["段头"] = [lines[n].strip() for n in range(start, begin)
                              if n not in hidden and lines[n].startswith("段意图 ")]
            values["段末"] = [lines[n].strip() for n in range(fields[9][0]+1, len(lines))
                              if n not in hidden and lines[n].startswith("段落镜 ")]
            values["白模"] = facts["白模"]
            bodies[shot_id] = values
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


INTENT_FIELDS = {"视角": ("叙事任务", "构图"), "轴线": ("调度", "构图"),
                 "核心动机": ("摄影", "剪辑"), "声画节奏": ("声音", "表演与动作"), "段缝": ("剪辑",)}


def _present(value):
    return isinstance(value, str) and value.strip() and not _EMPTY.fullmatch(value.strip())


def _plan_error(where, field, actual, expected):
    from production_state import Error
    message = f"{where} {field}：{actual}，应为 {expected}"
    raise Error("BOARD_PLAN_INVALID", message, diagnostic=dict(
        field=field, evidence=where, actual=actual, limit=expected, reason=message,
        responsible_owner="storyboard-development", required_method="按 N2D-P11-M07 重核源镜与相邻段，恢复原段复验"))


def director_sources(boards):
    """Scene and shot obligations only. No model, SEG or downstream records."""
    sources = {}
    total = 0
    seen = set()
    for row in boards:
        data = row["payload"]
        scene = data["scene_id"]
        shots = data.get("ordered_shots")
        if not shots or "segment_plan" in data or scene in sources:
            _plan_error(scene, "ordered_shots", None, "同版完整源镜，旧稿单独核验")
        spans = []
        for shot in shots:
            key = shot["shot_id"]
            duration = shot.get("duration_budget_ms")
            phases = shot.get("phase_ids")
            if (key in seen or not key.startswith(scene+"-SH") or type(duration) is not int
                    or duration <= 0 or not isinstance(phases, list) or not phases):
                _plan_error(scene, "source", key, "唯一镜号、正时长和相位")
            seen.add(key)
            total += duration
            speech = shot.get("speech")
            if (not isinstance(speech, list) or (speech and not shot.get("present"))
                    or not isinstance(shot.get("present", []), list) or not all(map(_present, shot.get("present", [])))):
                _plan_error(key, "speech", speech, "发声窗和在场者")
            if any(type(shot.get(flag, False)) is not bool for flag in ("keep_next","cut_after")):
                _plan_error(key, "keep_next/cut_after", None, "布尔值")
            for kind in ("speech", "protected"):
                windows = shot.get(kind, [])
                if not isinstance(windows, list) or any(not isinstance(w, dict)
                        or any(type(w.get(k)) is not int for k in ("start_ms","end_ms"))
                        or not 0 <= w["start_ms"] < w["end_ms"] <= duration for w in windows):
                    _plan_error(key, kind, windows, "镜内保护区间")
            points = shot.get("resume_ms", [])
            if not isinstance(points, list) or any(type(x) is not int or not 0 < x < duration for x in points):
                _plan_error(key, "resume_ms", points, "镜内许可位置")
            spans.append(dict(shot_ref=key, start_ms=0, end_ms=duration, phase_refs=phases))
        intents = data.get("source_intents")
        check_intents(scene, intents, spans)
        sources[scene] = dict(id=scene, revision=row["version"]["revision"], spans=spans, intents=intents)
    return dict(source_only=True, segments=sources, entries=[], notices=[], narrative_ms=total)


DIRECTOR_CONTRACT = "director_segments_v1"
DIRECTOR_HEADING = "## 导演生成段与邻缝"
DIRECTOR_FIELDS = ("director_revision", "director_segments", "director_refs", "budget_ms", "planning_contract")


def _director_error(where, field, actual, limit, why, task="N2D-P11-T04"):
    from production_state import Error
    raise Error("BOARD_PLAN_INVALID", f"{where} {field} · {why} → {task}", diagnostic=dict(
        field=field, actual=actual, limit=limit, evidence=where, reason=why,
        requirement_source="storyboard-development/references/director-segment-planning.md#N2D-P11-M10",
        responsible_owner="storyboard-development", required_method=f"回 {task} 核源镜与许可，复查两侧段缝后重跑原门"))


def _phase_windows(shot):
    key, ids, length = shot["shot_id"], shot["phase_ids"], shot["duration_budget_ms"]
    if not ids or not all(_present(x) for x in ids) or len(ids) != len(set(ids)):
        _director_error(key, "phase_ids", ids, "唯一有效相位", "静止镜也须登记稳定状态")
    windows = shot.get("phase_windows")
    if windows is None:
        return [(ids[0], 0, length)] if len(ids) == 1 else []
    if (not isinstance(windows, list) or not all(isinstance(w, dict) for w in windows)
            or [w.get("phase_ref") for w in windows] != ids):
        _director_error(key, "phase_windows", windows, ids, "相位与源序不符")
    result = []
    previous = reached = 0
    for w in windows:
        a, b = w.get("start_ms"), w.get("end_ms")
        if type(a) is not int or type(b) is not int or not previous <= a <= reached or not a < b <= length:
            _director_error(key, "phase_windows", w, [previous, reached, length], "相位漏窗、倒序或越界")
        result.append((w["phase_ref"], a, b))
        previous, reached = a, max(reached, b)
    if reached != length:
        _director_error(key, "phase_windows", reached, length, "漏末相位")
    return result


def _director_states(board, windows):
    """Replay point events once. A point at the seam belongs to the following interval."""
    from production_records import _validate_storyboard_events
    shots = board["ordered_shots"]
    scene = board["scene_id"]
    _validate_storyboard_events(board, scene, {s["shot_id"] for s in shots})
    entry = board["entry_state"]
    if not isinstance(entry, dict):
        _director_error(scene, "entry_state", entry, "场入口", "缺入口")
    states = deepcopy(entry.get("instances", {}))
    if not isinstance(states, dict):
        _director_error(scene, "instances", states, "实例映射", "入口格式")
    spatial = "occupants" in entry or "prop_positions" in entry or board.get("blocking_resets")
    if spatial:
        from production_records import white_state_at
    events = {}
    last = (-1, -1)
    for e in board["state_events"]:
        view = e["shot_or_phase_ref"]
        owners = [i for i, s in enumerate(shots) if (s["shot_id"] == view["id"] if view["kind"] == "shot"
                                                     else view["id"] in s["phase_ids"])]
        at = e.get("at_ms")
        if len(owners) != 1 or type(at) is not int or not _present(e.get("id")):
            _director_error(scene, "state_events", e, "唯一源镜、事件号、镜内 at_ms", "事件时刻未定位")
        i = owners[0]
        key = shots[i]["shot_id"]
        if not 0 <= at <= shots[i]["duration_budget_ms"] or (i, at) < last:
            _director_error(key, "at_ms", at, shots[i]["duration_budget_ms"], "事件越界或倒序")
        if view["kind"] == "phase" and windows[key] and not any(
                p == view["id"] and (a <= at < b or at == b == shots[i]["duration_budget_ms"])
                for p, a, b in windows[key]):
            _director_error(key, "at_ms", at, windows[key], "事件不在归属相位")
        events.setdefault(key, []).append(e)
        last = (i, at)
    snapshots = {}
    for shot in shots:
        key = shot["shot_id"]
        pending = iter(events.get(key, []))
        event = next(pending, None)
        for t in sorted({0, *shot.get("resume_ms", []), shot["duration_budget_ms"]}):
            if spatial:
                point = dict(shot_ref=key, source_interval=dict(start_ms=t))
                snapshot = white_state_at(board, point, include_instances=True)
                snapshots[key, t] = dict(scene_id=scene, **snapshot)
                states = snapshot["instances"]
                continue
            while event and (event["at_ms"] < t or event["at_ms"] == t == shot["duration_budget_ms"]):
                step = apply_events(states, [event])
                if step["diagnostics"]:
                    _director_error(key, "changes", step["diagnostics"], event["id"], "事件前提未成立")
                states = step["states"]
                event = next(pending, None)
            snapshots[key, t] = dict(scene_id=scene, instances=states,
                                     **{k:entry[k] for k in ("scene_ref", "geometry_anchors") if k in entry})
    if "instances" in board.get("exit_state", {}) and board["exit_state"]["instances"] != states:
        _director_error(scene, "exit_state", board["exit_state"]["instances"], states, "末态与事件不符")
    return snapshots, events


def _director_path(points, required, budget, overlap, blocked, frozen, shot_at):
    """Compare feasible paths, crediting only evidenced preferred boundaries."""
    times = sorted(points)
    # A preferred point is either crossed once or used once on a complete path.
    best = {0: (0, 0, 0, 0, 0, ())}
    floor = 0
    if frozen is not None:
        if (not isinstance(frozen, list) or any(type(x) is not int or x not in points for x in frozen)
                or frozen != sorted(set(frozen)) or not frozen or frozen[-1] != times[-1] or 0 in frozen):
            _director_error("UNIT", "boundaries", frozen, times, "已确认边界失效", "N2D-P11-T06")
        required = required.union(frozen)
        times = [0] + frozen
    for j, end in enumerate(times[1:], 1):
        kind = points[end]
        for i in range(j-1, floor-1, -1):
            start = times[i]
            if end-start > budget:
                break
            length = end-start + overlap.get(start, {}).get("duration_ms", 0)
            if start not in best or length > budget:
                continue
            inner, scenes, cuts, count, waste, path = best[start]
            rank = (inner + (kind == "inner"), scenes - (kind == "scene"), cuts - (kind == "cut"),
                    count+1, waste+(budget-length)**2, path+(end,))
            if end not in best or rank < best[end]:
                best[end] = rank
        if end in required:
            floor = j
            if end not in best:
                break
    if times[-1] not in best or not required.issubset(best):
        start = max(best)
        stop = next((t for t in times if t > start), start+budget)
        reasons = [v for t, v in blocked.items() if start < t <= stop]
        _director_error(shot_at(start), "unit_interval",
                        dict(start_ms=start, end_ms=stop, blocked=reasons, tried=[t for t in times if start < t <= stop]),
                        budget, "无合法路径，核镜末、续接、发声保护和重叠成本，不得暗切或加速")
    return list(best[times[-1]][-1])


def _director_grant(decisions, key, target):
    from production_decisions import decision_for
    exact = [d for d in decisions if d.get("key") == key and d.get("scope") == target]
    current = decision_for(exact, key, target)
    if exact and (not current or current["evidence"].strip().rstrip("。！.!") in ("继续", "确认", "同意", "可以")):
        _director_error(target, key, None, "同版明确决定", "决定冲突或证据不足", "N2D-P11-T06")
    return current


def director_payload(row):
    return row["payload"] if "payload" in row else row["data"]


def director_record(row):
    """Normalize a production item and a registered payload without losing edges."""
    loc = row["source_locator"]
    raw = director_payload(row)
    rid = row["id"]
    for key, expected in (("id", rid), ("kind", row["kind"]), ("locator", loc["locator"])):
        if raw.get(key, expected) != expected or row.get(key, expected) != expected:
            _director_error(rid, key, raw.get(key), expected, "记录内外身份冲突")
    data = {k: v for k, v in raw.items() if k not in ("id", "kind", "uses", "locator")}
    if "payload" in row and "data" in row and row["data"] != data:
        _director_error(rid, "data", "payload", "唯一记录正文", "内外正文不一致")
    if loc.get("record_id", rid) != rid:
        _director_error(rid, "record_id", loc["record_id"], rid, "来源定位冲突")
    from production_state import _snapshot
    def edges(refs):
        if not isinstance(refs, list) or any(not isinstance(r, dict) or
                not all(r.get(k) for k in ("scope", "artifact_id", "record_id", "revision")) for r in refs):
            _director_error(rid, "uses", refs, "完整依赖数组", "缺少依赖或版本")
        unique = {_snapshot(r): r for r in refs}
        return [unique[k] for k in sorted(unique)]
    uses = edges(row.get("uses", raw.get("uses")))
    if "uses" in raw and "uses" in row and edges(raw["uses"]) != uses:
        _director_error(rid, "uses", raw["uses"], uses, "记录内外依赖冲突")
    return dict(id=rid, kind=row["kind"], scope=row["scope"], uses=uses,
                source_locator={k:v for k,v in loc.items() if k != "line"},
                data=data)


def director_source(row, body):
    from production_state import _snapshot
    item = director_record(row)
    if item["kind"] != "storyboard":
        _director_error(row["id"], "kind", item["kind"], "storyboard", "源记录类型错误")
    item["data"] = {k:v for k,v in item["data"].items()
                    if k not in DIRECTOR_FIELDS and k not in ("model_key", "video_model")}
    return _snapshot([item, body])


def director_plan(boards, unit, *, revision, decisions=(), texts=None, review_key=None):
    """Build from all approved scenes in inventory order, independent of delivery rows."""
    from production_state import _snapshot
    if not boards or not _present(revision):
        _director_error(unit, "revision", revision, "同版非空源", "未获得正式场序")
    boards = [b if "payload" in b else dict(b, payload=director_payload(b)) for b in boards]
    source = director_sources(boards)
    scope = boards[0]["scope"]
    target = dict(scope, phase="P11", unit=unit, revision=revision)
    budget_grant = _director_grant(decisions, "director_budget_ms", target)
    budget = budget_grant["value"] if budget_grant else 30000
    if type(budget) is not int or budget <= 0:
        _director_error(unit, "budget_ms", budget, "正整数毫秒", "预算决定无效", "N2D-P11-T06")
    timeline, inputs, snapshots, events, windows = [], [], {}, {}, {}
    offsets, points, required, blocked, overlap = {}, {0: "start"}, set(), {}, {}
    pending, proof = [], {}
    clock = 0
    for index, board in enumerate(boards):
        data, loc = board["payload"], board["source_locator"]
        scene = data["scene_id"]
        if (board["scope"] != scope or data.get("unit", unit) != unit
                or data.get("planning_contract", DIRECTOR_CONTRACT) != DIRECTOR_CONTRACT):
            _director_error(scene, "scope", board["scope"], target, "跨工作线、单元或版本")
        body = texts[scene] if texts is not None else ""
        ref = dict(scope=scope, artifact_id=loc["artifact_id"], record_id=board["id"],
                   revision=board["version"]["revision"], locator=loc.get("locator"),
                   source_revision=director_source(board, body))
        inputs.append(ref["source_revision"])
        shots = data["ordered_shots"]
        for n, shot in enumerate(shots):
            key, duration = shot["shot_id"], shot["duration_budget_ms"]
            windows[key] = _phase_windows(shot)
            offsets[key] = clock
            timeline.append((clock, clock+duration, shot, scene, ref))
            resumes = shot.get("resume_ms", [])
            if resumes != sorted(set(resumes)):
                _director_error(key, "resume_ms", resumes, sorted(set(resumes)), "许可须按镜内时序唯一登记")
            notes = shot.get("resume_evidence", {})
            if not isinstance(notes, dict) or set(notes) - set(map(str, resumes)):
                _director_error(key, "resume_evidence", notes, resumes, "无对应许可")
            for at in resumes:
                t = clock+at
                locks = [w for w in shot["speech"] + shot.get("protected", []) if w["start_ms"] < at < w["end_ms"]]
                if locks:
                    blocked[t] = dict(shot_ref=key, key_ms=at, windows=locks)
                    continue
                note = notes.get(str(at))
                fields = ("basis", "action", "focus", "motion", "sound", "constraint")
                if not isinstance(note, dict) or not all(_present(note.get(k)) for k in fields):
                    pending.append([key, at, "许可依据"])
                elif texts is not None:
                    heading = re.escape(shot["locator"]["heading"])
                    section = re.search(rf"(?ms)^#{{1,6}}[ \t]+{heading}[ \t]*$.*?(?=^#|\Z)", body)
                    if not section or not any(line.strip().startswith(("剪辑：", "剪辑:"))
                                              and re.search(rf"(?<!\d){at}(?!\d)", line) and note["basis"] in line
                                              for line in section.group().splitlines()):
                        _director_error(key, "resume_evidence", at, note["basis"], "剪辑栏未定位许可")
                if not windows[key]:
                    pending.append([key, at, "相位时窗"])
                proof[t] = note
                points[t] = "inner"
            clock += duration
            between = n == len(shots)-1 and index+1 < len(boards)
            last = between is False and n == len(shots)-1 and index+1 == len(boards)
            if not last and shot.get("keep_next"):
                blocked[clock] = dict(shot_ref=key, keep_next=True)
            else:
                points[clock] = "cut" if shot.get("cut_after") and _present(shot.get("cut_basis")) else "end"
            if between:
                following = boards[index+1]["payload"]["scene_id"]
                cross = data.get("cross_scene")
                if not (isinstance(cross, dict) and cross.get("next_scene") == following and _present(cross.get("basis"))):
                    required.add(clock)
                    if clock not in points:
                        _director_error(key, "keep_next", True, following, "禁止分开且无跨场依据")
                elif _present(cross.get("separate_basis")) and clock in points:
                    points[clock] = "scene"
            if shot.get("handoff") is not None:
                note = shot["handoff"]
                if (not isinstance(note, dict) or note.get("mode") not in ("连续", "换视点", "省略", "换场")
                        or not all(_present(note.get(k)) for k in ("basis","inherit","change","sound","risk"))):
                    _director_error(key, "handoff", note, "方式和承接依据", "段缝依据不完整")
                proof[clock] = note
        states, local_events = _director_states(data, windows)
        snapshots.update(states)
        events.update(local_events)
    # Optional repeated tail consumes budget on the following occurrence only.
    for grant in decisions:
        if grant.get("key") != "segment_overlap" or grant.get("scope", {}).get("unit") != unit:
            continue
        domain = grant["scope"]
        if domain != dict(target, segment=domain.get("segment")):
            continue
        current = _director_grant(decisions, "segment_overlap", domain)
        if current != grant or current["value"] is None:
            continue
        v = current["value"]
        key = v.get("shot_ref") if isinstance(v, dict) else None
        if not isinstance(key, str) or key not in offsets or not _present(v.get("purpose")):
            _director_error(unit, "segment_overlap", v, "同镜时窗与用途", "复用范围错误")
        a, b = v.get("start_ms"), v.get("end_ms")
        if (type(a) is not int or type(b) is not int or not 0 <= a < b or (key, a) not in snapshots
                or (key, b) not in snapshots or offsets[key]+a not in points
                or points.get(offsets[key]+b) != "inner" or offsets[key]+b in overlap):
            _director_error(key, "segment_overlap", v, "许可点间的唯一重复区间", "无复用许可")
        t = offsets[key]+b
        required.add(t)
        overlap[t] = dict(duration_ms=b-a, decision_id=grant["decision_id"], segment=domain["segment"], purpose=v["purpose"])
    required.add(clock)
    source_revision = _snapshot([DIRECTOR_CONTRACT, scope, unit, review_key, inputs, budget,
                                 budget_grant and budget_grant["decision_id"], overlap])
    confirmation = _director_grant(decisions, "director_boundaries", dict(target, revision=source_revision))
    frozen = confirmation["value"] if confirmation else None
    def shot_at(t):
        return next(s["shot_id"] for a, b, s, _, _ in timeline if a <= t < b)
    cuts = _director_path(points, required, budget, overlap, blocked, frozen, shot_at)
    segments = []
    scenes = {sc: dict(director_segments=[], director_refs=[]) for sc in source["segments"]}
    cursor = 0
    for number, end in enumerate(cuts, 1):
        sid = f"SEG{number:06}"
        reuse = overlap.get(cursor)
        start = cursor
        if reuse:
            start -= reuse["duration_ms"]
            if reuse["segment"] != sid or start < segments[-1]["unit_interval"][0]:
                _director_error(sid, "segment_overlap", reuse, cursor, "重复范围不属于前段或授权段号不符")
        spans = []
        owners = []
        for left, right, shot, scene, ref in timeline:
            if left >= end:
                break
            if right <= start:
                continue
            a, b = max(start-left, 0), min(end, right)-left
            key = shot["shot_id"]
            phases = [p for p, x, y in windows[key] if x < b and a < y]
            if not windows[key] and a == 0 and b == right-left:
                phases = shot["phase_ids"]
            span = dict(span_id=f"SP{len(spans)+1}", shot_ref=key, start_ms=a, end_ms=b, phase_refs=phases,
                        event_refs=[e["id"] for e in events.get(key, []) if max(a,cursor-left) <= e["at_ms"]
                                    and (e["at_ms"] < b or e["at_ms"] == b == right-left)],
                        professional_refs=shot.get("professional_refs", []))
            if owners and scene != owners[0]:
                span["board_ref"] = ref
            if not spans and reuse:
                span.update(reuse=reuse)
            spans.append(span)
            owners.append(scene)
        first, last = spans[0], spans[-1]
        handoff = dict(from_segment=segments[-1]["id"] if segments else None, at_ms=cursor,
                       mode="起始" if not cursor else "镜内续接" if points[cursor]=="inner" else
                            "换场" if segments[-1]["exit"]["scene_id"] != owners[0] else "镜末",
                       evidence=proof.get(cursor), source=source["segments"][owners[0]]["intents"]["段缝"])
        segment = dict(id=sid, order=number, unit_interval=[cursor,end], cost_ms=end-start,
                       ordered_spans=spans, entry=snapshots[first["shot_ref"],first["start_ms"]],
                       exit=snapshots[last["shot_ref"],last["end_ms"]], handoff=handoff)
        segments.append(segment)
        scenes[owners[0]]["director_segments"].append(segment)
        for sc in set(owners[1:])-{owners[0]}:
            scenes[sc]["director_refs"].append(dict(id=sid, owner=owners[0]))
        cursor = end
    # Cross-scene file revisions must be rebound and checked, but do not
    # invalidate unchanged content merely because the appendix was published.
    def content_span(span):
        if "board_ref" not in span:
            return span
        return dict(span, board_ref={k:v for k,v in span["board_ref"].items() if k != "revision"})

    content = [dict(seg, ordered_spans=[content_span(span) for span in seg["ordered_spans"]])
               for seg in segments]
    version = None if pending else "director-"+_snapshot(
        [source_revision, cuts, content, confirmation and confirmation["decision_id"]])
    for output in scenes.values():
        output.update(planning_contract=DIRECTOR_CONTRACT, director_revision=version, budget_ms=budget)
    decision_ids = [d["decision_id"] for d in (budget_grant, confirmation) if d]
    decision_ids.extend(overlap[t]["decision_id"] for t in sorted(overlap))
    return dict(director_revision=version, source_revision=source_revision, budget_ms=budget, decision_ids=decision_ids,
                boundaries=cuts, pending=pending, narrative_ms=clock,
                cost_ms=sum(s["cost_ms"] for s in segments), scenes=scenes)


def director_documents(root, boards):
    from production_records import digest, markdown_index
    from production_state import inside
    texts, sections = {}, {}
    for row in boards:
        payload = director_payload(row)
        scene = payload["scene_id"]
        path = row["source_locator"]["path"]
        raw = inside(root, path).read_bytes()
        if digest(raw) != row["version"]["sha256"]:
            _director_error(path, "sha256", digest(raw), row["version"]["sha256"], "场稿变更")
        lines, headings, _ = markdown_index(raw.decode("utf-8"), scene)
        marks = [i for i, level, title in headings if level == 2 and "## " + title == DIRECTOR_HEADING]
        if not marks:
            texts[scene], sections[scene] = "".join(lines).rstrip(), ""
            continue
        start = marks[0]
        footer = "".join(lines[start+1:]).strip("\r\n").replace("\r\n", "\n")
        try:
            expected = director_footer(payload)
        except (KeyError, TypeError, ValueError, IndexError):
            expected = None
        if (len(marks) != 1 or headings[-1][0] != start or lines[start].rstrip() != DIRECTOR_HEADING
                or not footer or footer != expected
                or len(footer.splitlines()) != len(payload["director_segments"]) + len(payload["director_refs"])):
            _director_error(scene, "heading", marks, "唯一末节与配对段稿一致", "伪造、错位或损坏的段表", "N2D-P11-T06")
        texts[scene], sections[scene] = "".join(lines[:start]).rstrip(), footer
    return texts, sections


def director_footer(output):
    lines = []
    for seg in output["director_segments"]:
        windows = "、".join(f'{s["shot_ref"]}[{s["start_ms"]},{s["end_ms"]})' for s in seg["ordered_spans"])
        a, b = seg["unit_interval"]
        lines.append(f'{seg["id"]}｜{windows}｜单元[{a},{b})｜占用{seg["cost_ms"]}/{output["budget_ms"]}ms｜'
                     + "｜".join(seg["review"][k] for k in ("reason", "inherit", "change", "interface", "risk")))
    lines.extend(f'承接 {r["owner"]}｜{r["id"]}' for r in output["director_refs"])
    return "\n".join(lines)


def registered_director_plan(root, data, state, unit, boards, *, review_key, verify=False):
    """Only consume the source portion of each file when deriving the revision."""
    from production_decisions import phase_scope
    from production_state import _snapshot
    if not _present(review_key):
        _director_error(unit, "review_key", review_key, "同版源摘要", "缺源镜依据", "N2D-P11-T05")
    texts, sections = director_documents(root, boards)
    revision = phase_scope(data, state, "P11", boards[0]["scope"]["workline"])["revision"]
    plan = director_plan(boards, unit, revision=revision or data["script_input"]["revision"],
                         decisions=state.get("decisions", []), texts=texts, review_key=review_key)
    if not verify:
        return plan
    if not plan["director_revision"]:
        _director_error(unit, "resume_evidence", plan["pending"], "相位与许可齐备", "仅有候选")
    for board in boards:
        p = director_payload(board)
        scene = p["scene_id"]
        wanted = plan["scenes"][scene]
        actual = p.get("director_segments")
        if not isinstance(actual, list) or len(actual) != len(wanted["director_segments"]):
            _director_error(scene, "director_segments", actual, len(wanted["director_segments"]), "漏段或多交", "N2D-P11-T06")
        for item, expected in zip(actual, wanted["director_segments"]):
            review = item.get("review") if isinstance(item, dict) else None
            keys = ("reason", "inherit", "change", "interface", "risk")
            if (not isinstance(review, dict) or set(review) != set(keys)
                    or any(not _present(v) or "\n" in v or "｜" in v for v in review.values())):
                _director_error(expected["id"], "review", review, keys, "未复核邻缝", "N2D-P11-T06")
            expected["review"] = review
            for key in expected.keys() | item.keys():
                if key not in item or key not in expected or _snapshot(item[key]) != _snapshot(expected[key]):
                    _director_error(expected["id"], key, item.get(key), expected.get(key), "源序、成本或承接不符", "N2D-P11-T06")
        for key in ("planning_contract", "budget_ms", "director_refs"):
            if _snapshot(p.get(key)) != _snapshot(wanted[key]):
                _director_error(scene, key, p.get(key), wanted[key], "归属或预算错误", "N2D-P11-T06")
        footer = director_footer(wanted)
        if sections[scene] != footer:
            _director_error(scene, DIRECTOR_HEADING, sections[scene], footer, "末节与配对段稿不符", "N2D-P11-T06")
    for board in boards:
        p = director_payload(board)
        if p.get("director_revision") != plan["director_revision"]:
            _director_error(p["scene_id"], "director_revision", p.get("director_revision"),
                            plan["director_revision"], "导演段已过期", "N2D-P11-T06")
    return plan


def check_intents(where, intents, spans):
    if not isinstance(intents, dict) or intents.keys() != INTENT_FIELDS.keys():
        _plan_error(where, "intents", intents, list(INTENT_FIELDS))
    for name, link in intents.items():
        if (not isinstance(link, dict) or link.get("shot_ref") not in [s["shot_ref"] for s in spans]
                or link.get("field") not in INTENT_FIELDS[name]
                or not all(_present(link.get(k)) for k in ("reason","excerpt"))):
            _plan_error(where, name, link, "镜号、决定、对应栏位及实际摘句")


def segment_plan(boards, limit_ms, *, decisions=(), unit=None, execution=None):
    """Expand the ordered source scenes independently of video and panel availability."""
    from production_decisions import decision_for
    from production_state import Error
    if limit_ms is None:
        raise Error("BOARD_PLAN_UNKNOWN", f"{unit} 未核模型时长")
    if not boards:
        _plan_error(unit, "scene", [], "同版正式场稿")
    scope = boards[0]["scope"]
    shots, owners, segments = {}, {}, []
    for row in boards:
        data = row["payload"]
        scene = data["scene_id"]
        if row["scope"] != scope or (execution is None and not isinstance(data.get("segment_plan"), list)):
            _plan_error(scene, "segment_plan", None, "同工作线首镜场的段计划，续场可为空列表")
        for shot in data["ordered_shots"]:
            key = shot["shot_id"]
            if key in shots or not key.startswith(scene + "-SH"):
                _plan_error(scene, "shot_id", key, "本场唯一源镜")
            shots[key], owners[key] = shot, row
        if execution is None:
            segments.extend((row, seg) for seg in data["segment_plan"])
    if execution is not None:
        for segment in execution:
            owner = owners.get(segment["spans"][0]["shot_ref"])
            if not owner:
                _plan_error(unit, "shot_ref", segment["id"], "同版源镜")
            segments.append((owner, segment))
    order = list(shots)
    cursor = end = narrative_ms = 0
    phases, result, notices = [], {}, []
    previous = None
    for seq, (owner, seg) in enumerate(segments, 1):
        if not isinstance(seg, dict):
            _plan_error(unit, "segment_plan", seq, "段记录")
        sid = seg.get("id")
        where = f"{unit}/{owner['payload']['scene_id']}/{sid}"
        if (not isinstance(sid, str) or not re.fullmatch(r"SEG[0-9]{6}", sid)
                or sid == "SEG000000" or sid in result or seg.get("order") != seq or type(seg["order"]) is not int):
            _plan_error(where, "id/order", sid, seq)
        for name in ("strategy", "cut", "entry", "exit", "revision"):
            if not _present(seg.get(name)):
                _plan_error(where, name, seg.get(name), "可定位的段界依据")
        if execution is None and seg["revision"] != owner["version"]["revision"]:
            _plan_error(where, "revision", seg["revision"], owner["version"]["revision"])
        if previous and (seg["entry"] != previous["exit"] or not _present(seg.get("handoff"))):
            _plan_error(where, "handoff", seg["entry"], previous["exit"])
        spans = seg.get("spans")
        if not isinstance(spans, list) or not spans:
            _plan_error(where, "spans", spans, "非空源镜区间")
        elapsed, dialogue, people, relation = 0, set(), set(), False
        for number, span in enumerate(spans, 1):
            pos = f"{where}/{number}"
            if not isinstance(span, dict):
                _plan_error(pos, "span", span, "源镜出现项")
            key = span.get("shot_ref")
            if cursor == len(order) or order[cursor] != key:
                _plan_error(pos, "shot_ref", key, order[cursor:cursor+1])
            shot, source = shots[key], owners[key]
            if number == 1 and source is not owner:
                _plan_error(pos, "owner", owner["id"], source["id"])
            if source is not owner:
                ref = dict(scope=scope, artifact_id=source["source_locator"]["artifact_id"],
                           record_id=source["id"], revision=source["version"]["revision"])
                if span.get("board_ref") != ref:
                    _plan_error(pos, "board_ref", span.get("board_ref"), ref)
            a, b = span.get("start_ms"), span.get("end_ms")
            duration = shot.get("duration_budget_ms")
            if duration is None:
                raise Error("BOARD_PLAN_UNKNOWN", f"{pos} 未核镜头时长")
            if (any(type(n) is not int for n in (a,b,duration)) or not 0 <= a < b <= duration
                    or a > end or b <= end):
                _plan_error(pos, key, [a,b], [end,duration])
            if execution is not None:
                for point in (a, b):
                    if point not in (0, duration) and (point not in shot.get("resume_ms", [])
                            or any(w["start_ms"] < point < w["end_ms"] for w in shot.get("protected", []))):
                        _plan_error(pos, "resume_ms", point, "仅用未受保护的许可位置")
                if number == 1 and previous and not a and shots[order[cursor-1]].get("keep_next"):
                    _plan_error(pos, "keep_next", key, "保护相邻源镜")
            if a < end:
                target = dict(scope, phase="P12" if execution is not None else "P11", unit=unit, segment=sid, revision=seg["revision"])
                grant = decision_for(list(decisions), "segment_overlap", target)
                expected = dict(shot_ref=key, start_ms=a, end_ms=end, purpose=span.get("purpose"))
                if (number != 1 or not grant or grant["scope"] != target or not _present(span.get("purpose"))
                        or grant["decision_id"] != span.get("decision_id") or grant["value"] != expected):
                    _plan_error(pos, "overlap", [a,end], "用户批准的跨段重复区间与用途")
            if (a or b != duration) and not _present(span.get("handoff")):
                _plan_error(pos, "handoff", key, "镜内断点的动作及声音交接")
            ids = span.get("phase_refs")
            if (not isinstance(ids, list) or any(p not in shot["phase_ids"] for p in ids)
                    or len(ids) != len(set(ids))):
                _plan_error(pos, "phase_refs", ids, shot["phase_ids"])
            for p in ids:
                if not phases or phases[-1] != p:
                    phases.append(p)
            speech = shot.get("speech")
            if not isinstance(speech, list):
                raise Error("BOARD_PLAN_UNKNOWN", f"{pos} 未核发声窗")
            for event in speech:
                if (not isinstance(event, dict) or any(type(event.get(t)) is not int for t in ("start_ms","end_ms"))
                        or not 0 <= event["start_ms"] < event["end_ms"] <= duration):
                    _plan_error(pos, "speech", event, "镜内实际发声窗")
                if event["start_ms"] < b and event["end_ms"] > a:
                    if event["start_ms"] < a or event["end_ms"] > b:
                        _plan_error(pos, "speech", event, "不得切断发声")
                    dialogue.add(key)
                    present = shot.get("present")
                    if not isinstance(present, list) or not present or not all(map(_present, present)):
                        raise Error("BOARD_PLAN_UNKNOWN", f"{pos} 未核台词镜在场关系")
                    people.update(present)
            visible = shot.get("present", [])
            if not isinstance(visible, list) or not all(map(_present, visible)):
                _plan_error(pos, "present", visible, "本镜在场者")
            relation |= shot.get("relation") in ("过肩反打","双人同框") and len(set(visible)) >= 2
            elapsed += b-a
            narrative_ms += b-end
            end = b
            if end == duration:
                if phases != shot["phase_ids"]:
                    _plan_error(pos, "phase_refs", phases, shot["phase_ids"])
                cursor, end, phases = cursor+1, 0, []
        if elapsed > limit_ms:
            _plan_error(where, "duration_ms", elapsed, limit_ms)
        if len(dialogue) >= 6 and not relation:
            exception = seg.get("exception")
            if exception is not None and (exception not in ("对镜独白","远程通话","对方离场")
                                          or not _present(seg.get("basis"))):
                _plan_error(where, "exception", exception, "情境及源镜依据")
            if not exception and len(people) >= 2:
                notices.append(dict(code="BOARD_RELATION_MISSING",status="WARN", field="relation", evidence=where,
                                    actual=len(dialogue), limit=6, reason="复核过肩反打或同框，核听者视线与反应"))
        check_intents(where, seg.get("intents"), spans)
        result[sid] = seg
        previous = seg
    if cursor != len(order) or not result:
        _plan_error(unit, "coverage", [order[cursor:],end], "按场镜顺序完整覆盖")
    return dict(segments=result, narrative_ms=narrative_ms, notices=notices)


def verify_plan_text(boards, plan, bodies):
    """Resolve intent and performance evidence in the actual human-readable shot fields."""
    for row in boards:
        for shot in row["payload"]["ordered_shots"]:
            key = shot["shot_id"]
            values = bodies[key]
            lines = values["台词"]
            events = shot["speech"]
            if (lines == "无") != (not events):
                _plan_error(key, "speech", lines, "逐句发声窗，空镜无台词")
            relation = shot.get("relation")
            if relation and (relation not in ("过肩反打", "双人同框") or not any(
                    relation in values[field] for field in ("调度", "构图", "摄影"))):
                _plan_error(key, "relation", relation, "实写关系镜")
            spoken = lines.splitlines() if lines != "无" else []
            if len(spoken) != len(events):
                _plan_error(key, "speech", len(events), "逐句对应发声窗")
            for line, event in zip(spoken, events):
                quote, stress = event.get("quote"), event.get("stress")
                if _present(quote) and quote not in line:
                    from production_state import Error
                    raise Error("SOURCE_SPEECH_MISSING", f"{key} 原句缺失 {quote}")
                if (not _present(quote) or not _present(stress) or stress not in quote
                        or line.count("主重音") != 1 or "主重音"+stress not in line
                        or not _present(event.get("reaction")) or event["reaction"] not in values["表演与动作"]):
                    _plan_error(key, "stress/reaction", event, "原句主重音及反应摘句")
    for sid, segment in plan["segments"].items():
        links = segment["intents"]
        head = "段意图 " + sid + "".join(f"｜{k}：{links[k]['reason']}" for k in INTENT_FIELDS)
        tail = "段落镜 " + sid + "".join(
            f"｜{k}：{links[k]['shot_ref']}·{links[k]['field']}" for k in INTENT_FIELDS)
        labels = () if plan.get("source_only") or plan.get("execution") else (("段头", 0, head), ("段末", -1, tail))
        for tag, index, expected in labels:
            lines = bodies[segment["spans"][index]["shot_ref"]][tag]
            if [line for line in lines if line.startswith(expected[:13])] != [expected]:
                _plan_error(sid, tag, lines, expected)
        if "exception" in segment:
            basis = segment.get("basis")
            if segment["exception"] not in ("对镜独白", "远程通话", "对方离场") or not _present(basis) or not any(
                    basis in bodies[span["shot_ref"]][field] for span in segment["spans"]
                    for field in ("调度", "叙事任务", "表演与动作")):
                _plan_error(sid, "basis", basis, "例外情境的实际镜行摘句")
        for name, link in segment["intents"].items():
            values = bodies[link["shot_ref"]]
            if link["excerpt"] not in values[link["field"]]:
                _plan_error(sid, name, link, "实际镜栏原文")


def verify_entry_text(entries, bodies):
    """Reconcile the scene summary and each changed placement with the source shot."""
    from production_state import Error
    previous = {}
    for entry in entries:
        scene = entry["scene_id"]
        values = bodies[entry["shot_ref"]]
        figure = entry["figure_number"]
        text = values["调度"]
        if scene not in previous or previous[scene] == figure:
            text += " " + values["白模"]
        if ("待补站位" in text or not re.search(rf"图{figure}(?![0-9])", text)):
            where = {k:entry[k] for k in ("unit","scene_id","segment_id","occurrence","shot_ref","start_ms") if k in entry}
            raise Error("WHITE_BLOCK_ENTRY_STATE_MISMATCH", f"{where} 请回原镜登记图{figure}",
                        diagnostic=dict(field="调度",actual=text,limit=f"图{figure}",evidence=where))
        previous[scene] = figure


def entry_signature(state):
    """Physical facts only. Marker continuity is checked separately across the workline."""
    import json
    def ordered(items, omit=()):
        return sorted(json.dumps({k: v for k, v in item.items() if k not in omit},
                                 ensure_ascii=False, sort_keys=True)
                      for item in items)
    return (state["scene_ref"], state["geometry_anchors"], state.get("geometry_revision"),
            ordered(state["occupants"], ("marker_color", "marker_carrier", "gaze_target")),
            ordered(state["prop_positions"]))


def entry_points(boards, segments, unit, *, source_only=False):
    """Project each occurrence on its source clock, including a return to a prior scene."""
    from production_records import white_state_at, validate_placement
    scenes = {r["payload"]["scene_id"]: r["payload"] for r in boards}
    for sid, segment in segments.items():
        previous = None
        for index, span in enumerate(segment["spans"], 1):
            scene = span["shot_ref"].split("-SH")[0]
            board = scenes[scene]
            check = board["white_block_check"]
            if not check["required"]:
                previous = None
                continue
            state = white_state_at(board, dict(span, source_interval=span))
            validate_placement(state)
            signature = (scene, entry_signature(state))
            if signature != previous:
                # A director's shot has its own clock, not a generation occurrence.
                position = {} if source_only else dict(segment_id=sid, occurrence=index)
                binding = span.get("entry_ref")
                if source_only:
                    shot = next(s for s in board["ordered_shots"] if s["shot_id"] == span["shot_ref"])
                    white, layout = shot.get("entry_white_ref"), shot.get("entry_layout_ref")
                    if (white and layout or white and check.get("scene_scheme") == "fused"
                            or layout and check.get("scene_scheme") == "separate"):
                        _director_error(span["shot_ref"], "scene_scheme", check.get("scene_scheme"),
                                        "单一方案", "白模与融合入口混用", "N2D-P11-T02")
                    binding = layout or white or binding
                yield dict(unit=unit, **position, scene_id=scene,
                           shot_ref=span["shot_ref"], phase_refs=span["phase_refs"],
                           start_ms=span["start_ms"], revision=segment["revision"],
                           state=state, binding=binding,
                           scheme=check.get("scene_scheme"))
            previous = signature
