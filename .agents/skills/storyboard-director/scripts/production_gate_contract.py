"""Attach the #728 mechanical-gate contract fields to CLI diagnostics.

The registry is the authority for gate_id, source, owner and required method.
Missing factual fields stay null with explicit *_status markers; nothing is invented.
"""
import json
from functools import lru_cache
from pathlib import Path


REGISTRY = Path(__file__).resolve().parents[1] / "references" / "mechanical-gate-contract.json"

@lru_cache(maxsize=1)
def registry():
    return json.loads(REGISTRY.read_text(encoding="utf-8"))

def _matches_for_code(code):
    return [g for g in registry()["gates"] if isinstance(g.get("codes"), list) and code in g["codes"]]

def metadata_for_code(code):
    matches = _matches_for_code(code)
    return matches[0] if len(matches) == 1 else None

def metadata_for_diag(diag):
    """Resolve a unique gate; NEEDS_DECISION is routed by its actual message."""
    if not isinstance(diag, dict) or not isinstance(diag.get("code"), str):
        return None
    matches = _matches_for_code(diag["code"])
    if len(matches) == 1:
        return matches[0]
    if diag["code"] == "NEEDS_DECISION":
        message = str(diag.get("message") or diag.get("detail") or diag.get("reason") or "")
        if "storyboard_artifact" in message:
            wanted = "P11-STORYBOARD-DECISION"
        elif "video_model" in message or "model_adapter" in message:
            wanted = "P12-PROJECT-MODEL"
        else:
            wanted = "TASK-CONTEXT-REQUIRED"
        return next((g for g in matches if g.get("gate_id") == wanted), None)
    return None


_OWNER_PREFIXES = (
    (("P12_", "MODEL_", "VIDEO_"), "shot-prompt-design"),
    (("P13_", "AUDIO_", "SOUND_", "CUE_"), "audio-editing-design"),
    (("P14_", "PACKAGE_", "BOUNDARY_", "CONTINUITY_", "TARGET_" ), "ai-production-prompt-development"),
    (("P11_", "STORYBOARD_", "PANEL_", "WHITE_", "SHOT_", "PHASE_"), "storyboard-development"),
)
_OPERATION_OWNERS = (
    (("compile.video", "video-check"), "shot-prompt-design"),
    (("compile.audio",), "audio-editing-design"),
    (("compile.package",), "ai-production-prompt-development"),
    (("compile.preview", "compile.storyboard", "storyboard"), "storyboard-development"),
    (("compile.image", "style"), "visual-asset-prompt-design"),
)
_MODULE_OWNERS = {
    "production_video": "shot-prompt-design",
    "production_audio": "audio-editing-design",
    "production_package": "ai-production-prompt-development",
    "production_storyboard": "storyboard-development",
    "production_preview": "storyboard-development",
    "style_library": "visual-asset-prompt-design",
}


def owner_for_diag(diag, hint=None):
    """Route an unregistered diagnostic to the owner that must read the method."""
    code = str(diag.get("code", ""))
    for prefixes, owner in _OWNER_PREFIXES:
        if code.startswith(prefixes):
            return owner
    return hint or "storyboard-director"


def _fallback_gate(diag, hint=None):
    """Keep every diagnostic field-complete even before a unique criterion is registered.

    The synthetic gate id is per diagnostic code and is intentionally not
    presented as a reviewed named gate in mechanical-gate-contract.json.
    """
    code = str(diag.get("code"))
    owner = owner_for_diag(diag, hint)
    return {"gate_id": "RUNTIME-DIAG-" + code, "codes": [code],
            "requirement_source": owner + "/SKILL.md",
            "responsible_owner": owner,
            "required_method": "read " + owner + "/SKILL.md and apply the method for " + code,
            "judgement": "hard"}


# Each field points to a decision method. Allowed values come from the task entry.
_VISUAL_CONTEXT_METHODS = {
    "character_board": ("M02", "核实可见个体和身份母版，按 M03 选板，八格另核对 identity_master_state"),
    "group_board": ("M06", "按群体归属和本批群像板需求判断，不凭人数推断身份"),
    "appearance_variant": ("M10", "核对人物或群体持续造型变化，单改群像规模或构图按 M06 补读"),
    "scene_master": ("M03", "核对是否交付场景母版，独立判断场景设计需求"),
    "scene_five": ("M03", "核对是否交付同一空间五宫格，不把自由多视图当五宫格"),
    "prop_single": ("M03", "核对是否交付道具单图，独立判断道具设计需求"),
    "prop_four": ("M03", "核对是否交付同件道具四格，背面替换不增加格位"),
    "empty_white": ("WHITE-CHECK", "逐场筛查空景白模，几何依据见 N2D-P10-M08"),
    "standing_white": ("WHITE-CHECK", "逐场筛查站位白模，按 N2D-P10-M08 核对几何与入口站位"),
    "scene_design": ("M04", "核对实际场景空间设计需求，不依赖模板开关"),
    "prop_design": ("M05", "核对独立道具设计需求，不依赖模板开关"),
    "static_vfx": ("M05", "核对是否需要独立静态特效资产"),
    "continuity_review": ("M06", "核对实体、数量、状态和跨场连续性复核需求"),
    "state_variant": ("M06", "核对普通状态或连续性变化，不以静态特效为前提"),
    "complex_space": ("M08", "结合 M04 核对复杂空间、机位和遮挡关系"),
    "derivative_variants": ("M10", "核对母版衍生目标，区分普通状态和光照、天气、损毁、多视角变化"),
}


def error_diagnostic(operation, exc, data):
    """Preserve evidence and repair guidance from the responsible operation."""
    code = getattr(exc, "code", "EXECUTION_ERROR")
    diag = {"code": code, "message": str(exc)}
    owner = "visual-asset-prompt-design"
    refs = owner + "/references/"
    facts = getattr(exc, "diagnostic", {})
    if code == "P10-FIGURE-UNIT":
        result = dict(diag, field="image_figures / unit_ids", actual=str(exc),
                      limit="获准集内有效图、确切资产和同版父引用", evidence=str(exc), reason=str(exc))
        result.update(facts)
        _decorate(result)
        return result
    if code.startswith("P12_PREVIS_") or code in ("FUSED_ENTRY_INVALID", "ENTRY_REBIND_REQUIRED", "ENTRY_IDENTITY_INVALID", "ENTRY_EXECUTION_INVALID", "BLOCKING_STATIC_INVALID", "BLOCKING_DRAFT_ONLY", "AUDIO_SOURCE_INVALID", "P13_UTTERANCE_BODY_INVALID", "P12_REFERENCE_INVALID", "P12_PANEL_FEED_INVALID", "PANEL_DELIVERY_INVALID", "PANEL_HISTORY_ONLY", "WHITE_BLOCK_ENTRY_STATE_MISMATCH", "WHITE_BLOCK_REQUIRED", "WHITE_STATE_ENTRY_UNVERIFIED", "IMAGE_BODY_INVALID", "STORYBOARD_BODY_INVALID", "STORYBOARD_RETURN_PENDING",
                "BOARD_PLAN_INVALID", "BOARD_PLAN_MISMATCH", "BOARD_PLAN_UNKNOWN", "BOARD_SCOPE_INVALID", "BOARD_SCOPE_PENDING"):
        result = {**diag, **facts}
        _decorate(result)
        return result
    if code in ("PACKAGE_STRUCTURE_INVALID", "STATIC_VFX_COVERAGE_INVALID"):
        return {**diag, **facts}
    if operation == "task" and facts.get("evidence", {}).get("task_id") == "N2D-P10-T01":
        reason = {"TASK_NOT_FOUND": "文档路径和锚点不能作为任务 ID。",
                  "CONTEXT_REQUIRED": "缺少 continuity_review，无法确定是否装配连续性方法。",
                  "INVALID_CONTEXT": "continuity_review 必须是布尔值。"}.get(code)
        if reason:
            return {**diag, **facts, "responsible_owner": owner, "reason": reason,
                    "requirement_source": refs + "image-prompt-delivery.md#N2D-P10-M01",
                    "required_method": "按 N2D-P10-M01 核对本批事实，在 CONTEXT.json 中显式填写 "
                                       "continuity_review，不默认关闭。重跑 task N2D-P10-T01 --context CONTEXT.json，"
                                       "核对 N2D-P10-M06 是否按条件装配并完整读取适用资源。"}
    evidence = facts.get("evidence", {}) if operation == "task" else {}
    task_id, key = evidence.get("task_id"), evidence.get("key")
    if (operation == "task" and code in ("CONTEXT_REQUIRED", "INVALID_CONTEXT")
            and task_id in ("N2D-P10-T03", "N2D-P10-T04", "N2D-P10-T05")
            and key in _VISUAL_CONTEXT_METHODS):
        from production_resources import ROOT, ConfigError, index
        method, check = _VISUAL_CONTEXT_METHODS[key]
        rid = "n2d-p10-" + method.lower()
        try:
            source = index(ROOT, "resource-registry.json", "resources")[rid]
            requirement = source["path"] + "#" + source["anchor"]
        except (ConfigError, OSError, ValueError, KeyError, TypeError):
            # A damaged registry must not hide the original task error.
            requirement = owner + "/SKILL.md#" + task_id
        problem = "缺少必填值" if code == "CONTEXT_REQUIRED" else "取值不在允许范围内"
        return {**diag, **facts, "responsible_owner": owner,
                "requirement_source": requirement,
                "reason": f"{task_id} {facts['field']} {problem}，无法判定资源装配范围。",
                "required_method": f"先用 resource {rid} 完整读取方法，{check}。按证据修正 {key}，"
                                   "不得默认关闭或删引用。缺事实回责任源，仅用户保留事项请用户裁定。"
                                   "重复失败核查根因，确实受阻保留现场与续接点。"
                                   f"重跑 task {task_id} --context CONTEXT.json，核对实际装配，"
                                   "按入口复核引用、连续性和阶段门禁后恢复原任务。"}
    if operation != "compile.image" or not isinstance(data, dict):
        return diag

    template = data.get("template_id")
    mode = data.get("creation_mode", "base")
    source = f"asset-image-layout-and-purity.md#N2D-P10-TPL-{template}"
    if code in {"INVALID_TEMPLATE", "TEMPLATE_CONTRACT_DRIFT"}:
        diag.update(field="template_id", actual=template, reason="模板正文结构或控制槽与契约不一致")
        action = "交模板维护方核对模板结构与版本，禁止在变量中补抄固定文案。"
    elif code in {"INVALID_OR_MISSING_SLOT", "UNKNOWN_TEMPLATE_SLOT", "INVALID_DERIVATIVE_VALUES"}:
        action = "仅修正列出的槽，按模板和对象方法核实缺项，缺上游事实先回源。"
    elif code == "INVALID_BACK_VIEW_SLOT":
        source = "asset-image-layout-and-purity.md#N2D-P10-TPL-PROP-4"
        action = "仅道具四格可选背面。基础稿用中文可选槽，衍生稿用顶层 back_view_slot，二者不得混用。核对信息面后单选右上、左下或省略。"
    elif code == "STALE_TEMPLATE_VERSION":
        action = "对照提交与当前摘要，核对模板差异及重开权限，显式提交适用模式的新摘要，不得删除摘要。"
    elif code in {"DERIVATIVE_REFERENCE_REQUIRED", "DERIVATIVE_MASTER_REQUIRED", "IDENTITY_MASTER_REQUIRED"}:
        source = "image-prompt-delivery.md#N2D-P10-M07"
        action = "按 M07 核对引用索引、母版模板及同一实体，回源补齐有效引用；声明不等于绑定。"
    elif code == "STYLE_TRANSLATION_NOT_IN_PROMPT":
        source = "style-library-translation.md#N2D-STYLE-TRANSLATE"
        action = "核对选卡版本、候选槽与实际正文，按专业取舍修正正文或译文证据，不得删证据消错。"
    else:
        return diag

    methods = {"CHAR": "M02", "SCENE": "M04", "PROP": "M05", "GROUP": "M06", "WHITE": "M08"}
    method = methods.get(str(template).split("-")[0], "M05" if data.get("asset_type") == "static_vfx" else None)
    if method and code not in {"INVALID_TEMPLATE", "TEMPLATE_CONTRACT_DRIFT"}:
        action += f"对象方法 N2D-P10-{method}（resource n2d-p10-{method.lower()}）。"
    if mode == "derivative" and code not in {"INVALID_TEMPLATE", "TEMPLATE_CONTRACT_DRIFT"}:
        action += "衍生模式另核 N2D-P10-M10（resource n2d-p10-m10）。"
    evidence = {"template_id": template, "creation_mode": mode, "diagnostic": str(exc),
                **facts.get("evidence", {})}
    for key in ("asset_id", "identity_id", "template_sha256"):
        if key in data:
            evidence[key] = data[key]
    return {**diag, **facts, "evidence": evidence, "responsible_owner": owner,
            "requirement_source": refs + source,
            "required_method": action + "保留原对象和范围重跑 compile image，通过后专业复核。"}


def _decorate(diag, hint=None):
    code = diag.get("code") if isinstance(diag, dict) else None
    if not isinstance(code, str):
        return
    gate = metadata_for_diag(diag)
    if gate is None:
        gate = _fallback_gate(diag, hint)
    # Preserve the existing diagnostic fields; add the design-mandated ones.
    detail = diag.get("detail") or diag.get("message") or ""
    diag.setdefault("gate_id", gate["gate_id"])
    diag.setdefault("field", diag.get("location") or diag.get("field") or "not_structured")
    diag.setdefault("actual", diag.get("actual"))
    diag.setdefault("actual_status", "not_structured" if diag.get("actual") is None else "reported")
    diag.setdefault("limit", diag.get("limit"))
    diag.setdefault("limit_status", "not_structured" if diag.get("limit") is None else "reported")
    diag.setdefault("requirement_source", gate["requirement_source"])
    diag.setdefault("evidence", diag.get("evidence") or {"diagnostic": detail, "ref": diag.get("ref")})
    diag.setdefault("reason", detail)
    if "status" not in diag:
        diag["status"] = ("WARN" if diag.get("severity") == "warning" else
                          "UNVERIFIED" if "UNVERIFIED" in str(gate.get("judgement", "")) else "FAIL")
    diag.setdefault("responsible_owner", diag.get("responsible_owner") or gate["responsible_owner"])
    diag.setdefault("required_method", gate["required_method"])

def _walk(value, hint=None):
    if isinstance(value, dict):
        if "code" in value:
            _decorate(value, hint)
        for name, child in value.items():
            # Invalid context can itself contain a "code" key. Preserve the supplied value verbatim.
            if name == "actual" and value.get("code") == "INVALID_CONTEXT" and value.get("responsible_owner") == "visual-asset-prompt-design":
                continue
            _walk(child, hint)
    elif isinstance(value, list):
        for child in value:
            _walk(child, hint)

def enrich_envelope(envelope, *, owner_hint=None):
    """Return the envelope after adding contract fields to registered diagnostics."""
    if isinstance(envelope, list):
        _walk(envelope, owner_hint)
        return envelope
    if isinstance(envelope, dict):
        if owner_hint is None:
            operation = str(envelope.get("operation") or "")
            for prefixes, owner in _OPERATION_OWNERS:
                if operation.startswith(prefixes):
                    owner_hint = owner
                    break
        _walk(envelope.get("diagnostics", []), owner_hint)
        _walk(envelope.get("result", {}), owner_hint)
    return envelope


def contract_result(function):
    """Decorator for public validators returning a diagnostics-bearing dict."""
    from functools import wraps
    @wraps(function)
    def wrapped(*args, **kwargs):
        owner = _MODULE_OWNERS.get(function.__module__.rsplit(".", 1)[-1])
        return enrich_envelope(function(*args, **kwargs), owner_hint=owner)
    return wrapped
