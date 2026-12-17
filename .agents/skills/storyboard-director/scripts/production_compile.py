"""Shared text-compilation dispatch for N2D production stages."""
from production_state import ConfigError
from production_video import compile_video


def compile_prompt(kind, payload, *, resolved_records=None):
    if isinstance(payload, dict) and "style_translation" in payload:
        if kind not in ("image", "preview", "video") or "style_ref" not in payload:
            raise ConfigError("INVALID_STYLE_TRANSLATION", "visual compilation and selected style_ref required")
    if isinstance(payload, dict) and payload.get("asset_type") == "static_vfx" and kind == "image":
        if "template_id" in payload or payload.get("creation_mode", "base") != "base":
            raise ConfigError("INVALID_STATIC_VFX_PROMPT", "independent static VFX cannot use fixed template or derivative mode")
    result = _compile_prompt(kind, payload, resolved_records=resolved_records)
    if kind == "image" and "template_id" in result:
        result["resource_versions"] = [{"kind": "template", "id": result["template_id"], "sha256": result["sha256"]}]
    if isinstance(payload, dict) and "style_ref" in payload:
        import hashlib
        import json
        from production_runtime import load_registered_module
        ref = payload["style_ref"]
        if not isinstance(ref, dict) or not isinstance(ref.get("id"), str) or not isinstance(ref.get("version"), str):
            raise ConfigError("INVALID_STYLE_REF", str(ref))
        module = load_registered_module("n2d_style_library")
        try:
            card = module.query(module.LIB, "get", key=ref["id"])["card"]
        except (ValueError, OSError, KeyError, TypeError) as exc:
            raise ConfigError("INVALID_STYLE_REF", str(exc)) from exc
        digest = hashlib.sha256(json.dumps(card, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode("utf-8")).hexdigest()
        if ref["version"] != card["version"] or ("sha256" in ref and ref["sha256"] != digest):
            raise ConfigError("STALE_STYLE_VERSION", ref["id"])
        phase = {"image": "P10", "preview": "P11", "video": "P12"}.get(kind)
        if phase:
            try:
                extracted = module.extract(module.LIB, key=ref["id"], phase=phase,
                                           branch=ref.get("branch"), hybrid_roles=ref.get("hybrid_roles"),
                                           version=ref["version"])
            except (ValueError, OSError, KeyError, TypeError) as exc:
                raise ConfigError("INVALID_STYLE_SELECTION", str(exc)) from exc
            if extracted["decision_required"]:
                raise ConfigError("STYLE_DECISION_REQUIRED", extracted["decision_required"])
            result["style_selection"] = {"phase": phase, "branch": extracted["branch"],
                                         "hybrid_roles": extracted["hybrid_roles"]}
        if "inherited_style" in payload:
            inherited = payload["inherited_style"]
            current = {"id": ref["id"], "version": card["version"], "sha256": digest,
                       "branch": extracted["branch"] if phase else ref.get("branch"),
                       "hybrid_roles": extracted["hybrid_roles"] if phase else ref.get("hybrid_roles")}
            if not isinstance(inherited, dict) or inherited != current:
                raise ConfigError("STYLE_INHERITANCE_MISMATCH", "confirmed style baseline differs")
            result["style_inheritance_status"] = "DECLARED_MATCH"
        result["style_baseline"] = {"id": ref["id"], "version": card["version"], "sha256": digest,
                                    "branch": extracted["branch"] if phase else ref.get("branch"),
                                    "hybrid_roles": extracted["hybrid_roles"] if phase else ref.get("hybrid_roles")}
        if phase and "style_translation" in payload:
            evidence = payload["style_translation"]
            if not isinstance(evidence, list) or not evidence:
                raise ConfigError("INVALID_STYLE_TRANSLATION", "nonempty evidence list required")
            checked = []
            for item in evidence:
                if not isinstance(item, dict) or set(item) != {"candidate_slot", "candidate", "translated_text", "reason"}:
                    raise ConfigError("INVALID_STYLE_TRANSLATION", "invalid evidence fields")
                if any(not isinstance(v, str) or not v.strip() for v in item.values()):
                    raise ConfigError("INVALID_STYLE_TRANSLATION", "empty evidence field")
                if payload.get("template_id") in ("WHITE-EMPTY", "WHITE-BLOCK") and item["candidate_slot"] not in ("reference_roles", "negative_constraints"):
                    raise ConfigError("WHITE_MODEL_STYLE_TRANSLATION", "white model accepts only reference or exclusion evidence; geometry is defined by the template")
                parameter = extracted["parameters"].get(item["candidate_slot"])
                if parameter is None:
                    raise ConfigError("INVALID_STYLE_TRANSLATION", "candidate slot unavailable for phase")
                if item["candidate"] != parameter["baseline_candidate"] and item["candidate"] not in parameter["optional_techniques"]:
                    raise ConfigError("INVALID_STYLE_TRANSLATION", "candidate not in selected card")
                if item["translated_text"] not in result.get("prompt", ""):
                    raise ConfigError("STYLE_TRANSLATION_NOT_IN_PROMPT", item["candidate_slot"])
                checked.append(dict(item))
            result["style_translation"] = {"status": "EVIDENCE_MATCHED", "semantic_status": "NEEDS_REVIEW", "items": checked}
        elif phase:
            result["style_translation"] = {"status": "EVIDENCE_MISSING", "semantic_status": "NEEDS_REVIEW"}
        result.setdefault("resource_versions", []).append({"kind": "style", "id": ref["id"], "version": card["version"], "sha256": digest})
    if isinstance(payload, dict) and "inherited_style" in payload and "style_ref" not in payload:
        raise ConfigError("STYLE_INHERITANCE_MISMATCH", "style_ref required for inherited baseline")
    return result


def _compile_prompt(kind, payload, *, resolved_records=None):
    if kind == "preview":
        from production_preview import compile_preview
        return compile_preview(payload)
    if kind == "image":
        from production_templates import compile_template
        if not isinstance(payload, dict) or payload.get("schema_version") != 1:
            raise ConfigError("INVALID_SCHEMA", "schema_version must be 1")
        if payload.get("asset_type") == "static_vfx" and "template_id" not in payload:
            from production_validation import check_prompt_references
            import re
            prompt = payload.get("prompt")
            references = payload.get("references", [])
            if not isinstance(prompt, str) or not prompt.strip() or re.search(r"\[REF:|〔|〕|N2D-", prompt):
                raise ConfigError("INVALID_STATIC_VFX_PROMPT", "independent visual prompt required")
            checks = check_prompt_references(prompt, references)
            if any(c["status"] == "FAIL" for c in checks):
                raise ConfigError("IMAGE_REFERENCE_INVALID", "static VFX references")
            return {"asset_type": "static_vfx", "prompt": prompt.strip(), "references": references,
                    "reference_checks": checks, "semantic_status": "NEEDS_REVIEW",
                    "media_readiness": "NOT_APPLICABLE", "acceptance_status": "NOT_ACCEPTED",
                    "resource_versions": []}
        if not isinstance(payload.get("template_id"), str) or not isinstance(payload.get("values"), dict):
            raise ConfigError("INVALID_TEMPLATE_VALUES", "template_id and values required")
        mode = payload.get("creation_mode", "base")
        if mode not in ("base", "derivative"):
            raise ConfigError("INVALID_CREATION_MODE", str(mode))
        if mode == "derivative":
            result = compile_template(payload["template_id"])
            values = payload["values"]
            specific = {
                "CHAR-4": (),
                "CHAR-8": (),
                "SCENE-MASTER": ("camera_position", "view_direction"),
                "SCENE-5": ("high_view", "front_view", "rear_view", "left_view", "right_view", "physical_light"),
                "PROP-1": ("camera_position", "marking"),
                "PROP-4": ("detail_target", "marking"),
                "GROUP-3": ("group_size",),
                "WHITE-EMPTY": ("cutaway",),
                "WHITE-BLOCK": ("people_count", "blocking", "prop_positions", "cutaway"),
            }
            required = ("changes", "composition") + specific[payload["template_id"]]
            if set(values) != set(required) or any(not isinstance(v, str) or not v.strip() or "〔" in v or "〕" in v for v in values.values()):
                raise ConfigError("INVALID_DERIVATIVE_VALUES", "required slots: " + ", ".join(required))
            result["slots"] = [{"name": key, "required": True} for key in required]
            from production_templates import derivative_constraints
            fixed = derivative_constraints(payload["template_id"], payload.get("back_view_slot"))
            import hashlib
            import json
            result["base_template_sha256"] = result["sha256"]
            contract = {"base_template_sha256": result["base_template_sha256"],
                        "constraints": derivative_constraints(payload["template_id"]), "slots": result["slots"],
                        "optional_controls": {"back_view_slot": ["右上", "左下"]} if payload["template_id"] == "PROP-4" else {}}
            result["sha256"] = hashlib.sha256(json.dumps(contract, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode("utf-8")).hexdigest()
            result["prompt"] = "\n".join((fixed, *(values[key].strip() for key in required)))
            result["semantic_status"] = "NEEDS_REVIEW"
        else:
            result = compile_template(payload["template_id"], payload["values"])
        result["creation_mode"] = mode
        expected = payload.get("template_sha256")
        if expected is not None and expected != result["sha256"]:
            raise ConfigError("STALE_TEMPLATE_VERSION", payload["template_id"])
        from production_validation import check_prompt_references
        references = payload.get("references", [])
        if mode == "derivative" and not references:
            raise ConfigError("DERIVATIVE_REFERENCE_REQUIRED", "derivative requires an external reference")
        checks = check_prompt_references(result["prompt"], references)
        # Image references are external wiring, never model-facing tokens.
        import re
        if re.search(r"\[REF:", result["prompt"]):
            raise ConfigError("IMAGE_REFERENCE_INVALID", "reference tokens belong outside image prompt")
        failed = [c["id"] for c in checks if c["status"] == "FAIL"]
        if failed:
            raise ConfigError("IMAGE_REFERENCE_INVALID", ", ".join(failed))
        if mode == "derivative" and payload["template_id"] != "CHAR-8":
            allowed = {
                "CHAR-4": {"CHAR-4"},
                "SCENE-MASTER": {"SCENE-MASTER", "SCENE-5"},
                "SCENE-5": {"SCENE-MASTER", "SCENE-5"},
                "PROP-1": {"PROP-1", "PROP-4"},
                "PROP-4": {"PROP-1", "PROP-4"},
                "GROUP-3": {"GROUP-3"},
                "WHITE-EMPTY": {"SCENE-MASTER", "SCENE-5", "WHITE-EMPTY"},
                "WHITE-BLOCK": {"SCENE-MASTER", "SCENE-5", "WHITE-EMPTY", "WHITE-BLOCK"},
            }[payload["template_id"]]
            field = "identity_id" if payload["template_id"] == "CHAR-4" else "asset_id"
            entity = payload.get(field)
            masters = [ref for ref in references if ref.get("template_id") in allowed
                       and ref.get(field) == entity]
            if not isinstance(entity, str) or not entity.strip() or not masters:
                raise ConfigError("DERIVATIVE_MASTER_REQUIRED", "matching master template and " + field + " required")
            result["master_dependency_status"] = "DECLARED_ONLY"
            if resolved_records is not None:
                sources = []
                for master in masters:
                    rows = [row for item, row in resolved_records if item == master]
                    if len(rows) != 1:
                        raise ConfigError("DERIVATIVE_MASTER_UNRESOLVED", master["asset"])
                    row = rows[0]
                    record = row["payload"]
                    if row["kind"] != "image_target" or record.get("template_id") != master["template_id"] or record.get(field) != entity:
                        raise ConfigError("DERIVATIVE_MASTER_MISMATCH", master["asset"])
                    sources.append({k: row[k] for k in ("scope", "source_locator", "version")})
                result["master_dependency_status"] = "RECORD_MATCHED"
                result["master_sources"] = sources
        if payload["template_id"] == "CHAR-8":
            identity = payload.get("identity_id")
            masters = [ref for ref in references if ref.get("template_id") == "CHAR-4"
                       and ref.get("identity_id") == identity]
            if not isinstance(identity, str) or not identity.strip() or len(masters) != 1:
                raise ConfigError("IDENTITY_MASTER_REQUIRED", "CHAR-8 requires one declared CHAR-4 reference for the same identity_id")
            result["identity_dependency_status"] = "DECLARED_ONLY"
            if resolved_records is not None:
                rows = [row for item, row in resolved_records if item == masters[0]]
                if len(rows) != 1:
                    raise ConfigError("IDENTITY_MASTER_UNRESOLVED", masters[0]["asset"])
                record = rows[0]["payload"]
                if rows[0]["kind"] != "image_target" or record.get("template_id") != "CHAR-4" or record.get("identity_id") != identity:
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
        from production_audio import compile_audio
        return compile_audio(payload)
    raise ConfigError("UNSUPPORTED_COMPILE_KIND", str(kind))


def compile_registered(kind, config, workline, artifact, record):
    """Read the frozen, registered professional text directly; I02 owns rendering policy."""
    from pathlib import Path
    from production_project import records
    from production_records import locator_text, digest
    from production_state import inside
    data, root, rows, diagnostics = records(config, workline)
    matches = [r for r in rows if r["scope"]["workline"] == workline
               and r["source_locator"]["artifact_id"] == artifact and r["id"] == record]
    if len(matches) != 1:
        raise ConfigError("REGISTERED_RECORD_NOT_FOUND", record)
    row = matches[0]
    kinds = {"image": {"image_target"}, "preview": {"panel", "previs_prompt"},
             "storyboard": {"storyboard"}, "video": {"generation_segment"},
             "audio": {"soundscape", "voice_profile", "utterance", "sound_event", "edit_link", "bgm_cue"},
             "package": {"delivery_manifest"}}
    if row["kind"] not in kinds[kind]:
        raise ConfigError("COMPILE_KIND_MISMATCH", record)
    if any(d["code"] in ("CROSS_WORKLINE_REFERENCE", "UNRESOLVED_REFERENCE", "STALE_REFERENCE") for d in diagnostics):
        raise ConfigError("UNVERIFIED_PROJECT_REFERENCES", str(diagnostics))
    loc = row["source_locator"]
    path = inside(root, loc["path"])
    machine = inside(root, loc["record_path"])
    if kind in ("image", "video") and loc["locator"]["block"] == 0:
        raise ConfigError("PROMPT_BLOCK_REQUIRED", record)
    prompt, _ = locator_text(path.read_text(encoding="utf-8"), loc["locator"])
    guards = [{"path": str(path), "sha256": row["version"]["sha256"]},
              {"path": str(machine), "sha256": row["record_sha256"]}]
    # Guard every registered source, not only the selected prompt, against overwrite.
    from production_state import read_json, script_path
    state = read_json(root / data["state_file"])
    for a in state["artifacts"]:
        for field, sha in (("path","sha256"),("record_path","record_sha256")):
            guard = {"path": str(inside(root,a[field])), "sha256": a[sha]}
            if guard not in guards:
                guards.append(guard)
    script = script_path(root,data)
    guards.append({"path":str(script),"sha256":digest(script.read_bytes())})
    for file in (Path(config).resolve(), root / data["state_file"]):
        guards.append({"path": str(file), "sha256": digest(file.read_bytes())})
    return {"prompt": prompt, "scope": row["scope"], "sources": [loc | row["version"]],
            "record_id": record, "kind": row["kind"]}, guards
