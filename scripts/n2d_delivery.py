"""P14 derived delivery view and independent execution-draft compiler.

No editable delivery ledger is created. The caller supplies the authorized
scope, expected targets, ordered batches, references, review evidence and
derived execution drafts; this module validates and renders that view.
"""
import re
from n2d_core import ConfigError

ROLES = {"uses", "derived_from", "represents", "covers", "continues"}


def _ref(value, scope, field):
    if not isinstance(value, dict):
        raise ConfigError("INVALID_REFERENCE", field)
    ref_scope = value.get("scope")
    if not isinstance(ref_scope, dict) or ref_scope.get("project") != scope["project"]:
        raise ConfigError("REFERENCE_SCOPE_MISMATCH", field)
    if ref_scope.get("workline", scope["workline"]) != scope["workline"]:
        raise ConfigError("REFERENCE_SCOPE_MISMATCH", field)
    if not value.get("artifact_id") or not value.get("revision"):
        raise ConfigError("INVALID_REFERENCE", field)
    if "selector" in value and not isinstance(value["selector"], (str, dict)):
        raise ConfigError("INVALID_SELECTOR", field)
    return value


def _source_index(rows, scope):
    if not isinstance(rows, list):
        raise ConfigError("INVALID_SOURCE_RECORDS", "source_records must be a list")
    index = {}
    for row in rows:
        if not isinstance(row, dict) or not isinstance(row.get("payload"), dict) or row.get("payload", {}).get("id") != row.get("id"):
            raise ConfigError("INVALID_SOURCE_RECORD", str(row))
        if row.get("scope", {}).get("project") != scope["project"] or row.get("scope", {}).get("workline") != scope["workline"]:
            raise ConfigError("REFERENCE_SCOPE_MISMATCH", str(row.get("id")))
        locator, version = row.get("source_locator"), row.get("version")
        if not isinstance(locator, dict) or not locator.get("artifact_id") or not locator.get("path"):
            raise ConfigError("MISSING_SOURCE_LOCATOR", str(row.get("id")))
        if not isinstance(version, dict) or not version.get("revision") or not re.fullmatch(r"[0-9a-f]{64}", str(version.get("sha256", ""))):
            raise ConfigError("INVALID_SOURCE_VERSION", str(row.get("id")))
        key = (locator["artifact_id"], row["id"])
        if key in index:
            raise ConfigError("DUPLICATE_SOURCE_RECORD", str(key))
        index[key] = row
    return index


def _resolve(ref, scope, index, field):
    ref = _ref(ref, scope, field)
    record_id = ref.get("record_id")
    if not record_id:
        return None
    row = index.get((ref["artifact_id"], record_id))
    if row is None:
        raise ConfigError("UNRESOLVED_REFERENCE", field)
    version = row["version"]
    if ref["revision"] != version["revision"] or ("sha256" in ref and ref["sha256"] != version["sha256"]):
        raise ConfigError("STALE_REFERENCE", field)
    return row


def compile_package(payload):
    if not isinstance(payload, dict) or payload.get("schema_version") != 1:
        raise ConfigError("INVALID_SCHEMA", "schema_version must be 1")
    scope = payload.get("scope")
    if not isinstance(scope, dict) or not scope.get("project") or not scope.get("workline"):
        raise ConfigError("MISSING_SCOPE", "project and workline are required")
    expected = payload.get("expected_targets")
    if not isinstance(expected, list) or not expected or any(not isinstance(x, str) or not x.strip() for x in expected):
        raise ConfigError("INVALID_EXPECTED_TARGETS", "expected_targets must be nonempty strings")
    if len(expected) != len(set(expected)):
        raise ConfigError("DUPLICATE_EXPECTED_TARGET", "expected_targets")
    index = _source_index(payload.get("source_records", []), scope)
    source_diagnostics = payload.get("source_diagnostics")
    if source_diagnostics is not None and not isinstance(source_diagnostics, list):
        raise ConfigError("INVALID_SOURCE_DIAGNOSTICS", "source_diagnostics")
    blocking = {"MALFORMED_RECORD", "INVALID_RECORD", "STALE_REFERENCE", "UNRESOLVED_REFERENCE",
                "REFERENCE_ARTIFACT_MISMATCH", "AMBIGUOUS_REFERENCE", "DEPENDENCY_CYCLE"}
    blocked = [item for item in (source_diagnostics or []) if isinstance(item, dict) and item.get("code") in blocking]
    if blocked:
        raise ConfigError("SOURCE_RECORDS_NOT_CLEAN", ", ".join(item["code"] for item in blocked))
    for field in ("baseline_refs", "artifact_refs", "review_refs"):
        refs = payload.get(field, [])
        if not isinstance(refs, list):
            raise ConfigError("INVALID_REFERENCE_LIST", field)
        for i, ref in enumerate(refs):
            row = _resolve(ref, scope, index, f"{field}[{i}]")
            if field == "artifact_refs" and row is None:
                raise ConfigError("RECORD_ID_REQUIRED", f"{field}[{i}]")
    artifact_ref_keys = {(ref.get("artifact_id"), ref.get("record_id"), ref.get("revision"))
                         for ref in payload.get("artifact_refs", []) if isinstance(ref, dict)}
    batches = payload.get("ordered_batches")
    if not isinstance(batches, list) or not batches:
        raise ConfigError("MISSING_BATCHES", "ordered_batches")
    batch_ids, ordered, seen = set(), [], set()
    for batch in batches:
        if not isinstance(batch, dict) or not isinstance(batch.get("id"), str) or not batch["id"].strip():
            raise ConfigError("INVALID_BATCH", str(batch))
        if batch["id"] in batch_ids:
            raise ConfigError("DUPLICATE_BATCH", batch["id"])
        batch_ids.add(batch["id"])
        targets = batch.get("target_ids")
        if not isinstance(targets, list) or not targets:
            raise ConfigError("EMPTY_BATCH", batch["id"])
        for target in targets:
            if target not in expected:
                raise ConfigError("UNEXPECTED_BATCH_TARGET", f"{batch['id']}:{target}")
            if target in seen:
                raise ConfigError("DUPLICATE_BATCH_TARGET", target)
            seen.add(target)
            ordered.append((batch["id"], target))
    missing = [target for target in expected if target not in seen]
    if missing:
        raise ConfigError("MISSING_BATCH_TARGET", ", ".join(missing))
    coverage = payload.get("coverage")
    if not isinstance(coverage, list):
        raise ConfigError("INVALID_COVERAGE", "coverage must be a list")
    coverage_by_target = {}
    for row in coverage:
        if not isinstance(row, dict) or row.get("target_id") not in expected:
            raise ConfigError("INVALID_COVERAGE_ROW", str(row))
        target = row["target_id"]
        if target in coverage_by_target:
            raise ConfigError("DUPLICATE_COVERAGE_TARGET", target)
        _resolve(row.get("artifact_ref"), scope, index, f"coverage.{target}")
        ref = row["artifact_ref"]
        if (ref.get("artifact_id"), ref.get("record_id"), ref.get("revision")) not in artifact_ref_keys:
            raise ConfigError("COVERAGE_REF_NOT_REGISTERED", target)
        coverage_by_target[target] = ref
    uncovered = [target for target in expected if target not in coverage_by_target]
    if uncovered:
        raise ConfigError("UNCOVERED_TARGET", ", ".join(uncovered))
    batch_for = {target: batch for batch, target in ordered}
    drafts = payload.get("execution_drafts")
    if not isinstance(drafts, list):
        raise ConfigError("INVALID_EXECUTION_DRAFTS", "execution_drafts must be a list")
    draft_by_target = {}
    for draft in drafts:
        if not isinstance(draft, dict) or draft.get("target_id") not in expected:
            raise ConfigError("INVALID_EXECUTION_DRAFT", str(draft))
        target = draft["target_id"]
        if target in draft_by_target:
            raise ConfigError("DUPLICATE_EXECUTION_DRAFT", target)
        if not isinstance(draft.get("prompt"), str) or not draft["prompt"].strip():
            raise ConfigError("EMPTY_EXECUTION_DRAFT", target)
        if draft.get("batch_id") != batch_for[target]:
            raise ConfigError("DRAFT_BATCH_MISMATCH", target)
        refs = draft.get("source_refs", [])
        if not isinstance(refs, list) or not refs:
            raise ConfigError("MISSING_DRAFT_SOURCE", target)
        resolved_refs = []
        for i, ref in enumerate(refs):
            resolved_refs.append(_resolve(ref, scope, index, f"execution_drafts.{target}.source_refs[{i}]"))
        coverage_ref = coverage_by_target[target]
        if not any(ref.get("artifact_id") == coverage_ref.get("artifact_id")
                   and ref.get("record_id") == coverage_ref.get("record_id")
                   and ref.get("revision") == coverage_ref.get("revision") for ref in refs):
            raise ConfigError("DRAFT_COVERAGE_SOURCE_MISMATCH", target)
        draft_by_target[target] = draft
    missing_drafts = [target for target in expected if target not in draft_by_target]
    if missing_drafts:
        raise ConfigError("MISSING_EXECUTION_DRAFT", ", ".join(missing_drafts))
    compiler_version = payload.get("compiler_version")
    if not isinstance(compiler_version, str) or not compiler_version.strip():
        raise ConfigError("MISSING_COMPILER_VERSION", "compiler_version")
    lines = ["P14派生交付包（由上游源稿编译；本包不是第二份可编辑事实源）",
             f"项目：{scope['project']}｜工作线：{scope['workline']}",
             f"编译器版本：{compiler_version}", "", "【版本基线】"]
    for ref in payload.get("baseline_refs", []):
        lines.append(f"- {ref['artifact_id']}@{ref['revision']}#{ref.get('record_id', '')}")
    lines.append("\n【交付覆盖】")
    for target in expected:
        ref = coverage_by_target[target]
        lines.append(f"- {target}｜批次：{batch_for[target]}｜来源：{ref['artifact_id']}@{ref['revision']}#{ref.get('record_id', '')}")
    lines.append("\n【独立执行稿】")
    for batch_id, target in ordered:
        draft = draft_by_target[target]
        lines.extend([f"\n### {batch_id}｜{target}", draft["prompt"].strip()])
    review_state = "REFERENCED_UNVERIFIED" if payload.get("review_refs") else "NOT_PROVIDED"
    if source_diagnostics is None:
        source_index_status = "UNVERIFIED"
        source_diagnostics = [{"code": "SOURCE_DIAGNOSTICS_NOT_PROVIDED"}]
    else:
        source_index_status = "CLEAN" if not source_diagnostics else "HAS_DIAGNOSTICS"
    lines.extend(["", "【审查与验收状态】",
                  f"- 项目源索引状态：{source_index_status}",
                  f"- 审查证据引用：{review_state}（引用存在不等于证据内容已核验）",
                  "- 专业语义审查：仍需按责任阶段完成；结构汇编通过不等于内容验收。",
                  "- 用户验收：NOT_ACCEPTED；不得由编译器自动登记accepted。",
                  "- 实际图像/视频/音频就绪：NOT_APPLICABLE；本包仅汇编文字提示词。"])
    return {"scope": scope, "prompt": "\n".join(lines),
            "coverage": {"expected_targets": len(expected), "covered_targets": len(coverage_by_target),
                         "batches": len(batches), "execution_drafts": len(draft_by_target),
                         "source_records": len(index)},
            "batch_order": [batch for batch, _ in ordered],
            "diagnostics": source_diagnostics,
            "source_index_status": source_index_status,
            "status": "OK" if source_index_status == "CLEAN" else "PARTIAL",
            "review_evidence": review_state, "semantic_status": "NEEDS_REVIEW",
            "acceptance_status": "NOT_ACCEPTED", "media_readiness": "NOT_APPLICABLE"}
