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


STYLE_KEYS = ("visual_style", "style", "style_card")


def style_scope(data, workline):
    return dict(project=data["production_project_id"], workline=workline, phase="P10",
                revision=data["script_input"]["revision"])


def style_error(reason, actual, expected, evidence, field="visual_style"):
    raise Error("BLOCKING_STATIC_INVALID", f"{field}: {reason}", diagnostic=dict(
        field=field, actual=actual, limit=expected, evidence=evidence, reason=reason))


def visual_style(data, state, workline, style, *, writing=None):
    """Resolve one choice. Historical aliases can corroborate it, never grant it."""
    target = style_scope(data, workline)
    ref = style["payload"]["style_ref"]
    expected = {k: ref[k] for k in ("id", "version")}
    decisions = state["decisions"]
    history = [d for d in decisions if d.get("key") in STYLE_KEYS]
    proof = dict(scope=target, source=style["source_locator"], version=style["version"],
                 decisions=[d.get("decision_id") for d in history])

    def reject(reason):
        style_error(reason, history, dict(scope=target, value=expected), proof)

    try:
        validate_decisions(history, target["project"])
    except Error as exc:
        reject(f"{exc.code} {exc}")
    if writing and (writing["key"] != "visual_style" or writing["scope"] != target):
        reject("新决定须精确绑定当前项目、工作线、P10 和剧本修订")
    local = []
    for d in history:
        scope = d["scope"]
        if any(k in scope and scope[k] != v for k, v in target.items()):
            continue
        if scope not in (target, {"project": target["project"]}):
            reject("不能忽略未知限制或推定不完整的决定范围")
        local.append(d)

    def time(d):
        return datetime.fromisoformat(d["decided_at"].replace("Z", "+00:00"))

    canonical = [d for d in local if d["key"] == "visual_style"]
    if not canonical:
        reject("缺适用的用户选定记录，推荐或旧别名不能授权")
    latest = max(map(time, canonical))
    winners = [d for d in canonical if time(d) == latest]
    if len(winners) != 1:
        reject("同刻多条选定记录，须回查原决定")
    choice = winners[0]
    if writing and choice != writing:
        reject("新增记录早于当前决定")
    if choice["scope"] != target:
        # Require independent structured binding of the same original evidence.
        domain = {k: target[k] for k in ("project", "workline", "revision")}
        units = decision_for(decisions, "delivery_units", domain)
        if (not units or units["scope"] != domain or not isinstance(units.get("value"), dict)
                or not isinstance(units["value"].get("units"), list) or not units["value"]["units"]
                or units["value"].get("scope") != state["range"] or units.get("withdrawn")
                or units["evidence"] != choice["evidence"]):
            reject("项目级旧决定缺同源、同工作线及同剧本修订的集目凭据")
        proof["scope_decision"] = units["decision_id"]
    if writing and choice.get("value") == "withdrawn":
        return dict(proof, decision_id=choice["decision_id"], value="withdrawn", recorded_scope=choice["scope"])
    if choice.get("withdrawn") or choice.get("value") in (None, "withdrawn"):
        reject("用户已撤销选定，旧记录不得恢复授权")
    if choice.get("value") != expected:
        reject("选定卡号或版本与当前风格记录不一致")
    for d in local:
        if d["key"] == "visual_style" or time(d) < latest:
            continue
        value = d.get("value")
        if (d.get("withdrawn") or d["evidence"] != choice["evidence"]
                or value not in (expected, f'{expected["id"]} v{expected["version"]}')):
            reject("历史别名与选定记录冲突或来源不一致")
    return dict(proof, decision_id=choice["decision_id"], value=expected, recorded_scope=choice["scope"])


def check_image_style(row, style):
    payload = row["payload"]
    link = dict(scope=style["scope"], artifact_id=style["source_locator"]["artifact_id"],
                record_id=style["id"], revision=style["version"]["revision"])
    card = style["payload"]["style_ref"]
    actual = {k: payload[k] for k in ("style_ref", "style_source_ref") if k in payload}
    if not actual and payload.get("template_id") in ("WHITE-EMPTY", "WHITE-BLOCK"):
        return
    source = actual.get("style_source_ref", link)
    if (not actual or actual.get("style_ref", card) != card
            or source not in (link, dict(link, sha256=style["version"]["sha256"]))):
        style_error("图稿缺同版风格绑定或引用冲突", actual, dict(style_ref=card, style_source_ref=link),
                    row["source_locator"], "style_ref")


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
NON_CREATIVE = {"video_model", "platform", "target_platform", "release_platform", "publishing_platform",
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


def _scope_ref_key(refs):
    if not isinstance(refs, list) or not refs:
        return None
    result = []
    for item in refs:
        if (not isinstance(item, dict) or set(item) != {"kind", "id"}
                or item.get("kind") not in ("shot", "phase", "beat")
                or not isinstance(item.get("id"), str) or not item["id"].strip()):
            return None
        result.append((item["kind"], item["id"]))
    if len(set(result)) != len(result):
        return None
    return tuple(sorted(result))


def board_problem(value):
    """Validate the decision shape without asserting that any panels exist."""
    if value.get("status") == "withdrawn":
        return "STORYBOARD_DECISION_REQUIRED"
    production = value.get("storyboard_artifact")
    invalid = "STORYBOARD_DECISION_INVALID"
    if type(production) is not bool or type(value.get("final_previs", True)) is not bool:
        return invalid
    selections = value.get("selections", [])
    if not isinstance(selections, list):
        return invalid
    if ((production or selections) and "selections" not in value
            or (production or selections or "basis" in value)
            and value.get("basis") not in ("user_confirmed", "user_delegated")):
        return "STORYBOARD_SCOPE_REQUIRED"
    named = value.get("required_segments", [])
    if (not isinstance(named, list) or not all(isinstance(x, str) and x.strip() for x in named)
            or len(set(named)) != len(named)):
        return invalid
    seen = set()
    for item in selections:
        if not isinstance(item, dict) or set(item) != {"selection_kind", "scope_refs"}:
            return invalid
        kind = item["selection_kind"]
        refs = _scope_ref_key(item["scope_refs"])
        if kind == "manual_previs":
            return "PANEL_HISTORY_ONLY"
        if kind not in ("production", "line_art", "action_previs", "story_deduction") or not refs:
            return invalid
        if kind == "production" and not production:
            return invalid
        axes = {"line_art": "shot", "action_previs": "phase", "story_deduction": "beat"}
        for axis, ident in refs:
            if (kind in axes and axis != axes[kind]) or (kind, axis, ident) in seen:
                return invalid
            seen.add((kind, axis, ident))
    return None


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


def board_scope(data, state, wl, unit=None, segment=None):
    """Resolve one existing user choice. Legacy false only waives the P11 panel."""
    target = phase_scope(data, state, "P11", wl)
    if unit:
        target["unit"] = unit
    if segment:
        target["segment"] = segment
    choices = state.get("decisions", [])
    selected = decision_for(choices, "storyboard_artifact", target)
    if selected is None:
        # Resolve each live domain before following explicit, strictly narrower amendments.
        domains = {}
        for item in choices:
            if item["key"] != "storyboard_artifact" or not _covers(item["key"], item["scope"], target):
                continue
            domain = frozenset(item["scope"].items())
            when = datetime.fromisoformat(item["decided_at"].replace("Z", "+00:00"))
            if domain not in domains or when > domains[domain][0]:
                domains[domain] = (when, item)
            elif when == domains[domain][0]:
                domains[domain] = (when, None)
        previous = None
        for domain in sorted(domains, key=len):
            when, item = domains[domain]
            if not item:
                break
            if previous is not None:
                earlier, parent = previous
                if (not isinstance(item["value"], dict) or item["value"].get("overrides") != parent["decision_id"]
                        or not parent["scope"].items() < item["scope"].items() or earlier >= when
                        or parent["value"] in (None, "withdrawn")
                        or isinstance(parent["value"], dict) and parent["value"].get("status") == "withdrawn"):
                    break
            previous = when, item
        else:
            if previous:
                selected = previous[1]
    if selected and isinstance(selected["value"], dict) and "overrides" in selected["value"]:
        parent = next((d for d in choices if d["decision_id"] == selected["value"]["overrides"]), None)
        if (not parent or parent["key"] != selected["key"] or not parent["scope"].items() < selected["scope"].items()
                or not _covers(parent["key"], parent["scope"], target)):
            selected = None
    if selected and selected["evidence"].strip().rstrip("。！.!") in ("继续", "可以", "确认", "同意"):
        selected = None
    raw = selected.get("value") if selected else None
    value = raw if isinstance(raw, dict) else {"storyboard_artifact": raw}
    problem = board_problem(value) if raw not in (None, "withdrawn") else "STORYBOARD_DECISION_REQUIRED"
    if problem:
        pending = problem == "STORYBOARD_DECISION_REQUIRED"
        return dict(status="NEEDS_DECISION" if pending else "INVALID", production=None, final_previs=None,
                    decision_id=None, code=problem, scope=target,
                    evidence=selected["decision_id"] if selected else None)
    specials = [item for item in value.get("selections", []) if item["selection_kind"] != "production"]
    return dict(status="READY", decision_id=selected["decision_id"], production=value["storyboard_artifact"],
                final_previs=value.get("final_previs", True), panel_methods=panel_methods(value),
                scope=target, selections=specials, selection_status="UNVERIFIED" if specials else "NOT_EVALUATED",
                due=dict(production="segment_plan", final_previs="final_segment"))


def correct_board_selection(data, state, request):
    """An explicit technical correction preserves the original evidence and erroneous selection."""
    ident = request.get("repair_board_selection")
    record = next((d for d in state.get("decisions", []) if d["decision_id"] == ident), None)
    if (not record or record["key"] != "storyboard_artifact"
            or set(request) != {"repair_board_selection", "evidence", "confirmed_all_segments"}
            or request["confirmed_all_segments"] is not True or request["evidence"] != record["evidence"]):
        raise Error("BOARD_SCOPE_INVALID", "回读原决定，核实明确逐段全开依据")
    scope = record["scope"]
    fixed = data.get("scope", {}).get("workline") or state.get("workline")
    if fixed and scope.get("workline") != fixed:
        raise Error("BOARD_SCOPE_INVALID", "工作线不符")
    choice = board_scope(data, state, scope.get("workline"))
    value = record["value"]
    if (choice.get("code") != "STORYBOARD_DECISION_INVALID" or choice.get("evidence") != ident or not isinstance(value, dict)
            or value.get("storyboard_artifact") is not True or value.get("final_previs") is not True
            or value.get("basis") != "user_confirmed" or set(value) != {
                "storyboard_artifact", "final_previs", "basis", "selections"}
            or not isinstance(value["selections"], list) or len(value["selections"]) != 1):
        raise Error("BOARD_SCOPE_INVALID", "仅限同版全开决定的错误场引用")
    old = value["selections"][0]
    if (not isinstance(old, dict) or set(old) != {"selection_kind", "scope_refs"}
            or old["selection_kind"] != "production" or not isinstance(old["scope_refs"], list)
            or not old["scope_refs"] or not all(isinstance(x, dict) and set(x) == {"kind", "id"}
                and x["kind"] in ("scene", "unit") and isinstance(x["id"], str) and x["id"].strip()
                for x in old["scope_refs"])):
        raise Error("BOARD_SCOPE_INVALID", "保留专项与未明范围，回原决定核对")
    corrected = dict(record, value=dict(value, selections=[], previous_selections=value["selections"]))
    return dict(state, decisions=[corrected if x is record else x for x in state["decisions"]]), record


def board_duties(data, state, wl, unit, segment, scenes):
    """Only reduce an obligation against a live grant or a scoped professional finding."""
    sid = segment["id"]
    choice = board_scope(data, state, wl, unit, sid)
    if choice["status"] == "INVALID":
        raise Error(choice["code"], f"{unit}/{sid} storyboard_artifact")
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
        if (not isinstance(segment.get("spans"), list) or kind not in ("production","final_previs") or choice[kind] is not True
                or len(segment["spans"]) != 1 or low not in ("纯过渡","纯空镜","纯字幕")
                or (kind == "production" and low != "纯过渡")
                or (kind == "final_previs" and (len(scenes) != 1 or type(count) is not int or not 0 <= count < 3))):
            raise Error("BOARD_SCOPE_INVALID", f"{unit}/{sid} {kind} 不满足逐段例外")
        choice[kind] = False
    return choice
