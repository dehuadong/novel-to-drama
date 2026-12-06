"""Unified N2D entry point. No automatic workflow advancement."""
import argparse
import json
from pathlib import Path
from n2d_core import ConfigError, initialize, load_config, read_json, select_part
from n2d_resources import resource, task


def main(argv=None):
    parser = argparse.ArgumentParser()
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
    args = parser.parse_args(argv)
    envelope = {"schema_version": 1, "operation": args.operation,
                "scope": {}, "input_versions": {}, "status": "OK",
                "result": None, "diagnostics": [], "coverage": {}}
    code = 0
    try:
        if args.operation == "init":
            data = read_json(args.input)
            root = Path(args.root).resolve()
            config_path = Path(args.config).resolve()
            declared = (config_path.parent / data.get("root", "")).resolve()
            if root != declared:
                raise ConfigError("ROOT_MISMATCH", str(declared))
            envelope["scope"] = {"config": str(config_path)}
            envelope["result"] = initialize(config_path, data, apply=args.apply, extend=args.extend)
        elif args.operation == "config":
            data, root = load_config(args.config)
            envelope["scope"] = {"project_id": data["project_id"], "part": args.part}
            envelope["result"] = {"root": str(root), "part": select_part(data, args.part)}
        elif args.operation == "legacy":
            from n2d_validation import legacy_view, scoped_artifacts, dependency_checks
            envelope["result"] = legacy_view(args.project, args.part, args.manifest)
            envelope["coverage"] = envelope["result"]["coverage"]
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
            statuses = {item["status"] for item in envelope["result"]["checks"]}
            if "FAIL" in statuses:
                envelope["status"], code = "ERROR", 1
            elif "UNVERIFIED" in statuses:
                envelope["status"], code = "PARTIAL", 2
        elif args.operation == "task":
            envelope["result"] = task(args.id, context=read_json(args.context) if args.context else {})
        else:
            envelope["result"] = resource(args.id)
    except (ConfigError, OSError, ValueError, KeyError, TypeError) as exc:
        diagnostic = getattr(exc, "code", "EXECUTION_ERROR")
        envelope["status"] = "NEEDS_DECISION" if diagnostic == "NEEDS_DECISION" else "ERROR"
        envelope["diagnostics"].append({"code": diagnostic, "message": str(exc)})
        code = 2
    print(json.dumps(envelope, ensure_ascii=False))
    return code


if __name__ == "__main__":
    raise SystemExit(main())
