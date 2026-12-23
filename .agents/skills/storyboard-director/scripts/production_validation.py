"""Production-only configured checks and prompt validation."""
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



def visual_release_checks(root, workline, rows, readiness):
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
        check = {"id": "P10_IMAGE_PROMPT", "record_id": row["id"], "figure_number": figure,
                 "source": loc, "status": "PASS"}
        try:
            if loc["path"] not in sources:
                raw = inside(root, loc["path"]).read_bytes()
                if digest(raw) != row["version"]["sha256"]:
                    raise ConfigError("STALE_REFERENCE", loc["path"])
                sources[loc["path"]] = raw.decode("utf-8")
            registered_prompt(sources[loc["path"]], row, figure)
            if figure is None:
                raise ConfigError("IMAGE_FIGURE_MISSING", row["id"])
        except ConfigError as exc:
            check.update(status="FAIL", diagnostic={"code": exc.code, "detail": str(exc),
                         "gate_id": check["id"], "field": "image_target.locator", "actual": loc["locator"],
                         "limit": {"figure_number": figure, "min_block": 1},
                         "reason": exc.code, "requirement_source": "N2D-P10-FIGURE-REGISTER",
                         "evidence": loc, "responsible_owner": "visual-asset-prompt-design",
                         "required_method": "N2D-P10-M07"})
        checks.append(check)
    return checks


def video_release_checks(config_path, data, workline, phase, *, state=None):
    """Recompute the P12 model/capacity gate from actual registered segments."""
    if int(phase[1:]) < 12 or "P12" not in data["scope"]["enabled_phases"]:
        return []
    from production_state import ConfigError
    checks = []
    reference = data.get("production_spec", {}).get("video_model")
    if not isinstance(reference, dict):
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
    _, _, rows, _ = read_records(config_path, workline, state_override=state)
    segments = [r for r in rows if r["kind"] == "generation_segment"
                and r["scope"].get("workline") == workline]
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
            checks.append({"id": "VIDEO_CAPACITY", "status": "FAIL", "record_id": row["id"],
                           "diagnostic": {"code": getattr(exc, "code", "VIDEO_CAPACITY_FAILED"),
                                          "detail": str(exc)},
                           **({"capacity_match": exc.capacity_match}
                              if getattr(exc, "capacity_match", None) is not None else {})})
        else:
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
    _, _, rows, diagnostics = read_records(config_path, workline, state_override=state)
    kinds = {"soundscape", "voice_profile", "utterance", "sound_event", "edit_link", "bgm_cue"}
    audio_rows = [row for row in rows if row.get("kind") in kinds]
    if not audio_rows:
        return [{"id": "P13_AUDIO_SOURCES", "status": "UNVERIFIED",
                 "diagnostic": {"code": "NO_AUDIO_RECORDS",
                                "detail": "no registered P13 audio records to recompute"}}]
    payload = {"schema_version": 1,
               "scope": {"project": data["production_project_id"], "workline": workline},
               "records": audio_rows}
    result = validate_audio_sources(payload, rows, diagnostics)
    if result["status"] == "OK":
        return [{"id": "P13_AUDIO_SOURCES", "status": "PASS",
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
                           "record_id": row["id"], "coverage": validation.get("coverage", {})})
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


def storyboard_acceptance_checks(data, state, workline, rows):
    """Check the recorded P11 delivery decision and per-kind panel scope coverage."""
    from production_decisions import decision_for, phase_scope
    target = phase_scope(data, state, "P11", workline)
    decisions = state.get("decisions", [])
    decision = decision_for(decisions, "storyboard_artifact", target)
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
    panel_artifacts = [artifact for artifact in state.get("artifacts", [])
                       if artifact.get("workline") == workline and artifact.get("kind") == "storyboard_panels"]
    if choice is False:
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
        require_phase_delivery(phase, workline, owned, inventory)
    except ConfigError as exc:
        return {"id": gate, "status": "UNVERIFIED", "diagnostic": {
            "code": exc.code, "detail": str(exc), "gate_id": gate, "field": "artifacts.path",
            "actual": sorted(a["path"] for a in owned if a["phase_anchor"] == "N2D-" + phase),
            "limit": str(exc), "requirement_source": "production-phase-validation.md",
            "evidence": workline, "reason": exc.code, "responsible_owner": phase,
            "required_method": "check --phase " + phase + " --workline " + workline}}
    return {"id": gate, "status": "PASS"}


def delivery_review_checks(data, state, workline, rows):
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
    checks = []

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
                    and ref.get("scope") == manifest["scope"]
                    and review["source_locator"]["path"].rsplit("/", 1)[0] == loc["path"].rsplit("/", 1)[0]):
                linked.append(review)
        if len(linked) != 1:
            unresolved("P14_REVIEW_LINK", manifest, "manifest_ref", len(linked), 1)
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
    return checks or [{"id": "P14_SIGNOFF", "status": "PASS", "decision_id": grant["decision_id"],
                       "target": mode, "media": "not_assessed" if mode == "text_only" else "review_evidence",
                       "reviews": len(reviews)}]


def validate_configured(config_path, part, phase, workline=None, *, project_manifest=None, paired_artifacts=None,
                        state_override=None, audit_unit=None, _audit_cache=None):
    from production_state import ConfigError, inside, load_config, read_json, script_path, checked_state
    if _audit_cache is not None and phase in _audit_cache:
        return _audit_cache[phase]
    data, root = load_config(config_path)
    if part != "production" or phase not in data["scope"]["enabled_phases"]:
        raise ConfigError("PHASE_OUTSIDE_PART", phase)
    state = checked_state(data, state_override if state_override is not None else
                          read_json(inside(root, data["state_file"])), root, workline)
    checks = [{"id": "STATE_SCOPE", "status": "PASS"}]
    if phase == "P10" and not workline:
        lines = acceptance_worklines(data, state, phase)
        if len(lines) == 1:
            workline = lines[0]
        else:
            checks.append({"id": "P10_WORKLINE", "status": "UNVERIFIED",
                           "diagnostic": {"code": "ACCEPTANCE_WORKLINE_REQUIRED",
                                          "detail": "select the P10 workline to verify"}})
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
            if any(d["key"] == "delivery_units" and d["scope"].get("workline") == workline
                   for d in state.get("decisions", [])):
                from production_contract import registered_duties
                scoped = indexed
                if phase == "P11":
                    _, _, scoped, _ = read_records(config_path, workline, state_override=state, include_reviews=True)
                checks.extend(registered_duties(root, data, state, phase, workline, scoped, audit_unit))
            checks.append(delivery_check(phase, workline, state, indexed))
            if phase == "P14":
                checks.extend(delivery_review_checks(data, state, workline, indexed))
            enabled = {p["phase"]: p for p in state["phases"]}
            for number in range(10, int(phase[1:])):
                upstream = f"P{number}"
                if upstream not in enabled:
                    continue
                accepted = (enabled[upstream]["lifecycle"] == "accepted"
                            and enabled[upstream]["review_status"] == "accepted")
                owned = [r for r in indexed if r["scope"]["workline"] == workline and
                         r["source_locator"]["record_path"].startswith(f"records/{workline}/{upstream}/")]
                if not accepted or not owned:
                    checks.append({"id": "INPUT_" + upstream, "status": "FAIL",
                                   "diagnostic": {"code": "UPSTREAM_NOT_ACCEPTED",
                                                  "detail": upstream + " must be accepted with registered records"}})
                    continue
                # The state flag is not evidence. Recompute the full gate set
                # for the upstream phase from its actual registered records.
                sub = validate_configured(config_path, part, upstream, workline, state_override=state, audit_unit=audit_unit, _audit_cache=_audit_cache)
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
                checks.extend(visual_release_checks(root, workline, indexed, readiness))
            if phase == "P11":
                checks.extend(storyboard_acceptance_checks(data, state, workline, indexed))
            if phase not in ("P10", "P11"):
                checks.extend(video_release_checks(config_path, data, workline, phase, state=state))
            if int(phase[1:]) >= 13:
                checks.extend(audio_release_checks(config_path, data, workline, phase, state=state))
            if int(phase[1:]) >= 14:
                checks.extend(package_release_checks(config_path, data, workline, phase, state=state))
    if part == "production" and workline:
        from production_provenance import artifact_header_checks
        checks.extend(artifact_header_checks(root, state, workline, phase))
    result = {"project_id": data["production_project_id"], "part": part, "phase": phase, "checks": checks}
    if _audit_cache is not None:
        _audit_cache[phase] = result
    return result


def acceptance_worklines(data, state, phase):
    """Worklines whose gates are entailed by a phase-level acceptance claim."""
    configured = data.get("scope", {}).get("workline") or state.get("workline")
    if configured:
        return [configured]
    return sorted({item["workline"] for item in state.get("artifacts", [])
                   if item.get("phase_anchor") == "N2D-" + phase and item.get("workline")})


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
