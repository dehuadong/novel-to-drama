"""Independent storyboard-director production CLI."""
import argparse
import json
import os
import sys
import tempfile
import hashlib
from pathlib import Path
# Resolve registered B-side modules by skill identity and internal module name.
from production_runtime import load_registered_modules, load_registered_module
load_registered_modules()
from production_state import ConfigError, load_config, read_json, main as state_main
from production_resources import resource, task, resolve_video_payload


class JsonArgumentParser(argparse.ArgumentParser):
    def error(self, message):
        raise ConfigError("INVALID_ARGUMENTS", message)


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    if argv and argv[0] == "check" and "--task" in argv:
        from production_contract import main as task_main
        return task_main(argv[1:])
    if argv and (argv[0] == "audit" or (argv[0] == "check" and "--unit" in argv)):
        from audit_contract import main as audit_main
        return audit_main(argv[1:])
    if argv and argv[0] in ("init", "config", "state", "update-state", "recover"):
        return state_main(argv)
    parser = JsonArgumentParser(allow_abbrev=False, epilog="Delivery initialization: audit --init. Independent state commands: init, config, state, update-state, recover. Use COMMAND --help for options.")
    sub = parser.add_subparsers(dest="operation", required=True)
    source = sub.add_parser("script")
    source.add_argument("action", choices=("inspect", "read", "impact", "select"))
    source.add_argument("--input", required=True)
    source.add_argument("--config")
    source.add_argument("--workline")
    source.add_argument("--apply", action="store_true")
    source.add_argument("--preview-id")
    for name in ("task", "resource"):
        command = sub.add_parser(name)
        command.add_argument("id")
        if name == "task":
            command.add_argument("--context")
            command.add_argument("--config")
            command.add_argument("--workline")
            command.add_argument("--decisions",
                                 help="JSON list or {decisions:[...]} user decisions for no-config tasks")
    style = sub.add_parser("style")
    style.add_argument("action", choices=["list", "search", "filter", "get", "recommend", "extract"])
    for flag in ("id", "query", "media", "tag", "selected-id", "phase", "branch", "hybrid-roles", "version"):
        style.add_argument("--" + flag)
    style.add_argument("--prefer-tag", action="append", default=[])
    style.add_argument("--task", action="append", default=[])
    style.add_argument("--limit", type=int, default=5)
    template = sub.add_parser("template")
    template.add_argument("id")
    template.add_argument("--input")
    prompt = sub.add_parser("prompt-check")
    prompt.add_argument("--input", required=True)
    project = sub.add_parser("project")
    project.add_argument("action", choices=["query", "context", "affected", "handoff", "resume", "batch", "migrate-layout", "views"])
    project.add_argument("--views-root")
    project.add_argument("--config", required=True)
    project.add_argument("--workline")
    project.add_argument("--apply", action="store_true")
    project.add_argument("--kind")
    project.add_argument("--id")
    project.add_argument("--at")
    project.add_argument("--input")
    project.add_argument("--upstream-complete", action="store_true")
    project.add_argument("--impact-reviewed", action="store_true")
    compile_command = sub.add_parser("compile")
    compile_sub = compile_command.add_subparsers(dest="compile_kind", required=True)
    for compile_kind in ("image", "preview", "storyboard", "video", "audio", "package"):
        command = compile_sub.add_parser(compile_kind)
        command.add_argument("--input")
        command.add_argument("--artifact")
        command.add_argument("--batch-id")
        command.add_argument("--record")
        command.add_argument("--output")
        command.add_argument("--format", choices=["json", "text"], default="json")
        if compile_kind in ("image", "preview", "storyboard", "video", "audio", "package"):
            command.add_argument("--config")
            command.add_argument("--workline")
    video_check = sub.add_parser("video-check")
    video_check.add_argument("--input")
    video_check.add_argument("--artifact")
    video_check.add_argument("--record")
    video_check.add_argument("--config")
    video_check.add_argument("--workline")
    storyboard = sub.add_parser("storyboard")
    storyboard.add_argument("action", choices=["validate", "apply-events"])
    storyboard.add_argument("--input", required=True)
    check = sub.add_parser("check")
    check.add_argument("--config", required=True)

    for reader in (check, project):
        reader.add_argument("--units")
        reader.add_argument("--scene")
    check.add_argument("--phase", required=True)
    check.add_argument("--workline")
    check.add_argument("--brief", action="store_true")
    check.add_argument("--project-manifest", help="Project-relative manifest for explicit paired checks")
    check.add_argument("--paired-artifact", action="append", help="Artifact ID to compare in both registries")
    envelope = {"schema_version": 1, "operation": None,
                "scope": {}, "input_versions": {}, "status": "OK",
                "result": None, "diagnostics": [], "coverage": {}}
    code = 0
    output_text = None
    model_selection = model_config_guard = None
    data = {}
    try:
        args = parser.parse_args(argv)
        envelope["operation"] = f"compile.{args.compile_kind}" if args.operation == "compile" else args.operation
        selection = None
        if getattr(args, "batch_id", None) is not None and not args.config:
            raise ConfigError("INVALID_PROJECT_COMPILE", "--batch-id requires registered input")
        if getattr(args, "brief", False) and (not args.units or args.phase != "P10"):
            raise ConfigError("INVALID_ARGUMENTS", "--brief requires P10 --units")
        target = args.id if args.operation == "project" and args.action == "context" else None
        if target is not None and (not target.strip() or not args.units):
            raise ConfigError("INVALID_ARGUMENTS", "context --id requires --units")
        if getattr(args, "units", None) is not None or getattr(args, "scene", None) is not None:
            from production_project import ReadScope
            if (not args.units or not args.workline or
                    (args.operation == "project" and (args.action not in ("context", "affected") or args.apply))
                    or (args.operation == "check" and (args.project_manifest or args.paired_artifact))):
                raise ConfigError("INVALID_ARGUMENTS", "read-only --units requires --workline")
            selection = ReadScope(args.config, args.workline, args.units, args.scene, getattr(args, "phase", None), record_id=target)
        def load_input(path):
            raw = sys.stdin.read() if path == "-" else Path(path).read_text(encoding="utf-8")
            def unique(pairs):
                value = {}
                for key, item in pairs:
                    if key in value:
                        raise ConfigError("DUPLICATE_JSON_KEY", key)
                    value[key] = item
                return value
            def reject_constant(value):
                raise ConfigError("INVALID_JSON_CONSTANT", value)
            try:
                data = json.loads(raw, object_pairs_hook=unique, parse_constant=reject_constant)
            except ConfigError:
                raise
            except ValueError as exc:
                raise ConfigError("INVALID_JSON", str(exc)) from exc
            if not isinstance(data, dict):
                raise ConfigError("INVALID_JSON", "Expected a JSON object")
            return data
        if args.operation == "script":
            from production_project import script_request
            data = load_input(args.input)
            result = script_request(args, data)
            envelope.update(operation="script." + args.action, result=result,
                            diagnostics=result.get("diagnostics", []))
            partial = any(d["code"] != "SCRIPT_DUPLICATE" for d in envelope["diagnostics"])
            envelope["status"] = "PARTIAL" if partial else "OK"
            print(json.dumps(envelope, ensure_ascii=False))
            return 2 if partial else 0

        def project_model_context(config_data, workline):
            configured_line = config_data["scope"].get("workline")
            if workline is not None and (not workline.strip() or workline == "shared"):
                raise ConfigError("INVALID_WORKLINE", str(workline))
            if configured_line and workline is not None and configured_line != workline:
                raise ConfigError("PROJECT_SCOPE_MISMATCH", "workline differs from project configuration")
            scope = {"project": config_data["production_project_id"]}
            if workline or configured_line:
                scope["workline"] = workline or configured_line
            return scope

        def config_guard(path):
            return {"path": str(Path(path).resolve()),
                    "sha256": hashlib.sha256(Path(path).read_bytes()).hexdigest()}

        def video_project_context(data):
            if not args.config or not args.workline:
                raise ConfigError("MISSING_FIELD", "video project resolution requires both --config and --workline")
            from production_project import records
            from production_state import verify_source_guards
            guard = config_guard(args.config)
            project_data, _, indexed, diagnostics = records(args.config, args.workline)
            verify_source_guards([guard])
            scope = project_model_context(project_data, args.workline)
            actual_scope = data.get("scope")
            if not isinstance(actual_scope, dict) or any(actual_scope.get(k) != v for k, v in scope.items()):
                raise ConfigError("PACKAGE_SCOPE_MISMATCH", "video scope must match --config and --workline")
            _, project_root = load_config(args.config)
            state_data = read_json(project_root / project_data["state_file"])
            return project_data, indexed, diagnostics, guard, state_data

        def atomic_write(target, content, input_path, input_digest, source_guards=None):
            target = Path(target)
            if target.is_symlink():
                raise ConfigError("SYMLINK_OUTPUT", str(target))
            target = target.absolute()
            if input_path and input_path != "-" and Path(input_path).resolve() == target.resolve():
                raise ConfigError("OUTPUT_OVERWRITES_INPUT", str(target))
            source_guards = source_guards or []
            if any(Path(item["path"]).resolve() == target.resolve() for item in source_guards):
                raise ConfigError("OUTPUT_OVERWRITES_PROJECT_SOURCE", str(target))
            if not target.parent.is_dir():
                raise ConfigError("OUTPUT_PARENT_NOT_FOUND", str(target.parent))
            if input_path and input_path != "-" and hashlib.sha256(Path(input_path).read_bytes()).hexdigest() != input_digest:
                raise ConfigError("SOURCE_CHANGED_DURING_COMPILE", str(input_path))
            from production_state import verify_source_guards
            verify_source_guards(source_guards)
            temp = None
            try:
                with tempfile.NamedTemporaryFile(mode="w", encoding="utf-8", dir=target.parent,
                                                 delete=False) as stream:
                    temp = Path(stream.name)
                    stream.write(content)
                    stream.flush()
                    os.fsync(stream.fileno())
                if input_path and input_path != "-" and hashlib.sha256(Path(input_path).read_bytes()).hexdigest() != input_digest:
                    raise ConfigError("SOURCE_CHANGED_DURING_COMPILE", str(input_path))
                verify_source_guards(source_guards)
                os.replace(temp, target)
                temp = None
            finally:
                if temp is not None:
                    temp.unlink(missing_ok=True)
        if args.operation == "project" and args.action == "migrate-layout":
            from production_migration import migrate_layout
            result = migrate_layout(args.config, args.apply)
            envelope["result"] = result
            if result["blockers"]:
                envelope["status"], code = "PARTIAL", 2
            print(json.dumps(envelope, ensure_ascii=False))
            return code
        if args.operation == "project" and not args.workline:
            raise ConfigError("MISSING_FIELD", "workline")
        if args.operation in ("compile","video-check") and any((args.config, args.workline, args.artifact, args.record)):
            if not all((args.config, args.workline, args.artifact, args.record)) or args.input:
                raise ConfigError("INVALID_PROJECT_COMPILE", "registered config/workline/artifact/record required; no duplicate input")
            from production_compile import compile_registered
            result, guards = compile_registered(args.compile_kind if args.operation == "compile" else "video", args.config, args.workline, args.artifact, args.record,
                                                batch_id=getattr(args, "batch_id", None), formal=args.operation == "compile")
            envelope["result"] = result
            if result.get("capacity_gate") is not None:
                envelope["capacity_gate"] = result["capacity_gate"]
            envelope["scope"] = result["scope"]
            envelope["input_versions"] = {"resolved": result["sources"]}
            envelope["diagnostics"] = result.get("diagnostics",[])
            envelope["coverage"] = result.get("coverage",{})
            if envelope["diagnostics"]:
                envelope["status"], code = "PARTIAL", 2
            envelope["input_versions"]["project_config_sha256"] = config_guard(args.config)["sha256"]
            from production_state import verify_source_guards
            verify_source_guards(guards)
            rendered = result["prompt"] if getattr(args,"format",None) == "text" else json.dumps(envelope, ensure_ascii=False)
            if getattr(args,"output",None):
                from production_state import inside
                target = Path(args.output).resolve()
                cfg,root=load_config(args.config)
                state=read_json(root/cfg["state_file"])
                protected={inside(root,a[k]) for a in state["artifacts"] for k in ("path","record_path")}
                if target in protected or any(target == Path(g["path"]).resolve() for g in guards):
                    raise ConfigError("OUTPUT_OVERWRITES_PROJECT_SOURCE", str(target))
                atomic_write(args.output, rendered, None, None, guards)
            print(rendered)
            return code
        if args.operation == "compile":
            if not args.input:
                raise ConfigError("MISSING_FIELD", "input")
            source_guards = []
            model_selection = None
            model_config_guard = None
            from production_compile import compile_prompt
            raw = sys.stdin.read() if args.input == "-" else Path(args.input).read_text(encoding="utf-8")
            input_digest = hashlib.sha256(raw.encode("utf-8")).hexdigest()
            def unique_compile(pairs):
                value = {}
                for key, item in pairs:
                    if key in value:
                        raise ConfigError("DUPLICATE_JSON_KEY", key)
                    value[key] = item
                return value
            def reject_compile_constant(value):
                raise ConfigError("INVALID_JSON_CONSTANT", value)
            try:
                data = json.loads(raw, object_pairs_hook=unique_compile, parse_constant=reject_compile_constant)
            except ConfigError:
                raise
            except ValueError as exc:
                raise ConfigError("INVALID_JSON", str(exc)) from exc
            if not isinstance(data, dict):
                raise ConfigError("INVALID_JSON", "Expected an object")
            if args.compile_kind == "package" and (getattr(args, "config", None) or getattr(args, "workline", None)):
                if not args.config or not args.workline:
                    raise ConfigError("MISSING_FIELD", "package project resolution requires both --config and --workline")
                from production_project import records
                from production_state import inside, script_guards, read_script
                config_snapshot, config_root = load_config(args.config)
                state_path = inside(config_root, config_snapshot["state_file"])
                source_guards = [
                    {"path": str(Path(args.config).resolve()),
                     "sha256": hashlib.sha256(Path(args.config).read_bytes()).hexdigest()},
                    {"path": str(state_path), "sha256": hashlib.sha256(state_path.read_bytes()).hexdigest()}
                ]
                project_data, project_root, indexed, project_diagnostics = records(args.config, args.workline)
                for row in indexed:
                    source_guards.append({
                        "path": str(inside(project_root, row["source_locator"]["path"])),
                        "sha256": row["version"]["sha256"]
                    })
                script_ref_for_guard = project_data.get("script_input")
                if script_ref_for_guard:
                    source_guards.extend(script_guards(project_root, project_data))
                if data.get("scope", {}).get("project") != project_data["production_project_id"] or data.get("scope", {}).get("workline") != args.workline:
                    raise ConfigError("PACKAGE_SCOPE_MISMATCH", "package scope must match --config and --workline")
                data["source_catalog"] = [{
                    "scope": row["scope"], "artifact_id": row["source_locator"]["artifact_id"],
                    "revision": row["version"]["revision"], "sha256": row["version"]["sha256"],
                    "record_id": row["id"], "access": row["access"], "payload": row["payload"]
                } for row in indexed]
                script_ref = project_data.get("script_input")
                if script_ref:
                    script_bytes = read_script(project_root, project_data)["content"].encode()
                    data["source_catalog"].append({
                        "scope": {"project": project_data["production_project_id"]},
                        "artifact_id": script_ref.get("artifact_id", "script-input"),
                        "revision": script_ref["revision"], "sha256": hashlib.sha256(script_bytes).hexdigest(),
                        "record_id": script_ref.get("record_id", "SCRIPT"),
                        "access": {"shared": True}, "payload": {"text": script_bytes.decode("utf-8")}
                    })
                data["project_index_diagnostics"] = project_diagnostics
                data["resolved_source_versions"] = [{
                    "scope": row["scope"], "artifact_id": row["source_locator"]["artifact_id"],
                    "record_id": row["id"], "revision": row["version"]["revision"],
                    "sha256": row["version"]["sha256"]
                } for row in indexed]
                if script_ref:
                    data["resolved_source_versions"].append({
                        "scope": {"project": project_data["production_project_id"]},
                        "artifact_id": script_ref.get("artifact_id", "script-input"),
                        "record_id": script_ref.get("record_id", "SCRIPT"),
                        "revision": script_ref["revision"],
                        "sha256": hashlib.sha256(script_bytes).hexdigest()
                    })
            resolved_image_records = None
            if args.compile_kind in ("image", "preview"):
                validation = {"status": "OK", "diagnostics": []}
                if args.config or args.workline:
                    if not args.config or not args.workline:
                        raise ConfigError("MISSING_FIELD", "image project resolution requires both --config and --workline")
                    from production_project import records, reference_targets
                    from production_state import inside, script_guards, read_script
                    snapshot, root = load_config(args.config)
                    state_path = inside(root, snapshot["state_file"])
                    protected = [Path(args.config).resolve(), state_path]
                    state = json.loads(state_path.read_text(encoding="utf-8"))
                    protected.extend(inside(root, a["path"]) for a in state.get("artifacts", []))
                    source_guards = [{"path": str(p), "sha256": hashlib.sha256(p.read_bytes()).hexdigest()}
                                     for p in protected if p.is_file()]
                    source_guards.extend(script_guards(root, snapshot))
                    project_data, _, indexed, index_diagnostics = records(args.config, args.workline)
                    if data.get("scope") != {"project": project_data["production_project_id"], "workline": args.workline}:
                        raise ConfigError("IMAGE_SCOPE_MISMATCH", "image scope must match project/workline")
                    resolved = []
                    if args.compile_kind == "preview":
                        ref = data.get("storyboard_ref")
                        if not isinstance(ref, dict) or not isinstance(ref.get("scope"), dict) or not ref.get("record_id"):
                            raise ConfigError("INVALID_REFERENCE", "preview requires canonical storyboard_ref")
                        rows, error = reference_targets(ref, project_data["production_project_id"], indexed)
                        if error or len(rows) != 1:
                            raise ConfigError(error or "AMBIGUOUS_REFERENCE", str(ref))
                        row = rows[0]
                        if row["kind"] != "storyboard" or row["access"]["shared"]:
                            raise ConfigError("INVALID_STORYBOARD_SOURCE", str(ref))
                        if ref["revision"] != row["version"]["revision"] or (ref.get("sha256") and ref["sha256"] != row["version"]["sha256"]):
                            raise ConfigError("STALE_REFERENCE", str(ref))
                        if "selector" in ref:
                            raise ConfigError("UNVERIFIED_SELECTOR", str(ref))
                        if data.get("source_versions", {}).get("storyboard") != ref["revision"]:
                            raise ConfigError("STALE_REFERENCE", "declared storyboard version")
                        if "storyboard" in data and data["storyboard"] != row["payload"]:
                            raise ConfigError("STORYBOARD_SOURCE_MISMATCH", str(ref))
                        data["storyboard"] = row["payload"]
                        resolved.append({"scope": row["scope"], "artifact_id": row["source_locator"]["artifact_id"],
                                         "record_id": row["id"], **row["version"]})
                    resolved_image_records = []
                    references = data.get("references", [])
                    if not isinstance(references, list):
                        raise ConfigError("INVALID_REFERENCE", "references must be a list")
                    for item in references:
                        ref = item.get("ref") if isinstance(item, dict) else None
                        if not isinstance(ref, dict) or not isinstance(ref.get("scope"), dict) or not ref.get("record_id"):
                            raise ConfigError("INVALID_REFERENCE", "image project reference requires canonical record identity")
                        rows, error = reference_targets(ref, project_data["production_project_id"], indexed)
                        if error or len(rows) != 1:
                            raise ConfigError(error or "AMBIGUOUS_REFERENCE", str(ref))
                        row = rows[0]
                        if row["kind"] not in ("asset", "variant", "image_target") or item.get("asset") != row["id"]:
                            raise ConfigError("IMAGE_REFERENCE_IDENTITY_MISMATCH", str(ref))
                        if row["access"]["shared"] and item.get("shared") is not True:
                            raise ConfigError("CROSS_WORKLINE_REFERENCE", str(ref))
                        if ref["revision"] != row["version"]["revision"] or (ref.get("sha256") and ref["sha256"] != row["version"]["sha256"]):
                            raise ConfigError("STALE_REFERENCE", str(ref))
                        if "selector" in ref:
                            raise ConfigError("UNVERIFIED_SELECTOR", str(ref))
                        resolved_image_records.append((item, row))
                        resolved.append({"scope": row["scope"], "artifact_id": row["source_locator"]["artifact_id"],
                                         "record_id": row["id"], **row["version"]})
                    data["resolved_source_versions"] = resolved
            elif args.compile_kind == "video":
                if "segment" not in data:
                    raise ConfigError("MISSING_SEGMENT", "P12 compile requires a generation segment")
                from production_video import validate_segment, VideoCapacityError
                project_data = None
                if args.config or args.workline:
                    project_data, indexed, index_diagnostics, model_config_guard, project_state = video_project_context(data)
                    source_guards.append(model_config_guard)
                    from production_state import script_guards
                    source_guards.extend(script_guards(Path(args.config).resolve().parent, project_data))
                data, model_selection = resolve_video_payload(
                    data, project_config=project_data,
                    state=project_state if project_data is not None else None, workline=args.workline,
                    decisions=project_state.get("decisions", []) if project_data is not None else None)
                validation = validate_segment(data)
                if validation["status"] == "ERROR":
                    raise VideoCapacityError("VIDEO_STRUCTURE_INVALID",
                        ", ".join(d["code"] for d in validation["diagnostics"] if d["severity"] == "error"),
                        validation.get("capacity_match"))
                if project_data is not None:
                    from production_video import validate_segment_sources
                    integrated = validate_segment_sources(data, indexed, index_diagnostics)
                    if integrated["status"] != "ERROR":
                        from production_compile import consume_plan
                        consume_plan(data["segment"], data["segment"].get("id"), data["scope"], project_data, project_state, indexed)
                    validation["diagnostics"].extend(integrated["diagnostics"])
                    errors = [d for d in validation["diagnostics"] if d.get("severity") == "error"]
                    warnings = [d for d in validation["diagnostics"] if d.get("severity") == "warning"]
                    validation["status"] = "ERROR" if errors else "PARTIAL" if warnings else "OK"
                    validation["cross_stage"] = {"status": integrated["status"], "coverage": integrated["coverage"]}
                    used_refs = [data["segment"].get(key) for key in
                                 ("entry_state_ref", "exit_state_ref", "reference_plan_ref")]
                    used_refs.extend(item.get("ref") for item in data["segment"].get("reference_plan", [])
                                     if isinstance(item, dict))
                    resolved_rows = []
                    for ref in used_refs:
                        if not isinstance(ref, dict) or not isinstance(ref.get("scope"), dict):
                            continue
                        matches = [row for row in indexed
                                   if row["scope"].get("project") == ref["scope"].get("project")
                                   and row["scope"].get("workline") == ref["scope"].get("workline")
                                   and row["source_locator"].get("artifact_id") == ref.get("artifact_id")
                                   and (ref.get("record_id") is None or row["id"] == ref.get("record_id"))]
                        if len(matches) == 1 and matches[0] not in resolved_rows:
                            resolved_rows.append(matches[0])
                    data["resolved_source_versions"] = [
                        {"scope": row["scope"], "artifact_id": row["source_locator"]["artifact_id"],
                         "record_id": row["id"], "revision": row["version"]["revision"],
                         "sha256": row["version"]["sha256"]}
                        for row in resolved_rows
                    ]
            elif args.compile_kind == "audio":
                from production_audio import validate_audio, validate_audio_sources
                validation = validate_audio(data)
                if validation["status"] == "ERROR":
                    raise ConfigError("AUDIO_STRUCTURE_INVALID", ", ".join(d["code"] for d in validation["diagnostics"] if d.get("severity", "error") == "error"))
                if getattr(args, "config", None) or getattr(args, "workline", None):
                    if not args.config or not args.workline:
                        raise ConfigError("MISSING_FIELD", "audio project resolution requires both --config and --workline")
                    from production_project import records
                    source_guards.extend(script_guards(root, snapshot))
                    project_data, _, indexed, index_diagnostics = records(args.config, args.workline)
                    if data.get("scope", {}).get("project") != project_data["production_project_id"] or data.get("scope", {}).get("workline") != args.workline:
                        raise ConfigError("PACKAGE_SCOPE_MISMATCH", "audio scope must match --config and --workline")
                    p13_rows = [row for row in indexed if row.get("kind") in
                                ("voice_profile", "utterance", "sound_event", "edit_link", "bgm_cue")]
                    data["records"] = p13_rows
                    integrated = validate_audio_sources(data, indexed, index_diagnostics)
                    validation["diagnostics"] = integrated["diagnostics"]
                    validation["status"] = integrated["status"]
                    data["records"] = integrated.get("records", p13_rows)
                    consumed_rows = integrated.get("records", []) + integrated.get("p12_sources", [])
                    data["resolved_source_versions"] = [
                        {"scope": row["scope"], "artifact_id": row["source_locator"]["artifact_id"],
                         "record_id": row["id"], "revision": row["version"]["revision"],
                         "sha256": row["version"]["sha256"]}
                        for row in consumed_rows
                    ]
                    validation["cross_stage"] = {"status": integrated["status"],
                                                 "coverage": integrated["coverage"]}
                    if integrated["status"] == "ERROR":
                        raise ConfigError("AUDIO_SOURCE_INVALID", ", ".join(
                            d["code"] for d in integrated["diagnostics"]
                            if d.get("severity", "error") == "error"))
            else:
                from production_package import apply_project_index_diagnostics, require_valid_package, validate_package
                validation = validate_package(data)
                require_valid_package(validation, units=data.get("unit_ids"))
                if data.get("project_index_diagnostics"):
                    validation = apply_project_index_diagnostics(
                        validation, data.get("project_index_diagnostics"))
                if validation["status"] == "ERROR":
                    raise ConfigError("PACKAGE_SOURCE_INDEX_INVALID", ", ".join(
                        d["code"] + "@" + d.get("location", "") for d in validation["diagnostics"]
                        if d["severity"] == "error"))
                # The project index is a lookup catalogue; the package envelope records
                # only versions actually referenced by delivery batches.
                used_versions, seen_versions = [], set()
                catalog = data.get("source_catalog", [])
                for batch in data.get("ordered_batches", []):
                    for item in batch.get("artifact_refs", []):
                        ref = item.get("ref", {})
                        identity = (tuple(sorted(ref.get("scope", {}).items())),
                                    ref.get("artifact_id"), ref.get("record_id"), ref.get("revision"))
                        if identity in seen_versions:
                            continue
                        seen_versions.add(identity)
                        matches = [row for row in catalog
                                   if row.get("scope") == ref.get("scope")
                                   and row.get("artifact_id") == ref.get("artifact_id")
                                   and row.get("revision") == ref.get("revision")
                                   and (ref.get("record_id") is None or row.get("record_id") == ref.get("record_id"))]
                        if len(matches) == 1:
                            row = matches[0]
                            used_versions.append({
                                "scope": row["scope"], "artifact_id": row["artifact_id"],
                                "record_id": row.get("record_id"), "revision": row["revision"],
                                "sha256": row.get("sha256")
                            })
                data["resolved_source_versions"] = used_versions
            style_source = None
            if args.compile_kind in ("image", "preview", "video") and "style_source_ref" in data:
                from production_project import reference_targets
                if not args.config or not args.workline:
                    raise ConfigError("STYLE_SOURCE_UNRESOLVED", "project config and workline required")
                ref = data["style_source_ref"]
                if not isinstance(ref, dict) or ref.get("scope") != data.get("scope") or not ref.get("record_id") or "selector" in ref:
                    raise ConfigError("INVALID_STYLE_SOURCE", "canonical same-workline record required")
                rows, error = reference_targets(ref, project_data["production_project_id"], indexed)
                if error or len(rows) != 1:
                    raise ConfigError(error or "STYLE_SOURCE_UNRESOLVED", str(ref))
                row = rows[0]
                if row["version"]["revision"] != ref.get("revision") or (ref.get("sha256") and ref["sha256"] != row["version"]["sha256"]):
                    raise ConfigError("STALE_STYLE_SOURCE", str(ref))
                baseline = row["payload"].get("style_baseline")
                if not isinstance(baseline, dict) or baseline != data.get("inherited_style"):
                    raise ConfigError("STYLE_SOURCE_MISMATCH", str(ref))
                style_source = {"scope": row["scope"], "artifact_id": row["source_locator"]["artifact_id"],
                                "record_id": row["id"], **row["version"]}
                data.setdefault("resolved_source_versions", []).append(style_source)
            if args.compile_kind == "package":
                from production_package import compile_package
                result = compile_package(data)
                result["diagnostics"] = validation["diagnostics"]
                result["coverage"] = validation["coverage"]
            else:
                result = compile_prompt(args.compile_kind, data, resolved_records=resolved_image_records)
            if model_selection is not None:
                result["adapter_selection"] = model_selection
            if style_source is not None:
                result["style_inheritance_status"] = "RECORD_MATCHED"
                result["style_source"] = style_source
            envelope["result"] = result
            envelope["diagnostics"] = validation["diagnostics"]
            if result.get("capacity_gate") is not None:
                envelope["capacity_gate"] = result["capacity_gate"]
            for item in result.get("node_diagnostics", []):
                if item not in envelope["diagnostics"]:
                    envelope["diagnostics"].append(item)
            if args.compile_kind == "video":
                for item in result["capacity_match"]["diagnostics"]:
                    if item not in envelope["diagnostics"]:
                        envelope["diagnostics"].append(item)
            if (result.get("node_diagnostics") or
                    args.compile_kind == "video" and result["capacity_match"]["diagnostics"]) and validation["status"] == "OK":
                validation["status"] = "PARTIAL"
            if validation["status"] == "PARTIAL":
                envelope["status"], code = "PARTIAL", 2
            envelope["scope"] = data.get("scope", {})
            envelope["input_versions"] = {"declared": data.get("source_versions", {}),
                                          "resolved": data.get("resolved_source_versions", [])}
            if model_config_guard is not None:
                from production_state import verify_source_guards
                verify_source_guards([model_config_guard])
                envelope["input_versions"]["project_config_sha256"] = model_config_guard["sha256"]
            if "resource_versions" in result:
                envelope["input_versions"]["resources"] = result["resource_versions"]
            if args.compile_kind in ("video", "audio") and "cross_stage" in validation:
                envelope["result"]["cross_stage"] = validation["cross_stage"]
            envelope["coverage"] = (result.get("coverage", {
                "sections": len(result.get("section_order", [])),
                "references": len(result.get("used_tokens", []))})
                if args.compile_kind == "video" else result["coverage"])
            if validation["status"] == "PARTIAL":
                envelope["status"], code = "PARTIAL", 2
            if envelope["status"] != "PARTIAL":
                envelope["status"] = "OK"
            if args.format == "text":
                output_text = result["prompt"]
            if args.output:
                rendered = result["prompt"] if args.format == "text" else json.dumps(envelope, ensure_ascii=False, indent=2) + "\n"
                atomic_write(args.output, rendered, args.input, input_digest, source_guards)
                envelope["result"]["output_path"] = str(Path(args.output).absolute())
        elif args.operation == "video-check":
            from production_video import validate_video
            data = load_input(args.input)
            project_data = None
            if args.config or args.workline:
                project_data, project_records, project_diagnostics, guard, project_state = video_project_context(data)
            data, model_selection = resolve_video_payload(
                data, project_config=project_data,
                state=project_state if project_data is not None else None, workline=args.workline,
                decisions=project_state.get("decisions", []) if project_data is not None else None)
            result = validate_video(data)
            if project_data is not None:
                from production_video import validate_segment_sources
                integrated = validate_segment_sources(data, project_records, project_diagnostics)
                if integrated["status"] != "ERROR":
                    from production_compile import consume_plan
                    consume_plan(data["segment"], data["segment"].get("id"), data["scope"], project_data, project_state, project_records)
                for item in integrated["diagnostics"]:
                    if item not in result["diagnostics"]:
                        result["diagnostics"].append(item)
                errors = [item for item in result["diagnostics"] if item.get("severity") == "error"]
                warnings = [item for item in result["diagnostics"] if item.get("severity") == "warning"]
                result["status"] = "ERROR" if errors else "PARTIAL" if warnings else "OK"
                result["cross_stage"] = {"status": integrated["status"], "coverage": integrated["coverage"]}
            envelope["result"] = result.get("result", {})
            if result.get("capacity_gate") is not None:
                envelope["capacity_gate"] = result["capacity_gate"]
            if model_selection is not None:
                envelope["result"]["adapter_selection"] = model_selection
            if project_data is not None:
                from production_state import verify_source_guards
                verify_source_guards([guard])
                envelope["input_versions"]["project_config_sha256"] = guard["sha256"]
            if "cross_stage" in result:
                envelope["result"]["cross_stage"] = result["cross_stage"]
            envelope["scope"] = data.get("scope", {})
            envelope["diagnostics"] = result["diagnostics"]
            envelope["coverage"] = result["coverage"]
            envelope["status"] = result["status"]
            if result["status"] == "ERROR":
                code = 1
            elif result["status"] == "PARTIAL":
                code = 2
        elif args.operation == "project":
            from production_project import query, context, affected
            if args.action == "views":
                from production_views import generate
                if any((args.id, args.kind, args.at, args.input, args.upstream_complete, args.impact_reviewed)):
                    raise ConfigError("INVALID_ARGUMENTS", "views uses the authorized roster")
                result = generate(args.config, args.workline, args.views_root, args.apply)
            elif args.action == "batch":
                from production_state import batch_command
                if not args.input:
                    raise ConfigError("MISSING_FIELD", "batch request")
                result = batch_command(args.config, args.workline, load_input(args.input), args.apply)
            elif args.action == "query":
                if not args.kind:
                    raise ConfigError("MISSING_FIELD", "kind")
                result = query(args.config, args.workline, args.kind, args.id, args.at)
            elif args.action == "context":
                result = context(args.config, args.workline, selection=selection)
            elif args.action == "affected":
                if not args.input:
                    raise ConfigError("MISSING_FIELD", "input")
                change = load_input(args.input)
                if "scope" in change:
                    data, _ = load_config(args.config)
                    scope = change["scope"]
                    if not isinstance(scope, dict) or scope.get("project") != data["production_project_id"]:
                        raise ConfigError("REFERENCE_SCOPE_MISMATCH", str(scope))
                result = affected(args.config, args.workline, change["artifact_id"],
                                  change["revision"], change["sha256"], change.get("record_id"),
                                  change.get("scope", {}).get("workline"), change.get("package"), change.get("selector"), selection=selection)
            elif args.action == "handoff":
                if not args.input:
                    raise ConfigError("MISSING_FIELD", "input")
                from production_recovery import handoff
                result = handoff(args.config, args.workline, load_input(args.input))
            else:
                if not args.id:
                    raise ConfigError("MISSING_FIELD", "recovery id")
                from production_recovery import resume
                result = resume(args.config, args.workline, args.id,
                                upstream_complete=args.upstream_complete,
                                impact_reviewed=args.impact_reviewed)
            envelope["result"] = result
            envelope["scope"] = result["scope"]
            envelope["coverage"] = result["coverage"]
            envelope["diagnostics"] = result["diagnostics"]
            envelope["input_versions"] = {"records": [
                {"id": row["id"], "scope": row["scope"], "version": row["version"]}
                for row in result["records"]]}
            if "script" in result:
                envelope["input_versions"]["script"] = {k: result["script"][k] for k in ("revision", "sha256")}
            if result["diagnostics"]:
                envelope["status"], code = "PARTIAL", 2
            if args.action == "context" and any(d.get("severity") == "error" for d in result["diagnostics"]):
                envelope["status"], code = "ERROR", 1
                envelope["code"] = result["diagnostics"][0]["code"]
        elif args.operation == "storyboard":
            from production_storyboard import validate, apply_events
            data = read_json(args.input)
            if args.action == "validate":
                result = validate(data)
                envelope["result"] = result
                envelope["scope"] = data.get("scope", {})
                envelope["coverage"] = result["coverage"]
                envelope["diagnostics"] = result["diagnostics"]
                if result["status"] != "OK":
                    envelope["status"], code = "ERROR", 1
            else:
                result = apply_events(data.get("initial_states"), data.get("events"))
                envelope["result"] = result
                envelope["scope"] = data.get("scope", {})
                envelope["coverage"] = {"instances": len(result["states"]) if isinstance(result["states"], dict) else 0,
                                        "events": len(data.get("events", []))}
                envelope["diagnostics"] = result["diagnostics"]
                if result["diagnostics"]:
                    envelope["status"], code = "PARTIAL", 2
        elif args.operation == "check":
            from production_validation import validate_configured, check_selection
            envelope["result"] = check_selection(args.config, selection) if selection else validate_configured(
                args.config, "production", args.phase, args.workline,
                project_manifest=args.project_manifest, paired_artifacts=args.paired_artifact)
            data, root = load_config(args.config)
            envelope["scope"] = {"project_id": data["production_project_id"], "part": "production",
                                 "phase": args.phase, "workline": args.workline}
            envelope["input_versions"] = {"config_schema": data["schema_version"]}
            envelope["input_versions"]["script_revision"] = data["script_input"]["revision"]
            checks = envelope["result"]["checks"]
            envelope["coverage"] = {"checks": len(checks), **{
                status.lower(): sum(item["status"] == status for item in checks)
                for status in ("PASS", "FAIL", "UNVERIFIED", "NOT_APPLICABLE")}}
            if args.brief:
                grouped, compact = {}, []
                for item in checks:
                    if item["id"] != "P10_IMAGE_PROMPT":
                        compact.append(item)
                        continue
                    key = item.get("reused_from", item["unit"]), item["record_id"]
                    if key not in grouped:
                        grouped[key] = dict(item, units=[])
                        compact.append(grouped[key])
                    grouped[key]["units"].append(item["unit"])
                envelope["result"]["checks"] = compact
                envelope["coverage"]["image_groups"] = len(grouped)
            statuses = {item["status"] for item in checks}
            if "FAIL" in statuses:
                envelope["status"], code = "ERROR", 1
            elif "UNVERIFIED" in statuses:
                envelope["status"], code = "PARTIAL", 2
        elif args.operation == "template":
            from production_templates import compile_template
            result = compile_template(args.id, read_json(args.input) if args.input else None)
            envelope["result"] = result
            envelope["scope"] = {"template": args.id, "stage": "text"}
            envelope["input_versions"] = {"template_sha256": result["sha256"]}
            envelope["coverage"] = {"slots": len(result["slots"])}
        elif args.operation == "prompt-check":
            from production_validation import check_prompt_references
            record = read_json(args.input)
            checks = check_prompt_references(record["prompt"], record["references"])
            envelope["scope"] = {"stage": "text"}
            envelope["result"] = {"checks": checks, "media_readiness": "NOT_APPLICABLE"}
            envelope["coverage"] = {"checks": len(checks)}
            if any(c["status"] == "FAIL" for c in checks):
                envelope["status"], code = "ERROR", 1
        elif args.operation == "style":
            module = load_registered_module("n2d_style_library")
            envelope["scope"] = {"action": args.action, "phase": args.phase}
            if args.action == "recommend":
                result = module.recommend(module.LIB, media=args.media, tags=args.prefer_tag,
                    tasks=args.task, selected_id=args.selected_id, limit=args.limit)
            elif args.action == "extract":
                result = module.extract(module.LIB, key=args.id, phase=args.phase, branch=args.branch,
                    hybrid_roles=json.loads(args.hybrid_roles) if args.hybrid_roles else None, version=args.version)
            else:
                result = module.query(module.LIB, args.action, key=args.id, term=args.query,
                    media=args.media, tag=args.tag)
            envelope["result"] = result
            cards = result.get("cards", [result.get("card", result)] if "id" in result or "card" in result else [])
            envelope["input_versions"] = {"cards": {card["id"]: card["version"] for card in cards}}
            envelope["coverage"] = {"cards": len(cards)}
            if args.action == "recommend":
                envelope["status"], envelope["diagnostics"], code = module.recommendation_outcome(result, args.media)
            elif result.get("decision_required"):
                envelope["status"], code = "NEEDS_DECISION", 2
                decision = result["decision_required"]
                requirements = (result.get("cards") or [{}])[0].get("decision_requirements", [])
                diagnostic = result.get("reason")
                if diagnostic is None:
                    diagnostic = decision if isinstance(decision, str) else (
                        requirements[0] if requirements else "STYLE_DECISION_REQUIRED")
                envelope["diagnostics"].append({"code": diagnostic})
            elif not cards:
                envelope["status"], code = "PARTIAL", 2
                envelope["diagnostics"].append({"code": "NO_MATCH"})
        elif args.operation == "task":
            project_data, project_scope = None, {}
            task_context = read_json(args.context) if args.context else {}
            decisions = []
            state_data = None
            if args.workline is not None and not args.config:
                raise ConfigError("MISSING_FIELD", "task --workline requires --config")
            if args.decisions and args.config:
                raise ConfigError("INVALID_ARGUMENTS", "task --decisions is only for no-config tasks; project tasks read state.decisions")
            if args.config:
                from production_state import verify_source_guards, inside
                guard = config_guard(args.config)
                project_data, project_root = load_config(args.config)
                project_scope = project_model_context(project_data, args.workline)
                state_path = inside(project_root, project_data["state_file"])
                state_data = read_json(state_path) if state_path.is_file() else {}
                from production_decisions import validate_decisions
                validate_decisions(state_data.get("decisions", []), project_data["production_project_id"])
                decisions = state_data.get("decisions", [])
            elif args.decisions:
                from production_state import read as read_json_any
                payload = read_json_any(args.decisions)
                decisions = payload.get("decisions") if isinstance(payload, dict) else payload
                from production_decisions import validate_decisions
                validate_decisions(decisions)
            envelope["result"] = task(args.id, context=task_context,
                                      project_config=project_data, decisions=decisions,
                                      decision_scope=project_scope, state=state_data)
            result = envelope["result"]
            envelope["scope"] = {"task": args.id, "phase": result["phase"], **project_scope}
            envelope["input_versions"] = {"task": result["definition_version"],
                "resources": {r["id"]: r.get("version") for r in result["resources"]}}
            if args.config:
                verify_source_guards([guard])
                envelope["input_versions"]["project_config_sha256"] = guard["sha256"]
            envelope["coverage"] = {"resources": len(result["resources"]),
                                    "task_dependencies": len(result["dependency_order"])}
        else:
            envelope["result"] = resource(args.id)
            result = envelope["result"]
            resources = result["resolved_dependencies"] + [result]
            envelope["scope"] = {"resource": args.id}
            envelope["input_versions"] = {"resources": {r["id"]: r.get("version") for r in resources}}
            envelope["coverage"] = {"resources": len(resources)}
    except (ConfigError, OSError, ValueError, KeyError, TypeError) as exc:
        diagnostic = getattr(exc, "code", "EXECUTION_ERROR")
        envelope["status"] = "NEEDS_DECISION" if diagnostic == "NEEDS_DECISION" else "ERROR"
        from production_gate_contract import error_diagnostic
        envelope["diagnostics"].append(error_diagnostic(envelope["operation"], exc, data))
        if envelope["operation"] in ("compile.video","video-check") and getattr(exc, "capacity_match", None) is not None:
            envelope["capacity_match"] = exc.capacity_match
            from production_video import capacity_gate
            envelope["capacity_gate"] = capacity_gate(exc.capacity_match)
            envelope["scope"] = getattr(exc,"scope",data.get("scope", {}))
            if getattr(exc,"adapter_selection",None):
                envelope["adapter_selection"]=exc.adapter_selection
            if envelope["operation"]=="video-check":
                envelope["result"]={"capacity_match":exc.capacity_match,"adapter_selection":getattr(exc,"adapter_selection",None)}
            for item in exc.capacity_match.get("diagnostics",[]):
                if item not in envelope["diagnostics"]:
                    envelope["diagnostics"].append(item)
            if model_selection is not None:
                envelope["adapter_selection"] = model_selection
            if model_config_guard is not None:
                envelope["input_versions"]["project_config_sha256"] = model_config_guard["sha256"]
        code = 2 if diagnostic == "NEEDS_DECISION" else 1
    from production_gate_contract import enrich_envelope
    enrich_envelope(envelope)
    print(output_text if output_text is not None else json.dumps(envelope, ensure_ascii=False))
    return code


if __name__ == "__main__":
    raise SystemExit(main())
