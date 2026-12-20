"""Deterministic checks for formal artifact provenance headers (#740).

This checks only document-level provenance facts: required labels outside
fenced prompt blocks, non-placeholder values, and references to known tasks and
method anchors. It does not judge professional truth or completeness.
"""
import re

_FIELD = re.compile(r"^\s*(?:>\s*)?(?:[-*]\s*)?(?:\*\*)?(权威源|输入来源|资产引用)(?:\*\*)?\s*[:：]\s*(.*?)\s*$")
_FENCE = re.compile(r"^\s*(?:\x60{3,}|~{3,})")
_TASK = re.compile(r"N2D-P\d{2}-T\d{2}")
_ANCHOR = re.compile(r"N2D-[A-Z0-9]+(?:-[A-Z0-9]+)*")
_PLACEHOLDERS = {"", "待补", "待补充", "待确认", "待定", "todo", "tbd", "n/a", "-", "—"}


def _preamble(text):
    lines = text.splitlines()
    for index, line in enumerate(lines):
        if _FENCE.match(line):
            return lines[:index]
    return lines


def artifact_provenance_issues(text):
    """Return deterministic reasons the formal header is missing or unresolved."""
    preamble = _preamble(text)
    fields = {}
    for line in preamble:
        match = _FIELD.match(line)
        if not match:
            continue
        label, value = match.group(1), match.group(2).strip()
        if label in fields:
            return ["duplicate header field: " + label]
        fields[label] = value
    issues = []
    for label in ("权威源", "输入来源"):
        if label not in fields:
            issues.append("required header field missing outside prompt blocks: " + label)
        elif fields[label].strip().lower() in _PLACEHOLDERS:
            issues.append("header field is empty or a placeholder: " + label)
    if "权威源" in fields and fields["权威源"].lower() not in _PLACEHOLDERS:
        value = fields["权威源"]
        try:
            from production_resources import index, ROOT
            tasks = index(ROOT, "task-definitions.json", "tasks")
            resources = index(ROOT, "resource-registry.json", "resources")
        except Exception as exc:  # registry unavailable is not a pass
            issues.append("authority registries unavailable: " + type(exc).__name__)
        else:
            task_ids = set(_TASK.findall(value))
            anchors = set(_ANCHOR.findall(value))
            known_anchors = {str(item.get("anchor")) for item in resources.values() if item.get("anchor")}
            if not task_ids:
                issues.append("权威源 lacks a full N2D stage task id")
            elif not task_ids <= set(tasks):
                issues.append("权威源 references an unknown task: " + ", ".join(sorted(task_ids - set(tasks))))
            if not (anchors & known_anchors):
                issues.append("权威源 lacks a registered Markdown method anchor")
            elif ".md" not in value:
                issues.append("权威源 lacks a Markdown resource path for its method anchor")
    if "资产引用" in fields and fields["资产引用"].strip().lower() in _PLACEHOLDERS:
        issues.append("资产引用 is present but empty or a placeholder")
    if re.search(r"@(?:图片|视频|音频)\d+", text) and "资产引用" not in fields:
        issues.append("actual media alias is used but 资产引用 is absent from the header")
    return issues


def artifact_header_checks(root, state, workline, phase):
    """Return one phase/workline provenance-header check for all formal Markdown artifacts."""
    from production_state import inside
    artifacts = [item for item in state.get("artifacts", [])
                 if item.get("workline") == workline
                 and item.get("phase_anchor") == "N2D-" + phase
                 and str(item.get("path", "")).endswith(".md")]
    if not artifacts:
        return []
    failures = []
    for artifact in artifacts:
        path = inside(root, artifact.get("path"))
        if not path.is_file():
            failures.append({"artifact_id": artifact.get("artifact_id"), "problems": ["document file missing"]})
            continue
        problems = artifact_provenance_issues(path.read_text(encoding="utf-8"))
        if problems:
            failures.append({"artifact_id": artifact.get("artifact_id"), "problems": problems})
    if failures:
        detail = "; ".join("%s: %s" % (item["artifact_id"], "; ".join(item["problems"][:4]))
                           for item in failures[:8])
        return [{"id": "ARTIFACT_PROVENANCE_HEADER", "status": "FAIL",
                 "diagnostic": {"code": "ARTIFACT_PROVENANCE_HEADER_INVALID", "detail": detail[:1600]},
                 "artifacts": [item["artifact_id"] for item in failures]}]
    return [{"id": "ARTIFACT_PROVENANCE_HEADER", "status": "PASS", "artifacts": len(artifacts)}]
