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
