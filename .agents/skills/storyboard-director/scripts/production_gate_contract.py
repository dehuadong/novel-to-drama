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

def _decorate(diag):
    code = diag.get("code") if isinstance(diag, dict) else None
    if not isinstance(code, str):
        return
    gate = metadata_for_diag(diag)
    if gate is None:
        return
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
    diag.setdefault("responsible_owner", gate["responsible_owner"])
    diag.setdefault("required_method", gate["required_method"])

def _walk(value):
    if isinstance(value, dict):
        if "code" in value:
            _decorate(value)
        for child in value.values():
            _walk(child)
    elif isinstance(value, list):
        for child in value:
            _walk(child)

def enrich_envelope(envelope):
    """Return the envelope after adding contract fields to registered diagnostics."""
    if isinstance(envelope, dict):
        _walk(envelope.get("diagnostics", []))
        _walk(envelope.get("result", {}))
    return envelope


def contract_result(function):
    """Decorator for public validators returning a diagnostics-bearing dict."""
    from functools import wraps
    @wraps(function)
    def wrapped(*args, **kwargs):
        return enrich_envelope(function(*args, **kwargs))
    return wrapped
