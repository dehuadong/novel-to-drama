"""Unified N2D entry point. No automatic workflow advancement."""
import argparse
import json
import os
import sys
import tempfile
import hashlib
from pathlib import Path
from n2d_core import ConfigError, initialize, load_config, read_json, select_part
from n2d_resources import resource, task


class JsonArgumentParser(argparse.ArgumentParser):
    def error(self, message):
        raise ConfigError("INVALID_ARGUMENTS", message)


def main(argv=None):
    parser = JsonArgumentParser(allow_abbrev=False)
    sub = parser.add_subparsers(dest="operation", required=True)
    init = sub.add_parser("init")
    init.add_argument("--config", required=True)
    init.add_argument("--root", required=True)
    init.add_argument("--input", required=True)
    init.add_argument("--apply", action="store_true")
    init.add_argument("--extend", action="store_true")
    config = sub.add_parser("config")
    config.add_argument("--config", required=True)
    config.add_argument("--part", choices=["screenplay", "production"], required=True)
    for name in ("task", "resource"):
        command = sub.add_parser(name)
        command.add_argument("id")
        if name == "task":
            command.add_argument("--context")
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
    project.add_argument("action", choices=["query", "context", "affected"])
    project.add_argument("--config", required=True)
    project.add_argument("--workline", required=True)
    project.add_argument("--range")
    project.add_argument("--kind")
    project.add_argument("--id")
    project.add_argument("--at")
    project.add_argument("--input")
    workflow = sub.add_parser("workflow")
    workflow.add_argument("action", choices=["status", "task-set", "suspend", "resume",
                                               "phase-submit", "phase-confirm", "artifact-register"])
    workflow.add_argument("--config", required=True)
    workflow.add_argument("--task")
    workflow.add_argument("--workline")
    workflow.add_argument("--range")
    workflow.add_argument("--status")
    workflow.add_argument("--note")
    workflow.add_argument("--by-task")
    workflow.add_argument("--reason")
    workflow.add_argument("--resume-condition")
    workflow.add_argument("--resume-locator")
    workflow.add_argument("--recovery-context")
    workflow.add_argument("--condition-met", action="store_true")
    workflow.add_argument("--phase")
    workflow.add_argument("--report-path")
    workflow.add_argument("--artifact-ref", action="append", default=[])
    workflow.add_argument("--decision")
    workflow.add_argument("--artifact-id")
    workflow.add_argument("--owner-phase")
    workflow.add_argument("--path")
    workflow.add_argument("--revision")
    workflow.add_argument("--kind")
    workflow.add_argument("--shared-with", action="append", default=[])
    workflow.add_argument("--owner-task")
    workflow.add_argument("--shared-with-range", action="append", default=[])
    compile_command = sub.add_parser("compile")
    compile_sub = compile_command.add_subparsers(dest="compile_kind", required=True)
    for compile_kind in ("image", "preview", "video", "audio", "package"):
        command = compile_sub.add_parser(compile_kind)
        command.add_argument("--input", required=True)
        command.add_argument("--output")
        command.add_argument("--format", choices=["json", "text"], default="json")
        if compile_kind in ("image", "preview", "video", "audio", "package"):
            command.add_argument("--config")
            command.add_argument("--workline")
        if compile_kind in ("preview", "video", "package"):
            command.add_argument("--range")
    video_check = sub.add_parser("video-check")
    video_check.add_argument("--input", required=True)
    video_check.add_argument("--config")
    video_check.add_argument("--workline")
    video_check.add_argument("--range")
    storyboard = sub.add_parser("storyboard")
    storyboard.add_argument("action", choices=["validate", "apply-events"])
    storyboard.add_argument("--input", required=True)
    check = sub.add_parser("check")
    check.add_argument("--config", required=True)
    check.add_argument("--part", choices=["screenplay", "production"], required=True)
    check.add_argument("--phase", required=True)
    check.add_argument("--workline")
    envelope = {"schema_version": 1, "operation": None,
                "scope": {}, "input_versions": {}, "status": "OK",
                "result": None, "diagnostics": [], "coverage": {}}
    code = 0
    output_text = None
    try:
        args = parser.parse_args(argv)
        envelope["operation"] = f"compile.{args.compile_kind}" if args.operation == "compile" else args.operation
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
            from n2d_core import verify_source_guards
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
        if args.operation == "init":
            data = read_json(args.input)
            root = Path(args.root).resolve()
            config_path = Path(args.config).resolve()
            declared = (config_path.parent / data.get("root", "")).resolve()
            if root != declared:
                raise ConfigError("ROOT_MISMATCH", str(declared))
            envelope["scope"] = {"config": str(config_path)}
            envelope["result"] = initialize(config_path, data, apply=args.apply, extend=args.extend)
            envelope["input_versions"] = {"config_schema": data["schema_version"]}
            envelope["coverage"] = {"enabled_parts": len(data["parts"])}
        elif args.operation == "config":
            data, root = load_config(args.config)
            envelope["scope"] = {"project_id": data["project_id"], "part": args.part}
            envelope["result"] = {"root": str(root), "part": select_part(data, args.part)}
            envelope["input_versions"] = {"config_schema": data["schema_version"]}
            envelope["coverage"] = {"enabled_parts": len(data["parts"])}
        elif args.operation == "compile":
            source_guards = []
            from n2d_compile import compile_prompt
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
                from n2d_project import records
                from n2d_core import select_part, inside, script_path
                config_snapshot, config_root = load_config(args.config)
                production_part = select_part(config_snapshot, "production")
                state_path = inside(config_root, production_part["state_path"])
                source_guards = [
                    {"path": str(Path(args.config).resolve()),
                     "sha256": hashlib.sha256(Path(args.config).read_bytes()).hexdigest()},
                    {"path": str(state_path), "sha256": hashlib.sha256(state_path.read_bytes()).hexdigest()}
                ]
                project_data, project_root, indexed, project_diagnostics = records(args.config, args.workline, args.range)
                for row in indexed:
                    source_guards.append({
                        "path": str(inside(project_root, row["source_locator"]["path"])),
                        "sha256": row["version"]["sha256"]
                    })
                script_ref_for_guard = project_data.get("inputs", {}).get("script_ref")
                if script_ref_for_guard:
                    script_file = script_path(project_root, project_data)
                    script_digest = hashlib.sha256(script_file.read_bytes()).hexdigest()
                    source_guards.append({"path": str(script_file), "sha256": script_digest})
                if data.get("scope", {}).get("project") != project_data["project_id"] or data.get("scope", {}).get("workline") != args.workline:
                    raise ConfigError("PACKAGE_SCOPE_MISMATCH", "package scope must match --config and --workline")
                data["source_catalog"] = [{
                    "scope": row["scope"], "artifact_id": row["source_locator"]["artifact_id"],
                    "revision": row["version"]["revision"], "sha256": row["version"]["sha256"],
                    "record_id": row["id"], "access": row["access"], "payload": row["payload"]
                } for row in indexed]
                script_ref = project_data.get("inputs", {}).get("script_ref")
                if script_ref:
                    script_file = script_path(project_root, project_data)
                    script_bytes = script_file.read_bytes()
                    data["source_catalog"].append({
                        "scope": {"project": project_data["project_id"]},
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
                        "scope": {"project": project_data["project_id"]},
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
                    from n2d_project import records, reference_targets
                    from n2d_core import select_part, inside, script_path
                    snapshot, root = load_config(args.config)
                    state_path = inside(root, select_part(snapshot, "production")["state_path"])
                    protected = [Path(args.config).resolve(), state_path, script_path(root, snapshot)]
                    state = json.loads(state_path.read_text(encoding="utf-8"))
                    protected.extend(inside(root, a["path"]) for a in state.get("artifacts", []))
                    source_guards = [{"path": str(p), "sha256": hashlib.sha256(p.read_bytes()).hexdigest()}
                                     for p in protected if p.is_file()]
                    project_data, _, indexed, index_diagnostics = records(args.config, args.workline,
                                                                           args.range if args.compile_kind == "preview" else None)
                    expected_scope = {"project": project_data["project_id"], "workline": args.workline}
                    if args.compile_kind == "preview" and args.range is not None:
                        expected_scope["range"] = args.range
                    if data.get("scope") != expected_scope:
                        raise ConfigError("IMAGE_SCOPE_MISMATCH", "image scope must match project/workline/range")
                    resolved = []
                    if args.compile_kind == "preview":
                        ref = data.get("storyboard_ref")
                        if (not isinstance(ref, dict) or not isinstance(ref.get("scope"), dict)
                                or not ref.get("record_id") or not isinstance(ref["scope"].get("range"), str)):
                            raise ConfigError("INVALID_REFERENCE", "preview requires canonical storyboard_ref with explicit source range")
                        rows, error = reference_targets(ref, project_data["project_id"], indexed)
                        if error or len(rows) != 1:
                            raise ConfigError(error or "AMBIGUOUS_REFERENCE", str(ref))
                        row = rows[0]
                        if (row["kind"] != "storyboard" or row["source_locator"]["owner_phase"] != "P11"
                                or row["access"]["shared"]):
                            raise ConfigError("INVALID_STORYBOARD_SOURCE", str(ref))
                        if args.range is not None and row["scope"].get("range") not in (args.range, "all"):
                            raise ConfigError("STORYBOARD_RANGE_MISMATCH", str(ref))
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
                        rows, error = reference_targets(ref, project_data["project_id"], indexed)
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
                from n2d_video import validate_segment
                validation = validate_segment(data)
                if validation["status"] == "ERROR":
                    raise ConfigError("VIDEO_STRUCTURE_INVALID", ", ".join(d["code"] for d in validation["diagnostics"] if d["severity"] == "error"))
                if getattr(args, "config", None) or getattr(args, "workline", None):
                    if not args.config or not args.workline:
                        raise ConfigError("MISSING_FIELD", "video project resolution requires both --config and --workline")
                    from n2d_project import records
                    if not args.range or args.range == "*":
                        raise ConfigError("P12_RANGE_SCOPE_REQUIRED", "video compilation requires one explicit --range")
                    project_data, project_root, indexed, index_diagnostics = records(args.config, args.workline, args.range)
                    from n2d_core import select_part, inside, script_path
                    state_path = inside(project_root, select_part(project_data, "production")["state_path"])
                    source_guards = [
                        {"path": str(Path(args.config).resolve()),
                         "sha256": hashlib.sha256(Path(args.config).read_bytes()).hexdigest()},
                        {"path": str(state_path),
                         "sha256": hashlib.sha256(state_path.read_bytes()).hexdigest()}
                    ]
                    state_data = json.loads(state_path.read_text(encoding="utf-8"))
                    for artifact in state_data.get("artifacts", []):
                        source_locator = artifact.get("path")
                        if not isinstance(source_locator, str) or not source_locator.strip():
                            continue
                        try:
                            registered_source = inside(project_root, source_locator)
                        except ConfigError:
                            continue
                        if registered_source.is_file():
                            try:
                                source_digest = hashlib.sha256(registered_source.read_bytes()).hexdigest()
                            except OSError as exc:
                                raise ConfigError("PROJECT_SOURCE_GUARD_UNREADABLE", source_locator) from exc
                            source_guards.append({"path": str(registered_source), "sha256": source_digest})
                    script_ref_for_guard = project_data.get("inputs", {}).get("script_ref")
                    if script_ref_for_guard:
                        script_file = script_path(project_root, project_data)
                        source_guards.append({"path": str(script_file),
                                              "sha256": hashlib.sha256(script_file.read_bytes()).hexdigest()})
                    if (data.get("scope", {}).get("project") != project_data["project_id"]
                            or data.get("scope", {}).get("workline") != args.workline
                            or data.get("scope", {}).get("range") != args.range):
                        raise ConfigError("VIDEO_SCOPE_MISMATCH", "video scope must match --config, --workline and --range")
                    from n2d_video import validate_segment_sources
                    integrated = validate_segment_sources(data, indexed, index_diagnostics)
                    validation["diagnostics"].extend(integrated["diagnostics"])
                    errors = [d for d in validation["diagnostics"] if d.get("severity") == "error"]
                    warnings = [d for d in validation["diagnostics"] if d.get("severity") == "warning"]
                    validation["status"] = "ERROR" if errors else "PARTIAL" if warnings else "OK"
                    validation["cross_stage"] = {"status": integrated["status"], "coverage": integrated["coverage"]}
                    if integrated["status"] == "ERROR":
                        raise ConfigError("VIDEO_SOURCE_INVALID", ", ".join(
                            item["code"] for item in integrated["diagnostics"]
                            if item.get("severity", "error") == "error"))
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
                from n2d_audio import validate_audio, validate_audio_sources
                validation = validate_audio(data)
                if validation["status"] == "ERROR":
                    raise ConfigError("AUDIO_STRUCTURE_INVALID", ", ".join(d["code"] for d in validation["diagnostics"] if d.get("severity", "error") == "error"))
                if getattr(args, "config", None) or getattr(args, "workline", None):
                    if not args.config or not args.workline:
                        raise ConfigError("MISSING_FIELD", "audio project resolution requires both --config and --workline")
                    from n2d_project import records
                    project_data, _, indexed, index_diagnostics = records(args.config, args.workline)
                    if data.get("scope", {}).get("project") != project_data["project_id"] or data.get("scope", {}).get("workline") != args.workline:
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
                from n2d_package import apply_project_index_diagnostics, validate_package
                validation = validate_package(data)
                if validation["status"] == "ERROR":
                    raise ConfigError("PACKAGE_STRUCTURE_INVALID", ", ".join(d["code"] + "@" + d.get("location", "") for d in validation["diagnostics"] if d["severity"] == "error"))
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
                        ref_scope = ref.get("scope", {})
                        matches = [row for row in catalog
                                   if isinstance(row.get("scope"), dict)
                                   and all(row["scope"].get(key) == value for key, value in ref_scope.items())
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
                from n2d_project import reference_targets
                if not args.config or not args.workline:
                    raise ConfigError("STYLE_SOURCE_UNRESOLVED", "project config and workline required")
                ref = data["style_source_ref"]
                if not isinstance(ref, dict) or ref.get("scope") != data.get("scope") or not ref.get("record_id") or "selector" in ref:
                    raise ConfigError("INVALID_STYLE_SOURCE", "canonical same-workline record required")
                rows, error = reference_targets(ref, project_data["project_id"], indexed)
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
                from n2d_package import compile_package
                result = compile_package(data)
                result["diagnostics"] = validation["diagnostics"]
                result["coverage"] = validation["coverage"]
            else:
                result = compile_prompt(args.compile_kind, data, resolved_records=resolved_image_records)
            if style_source is not None:
                result["style_inheritance_status"] = "RECORD_MATCHED"
                result["style_source"] = style_source
            envelope["result"] = result
            envelope["diagnostics"] = validation["diagnostics"]
            for item in result.get("node_diagnostics", []):
                if item not in envelope["diagnostics"]:
                    envelope["diagnostics"].append(item)
            if result.get("node_diagnostics") and validation["status"] == "OK":
                validation["status"] = "PARTIAL"
            if validation["status"] == "PARTIAL":
                envelope["status"], code = "PARTIAL", 2
            envelope["scope"] = data.get("scope", {})
            envelope["input_versions"] = {"declared": data.get("source_versions", {}),
                                          "resolved": data.get("resolved_source_versions", [])}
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
            from n2d_video import validate_video
            data = load_input(args.input)
            result = validate_video(data)
            if args.config or args.workline:
                if not args.config or not args.workline:
                    raise ConfigError("MISSING_FIELD", "cross-stage video-check requires both --config and --workline")
                from n2d_project import records
                from n2d_video import validate_segment_sources
                if not args.range or args.range == "*":
                    raise ConfigError("P12_RANGE_SCOPE_REQUIRED", "video-check requires one explicit --range")
                if data.get("scope", {}).get("range") != args.range:
                    raise ConfigError("VIDEO_SCOPE_MISMATCH", "video scope must match --range")
                _, _, project_records, project_diagnostics = records(args.config, args.workline, args.range)
                integrated = validate_segment_sources(data, project_records, project_diagnostics)
                for item in integrated["diagnostics"]:
                    if item not in result["diagnostics"]:
                        result["diagnostics"].append(item)
                errors = [item for item in result["diagnostics"] if item.get("severity") == "error"]
                warnings = [item for item in result["diagnostics"] if item.get("severity") == "warning"]
                result["status"] = "ERROR" if errors else "PARTIAL" if warnings else "OK"
                result["cross_stage"] = {"status": integrated["status"], "coverage": integrated["coverage"]}
            envelope["result"] = result.get("result", {})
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
            from n2d_project import query, context, affected
            if args.action == "query":
                if not args.kind:
                    raise ConfigError("MISSING_FIELD", "kind")
                result = query(args.config, args.workline, args.kind, args.id, args.at, args.range)
            elif args.action == "context":
                result = context(args.config, args.workline, args.range)
            else:
                if not args.input:
                    raise ConfigError("MISSING_FIELD", "input")
                change = load_input(args.input)
                if "scope" in change:
                    data, _ = load_config(args.config)
                    scope = change["scope"]
                    if not isinstance(scope, dict) or scope.get("project") != data["project_id"]:
                        raise ConfigError("REFERENCE_SCOPE_MISMATCH", str(scope))
                result = affected(args.config, args.workline, change["artifact_id"],
                                  change["revision"], change["sha256"], change.get("record_id"),
                                  change.get("scope", {}).get("workline"), change.get("package"), change.get("selector"),
                                  args.range)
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
        elif args.operation == "workflow":
            from n2d_workflow import (workflow_status, set_task_status, suspend_task,
                                      resume_task, submit_phase, confirm_phase, register_artifact)
            if args.action == "status":
                result = workflow_status(args.config)
            elif args.action == "task-set":
                result = set_task_status(args.config, args.task, args.status, args.note, args.workline, args.range)
            elif args.action == "suspend":
                recovery_context = None
                if args.recovery_context:
                    try:
                        recovery_context = json.loads(args.recovery_context)
                    except ValueError as exc:
                        raise ConfigError("INVALID_RECOVERY_CONTEXT", str(exc)) from exc
                result = suspend_task(args.config, args.task, args.by_task, args.reason,
                                      args.resume_condition, args.resume_locator,
                                      args.workline, args.range, recovery_context)
            elif args.action == "resume":
                result = resume_task(args.config, args.task, args.condition_met, args.note, args.workline, args.range)
            elif args.action == "phase-submit":
                result = submit_phase(args.config, args.phase, args.report_path, args.artifact_ref,
                                      args.workline, args.range)
            elif args.action == "phase-confirm":
                result = confirm_phase(args.config, args.phase, args.decision, args.note,
                                       args.workline, args.range)
            else:
                result = register_artifact(args.config, args.artifact_id, args.owner_phase,
                                           args.path, args.revision, args.kind, args.workline,
                                           args.shared_with, args.owner_task, args.range,
                                           args.shared_with_range)
            envelope["result"] = result
            envelope["scope"] = {"config": str(Path(args.config).resolve()), "action": args.action}
            envelope["coverage"] = {"workflow_state": 1}
        elif args.operation == "storyboard":
            from n2d_storyboard import validate, apply_events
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
            from n2d_validation import validate_configured
            envelope["result"] = validate_configured(args.config, args.part, args.phase, args.workline)
            data, root = load_config(args.config)
            envelope["scope"] = {"project_id": data["project_id"], "part": args.part,
                                 "phase": args.phase, "workline": args.workline}
            envelope["input_versions"] = {"config_schema": data["schema_version"]}
            if args.part == "production":
                envelope["input_versions"]["script_revision"] = data["inputs"]["script_ref"]["revision"]
            checks = envelope["result"]["checks"]
            envelope["coverage"] = {"checks": len(checks), **{
                status.lower(): sum(item["status"] == status for item in checks)
                for status in ("PASS", "FAIL", "UNVERIFIED", "NOT_APPLICABLE")}}
            statuses = {item["status"] for item in checks}
            if "FAIL" in statuses:
                envelope["status"], code = "ERROR", 1
            elif "UNVERIFIED" in statuses:
                envelope["status"], code = "PARTIAL", 2
        elif args.operation == "template":
            from n2d_templates import compile_template
            result = compile_template(args.id, read_json(args.input) if args.input else None)
            envelope["result"] = result
            envelope["scope"] = {"template": args.id, "stage": "text"}
            envelope["input_versions"] = {"template_sha256": result["sha256"]}
            envelope["coverage"] = {"slots": len(result["slots"])}
        elif args.operation == "prompt-check":
            from n2d_validation import check_prompt_references
            record = read_json(args.input)
            checks = check_prompt_references(record["prompt"], record["references"])
            envelope["scope"] = {"stage": "text"}
            envelope["result"] = {"checks": checks, "media_readiness": "NOT_APPLICABLE"}
            envelope["coverage"] = {"checks": len(checks)}
            if any(c["status"] == "FAIL" for c in checks):
                envelope["status"], code = "ERROR", 1
        elif args.operation == "style":
            import importlib.util
            path = Path(__file__).resolve().parents[1] / ".agents/skills/visual-asset-prompt-design/scripts/style_library.py"
            spec = importlib.util.spec_from_file_location("n2d_style_library", path)
            module = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(module)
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
            if result.get("decision_required"):
                envelope["status"], code = "NEEDS_DECISION", 2
                envelope["diagnostics"].append({"code": result.get("reason") or (result["decision_required"] if isinstance(result["decision_required"], str) else "STYLE_SELECTION_REQUIRED")})
            elif not cards:
                envelope["status"], code = "PARTIAL", 2
                envelope["diagnostics"].append({"code": "NO_MATCH"})
        elif args.operation == "task":
            envelope["result"] = task(args.id, context=read_json(args.context) if args.context else {})
            result = envelope["result"]
            envelope["scope"] = {"task": args.id, "phase": result["phase"]}
            envelope["input_versions"] = {"task": result["definition_version"],
                "resources": {r["id"]: r.get("version") for r in result["resources"]}}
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
        envelope["diagnostics"].append({"code": diagnostic, "message": str(exc)})
        code = 2 if diagnostic == "NEEDS_DECISION" else 1
    print(output_text if output_text is not None else json.dumps(envelope, ensure_ascii=False))
    return code


if __name__ == "__main__":
    raise SystemExit(main())
