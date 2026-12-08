"""Shared text-compilation dispatch for N2D production stages."""
from n2d_core import ConfigError
from n2d_video import compile_video


def compile_prompt(kind, payload):
    result = _compile_prompt(kind, payload)
    if kind == "image":
        result["resource_versions"] = [{"kind": "template", "id": result["template_id"], "sha256": result["sha256"]}]
    if isinstance(payload, dict) and "style_ref" in payload:
        import hashlib
        import json
        import importlib.util
        from pathlib import Path
        ref = payload["style_ref"]
        if not isinstance(ref, dict) or not isinstance(ref.get("id"), str) or not isinstance(ref.get("version"), str):
            raise ConfigError("INVALID_STYLE_REF", str(ref))
        path = Path(__file__).resolve().parents[1] / ".agents/skills/visual-asset-prompt-design/scripts/style_library.py"
        spec = importlib.util.spec_from_file_location("n2d_style_library", path)
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        try:
            card = module.query(module.LIB, "get", key=ref["id"])["card"]
        except (ValueError, OSError, KeyError, TypeError) as exc:
            raise ConfigError("INVALID_STYLE_REF", str(exc)) from exc
        digest = hashlib.sha256(json.dumps(card, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode("utf-8")).hexdigest()
        if ref["version"] != card["version"] or ("sha256" in ref and ref["sha256"] != digest):
            raise ConfigError("STALE_STYLE_VERSION", ref["id"])
        result.setdefault("resource_versions", []).append({"kind": "style", "id": ref["id"], "version": card["version"], "sha256": digest})
    return result


def _compile_prompt(kind, payload):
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
        # Image references are external wiring, never model-facing tokens.
        import re
        if re.search(r"\[REF:", result["prompt"]):
            raise ConfigError("IMAGE_REFERENCE_INVALID", "reference tokens belong outside image prompt")
        failed = [c["id"] for c in checks if c["status"] == "FAIL"]
        if failed:
            raise ConfigError("IMAGE_REFERENCE_INVALID", ", ".join(failed))
        if payload["template_id"] == "CHAR-8":
            identity = payload.get("identity_id")
            masters = [ref for ref in references if ref.get("template_id") == "CHAR-4"
                       and ref.get("identity_id") == identity]
            if not isinstance(identity, str) or not identity.strip() or len(masters) != 1:
                raise ConfigError("IDENTITY_MASTER_REQUIRED", "CHAR-8 requires one declared CHAR-4 reference for the same identity_id")
            result["identity_dependency_status"] = "DECLARED_ONLY"
            scope = payload.get("project_context")
            if scope is not None:
                if not isinstance(scope, dict) or any(not isinstance(scope.get(k), str) or not scope[k].strip() for k in ("config", "workline")):
                    raise ConfigError("INVALID_PROJECT_CONTEXT", "config and workline required")
                from n2d_project import query
                from pathlib import Path
                found = query(Path(scope["config"]), scope["workline"], "image_target", masters[0]["asset"])
                rows = found["records"]
                if len(rows) != 1:
                    raise ConfigError("IDENTITY_MASTER_UNRESOLVED", masters[0]["asset"])
                record = rows[0]["payload"]
                if record.get("template_id") != "CHAR-4" or record.get("identity_id") != identity:
                    raise ConfigError("IDENTITY_MASTER_MISMATCH", masters[0]["asset"])
                result["identity_dependency_status"] = "RECORD_MATCHED"
                result["identity_master_source"] = {k: rows[0][k] for k in ("scope", "source_locator", "version")}
        result["references"] = references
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
