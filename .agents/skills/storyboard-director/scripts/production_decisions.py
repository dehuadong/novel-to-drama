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
    if any(d["key"] in BATCH_KEYS for d in decisions) and project_id:
        batch_history(dict(production_project_id=project_id, decisions=decisions))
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


def require_scene_scheme(decisions, scope, check):
    """A narrower explicit decision controls only its own geometry."""
    import re
    scene = check["scene_id"]
    target = dict(scope, scene_id=scene, geometry_revision=check.get("geometry_revision"))
    applicable = [d for d in decisions if d.get("key") == "scene_scheme"
                  and _covers("scene_scheme", d["scope"], target)]
    domains = ({"project", "workline", "scene_id", "geometry_revision"},
               {"project", "workline"}, {"project"})
    for axes in domains:
        group = [d for d in applicable if d["scope"].keys() == axes]
        if group:
            decision = decision_for(group, "scene_scheme", target)
            break
    else:
        decision = None
    scheme = check.get("scene_scheme")
    if (not decision or decision["decision_id"] != check.get("decision_id")
            or scheme not in ("single", "separate", "fused")
            or decision.get("value") not in (scheme, "delegated")
            or re.fullmatch(r"\s*(?:(?:选择?|方案|第)*[一二三123①②③]号?|继续|可以|确认|同意)[。.]?\s*",
                            decision["evidence"])
            or (scheme == "single" and check["required"])
            or ("WB07" in check["trigger_codes"] and scheme != "separate")):
        raise Error("NEEDS_DECISION", f"{scene}: scene_scheme")


def standalone_storyboard_scope(decisions):
    """A no-config, read-only resource request can name one unambiguous domain."""
    scopes = [d["scope"] for d in decisions if d["key"] == "storyboard_artifact"
              and d["scope"].get("phase") == "P11"]
    if not scopes or any(scope != scopes[0] for scope in scopes):
        return {}
    return {k: scopes[0].get(k) for k in ("project", "phase", "workline")}


# Closed rule identifiers bind identity only. Capacities belong to the registry.
DEFAULT_VIDEO_PATHS = {"seedance25-v1": "seedance25"}


def _default_path_problem(config, reference, decisions, target):
    if (reference.get("source") != "default_execution_path" or "decision_id" in reference
            or DEFAULT_VIDEO_PATHS.get(reference.get("policy_ref")) != reference.get("model_key")):
        return "invalid default execution rule, model or mixed authority"
    scope = config.get("scope", {})
    if "P12" not in scope.get("enabled_phases", []):
        return "the project does not enable P12"
    note = scope.get("authorization_note")
    grant = decision_for(decisions, "authorization", target)
    if (not grant or grant["decision_id"] != reference.get("authorization_id")
            or not isinstance(note, str) or not note.strip() or note == "withdrawn"
            or grant["value"] != note):
        return "authorization_id must match the active project authorization for P12"
    # Explicit choices, withdrawals and unresolved ties cannot fall back to policy.
    if any(d["key"] == "video_model" and _covers("video_model", d["scope"], target)
           for d in decisions):
        return "resolve the applicable video_model decision before using a default path"
    return None


def execution_decision(config, decisions, state, workline, unit):
    """Select one applicable confirmation. A local withdrawal masks a wider grant."""
    target = phase_scope(config, state or {}, "P12", workline)
    target["revision"] = target["revision"] or config["script_input"]["revision"]
    target["unit"] = unit

    def missing(reason, field="video_model"):
        raise Error("NEEDS_DECISION", "video_model: " + reason, diagnostic=dict(
            field=field, actual=None, limit="用户明确确认模型和模式", evidence=target, reason=reason,
            responsible_owner="storyboard-director", required_method="只补问当前范围缺项，回 N2D-P12-T01 复核",
            requirement_source="storyboard-director/references/p0-production-contract.md#N2D-VIDEO-MODEL-REFERENCE"))

    if not target["workline"] or not unit:
        missing("指定工作线和单元", "unit")
    applicable = {}
    for d in validate_decisions(decisions or [], target["project"]):
        domain = d["scope"]
        if (d["key"] != "video_model" or "project" not in domain or not domain.keys() <= target.keys()
                or ("unit" in domain and "workline" not in domain)
                or any(v != target[k] for k,v in domain.items() if k != "revision")):
            continue
        rank = ("unit" in domain, "workline" in domain, "phase" in domain)
        applicable.setdefault(rank, []).append(d)
    if not applicable:
        missing("确认本次模型与模式")
    candidates = applicable[max(applicable)]
    newest = max(datetime.fromisoformat(d["decided_at"].replace("Z","+00:00")) for d in candidates)
    current = [d for d in candidates if datetime.fromisoformat(d["decided_at"].replace("Z","+00:00")) == newest]
    if len(current) != 1:
        missing("同范围决定冲突")
    decision, = current
    if not _covers("video_model", decision["scope"], target):
        missing("决定适用版本已过期")
    value = decision["value"]
    if (not isinstance(value, dict) or value.get("source") != "confirmed"
            or not isinstance(value.get("model_key"), str) or not value["model_key"].strip()
            or decision["evidence"].strip().rstrip("。！.!") in ("继续","确认","同意","可以","默认","按默认","沉默","未回复")):
        missing("已撤回或缺用户明确指定依据")
    if not isinstance(value.get("mode"), str) or not value["mode"].strip():
        missing("已指定 " + value["model_key"] + "，仅确认模式", "mode")
    if set(value) != {"source","model_key","mode"}:
        missing("模型决定字段不符")
    reference = dict(value, decision_id=decision["decision_id"])
    if "workline" not in decision["scope"] and config["production_spec"].get("video_model") != reference:
        missing("项目引用与最新决定不符")
    return reference, decision


def video_model_decision_problem(project_config, decisions, *, workline=None, state=None):
    """Check either a versioned project path or the original explicit decision binding."""
    reference = (project_config.get("production_spec") or {}).get("video_model")
    if not isinstance(reference, dict):
        return "production_spec.video_model is missing"
    target = phase_scope(project_config, state or {}, "P12", workline)
    if "policy_ref" in reference or "authorization_id" in reference:
        if (state or {}).get("production_project_id") != target["project"]:
            return "default path requires the current project state"
        return _default_path_problem(project_config, reference, decisions or [], target)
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
    latest = decision_for(decisions, "video_model", target)
    if latest is None or latest.get("decision_id") != decision_id:
        return "the referenced video_model decision, not the latest project decision, is configured"
    return None


def require_video_model_decision(project_config, decisions, *, workline=None, state=None):
    """Require a current binding without synthesizing user decisions."""
    problem = video_model_decision_problem(project_config, decisions, workline=workline, state=state)
    if problem is not None:
        raise Error("NEEDS_DECISION", "video_model: " + problem, diagnostic={
            "field": "production_spec.video_model",
            "actual": project_config.get("production_spec", {}).get("video_model"),
            "evidence": phase_scope(project_config, state or {}, "P12", workline),
            "reason": problem})
    return decisions


VISUAL_FIELDS = ("aspect_ratio", "medium")
# Retain historical values on disk, but exclude them from creative decisions.
NON_CREATIVE = {"planning_contract", "video_model", "platform", "target_platform", "release_platform", "publishing_platform",
                "duration", "target_duration", "duration_seconds", "target_duration_seconds",
                "episode_duration", "shot_duration", "segment_duration", "max_duration_seconds",
                "episode_duration_seconds", "shot_duration_seconds", "segment_duration_seconds",
                "duration_ms", "target_duration_ms", "episode_duration_ms", "shot_duration_ms",
                "segment_duration_ms", "shot_duration_budget", "episode_duration_budget",
                "generation_segment_duration", "distribution_platform", "publish_platform"}


def _canonical(field, value):
    if field == "medium" and value == "live-action":
        return "live_action"
    if field == "aspect_ratio" and isinstance(value, str):
        from fractions import Fraction
        import re
        if re.fullmatch(r"[1-9][0-9]*:[1-9][0-9]*", value):
            ratio = Fraction(value.replace(":", "/"))
            return f"{ratio.numerator}:{ratio.denominator}"
    return value


def creative_spec(spec):
    return {key: _canonical(key, value) for key, value in spec.items() if key not in NON_CREATIVE}


def spec_evidence(decisions, target, fields):
    """Project explicit answers separately. A withdrawal invalidates the entire grant."""
    result = {}
    for field in fields:
        records = []
        for d in decisions:
            if d["key"] != "production_requirements":
                continue
            value = d["value"]
            if isinstance(value, dict) and value and field not in value:
                continue
            answer = value.get(field) if isinstance(value, dict) else None
            records.append(dict(d, value=_canonical(field, answer)))
        record = decision_for(records, "production_requirements", target)
        if record and record["value"] is not None:
            result[field] = record
    return result


def confirmed_spec(decisions, target, fields):
    return {field: item["value"] for field, item in spec_evidence(decisions, target, fields).items()}


def project_readiness(data, state, phase, workline=None):
    """Compute outstanding P0-B facts from current evidence, never from question text."""
    target = phase_scope(data, state, phase, workline)
    decisions = state.get("decisions", [])
    missing = []
    for key, expected in (("scope", data["script_input"]["scope"]),
                          ("authorization", data["scope"].get("authorization_note"))):
        actual = dict(target, revision=data["script_input"]["revision"]) if key == "scope" else target
        decision = decision_for(decisions, key, actual)
        if not expected or expected == "withdrawn" or not decision or decision["value"] != expected:
            missing.append(key)
    spec = creative_spec(data["production_spec"])
    fields = list(dict.fromkeys((*VISUAL_FIELDS, *spec)))
    confirmed = confirmed_spec(decisions, target, fields)
    unresolved = [k for k in fields if k not in spec or k not in confirmed or spec[k] != confirmed[k]]
    return {"status": "NEEDS_DECISION" if missing or unresolved else "READY",
            "scope": target, "missing": missing, "unconfirmed_spec": unresolved,
            "resume": {"phase": phase, "task": state.get("current_task"),
                       "script_revision": data["script_input"]["revision"]},
            "confirmed_spec": {k: spec[k] for k in fields if k not in unresolved}}


def panel_methods(value):
    """The existing user decision may commission local work with production off."""
    if not isinstance(value, dict):
        return value
    enabled = value.get("storyboard_artifact")
    selections = value.get("selections")
    if enabled is False and isinstance(selections, list) and any(
            isinstance(item, dict) and item.get("selection_kind") in ("line_art","action_previs","story_deduction")
            for item in selections):
        return True
    return enabled


def director_contract(data):
    version = (data or {}).get("production_spec", {}).get("planning_contract")
    if "planning_contract" in (data or {}).get("production_spec", {}) and version != "director_segments_v1":
        raise Error("BOARD_PLAN_INVALID", "planning_contract")
    return version == "director_segments_v1"


EXTRA_REFS = {"story_deduction": "beat", "line_art": "shot", "action_previs": "phase"}


def _extra_snapshot(item):
    """Complete replacement for one scope. Invalid amendments grant nothing."""
    selections = item.get("value")
    if (not isinstance(selections, list)
            or item["evidence"].strip().rstrip("。！.!") in ("继续", "可以", "确认", "同意")):
        return None
    selected = {}
    for selection in selections:
        if not isinstance(selection, dict):
            return None
        kind, refs = selection.get("selection_kind"), selection.get("scope_refs")
        if (not isinstance(kind, str) or kind not in EXTRA_REFS or kind in selected
                or not isinstance(refs, list) or not refs or not item["scope"].get("scene")):
            return None
        seen = set()
        for ref in refs:
            if (not isinstance(ref, dict) or set(ref) != {"kind", "id"} or ref["kind"] != EXTRA_REFS[kind]
                    or not isinstance(ref["id"], str) or not ref["id"].strip() or ref["id"] in seen):
                return None
            seen.add(ref["id"])
        allowed = {"selection_kind", "scope_refs"}
        if kind == "action_previs" and "interval" in selection:
            allowed.add("interval")
            span = selection["interval"]
            if (not isinstance(span, dict) or set(span) != {"shot_ref", "start_ms", "end_ms"}
                    or not isinstance(span["shot_ref"], str) or not span["shot_ref"].strip()
                    or any(type(span[k]) is not int for k in ("start_ms", "end_ms"))
                    or not 0 <= span["start_ms"] < span["end_ms"]):
                return None
        if set(selection) != allowed:
            return None
        selected[kind] = selection
    return selected


def storyboard_extras(data, state, wl, unit=None, scene=None):
    """Select by consuming revision. A local request never authorizes another scene."""
    target = phase_scope(data, state, "P11", wl)
    target["revision"] = target["revision"] or data.get("script_input", {}).get("revision")
    from production_records import UNIT, SCENE
    import re
    domains = {}
    for item in validate_decisions(state.get("decisions", []), target["project"]):
        if item["key"] != "storyboard_extras":
            continue
        scope = item["scope"]
        if (not target.keys() <= scope.keys() or ("scene" in scope and "unit" not in scope)
                or any(axis in scope and (not isinstance(scope[axis], str) or not re.fullmatch(pattern, scope[axis]))
                       for axis, pattern in (("unit", UNIT), ("scene", SCENE)))
                or not _covers(item["key"], scope, dict(target, unit=unit or scope.get("unit"),
                                                        scene=scene or scope.get("scene")))):
            continue
        domain = (scope.get("unit"), scope.get("scene"))
        when = datetime.fromisoformat(item["decided_at"].replace("Z", "+00:00"))
        domains.setdefault(domain, {}).setdefault(when, []).append(item)
    if scene:
        for key in ((unit, scene), (unit, None), (None, None)):
            if key in domains:
                domains = {key: domains[key]}
                break
    grants = []
    pending = not domains
    for history in domains.values():
        # A retained attachment keeps its evidence across unrelated amendments.
        # A withdrawal, ambiguity or changed range breaks that chain.
        refs, previous = {}, {}
        for when in sorted(history):
            items = history[when]
            choices = _extra_snapshot(items[0]) if len(items) == 1 else None
            refs = {k: (refs[k] if previous.get(k) == v else []) + [items[0]["decision_id"]]
                    for k, v in (choices or {}).items()}
            previous = choices or {}
        if choices is None:
            pending = True
            continue
        item = items[0]
        grants.append(dict(scope=item["scope"], decision_id=item["decision_id"], selections=choices,
                           decision_refs=refs))
    return dict(status="NEEDS_DECISION" if pending else "READY", grants=grants)


def board_scope(data, state, wl, unit=None, segment=None):
    """Resolve one existing user choice. Legacy false only waives the P11 panel."""
    if director_contract(data):
        return dict(status="READY", director_previs=True, decision_id=None)
    target = phase_scope(data, state, "P11", wl)
    if unit:
        target["unit"] = unit
    if segment:
        target["segment"] = segment
    choices = state.get("decisions", [])
    selected = decision_for(choices, "storyboard_artifact", target)
    if selected is None:
        # A conflict needs an explicit, traceable amendment, never list order.
        applicable = [d for d in choices if d["key"] == "storyboard_artifact"
                      and _covers(d["key"], d["scope"], target)]
        if len(applicable) == 2:
            first, last = sorted(applicable, key=lambda d: datetime.fromisoformat(d["decided_at"].replace("Z","+00:00")))
            value = last["value"]
            if (isinstance(value, dict) and value.get("overrides") == first["decision_id"]
                    and first["scope"].items() < last["scope"].items()
                    and datetime.fromisoformat(first["decided_at"].replace("Z","+00:00")) <
                        datetime.fromisoformat(last["decided_at"].replace("Z","+00:00"))):
                selected = last
    if selected and selected["evidence"].strip().rstrip("。！.!") in ("继续", "可以", "确认", "同意"):
        selected = None
    raw = selected.get("value") if selected else None
    value = raw if isinstance(raw, dict) else {"storyboard_artifact": raw}
    production = value.get("storyboard_artifact")
    previs = value.get("final_previs", True)
    if (type(production) is not bool or type(previs) is not bool or value.get("status") == "withdrawn"
            or (production and (value.get("basis") not in ("user_confirmed","user_delegated")
                                or not value.get("selections")))):
        return dict(status="NEEDS_DECISION", production=None, final_previs=None, decision_id=None)
    return dict(status="READY", decision_id=selected["decision_id"], production=production, final_previs=previs,
                panel_methods=panel_methods(value))


def board_duties(data, state, wl, unit, segment, scenes):
    """Only reduce an obligation against a live grant or a scoped professional finding."""
    sid = segment["id"]
    # Before compilation the key is a scene, so a segment grant cannot waive source cells.
    choice = board_scope(data, state, wl, unit, sid if sid.startswith("SEG") else None)
    if choice.get("director_previs"):
        raise Error("BOARD_SCOPE_PENDING", f"{unit}/{sid} 尚未开放新版下游组板")
    if choice["status"] != "READY":
        raise Error("BOARD_SCOPE_PENDING", f"{unit}/{sid} storyboard_artifact NEEDS_DECISION")
    decision = next(d for d in state["decisions"] if d["decision_id"] == choice["decision_id"])
    value = decision["value"]
    named = value.get("required_segments", []) if isinstance(value, dict) else []
    if not isinstance(named, list):
        raise Error("BOARD_SCOPE_INVALID", sid)
    exemptions = segment.get("exemptions", [])
    if not isinstance(exemptions, list):
        raise Error("BOARD_SCOPE_INVALID", sid)
    for item in exemptions:
        if (not isinstance(item, dict) or item.get("revision") != segment["revision"]
                or item.get("segment") != sid or item.get("unit") != unit or sid in named
                or not all(isinstance(item.get(k), str) and item[k].strip() for k in ("reason","owner","basis"))):
            raise Error("BOARD_SCOPE_INVALID", f"{unit}/{sid} 例外缺证或已点名")
        kind = item.get("kind")
        low = segment.get("scene_type")
        count = segment.get("max_in_frame")
        if (kind not in ("production","final_previs") or choice[kind] is not True
                or len(segment["spans"]) != 1 or low not in ("纯过渡","纯空镜","纯字幕")
                or (kind == "production" and low != "纯过渡")
                or (kind == "final_previs" and (len(scenes) != 1 or type(count) is not int or not 0 <= count < 3))):
            raise Error("BOARD_SCOPE_INVALID", f"{unit}/{sid} {kind} 不满足逐段例外")
        choice[kind] = False
    return choice


BATCH_KEYS = ("batch_scope", "batch_accept", "batch_reopen")


def batch_history(state):
    """Replay append-only user decisions. Local receipts never change phase flags."""
    grants, active = {}, {}
    for d in state.get("decisions", []):
        if d["key"] not in BATCH_KEYS:
            continue
        key, ident, scope, value = d["key"], d["decision_id"], d["scope"], d["value"]
        if (not isinstance(value, dict) or scope.get("project") != state["production_project_id"]
                or not all(isinstance(scope.get(k), str) and scope[k].strip()
                           for k in ("workline", "revision", "phase"))):
            raise Error("INVALID_BATCH", ident)
        if key == "batch_scope":
            if (value.get("purpose") not in ("produce", "review", "accept")
                    or not isinstance(value.get("unit_ids"), list) or not value["unit_ids"]
                    or not all(isinstance(u, str) and u for u in value["unit_ids"])
                    or not isinstance(value.get("task"), str)
                    or not value["task"].startswith("N2D-" + scope["phase"] + "-")
                    or not value.get("scenes") or not value.get("script_sha256")):
                raise Error("INVALID_BATCH", ident)
            grants[ident] = d
            continue
        if key == "batch_accept":
            if not isinstance(value.get("scope_id"), str):
                raise Error("INVALID_BATCH", ident)
            parent = grants.get(value.get("scope_id"))
            if (not parent or parent["scope"] != scope or parent["value"]["purpose"] != "accept"
                    or parent["value"].get("scene") or not isinstance(value.get("units"), dict)
                    or set(value["units"]) != set(parent["value"]["unit_ids"])
                    or not isinstance(value.get("pins"), list) or not value["pins"]
                    or not isinstance(value.get("edges"), list)
                    or any(r["value"]["scope_id"] == value["scope_id"] for r in active.values())
                    or not isinstance(value.get("review"), str) or not value["review"].strip()
                    or value.get("grant") != parent["value"]):
                raise Error("BATCH_AUTHORIZATION_REQUIRED", ident)
            active[ident] = d
        else:
            if not isinstance(value.get("receipt_id"), str):
                raise Error("INVALID_BATCH", ident)
            receipt = active.get(value.get("receipt_id"))
            if not receipt or receipt["scope"] != scope or value.get("before") != receipt["value"]:
                raise Error("BATCH_REOPEN_MISMATCH", ident)
            del active[value["receipt_id"]]
            del grants[receipt["value"]["scope_id"]]
    return grants, active


def protect_batches(old, new):
    from production_state import _snapshot
    def history(s):
        return [d for d in s.get("decisions", []) if d["key"] in BATCH_KEYS]
    if history(old) != history(new):
        raise Error("BATCH_COMMAND_REQUIRED", "project batch")
    _, active = batch_history(old)
    if not active:
        return
    artifacts = {(a["workline"], a["artifact_id"]): a for a in new["artifacts"]}
    previous = {p["phase"]: p for p in old["phases"]}
    for receipt in active.values():
        phase = receipt["scope"]["phase"]
        if any(p["phase"] == phase and p["lifecycle"] == "accepted"
               and previous[phase]["lifecycle"] != "accepted" for p in new["phases"]):
            raise Error("LOCAL_RECEIPT_NOT_GLOBAL", phase)
        for wl, aid, digest in receipt["value"]["pins"]:
            if _snapshot(artifacts.get((wl, aid))) != digest:
                raise Error("BATCH_REOPEN_REQUIRED", receipt["decision_id"])
