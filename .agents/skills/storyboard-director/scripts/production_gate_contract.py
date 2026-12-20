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
