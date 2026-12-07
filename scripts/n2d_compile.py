"""Shared text-compilation dispatch for N2D production stages."""
from n2d_core import ConfigError
from n2d_video import compile_video


def compile_prompt(kind, payload):
    if kind == "image":
        from n2d_templates import compile_template
        if not isinstance(payload, dict) or payload.get("schema_version") != 1:
            raise ConfigError("INVALID_SCHEMA", "schema_version must be 1")
        if not isinstance(payload.get("template_id"), str) or not isinstance(payload.get("values"), dict):
            raise ConfigError("INVALID_TEMPLATE_VALUES", "template_id and values required")
        result = compile_template(payload["template_id"], payload["values"])
        result["coverage"] = {"slots": len(result["slots"]),
                              "provided_slots": len([v for v in payload["values"].values() if v is not None])}
        result["media_readiness"] = "NOT_APPLICABLE"
        result["acceptance_status"] = "NOT_ACCEPTED"
        return result
    if kind == "video":
        return compile_video(payload)
    if kind == "audio":
        from n2d_audio import compile_audio
        return compile_audio(payload)
    raise ConfigError("UNSUPPORTED_COMPILE_KIND", str(kind))
