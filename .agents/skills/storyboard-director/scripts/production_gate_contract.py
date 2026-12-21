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


def error_diagnostic(operation, exc, data):
    """Add repair guidance only to the originating task or image operation."""
    code = getattr(exc, "code", "EXECUTION_ERROR")
    diag = {"code": code, "message": str(exc)}
    owner = "visual-asset-prompt-design"
    refs = owner + "/references/"
    facts = getattr(exc, "diagnostic", {})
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
    if operation == "task" and code == "CONTEXT_REQUIRED" and facts.get("field") in (
            "context.standing_white", "context.empty_white"):
        task_id = facts["evidence"]["task_id"]
        return {**diag, **facts, "responsible_owner": owner,
                "requirement_source": refs + "asset-sheets-and-isometric-blocking.md#N2D-P10-WHITE-CHECK",
                "reason": f"{task_id} 缺少 {facts['field']}，尚不能确定白模资源装配范围。",
                "required_method": "先用 resource n2d-p10-white-check 逐场筛查，几何依据见 N2D-P10-M08。"
                                   f"按证据填写，禁止默认 false；重跑 task {task_id} 并核对实际装配。"}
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
        for child in value.values():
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
