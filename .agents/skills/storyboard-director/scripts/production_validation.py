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



def video_release_checks(config_path, data, workline, phase):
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
        from production_resources import resolve_video_model
        try:
            selection = resolve_video_model(project_config=data)
        except ConfigError as exc:
            checks.append({"id": "VIDEO_MODEL_CONFIRMED", "status": "FAIL",
                           "diagnostic": {"code": exc.code, "detail": str(exc)}})
        else:
            checks.append({"id": "VIDEO_MODEL_CONFIRMED",
                           "status": "PASS" if selection["status"] == "registered" else "FAIL",
                           "model_key": selection["key"], "model_status": selection["status"]})
    from production_project import records as read_records
    from production_compile import compile_registered
    _, _, rows, _ = read_records(config_path, workline)
    segments = [r for r in rows if r["kind"] == "generation_segment"
                and r["scope"].get("workline") == workline]
    if not segments:
        checks.append({"id": "VIDEO_CAPACITY", "status": "UNVERIFIED",
                       "diagnostic": {"code": "NO_GENERATION_SEGMENTS",
                                      "detail": "no registered P12 generation_segment to evaluate"}})
    for row in segments:
        try:
            result, _ = compile_registered("video", config_path, workline,
                                            row["source_locator"]["artifact_id"], row["id"])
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
def validate_configured(config_path, part, phase, workline=None, *, project_manifest=None, paired_artifacts=None):
    from production_state import ConfigError, inside, load_config, read_json, script_path, checked_state
    data, root = load_config(config_path)
    if part != "production" or phase not in data["scope"]["enabled_phases"]:
        raise ConfigError("PHASE_OUTSIDE_PART", phase)
    state = checked_state(data, read_json(inside(root, data["state_file"])), root, workline)
    checks = [{"id": "STATE_SCOPE", "status": "PASS"}]
    if part == "production":
        script = script_path(root, data)
        checks.append({"id": "SCRIPT_INPUT", "status": "PASS" if script.stat().st_size else "FAIL",
                       "path": str(script)})
        # Authorization and scope are user decisions, not inferred from truthy config text.
        from production_decisions import decision_for
        decision_values = {"scope": data["script_input"]["scope"],
                           "production_requirements": data["production_spec"],
                           "authorization": data["scope"].get("authorization_note")}
        for key, value in decision_values.items():
            decision = decision_for(state.get("decisions", []), key,
                                    {"project": data["production_project_id"]})
            if value and decision is not None and decision.get("value") == value:
                checks.append({"id": key.upper(), "status": "PASS"})
            else:
                checks.append({"id": key.upper(), "status": "UNVERIFIED",
                               "diagnostic": {"code": "USER_DECISION_RECORD_REQUIRED",
                                              "detail": key + " requires a matching source=user decision record"}})
    if project_manifest is not None or paired_artifacts is not None:
        if (part != "production" or not workline or not workline.strip() or workline == "shared"
                or not project_manifest or not paired_artifacts or any(not key.strip() for key in paired_artifacts)):
            raise ConfigError("INVALID_REGISTRATION_SCOPE", "production workline, project manifest and artifact IDs required")
        checks.extend(paired_registration_checks(root, data["production_project_id"], state, phase, workline,
                                                 project_manifest, paired_artifacts))
    if part == "production" and phase != "P10":
        if not workline:
            checks.append({"id": "UPSTREAM_WORKLINE", "status": "UNVERIFIED"})
        else:
            from production_project import records as read_records
            _, _, indexed, diagnostics = read_records(config_path, workline)
            enabled = {p["phase"]:p for p in state["phases"]}
            for number in range(10, int(phase[1:])):
                upstream = f"P{number}"
                if upstream not in enabled:
                    continue
                accepted = enabled[upstream]["lifecycle"]=="accepted" and enabled[upstream]["review_status"]=="accepted"
                owned = [r for r in indexed if r["scope"]["workline"]==workline and
                         r["source_locator"]["record_path"].startswith(f"records/{workline}/{upstream}/")]
                checks.append({"id":"INPUT_"+upstream,
                               "status": "UNVERIFIED" if accepted and owned else "FAIL",
                               "diagnostic": ({"code":"ACCEPTED_RECHECK_REQUIRED",
                                               "detail":"state says accepted; actual gate recomputation is not implemented"}
                                              if accepted and owned else None)})
            # Artifact-level release/dependency gates remain separate from the
            # record-level build graph; they do not select or read source files.
            checks.extend(dependency_checks(state["artifacts"],workline,{}))
            blocking={"CROSS_WORKLINE_REFERENCE","UNRESOLVED_REFERENCE","STALE_REFERENCE",
                      "REFERENCE_ARTIFACT_MISMATCH","AMBIGUOUS_REFERENCE"}
            for issue in diagnostics:
                checks.append({"id":issue["code"],"status":"FAIL" if issue["code"] in blocking else "UNVERIFIED",
                               "diagnostic":issue})
    if part == "production" and phase not in ("P10", "P11") and workline:
        checks.extend(video_release_checks(config_path, data, workline, phase))
    return {"project_id": data["production_project_id"], "part": part, "phase": phase, "checks": checks}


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

