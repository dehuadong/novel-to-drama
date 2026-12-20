"""Deterministic checks for formal artifact provenance headers (#740).

This checks only document-level provenance facts: required labels outside
fenced prompt blocks, non-placeholder values, and references to known tasks and
method anchors. It does not judge professional truth or completeness.
"""
import re

_FIELD = re.compile(r"^\s*(?:>\s*)?(?:[-*]\s*)?(?:\*\*)?(权威源|输入来源|资产引用|类型信息)(?:\*\*)?\s*[:：]\s*(.*?)\s*$")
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


_TYPE_REQUIREMENTS = {
    "inventory": (("范围", "批次", "场次"), ("剧本",), ("版本",), ("复用", "取用")),
    "style": (("选型", "转译"), ("已选", "卡"), ("版本",), ("媒介",), ("确认",), ("例外",)),
    "asset_prompt": (("模板", "方法"), ("剧本",), ("设计",), ("继承", "母版", "变体"), ("参考",), ("状态",)),
    "white_block": (("触发", "WB"), ("入口", "来源"), ("继承", "不继承")),
    "storyboard": (("DIR", "CAM", "BLOCK", "ACT", "EDIT", "REAL", "MARTIAL", "FANTASY", "导演", "摄影", "调度", "表演", "剪辑", "动作"), ("剧本",), ("版本",)),
    "panels": (("类型",), ("用途",), ("验证", "核验"), ("不能验证", "不验证", "盲区"), ("投喂",)),
    "review": (("被审",), ("版本",), ("判据", "方法"), ("证据",), ("结论",), ("责任", "复验")),
    "video": (("生成段",), ("场", "镜", "相位"), ("版本",), ("模型",), ("画幅",), ("模式",)),
    "wiring": (("UNIT",), ("inventory", "上游"), ("版本",), ("范围",)),
    "previs": (("生成段",), ("镜",), ("版本",), ("用途",), ("验证",), ("盲区",), ("不进入",)),
    "voice": (("N2D-P13-T01", "T01"), ("N2D-P13-M01", "M01"), ("说话身份",), ("覆盖",), ("剧本",), ("风格",), ("音频",)),
    "unit_audio": (("UNIT", "段"), ("版本",), ("生成声",), ("后期",), ("切点",), ("音乐",), ("听审",)),
    "delivery": (("范围",), ("冻结",), ("被审",), ("机械",), ("专业",), ("媒体",), ("未决",)),
}


def artifact_type_category(artifact_kind, path_hint=""):
    kind = str(artifact_kind or "")
    path_hint = str(path_hint or "")
    if kind in ("video", "wiring", "previs"):
        return kind
    if kind == "asset_inventory":
        return "inventory"
    if kind == "style_baseline":
        return "style"
    if kind == "asset_supplement":
        return "white_block" if "white-blocks" in path_hint else "asset_prompt"
    if kind == "storyboard":
        return "storyboard"
    if kind == "storyboard_panels":
        return "panels"
    if kind == "professional_review":
        return "review"
    if kind == "generation_segments":
        return "video"
    if kind == "reference_plan":
        return "wiring"
    if kind == "previs_prompt":
        return "previs"
    if kind == "audio_editing_plan":
        return "voice" if "voice-profiles" in path_hint else "unit_audio"
    if kind in ("delivery_manifest", "delivery_review"):
        return "delivery"
    return None

def artifact_provenance_issues(text, artifact_kind=None, path_hint=""):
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
    category = artifact_type_category(artifact_kind, path_hint) if artifact_kind is not None else None
    if category:
        value = fields.get("类型信息", "")
        if not value or value.lower() in _PLACEHOLDERS:
            issues.append("type-specific header field missing or empty: 类型信息 (" + category + ")")
        else:
            lower = value.lower()
            for group in _TYPE_REQUIREMENTS[category]:
                if not any(token.lower() in lower for token in group):
                    issues.append("类型信息 lacks " + category + " detail: " + "/".join(group))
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
        problems = artifact_provenance_issues(path.read_text(encoding="utf-8"),
                                               artifact.get("kind"), artifact.get("path", ""))
        if problems:
            failures.append({"artifact_id": artifact.get("artifact_id"), "problems": problems})
    if failures:
        detail = "; ".join("%s: %s" % (item["artifact_id"], "; ".join(item["problems"][:4]))
                           for item in failures[:8])
        return [{"id": "ARTIFACT_PROVENANCE_HEADER", "status": "FAIL",
                 "diagnostic": {"code": "ARTIFACT_PROVENANCE_HEADER_INVALID", "detail": detail[:1600]},
                 "artifacts": [item["artifact_id"] for item in failures]}]
    return [{"id": "ARTIFACT_PROVENANCE_HEADER", "status": "PASS", "artifacts": len(artifacts)}]
