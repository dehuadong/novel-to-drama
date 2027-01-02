"""Production-only configured checks and prompt validation."""
from production_state import unit_basis
import re
PROMPT_OUTPUTS = {"P10": "visual_asset_prompt_library", "P11": "storyboard", "P12": "shot_prompt_library", "P13": "audio_editing_plan", "P14": "production_prompt_package"}
def paired_registration_checks(root, project, state, phase, workline, manifest_path, ids):
    """Compare explicitly selected deliveries only. Never infer a second registry."""
    from production_state import ConfigError, inside, read_json
    manifest = read_json(inside(root, manifest_path))
    if manifest.get("project_id") != project:
        raise ConfigError("MANIFEST_SCOPE_MISMATCH", manifest_path)
    catalog = read_json(inside(root, manifest.get("artifact_manifest")))
    if catalog.get("project_id", project) != project:
        raise ConfigError("MANIFEST_SCOPE_MISMATCH", manifest_path)
    entries = catalog.get("artifacts")
    if not isinstance(entries, list) or not all(isinstance(a, dict) for a in entries):
        raise ConfigError("INVALID_ARTIFACT_MANIFEST", manifest_path)
    checks = []
    for key in dict.fromkeys(ids):
        published = [a for a in entries if a.get("artifact_id") == key]
        indexed = [a for a in state.get("artifacts", []) if a.get("artifact_id") == key
                   and a.get("workline") == workline]
        issues = []
        if len(published) != 1:
            issues.append("MANIFEST_MISSING" if not published else "MANIFEST_DUPLICATE")
        if len(indexed) != 1:
            issues.append("STATE_MISSING" if not indexed else "STATE_DUPLICATE")
        if not issues:
            delivery, source = published[0], indexed[0]
            if delivery.get("workline", workline) != workline or delivery.get("phase_anchor") != "N2D-" + phase:
                issues.append("SCOPE_MISMATCH")
            if not source.get("kind"):
                issues.append("MISSING_KIND")
            if not delivery.get("version") or not source.get("revision"):
                issues.append("MISSING_VERSION")
            # Delivery version and file revision are independent identities.
            for field in ("phase_anchor", "artifact_type", "version", "status"):
                if not delivery.get(field) or (field in source and source[field] != delivery[field]):
                    issues.append("MISMATCH_" + field.upper())
            path = inside(root, source.get("path"))
            if path != inside(root, delivery.get("path")):
                issues.append("PATH_MISMATCH")
            if not path.is_file() or not path.stat().st_size:
                issues.append("SOURCE_MISSING")
        checks.append({"id": "PAIRED_REGISTRATION", "artifact_id": key,
                       "status": "FAIL" if issues else "PASS", "issues": issues})
    return checks



def image_basis(root, workline, state, unit, scene, rows, readiness, data):
    """Only share the pure image-body gate, never scope, decisions or acceptance."""
    from audit_contract import replay_requests, safe, snapshot, SHARED
    from production_contract import definitions
    from production_state import _snapshot
    if not unit or readiness["missing"] or readiness["unconfirmed_spec"]:
        return None
    try:
        ledger = snapshot(safe(root, f"交付/{workline}/分集登记/{unit}.md"))
        common = snapshot(safe(root, f"交付/{workline}/{SHARED}"))
        if not ledger or not common or unit in common:
            return None
        jobs = replay_requests(ledger, definitions(["P10"]), facts=unit_basis(state, workline, unit, ledger))
        from slice_context import assemble
        conditions = []
        for (task, _), job in jobs.items():
            if task not in ("N2D-P10-T03", "N2D-P10-T04", "N2D-P10-T05"):
                continue
            methods, _, _ = assemble(task, job.get("context", {}), data, state, workline, unit)
            conditions.append([task, methods, {k:v for k,v in job.items() if k not in ("budget", "review")}])
    except (OSError, ValueError):
        return None
    if not any(task == "N2D-P10-T05" for task, _, _ in conditions):
        return None
    grants = [d for d in state["decisions"] if d["scope"].get("phase", "P10") == "P10"
              and d["scope"].get("unit", unit) == unit and d["scope"].get("unit_id", unit) == unit]
    return _snapshot([workline, scene, conditions, grants, readiness["confirmed_spec"], rows])


def visual_release_checks(root, workline, rows, readiness, *, cache=None, basis=None, unit=None):
    """Check the actual same-line style and each image block without rebuilding the index."""
    from production_compile import image_figures, registered_prompt
    from production_records import confirmed_style_medium, digest
    from production_state import ConfigError, inside
    local = [r for r in rows if r["scope"]["workline"] == workline]
    styles = [r for r in local if r["kind"] == "style"]
    targets = [r for r in local if r["kind"] == "image_target"]
    checks = []
    spec = readiness["confirmed_spec"]
    if styles or targets:
        check = {"id": "P10_STYLE_MEDIUM", "status": "PASS"}
        try:
            if len(styles) != 1:
                raise ConfigError("STYLE_SOURCE_UNRESOLVED", str(len(styles)))
            check["source"] = styles[0]["source_locator"]
            actual = confirmed_style_medium(styles[0]["payload"])
            check["medium"] = actual
            if "medium" not in spec or "aspect_ratio" not in spec:
                check.update(status="UNVERIFIED", diagnostic={"code": "USER_DECISION_RECORD_REQUIRED",
                            "detail": ", ".join(readiness["unconfirmed_spec"])})
            elif actual != spec["medium"]:
                raise ConfigError("STYLE_MEDIUM_MISMATCH", f'{actual} != {spec["medium"]}')
            elif actual == "hybrid" and "hybrid_roles" in spec:
                roles = styles[0]["payload"]["style_ref"]["hybrid_roles"]
                if roles != spec["hybrid_roles"]:
                    raise ConfigError("STYLE_HYBRID_MISMATCH", "hybrid_roles differ from the confirmed scope")
        except ConfigError as exc:
            check.update(status="FAIL", diagnostic={"code": exc.code, "detail": str(exc),
                         "gate_id": check["id"], "field": "style_ref", "limit": spec.get("medium"),
                         "actual": check.get("medium"), "evidence": check.get("source"),
                         "reason": exc.code, "requirement_source": "N2D-STYLE-FIT",
                         "responsible_owner": "N2D-P10-T02", "required_method": "N2D-STYLE-FIT"})
        checks.append(check)

    figures = image_figures(local, workline)
    sources = {}
    for row in targets:
        loc = row["source_locator"]
        figure = figures.get((loc["artifact_id"], row["id"]))
        key = basis, loc["artifact_id"], row["id"], figure
        if basis and cache is not None and key in cache:
            owner, original = cache[key]
            checks.append(dict(original, reused_from=owner))
            continue
        check = {"id": "P10_IMAGE_PROMPT", "version": row["version"], "record_id": row["id"], "figure_number": figure,
                 "source": loc, "status": "PASS"}
        try:
            if loc["path"] not in sources:
                raw = inside(root, loc["path"]).read_bytes()
                if digest(raw) != row["version"]["sha256"]:
                    raise ConfigError("STALE_REFERENCE", loc["path"])
                sources[loc["path"]] = raw.decode("utf-8")
            reviews = {}
            registered_prompt(sources[loc["path"]], row, figure, rows=rows, root=root, reviews=reviews)
            check["image_body_reviews"] = list(reviews.values())
        except ConfigError as exc:
            if exc.code == "IMAGE_BODY_INVALID":
                from production_gate_contract import error_diagnostic
                check.update(status="FAIL", diagnostic=error_diagnostic("compile.image", exc, {}))
            else:
                check.update(status="FAIL", diagnostic={"code": exc.code, "detail": str(exc),
                             "gate_id": check["id"], "field": "image_target.locator", "actual": loc["locator"],
                             "limit": {"figure_number": figure, "min_block": 1},
                             "reason": exc.code, "requirement_source": "N2D-P10-FIGURE-REGISTER",
                             "evidence": loc, "responsible_owner": "visual-asset-prompt-design",
                             "required_method": "N2D-P10-M07"})
        if basis and cache is not None:
            cache[key] = unit, check
        checks.append(check)
    return checks


def video_release_checks(config_path, data, workline, phase, *, state=None):
    """Recompute the P12 model/capacity gate from actual registered segments."""
    if int(phase[1:]) < 12 or "P12" not in data["scope"]["enabled_phases"]:
        return []
    from production_state import ConfigError
    checks = []
    reference = data.get("production_spec", {}).get("video_model")
    from production_decisions import director_contract
    if director_contract(data):
        from production_resources import resolve_execution_model
        from production_project import records
        from production_state import read
        from pathlib import Path
        state = state or read(Path(config_path).parent / data["state_file"])
        _, _, inventory_rows, _ = records(config_path, workline, state_override=state)
        units = {uid for row in inventory_rows if row["kind"]=="inventory" and row["scope"]["workline"]==workline
                 for uid in row["payload"]["unit_ids"]}
        for uid in sorted(units) or [None]:
            try:
                model = resolve_execution_model(data,state.get("decisions",[]),state,workline,unit=uid)
                checks.append(dict(id="VIDEO_MODEL_CONFIRMED",unit=uid,status="PASS",video_model=model["video_model"]))
            except ConfigError as exc:
                checks.append(dict(id="VIDEO_MODEL_CONFIRMED",unit=uid,status="FAIL",
                                   diagnostic=dict(code=exc.code,detail=str(exc),**exc.diagnostic)))
    elif not isinstance(reference, dict):
        checks.append({"id": "VIDEO_MODEL_CONFIRMED", "status": "FAIL",
                       "diagnostic": {"code": "VIDEO_MODEL_CONFIRMATION_REQUIRED",
                                      "detail": "production_spec.video_model must record user confirmation or an explicit default execution path"}})
    else:
        from production_resources import resolve_execution_model
        try:
            selection = resolve_execution_model(data, (state or {}).get("decisions", []), state, workline)
        except ConfigError as exc:
            checks.append({"id": "VIDEO_MODEL_CONFIRMED", "status": "FAIL",
                           "diagnostic": {"code": exc.code, "detail": str(exc), **exc.diagnostic}})
        else:
            checks.append({"id": "VIDEO_MODEL_CONFIRMED",
                           "status": "PASS" if selection["status"] == "registered" else "FAIL",
                           "model_key": selection["key"], "model_status": selection["status"],
                           "sources": selection["sources"]})
    from production_project import records as read_records
    from production_compile import compile_registered
    if director_contract(data):
        rows = inventory_rows
    else:
        _, _, rows, _ = read_records(config_path, workline, state_override=state)
    segments = [r for r in rows if r["kind"] == "generation_segment"
                and r["scope"].get("workline") == workline]
    from production_records import plan_boards
    expected, actual = {}, {}
    for board in rows:
        if board["kind"] != "storyboard" or board["scope"].get("workline") != workline:
            continue
        try:
            unit, sources = plan_boards(rows, board["scope"], board["payload"]["scene_id"])
            if sources[0]["id"] == board["id"]:
                expected[unit] = list(board_plan(data, state or {}, rows, board, execution=True)[1]["segments"])
        except ConfigError as exc:
            checks.append(dict(id="BOARD-PLAN", status="FAIL", diagnostic=dict(code=exc.code, detail=str(exc))))
    for row in segments:
        unit = row["source_locator"]["path"].split("/")[-1].split("-")[0]
        actual.setdefault(unit, []).append(row["id"])
    if actual != expected:
        checks.append(dict(id="BOARD-PLAN", status="FAIL", diagnostic=dict(
            code="BOARD_PLAN_MISMATCH", field="segment_order", actual=actual, limit=expected,
            detail="按单元核完整段序，补齐后复验相邻段")))
    if not segments:
        checks.append({"id": "VIDEO_CAPACITY", "status": "UNVERIFIED",
                       "diagnostic": {"code": "NO_GENERATION_SEGMENTS",
                                      "detail": "no registered P12 generation_segment to evaluate"}})
    for row in segments:
        try:
            result, _ = compile_registered("video", config_path, workline,
                                            row["source_locator"]["artifact_id"], row["id"],
                                            state_override=state)
        except (ConfigError, ValueError, KeyError, TypeError) as exc:
            if getattr(exc, "code", "").startswith("P12_PREVIS_"):
                from production_gate_contract import error_diagnostic
                checks.append(dict(id="PREVIS-FEED", record_id=row["id"], status="FAIL",
                                   diagnostic=error_diagnostic("video-check", exc, data)))
                continue
            if getattr(exc, "code", "").startswith(("P12_REFERENCE_", "P12_WIRING_", "P12_WHITE_BLOCK_", "P12_UNVERIFIED_MOUNT")):
                from production_gate_contract import error_diagnostic
                checks.append(dict(id="P12-REFERENCE", record_id=row["id"],
                                   status="UNVERIFIED" if exc.code.endswith("UNASSESSED") else "FAIL",
                                   diagnostic=error_diagnostic("video-check", exc, data)))
                continue
            if getattr(exc, "code", "") in ("P12_PANEL_FEED_INVALID", "PANEL_DELIVERY_INVALID", "BOARD_SCOPE_PENDING"):
                from production_gate_contract import error_diagnostic
                checks.append(dict(id="P12-PANEL-FEED", record_id=row["id"],
                                   status="UNVERIFIED" if exc.code == "BOARD_SCOPE_PENDING" else "FAIL",
                                   diagnostic=error_diagnostic("video-check", exc, data)))
                continue
            checks.append({"id": "VIDEO_CAPACITY", "status": "FAIL", "record_id": row["id"],
                           "diagnostic": {"code": getattr(exc, "code", "VIDEO_CAPACITY_FAILED"),
                                          "detail": str(exc)},
                           **({"capacity_match": exc.capacity_match}
                              if getattr(exc, "capacity_match", None) is not None else {})})
        else:
            checks.append(dict(id="PREVIS-FEED", record_id=row["id"], status="PASS",
                               evidence=result["p12_contract"]["previs_evidence"][row["id"]]))
            checks.append(dict(id="P12-PANEL-FEED", record_id=row["id"], status="PASS",
                               evidence=result["p12_contract"]["panel_feed"]))
            checks.append(dict(id="P12-REFERENCE", record_id=row["id"], status="PASS",
                               evidence=result["p12_contract"]["reference_usage"]))
            capacity = result.get("capacity_match", {})
            checks.append({"id": "VIDEO_CAPACITY",
                           "status": "PASS" if capacity.get("status") == "satisfied" else "FAIL",
                           "record_id": row["id"], "capacity_match": capacity})
    return checks


def audio_release_checks(config_path, data, workline, phase, *, state=None):
    """Recompute P13 audio/source gates from actual registered records."""
    if int(phase[1:]) < 13 or "P13" not in data["scope"]["enabled_phases"]:
        return []
    from production_project import records as read_records
    from production_audio import validate_audio_sources
    _, root, rows, diagnostics = read_records(config_path, workline, state_override=state)
    kinds = {"soundscape", "voice_profile", "utterance", "sound_event", "edit_link", "bgm_cue"}
    audio_rows = [row for row in rows if row.get("kind") in kinds]
    if not audio_rows:
        return [{"id": "P13_AUDIO_SOURCES", "status": "UNVERIFIED",
                 "diagnostic": {"code": "NO_AUDIO_RECORDS",
                                "detail": "no registered P13 audio records to recompute"}}]
    payload = {"schema_version": 1,
               "scope": {"project": data["production_project_id"], "workline": workline},
               "records": audio_rows}
    from production_compile import registered_readings
    from production_state import ConfigError
    try:
        readings = registered_readings(root, data, state, rows, payload["scope"])
    except ConfigError as exc:
        if exc.code == "AUDIO_SOURCE_INVALID":
            return [dict(id="P13_AUDIO_SOURCES", status="FAIL", diagnostic=exc.diagnostic)]
        if exc.code != "P13_UTTERANCE_BODY_INVALID":
            raise
        return [dict(id="P13-UTTERANCE-BODY", status="FAIL", diagnostic=exc.diagnostic)]
    result = validate_audio_sources(payload, rows, diagnostics)
    if result["status"] == "OK":
        return [{"id": "P13_AUDIO_SOURCES", "status": "PASS",
                 "readings": {k:v["evidence"] for k,v in readings.items()},
                 "coverage": result.get("coverage", {})}]
    errors = [item for item in result["diagnostics"]
              if item.get("severity", "error") == "error"]
    if errors:
        first = errors[0]
        return [{"id": "P13_AUDIO_SOURCES", "status": "FAIL",
                 "diagnostic": {"code": "AUDIO_SOURCE_INVALID",
                                "detail": str(first.get("code")) + ": " + str(first.get("detail", "")),
                                "errors": [{"code": item.get("code"), "detail": item.get("detail")}
                                           for item in errors[:12]]}}]
    return [{"id": "P13_AUDIO_SOURCES", "status": "UNVERIFIED",
             "diagnostic": {"code": "AUDIO_SOURCE_UNVERIFIED",
                            "detail": "registered P13 audio sources produced warnings only",
                            "warnings": [{"code": item.get("code"), "detail": item.get("detail")}
                                         for item in result["diagnostics"][:12]]}}]


def package_release_checks(config_path, data, workline, phase, *, state=None):
    """Recompute P14 delivery package gates from each registered manifest."""
    if int(phase[1:]) < 14 or "P14" not in data["scope"]["enabled_phases"]:
        return []
    from production_project import records as read_records
    from production_compile import compile_registered
    _, _, rows, _ = read_records(config_path, workline, state_override=state)
    manifests = [row for row in rows if row.get("kind") == "delivery_manifest"
                 and row.get("scope", {}).get("workline") == workline]
    if not manifests:
        return [{"id": "P14_DELIVERY_PACKAGE", "status": "UNVERIFIED",
                 "diagnostic": {"code": "NO_DELIVERY_MANIFESTS",
                                "detail": "no registered P14 delivery_manifest to recompute"}}]
    checks = []
    for row in manifests:
        try:
            result, _ = compile_registered("package", config_path, workline,
                                           row["source_locator"]["artifact_id"], row["id"],
                                           state_override=state)
        except (ValueError, KeyError, TypeError) as exc:
            from production_gate_contract import enrich_envelope
            diagnostic = {"code": getattr(exc, "code", "PACKAGE_STRUCTURE_INVALID"),
                          "detail": str(exc), **getattr(exc, "diagnostic", {})}
            enrich_envelope([diagnostic])
            checks.append({"id": "P14_DELIVERY_PACKAGE", "status": "FAIL", "record_id": row["id"],
                           "diagnostic": diagnostic})
            continue
        diagnostics = result.get("diagnostics", [])
        if diagnostics:
            checks.append({"id": "P14_DELIVERY_PACKAGE", "status": "UNVERIFIED", "record_id": row["id"],
                           "diagnostic": {"code": "PACKAGE_GATE_UNVERIFIED",
                                          "detail": "; ".join(str(item.get("code")) for item in diagnostics[:12])}})
        else:
            validation = result.get("package_validation", {})
            checks.append({"id": "P14_DELIVERY_PACKAGE",
                           "status": "PASS" if validation.get("status") == "OK" else "UNVERIFIED",
                           "record_id": row["id"], "coverage": validation.get("coverage", {}),
                           "navigation": result["coverage"]["navigation"],
                           "registered": result.get("coverage", {}).get("registered", {})})
    return checks


_STORYBOARD_SELECTION_KINDS = ("production", "story_deduction", "manual_previs", "line_art", "action_previs")
_STORYBOARD_BASES = ("user_confirmed", "user_delegated")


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


def read_storyboard_body(root, data, state, rows, board, source, *, current_job=None, execution_plan=None):
    from production_storyboard import storyboard_body
    from production_records import digest
    from production_state import ConfigError
    if digest(source.encode("utf-8")) != board["version"]["sha256"]:
        raise ConfigError("STALE_REFERENCE", board["source_locator"]["path"])
    from audit_contract import storyboard_returns
    returned = storyboard_returns(root, data, state, rows, board, current_job=current_job)
    bodies = {}
    prompt = storyboard_body(source, board, returns=returned, bodies=bodies)
    from production_state import inside
    from production_storyboard import verify_plan_text, verify_entry_text
    boards, plan = board_plan(data, state, rows, board)
    for other in boards:
        if other["id"] == board["id"]:
            continue
        text = inside(root, other["source_locator"]["path"]).read_bytes().decode("utf-8")
        storyboard_body(text, other, returns=storyboard_returns(root, data, state, rows, other), bodies=bodies)
    require_entries(plan)
    verify_entry_text(plan["entries"], bodies)
    verify_plan_text(boards, plan, bodies)
    if execution_plan is not None:
        verify_plan_text(boards, execution_plan, bodies)
    return prompt


def require_entries(plan):
    from production_state import ConfigError
    missing = [e for e in plan["entries"] if e["action"] != "reuse"]
    if missing:
        raise ConfigError("WHITE_BLOCK_REQUIRED", str(missing), diagnostic=dict(
            field="ordered_shots" if plan.get("source_only") else "segment_plan.spans", evidence=missing, actual="missing", limit="同版入口图号"))


def require_director_inputs(boards, rows, unit):
    from production_state import ConfigError
    first = boards[0]
    revision = first.get("verified_director_revision")
    if not revision or revision != first["payload"].get("director_revision"):
        raise ConfigError("BOARD_PLAN_UNKNOWN", f"{unit} 需同版已验收 N2D-P11-T06")
    from production_video import _speaker_identities
    voices = _speaker_identities([r for r in rows if r["scope"] == first["scope"]])
    known = set().union(*voices.values())
    for board in boards:
        for shot in board["payload"]["ordered_shots"]:
            for utterance in shot["speech"]:
                speaker = utterance.get("speaker_id") or utterance.get("speaker")
                required = {speaker} if speaker else board.get("director_speakers",{}).get(shot["shot_id"])
                if not required or not set(required) <= known:
                    raise ConfigError("BOARD_PLAN_UNKNOWN", f'{shot["shot_id"]} 缺 N2D-P13-T01 同版声线')


def board_plan(data, state, rows, board, *, execution=False):
    from production_records import match_entries, plan_boards
    from production_resources import model_capability
    from production_storyboard import director_sources, segment_plan
    from production_state import ConfigError
    unit, boards = plan_boards(rows, board["scope"], board["payload"]["scene_id"])
    from production_decisions import director_contract
    for row in boards:
        payload = row["payload"]
        if ("planning_contract" in payload and not director_contract(data)) or (
                director_contract(data) and "segment_plan" in payload):
            raise ConfigError("BOARD_PLAN_MISMATCH", "工作线契约与场稿版本不一致")
    legacy = all("segment_plan" in r["payload"] for r in boards)
    if any("segment_plan" in r["payload"] for r in boards) and any("source_intents" in r["payload"] for r in boards):
        raise ConfigError("BOARD_PLAN_MISMATCH", "场稿同时声明历史计划和新源镜")
    if not legacy:
        source = director_sources(boards)
        if not execution:
            source["entries"] = match_entries(rows, boards, source, unit)
            return boards, source
    reference = data.get("production_spec", {}).get("video_model") or {}
    model = reference.get("model_key") or board["payload"].get("model_key")
    videos = [r for r in rows if r["kind"] == "generation_segment" and r["scope"] == board["scope"]
              and r["source_locator"]["path"].endswith("/"+unit+"-video.md")] if execution else []
    if director_contract(data):
        from production_resources import resolve_execution_model
        from production_video import verified_execution
        selection = resolve_execution_model(data,state.get("decisions",[]),state,board["scope"]["workline"],unit=unit)
        require_director_inputs(boards,rows,unit)
        plan = verified_execution(boards,unit,selection,videos)
    elif any("director_segment_ref" in r["payload"] for r in videos):
        raise ConfigError("BOARD_PLAN_MISMATCH","新版执行记录不能走旧版读法")
    elif not legacy or any(str(r["payload"].get("plan_revision")).startswith("exec-") for r in videos):
        from production_video import execution_plan
        from production_resources import resolve_execution_model
        model = resolve_execution_model(data, state.get("decisions", []), state, board["scope"]["workline"])["key"]
        limit = (model_capability(model) or {}).get("max_duration_seconds")
        plan = execution_plan(boards, videos, model, limit and limit*1000, state.get("decisions", []), unit)
    else:
        limit = (model_capability(model) or {}).get("max_duration_seconds")
        plan = segment_plan(boards, limit and limit*1000, decisions=state.get("decisions", []), unit=unit)
    plan["entries"] = match_entries(rows, boards, plan, unit)
    return boards, plan


def storyboard_body_checks(root, data, state, wl, rows, *, only_scene=None):
    from production_gate_contract import error_diagnostic
    from production_state import ConfigError, inside
    checks = []
    for row in rows:
        if row["kind"] != "storyboard" or row["scope"]["workline"] != wl:
            continue
        if only_scene and row["payload"]["scene_id"] != only_scene:
            continue
        loc = row["source_locator"]
        check = dict(id="P11-STORYBOARD-BODY", record_id=row["id"], status="PASS", evidence=loc)
        try:
            source = inside(root, loc["path"]).read_bytes().decode("utf-8")
            read_storyboard_body(root, data, state, rows, row, source)
            boards, plan = board_plan(data, state, rows, row)
            if boards[0]["id"] == row["id"]:
                from production_decisions import board_duties
                from production_records import plan_boards
                unit, _ = plan_boards(rows, row["scope"], row["payload"]["scene_id"])
                from production_decisions import director_contract
                if director_contract(data):
                    from production_preview import director_delivery
                    duties = {sc: dict(director_previs=True) for sc in plan["segments"]}
                    manifest = director_delivery(root, data, state, rows, boards, plan, unit)
                    from production_storyboard import registered_director_plan
                    from production_contract import director_review_key, has_director_review, safe, snapshot
                    receipt = dict(id="BOARD-PLAN", unit=unit, status="PASS", duties=duties, manifest=manifest,
                                   segments=list(plan["segments"]), narrative_ms=plan["narrative_ms"], entries=plan["entries"])
                    try:
                        if not any("director_segments" in b["payload"] for b in boards):
                            missing = "N2D-P11-T06"
                        else:
                            key = director_review_key(root, boards, rows, state)
                            frozen = registered_director_plan(root, data, state, unit, boards, review_key=key, verify=True)
                            receipt.update(director_revision=frozen["director_revision"], cost_ms=frozen["cost_ms"])
                            ledger = snapshot(safe(root, f"交付/{wl}/分集登记/{unit}.md"))
                            missing = None if has_director_review(ledger or "", key, unit_basis(state, wl, unit, ledger)) else "N2D-P11-T05"
                        if missing:
                            raise ConfigError("BOARD_PLAN_UNKNOWN", missing, diagnostic=dict(
                                field="director_segments", actual=None, limit=missing, evidence=unit,
                                reason="缺同版源镜复核或导演段", required_method=f"完成 {missing} 后复验导演段与邻缝"))
                    except ConfigError as exc:
                        receipt.update(status="UNVERIFIED" if exc.code == "BOARD_PLAN_UNKNOWN" else "FAIL",
                                       diagnostic=error_diagnostic("compile.storyboard", exc, {}))
                    checks.append(receipt)
                else:
                    duties = {sid: board_duties(data, state, wl, unit, seg, boards)
                              for sid,seg in plan["segments"].items()}
                    from production_preview import panel_delivery
                    manifest = panel_delivery(root, boards, plan, duties, rows, state.get("decisions", []))
                    checks.append(dict(id="BOARD-PLAN", status="PASS", duties=duties, segments=list(plan["segments"]),
                                       unit=unit, manifest=manifest,
                                       narrative_ms=plan["narrative_ms"], entries=plan["entries"]))
                for notice in plan["notices"]:
                    checks.append(dict(id="BOARD-PLAN", status="WARN", diagnostic=notice))
        except ConfigError as exc:
            status = "UNVERIFIED" if exc.code in ("BOARD_SCOPE_PENDING", "BOARD_PLAN_UNKNOWN", "WHITE_STATE_ENTRY_UNVERIFIED") else "FAIL"
            check.update(status=status, diagnostic=error_diagnostic("compile.storyboard", exc, {}))
        checks.append(check)
    return checks


def storyboard_acceptance_checks(data, state, workline, rows):
    """Check the recorded P11 delivery decision and per-kind panel scope coverage."""
    from production_decisions import board_scope, decision_for, phase_scope, director_contract, storyboard_extras
    if director_contract(data):
        from production_records import plan_boards
        checks = []
        for row in [r for r in rows if r["kind"] == "storyboard" and r["scope"]["workline"] == workline]:
            scene = row["payload"]["scene_id"]
            unit, _ = plan_boards(rows, row["scope"], scene)
            choice = storyboard_extras(data, state, workline, unit, scene)
            check = dict(id="P11-STORYBOARD-DECISION", status="PASS", scene=scene, evidence=choice)
            if choice["status"] != "READY":
                check.update(status="UNVERIFIED", diagnostic=dict(code="NEEDS_DECISION",
                    field="storyboard_extras", actual=None, limit="用户点名或明确全不选",
                    evidence=dict(scene=scene, unit=unit), reason="storyboard_extras 未决，继续独立工作"))
            checks.append(check)
        return checks
    target = phase_scope(data, state, "P11", workline)
    decisions = state.get("decisions", [])
    decision = decision_for(decisions, "storyboard_artifact", target)
    planned = [r for r in rows if r.get("kind") == "storyboard" and ("segment_plan" in r["payload"] or "source_intents" in r["payload"])
               and r["scope"]["workline"] == workline]
    artifacts = [a for a in state.get("artifacts", []) if a.get("workline") == workline
                 and a.get("kind") == "storyboard_panels"]
    if not planned:
        return _panel_decision_checks(rows, decisions, target, decision, artifacts, False)
    # The body pass checks production and story obligations by actual segment.
    # Match local diagnostics against their live unit grants, grouping units
    # sharing a project-wide decision so a specialist file is counted once.
    from production_records import panel_selection_kind
    inventory = next((r["payload"] for r in rows if r["kind"] == "inventory"
                      and r["scope"]["workline"] == workline), {})
    grants = {}
    for row in planned:
        scene = row["payload"]["scene_id"]
        units = inventory.get("unit_ids", [])
        unit = inventory.get("scene_unit_map", {}).get(scene, units[0] if len(units) == 1 else scene)
        selected = board_scope(data, state, workline, unit)
        grants.setdefault(selected["decision_id"], set()).add(scene)
    checks = []
    for ident, scenes in grants.items():
        current = next((d for d in decisions if d["decision_id"] == ident), None)
        local = [a for a in artifacts if a["path"].split("/")[-2] in scenes
                 and panel_selection_kind(a["path"]) not in ("production","story_deduction","manual_previs")]
        checks.extend(_panel_decision_checks(rows, decisions, target, current, local, True))
    return checks


def _panel_decision_checks(rows, decisions, target, decision, panel_artifacts, planned):
    if decision is None:
        identity = {k: target[k] for k in ("project", "workline", "phase")}
        if any(d["key"] == "storyboard_artifact" and "revision" in d["scope"]
               and all(d["scope"].get(k) == v for k, v in identity.items())
               and d["scope"]["revision"] != target["revision"] for d in decisions):
            return [{"id": "STORYBOARD_DELIVERY_DECISION", "status": "FAIL",
                     "diagnostic": {"code": "STORYBOARD_DECISION_REVISION_STALE",
                                    "detail": "no applicable confirmation for this P11 revision"}}]
        return [{"id": "STORYBOARD_DELIVERY_DECISION", "status": "UNVERIFIED",
                 "diagnostic": {"code": "STORYBOARD_DECISION_REQUIRED",
                                "detail": "a source=user storyboard_artifact decision for this project/phase/workline is required"}}]
    value = decision.get("value")
    if value is None or value == "withdrawn" or (isinstance(value, dict) and value.get("status") == "withdrawn"):
        return [{"id": "STORYBOARD_DELIVERY_DECISION", "status": "UNVERIFIED",
                 "diagnostic": {"code": "STORYBOARD_DECISION_REQUIRED",
                                "detail": "the latest storyboard_artifact decision withdrew confirmation"}}]
    choice = value.get("storyboard_artifact") if isinstance(value, dict) else value
    if type(choice) is not bool:
        return [{"id": "STORYBOARD_DELIVERY_DECISION", "status": "FAIL",
                 "diagnostic": {"code": "STORYBOARD_DECISION_INVALID",
                                "detail": "storyboard_artifact decision value must be a boolean or boolean-bearing object"}}]
    from production_decisions import panel_methods
    if choice is False and not (planned and panel_methods(value)):
        if panel_artifacts:
            return [{"id": "STORYBOARD_DELIVERY_DECISION", "status": "FAIL",
                     "diagnostic": {"code": "STORYBOARD_ARTIFACT_UNCONFIRMED",
                                    "detail": "the current user decision selects text only, but panel artifacts exist"}}]
        return [{"id": "STORYBOARD_DELIVERY_DECISION", "status": "PASS",
                 "decision_id": decision["decision_id"], "selected": False}]
    basis = value.get("basis") if isinstance(value, dict) else None
    selections = value.get("selections") if isinstance(value, dict) else None
    if basis not in _STORYBOARD_BASES or not isinstance(selections, list) or not selections:
        return [{"id": "STORYBOARD_DELIVERY_DECISION", "status": "FAIL",
                 "diagnostic": {"code": "STORYBOARD_SCOPE_REQUIRED",
                                "detail": "storyboard_artifact=true requires basis (user_confirmed/user_delegated) and nonempty selections"}}]
    expected = {}
    for index, selection in enumerate(selections):
        if not isinstance(selection, dict) or set(selection) != {"selection_kind", "scope_refs"}:
            return [{"id": "STORYBOARD_DELIVERY_DECISION", "status": "FAIL",
                     "diagnostic": {"code": "STORYBOARD_DECISION_INVALID",
                                    "detail": "selections[%d] must contain selection_kind and scope_refs" % index}}]
        kind, refs = selection.get("selection_kind"), _scope_ref_key(selection.get("scope_refs"))
        if kind not in _STORYBOARD_SELECTION_KINDS or refs is None:
            return [{"id": "STORYBOARD_DELIVERY_DECISION", "status": "FAIL",
                     "diagnostic": {"code": "STORYBOARD_DECISION_INVALID",
                                    "detail": "selections[%d] has an invalid selection kind or scope_refs" % index}}]
        if planned and kind in ("production", "story_deduction", "manual_previs"):
            if kind == "manual_previs":
                return [dict(id="PANEL_COVERAGE_SCOPE", status="FAIL",
                             diagnostic=dict(code="PANEL_HISTORY_ONLY", detail="人工预演附件仅供历史查阅"))]
            continue
        expected[(kind, refs)] = expected.get((kind, refs), 0) + 1
    checks = []
    rows_by_artifact = {}
    for row in rows:
        rows_by_artifact.setdefault(row.get("source_locator", {}).get("artifact_id"), []).append(row)
    seen = {}
    for artifact in panel_artifacts:
        covered = [row for row in rows_by_artifact.get(artifact.get("artifact_id"), [])
                   if row.get("kind") == "panel_coverage"]
        if len(covered) != 1:
            checks.append({"id": "PANEL_COVERAGE_RECORD", "status": "FAIL",
                           "artifact_id": artifact["artifact_id"],
                           "diagnostic": {"code": "PANEL_COVERAGE_REQUIRED",
                                          "detail": "each registered panel artifact needs exactly one panel_coverage record"}})
            continue
        payload = covered[0].get("payload") or {}
        kind = payload.get("selection_kind")
        refs = _scope_ref_key(payload.get("scope_refs"))
        key = (kind, refs) if refs is not None else None
        if payload.get("decision_ref") != decision["decision_id"]:
            checks.append({"id": "PANEL_COVERAGE_DECISION", "status": "FAIL",
                           "artifact_id": artifact["artifact_id"],
                           "diagnostic": {"code": "PANEL_COVERAGE_DECISION_MISMATCH",
                                          "detail": "panel_coverage.decision_ref must resolve to the live storyboard_artifact user decision"}})
        if payload.get("basis") != basis:
            checks.append({"id": "PANEL_COVERAGE_BASIS", "status": "FAIL",
                           "artifact_id": artifact["artifact_id"],
                           "diagnostic": {"code": "PANEL_COVERAGE_BASIS_MISMATCH",
                                          "detail": "panel_coverage.basis must equal the confirmed decision basis"}})
        if key not in expected:
            checks.append({"id": "PANEL_COVERAGE_SCOPE", "status": "FAIL",
                           "artifact_id": artifact["artifact_id"],
                           "diagnostic": {"code": "PANEL_COVERAGE_SCOPE_MISMATCH",
                                          "detail": "panel_coverage selection_kind/scope_refs is outside the confirmed range"}})
        else:
            seen[key] = seen.get(key, 0) + 1
    missing = sorted("%s:%s" % (key[0], key[1]) for key, count in expected.items() if seen.get(key, 0) < count)
    duplicate = sorted("%s:%s" % (key[0], key[1]) for key, count in seen.items() if count > expected.get(key, 0))
    if missing:
        checks.append({"id": "PANEL_COVERAGE_SCOPE", "status": "FAIL",
                       "diagnostic": {"code": "PANEL_COVERAGE_FILE_MISSING",
                                      "detail": "no registered panel file covers confirmed selections: " + "; ".join(missing)[:600]}})
    if duplicate:
        checks.append({"id": "PANEL_COVERAGE_SCOPE", "status": "FAIL",
                       "diagnostic": {"code": "PANEL_COVERAGE_DUPLICATED",
                                      "detail": "more panel files than confirmed selections: " + "; ".join(duplicate)[:600]}})
    if checks:
        return checks
    return [{"id": "STORYBOARD_DELIVERY_DECISION", "status": "PASS",
             "decision_id": decision["decision_id"], "selected": True,
             "coverage": {"selections": len(expected), "panel_files": len(panel_artifacts)}}]
def delivery_check(phase, workline, state, rows):
    from production_records import require_phase_delivery, AuditView
    from production_state import ConfigError
    owned = [a for a in state["artifacts"] if a["workline"] == workline]
    inventory = next((r["payload"] for r in rows if r["kind"] == "inventory"
                      and r["scope"]["workline"] == workline), None)
    if isinstance(state, AuditView):
        inventory = state.inventory_for_unit(inventory)
    gate = phase + "_DELIVERY_FILES"
    try:
        boards = {(r["scope"]["workline"], r["payload"]["scene_id"]): r["payload"]
                  for r in rows if r["kind"] == "storyboard"}
        videos = [(r["source_locator"]["path"],r["id"],r["payload"]) for r in rows
                  if r["kind"] == "generation_segment" and r["scope"]["workline"] == workline]
        if phase == "P12" and any(p.get("execution_draft") for _,_,p in videos):
            raise ConfigError("BOARD_PLAN_UNKNOWN","执行映射草稿不可作为已编译交付")
        require_phase_delivery(phase, workline, owned, inventory, state=state, boards=boards, videos=videos)
    except ConfigError as exc:
        return {"id": gate, "status": "UNVERIFIED", "diagnostic": {
            "code": exc.code, "detail": str(exc), "gate_id": gate, "field": "artifacts.path",
            "actual": sorted(a["path"] for a in owned if a["phase_anchor"] == "N2D-" + phase),
            "limit": str(exc), "requirement_source": "production-phase-validation.md",
            "evidence": workline, "reason": exc.code, "responsible_owner": phase,
            "required_method": "check --phase " + phase + " --workline " + workline}}
    return {"id": gate, "status": "PASS"}


def candidate_checks(root, manifest, review, rows, mode):
    """Check professional evidence without requiring a sign-off decision."""
    from production_package import review_evidence
    from production_records import digest, locator_text
    from production_state import ConfigError, inside
    def read_block(row):
        loc = row["source_locator"]
        raw = inside(root, loc["path"]).read_bytes()
        if digest(raw) != row["version"]["sha256"]:
            raise ConfigError("STALE_REFERENCE", loc["path"])
        locator = loc["locator"]
        text, _ = locator_text(raw.decode("utf-8"), locator)
        return f'{loc["path"]}#{locator["heading"]}@{locator["block"]}', text

    targets = {}
    for ref in manifest["payload"]["artifact_refs"]:
        for row in rows:
            if (row["scope"] == ref["scope"] and row["id"] == ref["record_id"]
                    and row["source_locator"]["artifact_id"] == ref["artifact_id"]
                    and ref["revision"] == row["version"]["revision"]
                    and ref.get("sha256", row["version"]["sha256"]) == row["version"]["sha256"]):
                targets[row["id"]+"@"+ref["revision"]] = row
    _, text = read_block(review)
    problems = review_evidence(text, review["payload"]["items"], targets, read_block, media=mode=="media", registered=True)
    boundary = manifest["payload"].get("continuity_review")
    if isinstance(boundary, dict) and isinstance(boundary.get("pairs"), list):
        from production_records import markdown_index
        lines, _, fences = markdown_index(text, "review")
        for start, end, _ in fences:
            lines[start:end+1] = [""] * (end-start+1)
        edge_text = "".join(lines)
        for pair in boundary["pairs"]:
            if not isinstance(pair, dict):
                continue  # The package gate reports malformed pairs.
            if pair.get("judgment") != "passed" or not isinstance(pair.get("id"), str) or not re.search(
                    r"(?m)^相邻段：" + re.escape(pair["id"]) + r"[ \t]+\S", edge_text):
                problems.append(dict(code="P14_REVIEW_EVIDENCE", field="continuity_review",
                    actual=pair.get("judgment"), limit="同边复核通过且正文可定位",
                    location=pair.get("id"), status="UNVERIFIED"))
    result = []
    for issue in problems:
        gate = "P14-REVIEW-BODY" if issue["code"] == "P14_REVIEW_BODY" else "P14-REVIEW-EVIDENCE"
        issue.update(gate_id=gate, unit_ids=manifest["payload"]["unit_ids"], evidence=dict(review["source_locator"],
                     criterion=issue["location"], review_line=issue.get("line")),
                     reason=issue["field"], detail=f'{review["id"]} {issue["location"]} {issue["field"]}',
                     responsible_owner=issue.get("responsible_owner", "ai-production-prompt-development"),
                     requirement_source="ai-production-prompt-development/references/prompt-assembly-and-review.md#N2D-P14-M05",
                     required_method="回原审查项核同版证据，修责任源后复验本项、邻段和全范围")
        result.append(dict(id=issue["gate_id"], status=issue["status"], diagnostic=issue, record_id=review["id"]))
    return result or [dict(id="P14-REVIEW-EVIDENCE", status="PASS", record_id=review["id"],
                           unit_ids=manifest["payload"]["unit_ids"],
                           criteria=[item["criterion_id"] for item in review["payload"]["items"]],
                           candidate="EVIDENCE_CHECKED", media=mode == "media")]


def final_execution_check(data, root, state, workline, rows, manifests):
    """Use only the registered source projection and the later unit's own ledger."""
    import json
    from audit_contract import catalog
    from production_compile import registered_seams
    from production_decisions import director_contract
    from production_package import audit_execution_edges
    from production_project import strict_object, reject_constant
    from production_records import markdown_index
    from production_state import ConfigError, inside, read_script

    scope = manifests[0]["scope"]
    videos = [r for r in rows if r["scope"] == scope and r["kind"] == "generation_segment"]
    if not director_contract(data) and not any(r["payload"].get("director_segment_ref") for r in videos):
        return []
    gate = "P14_EXECUTION_EDGES"
    field = "continuity_review"
    try:
        units = list(catalog(data, state, workline)[0])
        reviews, incoming = {}, {}
        for manifest in manifests:
            ids = manifest["payload"]["unit_ids"]
            if len(ids) != 1 or not isinstance(ids[0], str) or ids[0] in reviews or ids[0] not in units:
                raise ConfigError("P14_DELIVERY_UNIT_MISMATCH", str(ids))
            reviews[ids[0]] = manifest["payload"].get("continuity_review")
        if (root is None or not videos or set(units) != reviews.keys()
                or any(not r["payload"].get("director_segment_ref") for r in videos)):
            raise ConfigError("BOUNDARY_UNVERIFIED", "缺授权集或同版正式执行段")
        for unit in units:
            field = f"交付/{workline}/分集登记/{unit}.md"
            lines, _, fences = markdown_index(inside(root, field).read_text(encoding="utf-8"), field)
            for start, end, _ in fences:
                lines[start:end+1] = [""] * (end-start+1)
            incoming[unit] = [json.loads(line.split(" · ", 1)[1], object_pairs_hook=strict_object,
                                        parse_constant=reject_constant)
                              for line in lines if line.startswith("跨集复核 · ")]
        field = "execution_seams"
        diagnostics = []
        seams = registered_seams(data, root, state, rows, scope, diagnostics, read_script(root, data)["content"])
        if any(d.get("severity") == "error" for d in diagnostics):
            raise ConfigError("BOUNDARY_UNVERIFIED", str(diagnostics))
        result = audit_execution_edges(units, videos, rows, seams, reviews, incoming)
        return [dict(id=gate, status="PASS", **result)]
    except (OSError, ValueError) as exc:
        code = getattr(exc, "code", "BOUNDARY_UNVERIFIED")
        diagnostic = dict(field=field, actual=str(exc), limit="授权范围同版两端、接线、声音及后集登记",
                          evidence=field, responsible_owner="storyboard-director", reason=code,
                          requirement_source="N2D-P14-M05", required_method="回责任源补证后复核全范围")
        diagnostic.update(getattr(exc, "diagnostic", {}), gate_id=gate, detail=str(exc), code=code)
        return [dict(id=gate, status="UNVERIFIED", diagnostic=diagnostic)]


def media_evidence(root, manifest, item, rows):
    """Verify the reviewed files and their identity. Viewing and listening remain human findings."""
    from production_state import inside
    from production_records import digest
    from production_video import _ref_points_to
    refs = item.get("media_refs")
    videos = [r for r in rows if r["kind"] == "generation_segment" and r["scope"] == manifest["scope"]
              and any(_ref_points_to(ref, r) for ref in manifest["payload"]["artifact_refs"])]
    if root is None or not videos or not isinstance(refs, list) or len(refs) != len(videos):
        return False
    for row in videos:
        matches = [m for m in refs if isinstance(m, dict) and _ref_points_to(m.get("segment_ref"), row)]
        output = row["payload"].get("output_media")
        if len(matches) != 1 or not isinstance(output, dict):
            return False
        proof = matches[0]
        if (output.get("media_type") != "video" or type(output.get("duration_ms")) is not int
                or output["duration_ms"] <= 0 or proof.get("media_id") != output.get("media_id")
                or proof.get("sha256") != output.get("sha256")
                or proof["segment_ref"].get("sha256", row["version"]["sha256"]) != row["version"]["sha256"]
                or any(not isinstance(proof.get(k), str) or not proof[k].strip()
                       for k in ("media_id", "viewing", "listening"))):
            return False
        try:
            raw = inside(root, output.get("path")).read_bytes()
        except (OSError, ValueError):
            return False
        if not raw or digest(raw) != proof.get("sha256"):
            return False
    return True


def delivery_review_checks(data, state, workline, rows, *, root=None):
    """Bind user disposition to this line's frozen manifest/review pairs."""
    from production_decisions import decision_for, phase_scope
    local = [r for r in rows if r["scope"]["workline"] == workline
             and r["kind"] in ("delivery_manifest", "delivery_review")]
    manifests = [r for r in local if r["kind"] == "delivery_manifest"]
    if not manifests:
        return []  # package_release_checks reports the missing source
    scope = phase_scope(data, state, "P14", workline)
    grant = decision_for(state.get("decisions", []), "delivery_acceptance", scope)
    value = grant.get("value") if grant else None
    frozen = {r["source_locator"]["artifact_id"]: r["record_sha256"] for r in local}
    from production_records import AuditView
    if isinstance(state, AuditView) and state.unit and isinstance(value, dict):
        # A line-wide grant is checked against declared hashes. Only local files are opened.
        if value.get("records") == state.delivery_versions:
            frozen = state.delivery_versions
    mode = None
    if (grant and {"project", "phase", "workline"} <= grant["scope"].keys()
            and isinstance(value, dict) and value.get("records") == frozen
            and value.get("target") in ("text_only", "media")):
        mode = value["target"]
    checks = final_execution_check(data, root, state, workline, rows, manifests)

    def unresolved(code, row, field, actual, expected):
        gate = "P14_SIGNOFF"
        checks.append({"id": gate, "record_id": row["id"], "status": "UNVERIFIED",
                       "diagnostic": {"gate_id": gate, "code": code, "detail": row["id"] + "." + field,
                           "field": field, "actual": actual, "limit": expected, "reason": code,
                           "evidence": row["source_locator"], "requirement_source": "N2D-ENTRY-P14",
                           "responsible_owner": "user" if field == "delivery_acceptance" else "ai-production-prompt-development",
                           "required_method": "prompt-assembly-and-review.md §8"}})

    if not mode:
        unresolved("USER_DECISION_RECORD_REQUIRED", manifests[0], "delivery_acceptance",
                   grant and grant["decision_id"], {"scope": scope, "records": frozen, "target": ["text_only", "media"]})
    reviews = [r for r in local if r["kind"] == "delivery_review"]
    if len(reviews) != len(manifests):
        unresolved("P14_REVIEW_LINK", manifests[0], "review_count", len(reviews), len(manifests))
    for manifest in manifests:
        loc = manifest["source_locator"]
        linked = []
        for review in reviews:
            ref = review["payload"]["manifest_ref"]
            if (isinstance(ref, dict) and ref.get("artifact_id") == loc["artifact_id"]
                    and ref.get("record_id") == manifest["id"]
                    and ref.get("revision") == manifest["version"]["revision"]
                    and ref.get("sha256", manifest["version"]["sha256"]) == manifest["version"]["sha256"]
                    and ref.get("scope") == manifest["scope"]
                    and review["source_locator"]["path"].rsplit("/", 1)[0] == loc["path"].rsplit("/", 1)[0]):
                linked.append(review)
        if len(linked) != 1:
            unresolved("P14_REVIEW_LINK", manifest, "manifest_ref", len(linked), 1)
        else:
            if root is not None:
                checks.extend(candidate_checks(root, manifest, linked[0], rows, mode))
            if mode == "media":
                for item in linked[0]["payload"]["items"]:
                    if (isinstance(item, dict) and item.get("criterion_id") == "DLV-09"
                            and item.get("status") == "verified" and not media_evidence(root, manifest, item, rows)):
                        unresolved("P14_MEDIA_UNVERIFIED", linked[0], "DLV-09.media_refs",
                                   item.get("media_refs"), "逐段同版视频、观看和听审依据")
        if manifest["payload"]["unverified_items"]:
            unresolved("P14_UNVERIFIED_ITEMS", manifest, "unverified_items",
                       manifest["payload"]["unverified_items"], [])
    for review in reviews:
        payload = review["payload"]
        if payload.get("review_status") != "accepted":
            unresolved("P14_REVIEW_PENDING", review, "review_status", payload.get("review_status"), "accepted")
        items = payload["items"]
        expected = [f"DLV-{n:02d}" for n in range(1, 10)]
        ids = [item.get("criterion_id") if isinstance(item, dict) else None for item in items]
        if len(ids) != len(expected) or any(key not in ids for key in expected):
            unresolved("P14_REVIEW_COVERAGE", review, "items", ids, expected)
            continue
        for item in items:
            key = item["criterion_id"]
            allowed = ("verified", "text_reviewed")
            if key == "DLV-09" and mode == "media":
                allowed = ("verified",)
            if (item.get("status") not in allowed or not isinstance(item.get("evidence"), str)
                    or not item["evidence"].strip()):
                unresolved("P14_ITEM_PENDING", review, key, item.get("status"), list(allowed))
    if any(c["status"] != "PASS" for c in checks):
        return checks
    return checks + [{"id": "P14_SIGNOFF", "status": "PASS", "decision_id": grant["decision_id"],
                       "target": mode, "media": "not_assessed" if mode == "text_only" else "review_evidence",
                       "reviews": len(reviews)}]


def _source_notes(root, rows):
    """Only anchored, same-version prose may resolve an ambiguous excerpt."""
    from production_records import locator_text
    notes = []
    for row in rows:
        if row["kind"] not in ("inventory", "storyboard", "delivery_review"):
            continue
        loc = row["source_locator"]
        body, _ = locator_text((root / loc["path"]).read_text(encoding="utf-8"), loc["locator"])
        for line in body.splitlines():
            match = re.fullmatch(r"原稿 L(\d+)(?:-L?(\d+))?(?:#(\d+))?｜(归入|排除|发言)｜([^｜]+)｜([^｜]+)", line.strip())
            if match and match[5].strip() and match[6].strip():
                notes.append(dict(first_line=int(match[1]), last_line=int(match[2] or match[1]),
                                  occurrence=int(match[3] or 1), action=match[4], reason=match[5],
                                  target=match[6].strip(), locator=loc))
    return notes


def _speech_decision(line, notes):
    matches = [n for n in notes if n["action"] in ("排除", "发言") and
               all(n[k] == line[k] for k in ("first_line", "last_line", "occurrence"))]
    return matches[0] if len(matches) == 1 else None


def _source_map(source, inv, known, notes, report):
    """Bind only after extraction. No ordinal-to-scene numbering."""
    scenes = source["scenes"]
    spans = inv.get("source_spans", [])
    if source["scope"]["unit"]:
        unit = source["scope"]["unit"]
        spans = [s for s in spans if inv.get("scene_unit_map", {}).get(s["scene_id"],unit) == unit]
    taken = {}
    for span in spans:
        a, b, ident = span["first_line"], span["last_line"], span["scene_id"]
        scene = next((s for s in scenes if s["first_line"] <= a <= b <= s["last_line"]), None)
        if (not scene or scene["scene_id"] or ident not in known or
                any(a <= u["first_line"] <= b < u["last_line"] for u in source["utterances"]) or
                (scene["unit"] and inv.get("scene_unit_map", {}).get(ident, scene["unit"]) != scene["unit"]) or
                any(a <= n <= b for n in taken)):
            report("P10", "SOURCE_SPAN_CONFLICT", span, ident)
            continue
        for n in range(a, b+1):
            taken[n] = ident
    mapped = []
    for scene in scenes:
        a, b = scene["first_line"], scene["last_line"]
        ident = scene["scene_id"]
        if ident:
            mapped.append(scene)
            continue
        candidates = {key for key in known if not scene["unit"] or
                      inv.get("scene_unit_map", {}).get(key, scene["unit"]) == scene["unit"]}
        if (not any(n in taken for n in range(a,b+1)) and len(candidates) == 1 and
                sum(s["unit"] == scene["unit"] for s in scenes) == 1):
            mapped.append(dict(scene, scene_id=next(iter(candidates))))
            continue
        matched = [n for n in notes if n["first_line"] == a and n["last_line"] == b and n["action"] != "发言"]
        if not any(n in taken for n in range(a, b+1)) and len(matched) == 1:
            note = matched[0]
            if note["action"] == "排除" and scene["kind"] == "fragment" and not any(
                    a <= u["first_line"] <= b and not u["uncertain"] for u in source["utterances"]):
                continue
            if note["action"] == "归入" and note["target"] in known and not inv:
                mapped.append(dict(scene, scene_id=note["target"]))
                continue
        start = a
        while start <= b:
            ident = taken.get(start)
            end = start
            while end < b and taken.get(end+1) == ident:
                end += 1
            part = dict(scene, first_line=start, last_line=end, scene_id=ident)
            if not ident:
                report(None, "SOURCE_MAPPING_UNVERIFIED", part, sorted(known), "UNVERIFIED")
            else:
                mapped.append(part)
                if not any(n["action"] == "归入" and n["first_line"] == start and n["last_line"] == end
                           and n["target"] == ident for n in notes):
                    report(None, "SOURCE_MAPPING_EVIDENCE", part, ident, "UNVERIFIED")
            start = end+1
    if not mapped and scenes and not spans:
        report(None, "SOURCE_MAPPING_UNVERIFIED", scenes[0], sorted(known), "UNVERIFIED")
    return mapped


def _board_speech(root, board, speakers):
    from production_records import locator_text
    from production_video import speech_candidates
    path = root / board["source_locator"]["path"]
    body = path.read_text(encoding="utf-8")
    used = set()
    for shot in board["payload"]["ordered_shots"]:
        try:
            text, first = locator_text(body, shot["locator"])
        except ValueError:
            # The complete body gate diagnoses the missing heading at the owning shot.
            continue
        if shot["locator"]["heading"].startswith(shot["shot_id"]):
            lines = text.splitlines()
            begin = next((i for i, s in enumerate(lines) if re.match(r"^台词[：:]", s.strip())), len(lines))
            end = next((i for i, s in enumerate(lines) if re.match(r"^剪辑[：:]", s.strip())), len(lines))
            first += begin
            text = re.sub(r"^台词[：:]\s*", "", "\n".join(lines[begin:end]).strip())
        for line in speech_candidates(text, first):
            original = text.splitlines()[line["first_line"]-first]
            token = re.search(r"SC[0-9]{6}-SH[0-9]{4}", original)
            if token and token[0] != shot["shot_id"]:
                continue
            if not (line["speaker"] in speakers or line["quoted"] or token or line["channel"] != "dialogue"):
                continue
            key = line["first_line"], line["occurrence"]
            if key not in used and not line["uncertain"]:
                used.add(key)
                yield dict(line, target=shot["shot_id"])


def _segment_sources(rows):
    """Only consume referenced sound events, once, in the segment's own unit and shot."""
    from production_video import _speaker_identities, _ref_points_to, _DIALOGUE_CATEGORIES
    voices = _speaker_identities(rows)
    profiles = {r["id"]: r for r in rows if r["kind"] == "voice_profile"}
    events = {r["id"]:r for r in rows if r["kind"] == "sound_event"}
    covered, spoken, seen = {}, {}, set()
    for segment in rows:
        if segment["kind"] != "generation_segment" or segment["payload"].get("execution_draft"):
            continue
        data = segment["payload"]
        unit = segment["source_locator"]["path"].split("/")[-1].split("-")[0]
        shots = [s["shot_ref"] for s in data["ordered_spans"]]
        for shot in shots:
            covered.setdefault((unit, shot.split("-")[0]), set()).add(shot)
        for link in data["sound_refs"]:
            event = events.get(link.get("record_id"))
            if not event or not _ref_points_to(link, event) or event["id"] in seen:
                continue
            payload = event["payload"]
            if payload.get("category") not in _DIALOGUE_CATEGORIES:
                continue
            shot = payload.get("shot_ref") or payload["source_ref"]
            text = payload.get("original_text") or payload.get("text")
            if not text or shot not in shots or not event["source_locator"]["path"].endswith("/"+unit+"-video.md"):
                continue
            seen.add(event["id"])
            voice = payload.get("voice_profile_ref") or {}
            profile = profiles.get(voice.get("record_id"))
            names = voices.get(profile["id"], set()) if profile and _ref_points_to(voice, profile) else set()
            spoken.setdefault((unit,shot.split("-")[0]), []).append(
                dict(text=text.replace("\r\n", "\n"), names=names, target=event["id"], event=event, shot=shot,
                     owner=payload["owner"], channel=payload.get("category")))
    return covered, spoken


def _consume_speech(expected, actual, phase, report):
    """Consume exact, consecutive fragments. Never search a set of lines for a substring."""
    def channel(value):
        value = value.lower()
        if value in ("os","内心声","内心独白","独白","monologue"):
            return "os"
        if value in ("vo","voice_over","旁白","画外声","画外音"):
            return "vo"
        return "dialogue"
    cursor = 0
    consumed = []
    for item in expected:
        wanted = item["text"].replace("\n", "")
        combined = ""
        for i in range(cursor, len(actual)):
            part = actual[i]
            names = part.get("names", {part.get("speaker")})
            if (item["speaker"] not in names or channel(item["channel"]) != channel(part["channel"]) or
                    (item.get("shots") and part.get("shot") not in item["shots"]) or
                    (i > cursor and not item.get("shots") and part.get("shot") != actual[cursor].get("shot"))):
                break
            combined += part["text"].replace("\n", "")
            if combined == wanted:
                consumed.extend((item, p) for p in actual[cursor:i+1])
                cursor = i+1
                break
            if not wanted.startswith(combined):
                break
        else:
            report(phase, "SOURCE_SPEECH_MISSING", item, [p["target"] for p in actual[cursor:]])
            continue
        if combined != wanted:
            report(phase, "SOURCE_SPEECH_MISMATCH", item, [p["target"] for p in actual[cursor:]])
    if expected and cursor < len(actual):
        report(phase, "SOURCE_SPEECH_EXTRA", expected[-1], [p["target"] for p in actual[cursor:]])
    return consumed


def source_checks(root, data, phase, source, rows, *, only_scene=None):
    """Return the earliest due obligation and its downstream impact for each source location."""
    from production_gate_contract import enrich_envelope
    from production_video import _ref_points_to, _same_ref_target
    scope = source["scope"]
    wl = scope["workline"]
    due = sorted(p for p in data["scope"]["enabled_phases"] if "P10" <= p <= phase)
    checks, seen = [], set()
    def report(stage, code, item, actual, status="FAIL"):
        stage = stage or due[0]
        position = {k:item[k] for k in ("first_line","last_line","occurrence","kind","scene_id","unit","speaker")
                    if item.get(k) is not None}
        identity = (tuple(sorted(position.items())), status)
        if identity in seen:
            return
        seen.add(identity)
        detail = dict(code=code, field="coverage.source", location=position, workline=wl,
                      earliest_phase=stage, actual=actual, limit=item.get("text") or item.get("scene_id") or code,
                      reason=item.get("reason", code), evidence=dict(scope=scope, **position),
                      affected=[p for p in sorted(data["scope"]["enabled_phases"]) if p >= stage],
                      detail=f"{wl} {stage} {position}")
        if item.get("unit"):
            detail["unit"] = item["unit"]
        if stage == "P11" and code.startswith("SOURCE_SPEECH"):
            detail["evidence"].update(field="台词", task="N2D-P11-T04", candidate_shots=actual)
            detail["required_method"] = "返回 N2D-P11-T04 按原稿行与镜序逐句核台词，再查段镜映射"
        enrich_envelope([detail])
        detail["status"] = status
        checks.append(dict(id="PRODUCTION-SOURCE-COVERAGE", status=status, diagnostic=detail))
    if not due:
        return []
    for issue in source["unresolved"]:
        if issue["kind"] in ("scope", "unit"):
            report(None, "SOURCE_SCOPE_UNVERIFIED", issue, scope["requested"], "UNVERIFIED")
    if not source["scenes"]:
        return checks
    local = [r for r in rows if r["scope"]["workline"] == wl]
    inventories = [r["payload"] for r in local if r["kind"] == "inventory" and "P10" in due]
    inv = inventories[0] if inventories else {}
    boards = {r["payload"]["scene_id"]: r for r in local if r["kind"] == "storyboard" and "P11" in due}
    covered, spoken = _segment_sources(local) if "P12" in due else ({}, {})
    delivered = {uid for r in local if r["kind"] == "delivery_manifest" for uid in r["payload"]["unit_ids"]}
    known = set(inv["scene_ids"]) if inv else set(boards) or {key[1] for key in covered}
    notes = _source_notes(root, [r for r in local if r["source_locator"]["path"][:3] in due])
    assigned = _source_map(source, inv, known, notes, report)
    mapping = inv.get("scene_unit_map", {})
    if "P10" in due:
        assets = {r["payload"]["asset_id"] for r in local if r["kind"] in ("asset","variant")}
        if len(inventories) != 1 or set(inv.get("asset_ids", [])) - assets:
            report("P10", "SOURCE_INVENTORY_MISSING", dict(kind="inventory"), sorted(assets))
    groups = {}
    for scene in assigned:
        ident = scene["scene_id"]
        if only_scene and ident != only_scene:
            continue
        unit = scene["unit"] or mapping.get(ident)
        if not unit and len(inv.get("unit_ids", [])) == 1:
            unit = inv["unit_ids"][0]
        if not unit:
            units = {key[0] for key in covered if key[1] == ident}
            unit = next(iter(units)) if len(units) == 1 else ident
        if "P10" in due and (ident not in known or unit not in inv.get("unit_ids", []) or
                             mapping.get(ident, unit) != unit):
            report("P10", "SOURCE_SCENE_MISSING", scene, sorted(known))
            continue
        board = boards.get(ident)
        board_unit = board["source_locator"]["path"].split("/")[2] if board else None
        if "P11" in due and (not board or not board["payload"]["ordered_shots"] or
                             (board_unit.startswith("EP") and board_unit != unit)):
            report("P11", "SOURCE_BOARD_MISSING", scene, sorted(boards))
            continue
        _, expected = groups.setdefault((unit, ident), (scene, []))
        for line in source["utterances"]:
            if not scene["first_line"] <= line["first_line"] <= scene["last_line"]:
                continue
            if line["uncertain"]:
                match = _speech_decision(line, notes)
                if not match:
                    report(None, "SOURCE_SPEECH_UNVERIFIED", line, None, "UNVERIFIED")
                    continue
                if match["action"] == "排除":
                    continue
                line = dict(line, speaker=match["target"])
            expected.append(dict(line, scene_id=ident, unit=unit))
    for (unit, ident), (scene, expected) in groups.items():
        board = boards.get(ident)
        if "P11" in due:
            speakers = {x["speaker"] for x in expected}
            def report_line(stage, code, item, actual):
                report(stage, code, dict(item, scene_id=ident, unit=unit), actual)
            matched = _consume_speech(expected, list(_board_speech(root, board, speakers)), "P11", report_line)
            for line, part in matched:
                line.setdefault("shots", []).append(part["target"])
        key = unit, ident
        if "P12" not in due and "P13" in due:
            for line in expected:
                report("P13", "SOURCE_SPEECH_UNVERIFIED", line, "缺少声音事件关联", "UNVERIFIED")
        if "P12" in due:
            missing = {s["shot_id"] for s in board["payload"]["ordered_shots"]} - covered.get(key,set()) if board else set()
            if not covered.get(key) or missing:
                report("P12", "SOURCE_SEGMENT_MISSING", scene, sorted(missing))
            consumed = _consume_speech(expected, spoken.get(key, []), "P12", report)
            if "P13" in due:
                for line, part in consumed:
                    posts = [r for r in local if r["kind"] == "utterance" and
                             r["source_locator"]["path"].endswith("/"+unit+"-audio.md") and
                             _ref_points_to(r["payload"]["sound_event_ref"],part["event"])]
                    if (part["owner"] == "post" and (len(posts) != 1 or
                            posts[0]["payload"]["original_text"].replace("\r\n", "\n") != part["text"] or
                            not _same_ref_target(posts[0]["payload"].get("voice_profile_ref"),
                                                 part["event"]["payload"].get("voice_profile_ref")))) or (
                            part["owner"] == "generation" and posts):
                        report("P13", "SOURCE_AUDIO_MISMATCH", line, [p["id"] for p in posts])
        # An absent package already has a dedicated NO_DELIVERY_MANIFESTS gate.
        if "P14" in due and delivered and unit not in delivered:
            report("P14", "SOURCE_SCENE_MISSING", scene, sorted(delivered))
    return checks or [dict(id="PRODUCTION-SOURCE-COVERAGE", status="PASS",
                           coverage=dict(scope=scope, scenes=len(assigned), utterances=len(source["utterances"]),
                                         phases=due, professional_evidence=notes))]


def check_selection(path, selection):
    """Run the existing gates per authorized unit without reusing another unit's cache."""
    from production_state import ConfigError
    wl, phase = selection.report["workline"], selection.report["phase"]
    checks = [dict(id="SCOPE_DEPENDENCY", status="UNVERIFIED" if issue.get("severity") == "warning" else "FAIL",
                   diagnostic=issue) for issue in selection.issues]
    images = {}
    for unit, view in selection.views.items():
        try:
            report = validate_configured(path, "production", phase, wl, state_override=view,
                                         audit_unit=unit, image_cache=images, only_scene=selection.report["selected"]["scene"])
            checks.extend(dict(c, unit=unit) for c in report["checks"])
        except (ValueError, OSError) as exc:
            checks.append(dict(id="UNIT_REVIEW", unit=unit, status="FAIL", diagnostic=dict(
                code=getattr(exc, "code", "UNREADABLE"), detail=str(exc))))
    return dict(phase=phase, workline=wl, checks=checks, projection=selection.report)


def validate_configured(config_path, part, phase, workline=None, *, project_manifest=None, paired_artifacts=None,
                        state_override=None, audit_unit=None, _audit_cache=None, only_scene=None, image_cache=None):
    from production_state import ConfigError, inside, load_config, read_json, script_path, checked_state
    if _audit_cache is not None and phase in _audit_cache:
        return _audit_cache[phase]
    data, root = load_config(config_path)
    if part != "production" or phase not in data["scope"]["enabled_phases"]:
        raise ConfigError("PHASE_OUTSIDE_PART", phase)
    state = checked_state(data, state_override if state_override is not None else
                          read_json(inside(root, data["state_file"])))
    checks = [{"id": "STATE_SCOPE", "status": "PASS"}]
    if phase == "P10" and not workline:
        lines = acceptance_worklines(data, state, phase)
        if len(lines) == 1:
            workline = lines[0]
        else:
            checks.append({"id": "P10_WORKLINE", "status": "UNVERIFIED",
                           "diagnostic": {"code": "ACCEPTANCE_WORKLINE_REQUIRED",
                                          "detail": "select the P10 workline to verify"}})
    from production_project import source_view
    from production_state import read_script
    source = source_view(data, state, workline, read_script(root, data), phase, audit_unit) if workline else None
    checked_state(data, state, root, workline)
    if part == "production":
        script = script_path(root, data)
        checks.append({"id": "SCRIPT_INPUT", "status": "PASS" if script.stat().st_size else "FAIL",
                       "path": str(script)})
        # Authorization and scope are user decisions, not inferred from truthy config text.
        from production_decisions import project_readiness
        readiness = project_readiness(data, state, phase, workline)
        for key in ("scope", "production_requirements", "authorization"):
            missing = (readiness["unconfirmed_spec"] if key == "production_requirements"
                       else [key] if key in readiness["missing"] else [])
            if not missing:
                checks.append({"id": key.upper(), "status": "PASS"})
                continue
            actual = readiness["scope"]
            if key == "scope":
                actual = dict(actual, revision=data["script_input"]["revision"])
            checks.append({"id": key.upper(), "status": "UNVERIFIED",
                           "diagnostic": {"code": "USER_DECISION_RECORD_REQUIRED",
                                          "detail": key + " requires matching user evidence for " + ", ".join(missing),
                                          "expected_scope": actual, "missing": missing}})
    if project_manifest is not None or paired_artifacts is not None:
        if (part != "production" or not workline or not workline.strip() or workline == "shared"
                or not project_manifest or not paired_artifacts or any(not key.strip() for key in paired_artifacts)):
            raise ConfigError("INVALID_REGISTRATION_SCOPE", "production workline, project manifest and artifact IDs required")
        checks.extend(paired_registration_checks(root, data["production_project_id"], state, phase, workline,
                                                 project_manifest, paired_artifacts))
    if part == "production":
        if not workline:
            if phase != "P10":
                checks.append({"id": "UPSTREAM_WORKLINE", "status": "UNVERIFIED"})
        else:
            from production_project import records as read_records
            _, _, indexed, diagnostics = read_records(config_path, workline, state_override=state,
                                                      check_panels=phase == "P11")
            checks.extend(source_checks(root, data, phase, source, indexed, only_scene=only_scene))
            scoped = indexed
            if phase == "P11" and any(a["kind"] == "professional_review" and a["workline"] == workline
                                      for a in state["artifacts"]):
                _, _, scoped, _ = read_records(config_path, workline, state_override=state, include_reviews=True)
            if any(d["key"] == "delivery_units" and d["scope"].get("workline") == workline
                   for d in state.get("decisions", [])):
                from production_contract import registered_duties
                checks.extend(registered_duties(root, data, state, phase, workline, scoped, audit_unit))
            checks.append(delivery_check(phase, workline, state, indexed))
            if phase == "P14":
                package = package_release_checks(config_path, data, workline, phase, state=state)
                checks.extend(package)
                review = delivery_review_checks(data, state, workline, indexed, root=root)
                # A matching decision cannot release a broken package.
                if any(c["status"] != "PASS" for c in package):
                    review = [c for c in review if c["id"] != "P14_SIGNOFF" or c["status"] != "PASS"]
                checks.extend(review)
            enabled = {p["phase"]: p for p in state["phases"]}
            for number in range(10, int(phase[1:])):
                upstream = f"P{number}"
                if upstream not in enabled:
                    continue
                accepted = (enabled[upstream]["lifecycle"] == "accepted"
                            and enabled[upstream]["review_status"] == "accepted")
                if audit_unit and upstream in getattr(state, "batch_inputs", ()):
                    accepted = True
                owned = [r for r in indexed if r["scope"]["workline"] == workline and
                         r["source_locator"]["record_path"].startswith(f"records/{workline}/{upstream}/")]
                if not accepted or not owned:
                    checks.append({"id": "INPUT_" + upstream, "status": "FAIL",
                                   "diagnostic": {"code": "UPSTREAM_NOT_ACCEPTED",
                                                  "detail": upstream + " must be accepted with registered records"}})
                    continue
                # The state flag is not evidence. Recompute the full gate set
                # for the upstream phase from its actual registered records.
                sub = validate_configured(config_path, part, upstream, workline, state_override=state, audit_unit=audit_unit, _audit_cache=_audit_cache, only_scene=only_scene)
                failed = [item for item in sub["checks"] if item["status"] != "PASS"]
                if not failed:
                    checks.append({"id": "INPUT_" + upstream, "status": "PASS",
                                   "recomputed": True, "coverage": {"checks": len(sub["checks"])}})
                else:
                    status = "FAIL" if any(item["status"] == "FAIL" for item in failed) else "UNVERIFIED"
                    codes = []
                    for item in failed:
                        diag = item.get("diagnostic")
                        if isinstance(diag, dict) and diag.get("code"):
                            codes.append(str(diag["code"]))
                        else:
                            codes.append(str(item.get("id", "UNKNOWN")))
                    checks.append({"id": "INPUT_" + upstream, "status": status,
                                   "recomputed": True,
                                   "diagnostic": {"code": "UPSTREAM_GATE_" + status,
                                                  "detail": "; ".join(codes[:12]),
                                                  "failed_checks": [{"id": item["id"], "status": item["status"]}
                                                                    for item in failed]}})
            # Artifact-level release/dependency gates remain separate from the
            # record-level build graph; they do not select or read source files.
            checks.extend(dependency_checks(state["artifacts"], workline, {}))
            blocking = {"PANEL_STORYBOARD_DEPENDENCY_MISSING", "PANEL_STORYBOARD_DEPENDENCY_INVALID",
                        "CROSS_WORKLINE_REFERENCE", "UNRESOLVED_REFERENCE", "STALE_REFERENCE",
                        "REFERENCE_ARTIFACT_MISMATCH", "AMBIGUOUS_REFERENCE"}
            for issue in diagnostics:
                checks.append({"id": issue["code"],
                               "status": "FAIL" if issue["code"] in blocking else "UNVERIFIED",
                               "diagnostic": issue})
            if phase == "P10":
                basis = (image_basis(root, workline, state, audit_unit, only_scene, indexed, readiness, data)
                         if image_cache is not None and not diagnostics else None)
                checks.extend(visual_release_checks(root, workline, indexed, readiness,
                                                    cache=image_cache, basis=basis, unit=audit_unit))
            if phase == "P11":
                checks.extend(storyboard_body_checks(root, data, state, workline, scoped, only_scene=only_scene))
                checks.extend(c for c in storyboard_acceptance_checks(data, state, workline, indexed)
                              if not only_scene or c.get("scene", only_scene) == only_scene)
            if phase not in ("P10", "P11"):
                checks.extend(video_release_checks(config_path, data, workline, phase, state=state))
            if int(phase[1:]) >= 13:
                checks.extend(audio_release_checks(config_path, data, workline, phase, state=state))
    if part == "production" and workline:
        from production_provenance import artifact_header_checks
        checks.extend(artifact_header_checks(root, state, workline, phase, data=data,
                                             rows=scoped, unit=audit_unit, only_scene=only_scene))
    result = {"project_id": data["production_project_id"], "part": part, "phase": phase, "checks": checks}
    if _audit_cache is not None:
        _audit_cache[phase] = result
    return result


def acceptance_worklines(data, state, phase):
    """Worklines whose gates are entailed by a phase-level acceptance claim."""
    configured = data.get("scope", {}).get("workline") or state.get("workline")
    if configured:
        return [configured]
    lines = {item["workline"] for item in state.get("artifacts", [])
             if item.get("phase_anchor") == "N2D-" + phase and item.get("workline")}
    for decision in state.get("decisions", []):
        scope = decision["scope"]
        if (decision["key"] == "delivery_units" and scope.get("workline") and
                scope.get("project") == data["production_project_id"] and
                scope.get("revision") == data["script_input"]["revision"]):
            lines.add(scope["workline"])
    return sorted(lines)


def phase_acceptance_failures(config_path, data, state, phase):
    """Recompute an acceptance claim from real records and return blocking gates."""
    worklines = acceptance_worklines(data, state, phase)
    if not worklines:
        return [{"phase": phase, "workline": None, "code": "ACCEPTANCE_WORKLINE_REQUIRED",
                 "checks": [], "detail": "accepted phase requires at least one governed workline"}]
    failures = []
    for workline in worklines:
        result = validate_configured(config_path, "production", phase, workline, state_override=state)
        failed = [item for item in result["checks"] if item["status"] != "PASS"]
        if failed:
            failures.append({"phase": phase, "workline": workline, "code": "ACCEPTANCE_GATE_FAILED",
                             "checks": failed})
    return failures


def acceptance_error(failures):
    from production_state import ConfigError
    # The short summary truncates long check lists. Preserve package evidence
    # even when earlier phase prerequisites already occupy the first 12 slots.
    packages = [dict(item["diagnostic"], workline=failure["workline"], record_id=item.get("record_id"))
                for failure in failures for item in failure["checks"]
                if item["id"] == "P14_DELIVERY_PACKAGE" and item.get("diagnostic")]
    packages.extend(item["diagnostic"] for failure in failures for item in failure["checks"]
                    if item["id"] == "PRODUCTION-SOURCE-COVERAGE" and item["status"] == "FAIL")
    packages.extend(item["diagnostic"] for failure in failures for item in failure["checks"]
                    if item["id"] == "P10_IMAGE_PROMPT" and
                    (item.get("diagnostic") or {}).get("code") == "IMAGE_BODY_INVALID")
    packages.extend(item["diagnostic"] for failure in failures for item in failure["checks"]
                    if item["id"] in ("P14-REVIEW-BODY", "P14-REVIEW-EVIDENCE", "P14_SIGNOFF"))
    return ConfigError("ACCEPTANCE_GATE_FAILED", acceptance_failure_detail(failures),
                       diagnostic={"diagnostics": packages} if packages else {})


def acceptance_failure_detail(failures):
    parts = []
    for failure in failures:
        codes = []
        for item in failure["checks"]:
            diagnostic = item.get("diagnostic") or {}
            if item.get("id") == "P10_IMAGE_PROMPT":
                codes.append(item["record_id"] + ":" + diagnostic["code"])
                continue
            if diagnostic.get("code", "").startswith("PANEL_STORYBOARD_DEPENDENCY_"):
                codes.append(diagnostic["id"] + ":" + diagnostic["code"])
                continue
            codes.append(str(item.get("id", "?")) + ":" + str(diagnostic.get("code", item.get("status", "?"))))
        parts.append("%s/%s [%s]" % (failure["phase"], failure["workline"], ", ".join(codes[:12])))
    return "; ".join(parts)


def check_prompt_references(prompt, references):
    """Text-stage structural checks only; never require media existence."""
    from production_state import ConfigError
    if not isinstance(prompt, str) or not prompt.strip() or not isinstance(references, list):
        raise ConfigError("INVALID_PROMPT_RECORD", "expected prompt and reference list")
    checks = []
    def check(key, ok):
        checks.append({"id": key, "status": "PASS" if ok else "FAIL"})
    ids = set()
    for ref in references:
        if not isinstance(ref, dict):
            check("REFERENCE_RECORD", False)
            continue
        asset, role, status = ref.get("asset"), ref.get("role"), ref.get("status")
        valid = all(isinstance(x, str) and x.strip() for x in (asset, role))
        valid = valid and status in ("planned", "available", "bound")
        check("REFERENCE_RECORD", valid)
        if not valid:
            continue
        ids.add(asset)
        if status == "planned":
            check("PLANNED_NOT_BOUND", not ref.get("slot") and not ref.get("file"))
        elif status == "bound":
            check("BOUND_METADATA", bool(ref.get("slot") and ref.get("file")))
    tokens = re.findall(r"\[REF:([^\[\]]+)\]", prompt)
    check("REFERENCE_MAPPING", all(token in ids for token in tokens))
    remainder = re.sub(r"\[REF:[^\[\]]+\]", "", prompt)
    check("TEMPLATE_VARIABLES", not re.search(r"〔|〕|\[REF:|\{\{.*?\}\}", remainder))
    return checks
def scoped_artifacts(records, workline, ownership):
    """Use explicit ownership only; shared records require explicit designation."""
    from production_state import ConfigError
    if not isinstance(workline, str) or not workline or workline == "shared":
        raise ConfigError("INVALID_WORKLINE", str(workline))
    by_id = {}
    for record in records:
        key = record.get("artifact_id")
        if not key or key in by_id:
            raise ConfigError("ARTIFACT_ID_INVALID", str(key))
        by_id[key] = record
    if set(ownership) - set(by_id):
        raise ConfigError("UNKNOWN_OWNERSHIP_ID", str(sorted(set(ownership) - set(by_id))))
    from production_project import shared_with
    selected, unresolved, excluded = [], [], []
    for key, record in by_id.items():
        owner = ownership.get(key, record.get("workline"))
        grants = shared_with(record)
        if owner in (workline, "shared") or (owner and workline in grants):
            selected.append(record)
        elif not owner:
            unresolved.append(key)
        else:
            excluded.append(key)
    return {"artifacts": selected, "unresolved": unresolved, "excluded": excluded}


def dependency_checks(records, workline, ownership):
    from production_project import shared_with
    checks = []
    owners = [(a, ownership.get(a["artifact_id"],a.get("workline"))) for a in records]
    for record, owner in owners:
        if owner not in (workline,"shared"):
            continue
        for dep in record.get("depends_on", []) or []:
            if isinstance(dep, str):
                dep = {"artifact_id": dep}
            if not isinstance(dep, dict) or not isinstance(dep.get("artifact_id"), str):
                checks.append({"id": "ARTIFACT_DEPENDENCY", "status": "FAIL",
                               "artifact_id": record["artifact_id"], "dependency": None})
                continue
            key = dep["artifact_id"]
            if dep.get("historical"):
                checks.append({"id": "ARTIFACT_DEPENDENCY", "status": "UNVERIFIED",
                               "artifact_id": record["artifact_id"], "dependency": key,
                               "reason": "HISTORICAL_DEPENDENCY_NOT_RECHECKED"})
                continue
            candidates=[(a,o) for a,o in owners if a["artifact_id"]==key]
            local=[(a,o) for a,o in candidates if o in (owner,"shared")]
            visible=[(a,o) for a,o in candidates if o and owner in shared_with(a)]
            matches=local or visible
            if len(matches)!=1:
                status="UNVERIFIED" if not matches and any(o is None for _,o in candidates) else "FAIL"
            else:
                target,target_owner=matches[0]
                cross=target_owner not in (owner,"shared")
                if cross and (dep.get("shared") is not True or owner not in shared_with(target)):
                    status = "FAIL"
                elif target.get("status") != "accepted":
                    status = "FAIL"
                elif dep.get("version") and target.get("version") != dep["version"]:
                    status = "FAIL"
                elif not dep.get("version") and not target.get("version"):
                    status = "UNVERIFIED"
                else:
                    status = "PASS"
            result={"id": "ARTIFACT_DEPENDENCY", "status": status,
                    "artifact_id": record["artifact_id"], "dependency": key}
            if not dep.get("version"):
                result["version_unpinned"] = True
                if status == "PASS":
                    result["reason"] = "UNPINNED_VERSION_RESOLVED_TO_ACCEPTED"
            checks.append(result)
    return checks


def speech_origins(root, local, source):
    """Reuse the source coverage mapping and ordered consumption for actual readings."""
    covered, spoken = _segment_sources(local)
    inventory = next((r["payload"] for r in local if r["kind"] == "inventory"), {})
    notes = _source_notes(root, local)
    errors, groups, origins = [], {}, {}
    def report(*args):
        errors.append(args)
    scenes = _source_map(source, inventory, set(inventory.get("scene_ids", [])) or
                         {key[1] for key in covered}, notes, report)
    if errors or any(x["kind"] in ("scope", "unit") for x in source["unresolved"]):
        return {}
    for scene in scenes:
        ident = scene["scene_id"]
        unit = scene["unit"] or inventory.get("scene_unit_map", {}).get(ident)
        keys = [k for k in spoken if k[1] == ident and (not unit or unit == k[0])]
        if len(keys) != 1:
            continue
        expected = groups.setdefault(keys[0], [])
        for item in source["utterances"]:
            if not scene["first_line"] <= item["first_line"] <= scene["last_line"]:
                continue
            if item["uncertain"]:
                match = _speech_decision(item, notes)
                if not match:
                    return {}
                if match["action"] == "排除":
                    continue
                item = dict(item, speaker=match["target"])
            expected.append(item)
    for key, expected in groups.items():
        errors.clear()
        pairs = _consume_speech(expected, spoken[key], "P13", report)
        # A missing later line is an upstream obligation, not a defect in a matched prefix.
        if any(code != "SOURCE_SPEECH_MISSING" or remaining for _,code,_,remaining in errors):
            continue
        for item, part in pairs:
            fragments = [p["text"] for original,p in pairs if original is item]
            if "".join(fragments) == item["text"]:
                origins[part["target"]] = dict(unit=key[0], scene_id=key[1], first_line=item["first_line"],
                    last_line=item["last_line"], occurrence=item["occurrence"], speaker=item["speaker"],
                    sha256=source["scope"]["sha256"])
    return origins


def batch_projection(path, wl, request):
    """Derive source bounds from the approved catalog, never from caller offsets."""
    from production_project import ReadScope
    from production_resources import ROOT, index
    from production_state import Error
    units, phase, tid = request["unit_ids"], request["phase"], request["task"]
    if (not isinstance(units, list) or not units or not all(isinstance(u, str) and u and "," not in u for u in units)
            or request["purpose"] not in ("produce", "review", "accept")
            or not tid.startswith("N2D-" + phase + "-")
            or tid not in index(ROOT, "task-definitions.json", "tasks")):
        raise Error("INVALID_BATCH", str(request))
    scene = request.get("scene")
    if scene is not None and request["purpose"] == "accept":
        raise Error("BATCH_WHOLE_UNIT_REQUIRED", scene)
    selection = ReadScope(path, wl, ",".join(units), scene, phase)
    selected = selection.report["selected"]
    value = dict(task=tid, purpose=request["purpose"], unit_ids=units, scene=scene,
                 catalog_id=selection.report["roster"]["decision"], script_sha256=selection.script["sha256"],
                 scenes=[{k: s[k] for k in ("unit", "scene_id", "first_line", "last_line")}
                         for s in selected["scenes"]])
    return selection, value


def bound_batch(path, grant):
    from production_state import Error
    target = grant["scope"]
    selection, value = batch_projection(path, target["workline"], dict(grant["value"], phase=target["phase"]))
    if value != grant["value"] or selection.script["revision"] != target["revision"]:
        raise Error("BATCH_SCOPE_CHANGED", grant["decision_id"])
    return selection


def batch_evidence(path, state, grant, selection, verified, review, edges):
    """Repeated at acceptance, recovery and downstream use. No persisted PASS flag."""
    from production_state import Error, _snapshot
    from production_project import ReadScope
    phase, wl = grant["scope"]["phase"], grant["scope"]["workline"]
    units = grant["value"]["unit_ids"]
    pairs = [(b["left"], b["right"]) for b in selection.report["boundaries"]
             if b["left"] in units and b["right"] in units]
    if (not isinstance(edges, list) or len(edges) != len(pairs)
            or any(not isinstance(e, dict) or (e.get("left"), e.get("right")) != pair
                   or not isinstance(e.get("evidence"), str) or not e["evidence"].strip()
                   for e, pair in zip(edges, pairs))):
        raise Error("BATCH_EDGE_REQUIRED", str(pairs))
    if not isinstance(review, str) or not review.strip():
        raise Error("BATCH_REVIEW_REQUIRED", phase)
    upstream = batch_inputs(state, selection, verified)
    checks = check_selection(path, selection)["checks"]
    failed = [c for c in checks if c["status"] != "PASS"]
    if failed or not checks or selection.issues:
        raise Error("BATCH_GATE_FAILED", str(failed[:3] or selection.issues))
    artifacts = {(a["workline"], a["artifact_id"]): a for a in state["artifacts"]}
    stamps, pins = {}, set()
    for uid in units:
        local = selection if len(units) == 1 else ReadScope(path, wl, uid, phase=phase)
        versions = []
        for row in local.rows:
            key = row["scope"]["workline"], row["source_locator"]["artifact_id"]
            pins.add((*key, _snapshot(artifacts[key])))
            versions.append([*key, row["id"], row["version"], row["record_sha256"]])
        if not versions or local.issues:
            raise Error("BATCH_EVIDENCE_MISSING", uid)
        stamps[uid] = _snapshot(sorted(versions))
    return dict(scope_id=grant["decision_id"], grant=grant["value"], units=stamps,
                already_global=any(p["phase"] == phase and p["lifecycle"] == "accepted" for p in state["phases"]),
                pins=[list(pin) for pin in sorted(pins)], edges=edges, review=review,
                upstream=sorted(set(upstream.values())), checks=_snapshot([(c.get("unit"), c["id"]) for c in checks]))


def batch_status(path, state):
    from production_decisions import batch_history
    grants, active = batch_history(state)
    verified, invalid = [], []
    for receipt in active.values():
        value = receipt["value"]
        grant = grants[value["scope_id"]]
        try:
            selection = bound_batch(path, grant)
            current = batch_evidence(path, state, grant, selection, verified, value["review"], value["edges"])
            if current == value:
                verified.append(receipt)
                continue
            code = "BATCH_EVIDENCE_CHANGED"
        except (ValueError, OSError, KeyError, TypeError) as exc:
            code = getattr(exc, "code", "BATCH_EVIDENCE_MISSING")
        invalid.append(dict(receipt_id=receipt["decision_id"], code=code))
    return verified, invalid


def batch_inputs(state, selection, verified):
    phase, wl = selection.report["phase"], selection.report["workline"]
    units = list(selection.views)
    pairs = [(b["left"], b["right"]) for b in selection.report["boundaries"]
             if b["left"] in units and b["right"] in units]
    from production_state import Error
    upstream = {}
    for p in state["phases"]:
        prior = p["phase"]
        if prior >= phase or p["lifecycle"] == "accepted":
            continue
        candidates = [r for r in verified if r["scope"]["phase"] == prior and r["scope"]["workline"] == wl]
        for group in [(u,) for u in units] + pairs:
            match = next((r for r in candidates if all(u in r["value"]["units"] for u in group)), None)
            if not match:
                raise Error("BATCH_UPSTREAM_REQUIRED", str((prior, group)))
            upstream[prior, group] = match["decision_id"]
        for view in selection.views.values():
            view.batch_inputs = getattr(view, "batch_inputs", set()) | {prior}
    return upstream
