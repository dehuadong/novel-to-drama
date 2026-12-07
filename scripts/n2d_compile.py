"""Shared text-compilation dispatch for N2D production stages."""
from n2d_core import ConfigError
from n2d_video import compile_video


def compile_prompt(kind, payload):
    if kind == "preview":
        from n2d_preview import compile_preview
        return compile_preview(payload)
    if kind == "image":
        from n2d_templates import compile_template
        if not isinstance(payload, dict) or payload.get("schema_version") != 1:
            raise ConfigError("INVALID_SCHEMA", "schema_version must be 1")
        if not isinstance(payload.get("template_id"), str) or not isinstance(payload.get("values"), dict):
            raise ConfigError("INVALID_TEMPLATE_VALUES", "template_id and values required")
        result = compile_template(payload["template_id"], payload["values"])
        expected = payload.get("template_sha256")
        if expected is not None and expected != result["sha256"]:
            raise ConfigError("STALE_TEMPLATE_VERSION", payload["template_id"])
        from n2d_validation import check_prompt_references
        references = payload.get("references", [])
        checks = check_prompt_references(result["prompt"], references)
        failed = [c["id"] for c in checks if c["status"] == "FAIL"]
        if failed:
            raise ConfigError("IMAGE_REFERENCE_INVALID", ", ".join(failed))
        result["reference_checks"] = checks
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
