"""Shared deterministic text-compilation dispatch for N2D production stages.

All outputs are text/structured plans. This module does not generate media.
"""
from n2d_core import ConfigError
from n2d_video import compile_video
from n2d_templates import compile_template
from n2d_preview import compile_preview
from n2d_audio import compile_audio
from n2d_delivery import compile_package


def compile_prompt(kind, payload):
    if not isinstance(payload, dict):
        raise ConfigError("INVALID_INPUT", "compile input must be an object")
    if kind == "image":
        template_id = payload.get("template_id")
        values = payload.get("values")
        if not isinstance(template_id, str) or not isinstance(values, dict):
            raise ConfigError("INVALID_IMAGE_COMPILE_INPUT", "template_id and values are required")
        result = compile_template(template_id, values)
        if not result.get("prompt"):
            raise ConfigError("EMPTY_COMPILED_PROMPT", template_id)
        return {"scope": payload.get("scope", {}), "prompt": result["prompt"],
                "template_id": result["template_id"], "template_sha256": result["sha256"],
                "coverage": {"slots": len(result["slots"])},
                "semantic_status": result.get("semantic_status", "NEEDS_REVIEW"),
                "media_readiness": "NOT_APPLICABLE"}
    if kind == "preview":
        return compile_preview(payload)
    if kind == "video":
        return compile_video(payload)
    if kind == "audio":
        return compile_audio(payload)
    if kind == "package":
        return compile_package(payload)
    raise ConfigError("UNSUPPORTED_COMPILE_KIND", str(kind))
