"""P14 delivery coverage and derived text-package compiler.

The package is a view over explicit source references, not a second editable
fact store. It validates declared targets and batch order without inferring
creative completeness or media readiness.
"""
from n2d_core import ConfigError

STATUSES = ("planned", "reviewed", "accepted", "not_applicable")
REQUIRED_REF = ("scope", "artifact_id", "revision")


def _diagnostic(code, location, detail="", severity="error"):
    return {"code": code, "location": location, "detail": detail, "severity": severity}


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
    for i, target in enumerate(expected):
        loc = f"expected_targets[{i}]"
        if not isinstance(target, dict) or not isinstance(target.get("id"), str) or not target["id"].strip():
            diagnostics.append(_diagnostic("INVALID_TARGET", loc))
            continue
        if target["id"] in target_ids:
            diagnostics.append(_diagnostic("DUPLICATE_EXPECTED_TARGET", loc, target["id"]))
        target_ids.append(target["id"])
        if target.get("status", "planned") not in STATUSES:
            diagnostics.append(_diagnostic("INVALID_TARGET_STATUS", loc))
    catalog = data.get("source_catalog")
    if not isinstance(catalog, list):
        diagnostics.append(_diagnostic("SOURCE_CATALOG_UNAVAILABLE", "source_catalog",
                                       "Provide exact records from the shared project query index"))
        catalog = []
    catalog_keys = set()
    for i, source in enumerate(catalog):
        if not isinstance(source, dict) or not isinstance(source.get("scope"), dict):
            diagnostics.append(_diagnostic("INVALID_SOURCE_CATALOG_ENTRY", f"source_catalog[{i}]"))
            continue
        catalog_keys.add((source["scope"].get("project"), source["scope"].get("workline"),
                          source.get("artifact_id"), source.get("revision"), source.get("record_id")))
    batches = data.get("ordered_batches")
    if not isinstance(batches, list) or not batches:
        diagnostics.append(_diagnostic("MISSING_BATCHES", "ordered_batches"))
        batches = []
    batch_ids, seen_targets, refs_seen = set(), [], set()
    rendered_batches = []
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
            ref = item.get("ref")
            if not isinstance(ref, dict) or not all(ref.get(k) for k in REQUIRED_REF) or not isinstance(ref.get("scope"), dict):
                diagnostics.append(_diagnostic("INVALID_REFERENCE", rloc))
                continue
            if ref["scope"].get("project") != scope.get("project"):
                diagnostics.append(_diagnostic("CROSS_PROJECT_REFERENCE", rloc))
            ref_workline = ref["scope"].get("workline")
            if ref_workline and ref_workline != scope.get("workline") and item.get("shared") is not True:
                diagnostics.append(_diagnostic("CROSS_WORKLINE_REFERENCE", rloc, str(ref_workline)))
            identity = (ref["scope"].get("project"), ref_workline, ref["artifact_id"],
                        ref.get("record_id"), ref.get("selector"))
            resolved = any(
                key[:4] == (ref["scope"].get("project"), ref_workline, ref["artifact_id"], ref["revision"])
                and (ref.get("record_id") is None or key[4] == ref.get("record_id"))
                for key in catalog_keys)
            if not resolved:
                diagnostics.append(_diagnostic("UNRESOLVED_REFERENCE", rloc,
                                               "No source record matches scope, artifact, revision and optional record_id"))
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
    missing = [key for key in target_ids if key not in seen_targets]
    for key in missing:
        diagnostics.append(_diagnostic("MISSING_TARGET_COVERAGE", "expected_targets", key))
    covered = [key for key in target_ids if key in seen_targets]
    errors = [d for d in diagnostics if d["severity"] == "error"]
    warnings = [d for d in diagnostics if d["severity"] == "warning"]
    return {"status": "ERROR" if errors else "PARTIAL" if warnings else "OK",
            "diagnostics": diagnostics,
            "coverage": {"targets": len(target_ids), "covered": len(covered),
                         "missing": len(missing), "batches": len(rendered_batches),
                         "references": len(refs_seen)},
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
