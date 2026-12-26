"""Schema-2 physical delivery pairs; never index embedded Markdown records."""
from contextvars import ContextVar
from pathlib import Path
import hashlib
import json
import re
from production_state import Error, inside, read_json, _snapshot

OUTPUT_PATHS = {"assets": "P10-assets", "storyboards": "P11-storyboards",
                "video_prompts": "P12-video-prompts", "audio_prompts": "P13-audio-prompts",
                "delivery": "P14-delivery"}
ROOTS = dict(zip(("P10", "P11", "P12", "P13", "P14"), OUTPUT_PATHS.values()))
CATEGORIES = ("protagonists", "recurring-supporting", "episodic-characters", "ensembles",
              "extras", "scenes", "props", "static-vfx", "white-blocks")
SCENE = r"SC(?!000000)[0-9]{6}"
UNIT = rf"(?:EP(?!0000)[0-9]{{4}}|{SCENE})"
PANEL_SELECTION_KINDS = ("production", "story_deduction", "manual_previs", "line_art", "action_previs")

def panel_selection_kind(path):
    """Return the typed panel kind for the split P11 layout, or None otherwise."""
    match = re.search(r"(?:^|/)panels/" + SCENE + r"/(production|story_deduction|manual_previs|line_art|action_previs)\.md$",
                      str(path).replace("\\", "/"))
    return match.group(1) if match else None

KINDS = {
    "P10": {"inventory.md": "asset_inventory", "style.md": "style_baseline",
            **{f"characters/{x}.md": "asset_supplement" for x in CATEGORIES[:5]},
            **{f"{x}.md": "asset_supplement" for x in CATEGORIES[5:]}},
    "P11": {rf"(?:{UNIT}/)?{SCENE}\.md": "storyboard",
            **{rf"(?:{UNIT}/)?panels/{SCENE}/{kind}\.md": "storyboard_panels" for kind in PANEL_SELECTION_KINDS},
            rf"(?:{UNIT}/)?reviews/{SCENE}\.md": "professional_review"},
    "P12": {rf"{UNIT}-video\.md": "generation_segments", rf"{UNIT}-wiring\.md": "reference_plan",
            rf"{UNIT}-previs\.md": "previs_prompt"},
    "P13": {r"voice-profiles\.md": "audio_editing_plan", rf"{UNIT}-audio\.md": "audio_editing_plan"},
    "P14": {rf"(?:{UNIT}/)?delivery\.md": "delivery_manifest", rf"(?:{UNIT}/)?review\.md": "delivery_review"},
}
RECORD_KINDS = {
    "asset_inventory": {"inventory"}, "style_baseline": {"style"},
    "asset_supplement": {"asset", "variant", "image_target"},
    "storyboard": {"storyboard"}, "storyboard_panels": {"panel", "panel_coverage"},
    "professional_review": {"professional_review"},
    "generation_segments": {"generation_segment", "sound_event"},
    "reference_plan": {"reference_plan"}, "previs_prompt": {"previs_prompt"},
    "audio_editing_plan": {"soundscape", "voice_profile", "utterance", "sound_event", "edit_link", "bgm_cue"},
    "delivery_manifest": {"delivery_manifest"}, "delivery_review": {"delivery_review"},
}
REQUIRED = {
    "inventory": "unit_ids scene_ids category_counts asset_ids image_figures white_block_checks",
    "style": "style_ref slot_decisions",
    "asset": "asset_id category template_id reference_roles source_refs",
    "variant": "asset_id category template_id reference_roles source_refs parent_asset_ref",
    "image_target": "asset_id category template_id reference_roles source_refs asset_ref",
    "storyboard": "scene_id ordered_shots entry_state state_events exit_state style_ref white_block_check",
    "panel": "panel_id shot_ref phase_refs purpose shot_size",
    "panel_coverage": "selection_kind scope_refs basis decision_ref",
    "professional_review": "instance_id task_id definition_version mode range target_locator script_revision script_sha256 conclusion source_refs findings",
    "generation_segment": "model_key planned_generation_duration_ms entry_state_ref exit_state_ref reference_plan_ref ordered_spans sound_refs white_block_checks style_ref voice_refs shot_map",
    "reference_plan": "segment_ref reference_plan reference_bindings",
    "previs_prompt": "segment_ref panels style_ref",
    "soundscape": "style_ref palette_locator",
    "voice_profile": "speaker_id speaker_kind character_ref script_ref voice_state description_locator lock_locator audio_refs",
    "utterance": "sound_event_ref speaker_ref voice_profile_ref script_ref original_text interval performance_locator",
    "sound_event": "owner interval source_ref",
    "edit_link": "sound_event_ref from_span to_span",
    "bgm_cue": "sound_event_ref",
    "delivery_manifest": "unit_ids artifact_refs coverage unverified_items",
    "delivery_review": "manifest_ref items",
}


def fail(code, detail):
    raise Error(code, str(detail))


def workline(value):
    if not isinstance(value, str) or value == "shared" or not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_-]*", value):
        fail("INVALID_WORKLINE", value)
    return value


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def layout(artifact):
    phase = artifact["phase_anchor"].removeprefix("N2D-")
    wl = workline(artifact["workline"])
    path = artifact["path"]
    prefix = f"{ROOTS[phase]}/{wl}/"
    if not path.startswith(prefix):
        fail("INVALID_DELIVERY_PATH", path)
    relative = path[len(prefix):]
    if not any((relative == pattern if phase == "P10" else re.fullmatch(pattern, relative))
               and artifact["kind"] == kind for pattern, kind in KINDS[phase].items()):
        fail("INVALID_DELIVERY_PATH", path)
    expected = f"records/{wl}/{phase}/{relative[:-3]}.json"
    if artifact["record_path"] != expected:
        fail("INVALID_RECORD_PATH", expected)
    return phase


def exact(obj, fields, label):
    if not isinstance(obj, dict) or set(obj) != set(fields.split()):
        fail("INVALID_RECORD_STRUCTURE", label)


def require(obj, fields, label):
    if not isinstance(obj, dict) or set(fields.split()) - obj.keys():
        fail("INVALID_RECORD_STRUCTURE", label)


def locator_text(source, locator):
    exact(locator, "heading block", "locator")
    heading, block = locator["heading"], locator["block"]
    if not isinstance(heading, str) or not heading.strip() or type(block) is not int or block < 0:
        fail("INVALID_LOCATOR", locator)
    lines, headings, blocks = markdown_index(source, heading)
    return _locate(lines, headings, blocks, heading, block)


def markdown_index(source, heading):
    """Shared heading boundaries, excluding fenced examples."""
    lines, headings, blocks, fence = source.splitlines(keepends=True), [], [], None
    for i, line in enumerate(lines):
        token = re.match(r"^ {0,3}(`{3,}|~{3,})([^\n]*)", line)
        if fence:
            if token and token[1][0] == fence[0][0] and len(token[1]) >= len(fence[0]) and not token[2].strip():
                blocks.append((fence[1], i, fence[2]))
                fence = None
        elif token:
            fence = (token[1], i, token[2].strip())
        else:
            m = re.match(r"^ {0,3}(#{1,6})\s+(.+?)\s*$", line)
            if m:
                headings.append((i, len(m[1]), m[2]))
    if fence:
        fail("UNCLOSED_FENCE", heading)
    return lines, headings, blocks


def _locate(lines, headings, blocks, heading, block):
    matches = [h for h in headings if h[2] == heading]
    if len(matches) != 1:
        fail("INVALID_LOCATOR", heading)
    start, level, _ = matches[0]
    end = next((i for i, l, _ in headings if i > start and l <= level), len(lines))
    if block == 0:
        return "".join(lines[start:end]).strip(), start + 1
    choices = [(a, b) for a, b, lang in blocks if start < a < end and lang in ("", "text", "plaintext")]
    if block > len(choices):
        fail("INVALID_LOCATOR", {"heading": heading, "block": block})
    a, b = choices[block-1]
    text = "".join(lines[a+1:b]).strip()
    if not text:
        fail("EMPTY_PROMPT", heading)
    return text, a + 2


def ref(value):
    require(value, "scope artifact_id record_id revision", "canonical Ref")
    scope = value["scope"]
    if not isinstance(scope, dict) or not scope.get("project"):
        fail("INVALID_REFERENCE", value)
    if any(not isinstance(value[k], str) or not value[k].strip() for k in ("artifact_id", "record_id", "revision")):
        fail("INVALID_REFERENCE", value)
    if value["artifact_id"] != "script-input":
        workline(scope.get("workline"))
    elif not re.fullmatch("[0-9a-f]{64}", str(value.get("sha256", ""))):
        fail("INVALID_REFERENCE", value)


def white_check(value, segment=False, scene=False):
    require(value, "trigger_codes required" + (" scene_id" if scene else "") +
            (" entry_span_id" if segment else " evidence_locator"), "white_block_check")
    codes = value["trigger_codes"]
    if not isinstance(codes, list) or any(c not in {f"WB{i:02d}" for i in range(1,8)} for c in codes) or len(set(codes)) != len(codes):
        fail("INVALID_WHITE_BLOCK_CHECK", codes)
    if type(value["required"]) is not bool or value["required"] != bool(codes):
        fail("INVALID_WHITE_BLOCK_CHECK", value)
    if segment:
        links = [value[k] for k in ("entry_white_ref", "entry_layout_ref") if value.get(k) is not None]
        if len(links) != int(value["required"]) or not ({"entry_white_ref","entry_layout_ref"} & value.keys()):
            fail("INVALID_WHITE_BLOCK_CHECK", value)
        for link in links:
            ref(link)


def interval(value):
    require(value,"domain start_ms end_ms","interval")
    if (not isinstance(value["domain"],str) or not value["domain"].strip() or
        any(type(value[k]) is not int or value[k]<0 for k in ("start_ms","end_ms")) or
        value["end_ms"] <= value["start_ms"]):
        fail("INVALID_INTERVAL", value)


STYLE_USER_CONFIRMATION_BASES = ("user_confirmed_recommendation", "user_selected_card", "user_delegated_agent_selection", "existing_user_confirmation")


def validate_style_confirmation(data):
    """Only a traced user decision can make a style recommended by the Agent confirmed."""
    confirmation = data.get("confirmation") if isinstance(data, dict) else None
    if confirmation is None:
        return
    if not isinstance(confirmation, dict):
        fail("INVALID_STYLE_CONFIRMATION", "confirmation must be an object")
    if confirmation.get("status") != "confirmed":
        return
    if confirmation.get("basis") not in STYLE_USER_CONFIRMATION_BASES:
        fail("STYLE_CONFIRMATION_REQUIRES_USER", confirmation.get("basis"))
    if not isinstance(confirmation.get("source"), str) or not confirmation["source"].strip():
        fail("STYLE_CONFIRMATION_SOURCE_REQUIRED", "source")

def confirmed_style_medium(data):
    """Resolve a registered P10 baseline, never a recommendation or a guessed medium."""
    from production_runtime import load_registered_module
    ref = data.get("style_ref")
    if not isinstance(ref, dict) or any(not isinstance(ref.get(k), str) or not ref[k].strip()
                                        for k in ("id", "version")):
        fail("INVALID_STYLE_REF", ref)
    confirmation = data.get("confirmation")
    if confirmation is not None:
        validate_style_confirmation(data)
        if confirmation.get("status") != "confirmed":
            fail("STYLE_DECISION_REQUIRED", confirmation.get("status"))
    elif not isinstance(ref.get("confirmation_source"), str) or not ref["confirmation_source"].strip():
        fail("STYLE_DECISION_REQUIRED", ref["id"])
    if "status" in ref and ref["status"] != "confirmed":
        fail("STYLE_DECISION_REQUIRED", ref["id"])
    branch = ref.get("branch")
    if branch == "live-action":
        branch = "live_action"
    roles = ref.get("hybrid_roles")
    module = load_registered_module("n2d_style_library")
    try:
        rules = module.read(module.LIB / "style-library-fit-rules.json")
        if ref["id"].isdigit():
            card = module.query(module.LIB, "get", key=ref["id"])["card"]
            if card["version"] != ref["version"] or ("sha256" in ref and ref["sha256"] != digest(
                    json.dumps(card, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode("utf-8"))):
                fail("STALE_STYLE_VERSION", ref["id"])
            if card["medium"] == rules["branch_medium"]:
                if rules["media"].get(branch) not in card["branches"]:
                    fail("INVALID_STYLE_SELECTION", branch)
            else:
                medium = next(k for k, label in rules["media"].items() if label == card["medium"])
                if branch is not None and branch != medium:
                    fail("STYLE_MEDIUM_MISMATCH", branch)
                branch = medium
    except Error:
        raise
    except (KeyError, TypeError, ValueError, OSError, StopIteration) as exc:
        fail("INVALID_STYLE_REF", exc)
    if not isinstance(branch, str) or branch not in rules["media"]:
        fail("INVALID_STYLE_SELECTION", branch)
    if branch == "hybrid":
        if (not isinstance(roles, dict) or set(roles) != {"character", "background"}
                or any(not isinstance(v, str) or not v.strip() for v in roles.values())):
            fail("HYBRID_ROLES_REQUIRED", ref["id"])
    elif roles is not None:
        fail("INVALID_STYLE_SELECTION", roles)
    return branch


def _panel_ref_list(value, label):
    """Validate local {{kind,id}} references used by P11 panels and coverage."""
    if not isinstance(value, list) or not value:
        fail("INVALID_PANEL_SOURCE", label)
    seen = set()
    for item in value:
        if (not isinstance(item, dict) or set(item) != {"kind", "id"}
                or item["kind"] not in ("shot", "phase", "beat")
                or not isinstance(item["id"], str) or not item["id"].strip()):
            fail("INVALID_PANEL_SOURCE", label)
        key = (item["kind"], item["id"])
        if key in seen:
            fail("DUPLICATE_PANEL_SOURCE", label)
        seen.add(key)
    return value


def _validate_typed_panel_records(records, selection_kind):
    """A typed panel file has one coverage declaration and covers all declared targets."""
    panels = [r for r in records if r["kind"] == "panel"]
    coverage = [r for r in records if r["kind"] == "panel_coverage"]
    if not panels:
        fail("EMPTY_RECORDS", "typed panel file needs at least one panel")
    if len(coverage) != 1:
        fail("PANEL_COVERAGE_REQUIRED", selection_kind)
    declared = coverage[0]["data"]
    if declared["selection_kind"] != selection_kind:
        fail("PANEL_COVERAGE_KIND_MISMATCH", selection_kind)
    covered = set()
    ids = set()
    for item in panels:
        data = item["data"]
        if data.get("selection_kind") != selection_kind:
            fail("PANEL_SELECTION_KIND_MISMATCH", item["id"])
        refs = data.get("source_refs")
        if not isinstance(refs, list) or not refs:
            fail("MISSING_PANEL_SOURCE", item["id"])
        _panel_ref_list(refs, item["id"])
        covered.update((r["kind"], r["id"]) for r in refs)
        panel_id = data["panel_id"]
        if not isinstance(panel_id, str) or not panel_id.strip() or panel_id in ids:
            fail("INVALID_PANEL_ID", item["id"])
        ids.add(panel_id)
    missing = [(r["kind"], r["id"]) for r in declared["scope_refs"]
               if (r["kind"], r["id"]) not in covered]
    if missing:
        fail("PANEL_COVERAGE_UNMET", missing)


def _validate_storyboard_events(board, record_id, shots):
    """Resolve event ownership within this scene, including optional reverse links."""
    events = board["state_events"]
    phases = {pid for shot in board["ordered_shots"] for pid in shot["phase_ids"]
              if isinstance(pid, str) and pid.strip()}
    owners = {}

    def reject(code, field, actual, limit, reason, event_id=None, status="FAIL"):
        evidence = {"scene_id": board["scene_id"], "record_id": record_id, "event_id": event_id}
        diagnostic = {
            "gate_id": code, "status": status, "field": field, "actual": actual, "limit": limit,
            "evidence": evidence, "reason": reason, "responsible_owner": "storyboard-development",
            "requirement_source": "storyboard-development/references/storyboard-and-state-templates.md#N2D-P11-M07",
            "required_method": "按故事顺序核对场入口、事件归属和前后态，按授权修正后复验原场与相邻镜头。"
        }
        message = f"{record_id} {board['scene_id']} {event_id or ''} {field}={actual!r}: {reason}，要求 {limit}"
        raise Error(code, message, diagnostic=diagnostic)

    for i, event in enumerate(events):
        path = f"state_events[{i}]"
        if not isinstance(event, dict):
            reject("INVALID_STATE_EVENT", path, event, "object", "状态事件格式错误")
        ident = event.get("id")
        if "id" in event and (not isinstance(ident, str) or not ident.strip() or ident in owners):
            reject("INVALID_STATE_EVENT_ID", path + ".id", ident, "场内唯一非空 ID", "无法唯一定位事件")
        view = event.get("shot_or_phase_ref")
        if (not isinstance(view, dict) or view.get("kind") not in ("shot", "phase")
                or not isinstance(view.get("id"), str) or not view["id"].strip()):
            reject("INVALID_EVENT_VIEW_REF", path + ".shot_or_phase_ref", view, "shot/phase + ID",
                   "事件归属缺失或格式错误", ident, "UNKNOWN" if view is None else "FAIL")
        kind, target = view["kind"], view["id"]
        if target not in (shots if kind == "shot" else phases):
            reject("UNRESOLVED_EVENT_VIEW_REF", path + ".shot_or_phase_ref", view,
                   "同场已登记的镜头或镜内相位", "事件归属不存在", ident)
        if ident is not None:
            owners[ident] = (kind, target)

    # The registered format need not duplicate the standalone storyboard's index.
    for kind, rows, key in (("shot", board["ordered_shots"], "shot_id"),
                            ("phase", board.get("phases") or [], "id")):
        for row in rows:
            if not isinstance(row, dict) or "state_event_refs" not in row:
                continue
            refs = row["state_event_refs"]
            field = f"{kind}[{row.get(key)}].state_event_refs"
            if not isinstance(refs, list):
                reject("INVALID_REFERENCE_LIST", field, refs, "list", "事件引用须为列表")
            for ident in refs:
                if not isinstance(ident, str) or ident not in owners:
                    reject("UNRESOLVED_STATE_EVENT", field, ident, "同场事件 ID", "事件引用悬空")
                if owners[ident] != (kind, row.get(key)):
                    reject("EVENT_OWNER_MISMATCH", field, ident, owners[ident], "引用与事件归属冲突", ident)

    if events:
        _check_event_transitions(board["entry_state"], events, reject)


def _check_event_transitions(entry, events, reject):
    """Check declared transitions without changing the source or deriving an exit snapshot."""
    current = {}
    # Text-only scenes need not provide white-block geometry. Only compare
    # declared values, never fill a missing entrance from the event itself.
    for collection, key in (("occupants", "identity_ref"), ("prop_positions", "prop_ref")):
        items = entry.get(collection, []) if isinstance(entry, dict) else []
        if not isinstance(items, list):
            reject("INVALID_RECORD_STRUCTURE", "entry_state." + collection, items, "list", "入口记录格式错误")
        for item in items:
            reference = item.get(key) if isinstance(item, dict) else None
            ident = reference.get("record_id") if isinstance(reference, dict) else None
            if isinstance(ident, str):
                if ident in current:
                    reject("DUPLICATE_WHITE_ENTITY", collection, ident, "唯一实例", "场入口实例不唯一")
                current[ident] = dict(item)

    last_order = -1
    for i, event in enumerate(events):
        path = f"state_events[{i}]"
        ident = event.get("id")
        instance, changes = event.get("instance_ref"), event.get("changes")
        if not isinstance(instance, str) or not instance.strip() or not isinstance(changes, dict) or not changes:
            reject("INVALID_STATE_EVENT", path, instance, "instance_ref + changes", "事件缺少实例或变化", ident)
        order = event.get("story_order")
        if type(order) is not int or order < 0:
            reject("INVALID_STORY_ORDER", path + ".story_order", order, "非负整数", "缺少有效生效顺序", ident)
        if order < last_order:
            reject("EVENT_ORDER_MISMATCH", path + ".story_order", order, last_order, "事件顺序倒置", ident)
        last_order = order
        prior = current.setdefault(instance, {})
        pending = {}
        unverified = []
        for field, change in changes.items():
            location = f"{path}.changes.{field}"
            if not isinstance(change, dict) or "to" not in change:
                reject("INVALID_STATE_EVENT", location, change, "to", "缺少后态", ident)
            if field in prior and prior[field] is None and not (field == "holder_ref" and "prop_ref" in prior):
                unverified.append(field)
            elif field in prior:
                if "from" not in change:
                    reject("STATE_PRECONDITION_MISSING", location, None, prior[field], "缺少已知前态", ident, "UNKNOWN")
                if prior[field] != change["from"]:
                    reject("STATE_PRECONDITION_CONFLICT", location + ".from", change["from"],
                           prior[field], "前态与场入口或上一事件冲突", ident)
            elif change.get("from") is None:
                unverified.append(field)
            pending[field] = change["to"]
        if unverified:
            reject("STATE_PRECONDITION_UNVERIFIED", path + ".changes", unverified,
                   "可核对的变化前态", "事件前态未知，不能确认变化", ident, "UNKNOWN")
        prior.update(pending)


def extension_plan_problems(plan):
    """The existing plan can identify one prior video, never authorize an operation."""
    target = None
    for index, item in enumerate(plan):
        if not isinstance(item, dict) or "source" not in item:
            continue
        source = item["source"]
        if not isinstance(source, dict):
            continue
        label = f"reference_plan[{index}]"
        for obj in (item, source):
            claims = {"operation", "direction", "output_range", "output_scope",
                      "new_windows", "left_boundary", "right_boundary"} & obj.keys()
            if claims:
                yield "UNSUPPORTED_EXTENSION_OPERATION", label + ": " + ", ".join(sorted(claims))
        if item.get("continuity_mode") != "extension":
            continue
        if target is not None:
            yield "AMBIGUOUS_EXTENSION_TARGET", f"{target}, {label}"
        target = label
        if source.get("end_ms") == 0:
            yield "EXTENSION_RANGE_MUST_COVER_SOURCE", label


def _text_fields(data, fields, label):
    require(data, fields, label)
    for key in fields.split():
        if not isinstance(data[key], str) or not data[key].strip():
            fail("INVALID_SCENE_LAYOUT", f"{label}.{key}")


def _validate_layout(data, w):
    _text_fields(w, "state_key geometry_revision materials lighting environment", "scene_layout")
    if w["environment"] == "indoor":
        _text_fields(w, "ceiling walls", "scene_layout")
    elif w["environment"] == "outdoor" and not {"ceiling", "walls"}.intersection(w):
        _text_fields(w, "sky terrain", "scene_layout")
    else:
        fail("INVALID_SCENE_LAYOUT", "environment")
    anchors = w["geometry_anchors"]
    if (data["category"] != "scenes" or data.get("white_block") is not None
            or not all(isinstance(a, str) and a.strip() for a in anchors) or len(set(anchors)) < 2
            or not (w["occupants"] or w["prop_positions"])
            or len({(r["artifact_id"], r["record_id"]) for r in w["prop_refs"]}) != len(w["prop_refs"])
            or any(r not in data["source_refs"] for r in [w["scene_ref"], *w["prop_refs"]])):
        fail("INVALID_SCENE_LAYOUT", "geometry or sources")
    for o in w["occupants"]:
        _text_fields(o, "marker_carrier spacing occlusion facing head_facing gaze_target pose", "occupant")
        if ("group_count" in o and (type(o["group_count"]) is not int or o["group_count"] < 1)):
            fail("INVALID_SCENE_LAYOUT", "group_count")
        if (o["marker_carrier"] not in ("身体", "色座") or not isinstance(o["held_prop_refs"], list)
                or any(a not in anchors for a in o["location_anchors"])):
            fail("INVALID_SCENE_LAYOUT", "occupant")
    positions = w["prop_positions"]
    if len(positions) != len(w["prop_refs"]):
        fail("INVALID_SCENE_LAYOUT", "prop_positions")
    for pos in positions:
        _text_fields(pos, "position", "prop_positions")
    for pos in positions:
        r = pos.get("prop_ref")
        if r not in w["prop_refs"] or sum(other.get("prop_ref") == r for other in positions) != 1:
            fail("INVALID_SCENE_LAYOUT", "prop_ref")
        holders = [o["identity_ref"] for o in w["occupants"] if r in o["held_prop_refs"]]
        if holders:
            if holders != [pos.get("holder_ref")] or not isinstance(pos.get("hand"), str) or not pos["hand"].strip():
                fail("INVALID_SCENE_LAYOUT", "holder_ref")
        elif (pos.get("holder_ref") or not isinstance(pos.get("location_anchors"), list)
              or not all(isinstance(a, str) for a in pos["location_anchors"])
              or len(set(anchors).intersection(pos["location_anchors"])) < 2):
            fail("INVALID_SCENE_LAYOUT", "prop landing")
    if any(r not in w["prop_refs"] for o in w["occupants"] for r in o["held_prop_refs"]):
        fail("INVALID_SCENE_LAYOUT", "held_prop_refs")


def validate_data(kind, data, record_id=None):
    require(data, REQUIRED[kind], kind)
    if set(data) & {"id", "kind", "uses", "locator", "prompt", "markdown"}:
        fail("DUPLICATED_RECORD_PAYLOAD", kind)
    required_arrays = {
        "inventory": ("unit_ids","scene_ids","asset_ids","image_figures","white_block_checks"),
        "style": ("slot_decisions",), "asset": ("reference_roles","source_refs"),
        "variant": ("reference_roles","source_refs"), "image_target": ("reference_roles","source_refs"),
        "storyboard": ("ordered_shots","state_events"), "panel": ("phase_refs",),
        "professional_review": ("source_refs","findings"), "generation_segment": ("ordered_spans","sound_refs","white_block_checks","voice_refs","shot_map"),
        "reference_plan": ("reference_plan","reference_bindings"), "previs_prompt": ("panels",),
        "voice_profile": ("audio_refs",), "delivery_manifest": ("unit_ids","artifact_refs","unverified_items"),
        "delivery_review": ("items",)}
    for field in required_arrays.get(kind, ()):
        if not isinstance(data[field], list):
            fail("INVALID_RECORD_STRUCTURE", f"{kind}.{field}")
    if kind == "panel":
        if "selection_kind" in data and data["selection_kind"] not in PANEL_SELECTION_KINDS:
            fail("INVALID_PANEL_KIND", data["selection_kind"])
        if "source_refs" in data:
            _panel_ref_list(data["source_refs"], record_id or "panel")
    if kind == "panel_coverage":
        if data["selection_kind"] not in PANEL_SELECTION_KINDS:
            fail("INVALID_PANEL_KIND", data["selection_kind"])
        for field in ("basis", "decision_ref"):
            if not isinstance(data[field], str) or not data[field].strip():
                fail("INVALID_PANEL_COVERAGE", field)
        _panel_ref_list(data["scope_refs"], record_id or "panel_coverage")
    if kind == "storyboard" and "entry_methods" in data and not data.get("blocking_draft"):
        fail("BLOCKING_DRAFT_ONLY", record_id)
    if kind in ("asset","variant","image_target"):
        if data["category"] not in CATEGORIES or not isinstance(data["asset_id"],str) or not data["asset_id"].strip():
            fail("INVALID_ASSET_IDENTITY",data)
        if "unit_ids" in data:
            scope = data["unit_ids"]
            if (not isinstance(scope, list) or not scope
                    or any(not isinstance(u, str) or not re.fullmatch(UNIT, u) for u in scope)
                    or len(scope) != len(set(scope))):
                fail("INVALID_ASSET_UNIT_SCOPE", scope)
        for r in data["source_refs"]:
            ref(r)
        if kind in ("variant","image_target"):
            ref(data["parent_asset_ref" if kind=="variant" else "asset_ref"])
    if kind == "style":
        validate_style_confirmation(data)
    if kind == "professional_review":
        for field in ("instance_id","task_id","definition_version","mode","range","target_locator","script_revision","script_sha256","conclusion"):
            if not isinstance(data[field], str) or not data[field].strip():
                fail("INVALID_REVIEW_EVIDENCE", field)
        if (data["mode"] not in ("diagnosis","review") or
            not re.fullmatch(r"N2D-P11-(ACT|CAM|BLOCK|EDIT|REAL|MARTIAL|FANTASY|DIR)-T0[23]", data["task_id"]) or
            data["task_id"].rsplit("-",1)[-1] != ("T02" if data["mode"]=="diagnosis" else "T03") or
            not re.fullmatch(r"[0-9a-f]{64}", data["script_sha256"])):
            fail("INVALID_REVIEW_EVIDENCE", data["task_id"])
        for finding in data["findings"]:
            require(finding,"locator criterion evidence finding responsibility","findings")
            if any(not isinstance(finding[k],str) or not finding[k].strip() for k in ("locator","criterion","evidence","finding","responsibility")):
                fail("INVALID_REVIEW_EVIDENCE","findings")
        refs = data["source_refs"]
        if not refs or len({r.get("artifact_id") for r in refs if isinstance(r,dict)}) != len(refs):
            fail("INVALID_REVIEW_EVIDENCE", "source_refs")
        for r in refs:
            exact(r,"artifact_id revision sha256","source_refs")
            if any(not isinstance(v,str) or not v.strip() for v in r.values()) or not re.fullmatch("[0-9a-f]{64}",r["sha256"]):
                fail("INVALID_REVIEW_EVIDENCE", "source_refs")
    if kind == "inventory":
        counts = data["category_counts"]
        if not isinstance(counts, dict) or set(counts) != set(CATEGORIES) or any(type(n) is not int or n < 0 for n in counts.values()):
            fail("INVALID_CATEGORY_COUNTS", counts)
        units, scenes = data["unit_ids"], data["scene_ids"]
        if (not isinstance(units, list) or any(not isinstance(u, str) or not re.fullmatch(UNIT, u) for u in units)
                or len(units) != len(set(units))):
            fail("INVALID_UNIT_IDS", units)
        if (not isinstance(scenes, list) or any(not isinstance(s, str) or not re.fullmatch(SCENE, s) for s in scenes)
                or len(scenes) != len(set(scenes))):
            fail("INVALID_SCENE_IDS", scenes)
        spans = data.get("source_spans", [])
        if not isinstance(spans, list):
            fail("INVALID_SOURCE_SPAN", spans)
        end = 0
        for span in spans:
            exact(span, "first_line last_line scene_id", "source_spans")
            first, last = span["first_line"], span["last_line"]
            if (type(first) is not int or type(last) is not int or not 0 < first <= last
                    or span["scene_id"] not in scenes):
                fail("INVALID_SOURCE_SPAN", span)
        for span in sorted(spans, key=lambda s:s["first_line"]):
            if span["first_line"] <= end:
                fail("SOURCE_SPAN_CONFLICT", span)
            end = span["last_line"]
        scene_unit_map = data.get("scene_unit_map")
        if scene_unit_map is not None:
            if (not isinstance(scene_unit_map, dict) or set(scene_unit_map) != set(scenes)
                    or any(v not in units for v in scene_unit_map.values())):
                fail("INVALID_SCENE_UNIT_MAP", scene_unit_map)
            if set(scene_unit_map.values()) != set(units):
                fail("INCOMPLETE_SCENE_UNIT_MAP", scene_unit_map)
        elif len(units) > 1:
            fail("SCENE_UNIT_MAP_REQUIRED", scenes)
        numbers, targets = set(), set()
        for item in data["image_figures"]:
            exact(item, "figure_number image_target_ref state", "image_figures")
            n, r = item["figure_number"], item["image_target_ref"]
            ref(r)
            key = (r["scope"].get("workline"), r["artifact_id"], r["record_id"])
            if type(n) is not int or n < 1 or n in numbers or key in targets or item["state"] not in ("active", "retired"):
                fail("INVALID_IMAGE_FIGURE", item)
            numbers.add(n)
            targets.add(key)
        seen_scenes = set()
        for item in data["white_block_checks"]:
            white_check(item, scene=True)
            if "entry_bindings" in item:
                bindings = item["entry_bindings"]
                if item.get("scene_scheme") != "fused" or not isinstance(bindings, list):
                    binding_error(item["scene_id"], "entry_bindings", bindings, "融合方案的后续入口列表")
                for b in bindings:
                    if (not isinstance(b, dict) or b.get("entry_white_ref") is not None
                            or type(b.get("occurrence")) is not int
                            or type(b.get("start_ms")) is not int or not isinstance(b.get("entry_span_id"), str)
                            or not b["entry_span_id"].strip()):
                        binding_error(item["scene_id"], "entry_bindings", b, "段内出现序号、源时码与切入标识")
                    ref(b.get("source_record"))
                    ref(b.get("entry_layout_ref"))
            if "pending_entry" in item:
                _text_fields(item, "pending_entry", "white_block_checks")
                if any(item.get(k) for k in ("scene_scheme", "entry_layout_ref", "entry_white_ref")):
                    fail("INVALID_SCENE_LAYOUT", item["scene_id"])
            if any(k in item for k in ("scene_scheme", "entry_layout_ref", "decision_id", "selection_basis")):
                _text_fields(item, "scene_scheme decision_id geometry_revision selection_basis", "scene_scheme")
                ref(item.get("scene_ref"))
                if item["scene_scheme"] == "fused":
                    if item.get("entry_layout_ref") != item["scene_ref"] or item.get("entry_white_ref"):
                        fail("INVALID_SCENE_LAYOUT", item["scene_id"])
                elif item.get("entry_layout_ref") or (item["scene_scheme"] == "single" and item.get("entry_white_ref")):
                    fail("INVALID_SCENE_LAYOUT", item["scene_id"])
            if item["scene_id"] in seen_scenes or not re.fullmatch(SCENE, item["scene_id"]):
                fail("INVALID_WHITE_BLOCK_CHECK", item)
            seen_scenes.add(item["scene_id"])
        if seen_scenes != set(scenes):
            fail("WHITE_BLOCK_SCENE_COVERAGE", seen_scenes)
    elif kind == "image_target" and data["template_id"] in ("WHITE-EMPTY", "WHITE-BLOCK", "SCENE-FUSED"):
        fused = data["template_id"] == "SCENE-FUSED"
        key = "scene_layout" if fused else "white_block"
        w = data.get(key)
        require(w, "scene_ref prop_refs state_key geometry_anchors occupants prop_positions"
                + ("" if fused else " base_white_ref"), key)
        if any(not isinstance(w[k],list) for k in ("prop_refs","geometry_anchors","occupants","prop_positions")) or not w["geometry_anchors"]:
            fail("INVALID_WHITE_BLOCK", w)

        ref(w["scene_ref"])
        for r in w["prop_refs"]:
            ref(r)
        if data["template_id"] == "WHITE-EMPTY":
            if w["base_white_ref"] is not None or w["state_key"] != "geometry" or w["occupants"] != []:
                fail("INVALID_WHITE_BLOCK", w)
        else:
            if not fused:
                ref(w["base_white_ref"])
            if w["state_key"] == "geometry" or not w["state_key"]:
                fail("INVALID_WHITE_BLOCK", w)
            colors, identities = set(), set()
            for o in w["occupants"]:
                require(o, "identity_ref marker_color location_anchors facing head_facing gaze_target pose held_prop_refs", "occupant")
                ref(o["identity_ref"])
                ident = (o["identity_ref"]["scope"].get("workline"),o["identity_ref"]["artifact_id"],o["identity_ref"]["record_id"])
                if ident in identities or not isinstance(o["marker_color"],str) or not o["marker_color"].strip():
                    fail("INVALID_WHITE_BLOCK", o)
                identities.add(ident)
                if "group_count" not in o and o["marker_color"] in colors:
                    fail("WHITE_BLOCK_COLOR_COLLISION", o)
                colors.add(o["marker_color"])
                if (not isinstance(o["location_anchors"], list)
                        or not all(isinstance(a, str) for a in o["location_anchors"])
                        or len(set(o["location_anchors"])) < 2):
                    fail("INVALID_WHITE_BLOCK", o)
            if fused:
                _validate_layout(data, w)
            validate_placement(w, target=True)
    elif kind == "storyboard":
        white_check(data["white_block_check"])
        if not re.fullmatch(SCENE, data["scene_id"]):
            fail("INVALID_SCENE_ID", data["scene_id"])
        seen = set()
        for shot in data["ordered_shots"]:
            require(shot,"shot_id duration_budget_ms phase_ids locator professional_refs camera sound_refs","ordered_shots")
            if shot["shot_id"] in seen or type(shot["duration_budget_ms"]) is not int or shot["duration_budget_ms"] <= 0:
                fail("INVALID_SHOT",shot)
            seen.add(shot["shot_id"])
            require(shot["camera"],"shot_size equivalent_focal_mm angle movement purpose","camera")
            for key in ("phase_ids","professional_refs","sound_refs"):
                if not isinstance(shot[key],list):
                    fail("INVALID_SHOT",key)
            if not re.fullmatch(data["scene_id"] + r"-SH(?!0000)[0-9]{4}", shot.get("shot_id", "")):
                fail("INVALID_SHOT_ID", shot)
        _validate_storyboard_events(data, record_id, seen)
    elif kind == "generation_segment":
        for key in ("entry_state_ref","exit_state_ref","reference_plan_ref"):
            ref(data[key])
        if not data["ordered_spans"]:
            fail("MISSING_ORDERED_SPANS",kind)
        for item in data["white_block_checks"]:
            white_check(item, segment=True, scene=True)
    elif kind == "voice_profile":
        ref(data["script_ref"])
        if data["speaker_kind"] not in ("character","narrator","group") or data["voice_state"] not in ("baseline","variant"):
            fail("INVALID_VOICE_PROFILE", data)
        if data["character_ref"] is not None:
            ref(data["character_ref"])
        if data["voice_state"] == "variant":
            require(data,"parent_voice_ref variant_reason source_refs","voice variant")
    elif kind == "utterance":
        for field in ("sound_event_ref", "speaker_ref", "voice_profile_ref", "script_ref"):
            ref(data[field])
        if not isinstance(data["original_text"],str) or not data["original_text"].strip():
            fail("INVALID_RECORD", "utterance.original_text")
        interval(data["interval"])
    elif kind == "edit_link":
        ref(data["sound_event_ref"])
        for key in ("from_span", "to_span"):
            if not isinstance(data[key],str) or not data[key].strip():
                fail("INVALID_RECORD", key)
    elif kind == "bgm_cue":
        ref(data["sound_event_ref"])
        from production_audio import validate_cue
        if errors := validate_cue(dict(data, id=record_id or data.get("cue_id"))):
            fail("INVALID_RECORD", ", ".join(errors))
    elif kind == "sound_event":
        if not isinstance(data["source_ref"],str) or not data["source_ref"].strip():
            fail("INVALID_RECORD", "sound_event.source_ref")
        interval(data["interval"])
        if data["owner"] not in ("generation","post"):
            fail("INVALID_SOUND_OWNER", data["owner"])
    elif kind == "delivery_manifest":
        for r in data["artifact_refs"]:
            ref(r)
        require(data["coverage"],"expected_target_ids target_map","delivery.coverage")
        expected=data["coverage"]["expected_target_ids"]
        mapping=data["coverage"]["target_map"]
        if not isinstance(expected,list) or not expected or len(set(expected))!=len(expected) or not isinstance(mapping,dict):
            fail("INVALID_DELIVERY_COVERAGE",data["coverage"])
        if set(expected)!=set(mapping) or any(not isinstance(ids,list) or not ids for ids in mapping.values()):
            fail("DELIVERY_COVERAGE_MISSING",data["coverage"])
        def identity(r):
            ref(r)
            return (r["scope"]["project"],r["scope"].get("workline"),r["artifact_id"],r["record_id"])
        identities=[identity(r) for r in data["artifact_refs"]]
        mapped=[identity(r) for refs in mapping.values() for r in refs]
        if len(identities)!=len(set(identities)) or set(mapped)!=set(identities):
            fail("DELIVERY_COVERAGE_MISMATCH",data["coverage"])
        canonical={identity(r):r for r in data["artifact_refs"]}
        if any(r!=canonical[identity(r)] for refs in mapping.values() for r in refs):
            fail("DELIVERY_COVERAGE_MISMATCH",data["coverage"])
    elif kind == "reference_plan":
        ref(data["segment_ref"])
        mapping = data.get("panel_map", [])
        if not isinstance(mapping, list):
            fail("P12_PANEL_FEED_INVALID", "panel_map")
        for link in mapping:
            exact(link, "panel_ref span_id local_shot_number duty", "panel_map")
            ref(link["panel_ref"])
            if any(not isinstance(link[k], str) or not link[k].strip() or link[k] in ("无", "待补", "照板生成")
                   for k in ("span_id", "duty")):
                fail("P12_PANEL_FEED_INVALID", link)
            if type(link["local_shot_number"]) is not int or link["local_shot_number"] < 1:
                fail("P12_PANEL_FEED_INVALID", link)
        for code, detail in extension_plan_problems(data["reference_plan"]):
            fail(code, detail)
        for item in data["reference_plan"]:
            basic = "logical_id representation media_type necessity roles excluded_roles status"
            if "source" in item and "ref" not in item:
                require(item, basic + " source continuity_mode", "reference_plan")
                if not isinstance(item["source"], dict):
                    fail("INVALID_CONTINUITY_SOURCE", item)
                ref(item["source"]["ref"])
                if item.get("continuity_mode") not in ("first_frame", "reference", "extension"):
                    fail("INVALID_CONTINUITY_MODE", item)
                if "figure_number" in item:
                    fail("SOURCE_REFERENCE_HAS_FIGURE_NUMBER", item)
            else:
                require(item, basic + " ref", "reference_plan")
                ref(item["ref"])
                if "source" in item:
                    fail("REFERENCE_SOURCE_CONFLICT", item)
                if "continuity_mode" in item:
                    fail("STATIC_REFERENCE_CONTINUITY_MODE", item)
            if not isinstance(item["excluded_roles"],list):
                fail("INVALID_REFERENCE_ROLES",item)
            if item["status"] == "mounted" and not (item.get("actual_slot") and item.get("mount_evidence")):
                fail("MOUNT_EVIDENCE_REQUIRED",item)
            if item["status"] != "mounted" and ("actual_slot" in item or "mount_evidence" in item):
                fail("UNVERIFIED_MOUNT_CLAIM",item)
            if "source" not in item:
                if item["media_type"] == "image" and (type(item.get("figure_number")) is not int or item["figure_number"] < 1):
                    fail("INVALID_IMAGE_FIGURE", item)
                if item["media_type"] != "image" and "figure_number" in item:
                    fail("INVALID_IMAGE_FIGURE", item)


def read_pair(root, artifact):
    phase = layout(artifact)
    md, record = inside(root, artifact["path"]), inside(root, artifact["record_path"])
    if md != root / artifact["path"] or record != root / artifact["record_path"]:
        fail("PATH_ALIAS", artifact["path"])
    if not md.is_file() or not record.is_file():
        fail("SOURCE_MISSING", artifact["artifact_id"])
    raw, rr = md.read_bytes(), record.read_bytes()
    if digest(raw) != artifact["sha256"] or digest(rr) != artifact["record_sha256"]:
        fail("ARTIFACT_DIGEST_MISMATCH", artifact["artifact_id"])
    source = raw.decode("utf-8")
    if "N2D-RECORD" in source or re.search(r"(?m)^\s*(?:`{3,}|~{3,})\s*json\b", source, re.I):
        fail("MIXED_MARKDOWN_RECORD", artifact["path"])
    from production_project import strict_object, reject_constant
    def finite(value):
        import math
        result = float(value)
        if not math.isfinite(result):
            fail("INVALID_JSON", value)
        return result
    obj = json.loads(rr, object_pairs_hook=strict_object, parse_constant=reject_constant, parse_float=finite)
    exact(obj, "schema_version artifact_id workline phase kind revision document records", artifact["record_path"])
    expected = {"schema_version": 2, "artifact_id": artifact["artifact_id"], "workline": artifact["workline"],
                "phase": phase, "kind": artifact["kind"], "revision": artifact["revision"],
                "document": {"path": artifact["path"], "sha256": artifact["sha256"]}}
    if any(obj[k] != v for k, v in expected.items()) or type(obj["schema_version"]) is not int:
        fail("RECORD_DOCUMENT_MISMATCH", artifact["record_path"])
    ids = set()
    if not isinstance(obj["records"], list) or not obj["records"]:
        fail("EMPTY_RECORDS", artifact["record_path"])
    for item in obj["records"]:
        exact(item, "id kind locator uses data", artifact["record_path"])
        if not isinstance(item["id"], str) or not item["id"].strip() or item["id"] in ids or item["kind"] not in RECORD_KINDS[artifact["kind"]]:
            fail("INVALID_RECORD", item["id"])
        ids.add(item["id"])
        if phase == "P13":
            profile_kinds = {"voice_profile", "soundscape"}
            profile_file = artifact["path"].endswith("/voice-profiles.md")
            if (item["kind"] in profile_kinds) != profile_file:
                fail("INVALID_RECORD_DELIVERY_PATH", item["id"])
        if item["kind"] == "generation_segment" and not re.fullmatch(r"SEG(?!000000)[0-9]{6}", item["id"]):
            fail("INVALID_SEGMENT_ID", item["id"])
        locator_text(source, item["locator"])
        if not isinstance(item["uses"], list):
            fail("INVALID_REFERENCE", item["id"])
        for r in item["uses"]:
            ref(r)
        validate_data(item["kind"], item["data"], item["id"])
    if artifact["kind"] == "storyboard_panels":
        typed_kind = panel_selection_kind(artifact["path"])
        if typed_kind:
            _validate_typed_panel_records(obj["records"], typed_kind)
    return source, obj


def _validate_panel_relations(artifact, item, known, phase_owners):
    """Check explicit panel links against the selected workline and scene."""
    data = item["data"]

    def reject(code, field, actual, limit, reason, *, status="FAIL"):
        evidence = {"workline": artifact["workline"], "path": artifact["record_path"],
                    "record_id": item["id"], "panel_id": data["panel_id"], "revision": artifact["revision"]}
        diagnostic = {
            "gate_id": code, "status": status, "field": field, "actual": actual, "limit": limit,
            "evidence": evidence, "reason": reason, "responsible_owner": "storyboard-development",
            "requirement_source": "storyboard-development/references/storyboard-and-previs.md#N2D-P11-M08",
            "required_method": "核对同场分镜与逐格来源，按授权修正后复验原面板及相邻连续性。"
        }
        message = (f"{artifact['record_path']} {item['id']} ({data['panel_id']}) "
                   f"{field}={actual!r}: {reason}，要求 {limit}")
        raise Error(code, message, diagnostic=diagnostic)

    if data.get("creates_cut", False) is not False:
        reject("PANEL_IMPLICIT_CUT" if data["creates_cut"] is True else "INVALID_PANEL_CUT",
               "creates_cut", data["creates_cut"], False, "面板不能新增切点")

    if "projection_ref" in data:
        projection = data["projection_ref"]
        if (not isinstance(projection, dict) or projection.get("kind") not in ("shot", "phase")
                or not isinstance(projection.get("id"), str) or not projection["id"].strip()):
            reject("INVALID_PROJECTION_REF", "projection_ref", projection,
                   "shot/phase + ID", "投影引用格式错误")
        if projection["id"] not in known[projection["kind"]]:
            reject("UNRESOLVED_PROJECTION_REF", "projection_ref", projection,
                   "同场有效镜头或相位", "投影目标不存在")

    # A composite panel may explicitly cite several shots. A beat or a
    # projection alone does not authorize inferring another source shot.
    sources = data["source_refs"]
    shots = {data["shot_ref"]} | {r["id"] for r in sources if r["kind"] == "shot"}
    phases = [(f"phase_refs[{i}]", phase) for i, phase in enumerate(data["phase_refs"])]
    phases.extend((f"source_refs[{i}]", r["id"]) for i, r in enumerate(sources) if r["kind"] == "phase")
    for field, phase in phases:
        owners = phase_owners.get(phase)
        if not owners:
            reject("PANEL_PHASE_OWNER_UNKNOWN", field, phase, sorted(shots),
                   "分镜未登记该相位的所属镜头", status="UNKNOWN")
        if owners.isdisjoint(shots):
            reject("PANEL_PHASE_SHOT_MISMATCH", field, phase, sorted(shots),
                   f"相位所属镜头 {sorted(owners)} 与面板来源不符")


def validate_state_pairs(root, artifacts, state=None, requested_workline=None):
    ids, paths = set(), set()
    boards, typed_panels, loaded = {}, [], {}
    for a in artifacts:
        key = (a["workline"], a["artifact_id"])
        if key in ids or a["path"] in paths or a["record_path"] in paths:
            fail("DUPLICATE_ARTIFACT", key)
        ids.add(key)
        paths.update((a["path"], a["record_path"]))
        layout(a)
        from production_project import shared_with
        allowed = shared_with(a)
        if requested_workline is None or a["workline"] == requested_workline or requested_workline in allowed:
            _, obj = read_pair(root, a)
            loaded[(a["workline"], a["artifact_id"])] = obj
            if a["kind"] == "storyboard":
                for item in obj["records"]:
                    if item["kind"] == "storyboard":
                        board = item["data"]
                        if "entry_return" in a:
                            from production_blocking import fingerprint
                            proof = a["entry_return"]
                            if (not board.get("blocking_draft") or not board.get("entry_methods")
                                    or proof.get("record_sha256") != a["record_sha256"]
                                    or proof.get("methods_sha256") != fingerprint(board["entry_methods"])):
                                fail("ENTRY_EXECUTION_INVALID", a["path"])
                        boards[(a["workline"], board.get("scene_id"))] = board
            typed_kind = panel_selection_kind(a["path"]) if a["kind"] == "storyboard_panels" else None
            if typed_kind:
                typed_panels.append((a, obj))
    panel_ids = set()
    for artifact, obj in typed_panels:
        parts = artifact["path"].replace("\\", "/").split("/")
        scene = parts[-2] if len(parts) >= 2 else ""
        board = boards.get((artifact["workline"], scene))
        if board is None:
            fail("PANEL_STORYBOARD_MISSING", artifact["path"])
        # A cross-scene sheet lives only under the first scene. Extend its
        # lookup solely through explicit spans of plans owned by that scene.
        local_shots = list(board["ordered_shots"])
        if panel_selection_kind(artifact["path"]) == "production":
            foreign = {span.get("shot_ref") for seg in board.get("segment_plan", []) if isinstance(seg, dict)
                       for span in seg.get("spans", []) if isinstance(span, dict) and span.get("board_ref")}
            for (wl, sc), other in boards.items():
                if wl == artifact["workline"] and sc != scene:
                    local_shots.extend(sh for sh in other["ordered_shots"] if sh["shot_id"] in foreign)
        shots = {shot["shot_id"] for shot in local_shots}
        phase_owners = {}
        for shot in local_shots:
            for phase_id in shot["phase_ids"]:
                if isinstance(phase_id, str):
                    phase_owners.setdefault(phase_id, set()).add(shot["shot_id"])
        phases = set(phase_owners)
        for phase in board.get("phases", []) or []:
            if isinstance(phase, dict) and isinstance(phase.get("id"), str):
                phases.add(phase["id"])
        beats = set()
        for beat in board.get("beats", []) or []:
            if isinstance(beat, dict) and isinstance(beat.get("id"), str):
                beats.add(beat["id"])
            elif isinstance(beat, str):
                beats.add(beat)
        known = {"shot": shots, "phase": phases, "beat": beats}
        for item in obj["records"]:
            if item["kind"] not in ("panel", "panel_coverage"):
                continue
            data = item["data"]
            if item["kind"] == "panel":
                if not isinstance(data["shot_ref"], str) or data["shot_ref"] not in shots:
                    fail("UNRESOLVED_PANEL_SHOT", item["id"])
                for phase_id in data.get("phase_refs", []):
                    if not isinstance(phase_id, str) or phase_id not in phases:
                        fail("UNRESOLVED_PANEL_PHASE", item["id"])
                pid_key = (artifact["workline"], scene, data.get("panel_id"))
                if pid_key in panel_ids:
                    fail("DUPLICATE_PANEL_ID", item["id"])
                panel_ids.add(pid_key)
                refs = data.get("source_refs", [])
            else:
                refs = data.get("scope_refs", [])
            for r in refs:
                if r["id"] not in known.get(r["kind"], set()):
                    fail("UNRESOLVED_PANEL_SOURCE", item["id"])
            if item["kind"] == "panel":
                _validate_panel_relations(artifact, item, known, phase_owners)
    if state:
        active = {x["phase"] for x in state["phases"] if x["lifecycle"] in ("ready_for_review","accepted")}
        for wl in ({state["workline"]} if state.get("workline") else {a["workline"] for a in artifacts}):
            if requested_workline is not None and requested_workline != wl:
                continue
            owned = [a for a in artifacts if a["workline"] == wl]
            inv_artifact=next((a for a in owned if a["kind"]=="asset_inventory"),None)
            inventory=None
            if inv_artifact:
                _,obj=read_pair(root,inv_artifact)
                inventory=obj["records"][0]["data"]
            scene_unit_map = inventory.get("scene_unit_map") if inventory else None
            if inventory:
                allowed_units = set(inventory["unit_ids"])
                for a in owned:
                    obj = loaded.get((wl, a["artifact_id"]))
                    if not obj:
                        continue
                    for item in obj["records"]:
                        if item["kind"] in ("asset", "variant", "image_target") and "unit_ids" in item["data"]:
                            if set(item["data"]["unit_ids"]) - allowed_units:
                                fail("ASSET_UNIT_SCOPE_UNKNOWN", item["id"])
                if scene_unit_map is not None:
                    for a in owned:
                        if a["phase_anchor"] != "N2D-P11":
                            continue
                        relative = a["path"].split(f"{ROOTS['P11']}/{wl}/", 1)[1]
                        matched = re.search(r"(?:^|/)(SC[0-9]{6})(?:\.md|/)", relative)
                        if not matched or not relative.startswith(scene_unit_map.get(matched.group(1), "") + "/"):
                            fail("P11_UNIT_PATH_MISMATCH", a["path"])
                    for a in owned:
                        if a["phase_anchor"] != "N2D-P14":
                            continue
                        relative = a["path"].split(f"{ROOTS['P14']}/{wl}/", 1)[1]
                        head, _, rest = relative.partition("/")
                        if not rest or head not in allowed_units:
                            fail("P14_UNIT_VIEW_REQUIRED", a["path"])
                        obj = loaded.get((wl, a["artifact_id"]))
                        for item in (obj or {}).get("records", []):
                            if item["kind"] == "delivery_manifest" and item["data"]["unit_ids"] != [head]:
                                fail("P14_UNIT_VIEW_SCOPE", item["id"])
            if isinstance(state, AuditView):
                inventory = state.inventory_for_unit(inventory)
            for phase in sorted(active):
                if isinstance(state, AuditView) and phase not in state.due:
                    continue
                require_phase_delivery(phase, wl, owned, inventory, state=state, boards=boards)


def _previs_due(wl, unit, inventory, state, boards):
    """Missing evidence cannot remove a file obligation."""
    from production_decisions import board_duties
    if not state or not boards or not inventory:
        return True
    mapping = inventory.get("scene_unit_map") or {}
    scenes = [sc for sc in inventory["scene_ids"] if mapping.get(sc, unit) == unit]
    segments = [s for sc in scenes for s in boards.get((wl, sc), {}).get("segment_plan", [])]
    if not segments:
        return True
    return any(board_duties(state, state, wl, unit, seg, scenes)["final_previs"] for seg in segments)


def require_phase_delivery(phase, wl, owned, inventory, *, state=None, boards=None):
    """One registered-file contract for check, ready_for_review and accepted."""
    prefix = f"{ROOTS[phase]}/{wl}/"
    paths = {a["path"] for a in owned if a["phase_anchor"] == "N2D-" + phase}
    units = set(inventory["unit_ids"]) if inventory else set()
    mapping = inventory.get("scene_unit_map") if inventory else None

    def require_file(name, code="INCOMPLETE_PHASE_DELIVERY"):
        if prefix + name not in paths:
            fail(code, prefix + name)

    if phase == "P10":
        require_file("inventory.md")
        require_file("style.md")
        for category, count in inventory["category_counts"].items():
            name = ("characters/" if category in CATEGORIES[:5] else "") + category + ".md"
            if (prefix + name in paths) != bool(count):
                fail("ASSET_CATEGORY_COVERAGE", prefix + name)
        for check in inventory["white_block_checks"]:
            board = (boards or {}).get((wl, check["scene_id"]), {})
            if check.get("pending_entry") or board.get("blocking_draft") and not check.get("director_basis"):
                fail("SCENE_ENTRY_PENDING", check["scene_id"])
        if any(c["required"] and c.get("scene_scheme") != "fused" for c in inventory["white_block_checks"]):
            require_file("white-blocks.md", "WHITE_BLOCK_REQUIRED")
    elif phase == "P11":
        if not any(a["kind"] == "storyboard" for a in owned):
            fail("INCOMPLETE_PHASE_DELIVERY", prefix + "storyboard")
        for scene in inventory["scene_ids"] if inventory else ():
            if (boards or {}).get((wl, scene), {}).get("blocking_draft"):
                fail("BLOCKING_DRAFT_ONLY", scene)
            require_file((mapping[scene] + "/" if mapping is not None else "") + scene + ".md")
    elif phase == "P12":
        units.update(path.split("/")[-1].rsplit("-", 1)[0] for path in paths)
        if not units:
            fail("INCOMPLETE_PHASE_DELIVERY", prefix + "UNIT")
        for unit in sorted(units):
            require_file(f"{unit}-video.md")
            require_file(f"{unit}-wiring.md")
            if prefix + unit + "-previs.md" not in paths and _previs_due(wl, unit, inventory, state, boards):
                require_file(f"{unit}-previs.md")
    elif phase == "P13":
        require_file("voice-profiles.md")
        if not units and not any(path.endswith("-audio.md") for path in paths):
            fail("INCOMPLETE_PHASE_DELIVERY", prefix + "UNIT-audio.md")
        for unit in sorted(units):
            require_file(unit + "-audio.md")
    elif phase == "P14":
        for folder in ([u + "/" for u in sorted(units)] if mapping is not None else [""]):
            require_file(folder + "delivery.md")
            require_file(folder + "review.md")


def validate_placement(layout, *, target=False):
    """Validate placements, including grouped extras and a single instance per prop."""
    anchors = layout["geometry_anchors"]
    people, props = layout["occupants"], layout["prop_positions"]
    if not isinstance(anchors, list) or not all(isinstance(a,str) and a.strip() for a in anchors) or len(set(anchors)) < 2:
        fail("INVALID_WHITE_BLOCK", "geometry_anchors")
    if (not isinstance(people,list) or not isinstance(props,list)
            or any(not isinstance(p,dict) for p in people + props)):
        fail("INVALID_WHITE_BLOCK", "occupants/prop_positions")
    regions = {}
    for actor in people:
        require(actor, "identity_ref location_anchors facing head_facing pose held_prop_refs", "occupant")
        points = actor["location_anchors"]
        if isinstance(points, list) and any(a not in anchors for a in points):
            fail("WHITE_BLOCK_GEOMETRY_MISMATCH", points)
        if (not isinstance(points, list) or len(set(points)) < 2
                or not isinstance(actor["held_prop_refs"], list)
                or not all(isinstance(actor[k],str) and actor[k].strip() for k in ("facing","head_facing","pose"))):
            fail("INVALID_WHITE_BLOCK", actor)
        if target and actor.get("marker_carrier", "身体") not in ("身体","色座"):
            fail("INVALID_WHITE_BLOCK", "marker_carrier")
        count = actor.get("group_count", 1)
        if type(count) is not int or count < 1 or ("group_count" in actor and actor["held_prop_refs"]):
            fail("INVALID_WHITE_BLOCK", "group_count")
        region = actor.get("region")
        if region is not None:
            if not isinstance(region,str) or not region.strip():
                fail("INVALID_WHITE_BLOCK", "region")
            regions[region] = regions.get(region,0) + count
    if any("group_count" in o for o in people) or "region_counts" in layout or "total_count" in layout:
        counts = layout.get("region_counts")
        if (not isinstance(counts,dict) or not all(type(n) is int and n > 0 for n in counts.values())
                or not all("region" in o for o in people) or counts != regions
                or type(layout.get("total_count")) is not int or layout["total_count"] != sum(regions.values())):
            fail("INVALID_WHITE_BLOCK", "region_counts")
    for pos in props:
        require(pos,"prop_ref holder_ref position","prop_positions")
        prop = pos["prop_ref"]
        if not isinstance(pos["position"],str) or not pos["position"].strip():
            fail("INVALID_WHITE_BLOCK", "position")
        if sum(other.get("prop_ref") == prop for other in props) != 1:
            fail("INVALID_WHITE_BLOCK", "duplicate prop")
        holders = [o["identity_ref"] for o in people if prop in o["held_prop_refs"]]
        if holders != ([pos["holder_ref"]] if pos["holder_ref"] else []):
            fail("WHITE_BLOCK_ENTRY_STATE_MISMATCH", "holder_ref")
        if holders and (not isinstance(pos.get("hand"),str) or not pos["hand"].strip()):
            fail("WHITE_BLOCK_ENTRY_STATE_MISMATCH", "hand")
    for actor in people:
        held = actor["held_prop_refs"]
        if any(held.count(r) > 1 for r in held):
            fail("WHITE_BLOCK_ENTRY_STATE_MISMATCH", "duplicate held prop")
        if any(sum(pos["prop_ref"] == r for pos in props) != 1 for r in actor["held_prop_refs"]):
            fail("WHITE_BLOCK_ENTRY_STATE_MISMATCH", "held_prop_refs")


def binding_error(scene, field, actual, expected):
    reason = f"{scene} 融合入口 {field} 与同版场稿或实际选图不符"
    raise Error("FUSED_ENTRY_INVALID", reason, diagnostic=dict(
        field=field, evidence=scene, actual=actual, limit=expected, reason=reason))


def binding_basis(board, point, span):
    """Only source facts, never a digest of downstream figure assignments."""
    from production_blocking import director_basis
    basis = director_basis(board, point)
    source = basis.pop("source")
    return dict(basis, source_record=source,
                entry_span_id=span.get("span_id", f"SP{point['occurrence']}"),
                geometry_revision=point["state"].get("geometry_revision"))


def verify_fused_entries(rows, owner, check, first, current, decisions, model):
    from production_validation import source_plan
    from production_storyboard import entry_points
    scene = check["scene_id"]
    inventory = owner["payload"]
    unit = inventory.get("scene_unit_map", {}).get(scene, inventory["unit_ids"][0])
    bindings = check.get("entry_bindings", [])
    sources = [row for row in rows if row["kind"] == "storyboard" and row["scope"] == owner["scope"]
               and row["payload"]["scene_id"] == scene]
    if not sources and not bindings and not check.get("director_basis"):
        return []  # Existing single-target inventories may precede formal storyboards.
    if len(sources) != 1:
        binding_error(scene, "source_record", len(sources), "同工作线唯一场稿")
    source = sources[0]
    boards = [source]
    if not source["payload"].get("blocking_draft"):
        unit, boards = plan_boards(rows, owner["scope"], scene)
    plan = source_plan(boards, model or source["payload"].get("model_key"), decisions, unit)
    segments = plan["segments"]
    points = [p for p in entry_points(boards, segments, unit) if p["scene_id"] == scene]
    expected_bindings = [binding_basis(source, point,
                          segments[point["segment_id"]]["spans"][point["occurrence"]-1])
                         for point in points[1:]]
    if not points or len(bindings) != len(expected_bindings):
        binding_error(scene, "entry_bindings", len(bindings),
                      expected_bindings if points else "场稿缺少首个适用入口")
    selected = []
    for sid in {point["segment_id"] for point in points}:
        ids = [span.get("span_id", f"SP{idx}") for idx, span in enumerate(segments[sid]["spans"], 1)]
        if any(not isinstance(key, str) or not key.strip() for key in ids) or len(ids) != len(set(ids)):
            binding_error(scene, sid, ids, "段内唯一的区间标识")
    for i, point in enumerate(points):
        sid, index = point["segment_id"], point["occurrence"]
        record = bindings[i - 1] if i else check
        link = record["entry_layout_ref"]
        if i:
            for name, value in expected_bindings[i - 1].items():
                if record.get(name) != value:
                    binding_error(scene, f"{sid}/{index}/{name}", record.get(name), value)
        if point["binding"] is not None and point["binding"] != link:
            binding_error(scene, f"{sid}/{index}/entry_ref", point["binding"], link)
        target = current(link, owner)
        if (point["scheme"] not in (None, "fused") or link["scope"] != owner["scope"]
                or target["template_id"] != "SCENE-FUSED" or target["asset_id"] != first["asset_id"]
                or unit not in target.get("unit_ids", [unit])
                or target["scene_layout"]["geometry_revision"] != check["geometry_revision"]
                or target["scene_layout"]["scene_ref"] != first["scene_layout"]["scene_ref"]):
            binding_error(scene, f"{sid}/{index}/entry_layout_ref", link, [unit, check["geometry_revision"]])
        require_matching_white(point["state"], target)
        selected.append(link)
    return selected


def match_entries(rows, boards, plan, unit):
    """Resolve the existing inventory only. Never manufacture a figure or choose between ties."""
    from production_storyboard import entry_points
    scope = boards[0]["scope"]
    local = [r for r in rows if r["scope"] == scope]
    inventory = next((r["payload"] for r in local if r["kind"] == "inventory"), {})
    targets = {(r["source_locator"]["artifact_id"],r["id"]): r for r in local if r["kind"] == "image_target"}
    checks = {c["scene_id"]: c for c in inventory.get("white_block_checks", [])}
    seen = set()
    entries = []
    for point in entry_points(boards,plan["segments"],unit):
        state = point["state"]
        choice = checks.get(point["scene_id"], {})
        scheme = choice.get("scene_scheme") or point["scheme"]
        candidates, geometry = [], False
        for figure in inventory.get("image_figures", []):
            link = figure["image_target_ref"]
            row = targets.get((link["artifact_id"],link["record_id"]))
            if (figure["state"] != "active" or not row or link["scope"] != scope
                    or link["revision"] != row["version"]["revision"]
                    or link.get("sha256",row["version"]["sha256"]) != row["version"]["sha256"]):
                continue
            target = row["payload"]
            if unit not in target.get("unit_ids",[unit]):
                continue
            fused = target["template_id"] == "SCENE-FUSED"
            if fused != (scheme == "fused"):
                continue
            layout = target.get("scene_layout" if fused else "white_block")
            if not layout or layout["scene_ref"] != state["scene_ref"] or layout["geometry_anchors"] != state["geometry_anchors"]:
                continue
            if state.get("geometry_revision") != layout.get("geometry_revision"):
                continue
            geometry = True
            try:
                require_matching_white(state,target)
            except Error as exc:
                if exc.code not in ("WHITE_BLOCK_ENTRY_TYPE_MISMATCH","WHITE_BLOCK_ENTRY_STATE_MISMATCH"):
                    raise
                continue
            candidates.append(dict(ref=link,figure_number=figure["figure_number"]))
        point["scheme"] = scheme
        binding = point.pop("binding")
        if choice.get("scene_scheme") == "fused":
            scene = point["scene_id"]
            if scene in seen:
                record = next((b for b in choice.get("entry_bindings", [])
                               if (b["unit"], b["segment_id"], b["occurrence"]) ==
                               (unit, point["segment_id"], point["occurrence"])), None)
                if not record:
                    binding_error(scene, "occurrence", point["occurrence"], point["segment_id"])
                point["entry_span_id"] = record["entry_span_id"]
            else:
                seen.add(scene)
                record = choice
            if binding is not None and binding != record["entry_layout_ref"]:
                binding_error(scene, "entry_ref", binding, record["entry_layout_ref"])
            binding = record["entry_layout_ref"]
        if binding is not None:
            candidates = [item for item in candidates if item["ref"] == binding]
            if not candidates:
                fail("WHITE_BLOCK_ENTRY_STATE_MISMATCH", (unit,point["segment_id"],point["occurrence"],binding))
        if len(candidates) > 1:
            fail("WHITE_STATE_ENTRY_UNVERIFIED", (unit,point["segment_id"],"entry_ref"))
        point["action"] = "reuse" if candidates else "supplement" if geometry else "rebuild_geometry"
        if candidates:
            point.update(candidates[0])
        entries.append(point)
    return entries


def white_state_at(board, span):
    """Project a P11 entry state through existing ordered, preconditioned events.

    Events owned by an entire shot take effect after that shot, not at its start.
    Within-shot cuts require an explicit phase boundary or a timed event.
    """
    from production_storyboard import apply_events
    entry = board["entry_state"]
    require(entry,"scene_ref geometry_anchors occupants prop_positions","entry_state")
    shot_indices = {s["shot_id"]:i for i,s in enumerate(board["ordered_shots"])}
    current_index = shot_indices[span["shot_ref"]]
    shot = board["ordered_shots"][current_index]
    phases = {pid:i for i,pid in enumerate(shot["phase_ids"])}
    span_phases = span.get("phase_refs",[])
    first_phase = phases.get(span_phases[0]) if span_phases else None
    at = span["source_interval"]["start_ms"]
    clock = {}
    selected = []
    for event in board["state_events"]:
        view = event.get("shot_or_phase_ref",{})
        ident = view.get("id")
        if view.get("kind") == "shot":
            owner_index = shot_indices.get(ident)
            owner_phase = None
        elif view.get("kind") == "phase":
            owners = [i for i,s in enumerate(board["ordered_shots"]) if ident in s["phase_ids"]]
            owner_index = owners[0] if len(owners) == 1 else None
            owner_phase = phases.get(ident) if owner_index == current_index else None
        else:
            fail("WHITE_STATE_EVENT_UNLOCATED",event)
        if owner_index is None:
            fail("WHITE_STATE_EVENT_UNLOCATED",event)
        if "at_ms" in event:
            time = event["at_ms"]
            duration = board["ordered_shots"][owner_index].get("duration_budget_ms")
            if (type(time) is not int or time < clock.get(owner_index,0)
                    or type(duration) is not int or time > duration):
                fail("WHITE_STATE_ENTRY_UNVERIFIED", event)
            clock[owner_index] = time
        if owner_index < current_index:
            selected.append(event)
        elif owner_index == current_index:
            if type(event.get("at_ms")) is int:
                if event["at_ms"] <= at:
                    selected.append(event)
            elif owner_phase is not None and first_phase is not None:
                if owner_phase < first_phase:
                    selected.append(event)
                elif owner_phase == first_phase and at > 0:
                    fail("WHITE_STATE_ENTRY_UNVERIFIED",event)
            elif at > 0:
                fail("WHITE_STATE_ENTRY_UNVERIFIED",event)
    def entities(items,key):
        out = {}
        for item in items:
            r = item[key]
            ref(r)
            if r["record_id"] in out:
                fail("DUPLICATE_WHITE_ENTITY",r)
            out[r["record_id"]] = item
        return out
    occupants = entities(entry["occupants"],"identity_ref")
    props = entities(entry["prop_positions"],"prop_ref")
    if occupants.keys() & props.keys():
        fail("DUPLICATE_WHITE_ENTITY",span)
    result = apply_events(occupants | props,selected)
    if result["diagnostics"]:
        fail("WHITE_STATE_EVENT_UNVERIFIED",result["diagnostics"])
    return {**{k:entry[k] for k in ("geometry_revision","region_counts","total_count") if k in entry},
            "scene_ref":entry["scene_ref"],"geometry_anchors":entry["geometry_anchors"],
            "occupants":[result["states"][k] for k in occupants],
            "prop_positions":[result["states"][k] for k in props]}


def require_matching_white(state, target):
    from production_storyboard import entry_signature
    fused = target["template_id"] == "SCENE-FUSED"
    w = target["scene_layout" if fused else "white_block"]
    if state["scene_ref"] != w["scene_ref"] or state["geometry_anchors"] != w["geometry_anchors"]:
        fail("WHITE_BLOCK_GEOMETRY_MISMATCH",w["state_key"])
    expected_template = "WHITE-BLOCK" if state["occupants"] or state["prop_positions"] else "WHITE-EMPTY"
    if not fused and target["template_id"] != expected_template:
        fail("WHITE_BLOCK_ENTRY_TYPE_MISMATCH",expected_template)
    if entry_signature(state) != entry_signature(w):
        fail("WHITE_BLOCK_ENTRY_STATE_MISMATCH",w["state_key"])
    for actor in state["occupants"]:
        marker = next(o for o in w["occupants"] if o["identity_ref"] == actor["identity_ref"])
        if any(k in actor and actor[k] != marker.get(k, "身体") for k in ("marker_color","marker_carrier")):
            fail("WHITE_BLOCK_ENTRY_STATE_MISMATCH", w["state_key"])


# Only the exact unreturned prior draft may be inspected for a same-scene
# recovery. Registration, ordinary reads and all later revisions stay strict.
_repair_draft = ContextVar("repair_draft", default=None)


def figure_error(field, actual, limit, evidence):
    reason = f"{field}：{actual}，要求 {limit}"
    raise Error("P10-FIGURE-UNIT", reason, diagnostic=dict(
        field=field, actual=actual, limit=limit, evidence=evidence, reason=reason))


def figure_lineage(rows, scope, units, *, diagnostics=None):
    """Validate every local edge before filtering by episode, including variants without images."""
    roster = set(units)
    local = [r for r in rows if r["scope"] == scope and r["kind"] in ("asset", "variant", "image_target")]
    index = {(r["source_locator"]["artifact_id"], r["id"]): r for r in local}
    domains, parents, problems = {}, {}, []

    def problem(row, field, actual, limit):
        problems.append(dict(record=row["id"], location=row["source_locator"], field=field,
                             actual=actual, limit=limit))

    for key, row in index.items():
        ids = row["payload"].get("unit_ids", list(roster))
        if (not isinstance(ids, list) or not ids or not all(isinstance(u, str) for u in ids)
                or len(ids) != len(set(ids)) or not set(ids) <= roster):
            problem(row, "unit_ids", ids, sorted(roster))
            continue
        domains[key] = set(ids)
    for key, row in index.items():
        p = row["payload"]
        if row["kind"] == "asset":
            continue
        image = row["kind"] == "image_target"
        if image:
            for source in p.get("source_refs", []):
                source_key = source["artifact_id"], source["record_id"]
                if (source["scope"] == scope and source_key in domains and key in domains
                        and not domains[key] <= domains[source_key]):
                    problem(row, "source_refs", sorted(domains[key]),
                            dict(source=source, units=sorted(domains[source_key])))
        field = "asset_ref" if image else "parent_asset_ref"
        link = p.get(field)
        if not isinstance(link, dict) or link.get("scope") != scope:
            problem(row, field, link, scope)
            continue
        parent_key = link.get("artifact_id"), link.get("record_id")
        parent = index.get(parent_key)
        if not parent or parent["kind"] not in ("asset", "variant"):
            problem(row, field, link, "同工作线确切资产或变体")
            continue
        base = parent["payload"]
        if (link.get("revision") != parent["version"]["revision"]
                or "sha256" in link and link["sha256"] != parent["version"]["sha256"]):
            # Impact queries need both revisions. Selection must never consume a stale edge.
            if diagnostics is None:
                problem(row, field, link, parent["version"])
            else:
                issue = dict(code="STALE_REFERENCE", id=row["id"], ref=link)
                if issue not in diagnostics:
                    diagnostics.append(issue)
        if image and p.get("asset_id") != base.get("asset_id"):
            problem(row, "asset_id", p.get("asset_id"), base.get("asset_id"))
        white = (image and p.get("template_id") in ("WHITE-EMPTY", "WHITE-BLOCK")
                 and p.get("category") == "white-blocks" and base.get("category") == "scenes")
        if not white and p.get("category") != base.get("category"):
            problem(row, "category", p.get("category"), base.get("category"))
        if key in domains and parent_key in domains and not domains[key] <= domains[parent_key]:
            problem(row, "unit_ids", sorted(domains[key]), dict(parent=link, units=sorted(domains[parent_key])))
        parents[key] = parent_key

    paths = {}
    for key, row in index.items():
        chain = []
        while key in parents:
            if key in chain:
                problem(row, "parent_asset_ref", chain, "无环且终止于母版")
                break
            chain.append(key)
            key = parents[key]
        if row["kind"] == "image_target":
            paths[row["id"]] = [dict(artifact_id=a, record_id=i, version=index[a, i]["version"],
                                      record_sha256=index[a, i]["record_sha256"])
                                for a, i in (chain + [key])[1:]]
    if problems:
        figure_error("asset_ref / parent_asset_ref / unit_ids", problems,
                     "逐条回查同类、同版、同线母版及适用集", scope)
    return paths


def person_figures(rows, inventory, wl):
    """Resolve active figures and their independent asset and parent revisions on this line."""
    index = {(r["source_locator"]["artifact_id"],r["id"]):r for r in rows if r["scope"]["workline"] == wl}

    def lookup(link, kinds):
        row = index.get((link["artifact_id"],link["record_id"]))
        if (row and row["kind"] in kinds and row["scope"] == link["scope"]
                and row["version"]["revision"] == link["revision"]
                and ("sha256" not in link or row["version"]["sha256"] == link["sha256"])):
            return row

    figures = {}
    for item in inventory.get("image_figures", []):
        if item["state"] != "active":
            continue
        link = item["image_target_ref"]
        row = lookup(link, {"image_target"})
        if not row:
            continue
        image = row["payload"]
        if not (image.get("template_id") or "").startswith(("CHAR-", "GROUP")):
            continue
        asset = lookup(image["asset_ref"], {"asset","variant"})
        if (not asset or asset["payload"]["category"] not in CATEGORIES[:5]
                or image["asset_id"] != asset["payload"]["asset_id"]):
            continue
        family = image["asset_ref"]
        units = set(inventory.get("unit_ids", []))
        for data in (image, asset["payload"]):
            units.intersection_update(data.get("unit_ids", units))
        if asset["kind"] == "variant":
            family = asset["payload"]["parent_asset_ref"]
            parent = lookup(family, {"asset"})
            if not parent or parent["payload"]["category"] != asset["payload"]["category"]:
                continue
            units.intersection_update(parent["payload"].get("unit_ids", units))
        figures[row["id"]] = dict(person=family, category=asset["payload"]["category"],
            ref=link, asset=image["asset_ref"], units=sorted(units), number=item["figure_number"])
    return figures


def validate_links(rows, wl, grants=None, diagnostics=None, *, decisions=(), aspect_ratio=None,
                   model=None, evidence=(), audit_unit=None, reentry=None):
    """Cross-file figure/white-block identity checks, without semantic image claims."""
    from production_project import reference_targets, _edge_allowed
    diagnostics = diagnostics if diagnostics is not None else []
    by_line = {}
    for row in rows:
        if row["kind"] == "inventory":
            owner = row["scope"]["workline"]
            if owner in by_line:
                fail("DUPLICATE_INVENTORY", owner)
            by_line[owner] = row

    def resolve(r, owner, kinds):
        ref(r)
        targets, error = reference_targets(r, owner["scope"]["project"], rows)
        if error or len(targets) != 1:
            fail(error or "AMBIGUOUS_REFERENCE", r)
        t = targets[0]
        if not _edge_allowed(owner, t, r.get("shared"), grants):
            fail("CROSS_WORKLINE_REFERENCE", r)
        if t["kind"] not in kinds:
            fail("INVALID_TARGET_REFERENCE",r)
        if t["version"]["revision"] != r["revision"] or (r.get("sha256") and t["version"]["sha256"] != r["sha256"]):
            issue={"code":"STALE_REFERENCE","id":owner["id"],"ref":r}
            if issue not in diagnostics:
                diagnostics.append(issue)
        return t

    def identity(r):
        return (r["scope"].get("workline"), r["artifact_id"], r["record_id"])

    from production_decisions import require_scene_scheme
    inventory = by_line.get(wl, {}).get("payload", {})
    if inventory:
        figure_lineage(rows, by_line[wl]["scope"], inventory["unit_ids"], diagnostics=diagnostics)
    active = {identity(item["image_target_ref"]): item["image_target_ref"]["revision"]
              for item in inventory.get("image_figures", []) if item["state"] == "active"}

    def current(r, owner):
        target = resolve(r, owner, {"image_target"})
        if (active.get(identity(r)) != r["revision"]
                or target["version"]["revision"] != r["revision"]
                or (r.get("sha256") and target["version"]["sha256"] != r["sha256"])):
            fail("INVALID_SCENE_SOURCE", r)
        return target["payload"]

    def master_geometry(scene, w):
        if (scene.get("geometry_anchors") != w["geometry_anchors"]
                or scene.get("environment") != w["environment"]):
            fail("INVALID_SCENE_SOURCE", w["scene_ref"])

    sources = [*rows, *evidence]
    drafts = {r["payload"]["scene_id"]:r for r in sources if r["kind"] == "storyboard"
              and r["scope"]["workline"] == wl and r["payload"].get("blocking_draft")}
    people = person_figures(rows, inventory, wl)
    for row in sources:
        if row["kind"] != "storyboard" or row["scope"]["workline"] != wl:
            continue
        board = row["payload"]
        if not board["white_block_check"]["required"]:
            continue
        unit = inventory.get("scene_unit_map", {}).get(board["scene_id"], (inventory.get("unit_ids") or [board["scene_id"]])[0])
        if audit_unit and unit != audit_unit:
            continue
        if board.get("blocking_draft"):
            if _repair_draft.get() == (wl, board["scene_id"], board["blocking_draft"], row.get("record_sha256")):
                continue
            if (reentry and reentry.get("previous") and reentry["workline"] == wl
                    and reentry["recovery_id"] == board["blocking_draft"]
                    and reentry["previous"]["record_sha256"] == row.get("record_sha256")):
                continue
        from production_storyboard import check_entry_identities
        check_entry_identities(board, people, unit, locator=row["source_locator"])
    schemes = {}
    selected = set()
    outside_unit = set()
    for check in inventory.get("white_block_checks", []):
        draft = drafts.get(check["scene_id"])
        if (draft and reentry and reentry.get("previous") and reentry["workline"] == wl
                and draft["payload"]["blocking_draft"] == reentry["recovery_id"]
                and check["scene_id"] == reentry["scene_id"]):
            diagnostics.append(dict(code="SCENE_ENTRY_PENDING", id=check["scene_id"]))
            continue
        if draft and not check.get("pending_entry"):
            from production_blocking import verify_returned_entry
            link = check.get("entry_white_ref") or check.get("entry_layout_ref")
            if not link:
                fail("WHITE_BLOCK_REQUIRED", check["scene_id"])
            unit = inventory.get("scene_unit_map", {}).get(check["scene_id"], inventory["unit_ids"][0])
            verify_returned_entry(draft, check, current(link, by_line[wl]), unit)
        if "scene_scheme" not in check:
            continue
        owner = by_line[wl]
        require_scene_scheme(decisions, owner["scope"], check)
        scheme = check["scene_scheme"]
        target = current(check["scene_ref"], owner)
        expected = {"single": "SCENE-MASTER", "separate": "SCENE-5", "fused": "SCENE-FUSED"}[scheme]
        domain = (target["asset_id"], check["geometry_revision"])
        if (target["template_id"] != expected or schemes.setdefault(domain, scheme) != scheme
                or target.get("scene_layout", target).get("geometry_revision") != domain[1]):
            fail("INVALID_SCENE_SOURCE", check["scene_id"])
        if scheme == "separate":
            masters = [current(r, owner) for r in target["source_refs"]]
            if not any(m["template_id"] == "SCENE-MASTER" and m["asset_id"] == domain[0]
                       and m.get("geometry_revision") == domain[1] for m in masters):
                fail("INVALID_SCENE_SOURCE", check["scene_id"])
            if check["required"] and not check.get("entry_white_ref"):
                fail("WHITE_BLOCK_REQUIRED", check["scene_id"])
            if check.get("entry_white_ref"):
                white = current(check["entry_white_ref"], owner)
                if white["template_id"] not in ("WHITE-EMPTY", "WHITE-BLOCK") or white["asset_id"] != domain[0]:
                    fail("INVALID_WHITE_BLOCK_SOURCE", check["scene_id"])
                if (white["white_block"]["scene_ref"] not in target["source_refs"]
                        or current(white["white_block"]["scene_ref"], owner).get("geometry_revision") != domain[1]):
                    fail("INVALID_WHITE_BLOCK_SOURCE", check["scene_id"])
        if scheme == "fused":
            # Retain global geometry and decision checks. An excluded episode
            # cannot supply a verified binding for the episode under review.
            if audit_unit and inventory.get("scene_unit_map", {}).get(check["scene_id"], audit_unit) != audit_unit:
                outside_unit.add(identity(check["scene_ref"]))
                outside_unit.update(identity(b["entry_layout_ref"]) for b in check.get("entry_bindings", []))
                continue
            links = verify_fused_entries(sources, owner, check, target, current, decisions, model)
            selected.update(identity(link) for link in links)
        selected.add(identity(check["scene_ref"]))

    marker_by_actor = {}
    for owner in rows:
        if owner["scope"]["workline"] != wl:
            continue
        p = owner["payload"]
        if owner["kind"] == "inventory":
            for item in p["image_figures"]:
                if item["state"] == "active":
                    target = resolve(item["image_target_ref"], owner, {"image_target", "panel"})
                    if target["kind"] == "panel":
                        panel = target["payload"]
                        if (target["scope"] != owner["scope"] or panel.get("selection_kind") != "production"
                                or panel.get("cell") != 1 or not panel.get("segment_id")
                                or target["version"]["revision"] != item["image_target_ref"]["revision"]):
                            fail("P12_PANEL_FEED_INVALID", item)
        elif owner["kind"] == "reference_plan":
            inv = by_line.get(wl)
            figures = {i["figure_number"]: i for i in inv["payload"]["image_figures"]} if inv else {}
            for item in p["reference_plan"]:
                if item["media_type"] != "image" or "source" in item:
                    continue
                figure = figures.get(item["figure_number"])
                if not figure or figure["state"] != "active" or identity(figure["image_target_ref"]) != identity(item["ref"]):
                    fail("IMAGE_FIGURE_MISMATCH", item)
                target = resolve(item["ref"], owner, {"image_target", "panel"})
                if figure["image_target_ref"]["revision"] != item["ref"]["revision"] and target["version"]["revision"] == item["ref"]["revision"]:
                    fail("IMAGE_FIGURE_MISMATCH", item)
        elif owner["kind"] == "image_target":
            parent = resolve(p["asset_ref"],owner,{"asset","variant"})
            if parent["payload"]["asset_id"] != p["asset_id"]:
                fail("IMAGE_TARGET_ASSET_MISMATCH", owner["id"])
            if p["template_id"] == "CHAR-8":
                masters = [resolve(r,owner,{"image_target"}) for r in p["source_refs"]]
                if len(masters)!=1 or masters[0]["payload"]["template_id"]!="CHAR-4" or masters[0]["payload"]["asset_id"]!=p["asset_id"]:
                    fail("IDENTITY_MASTER_MISMATCH",owner["id"])
            if "scene_layout" in p and p["template_id"] != "SCENE-FUSED":
                fail("INVALID_SCENE_LAYOUT", owner["id"])
            if "scene_frame" in p:
                from production_templates import scene_layout_for
                scene_layout_for(p["template_id"], p)
                if p["template_id"] != "SCENE-MASTER" or p["scene_frame"]["aspect_ratio"] != aspect_ratio:
                    fail("INVALID_SCENE_FRAME", owner["id"])
            fused = p["template_id"] == "SCENE-FUSED"
            if not fused and not p.get("white_block"):
                continue
            w = p["scene_layout" if fused else "white_block"]
            if fused:
                key = (wl, owner["source_locator"]["artifact_id"], owner["id"])
                if key not in active:
                    continue
                if key not in selected and key not in outside_unit:
                    binding_error(owner["id"], "entry_layout_ref", key, "按同版场稿绑定活动融合图或退役未用图")
                master_geometry(current(w["scene_ref"], owner), w)
                for r in p["source_refs"]:
                    source = current(r, owner)
                    if r in w["prop_refs"]:
                        if source["template_id"] not in ("PROP-1", "PROP-4"):
                            fail("INVALID_SCENE_SOURCE", r)
                    elif (identity(r) == key or source["asset_id"] != p["asset_id"]
                          or source["template_id"] not in ("SCENE-MASTER", "SCENE-5", "SCENE-FUSED")
                          or source.get("scene_layout", source).get("geometry_revision") != w["geometry_revision"]):
                        fail("INVALID_SCENE_SOURCE", r)
            scene = resolve(w["scene_ref"], owner, {"image_target"})
            if scene["payload"].get("template_id") != "SCENE-MASTER" or scene["payload"]["asset_id"] != p["asset_id"]:
                fail("INVALID_WHITE_BLOCK_SOURCE", w["scene_ref"])
            for r in w["prop_refs"]:
                resolve(r, owner, {"image_target"})
            if not fused and w["base_white_ref"]:
                base = resolve(w["base_white_ref"], owner, {"image_target"})
                if base["payload"].get("template_id") != "WHITE-EMPTY" or identity(base["payload"]["white_block"]["scene_ref"]) != identity(w["scene_ref"]):
                    fail("INVALID_WHITE_BLOCK_SOURCE", w["base_white_ref"])
                if base["payload"]["white_block"]["geometry_anchors"] != w["geometry_anchors"]:
                    fail("WHITE_BLOCK_GEOMETRY_MISMATCH", w["state_key"])
            if fused or w["base_white_ref"]:
                entry_colors, entry_people = {}, set()
                for occupant in w["occupants"]:
                    actor = resolve(occupant["identity_ref"], owner, {"asset", "variant"})
                    if (actor["payload"]["category"] not in CATEGORIES[:5]
                                  or actor["version"]["revision"] != occupant["identity_ref"]["revision"]):
                        fail("INVALID_SCENE_SOURCE", occupant["identity_ref"])
                    if "group_count" in occupant and actor["payload"]["category"] not in ("ensembles","extras"):
                        fail("INVALID_WHITE_BLOCK", "group_count requires background extras")
                    ident = identity(occupant["identity_ref"])
                    if actor["kind"] == "variant":
                        ident = identity(actor["payload"]["parent_asset_ref"])

                    if ident in entry_people:
                        fail("INVALID_WHITE_BLOCK", "duplicate identity or variant")
                    entry_people.add(ident)
                    color = occupant["marker_color"].strip().casefold()
                    if active.get((wl,owner["source_locator"]["artifact_id"],owner["id"])) == owner["version"]["revision"]:
                        if marker_by_actor.setdefault(ident,color) != color:
                            fail("WHITE_BLOCK_COLOR_CHANGED", ident)
                    if entry_colors.setdefault(color,ident) != ident:
                        fail("WHITE_BLOCK_COLOR_COLLISION", color)
                if (wl,owner["source_locator"]["artifact_id"],owner["id"]) in active:
                    from production_storyboard import check_entry_identities
                    for uid in p.get("unit_ids", inventory["unit_ids"]):
                        check_entry_identities(dict(scene_id=owner["id"], entry_state=w), people, uid,
                                               locator=owner["source_locator"])
        elif owner["kind"] == "generation_segment":
            boards = {r["payload"]["scene_id"]:r for r in rows if r["kind"]=="storyboard" and r["scope"]==owner["scope"]}
            plan = resolve(p["reference_plan_ref"],owner,{"reference_plan"})
            expected = []
            spans = p["ordered_spans"]
            from production_storyboard import entry_signature
            previous = None
            for span in spans:
                scene = span.get("shot_ref","").split("-SH")[0]
                if scene not in boards:
                    fail("P11_SHOT_NOT_FOUND",span)
                board = boards[scene]["payload"]
                signature = (scene, entry_signature(white_state_at(board, span))
                             if board["white_block_check"]["required"] else None)
                if signature != previous:
                    expected.append((scene,span.get("span_id")))
                previous = signature
            checks = p["white_block_checks"]
            if [(c["scene_id"],c["entry_span_id"]) for c in checks] != expected or any(not i for _,i in expected):
                fail("WHITE_BLOCK_ENTRY_COVERAGE",expected)
            for c in checks:
                board = boards[c["scene_id"]]["payload"]
                if not set(board["white_block_check"]["trigger_codes"]) <= set(c["trigger_codes"]):
                    fail("WHITE_BLOCK_TRIGGER_LOST",c)
                if c["required"]:
                    fused = c.get("entry_layout_ref") is not None
                    link = c["entry_layout_ref" if fused else "entry_white_ref"]
                    target = resolve(link, owner, {"image_target"})
                    allowed = ("SCENE-FUSED",) if fused else ("WHITE-EMPTY", "WHITE-BLOCK")
                    if target["payload"].get("template_id") not in allowed:
                        fail("INVALID_WHITE_BLOCK_SOURCE", link)
                    span = next(s for s in spans if s["span_id"] == c["entry_span_id"])
                    state = white_state_at(board,span)
                    require_matching_white(state,target["payload"])
                    if not any(item.get("ref") == link for item in plan["payload"]["reference_plan"]):
                        fail("WHITE_BLOCK_WIRING_MISSING",c)


def verify_figure_history(old_root, old_artifacts, new_root, new_artifacts):
    """A figure cannot be reused, removed, or renumbered after publication."""
    old = {a["workline"]: a for a in old_artifacts if a["kind"] == "asset_inventory"}
    new = {a["workline"]: a for a in new_artifacts if a["kind"] == "asset_inventory"}
    for wl, artifact in old.items():
        if wl not in new:
            fail("FIGURE_HISTORY_LOST", wl)
        def entries(root, a):
            _, obj = read_pair(root, a)
            return {f["figure_number"]: f for item in obj["records"] for f in item["data"]["image_figures"]}
        before, after = entries(old_root, artifact), entries(new_root, new[wl])
        for n, f in before.items():
            def identity(x):
                r = x["image_target_ref"]
                return (r["scope"], r["artifact_id"], r["record_id"])
            if n not in after or identity(after[n]) != identity(f) or (f["state"] == "retired" and after[n]["state"] != "retired"):
                fail("FIGURE_HISTORY_LOST", n)
        if before and any(n <= max(before) for n in after.keys() - before.keys()):
            fail("FIGURE_NUMBER_REUSED", wl)


def _tree_snapshot(root):
    """Guard everything exchanged by the directory swap, including unregistered files."""
    import os
    def abort(error):
        raise error
    result = {}
    for parent, dirs, files in os.walk(root, onerror=abort):
        for name in dirs + files:
            path = Path(parent) / name
            if path.is_symlink() or path.resolve() != path:
                fail("PUBLICATION_ALIAS", path)
            if not path.is_dir() and not path.is_file():
                fail("PUBLICATION_ALIAS", path)
            result[path.relative_to(root)] = _digest(path) if path.is_file() else None
    return result


def _digest(path):
    with path.open("rb") as stream:
        h = hashlib.sha256()
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            h.update(chunk)
        return h.hexdigest()


def _swap_project(root, stage, verify):
    """Keep the original outside the disposable candidate directory."""
    import tempfile
    import shutil
    backup_dir = Path(tempfile.mkdtemp(prefix=".production-backup-", dir=root.parent))
    backup = backup_dir / root.name
    installed = False
    try:
        root.rename(backup)
        try:
            stage.rename(root)
            installed = True
            verify()
        except BaseException as cause:
            try:
                if installed:
                    root.rename(stage)
                backup.rename(root)
            except OSError as rollback:
                raise Error("PUBLICATION_ROLLBACK_FAILED", str(backup)) from rollback
            if isinstance(cause, OSError):
                raise Error("PUBLICATION_SWAP_FAILED", str(cause)) from cause
            raise
        shutil.rmtree(backup)
    finally:
        if not backup.exists():
            backup_dir.rmdir()


def publish_pairs(config_path, new, staging, apply=False):
    """Validate staged pairs and publish one project state transaction under the existing lock."""
    import tempfile
    import shutil
    from production_state import load_config, checked_state, protect_managed_context, lock, authorize_accepted_changes
    from production_project import records
    path = Path(config_path).absolute()
    from production_state import _publication_view, script_path, atomic
    staging = Path(staging).absolute()
    if staging != staging.resolve():
        fail("PUBLICATION_ALIAS", staging)
    with lock(path):
        original_config = path.read_bytes()
        data, root = load_config(path)
        original = _tree_snapshot(root)
        source = script_path(root, data)
        source_hash = _digest(source)
        if staging == root or staging.is_relative_to(root):
            fail("STAGING_OUTSIDE_PROJECT_REQUIRED", staging)
        old = checked_state(data, read_json(root / data["state_file"]), root)
        checked_state(data, new)
        protect_managed_context(old, new)
        authorize_accepted_changes(old, new)
        old_by = {(a["workline"], a["artifact_id"]): a for a in old["artifacts"]}
        new_by = {(a["workline"], a["artifact_id"]): a for a in new["artifacts"]}
        for key in old_by.keys() | new_by.keys():
            if (old_by.get(key) != new_by.get(key) and any(
                    panel_selection_kind(items[key]["path"]) == "manual_previs"
                    for items in (old_by, new_by) if key in items)):
                fail("PANEL_HISTORY_ONLY", key)
        if set(old_by) - set(new_by):
            fail("ARTIFACT_REMOVAL_UNAUTHORIZED", "retain identities")
        changed = [a for k, a in new_by.items() if a != old_by.get(k)]
        for a in changed:
            previous = old_by.get((a["workline"], a["artifact_id"]))
            if previous and (a["path"], a["record_path"]) != (previous["path"], previous["record_path"]):
                fail("ARTIFACT_PATH_CHANGED", a["artifact_id"])
            if previous and (a["sha256"], a["record_sha256"]) != (previous["sha256"], previous["record_sha256"]) and a["revision"] == previous["revision"]:
                fail("ARTIFACT_REVISION_REQUIRED", a["artifact_id"])
            if not previous:
                for key in ("path","record_path"):
                    if (root / a[key]).exists() or (root / a[key]).is_symlink():
                        fail("UNREGISTERED_TARGET_EXISTS",a[key])
            for field in ("path", "record_path"):
                candidate = staging / a[field]
                if candidate != inside(staging, a[field]):
                    fail("PUBLICATION_ALIAS", candidate)
            body, obj = read_pair(staging, a)
            # Review chapters share one scene file. An append may not change or
            # delete any existing independently recorded review or its prose.
            if previous and previous["kind"] == "professional_review":
                prior_source, prior_obj = read_pair(root, previous)
                if (not body.startswith(prior_source) or
                    obj["records"][:len(prior_obj["records"])] != prior_obj["records"]):
                    fail("REVIEW_HISTORY_CHANGED", a["artifact_id"])
        if any(a.get("entry_return") for a in old["artifacts"]):
            from production_rebind import guard_publish
            guard_publish(root, old, changed)
        def verify_candidate(stage):
            if (stage / path.name).read_bytes() != original_config:
                fail("PUBLICATION_CHANGED", path)
            if read_json(stage / data["state_file"]) != new:
                fail("PUBLICATION_CHANGED", data["state_file"])
            config_data, physical = load_config(stage / path.name)
            if physical != stage or config_data != data or _digest(script_path(stage, data)) != source_hash:
                fail("PUBLICATION_CHANGED", stage)
            checked_state(data, new, stage)
            if stage != root and any(a["kind"] == "storyboard" for a in new["artifacts"]):
                from production_blocking import publication
                publication(data, root, stage, old, new, changed)
            old_phases = {item["phase"]: item for item in old["phases"]}
            newly_accepted = [item["phase"] for item in new["phases"]
                              if item["lifecycle"] == "accepted"
                              and old_phases.get(item["phase"], {}).get("lifecycle") != "accepted"]
            if newly_accepted:
                from production_validation import phase_acceptance_failures, acceptance_error
                failures = []
                for accepted_phase in newly_accepted:
                    failures.extend(phase_acceptance_failures(stage / path.name, data, new, accepted_phase))
                if failures:
                    raise acceptance_error(failures)
            for wl in {a["workline"] for a in new["artifacts"]}:
                _, _, _, diags = records(stage / path.name, wl)
                if any(d["code"] in ("CROSS_WORKLINE_REFERENCE", "UNRESOLVED_REFERENCE", "REFERENCE_ARTIFACT_MISMATCH", "AMBIGUOUS_REFERENCE") for d in diags):
                    fail("UNAUTHORIZED_REFERENCE", diags)

        with tempfile.TemporaryDirectory(prefix=".production-publish-", dir=root.parent) as t:
            stage = Path(t) / root.name
            shutil.copytree(root, stage, symlinks=True)
            if _tree_snapshot(stage) != original:
                fail("PUBLICATION_CHANGED", root)
            inputs = {}
            for a in changed:
                for field in ("path", "record_path"):
                    candidate = staging / a[field]
                    if candidate != inside(staging, a[field]):
                        fail("PUBLICATION_ALIAS", candidate)
                    inputs[candidate] = a["sha256" if field == "path" else "record_sha256"]
                    target = inside(stage, a[field])
                    if target != stage / a[field]:
                        fail("PATH_ALIAS", a[field])
                    target.parent.mkdir(parents=True, exist_ok=True)
                    shutil.copyfile(candidate, target)
            if any(a["kind"] == "storyboard" for a in changed):
                from production_blocking import derive_revision
                new = derive_revision(root, old, new)
            atomic(stage / data["state_file"], new, replace=True)
            prepared = _tree_snapshot(stage)
            with _publication_view(root, stage, data):
                verify_candidate(stage)
                verify_figure_history(root, old["artifacts"], stage, new["artifacts"])
            result = {"state": new, "applied": False, "changed_artifacts": [a["artifact_id"] for a in changed]}
            if _tree_snapshot(root) != original or script_path(root, data) != source or _digest(source) != source_hash:
                fail("PUBLICATION_CHANGED", root)
            for candidate, digest in inputs.items():
                if candidate.resolve() != candidate or _digest(candidate) != digest:
                    fail("PUBLICATION_CHANGED", candidate)
            if _tree_snapshot(stage) != prepared:
                fail("PUBLICATION_CHANGED", stage)
            if apply:
                def reopen():
                    verify_candidate(root)
                    if _tree_snapshot(root) != prepared:
                        fail("PUBLICATION_CHANGED", root)
                _swap_project(root, stage, reopen)
                result["applied"] = True
            return result


class AuditView(dict):
    """In-memory read projection. No extra fields in persisted state or acceptance requests."""
    def __init__(self, state, wl, due, unit, multi):
        from production_state import audit_registration
        self.draft = audit_registration(state)
        self._snapshot = _snapshot(state)
        self.workline = wl
        super().__init__(state)
        self.unit, self.due = unit, list(due)
        self.delivery_versions = {a["artifact_id"]: a["record_sha256"] for a in state["artifacts"]
                                  if a["workline"] == wl and a["phase_anchor"] == "N2D-P14"}

        def visible(item):
            phase = item["phase_anchor"].removeprefix("N2D-")
            path = item["path"].split("/")
            if item["workline"] != wl:
                return False
            if phase == "P13" and path[-1] == "voice-profiles.md":
                return any(p >= "P11" for p in due)
            if phase not in due:
                return False
            if not unit or phase == "P10":
                return True
            if phase in ("P12", "P13"):
                return path[-1].startswith(unit + "-")
            return path[2] == unit or (not multi and not path[2].startswith("EP"))

        self["artifacts"] = [a for a in state["artifacts"] if visible(a)]
        # An entry source is evidence, not a delivered P11 artifact.
        self.binding_sources = [a for a in state["artifacts"] if a["workline"] == wl
                                and a["kind"] == "storyboard" and a != self.draft and not visible(a)]
        for phase in self["phases"]:
            if phase["phase"] not in due and phase["lifecycle"] == "accepted":
                # Future stages are outside the view. Preserve all actual decisions on disk.
                self["phases"] = [p for p in self["phases"] if p is not phase] + [dict(
                    phase, lifecycle="pending", review_status="not_started")]

        self.return_evidence = None
        self._seal = self.signature()

    def signature(self):
        return _snapshot([self._snapshot, self.workline, self.unit, self.due, self,
                          self.binding_sources, self.delivery_versions, self.draft, self.return_evidence])

    def verify(self, data, root, wl):
        if wl != self.workline or self.signature() != self._seal:
            fail("AUDIT_SCOPE_CHANGED", "工作线、阶段、单元、可见登记或 source_record 依据已改变")
        if _snapshot(read_json(inside(root, data["state_file"]))) != self._snapshot:
            fail("AUDIT_SCOPE_CHANGED", "状态已改变，重新读取完整登记并复验原范围")

        if self.return_evidence is not None:
            if self.return_evidence["grant"] != _snapshot([data["scope"], data["script_input"], self["decisions"]]):
                fail("AUDIT_SCOPE_CHANGED", "授权或输入已改变")
            # Cached phase results cannot stand in for the current physical pairs.
            for art in self.return_evidence["sources"]:
                for key, expected in (("path","sha256"), ("record_path","record_sha256")):
                    path = inside(root, art[key])
                    if not path.is_file() or digest(path.read_bytes()) != art[expected]:
                        fail("AUDIT_SCOPE_CHANGED", art[key])

    def binding_evidence(self, data, root, rows):
        """Reconstruct occurrence-specific P10 reads without adding P11 deliveries."""
        from audit_contract import catalog, check_unit_decisions
        from production_blocking import fingerprint, reference, verify_returned_entry
        from production_validation import source_plan
        wl = self.workline
        inventory = next((r for r in rows if r["kind"] == "inventory" and r["scope"]["workline"] == wl), None)
        if not inventory or "P10" not in self.due:
            return [], {}
        inv = inventory["payload"]
        mapping = inv.get("scene_unit_map", {})
        checks = inv["white_block_checks"]
        scope = inventory["scope"]
        images = {r["id"]:r for r in rows if r["kind"] == "image_target" and r["scope"] == scope}
        hidden, edges, proofs, sources = [], {}, [], []
        boards = [a for a in self["artifacts"] + self.binding_sources
                  if a["kind"] == "storyboard" and a != self.draft]
        model = (data["production_spec"].get("video_model") or {}).get("model_key")

        def unit_of(scene):
            return mapping.get(scene, inv["unit_ids"][0] if len(inv["unit_ids"]) == 1 else None)

        def reject(scene, field, actual, expected):
            reason = f"{scene} / {field}：{actual}，要求 {expected}"
            raise Error("AUDIT_RETURN_INVALID", reason, diagnostic=dict(
                field=field, actual=actual, limit=expected, reason=reason,
                evidence=dict(workline=wl, unit=unit_of(scene), scene=scene)))

        def authorize(unit):
            units, _ = catalog(data, self, wl)
            if unit not in units:
                fail("UNIT_NOT_AUTHORIZED", unit)
            for phase in ("P10", "P11"):
                check_unit_decisions(data, dict(self, current_phase=phase), wl, unit)

        def load(art):
            try:
                source, obj = read_pair(root, art)
            except (Error, OSError) as exc:
                reject(Path(art["path"]).stem, "source_pair",
                       dict(path=art["path"], record_path=art["record_path"], cause=getattr(exc,"code","UNREADABLE")), "原场已登记双摘要")
            if len(obj["records"]) != 1:
                reject(Path(art["path"]).stem, "records", len(obj["records"]), 1)
            item = obj["records"][0]
            _, line = locator_text(source, item["locator"])
            return dict(id=item["id"], kind=item["kind"], scope=scope,
                        source_locator=dict(art, locator=item["locator"], line=line),
                        version=dict(revision=art["revision"], sha256=art["sha256"]),
                        record_sha256=art["record_sha256"], payload=dict(item["data"], uses=item["uses"]))

        # Ordinary fused boards still need their same-unit segment plan. They
        # confer no permission to resolve build references outside the view.
        formal = {unit_of(c["scene_id"]) for c in checks
                  if c.get("scene_scheme") == "fused" and not c.get("director_basis")}
        for art in self.binding_sources:
            path = Path(art["path"])
            unit = unit_of(path.stem)
            if unit and unit in formal and (not self.unit or self.unit == unit) and not art.get("entry_return"):
                if len(inv["unit_ids"]) > 1 and path.parent.name != unit:
                    reject(path.stem, "path", art["path"], unit)
                authorize(unit)
                board = load(art)
                sources.append(art)
                if board["payload"].get("blocking_draft"):
                    reject(path.stem, "entry_return", "未回传", "正式场稿或有效回传")
                hidden.append(board)

        for check in checks:
            pin = check.get("director_basis")
            if not pin or check.get("pending_entry"):
                continue
            scene = check["scene_id"]
            unit = unit_of(scene)
            link = pin.get("source") if isinstance(pin, dict) else None
            if not unit or not isinstance(link, dict) or unit != pin.get("unit") or link.get("scope") != scope:
                reject(scene, "director_basis", pin, dict(scope=scope, unit=unit))
            if self.unit and unit != self.unit:
                # Only the exact adjacent return use is out of scope. Never
                # suppress a different reference or a shared build dependency.
                bound = [check.get("entry_white_ref"), check.get("entry_layout_ref")]
                bound.extend(b["entry_layout_ref"] for b in check.get("entry_bindings", []))
                for ident, image in images.items():
                    payload = image["payload"]
                    if (payload["template_id"] in ("WHITE-BLOCK", "SCENE-FUSED")
                            and (payload.get("unit_ids") == [unit] or reference(image) in bound)
                            and link in payload["uses"]):
                        edges.setdefault(ident, []).append(dict(source=link, adjacent=True))
                continue
            authorize(unit)
            candidates = [a for a in boards if a["artifact_id"] == link.get("artifact_id")]
            if len(candidates) != 1:
                reject(scene, "source", link, "本场唯一已发布回传")
            art = candidates[0]
            path = Path(art["path"])
            if path.stem != scene or (len(inv["unit_ids"]) > 1 or path.parent.name != wl) and path.parent.name != unit:
                reject(scene, "source.path", str(path), [unit, scene])
            if not art.get("entry_return"):
                reject(scene, "entry_return", "未回传", "有效回传凭据")
            board = load(art)
            payload = board["payload"]
            receipt = art["entry_return"]
            methods = payload.get("entry_methods", {})
            opinions = receipt.get("independent_review", {})
            if (payload["scene_id"] != scene or reference(board) != link
                    or not re.fullmatch(r"first:[a-f0-9]{32}", str(payload.get("blocking_draft")))
                    or not isinstance(methods, dict) or not methods
                    or receipt.get("record_sha256") != art["record_sha256"]
                    or receipt.get("methods_sha256") != fingerprint(methods)
                    or not isinstance(opinions, dict) or opinions.keys() != methods.keys()
                    or not all(isinstance(v, str) and v.strip() for v in opinions.values())):
                reject(scene, "entry_return", link, "同版场稿、配对摘要与逐项独立复验")
            if art in self.binding_sources:
                hidden.append(board)
            sources.append(art)
            plan = source_plan([board], model or payload.get("model_key"), self["decisions"], unit)
            points = match_entries(rows, [board], plan, unit)
            first = check.get("entry_white_ref") or check.get("entry_layout_ref")
            if not points or points[0].get("ref") != first or not first:
                reject(scene, "entry_ref", first, "首个实际入口与盘点一致")
            verify_returned_entry(board, check, images[first["record_id"]]["payload"], unit)
            for point in points:
                target = point.get("ref")
                if not target:
                    reject(scene, "entry_ref", point["shot_ref"], "本次出现的活跃站位图")
                ident = target["record_id"]
                if art in self.binding_sources:
                    edges.setdefault(ident, []).append(dict(source=link, adjacent=False))
                span = plan["segments"][point["segment_id"]]["spans"][point["occurrence"]-1]
                proofs.append(dict(binding_basis(board, point, span), scene_id=scene, image=target,
                                   scheme=point["scheme"], path=art["path"], record_path=art["record_path"],
                                   figure_number=point["figure_number"], recovery_id=payload["blocking_draft"],
                                   sha256=art["sha256"], record_sha256=art["record_sha256"],
                                   locator=board["source_locator"]["locator"]))
        evidence = dict(grant=_snapshot([data["scope"], data["script_input"], self["decisions"]]),
                        sources=sources, points=proofs, edges=edges)
        if self.return_evidence is not None and self.return_evidence != evidence:
            fail("AUDIT_SCOPE_CHANGED", "回传依据或应审出现项已改变")
        if self.signature() != self._seal:
            fail("AUDIT_SCOPE_CHANGED", "应审范围在解析期间改变")
        self.return_evidence = evidence
        self._seal = self.signature()
        return hidden, edges

    def inventory_for_unit(self, inventory):
        if not inventory or not self.unit:
            return inventory
        mapping = inventory.get("scene_unit_map", {})
        return dict(inventory, unit_ids=[self.unit], scene_ids=[
            sc for sc in inventory["scene_ids"] if mapping.get(sc, self.unit) == self.unit],
            white_block_checks=[c for c in inventory["white_block_checks"]
                                if mapping.get(c["scene_id"], self.unit) == self.unit])


def plan_boards(rows, scope, scene):
    """Select by authorized inventory order, including scenes with no segment start."""
    local = [r for r in rows if r["scope"] == scope]
    sources = [r for r in local if r["kind"] == "storyboard"]
    inventory = next((r["payload"] for r in local if r["kind"] == "inventory"), {})
    mapping = inventory.get("scene_unit_map", {})
    units = inventory.get("unit_ids", [])
    unit = mapping.get(scene, units[0] if len(units) == 1 else scene)
    expected = [sc for sc in inventory.get("scene_ids", [scene]) if mapping.get(sc, unit) == unit]
    by_scene = {r["payload"]["scene_id"]: r for r in sources}
    if (len(by_scene) != len(sources) or scene not in expected or len(units) > 1 and not mapping
            or not set(expected) <= by_scene.keys()):
        fail("BOARD_PLAN_INVALID", [unit, scene, sorted(set(expected)-by_scene.keys())])
    return unit, [by_scene[sc] for sc in expected]
