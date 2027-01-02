"""Schema-2 physical delivery pairs; never index embedded Markdown records."""
import hashlib
import os
import shutil
import tempfile
from pathlib import Path
import json
import re
from production_state import Error, inside, read_json

# Frozen identities are readable without discovering or importing retired packages.
RETIRED_ACTION_TASKS = frozenset(
    f"N2D-P11-{owner}-T0{mode}"
    for owner in ("REAL", "MARTIAL", "FANTASY") for mode in (1, 2, 3)
)

OUTPUT_PATHS = {"assets": "P10-assets", "storyboards": "P11-storyboards",
                "video_prompts": "P12-video-prompts", "audio_prompts": "P13-audio-prompts",
                "delivery": "P14-delivery"}
ROOTS = dict(zip(("P10", "P11", "P12", "P13", "P14"), OUTPUT_PATHS.values()))
CATEGORIES = ("protagonists", "recurring-supporting", "episodic-characters", "ensembles",
              "extras", "scenes", "props", "static-vfx", "white-blocks")
SCENE = r"SC(?!000000)[0-9]{6}"
UNIT = rf"(?:EP(?!0000)[0-9]{{4}}|{SCENE})"
TRAJECTORY_IMAGES = ("INITIAL_PANORAMA", "PERSON_TRAJECTORY", "DUAL_TRAJECTORY")
PANEL_SELECTION_KINDS = ("director_previs", "production", "story_deduction", "manual_previs", "line_art", "action_previs")

def panel_selection_kind(path):
    """Return the typed panel kind for the split P11 layout, or None otherwise."""
    match = re.search(r"(?:^|/)panels/" + SCENE + r"/(director_previs|production|story_deduction|manual_previs|line_art|action_previs)\.md$",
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
    "storyboard": {"storyboard", "trajectory_prompt"}, "storyboard_panels": {"panel", "panel_coverage"},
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
    "trajectory_prompt": "scene_id representation shot_refs video_reference",
    "storyboard": "scene_id ordered_shots entry_state state_events exit_state style_ref white_block_check",
    "panel": "panel_id shot_ref phase_refs purpose shot_size",
    "panel_coverage": "selection_kind scope_refs basis",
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

    # Full replacements change the set of valid event subjects. Compare
    # transitions against their actual predecessors, not the opening cast.
    resets = board.get("blocking_resets", [])
    if not isinstance(resets, list) or any(not isinstance(r, dict) for r in resets):
        fail("WHITE_STATE_ENTRY_UNVERIFIED", "blocking_resets")
    if resets and all("at_ms" in r for r in resets):
        last = board["ordered_shots"][-1]
        white_state_at(board, dict(shot_ref=last["shot_id"], source_interval=dict(start_ms=last["duration_budget_ms"])))
    elif events:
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
            if field in prior and prior[field] is None:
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
    if kind == "generation_segment":
        marked = any(k in data for k in ("planning_contract","director_segment_ref","execution_order",
                                          "director_interval","execution_draft","video_model"))
        if marked:
            require(data, "planning_contract director_segment_ref execution_order director_interval video_model "
                          "model_key plan_revision order planned_generation_duration_ms ordered_spans",kind)
            parent = data["director_segment_ref"]
            ref(parent)
            require(parent,"director_revision storyboard_id unit phase kind",kind)
            window = data["director_interval"]
            if (not isinstance(window,list) or len(window) != 2 or any(type(i) is not int for i in window)
                    or not 0 <= window[0] < window[1] or type(data["execution_order"]) is not int
                    or data["execution_order"] < 1 or data["planned_generation_duration_ms"] != window[1]-window[0]
                    or data["planning_contract"] != "director_segments_v1" or parent["phase"] != "P11"
                    or parent["kind"] != "director_segment" or "segment_plan" in data or "spans" in data
                    or type(data.get("execution_draft",False)) is not bool
                    or not isinstance(data["ordered_spans"],list) or not data["ordered_spans"]
                    or not all(isinstance(x,dict) for x in data["ordered_spans"])):
                fail("BOARD_PLAN_MISMATCH",record_id)
            if data.get("execution_draft"):
                if set(data) & {"id","kind","uses","locator","prompt","markdown"}:
                    fail("DUPLICATED_RECORD_PAYLOAD",kind)
                return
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
    if kind == "trajectory_prompt":
        scene, shots = data["scene_id"], data["shot_refs"]
        if (not isinstance(scene, str) or not re.fullmatch(SCENE, scene)
                or data["representation"] not in TRAJECTORY_IMAGES
                or type(data["video_reference"]) is not bool
                or not isinstance(shots, list)
                or any(not isinstance(x, str) or not re.fullmatch(scene + r"-SH[0-9]{4}", x) for x in shots)
                or len(shots) != len(set(shots)) or (data["video_reference"] and not shots)):
            fail("INVALID_TRAJECTORY_SCOPE", record_id)
    if kind == "panel":
        if "selection_kind" in data and data["selection_kind"] not in PANEL_SELECTION_KINDS:
            fail("INVALID_PANEL_KIND", data["selection_kind"])
        if "source_refs" in data:
            _panel_ref_list(data["source_refs"], record_id or "panel")
    if kind == "panel_coverage":
        if data["selection_kind"] not in PANEL_SELECTION_KINDS:
            fail("INVALID_PANEL_KIND", data["selection_kind"])
        default = data["selection_kind"] == "director_previs"
        if default and (data["basis"] != "default" or "decision_ref" in data):
            fail("INVALID_PANEL_COVERAGE", "director_previs")
        for field in (() if default else ("basis", "decision_ref")):
            if not isinstance(data[field], str) or not data[field].strip():
                fail("INVALID_PANEL_COVERAGE", field)
        _panel_ref_list(data["scope_refs"], record_id or "panel_coverage")
    if kind in ("asset","variant","image_target"):
        if data["category"] not in CATEGORIES or not isinstance(data["asset_id"],str) or not data["asset_id"].strip():
            fail("INVALID_ASSET_IDENTITY",data)
        if "unit_ids" in data:
            scope = data["unit_ids"]
            if (not isinstance(scope, list) or not scope or len(scope) != len(set(scope))
                    or any(not isinstance(u, str) or not re.fullmatch(UNIT, u) for u in scope)):
                fail("INVALID_ASSET_UNIT_SCOPE", scope)
        if "usage_units" in data:
            declared = data["usage_units"]
            if not isinstance(declared, list) or not all(isinstance(u, str) and re.fullmatch(UNIT, u) for u in declared):
                fail("INVALID_USAGE_DECLARATION", record_id)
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
            not (re.fullmatch(r"N2D-P11-(ACT|CAM|BLOCK|EDIT|DIR|FIGHT|VFX)-T0[23]", data["task_id"])
                 or data["task_id"] in RETIRED_ACTION_TASKS) or
            (data["task_id"] in RETIRED_ACTION_TASKS and data["definition_version"] != "1") or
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
        numbers, targets, codes = set(), set(), set()
        for item in data["image_figures"]:
            fields = "figure_number image_target_ref state"
            if isinstance(item, dict) and "lookup_code" in item:
                fields += " lookup_code"
                code = item["lookup_code"]
                if (not isinstance(code, str) or not re.fullmatch(r"(chr|scn|prp|pos|stb)/(?!000$)(?:[0-9]{3}|[1-9][0-9]{3,})", code)
                        or code in codes):
                    fail("INVALID_LOOKUP_CODE", item)
                codes.add(code)
            exact(item, fields, "image_figures")
            n, r = item["figure_number"], item["image_target_ref"]
            ref(r)
            key = (r["scope"].get("workline"), r["artifact_id"], r["record_id"], str(r.get("page")))
            if type(n) is not int or n < 1 or n in numbers or key in targets or item["state"] not in ("active", "retired"):
                fail("INVALID_IMAGE_FIGURE", item)
            numbers.add(n)
            targets.add(key)
        seen_scenes = set()
        for item in data["white_block_checks"]:
            white_check(item, scene=True)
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
        if "segment_plan" in data and "source_intents" in data:
            fail("BOARD_PLAN_MISMATCH", data["scene_id"])
        if any(k in data for k in ("planning_contract", "director_segments", "director_revision", "director_refs")):
            if (data.get("planning_contract") != "director_segments_v1" or "segment_plan" in data
                    or "source_intents" not in data):
                fail("BOARD_PLAN_MISMATCH", data["scene_id"])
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
            if isinstance(link,dict) and "cells" in link:
                exact(link,"span_id local_shot_number cells","panel_map")
                if (not isinstance(link["cells"],list) or not link["cells"]
                        or type(link["local_shot_number"]) is not int):
                    fail("P12_PANEL_FEED_INVALID",link)
                for cell in link["cells"]:
                    require(cell,"panel_id page cell shot_ref phase_refs key_ms projection state duty line_sha256","cell")
                    if any(not isinstance(cell[k],str) or cell[k].strip() in ("","无","待补","照板生成")
                           for k in ("panel_id","shot_ref","projection","state","duty","line_sha256")):
                        fail("P12_PANEL_FEED_INVALID",cell)
                    if (("panel_ref" in cell)==("board_ref" in cell)
                            or any(type(cell[k]) is not int for k in ("key_ms","page","cell"))
                            or not isinstance(cell["phase_refs"],list)
                            or not all(isinstance(x,str) for x in cell["phase_refs"])
                            or not isinstance(cell.get("merge_reason",""),str)):
                        fail("P12_PANEL_FEED_INVALID",cell)
                    ref(cell.get("panel_ref",cell.get("board_ref")))
                continue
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
        located, _ = locator_text(source, item["locator"])
        if not isinstance(item["uses"], list):
            fail("INVALID_REFERENCE", item["id"])
        for r in item["uses"]:
            ref(r)
        validate_data(item["kind"], item["data"], item["id"])
        if item["kind"] == "generation_segment" and item["data"].get("execution_draft"):
            start, end = item["data"]["director_interval"]
            if item["locator"]["block"] or located.partition("\n")[2].strip() != f"仅执行映射草稿 [{start},{end})":
                fail("BOARD_PLAN_MISMATCH", item["id"] + " 执行映射草稿时窗")
    if artifact["kind"] == "storyboard":
        drawings = [i for i in obj["records"] if i["kind"] == "trajectory_prompt"]
        if drawings:
            boards = [i for i in obj["records"] if i["kind"] == "storyboard"]
            boundary = locator_text(source, boards[0]["locator"])[1] if boards else len(source.splitlines()) + 1
            shots = {s["shot_id"] for board in boards for s in board["data"]["ordered_shots"]}
            _, headings, fences = markdown_index(source, artifact["path"])
            for drawing in drawings:
                data, loc = drawing["data"], drawing["locator"]
                block, line = locator_text(source, loc)
                start, level, _ = next(h for h in headings if h[2] == loc["heading"])
                end = next((n for n, depth, _ in headings if n > start and depth <= level), boundary - 1)
                if (sum(start < n < end for n, _, _ in fences) != 1
                        or not artifact["path"].endswith("/" + data["scene_id"] + ".md")
                        or loc["block"] != 1 or line >= boundary
                        or not re.fullmatch(r"图[1-9][0-9]*｜[^｜]+｜.+", loc["heading"])
                        or re.search(r"\[REF:|〔|〕|\{\{|N2D-RECORD", block)
                        or not set(data["shot_refs"]).issubset(shots)):
                    fail("INVALID_TRAJECTORY_PROMPT", drawing["id"])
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
                        boards[(a["workline"], item["data"].get("scene_id"))] = item["data"]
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
            videos = [(a["path"], item["id"], item["data"]) for a in owned
                      if a["kind"] == "generation_segments"
                      for item in loaded[(wl, a["artifact_id"])]["records"] if item["kind"] == "generation_segment"]
            if "P11" in active:
                for a in owned:
                    if a["kind"] == "storyboard":
                        items = loaded[wl, a["artifact_id"]]["records"]
                        if not any(item["kind"] == "storyboard" for item in items):
                            fail("INCOMPLETE_PHASE_DELIVERY", a["path"])
            for phase in sorted(active):
                if isinstance(state, AuditView) and phase not in state.due:
                    continue
                require_phase_delivery(phase, wl, owned, inventory, state=state, boards=boards, videos=videos)


def _previs_due(wl, unit, inventory, state, boards, videos):
    """Missing evidence cannot remove a file obligation."""
    from production_decisions import board_duties
    if not state or not boards or not inventory:
        return True
    mapping = inventory.get("scene_unit_map") or {}
    scenes = [sc for sc in inventory["scene_ids"] if mapping.get(sc, unit) == unit]
    segments = [s for sc in scenes for s in boards.get((wl, sc), {}).get("segment_plan", [])]
    active = [(sid,p) for path,sid,p in videos if path.endswith("/"+unit+"-video.md")]
    if any(p.get("director_segment_ref") for _,p in active):
        return True
    if any(str(p.get("plan_revision")).startswith("exec-") for _,p in active):
        segments = [dict(p, id=sid, revision=p["plan_revision"], spans=p["ordered_spans"]) for sid,p in active]
    if not segments:
        return True
    return any(board_duties(state, state, wl, unit, seg, scenes)["final_previs"] for seg in segments)


def require_phase_delivery(phase, wl, owned, inventory, *, state=None, boards=None, videos=()):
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
            if check.get("pending_entry"):
                fail("SCENE_ENTRY_PENDING", check["scene_id"])
        if any(c["required"] and c.get("scene_scheme") != "fused" for c in inventory["white_block_checks"]):
            require_file("white-blocks.md", "WHITE_BLOCK_REQUIRED")
    elif phase == "P11":
        if not any(a["kind"] == "storyboard" for a in owned):
            fail("INCOMPLETE_PHASE_DELIVERY", prefix + "storyboard")
        for scene in inventory["scene_ids"] if inventory else ():
            require_file((mapping[scene] + "/" if mapping is not None else "") + scene + ".md")
    elif phase == "P12":
        units.update(path.split("/")[-1].rsplit("-", 1)[0] for path in paths)
        if not units:
            fail("INCOMPLETE_PHASE_DELIVERY", prefix + "UNIT")
        for unit in sorted(units):
            require_file(f"{unit}-video.md")
            require_file(f"{unit}-wiring.md")
            if prefix + unit + "-previs.md" not in paths and _previs_due(wl, unit, inventory, state, boards, videos):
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


def match_entries(rows, boards, plan, unit):
    """Resolve the existing inventory only. Never manufacture a figure or choose between ties."""
    from production_storyboard import entry_points
    scope = boards[0]["scope"]
    local = [r for r in rows if r["scope"] == scope]
    inventory = next((r["payload"] for r in local if r["kind"] == "inventory"), {})
    targets = {(r["source_locator"]["artifact_id"],r["id"]): r for r in local if r["kind"] == "image_target"}
    schemes = {c["scene_id"]:c.get("scene_scheme") for c in inventory.get("white_block_checks", [])}
    entries = []
    for point in entry_points(boards, plan["segments"], unit, source_only=plan.get("source_only", False)):
        state = point["state"]
        scheme = schemes.get(point["scene_id"]) or point["scheme"]
        if point["scheme"] and scheme != point["scheme"]:
            _entry_error(point["shot_ref"], point["start_ms"], "scene_scheme", point["scheme"], scheme,
                         "源镜与空间方案冲突")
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
            target = versioned_layout(target, state, local)
            layout = target["scene_layout" if fused else "white_block"]
            if state.get("geometry_revision") != layout.get("geometry_revision"):
                if point["binding"] == link:
                    _geometry_error(state, layout, point["shot_ref"], point["start_ms"])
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
        if binding is not None:
            candidates = [item for item in candidates if item["ref"] == binding]
            if not candidates:
                fail("WHITE_BLOCK_ENTRY_STATE_MISMATCH", (unit, point["shot_ref"], point["start_ms"],
                      state["scene_ref"], state.get("geometry_revision"), binding))
        if len(candidates) > 1:
            fail("WHITE_STATE_ENTRY_UNVERIFIED", (unit, point.get("segment_id", point["shot_ref"]), "entry_ref"))
        point["action"] = "reuse" if candidates else "supplement" if geometry else "rebuild_geometry"
        if candidates:
            point.update(candidates[0])
        entries.append(point)
    return entries


def _entry_error(shot, at, field, actual, expected, reason):
    evidence = dict(shot_ref=shot, at_ms=at)
    clock = "缺时点" if at is None else f"{at}ms"
    raise Error("WHITE_STATE_ENTRY_UNVERIFIED", f"{shot}@{clock} {field} · {reason}: {actual!r}",
                diagnostic=dict(gate_id="BOARD-PLAN", field=field, evidence=evidence, actual=actual,
                                limit=expected, reason=reason, responsible_owner="storyboard-development",
                                requirement_source="storyboard-development/references/world-state-contract.md#N2D-P11-WORLD-STATE-CONTRACT",
                                required_method="回源镜核离开态、换入依据和双地标，重放同一时点并复验邻镜"))


def _placement_entities(entry):
    people, props = {}, {}
    for items, field, out in (("occupants", "identity_ref", people), ("prop_positions", "prop_ref", props)):
        for item in entry[items]:
            link = item[field]
            ref(link)
            name = link["record_id"]
            if name in people or name in props:
                fail("DUPLICATE_WHITE_ENTITY", link)
            out[name] = item
    return people, props


def _replace_placement(old, reset, previous):
    shot, at = reset["shot_ref"], reset["at_ms"]
    new = reset.get("entry_state")
    if (reset.get("from_shot") != previous or not isinstance(reset.get("reason"), str)
            or not reset["reason"].strip() or not isinstance(new, dict)):
        _entry_error(shot, at, "from_shot", reset.get("from_shot"), previous, "缺离开态依据、重建理由或快照")
    require(new, "scene_ref geometry_anchors geometry_revision occupants prop_positions", "blocking_resets")
    ref(new["scene_ref"])
    if not isinstance(new["geometry_revision"], str) or not new["geometry_revision"].strip():
        _entry_error(shot, at, "geometry_revision", new.get("geometry_revision"), "目标空间版本", "缺几何依据")
    try:
        validate_placement(old)
        validate_placement(new)
    except Error as exc:
        _entry_error(shot, at, "entry_state", str(exc), new["scene_ref"], "换入前后地标、持有者或位置无效")
    before, old_props = _placement_entities(old)
    after, new_props = _placement_entities(new)
    was, now = before | old_props, after | new_props
    for field, expected in (("departed", was.keys() - now.keys()), ("joined", now.keys() - was.keys()),
                            ("carried_props", old_props.keys() & new_props.keys())):
        value = reset.get(field)
        if not isinstance(value, list) or not all(isinstance(k, str) for k in value) or sorted(value) != sorted(expected):
            _entry_error(shot, at, field, value, sorted(expected), "换入实例与前态不符")
    for name in was.keys() & now.keys():
        field = "identity_ref" if name in before else "prop_ref"
        if was[name][field] != now[name].get(field):
            _entry_error(shot, at, name, now[name].get(field), was[name][field], "承接身份或版本冲突")
    return new


def _spatial(entry):
    return {k:entry[k] for k in ("scene_ref", "geometry_anchors", "geometry_revision", "region_counts",
                                "total_count", "occupants", "prop_positions") if k in entry}


def white_state_at(board, span, *, include_instances=False):
    """Project the source clock. No target image participates in deriving the state."""
    from production_storyboard import apply_events, entry_signature
    entry = board["entry_state"]
    require(entry, "scene_ref geometry_anchors occupants prop_positions", "entry_state")
    shots = board["ordered_shots"]
    indices = {s["shot_id"]:i for i,s in enumerate(shots)}
    key = span["shot_ref"]
    idx = indices[key]
    at = span["source_interval"]["start_ms"]
    duration = shots[idx].get("duration_budget_ms")
    if type(at) is not int or at < 0 or (duration is not None and at > duration):
        _entry_error(key, at, "start_ms", at, duration, "入口超窗")
    auxiliary = entry.get("instances", {})
    if not isinstance(auxiliary, dict):
        fail("WHITE_STATE_ENTRY_UNVERIFIED", "instances")
    # Each shot owns its exit. At a shared boundary the next shot starts a new clock.
    timeline = {}
    resets = board.get("blocking_resets", [])
    if not isinstance(resets, list):
        fail("WHITE_STATE_ENTRY_UNVERIFIED", "blocking_resets")
    reset_shots = set()
    for reset in resets:
        name = reset.get("shot_ref") if isinstance(reset, dict) else None
        if name not in indices:
            _entry_error(key, at, "shot_ref", name, "本场源镜", "换入无归属")
        i = indices[name]
        if i > idx:
            continue
        t = reset.get("at_ms")
        if type(t) is not int or not 0 <= t < shots[i]["duration_budget_ms"]:
            _entry_error(name, t, "at_ms", t, "镜内整数毫秒", "换入缺时点或越窗")
        if i == idx and t > at:
            continue
        if (i, t) in timeline:
            _entry_error(name, t, "blocking_resets", name, "唯一换入", "同点重复换入")
        reset_shots.add(i)
        timeline[i,t] = [reset, []]

    modern = bool(resets or "blocking_entry" in shots[idx] or "source_intents" in board
                  or board.get("planning_contract") == "director_segments_v1")
    previous = (-1, -1)
    order = -1
    for event in board["state_events"]:
        if (type(event.get("story_order")) is not int or event["story_order"] < max(0, order)
                or not isinstance(event.get("changes"), dict) or not event["changes"]
                or not isinstance(event.get("instance_ref"), str)):
            fail("WHITE_STATE_EVENT_UNVERIFIED", event)
        order = event["story_order"]
        view = event.get("shot_or_phase_ref", {})
        ident = view.get("id")
        if view.get("kind") == "phase":
            owners = [i for i,s in enumerate(shots) if ident in s["phase_ids"]]
            i = owners[0] if len(owners) == 1 else None
        else:
            i = indices.get(ident) if view.get("kind") == "shot" else None
        if i is None:
            fail("WHITE_STATE_EVENT_UNLOCATED", event)
        shot = shots[i]
        end = shot.get("duration_budget_ms")
        t = event.get("at_ms")
        if "at_ms" not in event:
            if i in reset_shots:
                _entry_error(shot["shot_id"], None, "at_ms", event.get("id"), "镜内时点", "无法判断事件在换入前后")
            if i == idx and at > 0 and at != end:
                phases = shot["phase_ids"]
                refs = span.get("phase_refs", [])
                if view["kind"] != "phase" or not refs or refs[0] not in phases:
                    fail("WHITE_STATE_ENTRY_UNVERIFIED", event)
                if phases.index(ident) == phases.index(refs[0]):
                    fail("WHITE_STATE_ENTRY_UNVERIFIED", event)
                if phases.index(ident) > phases.index(refs[0]):
                    continue
                t = at - 1
            else:
                t = end if end is not None else 1
        elif type(t) is not int or type(end) is not int or not 0 <= t <= end:
            fail("WHITE_STATE_ENTRY_UNVERIFIED", event)
        if (i,t) < previous:
            _entry_error(shot["shot_id"], t, "state_events", event.get("id"), previous, "事件倒序")
        previous = (i,t)
        if i > idx or (i == idx and (t > at or (t == at and at != end and modern))):
            continue
        timeline.setdefault((i,t), [None, []])[1].append(event)

    for (i,t), (reset, changes) in sorted(timeline.items()):
        name = shots[i]["shot_id"]
        if reset:
            if not i and not t:
                _entry_error(name, t, "entry_state", name, "场入口", "首镜零点重复写入")
            entry = _replace_placement(entry, reset, name if t else shots[i-1]["shot_id"])
        if not changes:
            continue
        written = set()
        for event in changes:
            for field in event["changes"]:
                pair = event["instance_ref"], field
                if pair in written or field in ("identity_ref", "prop_ref"):
                    _entry_error(name, t, field, pair, "同点单写且身份固定", "状态写入冲突")
                written.add(pair)
        people, props = _placement_entities(entry)
        if auxiliary.keys() & (people.keys() | props.keys()):
            fail("DUPLICATE_WHITE_ENTITY", name)
        result = apply_events(auxiliary | people | props, changes)
        if result["diagnostics"]:
            fail("WHITE_STATE_EVENT_UNVERIFIED", result["diagnostics"])
        auxiliary = {k: result["states"][k] for k in auxiliary}
        entry = dict(entry, occupants=[result["states"][k] for k in people],
                     prop_positions=[result["states"][k] for k in props])
        if modern:
            validate_placement(entry)
    people, props = _placement_entities(entry)
    if auxiliary.keys() & (people.keys() | props.keys()):
        fail("DUPLICATE_WHITE_ENTITY", key)
    claimed = shots[idx].get("blocking_entry")
    if at == 0 and claimed is not None:
        require(claimed, "scene_ref geometry_anchors occupants prop_positions", "blocking_entry")
        actual = _spatial(entry)
        if "geometry_revision" not in claimed:
            actual.pop("geometry_revision", None)
        validate_placement(claimed)
        if (entry_signature(actual) != entry_signature(claimed)
                or any(mark.get("marker_color") and mark["marker_color"] != actor.get("marker_color")
                       for mark in claimed["occupants"] for actor in actual["occupants"]
                       if mark["identity_ref"] == actor["identity_ref"])):
            _entry_error(key, at, "blocking_entry", actual, claimed, "原镜标注与回放不符，禁止反推")
    if include_instances:
        return dict(instances=auxiliary | people | props,
                    **{k:entry[k] for k in ("scene_ref", "geometry_anchors", "geometry_revision") if k in entry})
    return _spatial(entry)


def versioned_layout(target, state, rows):
    """For separate white blocks the physical master can own the geometry revision."""
    layout = target.get("white_block")
    if not layout or "geometry_revision" not in state:
        return target
    link = layout["scene_ref"]
    for row in rows:
        if (row["kind"] == "image_target" and row["scope"] == link["scope"]
                and row["source_locator"]["artifact_id"] == link["artifact_id"]
                and row["id"] == link["record_id"] and row["version"]["revision"] == link["revision"]):
            master = row["payload"]
            version = master.get("geometry_revision")
            if (master["template_id"] != "SCENE-MASTER" or not version
                    or layout.get("geometry_revision", version) != version
                    or master.get("geometry_anchors") != layout["geometry_anchors"]):
                fail("WHITE_BLOCK_GEOMETRY_MISMATCH", link)
            return dict(target, white_block=dict(layout, geometry_revision=version))
    fail("WHITE_BLOCK_GEOMETRY_MISMATCH", link)


def _geometry_error(state, layout, shot, at):
    actual, expected = state.get("geometry_revision"), layout.get("geometry_revision")
    evidence = dict(shot_ref=shot, at_ms=at, scene_ref=state["scene_ref"])
    raise Error("WHITE_BLOCK_GEOMETRY_MISMATCH",
                f"{shot}@{at}ms geometry_revision · 源镜 {actual}，图源 {expected}",
                diagnostic=dict(gate_id="BOARD-PLAN", field="geometry_revision", evidence=evidence,
                                actual=actual, limit=expected, reason="空间几何版本不一致",
                                requirement_source="storyboard-development/references/world-state-contract.md#N2D-P11-WORLD-STATE-CONTRACT",
                                responsible_owner="storyboard-development",
                                required_method="核对同版母版和源镜换入，按责任源修正后复验原入口与邻镜"))


def require_matching_white(state, target, *, shot=None, at=0):
    from production_storyboard import entry_signature
    fused = target["template_id"] == "SCENE-FUSED"
    w = target["scene_layout" if fused else "white_block"]
    if state["scene_ref"] != w["scene_ref"] or state["geometry_anchors"] != w["geometry_anchors"]:
        fail("WHITE_BLOCK_GEOMETRY_MISMATCH",w["state_key"])
    if state.get("geometry_revision") != w.get("geometry_revision"):
        _geometry_error(state, w, shot or w["state_key"], at)
    expected_template = "WHITE-BLOCK" if state["occupants"] or state["prop_positions"] else "WHITE-EMPTY"
    if not fused and target["template_id"] != expected_template:
        fail("WHITE_BLOCK_ENTRY_TYPE_MISMATCH",expected_template)
    if entry_signature(state) != entry_signature(w):
        fail("WHITE_BLOCK_ENTRY_STATE_MISMATCH",w["state_key"])
    for actor in state["occupants"]:
        marker = next(o for o in w["occupants"] if o["identity_ref"] == actor["identity_ref"])
        if any(k in actor and actor[k] != marker.get(k, "身体") for k in ("marker_color","marker_carrier")):
            fail("WHITE_BLOCK_ENTRY_STATE_MISMATCH", w["state_key"])


def validate_links(rows, wl, grants=None, diagnostics=None, *, decisions=(), aspect_ratio=None):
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

    schemes = {}
    selected = set()
    for check in inventory.get("white_block_checks", []):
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
        selected.add(identity(check["scene_ref"]))

    marker_by_actor = {}
    for owner in rows:
        if owner["scope"]["workline"] != wl:
            continue
        p = owner["payload"]
        if owner["kind"] == "inventory":
            for item in p["image_figures"]:
                if item["state"] == "active":
                    link = item["image_target_ref"]
                    if "page" in link:
                        check_lookup_type(item, "stb")
                        target = resolve(link,owner,{"reference_plan"})
                        pages = target["payload"].get("pages",[])
                        n = link["page"]
                        if (target["scope"] != owner["scope"] or link["revision"] != target["version"]["revision"]
                                or type(n) is not int or not isinstance(pages,list) or not 1 <= n <= len(pages)
                                or not isinstance(pages[n-1],dict) or link.get("plan_revision") != pages[n-1].get("revision")
                                or link.get("panels") != pages[n-1].get("panels")):
                            fail("P12_PANEL_FEED_INVALID",item)
                        continue
                    target = resolve(link, owner, {"image_target", "panel", "trajectory_prompt"})
                    check_lookup_type(item, lookup_family(target))
                    if target["kind"] == "trajectory_prompt":
                        loc = target["source_locator"]["locator"]
                        if (target["scope"] != owner["scope"] or target["version"]["revision"] != item["image_target_ref"]["revision"]
                                or item["image_target_ref"].get("sha256", target["version"]["sha256"]) != target["version"]["sha256"]
                                or not loc["heading"].startswith(f"图{item['figure_number']}｜")):
                            fail("IMAGE_FIGURE_MISMATCH", item)
                    if target["kind"] == "panel":
                        panel = target["payload"]
                        if (target["scope"] != owner["scope"] or panel.get("selection_kind") != "production"
                                or (not panel.get("segment_id") and not (
                                    str(item.get("plan_revision")).startswith("exec-")
                                    and isinstance(item.get("panels"), list) and item["panels"]
                                    and item["panels"][0] == target["id"]))
                                or (panel.get("segment_id") and panel.get("cell") != 1)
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
                if "page" in item["ref"]:
                    if (item["representation"]!="CLEAN_GRID" or figure["image_target_ref"]!=item["ref"]
                            or resolve(item["ref"],owner,{"reference_plan"})["id"] != owner["id"]):
                        fail("P12_PANEL_FEED_INVALID",item)
                    continue
                target = resolve(item["ref"], owner, {"image_target", "panel", "trajectory_prompt"})
                if target["kind"] == "trajectory_prompt":
                    data = target["payload"]
                    if (not data["video_reference"] or item["representation"] != data["representation"]
                            or item["ref"]["revision"] != target["version"]["revision"]):
                        fail("INVALID_TRAJECTORY_REFERENCE", item)
                if figure["image_target_ref"]["revision"] != item["ref"]["revision"] and target["version"]["revision"] == item["ref"]["revision"]:
                    fail("IMAGE_FIGURE_MISMATCH", item)
        elif owner["kind"] == "trajectory_prompt":
            key = (wl, owner["source_locator"]["artifact_id"], owner["id"])
            if key not in active:
                if not any(identity(i["image_target_ref"]) == key for i in inventory.get("image_figures", [])):
                    fail("IMAGE_FIGURE_MISSING", owner["id"])
                continue  # Retired drawings are historical, never new sources.
            bases = []
            for link in p["uses"]:
                base = resolve(link, owner, {"image_target", "trajectory_prompt"})
                if (base["scope"] != owner["scope"] or active.get(identity(link)) != link["revision"]
                        or base["version"]["revision"] != link["revision"]):
                    fail("INVALID_TRAJECTORY_SOURCE", link)
                bases.append(base)
            if p["representation"] == "INITIAL_PANORAMA":
                valid = (all(b["kind"] == "image_target" for b in bases)
                         and any(b["payload"]["template_id"] in ("SCENE-MASTER", "SCENE-5", "SCENE-FUSED") for b in bases))
            else:
                valid = len(bases) == 1 and (
                    (bases[0]["kind"] == "trajectory_prompt"
                     and bases[0]["payload"]["representation"] == "INITIAL_PANORAMA"
                     and bases[0]["payload"]["scene_id"] == p["scene_id"])
                    or (bases[0]["kind"] == "image_target" and bases[0]["payload"]["template_id"] == "SCENE-FUSED"))
            if not valid:
                fail("INVALID_TRAJECTORY_SOURCE", owner["id"])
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
                if key not in selected:
                    fail("NEEDS_DECISION", owner["id"])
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
                    if fused and (actor["payload"]["category"] not in CATEGORIES[:5]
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
        elif owner["kind"] == "generation_segment":
            if p.get("execution_draft"):
                continue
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
                    require_matching_white(state, versioned_layout(target["payload"], state, rows),
                                           shot=span["shot_ref"], at=span["source_interval"]["start_ms"])
                    if not any(item.get("ref") == link for item in plan["payload"]["reference_plan"]):
                        fail("WHITE_BLOCK_WIRING_MISSING",c)


def lookup_family(row):
    """Only registered production images qualify. Empty geometry and effects keep their IDs."""
    if row["kind"] == "panel" and row["payload"].get("selection_kind") == "production":
        return "stb"
    if row["kind"] != "image_target":
        return None
    p = row["payload"]
    if p["template_id"] == "WHITE-EMPTY":
        return None
    if p["template_id"] == "WHITE-BLOCK":
        return "pos"
    if p["category"] in CATEGORIES[:5]:
        return "chr"
    return {"scenes": "scn", "props": "prp"}.get(p["category"])


def check_lookup_type(item, family):
    if "lookup_code" in item and item["lookup_code"].split("/")[0] != family:
        fail("LOOKUP_CATEGORY_MISMATCH", item)


def propose_lookup_codes(history, families):
    """Pure allocation proposal. History includes retired figures. Never modify the inventory."""
    codes = {n: f["lookup_code"] for n, f in history.items() if "lookup_code" in f}
    high = {}
    for code in codes.values():
        family, number = code.split("/")
        high[family] = max(high.get(family, 0), int(number))
    for n, family in sorted(families.items()):
        if not family or n in codes:
            continue
        if family not in ("chr", "scn", "prp", "pos", "stb"):
            fail("INVALID_LOOKUP_CODE", family)
        high[family] = high.get(family, 0) + 1
        codes[n] = f"{family}/{high[family]:03d}"
    return codes


def verify_figure_history(old_root, old_artifacts, new_root, new_artifacts):
    """A figure cannot be reused, removed, or renumbered after publication."""
    old = {a["workline"]: a for a in old_artifacts if a["kind"] == "asset_inventory"}
    new = {a["workline"]: a for a in new_artifacts if a["kind"] == "asset_inventory"}
    for wl in old.keys() | new.keys():
        if wl not in new:
            fail("FIGURE_HISTORY_LOST", wl)
        def entries(root, a):
            _, obj = read_pair(root, a)
            return {f["figure_number"]: f for item in obj["records"] for f in item["data"]["image_figures"]}
        before = entries(old_root, old[wl]) if wl in old else {}
        after = entries(new_root, new[wl])
        requested = {n: f["lookup_code"].split("/")[0] for n, f in after.items() if "lookup_code" in f}
        for n, code in propose_lookup_codes(before, requested).items():
            if (after.get(n, {}).get("lookup_code") != code or
                    (after[n]["state"] == "retired" and "lookup_code" not in before.get(n, {}))):
                fail("LOOKUP_HISTORY_LOST", n)
        for n, f in before.items():
            def identity(x):
                r = x["image_target_ref"]
                return (r["scope"], r["artifact_id"], r["record_id"], r.get("page"))
            if n not in after or identity(after[n]) != identity(f) or (f["state"] == "retired" and after[n]["state"] != "retired"):
                fail("FIGURE_HISTORY_LOST", n)
        if before and any(n <= max(before) for n in after.keys() - before.keys()):
            fail("FIGURE_NUMBER_REUSED", wl)


def check_planning_record(data, kind, payload, where):
    """Reject the wrong generation at consumption, without blocking independent upstream work."""
    from production_decisions import director_contract
    director = director_contract(data)
    if ((kind == "storyboard" and (("planning_contract" in payload and not director)
                                  or ("segment_plan" in payload and director)))
            or (kind == "generation_segment" and ("director_segment_ref" in payload) != director)):
        fail("BOARD_PLAN_MISMATCH", where)


def _migration_config(data, old, new, candidate):
    """A contract switch is a scoped recompile, never an interpretation of old waivers."""
    from production_decisions import director_contract
    spec = candidate.get("production_spec", {})
    original = data["production_spec"]
    if (director_contract(data) or not director_contract(candidate)
            or dict(candidate, production_spec=original) != data
            or {k:v for k,v in spec.items() if k not in ("planning_contract", "video_model")}
            != {k:v for k,v in original.items() if k != "video_model"}):
        fail("BOARD_PLAN_MISMATCH", "仅允许在原项目切换规划与模型引用")
    before = {p["phase"]: p for p in old["phases"]}
    after = {p["phase"]: p for p in new["phases"]}
    history = old.get("decisions", [])
    if (before.get("P11", {}).get("lifecycle") != "accepted"
            or new.get("decisions", [])[:len(history)] != history
            or old.get("workline") != new.get("workline")):
        fail("ACCEPTED_STATE_CHANGED", "需保留原授权及已验收 P11 依据")
    for phase, item in before.items():
        if phase >= "P11" and item["lifecycle"] == "accepted" and item == after[phase]:
            fail("ACCEPTED_STATE_CHANGED", "需授权重开 " + phase)
    # authorize_accepted_changes verifies the fresh scoped from/to decisions.
    if after["P11"]["lifecycle"] != "accepted":
        fail("BOARD_PLAN_UNKNOWN", "须复核并验收新版导演段")
    return candidate


def _migration_windows(root, artifacts):
    windows = {}
    for artifact in artifacts:
        if artifact["kind"] != "storyboard":
            continue
        _, obj = read_pair(root, artifact)
        for item in obj["records"]:
            if item["kind"] == "storyboard":
                scene = item["data"]
                key = (artifact["workline"], scene["scene_id"])
                if key in windows:
                    fail("BOARD_PLAN_MISMATCH", key)
                windows[key] = [(shot["shot_id"], shot["duration_budget_ms"], shot["phase_ids"])
                                for shot in scene["ordered_shots"]]
    return windows


def _destination(root, name):
    target = inside(root, name)
    if target != root / name or Path(name).is_absolute() or ".." in Path(name).parts:
        fail("PATH_ALIAS", name)
    return target


def _finish_transaction(folder):
    # The marker disappears atomically, never halfway through deleting backups.
    with tempfile.TemporaryDirectory(dir=folder.parent) as tmp:
        folder.rename(Path(tmp) / "finished")


def rollback_publication(path):
    """Undo only replacements performed by this transaction. Caller holds the project lock."""
    from production_state import ROLLBACK
    root = path.parent.resolve()
    folder = _destination(root, ROLLBACK)
    if path != root / "production-project.json" or not folder.is_dir():
        fail("NO_PENDING_PUBLICATION", path)
    manifest = read_json(_destination(folder, "manifest.json"))
    restore = []
    if not manifest or list(manifest)[-1] != "production-state.json":
        fail("INVALID_PUBLICATION", path)
    for name, pair in manifest.items():
        if name not in (path.name, "production-state.json") and name.split("/")[0] not in (*ROOTS.values(), "records", "交付"):
            fail("INVALID_PUBLICATION_PATH", name)
        target = _destination(root, name)
        if (not isinstance(pair, list) or len(pair) != 2 or
                any(not isinstance(v, str) or not re.fullmatch("[0-9a-f]{64}", v)
                    for v in pair if v is not None) or pair[1] is None):
            fail("INVALID_PUBLICATION", name)
        before, after = pair
        if _destination(folder, "next/" + name).exists():
            continue  # never switched, possibly changed by another writer
        current = digest(target.read_bytes()) if target.exists() else None
        if current == before:
            continue  # restart an interrupted rollback
        if current != after:
            fail("PUBLICATION_CONFLICT", name)
        backup = _destination(folder, "old/" + name)
        if before is not None and digest(backup.read_bytes()) != before:
            fail("PUBLICATION_BACKUP_CHANGED", name)
        restore.append((target, backup, before))
    for target, backup, before in restore:
        if before is None:
            target.unlink()
        else:
            os.replace(backup, target)
        if (digest(target.read_bytes()) if target.exists() else None) != before:
            fail("PUBLICATION_CONFLICT", target)
    for name in reversed(list(manifest)):
        parent = _destination(root, name).parent
        while parent != root and (folder / "created" / parent.relative_to(root) / ".created").is_file():
            if parent.exists():
                if any(parent.iterdir()):
                    break
                parent.rmdir()
            parent = parent.parent
    _finish_transaction(folder)


def _commit_pairs(path, stage, names, guard, *, confirm=None):
    from production_state import ROLLBACK, atomic
    root = path.parent
    pending = root / ROLLBACK
    # Prepare outside the live tree. Drop the full candidate before switching
    # any files so a killed writer leaves only the recoverable transaction.
    folder = Path(tempfile.mkdtemp(dir=stage.parent))
    manifest = {}
    for name in names:
        target = _destination(root, name)
        parent = target.parent
        while not parent.exists():
            created = folder / "created" / parent.relative_to(root)
            created.mkdir(parents=True, exist_ok=True)
            (created / ".created").touch()
            parent = parent.parent
        incoming = folder / "next" / name
        incoming.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(_destination(stage, name), incoming)
        before = None
        if target.exists():
            backup = folder / "old" / name
            backup.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(target, backup)
            before = digest(backup.read_bytes())
        manifest[name] = [before, digest(incoming.read_bytes())]
    atomic(folder / "manifest.json", manifest)
    shutil.rmtree(stage)
    guard()
    folder.rename(pending)
    try:
        for name, (before, after) in manifest.items():
            target = _destination(root, name)
            if (digest(target.read_bytes()) if target.exists() else None) != before:
                fail("PUBLICATION_CONFLICT", name)
            incoming = _destination(pending, "next/" + name)
            if digest(incoming.read_bytes()) != after:
                fail("PUBLICATION_CONFLICT", name)
            target.parent.mkdir(parents=True, exist_ok=True)
            if name == "production-state.json":
                guard(final=True)
            os.replace(incoming, target)
        if confirm:
            confirm()
    except BaseException:
        rollback_publication(path)
        raise
    _finish_transaction(pending)


def publish_pairs(config_path, new, staging, apply=False, *, migrate=False):
    """Validate staged pairs and publish one project state transaction under the existing lock."""
    from production_state import staged_script, script_path
    from production_state import load_config, checked_state, protect_managed_context, lock, authorize_accepted_changes
    from production_project import records
    path = Path(config_path).absolute()
    staging = Path(staging).resolve()
    with lock(path):
        config_bytes = path.read_bytes()
        data, root = load_config(path)
        state_file = root / data["state_file"]
        state_bytes = state_file.read_bytes()
        script_file = script_path(root, data)
        snapshot = script_file.read_bytes()
        if staging == root or staging.is_relative_to(root):
            fail("STAGING_OUTSIDE_PROJECT_REQUIRED", staging)
        old = checked_state(data, read_json(root / data["state_file"]), root)
        checked_state(data, new)
        protect_managed_context(old, new)
        if old["script_input"] != new["script_input"]:
            fail("STATE_SCOPE_MISMATCH", "script")
        authorize_accepted_changes(old, new)
        if migrate:
            data = _migration_config(data, old, new, read_json(inside(staging, path.name)))
        old_by = {(a["workline"], a["artifact_id"]): a for a in old["artifacts"]}
        new_by = {(a["workline"], a["artifact_id"]): a for a in new["artifacts"]}
        # Retain files of superseded historical boards, but never count them as current.
        retired = {key for key in old_by.keys() - new_by.keys() if migrate
                   and old_by[key]["kind"] == "storyboard_panels"
                   and panel_selection_kind(old_by[key]["path"]) in ("manual_previs", "production")}
        for key in (old_by.keys() | new_by.keys()) - retired:
            if (old_by.get(key) != new_by.get(key) and any(
                    panel_selection_kind(items[key]["path"]) == "manual_previs"
                    for items in (old_by, new_by) if key in items)):
                fail("PANEL_HISTORY_ONLY", key)
        if set(old_by) - set(new_by) - retired:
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
            source, obj = read_pair(staging, a)
            for record in obj["records"]:
                check_planning_record(data, record["kind"], record["data"], a["path"])
            # Review chapters share one scene file. An append may not change or
            # delete any existing independently recorded review or its prose.
            if previous and previous["kind"] == "professional_review":
                prior_source, prior_obj = read_pair(root, previous)
                if (not source.startswith(prior_source) or
                    obj["records"][:len(prior_obj["records"])] != prior_obj["records"]):
                    fail("REVIEW_HISTORY_CHANGED", a["artifact_id"])
            if a["kind"] == "professional_review":
                offset = len(prior_obj["records"]) if previous else 0
                for row in obj["records"][offset:]:
                    if row["data"].get("task_id") in RETIRED_ACTION_TASKS:
                        fail("INVALID_REVIEW_EVIDENCE", row["data"]["task_id"])
        with tempfile.TemporaryDirectory(prefix=".production-publish-", dir=root.parent) as t:
            stage = Path(t) / root.name
            shutil.copytree(root, stage, symlinks=True)
            outputs = [a[k] for a in changed for k in ("path", "record_path")]
            registers = []
            for a in changed:
                for key in ("path", "record_path"):
                    target = inside(stage, a[key])
                    if target != stage / a[key]:
                        fail("PATH_ALIAS", a[key])
                    target.parent.mkdir(parents=True, exist_ok=True)
                    shutil.copyfile(inside(staging, a[key]), target)
            from production_state import atomic
            if migrate:
                from audit_contract import BRIEF, INDEX, SHARED, required_register, snapshot as register_text, has_task
                atomic(stage / path.name, data, replace=True)
                if _migration_windows(root, old["artifacts"]) != _migration_windows(stage, new["artifacts"]):
                    fail("BOARD_PLAN_MISMATCH", "按原场、源镜顺序、时窗与相位重建映射")
                # Only copy the established register files. Validate every receipt again below.
                names = {BRIEF, INDEX}
                index_text = register_text(inside(staging, "交付/" + INDEX))
                live_index = register_text(inside(root, "交付/" + INDEX))
                for a in new["artifacts"]:
                    if a["kind"] == "asset_inventory":
                        _, obj = read_pair(stage, a)
                        wl = a["workline"]
                        names.add(wl + "/" + SHARED)
                        for rec in obj["records"]:
                            if rec["kind"] == "inventory":
                                for uid in rec["data"]["unit_ids"]:
                                    name = f"{wl}/分集登记/{uid}.md"
                                    page = register_text(inside(staging, "交付/" + name))
                                    if not has_task(page) and (
                                            required_register(new, wl, uid, index_text)
                                            or required_register(old, wl, uid, live_index)
                                            or has_task(register_text(inside(root, "交付/" + name)))):
                                        fail("BOARD_PLAN_UNKNOWN", name)
                                    if page is not None:
                                        names.add(name)
                for name in sorted(names):
                    rel = "交付/" + name
                    registers.append(rel)
                    if "/分集登记/" in name:
                        from production_state import unit_basis
                        unit_basis(new, name.split("/")[0], Path(name).stem,
                                   inside(staging, rel).read_bytes().decode("utf-8"))
                    src, target = inside(staging, rel), inside(stage, rel)
                    if not src.is_file() or target != stage / rel:
                        fail("BOARD_PLAN_UNKNOWN", rel)
                    target.parent.mkdir(parents=True, exist_ok=True)
                    shutil.copyfile(src, target)
            atomic(stage / data["state_file"], new, replace=True)
            outputs.extend(registers)
            if migrate:
                outputs.append(path.name)
            outputs.append(data["state_file"])
            for name in outputs:
                if _destination(root, name) == script_file:
                    fail("PATH_COLLISION", name)
            with staged_script(stage, script_file, data, snapshot):
                checked_state(data, new, stage)
                old_phases = {item["phase"]: item for item in old["phases"]}
                newly_accepted = [item["phase"] for item in new["phases"]
                                  if item["lifecycle"] == "accepted"
                                  and old_phases.get(item["phase"], {}).get("lifecycle") != "accepted"]
                if migrate:
                    newly_accepted = sorted(set(newly_accepted) | {p for p in old_phases if p >= "P11"})
                if newly_accepted:
                    from production_validation import phase_acceptance_failures, acceptance_error
                    failures = []
                    for accepted_phase in newly_accepted:
                        failures.extend(phase_acceptance_failures(stage / path.name, data, new, accepted_phase))
                    if failures:
                        raise acceptance_error(failures)
                verify_figure_history(root, old["artifacts"], stage, new["artifacts"])
                for wl in {a["workline"] for a in new["artifacts"]}:
                    _, _, _, diags = records(stage / path.name, wl)
                    if any(d["code"] in ("CROSS_WORKLINE_REFERENCE", "UNRESOLVED_REFERENCE", "REFERENCE_ARTIFACT_MISMATCH", "AMBIGUOUS_REFERENCE") for d in diags):
                        fail("UNAUTHORIZED_REFERENCE", diags)
                if migrate:
                    from audit_contract import inspect_project
                    audit = inspect_project(stage / path.name, None, None, None, None)[0]
                    if audit["exit"]:
                        fail("ACCEPTANCE_GATE_FAILED", [report["issues"][:1] for report in audit["reports"]])

            next_config = (stage / path.name).read_bytes() if migrate else config_bytes

            def guard(final=False):
                if not final:
                    for artifact in old["artifacts"]:
                        read_pair(root, artifact)
                    for a in changed:
                        if (a["workline"], a["artifact_id"]) not in old_by:
                            for key in ("path", "record_path"):
                                if _destination(root, a[key]).exists():
                                    fail("UNREGISTERED_TARGET_EXISTS", a[key])
                else:
                    for artifact in new["artifacts"]:
                        read_pair(root, artifact)
                expected = next_config if final else config_bytes
                try:
                    current_script = script_path(root, data)
                except Error as exc:
                    if exc.code != "SCRIPT_INPUT_SYMLINK":
                        raise
                    raise Error("PUBLICATION_CONFLICT", str(path)) from exc
                if (_destination(root, path.name).read_bytes() != expected or
                        _destination(root, state_file.name).read_bytes() != state_bytes or
                        current_script != script_file or script_file.read_bytes() != snapshot):
                    fail("PUBLICATION_CONFLICT", path)

            result = {"state": new, "applied": False, "changed_artifacts": [a["artifact_id"] for a in changed]}
            if not apply:
                guard()
                return result
            _commit_pairs(path, stage, outputs, guard)
            result["applied"] = True
            return result


class AuditView(dict):
    """In-memory read projection. No extra fields in persisted state or acceptance requests."""
    def __init__(self, state, wl, due, unit, multi):
        super().__init__(state)
        self.unit, self.due = unit, due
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
        for phase in self["phases"]:
            if phase["phase"] not in due and phase["lifecycle"] == "accepted":
                # Future stages are outside the view. Preserve all actual decisions on disk.
                self["phases"] = [p for p in self["phases"] if p is not phase] + [dict(
                    phase, lifecycle="pending", review_status="not_started")]

    def inventory_for_unit(self, inventory):
        if not inventory or not self.unit:
            return inventory
        mapping = inventory.get("scene_unit_map", {})
        return dict(inventory, unit_ids=[self.unit], scene_ids=[
            sc for sc in inventory["scene_ids"] if mapping.get(sc, self.unit) == self.unit])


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
