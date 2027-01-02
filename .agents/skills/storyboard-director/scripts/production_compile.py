"""Shared text-compilation dispatch for N2D production stages."""
from production_state import ConfigError
from production_video import compile_video
from production_templates import master_contract, DERIVATIVE_FIELDS, check_image_body


def compile_prompt(kind, payload, *, resolved_records=None):
    if isinstance(payload, dict) and "style_translation" in payload:
        if kind not in ("image", "preview", "video") or "style_ref" not in payload:
            raise ConfigError("INVALID_STYLE_TRANSLATION", "visual compilation and selected style_ref required")
    if isinstance(payload, dict) and payload.get("asset_type") == "static_vfx" and kind == "image":
        if "template_id" in payload or payload.get("creation_mode", "base") != "base":
            raise ConfigError("INVALID_STATIC_VFX_PROMPT", "independent static VFX cannot use fixed template or derivative mode")
    result = _compile_prompt(kind, payload, resolved_records=resolved_records)
    if kind == "image" and "template_id" in result:
        result["resource_versions"] = [{"kind": "template", "id": result["template_id"], "sha256": result["sha256"]}]
    if isinstance(payload, dict) and "style_ref" in payload:
        import hashlib
        import json
        from production_runtime import load_registered_module
        ref = payload["style_ref"]
        if not isinstance(ref, dict) or not isinstance(ref.get("id"), str) or not isinstance(ref.get("version"), str):
            raise ConfigError("INVALID_STYLE_REF", str(ref))
        module = load_registered_module("n2d_style_library")
        try:
            card = module.query(module.LIB, "get", key=ref["id"])["card"]
        except (ValueError, OSError, KeyError, TypeError) as exc:
            raise ConfigError("INVALID_STYLE_REF", str(exc)) from exc
        digest = hashlib.sha256(json.dumps(card, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode("utf-8")).hexdigest()
        if ref["version"] != card["version"] or ("sha256" in ref and ref["sha256"] != digest):
            raise ConfigError("STALE_STYLE_VERSION", ref["id"])
        phase = {"image": "P10", "preview": "P11", "video": "P12"}.get(kind)
        if phase:
            try:
                extracted = module.extract(module.LIB, key=ref["id"], phase=phase,
                                           branch=ref.get("branch"), hybrid_roles=ref.get("hybrid_roles"),
                                           version=ref["version"])
            except (ValueError, OSError, KeyError, TypeError) as exc:
                raise ConfigError("INVALID_STYLE_SELECTION", str(exc)) from exc
            if extracted["decision_required"]:
                raise ConfigError("STYLE_DECISION_REQUIRED", extracted["decision_required"])
            result["style_selection"] = {"phase": phase, "branch": extracted["branch"],
                                         "hybrid_roles": extracted["hybrid_roles"]}
        if "inherited_style" in payload:
            inherited = payload["inherited_style"]
            current = {"id": ref["id"], "version": card["version"], "sha256": digest,
                       "branch": extracted["branch"] if phase else ref.get("branch"),
                       "hybrid_roles": extracted["hybrid_roles"] if phase else ref.get("hybrid_roles")}
            if not isinstance(inherited, dict) or inherited != current:
                raise ConfigError("STYLE_INHERITANCE_MISMATCH", "confirmed style baseline differs")
            result["style_inheritance_status"] = "DECLARED_MATCH"
        result["style_baseline"] = {"id": ref["id"], "version": card["version"], "sha256": digest,
                                    "branch": extracted["branch"] if phase else ref.get("branch"),
                                    "hybrid_roles": extracted["hybrid_roles"] if phase else ref.get("hybrid_roles")}
        if phase and "style_translation" in payload:
            evidence = payload["style_translation"]
            if not isinstance(evidence, list) or not evidence:
                raise ConfigError("INVALID_STYLE_TRANSLATION", "nonempty evidence list required")
            checked = []
            for index, item in enumerate(evidence):
                if not isinstance(item, dict) or set(item) != {"candidate_slot", "candidate", "translated_text", "reason"}:
                    raise ConfigError("INVALID_STYLE_TRANSLATION", "invalid evidence fields")
                if any(not isinstance(v, str) or not v.strip() for v in item.values()):
                    raise ConfigError("INVALID_STYLE_TRANSLATION", "empty evidence field")
                if payload.get("template_id") in ("WHITE-EMPTY", "WHITE-BLOCK") and item["candidate_slot"] not in ("reference_roles", "negative_constraints"):
                    raise ConfigError("WHITE_MODEL_STYLE_TRANSLATION", "white model accepts only reference or exclusion evidence; geometry is defined by the template")
                parameter = extracted["parameters"].get(item["candidate_slot"])
                if parameter is None:
                    raise ConfigError("INVALID_STYLE_TRANSLATION", "candidate slot unavailable for phase")
                if item["candidate"] != parameter["baseline_candidate"] and item["candidate"] not in parameter["optional_techniques"]:
                    raise ConfigError("INVALID_STYLE_TRANSLATION", "candidate not in selected card")
                if item["translated_text"] not in result.get("prompt", ""):
                    if kind == "image":
                        field = f"style_translation[{index}].translated_text"
                        raise ConfigError("STYLE_TRANSLATION_NOT_IN_PROMPT",
                                          f"{field} ({item['candidate_slot']}) 未在实际图像提示词中找到",
                                          diagnostic={"field": field, "actual": item["translated_text"],
                                                      "limit": "译文须在实际正文中出现",
                                                      "evidence": {"candidate_slot": item["candidate_slot"],
                                                                   "style_id": ref["id"], "style_version": card["version"]}})
                    raise ConfigError("STYLE_TRANSLATION_NOT_IN_PROMPT", item["candidate_slot"])
                checked.append(dict(item))
            result["style_translation"] = {"status": "EVIDENCE_MATCHED", "semantic_status": "NEEDS_REVIEW", "items": checked}
        elif phase:
            result["style_translation"] = {"status": "EVIDENCE_MISSING", "semantic_status": "NEEDS_REVIEW"}
        result.setdefault("resource_versions", []).append({"kind": "style", "id": ref["id"], "version": card["version"], "sha256": digest})
    if isinstance(payload, dict) and "inherited_style" in payload and "style_ref" not in payload:
        raise ConfigError("STYLE_INHERITANCE_MISMATCH", "style_ref required for inherited baseline")
    return result


def master_error(code, payload, references):
    field, allowed = master_contract(payload["template_id"])
    entity = payload.get(field)
    limit = {"templates": sorted(allowed), field: entity}
    if payload["template_id"] == "CHAR-8":
        limit["matching_count"] = 1
    actual = []
    paths = []
    matches = []
    for index, ref in enumerate(references):
        row = {"index": index, "template_id": ref.get("template_id"), field: ref.get(field)}
        actual.append(row)
        if row["template_id"] in allowed and row[field] == entity:
            matches.append(index)
        if row["template_id"] not in allowed:
            paths.append(f"references[{index}].template_id")
        if row[field] != entity:
            paths.append(f"references[{index}].{field}")
    if not isinstance(entity, str) or not entity.strip():
        location, reason = field, f"缺少有效的目标 {field}"
        limit[field] = "非空目标标识"
        actual = entity
    elif not references:
        location, reason = "references", "缺少外部母版引用"
    elif len(matches) > 1:
        location, reason = "references", f"需唯一匹配的主来源，重复候选索引为 {matches}"
    else:
        location = paths[0] if len(paths) == 1 else "references"
        reason = f"未满足同一 {field} 的母版要求：" + ", ".join(paths)
    return ConfigError(code, reason, diagnostic={"field": location, "actual": actual, "limit": limit})


def _compile_prompt(kind, payload, *, resolved_records=None):
    if kind == "preview":
        from production_preview import compile_preview
        return compile_preview(payload)
    if kind == "image":
        from production_templates import compile_template
        if not isinstance(payload, dict) or payload.get("schema_version") != 1:
            raise ConfigError("INVALID_SCHEMA", "schema_version must be 1")
        if "back_view_slot" in payload and (payload.get("creation_mode") != "derivative"
                                            or payload.get("template_id") != "PROP-4"):
            from production_templates import invalid_back_view
            raise invalid_back_view("back_view_slot", payload["back_view_slot"])
        if payload.get("asset_type") == "static_vfx" and "template_id" not in payload:
            from production_validation import check_prompt_references
            import re
            prompt = payload.get("prompt")
            references = payload.get("references", [])
            if not isinstance(prompt, str) or not prompt.strip() or re.search(r"\[REF:|〔|〕|N2D-", prompt):
                raise ConfigError("INVALID_STATIC_VFX_PROMPT", "independent visual prompt required")
            check_image_body(prompt, None, "base", evidence={"category": "static-vfx"})
            checks = check_prompt_references(prompt, references)
            if any(c["status"] == "FAIL" for c in checks):
                raise ConfigError("IMAGE_REFERENCE_INVALID", "static VFX references")
            return {"asset_type": "static_vfx", "prompt": prompt.strip(), "references": references,
                    "reference_checks": checks, "semantic_status": "NEEDS_REVIEW",
                    "media_readiness": "NOT_APPLICABLE", "acceptance_status": "NOT_ACCEPTED",
                    "resource_versions": []}
        if not isinstance(payload.get("template_id"), str) or not isinstance(payload.get("values"), dict):
            raise ConfigError("INVALID_TEMPLATE_VALUES", "template_id and values required")
        mode = payload.get("creation_mode", "base")
        if mode not in ("base", "derivative"):
            raise ConfigError("INVALID_CREATION_MODE", str(mode))
        from production_templates import select_primary
        references = payload.get("references", [])
        if not isinstance(references, list) or not all(isinstance(ref, dict) for ref in references):
            raise ConfigError("IMAGE_REFERENCE_INVALID", "references")
        if any(isinstance(value, str) and "[REF:" in value for value in payload["values"].values()):
            raise ConfigError("IMAGE_REFERENCE_INVALID", "reference tokens belong outside image prompt")
        if payload["template_id"] not in DERIVATIVE_FIELDS:
            raise ConfigError("UNKNOWN_TEMPLATE", payload["template_id"])
        if mode == "derivative" and not references:
            raise master_error("DERIVATIVE_REFERENCE_REQUIRED", payload, [])
        if any(not isinstance(ref.get("asset"), str) or not ref["asset"].strip() or
               not isinstance(ref.get("role"), str) or not ref["role"].strip() or
               not isinstance(ref.get("template_id", ""), str) for ref in references):
            raise ConfigError("IMAGE_REFERENCE_INVALID", "references")
        dependencies = {}
        delta = False
        if (mode == "derivative" and payload["template_id"] != "CHAR-8") or payload["template_id"] == "SCENE-FUSED":
            field, allowed = master_contract(payload["template_id"])
            entity = payload.get(field)
            masters = [ref for ref in references if ref.get("template_id") in allowed
                       and ref.get(field) == entity]
            if not isinstance(entity, str) or not entity.strip() or not masters:
                raise master_error("DERIVATIVE_MASTER_REQUIRED", payload, references)
            marked = [ref for ref in references if ref["role"] in ("primary", "主来源")]
            primary = select_primary(payload["template_id"], masters, marked)
            if primary is None:
                raise master_error("DERIVATIVE_MASTER_REQUIRED", payload, references)
            delta = primary["template_id"] == payload["template_id"] and "scene_frame" not in payload["values"]
            dependencies["master_dependency_status"] = "DECLARED_ONLY"
            if resolved_records is not None:
                sources = []
                for master in masters:
                    rows = [row for item, row in resolved_records if item == master]
                    if len(rows) != 1:
                        raise ConfigError("DERIVATIVE_MASTER_UNRESOLVED", master["asset"])
                    row = rows[0]
                    record = row["payload"]
                    if row["kind"] != "image_target" or record.get("template_id") != master["template_id"] or record.get(field) != entity:
                        raise ConfigError("DERIVATIVE_MASTER_MISMATCH", master["asset"])
                    sources.append({k: row[k] for k in ("scope", "source_locator", "version")})
                dependencies["master_dependency_status"] = "RECORD_MATCHED"
                dependencies["master_sources"] = sources
        if payload["template_id"] == "CHAR-8":
            field, allowed = master_contract(payload["template_id"])
            identity = payload.get(field)
            masters = [ref for ref in references if ref.get("template_id") in allowed
                       and ref.get(field) == identity]
            marked = [ref for ref in references if ref["role"] in ("primary", "主来源")]
            if (not isinstance(identity, str) or not identity.strip()
                    or select_primary("CHAR-8", masters, marked) is None):
                raise master_error("IDENTITY_MASTER_REQUIRED", payload, references)
            dependencies["identity_dependency_status"] = "DECLARED_ONLY"
            if resolved_records is not None:
                rows = [row for item, row in resolved_records if item == masters[0]]
                if len(rows) != 1:
                    raise ConfigError("IDENTITY_MASTER_UNRESOLVED", masters[0]["asset"])
                record = rows[0]["payload"]
                if rows[0]["kind"] != "image_target" or record.get("template_id") != "CHAR-4" or record.get("identity_id") != identity:
                    raise ConfigError("IDENTITY_MASTER_MISMATCH", masters[0]["asset"])
                dependencies["identity_dependency_status"] = "RECORD_MATCHED"
                dependencies["identity_master_source"] = {k: rows[0][k] for k in ("scope", "source_locator", "version")}
        if mode == "derivative":
            from production_templates import compile_derivative
            values = payload["values"]
            required = ("changes", "composition") + DERIVATIVE_FIELDS[payload["template_id"]]
            result = compile_derivative(payload["template_id"], required, values, payload.get("back_view_slot"), delta=delta)
        else:
            result = compile_template(payload["template_id"], payload["values"])
        result["creation_mode"] = mode
        expected = payload.get("template_sha256")
        if expected is not None and expected != result["sha256"]:
            raise ConfigError("STALE_TEMPLATE_VERSION", f"{payload['template_id']} ({mode}) 模板摘要不匹配",
                              diagnostic={"field": "template_sha256", "actual": expected, "limit": result["sha256"]})
        from production_validation import check_prompt_references
        checks = check_prompt_references(result["prompt"], references)
        # Image references are external wiring, never model-facing tokens.
        import re
        if re.search(r"\[REF:", result["prompt"]):
            raise ConfigError("IMAGE_REFERENCE_INVALID", "reference tokens belong outside image prompt")
        failed = [c["id"] for c in checks if c["status"] == "FAIL"]
        if failed:
            raise ConfigError("IMAGE_REFERENCE_INVALID", ", ".join(failed))
        result.update(dependencies)
        result["references"] = references
        result["reference_checks"] = checks
        result["coverage"] = {"slots": len(result["slots"]),
                              "provided_slots": sum(v is not None for k, v in payload["values"].items() if k != "scene_frame")}
        result["media_readiness"] = "NOT_APPLICABLE"
        result["acceptance_status"] = "NOT_ACCEPTED"
        return result
    if kind == "video":
        return compile_video(payload)
    if kind == "audio":
        from production_audio import compile_audio
        return compile_audio(payload)
    raise ConfigError("UNSUPPORTED_COMPILE_KIND", str(kind))


def consume_plan(segment, sid, scope, data, state, rows):
    from production_validation import board_plan
    from production_video import compare_plan
    spans = segment["ordered_spans"]
    origin = next((r for r in rows if r["kind"] == "storyboard" and r["scope"] == scope
                   and r["payload"].get("scene_id") == spans[0]["shot_ref"].split("-")[0]), None)
    if not origin:
        raise ConfigError("BOARD_PLAN_INVALID", f"{sid} 缺首镜场")
    sources, authorized = board_plan(data, state or {}, rows, origin, execution=True)
    for key, span in (("entry_state_ref", spans[0]), ("exit_state_ref", spans[-1])):
        ref = segment[key]
        if not any(r["id"] == ref["record_id"] and r["source_locator"]["artifact_id"] == ref["artifact_id"]
                   and r["payload"]["scene_id"] == span["shot_ref"].split("-")[0] for r in sources):
            raise ConfigError("BOARD_PLAN_MISMATCH", f"{sid} {key}")
    from production_validation import require_entries
    compare_plan(segment, sid, authorized)
    require_entries(authorized)
    for entry in authorized["entries"]:
        if entry["segment_id"] != sid:
            continue
        span = spans[entry["occurrence"]-1]
        matches = [c for c in segment.get("white_block_checks",[])
                   if c["entry_span_id"] == span["span_id"] and c["scene_id"] == entry["scene_id"]]
        key = "entry_layout_ref" if entry["scheme"] == "fused" else "entry_white_ref"
        if len(matches) != 1 or matches[0].get(key) != entry["ref"]:
            raise ConfigError("WHITE_BLOCK_ENTRY_STATE_MISMATCH", f"{sid} {span['span_id']}")
    return sources, authorized


def registered_video_payload(row, rows, data, prompt, index_diagnostics=None, *, decisions=None, state=None):
    """Build the existing segment validation input from the single registered wiring record.

    Prompt text stays in the selected Markdown block: no copied sections or JSON prompt.
    """
    from production_project import reference_targets
    from production_resources import resolve_execution_model
    from production_video import validate_segment, validate_segment_sources, segment_capacity_match, VideoCapacityError, capacity_failure_code, capacity_gate
    p = row["payload"]
    unit = row["source_locator"]["path"].split("/")[-1].split("-")[0]
    from production_decisions import director_contract
    if director_contract(data):
        from production_video import validate_execution_reference
        selection = resolve_execution_model(data,decisions,state,row["scope"]["workline"],unit=unit,
                                            explicit_key=p.get("model_key"))
        validate_execution_reference(p,selection)
    wiring, error = reference_targets(p["reference_plan_ref"], data["production_project_id"], rows)
    if error or len(wiring) != 1 or wiring[0]["kind"] != "reference_plan":
        raise ConfigError("REFERENCE_PLAN_UNRESOLVED", row["id"])
    plan = wiring[0]["payload"]
    if plan["segment_ref"]["record_id"] != row["id"] or plan["segment_ref"]["artifact_id"] != row["source_locator"]["artifact_id"]:
        raise ConfigError("REFERENCE_PLAN_SEGMENT_MISMATCH", row["id"])
    segment = {**p, "reference_plan": plan["reference_plan"], "reference_bindings": plan["reference_bindings"]}
    if director_contract(data):
        validate_execution_reference(segment,selection)
    else:
        selection = resolve_execution_model(data, decisions, state, row["scope"].get("workline"),
                                            explicit_key=segment.get("model_key"), explicit_source="segment_explicit")
    if selection["key"] is not None:
        segment["model_key"] = selection["key"]
    elif segment.get("model_key") is None:
        segment.pop("model_key",None)
    payload = {"schema_version":1,"scope":row["scope"],"segment":segment}
    if isinstance(p.get("source_versions"), dict):
        payload["source_versions"] = p["source_versions"]
    else:
        entry_ref = p.get("entry_state_ref")
        payload["source_versions"] = {"storyboard": entry_ref.get("revision") if isinstance(entry_ref, dict) else None}
    validation = validate_segment(payload)
    capacity = segment_capacity_match(segment, selection["capabilities"], prompt_characters=len(prompt))
    adapter = {k: v for k, v in selection.items() if k != "capabilities"}
    if selection["status"] != "registered":
        code = "VIDEO_MODEL_SELECTION_REQUIRED" if selection["key"] is None else "VIDEO_MODEL_UNREGISTERED"
        error = VideoCapacityError(code, "a confirmed registered video model is required", capacity)
        error.scope = row["scope"]
        error.adapter_selection = adapter
        raise error
    if capacity["status"] == "unmet":
        item=next(d for d in capacity["diagnostics"] if d["severity"]=="error")
        error=VideoCapacityError(item["code"],item["detail"],capacity)
        error.scope=row["scope"]
        error.adapter_selection=adapter
        raise error
    if capacity["status"] != "satisfied":
        error = VideoCapacityError(capacity_failure_code(capacity["status"]),
                                   "capacity_match.status=" + capacity["status"], capacity)
        error.scope = row["scope"]
        error.adapter_selection = adapter
        raise error
    if validation["status"] == "ERROR":
        raise ConfigError("VIDEO_STRUCTURE_INVALID", str(validation["diagnostics"]))
    source_check = validate_segment_sources(payload, rows, index_diagnostics)
    if source_check["status"] == "ERROR":
        raise ConfigError("VIDEO_SOURCE_INVALID", "; ".join(
            "%s: %s" % (d["code"], d.get("detail", "")) for d in source_check["diagnostics"]
            if d.get("severity") == "error"))
    # P11 may span scenes under the approved layout. Resolve by stable shot IDs, not a single-board restriction.
    shots = {}
    for board in rows:
        if board["kind"] == "storyboard" and board["scope"] == row["scope"]:
            for shot in board["payload"]["ordered_shots"]:
                if shot["shot_id"] in shots:
                    raise ConfigError("DUPLICATE_SHOT",shot["shot_id"])
                shots[shot["shot_id"]] = shot
    spans = segment["ordered_spans"]
    for span in spans:
        shot = shots.get(span["shot_ref"])
        if not shot:
            raise ConfigError("P11_SHOT_NOT_FOUND",span["shot_ref"])
        if span["source_domain"] != "shot:" + span["shot_ref"] or span["source_interval"]["end_ms"] > shot["duration_budget_ms"]:
            raise ConfigError("P11_SHOT_INTERVAL_MISMATCH",span["shot_ref"])
        if not set(span.get("phase_refs",[])) <= set(shot["phase_ids"]):
            raise ConfigError("P11_PHASE_MISMATCH",span["shot_ref"])
    boards, plan = consume_plan(segment, row["id"], row["scope"], data, state, rows)
    diagnostics = validation["diagnostics"] + [d for d in capacity["diagnostics"] if d not in validation["diagnostics"]]
    for item in source_check["diagnostics"]:
        if item not in diagnostics:
            diagnostics.append(item)
    return {"board_context": (boards, plan), "coverage":validation["coverage"],"cross_stage":{"status":source_check["status"],"coverage":source_check["coverage"]},"capacity_match":capacity,"capacity_gate":capacity_gate(capacity),"adapter_selection":{k:v for k,v in selection.items() if k!="capabilities"},"diagnostics":diagnostics}


def image_figures(rows, workline):
    """Index active figure identities in the requested inventory, not document order."""
    figures = {}
    for row in rows:
        if row["kind"] != "inventory" or row["scope"]["workline"] != workline:
            continue
        for item in row["payload"]["image_figures"]:
            ref = item["image_target_ref"]
            if item["state"] == "active" and ref["scope"].get("workline") == workline:
                figures[(ref["artifact_id"], ref["record_id"])] = item["figure_number"]
    return figures


def registered_readings(root, project, state, rows, scope):
    """Resolve only registered, scoped Markdown blocks against P12 and the script."""
    from production_audio import reading_error, verify_reading, SPEECH_CATEGORIES
    from production_project import is_script_ref, script_projection
    from production_records import AuditView, digest, locator_text, markdown_index
    from production_state import inside, read_json, read_script
    from production_validation import speech_origins
    local = [r for r in rows if r["scope"] == scope]
    posts = [r for r in local if r["kind"] == "utterance"]
    events = [r for r in local if r["kind"] == "sound_event"
              and r["payload"].get("category") in SPEECH_CATEGORIES and r["payload"]["owner"] == "post"]
    if not posts and not events:
        return {}
    if state is None:
        state = read_json(root / project["state_file"])
    script = read_script(root, project)
    source = script_projection(project, state, scope["workline"], script,
                               state.unit if isinstance(state, AuditView) else None)
    origins = speech_origins(root, local, source)
    used, readings = {}, {}

    def block(row, origin):
        loc = row["source_locator"]
        ref = row["payload"]["script_ref"]
        if (not is_script_ref(ref, scope["project"]) or ref["revision"] != script["revision"]
                or ref.get("sha256") != script["sha256"]):
            reading_error(row, "script_ref", ref, script["sha256"])
        raw = inside(root, loc["path"]).read_bytes()
        if digest(raw) != row["version"]["sha256"]:
            reading_error(row, "sha256", digest(raw), row["version"]["sha256"])
        text = raw.decode("utf-8").replace("\r\n", "\n")
        target = row["payload"]["performance_locator"]
        if not loc["path"].endswith("/" + origin["unit"] + "-audio.md"):
            reading_error(row, "unit", loc["path"], origin["unit"])
        if (not isinstance(target, dict) or not target.get("block") or
                target != loc["locator"]):
            reading_error(row, "performance_locator", target, loc["locator"])
        try:
            _, line = locator_text(text, target)
        except ConfigError as exc:
            reading_error(row, "performance_locator", str(exc), "独立非空朗读块")
        key = loc["path"], line
        if key in used:
            reading_error(row, "shared_block", used[key], row["id"])
        used[key] = row["id"]
        lines, _, fences = markdown_index(text, target["heading"])
        end = next(b for a,b,_ in fences if a + 2 == line)
        return "".join(lines[line-1:end]).removesuffix("\n"), line

    for event in events:
        origin = origins.get(event["id"])
        if not origin:
            reading_error(event, "script_occurrence", event["payload"].get("original_text"),
                          "获准范围内同场、同人、同序的原句及段镜", unresolved=source["unresolved"][:3])
        ident, reading = verify_reading(event, rows, scope, origin, block)
        readings[ident] = reading
    for row in posts:
        if row["id"] not in readings:
            reading_error(row, "sound_event_ref", row["payload"]["sound_event_ref"], "P12 后期发言事件")
    return readings


def registered_prompt(source, row, figure=None, *, rows=(), root=None, readings=None, reviews=None, trail=(), project=None, state=None, current_job=None):
    """Use identical block and unresolved-slot rules for release and single-target reads."""
    import re
    from production_records import locator_text
    locator = row["source_locator"]["locator"]
    if row["kind"] == "utterance":
        if readings is None:
            readings = registered_readings(root, project, state, rows, row["scope"])
        return readings[row["id"]]["text"]
    feed = row["kind"] in ("image_target", "trajectory_prompt", "generation_segment")
    if feed and locator["block"] == 0:
        raise ConfigError("PROMPT_BLOCK_REQUIRED", row["id"])
    if row["kind"] == "trajectory_prompt" and figure is None:
        raise ConfigError("IMAGE_FIGURE_MISSING", row["id"])
    if figure is not None:
        heading = re.match(r"图([0-9]+)", locator["heading"])
        if not heading or heading[1] != str(figure):
            raise ConfigError("IMAGE_FIGURE_MISMATCH", locator["heading"])
    if row["kind"] == "storyboard":
        from production_validation import read_storyboard_body
        return read_storyboard_body(root, project, state, rows, row, source, current_job=current_job)
    prompt, _ = locator_text(source, locator)
    if feed and re.search(r"\[REF:|〔|〕|\{\{.*?\}\}|N2D-RECORD", prompt):
        raise ConfigError("UNRESOLVED_TEMPLATE_SLOT", row["id"])
    if row["kind"] == "image_target":
        from production_templates import check_registered_image, image_body_error, check_source_copy
        from production_state import inside
        from production_records import digest
        review, masters = check_registered_image(prompt, row, figure, rows)
        key = (row["scope"]["workline"], row["source_locator"]["artifact_id"], row["id"])
        if key in trail:
            image_body_error(review, "source_cycle")
        if reviews is not None:
            reviews[key] = review
        for master in masters:
            wl = master["scope"]["workline"]
            loc = master["source_locator"]
            number = image_figures(rows, wl).get((loc["artifact_id"], master["id"]))
            raw = inside(root, loc["path"]).read_bytes()
            if digest(raw) != master["version"]["sha256"]:
                raise ConfigError("STALE_REFERENCE", loc["path"])
            source_text = registered_prompt(raw.decode("utf-8"), master, number, rows=rows, root=root,
                                            reviews=reviews, trail=trail + (key,))
            if review["creation_mode"] == "derivative":
                check_source_copy(prompt, source_text, review)
        if review["creation_mode"] == "derivative":
            review["source_comparison"] = "PASS"
    return prompt


def registered_seams(data, root, state, rows, scope, diagnostics, script, focus=None, current=None):
    from audit_contract import catalog
    from production_state import inside
    from production_video import execution_seams, validate_registered_delivery
    videos = [r for r in rows if r["scope"] == scope and r["kind"] == "generation_segment"
              and r["payload"].get("director_segment_ref")]
    if not videos:
        return dict(edges=[], open_ends=[])
    wl = scope["workline"]
    units = list(catalog(data, state, wl)[0])

    def read_execution(row):
        if row is focus:
            return current["reference_usage"]["execution"]
        path = inside(root, row["source_locator"]["path"])
        prompt = registered_prompt(path.read_text(encoding="utf-8"), row, rows=rows, root=root)
        checked = registered_video_payload(row, rows, data, prompt, diagnostics,
                                           decisions=state.get("decisions", []), state=state)
        delivery = validate_registered_delivery(root, data, state, wl, row, prompt, rows, script,
                                                board_context=checked["board_context"], final=False)
        return delivery["reference_usage"]["execution"]

    return execution_seams(units, videos, read_execution, focus)


def compile_registered(kind, config, workline, artifact, record, *, state_override=None, current_job=None, draft_video=False,
                       batch_id=None, formal=False):
    """Read the frozen, registered professional text directly and keep its registered shape."""
    from pathlib import Path
    from production_project import record_key, records, shared_with, build_graph, _declared_refs, is_script_ref
    from production_records import locator_text, digest
    from production_state import inside
    if formal or batch_id is not None:
        state_override = batch_compile_view(config, workline, artifact, record, batch_id)
    data, root, rows, diagnostics = records(config, workline, state_override=state_override, check_panels=kind in ("preview", "video"))
    matches = [r for r in rows if r["scope"]["workline"] == workline
               and r["source_locator"]["artifact_id"] == artifact and r["id"] == record]
    if len(matches) != 1:
        raise ConfigError("REGISTERED_RECORD_NOT_FOUND", record)
    row = matches[0]
    kinds = {"image": {"image_target", "trajectory_prompt"}, "preview": {"panel", "previs_prompt"},
             "storyboard": {"storyboard"}, "video": {"generation_segment"},
             "audio": {"soundscape", "voice_profile", "utterance", "sound_event", "edit_link", "bgm_cue"},
             "package": {"delivery_manifest"}}
    from production_records import check_planning_record
    check_planning_record(data, row["kind"], row["payload"], record)
    if row["kind"] not in kinds[kind]:
        raise ConfigError("COMPILE_KIND_MISMATCH", record)
    if kind == "video":
        from production_decisions import director_contract
        if director_contract(data):
            from production_resources import resolve_execution_model
            from production_video import validate_execution_reference
            from production_state import read
            active = state_override or read(root/data["state_file"])
            uid = row["source_locator"]["path"].split("/")[-1].split("-")[0]
            confirmed = resolve_execution_model(data,active.get("decisions",[]),active,workline,unit=uid)
            validate_execution_reference(row["payload"],confirmed)
    graph = build_graph(rows, data["production_project_id"], [], unit_segments=True)
    closure={record_key(row)}
    pending=list(closure)
    while pending:
        for dep in graph.get(pending.pop(),()):
            if dep not in closure:
                closure.add(dep)
                pending.append(dep)
    relevant=[r for r in rows if record_key(r) in closure]
    ids={r["id"] for r in relevant}
    blocking=[d for d in diagnostics if d.get("id") in ids and d["code"] in
              ("CROSS_WORKLINE_REFERENCE","UNRESOLVED_REFERENCE","STALE_REFERENCE","REFERENCE_ARTIFACT_MISMATCH","AMBIGUOUS_REFERENCE",
               "PANEL_STORYBOARD_DEPENDENCY_INVALID","PANEL_STORYBOARD_DEPENDENCY_MISSING")]
    if blocking:
        raise ConfigError("UNVERIFIED_PROJECT_REFERENCES",str(blocking))
    from production_state import read_script
    script_record=read_script(root,data)
    for source in relevant:
        for r,_ in _declared_refs(source):
            if is_script_ref(r,data["production_project_id"]) and (r["revision"]!=script_record["revision"] or r.get("sha256")!=script_record["sha256"]):
                raise ConfigError("STALE_REFERENCE",str(r))
    loc = row["source_locator"]
    path = inside(root, loc["path"])
    machine = inside(root, loc["record_path"])
    figure = image_figures(rows, workline).get((artifact, record)) if kind == "image" else None
    from functools import partial
    reviews = {}
    from production_state import read_json, script_path
    state = state_override if state_override is not None else read_json(root / data["state_file"])
    readings = registered_readings(root, data, state, rows, row["scope"]) if kind in ("audio", "package") else {}
    extract = partial(registered_prompt, readings=readings, rows=rows, root=root, reviews=reviews, project=data, state=state, current_job=current_job)
    prompt = extract(path.read_bytes().decode("utf-8"), row, figure)
    guards = [{"path": str(path), "sha256": row["version"]["sha256"]},
              {"path": str(machine), "sha256": row["record_sha256"]}]
    if kind == "storyboard":
        from production_project import source_view
        from production_validation import source_checks
        from production_records import AuditView
        unit = state.unit if isinstance(state, AuditView) else None
        scope = source_view(data, state, workline, script_record, "P11", unit)
        for check in source_checks(root, data, "P11", scope, rows, only_scene=row["payload"]["scene_id"]):
            diag = check.get("diagnostic", {})
            if diag.get("earliest_phase") == "P11" and check["status"] != "PASS":
                raise ConfigError(diag["code"], diag["detail"], diagnostic=diag)
    # Guard every registered source, not only the selected prompt, against overwrite.
    for a in state["artifacts"]:
        if a["workline"] != workline and workline not in shared_with(a):
            continue
        for field, sha in (("path","sha256"),("record_path","record_sha256")):
            guard = {"path": str(inside(root,a[field])), "sha256": a[sha]}
            if guard not in guards:
                guards.append(guard)
    script = script_path(root,data)
    guards.append({"path":str(script),"sha256":digest(script.read_bytes())})
    for file in (Path(config).resolve(), root / data["state_file"]):
        guards.append({"path": str(file), "sha256": digest(file.read_bytes())})
    source_list=[loc|row["version"]] + [r["source_locator"]|r["version"] for r in relevant if r is not row]
    result = {"prompt": prompt, "scope": row["scope"], "sources": source_list,
              "record_id": record, "kind": row["kind"]}
    if kind in ("video","storyboard","preview") and row["payload"].get("style_ref"):
        from production_project import reference_targets
        r=row["payload"]["style_ref"]
        matches,error=reference_targets(r,data["production_project_id"],rows)
        if error or len(matches)!=1 or matches[0]["kind"]!="style" or matches[0]["scope"]!=row["scope"]:
            raise ConfigError("STYLE_SOURCE_UNRESOLVED",str(r))
        style=matches[0]
        if r["revision"]!=style["version"]["revision"] or (r.get("sha256") and r["sha256"]!=style["version"]["sha256"]):
            raise ConfigError("STALE_STYLE_SOURCE",str(r))
        result["style_source"]=style["source_locator"]|style["version"]
        result["style_inheritance_status"]="RECORD_MATCHED"
    if row["kind"] == "previs_prompt":
        ref = row["payload"]["segment_ref"]
        video, _ = compile_registered("video", config, workline, ref["artifact_id"], ref["record_id"],
                                      state_override=state)
        proof = video["p12_contract"]["previs_evidence"]
        if proof[ref["record_id"]].get("record") != row["id"]:
            raise ConfigError("P12_PREVIS_REQUIRED", record)
        result["previs_evidence"] = proof
    if row["kind"] == "panel":
        from production_preview import registered_grid
        result["panel_delivery"] = registered_grid(root, data, state, rows, row)
        if "production" in result["panel_delivery"]:
            selected = {pid for k in ("production", "story_deduction")
                        for sheet in result["panel_delivery"][k] for pid in sheet["panels"]}
            for issue in diagnostics:
                if issue.get("id") in selected and issue["code"].startswith("PANEL_STORYBOARD_DEPENDENCY"):
                    raise ConfigError(issue["code"], str(issue["id"]), diagnostic=issue)
    if kind == "storyboard":
        from production_validation import board_plan
        result["entries"] = board_plan(data,state,rows,row)[1]["entries"]
    if kind == "video":
        result.update(registered_video_payload(row,rows,data,prompt, diagnostics,
                                               decisions=state.get("decisions", []), state=state))
        from production_video import validate_registered_delivery
        result["p12_contract"] = validate_registered_delivery(
            root, data, state, workline, row, prompt, rows, script_record.get("content"),
            board_context=result.pop("board_context"), final=not draft_video)
        if row["payload"].get("director_segment_ref"):
            result["execution_seams"] = registered_seams(data, root, state, rows, row["scope"], diagnostics,
                                                         script_record.get("content"), row, result["p12_contract"])
    if kind == "audio":
        from production_audio import validate_audio_sources, seam_audio
        p13_rows = [r for r in rows if r.get("kind") in
                    {"soundscape", "voice_profile", "utterance", "sound_event", "edit_link", "bgm_cue"}]
        audio_payload = {"schema_version": 1, "scope": row["scope"], "records": p13_rows}
        audio_check = validate_audio_sources(audio_payload, rows, diagnostics)
        if audio_check["status"] == "ERROR":
            raise ConfigError("AUDIO_SOURCE_INVALID", "; ".join(
                "%s@%s: %s" % (d.get("code"), d.get("location", ""), d.get("detail", ""))
                for d in audio_check["diagnostics"]))
        result["audio_validation"] = audio_check
        seams = registered_seams(data, root, state, rows, row["scope"], diagnostics, script_record.get("content"))
        result["execution_seams"] = seam_audio(seams, rows)
        if record in readings:
            result["reading_evidence"] = readings[record]["evidence"]
    if kind == "package":
        from production_project import reference_targets,is_script_ref
        from production_state import read_script
        import json
        script=read_script(root,data)
        resolved=[]
        target_by_ref={}
        for r in row["payload"]["artifact_refs"]:
            if is_script_ref(r,data["production_project_id"]):
                if r["revision"]!=script["revision"] or r.get("sha256")!=script["sha256"]:
                    raise ConfigError("STALE_REFERENCE",str(r))
                resolved.append({"artifact_id":"script-input","record_id":"SCRIPT","revision":script["revision"],"sha256":script["sha256"],"path":script["path"]})
                continue
            matches,error=reference_targets(r,data["production_project_id"],rows)
            if error or len(matches)!=1:
                raise ConfigError(error or "REFERENCE_NOT_UNIQUE",str(r))
            target=matches[0]
            target_by_ref[json.dumps(r,sort_keys=True,ensure_ascii=False)]=target
            resolved.append(target["source_locator"]|target["version"])
        for source in resolved:
            if source not in result["sources"]:
                result["sources"].append(source)
        result["coverage"]={"referenced":len(resolved),"covered":len(row["payload"]["coverage"]["target_map"]),"declared":row["payload"]["coverage"]}
        # R-01 package half: recompute the actual coverage/manifest gate from the
        # registered record through the one package validator. The delivery
        # manifest is a flat ref list; normalize it into validate_package's
        # explicit target/batch/source view without inventing target statuses.
        from production_package import registered_coverage, registered_text, require_valid_package, validate_package
        audit = registered_coverage(row, rows, data["scope"]["enabled_phases"], closure)
        result["coverage"]["registered"] = audit
        figures = image_figures(rows, workline)
        import json as _json
        expected=row["payload"]["coverage"]["expected_target_ids"]
        mapping=row["payload"]["coverage"]["target_map"]
        grouped={}
        for target_id in expected:
            for ref in mapping.get(target_id, []):
                key=_json.dumps(ref,sort_keys=True,ensure_ascii=False)
                slot=grouped.setdefault(key,{"ref":ref,"targets":[],"text":None})
                if target_id not in slot["targets"]:
                    slot["targets"].append(target_id)
                if slot["text"] is None:
                    if is_script_ref(ref,data["production_project_id"]):
                        slot["text"]=script.get("content") or ""
                    else:
                        target=target_by_ref.get(key)
                        if target is not None:
                            path=inside(root,target["source_locator"]["path"])
                            number = figures.get((ref["artifact_id"], target["id"])) if (
                                target["kind"] in ("image_target", "trajectory_prompt") and target["scope"] == row["scope"]) else None
                            slot["text"] = registered_text(path.read_bytes().decode("utf-8"), target, number,
                                                           extract, locator_text)
        catalog=[]
        for key,slot in grouped.items():
            ref=slot["ref"]
            if is_script_ref(ref,data["production_project_id"]):
                catalog.append({"scope":ref["scope"],"artifact_id":ref["artifact_id"],
                                "revision":ref["revision"],"record_id":ref.get("record_id"),
                                "sha256":ref.get("sha256",script["sha256"]),
                                "kind":"script_input","payload":{"kind":"script_input"},
                                "access":{"shared":False}})
                continue
            target=target_by_ref.get(key)
            if target is None:
                continue
            catalog.append({"scope":ref["scope"],"artifact_id":ref["artifact_id"],
                            "revision":ref["revision"],"record_id":ref.get("record_id"),
                            "sha256":target["version"]["sha256"],"kind":target["kind"],
                            "payload":target["payload"],"access":target.get("access",{})})
        # The manifest target order is not an independent source of scene order.
        source = next((r for r in rows if r["kind"] == "storyboard" and r["scope"] == row["scope"]
                       and any(e["kind"] == "storyboard" and e["record_id"] == r["id"] for e in catalog)), None)
        if source and any(e["kind"] == "generation_segment" and
                          str(e["payload"].get("plan_revision")).startswith("exec-") for e in catalog):
            from production_validation import board_plan
            sources, actual = board_plan(data, state, rows, source, execution=True)
            order = {s["id"]: i for i,s in enumerate(sources)}
            if ({e["record_id"] for e in catalog if e["kind"] == "storyboard"} != set(order)
                    or {e["record_id"] for e in catalog if e["kind"] == "generation_segment"} != set(actual["segments"])):
                raise ConfigError("BOUNDARY_PLAN_MISMATCH", "交付缺少同版场稿或执行段")
            catalog.sort(key=lambda e: order.get(e["record_id"], len(order)))
        package_input={"schema_version":1,"scope":row["scope"],"source_catalog":catalog,
                       "expected_targets":[{"id":target_id,"status":"planned"} for target_id in expected],
                       "ordered_batches":[{"id":"registered-delivery","target_ids":expected,
                                           "artifact_refs":[{"covers_target_ids":slot["targets"],"ref":slot["ref"],
                                                             "shared":slot["ref"].get("shared", False),
                                                             "execution_text":slot["text"]}
                                                            for slot in grouped.values()]}]}
        # Preserve absent vs explicitly malformed evidence. Only the package
        # validator can resolve ordered endpoints against this source catalog.
        if "continuity_review" in row["payload"]:
            package_input["continuity_review"] = row["payload"]["continuity_review"]
        package_validation=validate_package(package_input)
        result["package_validation"]=package_validation
        require_valid_package(package_validation, units=row["payload"]["unit_ids"])
        from production_package import delivery_navigation
        result["coverage"]["navigation"] = delivery_navigation(prompt, row, audit, rows)
        # Package expansion previews one view. Acceptance independently checks all enabled units.
        from production_project import source_view
        from production_validation import source_checks
        from production_records import AuditView
        unit = state.unit if isinstance(state, AuditView) else None
        source = source_view(data, state, workline, script, "P14", unit)
        result["coverage"]["source_checks"] = source_checks(root, data, "P14", source, rows)
        if package_validation["diagnostics"]:
            result["diagnostics"]=list(package_validation["diagnostics"])
        if row["payload"]["unverified_items"]:
            result.setdefault("diagnostics",[]).append({"code":"DELIVERY_ITEMS_UNVERIFIED","severity":"warning","detail":row["payload"]["unverified_items"]})
        result.update(acceptance_status="NOT_ACCEPTED",semantic_status="NEEDS_REVIEW",media_readiness="NOT_APPLICABLE")

    if reviews:
        result["image_body_reviews"] = list(reviews.values())
    return result, guards


def offline_files(path, wl, state, rows, selected):
    """Build only selected frozen execution blocks, with explicit local dependencies."""
    import re
    commands = {"image_target": "image", "trajectory_prompt": "image", "generation_segment": "video", "previs_prompt": "preview",
                "panel": "preview", "utterance": "audio", "bgm_cue": "audio", "storyboard": "storyboard"}
    by_id = {r["id"]: r for r in rows}
    if len(set(selected)) != len(selected):
        raise ConfigError("DUPLICATE_EXPORT", str(selected))
    figures = image_figures(rows, wl)
    names = {key: f"{n:04d}.txt" for n, key in enumerate(selected, 1)}
    files, index = {}, ["# 交付索引", ""]
    for key in selected:
        row = by_id.get(key)
        if (not row or row["kind"] not in commands or not row["source_locator"]["locator"]["block"]
                or not re.fullmatch(r"[A-Za-z0-9_.-]+", key)):
            raise ConfigError("EXPORT_BLOCK_REQUIRED", key)
        artifact = row["source_locator"]["artifact_id"]
        result, _ = compile_registered(commands[row["kind"]], path, wl, artifact, key, state_override=state)
        text = result["prompt"]
        if not text.strip() or re.search(r"\]\(|file://|<!--|N2D-RECORD|机检回执|预算报账|锁台账", text):
            raise ConfigError("EXPORT_UNSAFE_BLOCK", key)
        deps = []
        for source in result["sources"]:
            other = source["record_id"]
            if other == key or other not in by_id:
                continue
            dep = by_id[other]
            if dep["kind"] not in ("image_target", "trajectory_prompt", "generation_segment", "utterance", "previs_prompt", "panel"):
                continue
            if other not in names:
                raise ConfigError("EXPORT_DEPENDENCY_REQUIRED", key + " → " + other)
            deps.append(f"[{other}]({names[other]})")
        label = ("图" + str(figures[artifact, key]) + " ") if (artifact, key) in figures else ""
        files[names[key]] = text
        index.append(f"- {label}[{key}]({names[key]})" + (" · 引用 " + "、".join(deps) if deps else ""))
    return {**files, "交付索引.md": "\n".join(index) + "\n"}


def verify_offline(folder, files):
    import re
    if set(p.name for p in folder.iterdir()) != set(files):
        raise ConfigError("EXPORT_CONTENT_MISMATCH", str(folder))
    for name, text in files.items():
        item = folder / name
        if item.is_symlink() or not item.is_file() or item.read_bytes() != text.encode("utf-8"):
            raise ConfigError("EXPORT_BROKEN_LINK", name)
    links = re.findall(r"\]\(([^)]+)\)", (folder / "交付索引.md").read_text(encoding="utf-8"))
    if set(links) != set(files) - {"交付索引.md"}:
        raise ConfigError("EXPORT_BROKEN_LINK", str(links))
    for name in links:
        if (folder / name).read_bytes() != files[name].encode("utf-8"):
            raise ConfigError("EXPORT_BROKEN_LINK", name)


def publish_offline(target, files, recheck):
    import tempfile
    from pathlib import Path
    with tempfile.TemporaryDirectory(dir=target.parent) as temp:
        staged, old = Path(temp) / "bundle", Path(temp) / "previous"
        staged.mkdir()
        for name, text in files.items():
            (staged / name).write_bytes(text.encode("utf-8"))
        verify_offline(staged, files)
        recheck()
        if target.exists():
            target.rename(old)
        try:
            staged.rename(target)
        except OSError:
            if old.exists():
                old.rename(target)
            raise


def batch_compile_view(config, wl, artifact, record, batch_id):
    """Formal batch output can only consume a registered root in a production grant."""
    from production_state import load_config, checked_state, read_json
    from production_decisions import batch_history
    from production_validation import bound_batch, batch_inputs, batch_status, check_selection
    from production_project import _unit_of
    data, root = load_config(config)
    state = checked_state(data, read_json(root / data["state_file"]))
    grants, _ = batch_history(state)
    if not grants and batch_id is None and not any(d["key"] == "batch_scope" for d in state.get("decisions", [])):
        return None
    grant = grants.get(batch_id)
    if not grant or grant["scope"]["workline"] != wl or grant["value"]["purpose"] != "produce":
        raise ConfigError("BATCH_AUTHORIZATION_REQUIRED", str(batch_id))
    from production_project import record_key
    selection = bound_batch(config, grant)
    rows = [r for r in selection.rows if r["id"] == record and r["scope"]["workline"] == wl
            and r["source_locator"]["artifact_id"] == artifact and record_key(r) in selection.roots
            and r["source_locator"]["record_path"].startswith(f'records/{wl}/{grant["scope"]["phase"]}/')]
    from production_contract import definitions, outputs_for
    tid = grant["value"]["task"]
    _, kinds = definitions([grant["scope"]["phase"]])[tid]
    if len(rows) != 1 or not list(outputs_for(tid, kinds, rows, {})):
        raise ConfigError("BATCH_RECORD_OUTSIDE_SCOPE", record)
    verified, _ = batch_status(config, state)
    batch_inputs(state, selection, verified)
    failures = [c for c in check_selection(config, selection)["checks"]
                if c["id"].startswith("INPUT_") and c["status"] != "PASS"]
    if failures or selection.issues:
        raise ConfigError("BATCH_GATE_FAILED", str(failures[:2] or selection.issues))
    uid = _unit_of(rows[0], selection.report["roster"]["units"])
    return selection.views[uid or next(iter(selection.views))]
