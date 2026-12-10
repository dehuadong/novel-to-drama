"""P14 delivery coverage and derived text-package compiler.

The package is a view over explicit source references, not a second editable
fact store. It validates declared targets and batch order without inferring
creative completeness or media readiness.
"""
from n2d_core import ConfigError

STATUSES = ("planned", "reviewed", "accepted", "not_provided", "not_applicable")
REQUIRED_REF = ("scope", "artifact_id", "revision")


def _diagnostic(code, location, detail="", severity="error"):
    return {"code": code, "location": location, "detail": detail, "severity": severity}


def _valid_style_baseline(value):
    import re
    if not isinstance(value, dict) or set(value) != {"id", "version", "sha256", "branch", "hybrid_roles"}:
        return False
    if not all(isinstance(value[k], str) and value[k].strip() for k in ("id", "version", "sha256")):
        return False
    if not re.fullmatch(r"[0-9a-f]{64}", value["sha256"]):
        return False
    if value["branch"] is not None and value["branch"] not in ("live_action", "animation_2d", "animation_3d", "hybrid"):
        return False
    roles = value["hybrid_roles"]
    return roles is None or (isinstance(roles, dict) and set(roles) == {"character", "background"}
                             and all(isinstance(v, str) and v.strip() for v in roles.values()))


def _selector_exists(payload, selector):
    """Resolve a conservative JSON-pointer selector within a record payload."""
    if not isinstance(selector, str) or not selector.startswith("/") or selector == "/":
        return False
    current = payload
    for raw in selector[1:].split("/"):
        token = raw.replace("~1", "/").replace("~0", "~")
        if isinstance(current, dict) and token in current:
            current = current[token]
        elif isinstance(current, list) and token.isdigit() and int(token) < len(current):
            current = current[int(token)]
        else:
            return False
    return True


def validate_package(data):
    diagnostics = []
    if not isinstance(data, dict) or type(data.get("schema_version")) is not int or data.get("schema_version") != 1:
        return {"status": "ERROR", "diagnostics": [_diagnostic("INVALID_SCHEMA", "schema_version")],
                "coverage": {"targets": 0, "covered": 0, "batches": 0, "references": 0}}
    scope = data.get("scope")
    if not isinstance(scope, dict) or not all(isinstance(scope.get(k), str) and scope[k].strip()
                                               for k in ("project", "workline")):
        diagnostics.append(_diagnostic("INVALID_SCOPE", "scope", "project and workline are required"))
        scope = {}
    expected = data.get("expected_targets")
    if not isinstance(expected, list) or not expected:
        diagnostics.append(_diagnostic("MISSING_EXPECTED_TARGETS", "expected_targets",
                                       "Declare the approved delivery target range explicitly"))
        expected = []
    target_ids = []
    target_status = {}
    for i, target in enumerate(expected):
        loc = f"expected_targets[{i}]"
        if not isinstance(target, dict) or not isinstance(target.get("id"), str) or not target["id"].strip():
            diagnostics.append(_diagnostic("INVALID_TARGET", loc))
            continue
        if target["id"] in target_ids:
            diagnostics.append(_diagnostic("DUPLICATE_EXPECTED_TARGET", loc, target["id"]))
        target_ids.append(target["id"])
        status = target.get("status", "planned")
        if status not in STATUSES:
            diagnostics.append(_diagnostic("INVALID_TARGET_STATUS", loc))
        target_status[target["id"]] = status
    catalog = data.get("source_catalog")
    if not isinstance(catalog, list):
        diagnostics.append(_diagnostic("SOURCE_CATALOG_UNAVAILABLE", "source_catalog",
                                       "Provide exact records from the shared project query index"))
        catalog = []
    catalog_entries = []
    for i, source in enumerate(catalog):
        if not isinstance(source, dict) or not isinstance(source.get("scope"), dict):
            diagnostics.append(_diagnostic("INVALID_SOURCE_CATALOG_ENTRY", f"source_catalog[{i}]"))
            continue
        catalog_entries.append(source)
    batches = data.get("ordered_batches")
    if not isinstance(batches, list) or not batches:
        diagnostics.append(_diagnostic("MISSING_BATCHES", "ordered_batches"))
        batches = []
    batch_ids, seen_targets, refs_seen, mapped_targets = set(), [], set(), set()
    rendered_batches = []
    style_baselines = {}
    for i, batch in enumerate(batches):
        loc = f"ordered_batches[{i}]"
        if not isinstance(batch, dict) or not isinstance(batch.get("id"), str) or not batch["id"].strip():
            diagnostics.append(_diagnostic("INVALID_BATCH", loc))
            continue
        batch_id = batch["id"]
        if batch_id in batch_ids:
            diagnostics.append(_diagnostic("DUPLICATE_BATCH", loc, batch_id))
        batch_ids.add(batch_id)
        ids = batch.get("target_ids")
        if not isinstance(ids, list) or not ids:
            diagnostics.append(_diagnostic("BATCH_WITHOUT_TARGETS", loc))
            ids = []
        for target_id in ids:
            if not isinstance(target_id, str) or target_id not in target_ids:
                diagnostics.append(_diagnostic("UNKNOWN_BATCH_TARGET", loc, str(target_id)))
                continue
            if target_id in seen_targets:
                diagnostics.append(_diagnostic("DUPLICATE_TARGET_COVERAGE", loc, target_id))
            seen_targets.append(target_id)
        refs = batch.get("artifact_refs", [])
        if not isinstance(refs, list):
            diagnostics.append(_diagnostic("INVALID_ARTIFACT_REFS", loc))
            refs = []
        texts = []
        for j, item in enumerate(refs):
            rloc = f"{loc}.artifact_refs[{j}]"
            if not isinstance(item, dict):
                diagnostics.append(_diagnostic("INVALID_ARTIFACT_REF", rloc))
                continue
            covers = item.get("covers_target_ids")
            if not isinstance(covers, list) or not covers:
                diagnostics.append(_diagnostic("MISSING_TARGET_SOURCE_MAPPING", rloc,
                                               "Each source reference must explicitly map to one or more batch targets"))
                covers = []
            for target_id in covers:
                if target_id not in ids:
                    diagnostics.append(_diagnostic("SOURCE_MAPPING_OUTSIDE_BATCH", rloc, str(target_id)))
                elif target_status.get(target_id) in ("not_applicable", "not_provided"):
                    diagnostics.append(_diagnostic(
                        "NOT_APPLICABLE_TARGET_MAPPED" if target_status.get(target_id) == "not_applicable"
                        else "NOT_PROVIDED_TARGET_MAPPED", rloc, target_id))
                else:
                    mapped_targets.add(target_id)
            ref = item.get("ref")
            if not isinstance(ref, dict) or not all(ref.get(k) for k in REQUIRED_REF) or not isinstance(ref.get("scope"), dict):
                diagnostics.append(_diagnostic("INVALID_REFERENCE", rloc))
                continue
            if ref["scope"].get("project") != scope.get("project"):
                diagnostics.append(_diagnostic("CROSS_PROJECT_REFERENCE", rloc))
            ref_workline = ref["scope"].get("workline")
            identity = (ref["scope"].get("project"), ref_workline, ref["artifact_id"],
                        ref.get("record_id"), ref.get("selector"))
            matches = [source for source in catalog_entries
                       if source["scope"].get("project") == ref["scope"].get("project")
                       and source["scope"].get("workline") == ref_workline
                       and source.get("artifact_id") == ref["artifact_id"]
                       and source.get("revision") == ref["revision"]
                       and (ref.get("record_id") is None or source.get("record_id") == ref.get("record_id"))]
            if not matches:
                diagnostics.append(_diagnostic("UNRESOLVED_REFERENCE", rloc,
                                               "No source record matches scope, artifact, revision and optional record_id"))
            elif len(matches) > 1 and ref.get("record_id") is None:
                diagnostics.append(_diagnostic("AMBIGUOUS_REFERENCE", rloc,
                                               "Specify record_id or a narrower stable selector"))
            else:
                source = matches[0]
                payload = source.get("payload")
                if isinstance(payload, dict) and payload.get("kind") == "bgm_cue":
                    from n2d_audio import validate_cue
                    for field in validate_cue(payload):
                        diagnostics.append(_diagnostic("INVALID_CUE_FIELD", rloc, field))
                if isinstance(payload, dict) and payload.get("kind") == "generation_segment":
                    from n2d_audio import KINDS
                    segment = payload.get("segment")
                    sound_refs = segment.get("sound_refs", []) if isinstance(segment, dict) else []
                    if not isinstance(sound_refs, list):
                        diagnostics.append(_diagnostic("INVALID_P12_SOUND_REFS", rloc))
                        sound_refs = []
                    for sound in sound_refs:
                        if not isinstance(sound, dict) or not isinstance(sound.get("scope"), dict):
                            diagnostics.append(_diagnostic("UNRESOLVED_P12_SOUND_REF", rloc))
                            continue
                        candidates = [entry for entry in catalog_entries
                                      if entry["scope"] == sound["scope"]
                                      and entry["scope"].get("project") == scope.get("project")
                                      and entry.get("artifact_id") == sound.get("artifact_id")
                                      and entry.get("revision") == sound.get("revision")
                                      and (sound.get("record_id") is None or entry.get("record_id") == sound["record_id"])
                                      and (sound.get("sha256") is None or entry.get("sha256") == sound["sha256"])
                                      and isinstance(entry.get("payload"), dict)
                                      and entry["payload"].get("kind") in KINDS
                                      and (entry["scope"].get("workline") == scope.get("workline")
                                           or entry.get("access", {}).get("shared") is True)]
                        if not candidates:
                            diagnostics.append(_diagnostic("UNRESOLVED_P12_SOUND_REF", rloc))
                style_group = item.get("style_group", "default")
                if not isinstance(style_group, str) or not style_group.strip():
                    diagnostics.append(_diagnostic("INVALID_STYLE_GROUP", rloc))
                    style_group = "default"
                if item.get("style_required") is True and (not isinstance(payload, dict) or "style_baseline" not in payload):
                    diagnostics.append(_diagnostic("MISSING_STYLE_BASELINE", rloc))
                if style_group != "default" and not (isinstance(item.get("style_group_reason"), str) and item["style_group_reason"].strip()):
                    diagnostics.append(_diagnostic("MISSING_STYLE_GROUP_REASON", rloc))
                if isinstance(payload, dict) and "style_baseline" in payload:
                    baseline = payload["style_baseline"]
                    if not _valid_style_baseline(baseline):
                        diagnostics.append(_diagnostic("INVALID_STYLE_BASELINE", rloc))
                    else:
                        style_baselines.setdefault(style_group, []).append((rloc, baseline))
                if ref_workline and ref_workline != scope.get("workline"):
                    if item.get("shared") is not True or source.get("access", {}).get("shared") is not True:
                        diagnostics.append(_diagnostic("CROSS_WORKLINE_REFERENCE", rloc,
                                                       "Cross-workline access is not authorized by the project index"))
                if source.get("sha256") and not ref.get("sha256"):
                    diagnostics.append(_diagnostic("UNPINNED_REFERENCE", rloc,
                                                   "Indexed source has a content digest; pin sha256 to freeze the exact input",
                                                   "warning"))
                elif ref.get("sha256") and ref["sha256"] != source.get("sha256"):
                    diagnostics.append(_diagnostic("STALE_REFERENCE", rloc,
                                                   "Source content digest differs from the referenced revision"))
                if ref.get("selector") is not None:
                    if not _selector_exists(source.get("payload"), ref["selector"]):
                        diagnostics.append(_diagnostic("UNRESOLVED_SELECTOR", rloc,
                                                       f"Selector not found in indexed record: {ref['selector']}"))
            if identity in refs_seen:
                diagnostics.append(_diagnostic("DUPLICATE_ARTIFACT_REFERENCE", rloc))
            refs_seen.add(identity)
            baselines = data.get("baseline_refs", {})
            if not isinstance(baselines, dict):
                diagnostics.append(_diagnostic("INVALID_BASELINE_REFS", "baseline_refs"))
                baselines = {}
            expected_version = baselines.get(item.get("baseline_key", ""))
            if expected_version and expected_version != ref["revision"]:
                diagnostics.append(_diagnostic("STALE_REFERENCE", rloc,
                                               f"expected {expected_version}; found {ref['revision']}"))
            content = item.get("execution_text")
            if not isinstance(content, str) or not content.strip():
                diagnostics.append(_diagnostic("EXECUTION_TEXT_UNAVAILABLE", rloc,
                                               "Reference is recorded but no verified executable text was supplied",
                                               "warning"))
            else:
                texts.append(content.strip())
        rendered_batches.append({"id": batch_id, "target_ids": ids, "texts": texts})
    applicable_targets = [key for key in target_ids if target_status.get(key) not in ("not_applicable", "not_provided")]
    missing = [key for key in applicable_targets if key not in seen_targets]
    for key in missing:
        diagnostics.append(_diagnostic("MISSING_TARGET_COVERAGE", "expected_targets", key))
    unmapped = [key for key in applicable_targets if key in seen_targets and key not in mapped_targets]
    for key in unmapped:
        diagnostics.append(_diagnostic("TARGET_WITHOUT_SOURCE_MAPPING", "expected_targets", key))
    covered = [key for key in applicable_targets if key in seen_targets and key in mapped_targets]
    not_applicable = [key for key in target_ids if target_status.get(key) == "not_applicable"]
    not_provided = [key for key in target_ids if target_status.get(key) == "not_provided"]
    for key in not_provided:
        diagnostics.append(_diagnostic("TARGET_NOT_PROVIDED", "expected_targets", key, "warning"))
    for group in style_baselines.values():
        first = group[0][1]
        for location, baseline in group[1:]:
            if baseline != first:
                diagnostics.append(_diagnostic("STYLE_INHERITANCE_MISMATCH", location, "Referenced visual style baselines differ"))
    errors = [d for d in diagnostics if d["severity"] == "error"]
    warnings = [d for d in diagnostics if d["severity"] == "warning"]
    return {"status": "ERROR" if errors else "PARTIAL" if warnings else "OK",
            "diagnostics": diagnostics,
            "coverage": {"targets": len(target_ids), "covered": len(covered),
                         "missing": len(missing), "unmapped": len(unmapped), "not_applicable": len(not_applicable),
                         "not_provided": len(not_provided), "unindexed_sources": 0, "batches": len(rendered_batches), "references": len(refs_seen)},
            "rendered_batches": rendered_batches}


def compile_package(data):
    validation = validate_package(data)
    if validation["status"] == "ERROR":
        raise ConfigError("PACKAGE_STRUCTURE_INVALID",
                          ", ".join(d["code"] for d in validation["diagnostics"] if d["severity"] == "error"))
    lines = []
    for batch in validation["rendered_batches"]:
        lines.append(f"## {batch['id']}")
        if not batch["texts"]:
            lines.append("本批次已登记来源引用，但当前未提供可验证的执行正文；不得将其视为已汇编。")
        else:
            lines.extend(batch["texts"])
        lines.append("")
    prompt = "\n".join(lines).rstrip() + "\n"
    return {"prompt": prompt, "batches": validation["rendered_batches"],
            "coverage": validation["coverage"], "diagnostics": validation["diagnostics"],
            "semantic_status": "NEEDS_REVIEW", "media_readiness": "NOT_APPLICABLE",
            "acceptance_status": "NOT_ACCEPTED"}


def apply_project_index_diagnostics(validation, index_diagnostics):
    """Preserve the difference between absent source, unindexed source and malformed index."""
    if not isinstance(index_diagnostics, list):
        return validation
    mapped = {
        "UNINDEXED_SOURCE": ("UNINDEXED_SOURCE", "warning"),
        "NO_INDEXED_RECORDS": ("NO_INDEXED_RECORDS", "warning"),
        "SELECTOR_COVERAGE_UNVERIFIED": ("SELECTOR_COVERAGE_UNVERIFIED", "warning"),
        "SCENE_COVERAGE_UNVERIFIED": ("SCENE_COVERAGE_UNVERIFIED", "warning"),
        "MALFORMED_RECORD": ("MALFORMED_INDEX_RECORD", "error"),
        "DUPLICATE_RECORD": ("DUPLICATE_INDEX_RECORD", "error"),
        "INVALID_RECORD": ("INVALID_INDEX_RECORD", "error"),
    }
    for item in index_diagnostics:
        if not isinstance(item, dict):
            continue
        code, severity = mapped.get(item.get("code"), ("PROJECT_INDEX_" + str(item.get("code", "UNKNOWN")), "error"))
        validation["diagnostics"].append(_diagnostic(
            code, item.get("path", item.get("id", "project_index")),
            item.get("detail", ""), severity))
        if code in ("UNINDEXED_SOURCE", "NO_INDEXED_RECORDS"):
            validation["coverage"]["unindexed_sources"] += 1
    errors = [d for d in validation["diagnostics"] if d["severity"] == "error"]
    warnings = [d for d in validation["diagnostics"] if d["severity"] == "warning"]
    validation["status"] = "ERROR" if errors else "PARTIAL" if warnings else "OK"
    return validation


def resolve_project_package(data, config, workline, range_id=None):
    """Resolve live package inputs and capture source guards for callers."""
    import hashlib
    from pathlib import Path
    from n2d_project import records
    from n2d_core import load_config, select_part, inside, script_path
    config_snapshot, config_root = load_config(config)
    production_part = select_part(config_snapshot, "production")
    state_path = inside(config_root, production_part["state_path"])
    source_guards = [
        {"path": str(Path(config).resolve()),
         "sha256": hashlib.sha256(Path(config).read_bytes()).hexdigest()},
        {"path": str(state_path), "sha256": hashlib.sha256(state_path.read_bytes()).hexdigest()}
    ]
    project_data, project_root, indexed, project_diagnostics = records(config, workline, range_id)
    for row in indexed:
        source_guards.append({
            "path": str(inside(project_root, row["source_locator"]["path"])),
            "sha256": row["version"]["sha256"]
        })
    script_ref_for_guard = project_data.get("inputs", {}).get("script_ref")
    if script_ref_for_guard:
        script_file = script_path(project_root, project_data)
        script_digest = hashlib.sha256(script_file.read_bytes()).hexdigest()
        source_guards.append({"path": str(script_file), "sha256": script_digest})
    if data.get("scope", {}).get("project") != project_data["project_id"] or data.get("scope", {}).get("workline") != workline:
        raise ConfigError("PACKAGE_SCOPE_MISMATCH", "package scope must match --config and --workline")
    data["source_catalog"] = [{
        "scope": row["scope"], "artifact_id": row["source_locator"]["artifact_id"],
        "revision": row["version"]["revision"], "sha256": row["version"]["sha256"],
        "record_id": row["id"], "access": row["access"], "payload": row["payload"]
    } for row in indexed]
    script_ref = project_data.get("inputs", {}).get("script_ref")
    if script_ref:
        script_file = script_path(project_root, project_data)
        script_bytes = script_file.read_bytes()
        data["source_catalog"].append({
            "scope": {"project": project_data["project_id"]},
            "artifact_id": script_ref.get("artifact_id", "script-input"),
            "revision": script_ref["revision"], "sha256": hashlib.sha256(script_bytes).hexdigest(),
            "record_id": script_ref.get("record_id", "SCRIPT"),
            "access": {"shared": True}, "payload": {"text": script_bytes.decode("utf-8")}
        })
    data["project_index_diagnostics"] = project_diagnostics
    data["resolved_source_versions"] = [{
        "scope": row["scope"], "artifact_id": row["source_locator"]["artifact_id"],
        "record_id": row["id"], "revision": row["version"]["revision"],
        "sha256": row["version"]["sha256"]
    } for row in indexed]
    if script_ref:
        data["resolved_source_versions"].append({
            "scope": {"project": project_data["project_id"]},
            "artifact_id": script_ref.get("artifact_id", "script-input"),
            "record_id": script_ref.get("record_id", "SCRIPT"),
            "revision": script_ref["revision"],
            "sha256": hashlib.sha256(script_bytes).hexdigest()
        })
    return source_guards
