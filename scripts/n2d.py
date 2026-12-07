"""Unified N2D entry point. No automatic workflow advancement."""
import argparse
import json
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
    project.add_argument("--kind")
    project.add_argument("--id")
    project.add_argument("--at")
    project.add_argument("--input")
    storyboard = sub.add_parser("storyboard")
    storyboard.add_argument("action", choices=["validate", "apply-events"])
    storyboard.add_argument("--input", required=True)
    video = sub.add_parser("video")
    video.add_argument("action", choices=["validate"])
    video.add_argument("--input", required=True)
    compile_cmd = sub.add_parser("compile")
    compile_cmd.add_argument("kind", choices=["video"])
    compile_cmd.add_argument("--input", required=True)
    compile_cmd.add_argument("--output")
    compile_cmd.add_argument("--format", choices=["json", "text"], default="json")
    legacy = sub.add_parser("legacy")
    legacy.add_argument("--project", required=True)
    legacy.add_argument("--part", choices=["screenplay", "production"], required=True)
    legacy.add_argument("--manifest", default="00-project/project-manifest.json")
    legacy.add_argument("--workline")
    legacy.add_argument("--ownership")
    check = sub.add_parser("check")
    check.add_argument("--config", required=True)
    check.add_argument("--part", choices=["screenplay", "production"], required=True)
    check.add_argument("--phase", required=True)
    check.add_argument("--workline")
    envelope = {"schema_version": 1, "operation": None,
                "scope": {}, "input_versions": {}, "status": "OK",
                "result": None, "diagnostics": [], "coverage": {}}
    code = 0
    output_format = "json"
    try:
        args = parser.parse_args(argv)
        output_format = getattr(args, "format", "json")
        envelope["operation"] = args.operation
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
        elif args.operation == "project":
            from n2d_project import query, context, affected
            if args.action == "query":
                result = query(args.config, args.workline, args.kind, args.id, args.at)
            elif args.action == "context":
                result = context(args.config, args.workline)
            else:
                change = read_json(args.input)
                if "scope" in change:
                    data, _ = load_config(args.config)
                    scope = change["scope"]
                    if not isinstance(scope, dict) or scope.get("project") != data["project_id"]:
                        raise ConfigError("REFERENCE_SCOPE_MISMATCH", str(scope))
                result = affected(args.config, args.workline, change["artifact_id"],
                                  change["revision"], change["sha256"], change.get("record_id"),
                                  change.get("scope", {}).get("workline"))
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
        elif args.operation == "video":
            from n2d_video import validate
            data = read_json(args.input)
            result = validate(data)
            envelope["result"] = result
            envelope["scope"] = data.get("scope", {})
            envelope["input_versions"] = data.get("input_versions", {})
            envelope["coverage"] = result["coverage"]
            envelope["diagnostics"] = result["diagnostics"] + result.get("warnings", [])
            if result["status"] == "ERROR":
                envelope["status"], code = "ERROR", 1
            elif result["status"] == "PARTIAL":
                envelope["status"], code = "PARTIAL", 2
        elif args.operation == "compile":
            from n2d_video import compile_prompts, validate, write_text_atomic
            data = read_json(args.input)
            validation = validate(data)
            prompts = compile_prompts(data)
            envelope["result"] = {"segments": prompts, "validation": validation}
            envelope["scope"] = data.get("scope", {})
            envelope["input_versions"] = data.get("input_versions", {})
            envelope["coverage"] = {"segments": len(prompts)}
            if validation["status"] == "PARTIAL":
                envelope["status"], code = "PARTIAL", 2
                envelope["diagnostics"] = validation.get("warnings", [])
            if args.output:
                output = Path(args.output).resolve()
                source = Path(args.input).resolve()
                if output == source:
                    raise ConfigError("OUTPUT_OVERWRITES_INPUT", str(output))
                envelope["result"]["output_path"] = write_text_atomic(
                    output, "\\n\\n".join(item["prompt"] for item in prompts) + "\\n")
        elif args.operation == "legacy":
            from n2d_validation import legacy_view, scoped_artifacts, dependency_checks
            envelope["result"] = legacy_view(args.project, args.part, args.manifest)
            envelope["coverage"] = envelope["result"]["coverage"]
            envelope["scope"] = {"project_id": envelope["result"]["project_id"], "part": args.part,
                                 "workline": args.workline}
            envelope["input_versions"] = {"artifacts": {a["artifact_id"]: a.get("version")
                for a in envelope["result"]["artifacts"]}}
            if args.workline:
                records = envelope["result"]["artifacts"] + envelope["result"]["shared_or_other_artifacts"]
                ownership = read_json(args.ownership) if args.ownership else {}
                envelope["result"]["workline_view"] = scoped_artifacts(records, args.workline, ownership)
                envelope["result"]["dependency_checks"] = dependency_checks(records, args.workline, ownership)
            envelope["status"] = "PARTIAL"
            envelope["diagnostics"].append({"code": "WORKLINE_OWNERSHIP_UNRESOLVED",
                                             "message": "Phase view is not a workline assignment"})
            code = 2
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
    if envelope["operation"] == "compile" and output_format == "text" and envelope["status"] in ("OK", "PARTIAL"):
        print("\\n\\n".join(item["prompt"] for item in envelope["result"]["segments"]))
    else:
        print(json.dumps(envelope, ensure_ascii=False))
    return code


if __name__ == "__main__":
    raise SystemExit(main())
