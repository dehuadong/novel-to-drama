"""Schema-2 physical delivery pairs; never index embedded Markdown records."""
import hashlib
import json
import re
from production_state import Error, inside, read_json

OUTPUT_PATHS = {"assets": "P10-assets", "storyboards": "P11-storyboards",
                "video_prompts": "P12-video-prompts", "audio_prompts": "P13-audio-prompts",
                "delivery": "P14-delivery"}
ROOTS = dict(zip(("P10", "P11", "P12", "P13", "P14"), OUTPUT_PATHS.values()))
CATEGORIES = ("protagonists", "recurring-supporting", "episodic-characters", "ensembles",
              "extras", "scenes", "props", "static-vfx", "white-blocks")
SCENE = r"SC(?!000000)[0-9]{6}"
UNIT = rf"(?:EP(?!0000)[0-9]{{4}}|{SCENE})"
KINDS = {
    "P10": {"inventory.md": "asset_inventory", "style.md": "style_baseline",
            **{f"characters/{x}.md": "asset_supplement" for x in CATEGORIES[:5]},
            **{f"{x}.md": "asset_supplement" for x in CATEGORIES[5:]}},
    "P11": {rf"{SCENE}\.md": "storyboard", rf"panels/{SCENE}\.md": "storyboard_panels",
            rf"reviews/{SCENE}\.md": "professional_review"},
    "P12": {rf"{UNIT}-video\.md": "generation_segments", rf"{UNIT}-wiring\.md": "reference_plan",
            rf"{UNIT}-previs\.md": "previs_prompt"},
    "P13": {"voice-profiles.md": "audio_editing_plan", rf"{UNIT}-audio\.md": "audio_editing_plan"},
    "P14": {"delivery.md": "delivery_manifest", "review.md": "delivery_review"},
}
RECORD_KINDS = {
    "asset_inventory": {"inventory"}, "style_baseline": {"style"},
    "asset_supplement": {"asset", "variant", "image_target"},
    "storyboard": {"storyboard"}, "storyboard_panels": {"panel"},
    "professional_review": {"professional_review"}, "generation_segments": {"generation_segment"},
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
    "professional_review": "instance_id task_id definition_version mode range script_revision script_sha256 conclusion source_refs",
    "generation_segment": "model_key planned_generation_duration_ms entry_state_ref exit_state_ref reference_plan_ref ordered_spans sound_refs white_block_checks style_ref voice_refs shot_map",
    "reference_plan": "segment_ref reference_plan reference_bindings",
    "previs_prompt": "segment_ref panels style_ref",
    "soundscape": "style_ref palette_locator",
    "voice_profile": "speaker_id speaker_kind character_ref script_ref voice_state description_locator lock_locator audio_refs",
    "utterance": "sound_event_ref speaker_ref voice_profile_ref script_ref original_text interval performance_locator",
    "sound_event": "owner interval",
    "edit_link": "sound_event_ref",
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
    if not any((relative == pattern if phase in ("P10", "P14") or pattern == "voice-profiles.md"
                else re.fullmatch(pattern, relative)) and artifact["kind"] == kind
               for pattern, kind in KINDS[phase].items()):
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
    matches = [h for h in headings if h[2] == heading]
    if len(matches) != 1:
        fail("INVALID_LOCATOR", heading)
    start, level, _ = matches[0]
    end = next((i for i, l, _ in headings if i > start and l <= level), len(lines))
    if block == 0:
        return "".join(lines[start:end]).strip(), start + 1
    choices = [(a, b) for a, b, lang in blocks if start < a < end and lang in ("", "text", "plaintext")]
    if block > len(choices):
        fail("INVALID_LOCATOR", locator)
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
            (" entry_span_id entry_white_ref" if segment else " evidence_locator"), "white_block_check")
    codes = value["trigger_codes"]
    if not isinstance(codes, list) or any(c not in {f"WB{i:02d}" for i in range(1,8)} for c in codes) or len(set(codes)) != len(codes):
        fail("INVALID_WHITE_BLOCK_CHECK", codes)
    if type(value["required"]) is not bool or value["required"] != bool(codes):
        fail("INVALID_WHITE_BLOCK_CHECK", value)
    if segment:
        if value["required"]:
            ref(value["entry_white_ref"])
        elif value["entry_white_ref"] is not None:
            fail("INVALID_WHITE_BLOCK_CHECK", value)


def validate_data(kind, data):
    require(data, REQUIRED[kind], kind)
    if set(data) & {"id", "kind", "uses", "locator", "prompt", "markdown"}:
        fail("DUPLICATED_RECORD_PAYLOAD", kind)
    required_arrays = {
        "inventory": ("unit_ids","scene_ids","asset_ids","image_figures","white_block_checks"),
        "style": ("slot_decisions",), "asset": ("reference_roles","source_refs"),
        "variant": ("reference_roles","source_refs"), "image_target": ("reference_roles","source_refs"),
        "storyboard": ("ordered_shots","state_events"), "panel": ("phase_refs",),
        "professional_review": ("source_refs",), "generation_segment": ("ordered_spans","sound_refs","white_block_checks","voice_refs","shot_map"),
        "reference_plan": ("reference_plan","reference_bindings"), "previs_prompt": ("panels",),
        "voice_profile": ("audio_refs",), "delivery_manifest": ("unit_ids","artifact_refs","unverified_items"),
        "delivery_review": ("items",)}
    for field in required_arrays.get(kind, ()):
        if not isinstance(data[field], list):
            fail("INVALID_RECORD_STRUCTURE", f"{kind}.{field}")
    if kind == "professional_review":
        for field in ("instance_id","task_id","definition_version","mode","range","script_revision","script_sha256","conclusion"):
            if not isinstance(data[field], str) or not data[field].strip():
                fail("INVALID_REVIEW_EVIDENCE", field)
        if (data["mode"] not in ("diagnosis","review") or
            not re.fullmatch(r"N2D-P11-(ACT|CAM|BLOCK|EDIT|REAL|MARTIAL|FANTASY|DIR)-T0[23]", data["task_id"]) or
            data["task_id"].rsplit("-",1)[-1] != ("T02" if data["mode"]=="diagnosis" else "T03") or
            not re.fullmatch(r"[0-9a-f]{64}", data["script_sha256"])):
            fail("INVALID_REVIEW_EVIDENCE", data["task_id"])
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
            if item["scene_id"] in seen_scenes or not re.fullmatch(SCENE, item["scene_id"]):
                fail("INVALID_WHITE_BLOCK_CHECK", item)
            seen_scenes.add(item["scene_id"])
        if seen_scenes != set(data["scene_ids"]):
            fail("WHITE_BLOCK_SCENE_COVERAGE", seen_scenes)
    elif kind == "image_target" and data["template_id"] in ("WHITE-EMPTY", "WHITE-BLOCK"):
        w = data.get("white_block")
        require(w, "scene_ref prop_refs base_white_ref state_key geometry_anchors occupants prop_positions", "white_block")
        if any(not isinstance(w[k],list) for k in ("prop_refs","geometry_anchors","occupants","prop_positions")) or not w["geometry_anchors"]:
            fail("INVALID_WHITE_BLOCK", w)

        ref(w["scene_ref"])
        for r in w["prop_refs"]:
            ref(r)
        if data["template_id"] == "WHITE-EMPTY":
            if w["base_white_ref"] is not None or w["state_key"] != "geometry" or w["occupants"] != []:
                fail("INVALID_WHITE_BLOCK", w)
        else:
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
                if not isinstance(o["location_anchors"], list) or len(set(o["location_anchors"])) < 2:
                    fail("INVALID_WHITE_BLOCK", o)
    elif kind == "storyboard":
        white_check(data["white_block_check"])
        if not re.fullmatch(SCENE, data["scene_id"]):
            fail("INVALID_SCENE_ID", data["scene_id"])
        for shot in data["ordered_shots"]:
            if not re.fullmatch(data["scene_id"] + r"-SH(?!0000)[0-9]{4}", shot.get("shot_id", "")):
                fail("INVALID_SHOT_ID", shot)
    elif kind == "generation_segment":
        for item in data["white_block_checks"]:
            white_check(item, segment=True, scene=True)
    elif kind == "voice_profile":
        if data["speaker_kind"] not in ("character","narrator","group") or data["voice_state"] not in ("baseline","variant"):
            fail("INVALID_VOICE_PROFILE", data)
        if data["character_ref"] is not None:
            ref(data["character_ref"])
        if data["voice_state"] == "variant":
            require(data,"parent_voice_ref variant_reason source_refs","voice variant")
    elif kind == "sound_event":
        if data["owner"] not in ("generation","post"):
            fail("INVALID_SOUND_OWNER", data["owner"])
    elif kind == "reference_plan":
        for item in data["reference_plan"]:
            require(item, "ref media_type roles excluded_roles", "reference_plan")
            if item["media_type"] == "image" and (type(item.get("figure_number")) is not int or item["figure_number"] < 1):
                fail("INVALID_IMAGE_FIGURE", item)
            if item["media_type"] != "image" and "figure_number" in item:
                fail("INVALID_IMAGE_FIGURE", item)


def read_pair(root, artifact):
    phase = layout(artifact)
    md, record = inside(root, artifact["path"]), inside(root, artifact["record_path"])
    if md != root / artifact["path"] or record != root / artifact["record_path"]:
        fail("PATH_ALIAS", artifact["path"])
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
        if item["kind"] == "generation_segment" and not re.fullmatch(r"SEG(?!000000)[0-9]{6}", item["id"]):
            fail("INVALID_SEGMENT_ID", item["id"])
        locator_text(source, item["locator"])
        if not isinstance(item["uses"], list):
            fail("INVALID_REFERENCE", item["id"])
        for r in item["uses"]:
            ref(r)
        validate_data(item["kind"], item["data"])
    return source, obj


def validate_state_pairs(root, artifacts, state=None):
    ids, paths = set(), set()
    for a in artifacts:
        key = (a["workline"], a["artifact_id"])
        if key in ids or a["path"] in paths or a["record_path"] in paths:
            fail("DUPLICATE_ARTIFACT", key)
        ids.add(key)
        paths.update((a["path"], a["record_path"]))
        read_pair(root, a)
    if state:
        active = {x["phase"] for x in state["phases"] if x["lifecycle"] in ("ready_for_review","accepted")}
        for wl in ({state["workline"]} if state.get("workline") else {a["workline"] for a in artifacts}):
            owned = [a for a in artifacts if a["workline"] == wl]
            paths = {a["path"] for a in owned}
            for phase in active:
                prefix = f"{ROOTS[phase]}/{wl}/"
                mandatory = {"P10": ("inventory.md","style.md"), "P14": ("delivery.md","review.md"), "P13": ("voice-profiles.md",)}.get(phase, ())
                if any(prefix + name not in paths for name in mandatory):
                    fail("INCOMPLETE_PHASE_DELIVERY", phase)
                if phase == "P12":
                    units = {a["path"].split("/")[-1].rsplit("-",1)[0] for a in owned if a["phase_anchor"]=="N2D-P12"}
                    if not units or any(prefix+u+"-"+suffix+".md" not in paths for u in units for suffix in ("video","wiring","previs")):
                        fail("INCOMPLETE_PHASE_DELIVERY", phase)
                if phase == "P11" and not any(a["kind"]=="storyboard" for a in owned):
                    fail("INCOMPLETE_PHASE_DELIVERY", phase)


def validate_links(rows, wl, grants=None):
    """Cross-file figure/white-block identity checks, without semantic image claims."""
    from production_project import reference_targets, _edge_allowed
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
        if t["kind"] not in kinds or t["version"]["revision"] != r["revision"]:
            fail("INVALID_TARGET_REFERENCE", r)
        return t

    def identity(r):
        return (r["scope"].get("workline"), r["artifact_id"], r["record_id"])

    for owner in rows:
        if owner["scope"]["workline"] != wl:
            continue
        p = owner["payload"]
        if owner["kind"] == "inventory":
            for item in p["image_figures"]:
                if item["state"] == "active":
                    resolve(item["image_target_ref"], owner, {"image_target", "panel"})
        elif owner["kind"] == "reference_plan":
            inv = by_line.get(wl)
            figures = {i["figure_number"]: i for i in inv["payload"]["image_figures"]} if inv else {}
            for item in p["reference_plan"]:
                if item["media_type"] != "image":
                    continue
                figure = figures.get(item["figure_number"])
                if not figure or figure["state"] != "active" or figure["image_target_ref"] != item["ref"]:
                    fail("IMAGE_FIGURE_MISMATCH", item)
                resolve(item["ref"], owner, {"image_target", "panel"})
        elif owner["kind"] == "image_target" and p.get("white_block"):
            w = p["white_block"]
            scene = resolve(w["scene_ref"], owner, {"image_target"})
            if scene["payload"].get("template_id") != "SCENE-MASTER":
                fail("INVALID_WHITE_BLOCK_SOURCE", w["scene_ref"])
            for r in w["prop_refs"]:
                resolve(r, owner, {"image_target"})
            if w["base_white_ref"]:
                base = resolve(w["base_white_ref"], owner, {"image_target"})
                if base["payload"].get("template_id") != "WHITE-EMPTY" or identity(base["payload"]["white_block"]["scene_ref"]) != identity(w["scene_ref"]):
                    fail("INVALID_WHITE_BLOCK_SOURCE", w["base_white_ref"])
        elif owner["kind"] == "generation_segment":
            for c in p["white_block_checks"]:
                if c["required"]:
                    target = resolve(c["entry_white_ref"], owner, {"image_target"})
                    if target["payload"].get("template_id") not in ("WHITE-EMPTY", "WHITE-BLOCK"):
                        fail("INVALID_WHITE_BLOCK_SOURCE", c["entry_white_ref"])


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


def publish_pairs(config_path, new, staging, apply=False):
    """Validate staged pairs and publish one project state transaction under the existing lock."""
    import tempfile
    import shutil
    from pathlib import Path
    from production_state import load_config, checked_state, protect_managed_context, lock
    from production_project import records
    path = Path(config_path).absolute()
    staging = Path(staging).resolve()
    with lock(path):
        data, root = load_config(path)
        if staging == root or staging.is_relative_to(root):
            fail("STAGING_OUTSIDE_PROJECT_REQUIRED", staging)
        old = checked_state(data, read_json(root / data["state_file"]), root)
        checked_state(data, new)
        protect_managed_context(old, new)
        accepted = {x["phase"]: x for x in old["phases"] if x["lifecycle"] == "accepted"}
        if any(accepted.get(x["phase"], x) != x for x in new["phases"]):
            fail("ACCEPTED_STATE_CHANGED", "explicit review required")
        old_by = {(a["workline"], a["artifact_id"]): a for a in old["artifacts"]}
        new_by = {(a["workline"], a["artifact_id"]): a for a in new["artifacts"]}
        if set(old_by) - set(new_by):
            fail("ARTIFACT_REMOVAL_UNAUTHORIZED", "retain identities")
        changed = [a for k, a in new_by.items() if a != old_by.get(k)]
        for a in changed:
            previous = old_by.get((a["workline"], a["artifact_id"]))
            if previous and (a["path"], a["record_path"]) != (previous["path"], previous["record_path"]):
                fail("ARTIFACT_PATH_CHANGED", a["artifact_id"])
            if previous and (a["sha256"], a["record_sha256"]) != (previous["sha256"], previous["record_sha256"]) and a["revision"] == previous["revision"]:
                fail("ARTIFACT_REVISION_REQUIRED", a["artifact_id"])
            read_pair(staging, a)
        with tempfile.TemporaryDirectory(prefix=".production-publish-", dir=root.parent) as t:
            stage = type(root)(t) / root.name
            shutil.copytree(root, stage, symlinks=True)
            # Preserve an absolute in-project script path when validating the sibling copy.
            for a in changed:
                for key in ("path", "record_path"):
                    target = inside(stage, a[key])
                    if target != stage / a[key]:
                        fail("PATH_ALIAS", a[key])
                    target.parent.mkdir(parents=True, exist_ok=True)
                    shutil.copyfile(inside(staging, a[key]), target)
            from production_state import atomic
            atomic(stage / data["state_file"], new, replace=True)
            checked_state(data, new, stage)
            verify_figure_history(root, old["artifacts"], stage, new["artifacts"])
            # Validate every workline using a config located in the staged root.
            # Absolute read-only script refs remain identical; temporarily validate
            # as an explicitly authorized external source if originally inside root.
            script = (root / data["script_input"]["path"]).resolve()
            staged_data = data
            if script.is_relative_to(root) and Path(data["script_input"]["path"]).is_absolute():
                import copy
                staged_data = copy.deepcopy(data)
                staged_data["script_input"]["external_read_only"] = True
                atomic(stage / path.name, staged_data, replace=True)
            for wl in {a["workline"] for a in new["artifacts"]}:
                _, _, _, diags = records(stage / path.name, wl)
                if any(d["code"] in ("CROSS_WORKLINE_REFERENCE", "UNRESOLVED_REFERENCE") for d in diags):
                    fail("UNAUTHORIZED_REFERENCE", diags)
            if staged_data is not data:
                atomic(stage / path.name, data, replace=True)
            result = {"state": new, "applied": False, "changed_artifacts": [a["artifact_id"] for a in changed]}
            if not apply:
                return result
            backup = Path(t) / "original"
            root.rename(backup)
            try:
                stage.rename(root)
            except BaseException:
                backup.rename(root)
                raise
            result["applied"] = True
            return result
