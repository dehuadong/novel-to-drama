"""Independent production project initialization and state operations."""
import argparse
import hashlib
import json
import os
import re
from pathlib import Path
import tempfile
from contextlib import contextmanager


class Error(ValueError):
    def __init__(self, code, detail):
        super().__init__(detail)
        self.code = code


def read(path):
    def unique(items):
        result = {}
        for key, value in items:
            if key in result:
                raise Error("DUPLICATE_JSON_KEY", key)
            result[key] = value
        return result
    def invalid(value):
        raise Error("INVALID_JSON_CONSTANT", value)
    return json.loads(Path(path).read_text(encoding="utf-8"),
                      object_pairs_hook=unique, parse_constant=invalid)


def validate(value, schema, path="$"):
    """Validate the keywords used by the production schemas."""
    if "anyOf" in schema:
        for option in schema["anyOf"]:
            try:
                validate(value, option, path)
            except Error:
                continue
            break
        else:
            raise Error("SCHEMA_INVALID", path)
    typ = schema.get("type")
    types = {"object": dict, "array": list, "string": str, "boolean": bool}
    if typ and not isinstance(value, types[typ]):
        raise Error("SCHEMA_INVALID", path)
    if "const" in schema and (type(value) is not type(schema["const"]) or value != schema["const"]):
        raise Error("SCHEMA_INVALID", path)
    if "enum" in schema and value not in schema["enum"]:
        raise Error("SCHEMA_INVALID", path)
    if isinstance(value, dict):
        props = schema.get("properties", {})
        if set(schema.get("required", [])) - value.keys():
            raise Error("SCHEMA_INVALID", path)
        for key, val in value.items():
            sub = props.get(key, schema.get("additionalProperties", True))
            if sub is False:
                raise Error("SCHEMA_INVALID", path + "." + key)
            if isinstance(sub, dict):
                validate(val, sub, path + "." + key)
    elif isinstance(value, list):
        if len(value) < schema.get("minItems", 0):
            raise Error("SCHEMA_INVALID", path)
        if schema.get("uniqueItems") and len({json.dumps(x, sort_keys=True) for x in value}) != len(value):
            raise Error("SCHEMA_INVALID", path)
        for item in value:
            validate(item, schema.get("items", {}), path + "[]")
    elif isinstance(value, str):
        if len(value) < schema.get("minLength", 0):
            raise Error("SCHEMA_INVALID", path)
        if "pattern" in schema and not re.search(schema["pattern"], value):
            raise Error("SCHEMA_INVALID", path)


def schema(value, kind):
    validate(value, read(Path(__file__).resolve().parent.parent / "references" /
                         ("production-" + kind + ".schema.json")))


def inside(root, value):
    root = Path(root).resolve()
    if not isinstance(value, str) or not value.strip():
        raise Error("INVALID_PATH", "Expected a nonempty path")
    target = (root / value).resolve()
    if not target.is_relative_to(root) or target == root:
        raise Error("PATH_ESCAPE", str(target))
    return target


def config(path, data):
    path = Path(path).absolute()
    schema(data, "project")
    root = (path.parent / data["production_root"]).resolve()
    if path != root / "production-project.json" or path.is_symlink():
        raise Error("CONFIG_LOCATION", str(path))
    state = inside(root, data["state_file"])
    if state != root / "production-state.json" or state == path:
        raise Error("STATE_LOCATION", str(state))
    for value in data["output_paths"].values():
        target = inside(root, value)
        if target in (state, path) or target.is_relative_to(state) or target.is_relative_to(path):
            raise Error("PATH_COLLISION", str(target))
    ref = data["script_input"]
    src = (root / ref["path"]).resolve()
    if not src.is_relative_to(root) and ref.get("external_read_only") is not True:
        raise Error("EXTERNAL_INPUT_NOT_AUTHORIZED", str(src))
    if src in (path, state) or not src.is_file():
        raise Error("INPUT_INVALID", str(src))
    raw = src.read_bytes()
    if not raw.decode("utf-8").strip():
        raise Error("SCRIPT_EMPTY", str(src))
    if ref.get("sha256") and hashlib.sha256(raw).hexdigest() != ref["sha256"].lower():
        raise Error("SCRIPT_CHANGED", str(src))
    if any(inside(root, value) == src for value in data["output_paths"].values()):
        raise Error("PATH_COLLISION", str(src))
    return root, state


@contextmanager
def lock(path):
    digest = hashlib.sha256(os.fsencode(path.resolve())).hexdigest()
    file = Path(tempfile.gettempdir()) / ("storyboard-director-" + digest + ".lock")
    try:
        stream = file.open("x")
    except FileExistsError as exc:
        raise Error("LOCKED", str(file)) from exc
    try:
        with stream:
            stream.write(str(os.getpid()))
        yield
    finally:
        file.unlink()


def atomic(path, data, *, replace=False):
    temp = None
    try:
        with tempfile.NamedTemporaryFile(mode="w", encoding="utf-8", dir=path.parent, delete=False) as f:
            temp = Path(f.name)
            json.dump(data, f, ensure_ascii=False, indent=2)
            f.write("\n")
            f.flush()
            os.fsync(f.fileno())
        if replace:
            os.replace(temp, path)
        else:
            os.link(temp, path)
    finally:
        if temp is not None:
            temp.unlink(missing_ok=True)


def initialize(path, data, apply=False):
    path = Path(path).absolute()
    root, state = config(path, data)
    initial = {"schema_version": 1, "production_project_id": data["production_project_id"],
               "script_input": {"path": data["script_input"]["path"],
                                "revision": data["script_input"]["revision"],
                                "read_only": True},
               "phases": [{"phase": phase, "lifecycle": "pending", "review_status": "not_started"}
                          for phase in data["scope"]["enabled_phases"]]}
    initial.update(range=data["script_input"]["scope"],
                   current_phase=min(data["scope"]["enabled_phases"], key=lambda p: int(p[1:])),
                   status="pending", artifacts=[], open_questions=[])
    if data["scope"].get("workline"):
        initial["workline"] = data["scope"]["workline"]
    source = (root / data["script_input"]["path"]).resolve()
    initial["script_input"]["sha256"] = hashlib.sha256(source.read_bytes()).hexdigest()
    schema(initial, "state")
    def plan():
        for target in (path, state):
            if target.exists() or target.is_symlink():
                raise Error("TARGET_EXISTS", str(target))
        for parent in (root, *root.parents):
            if parent.exists() and not parent.is_dir():
                raise Error("INVALID_PARENT", str(parent))
        return {"config": str(path), "state": str(state), "configuration": data,
                "initial_state": initial, "applied": False}
    if not apply:
        return plan()
    with lock(path):
        result = plan()
        directories = []
        current = root
        while not current.exists():
            directories.append(current)
            current = current.parent
        created = []
        try:
            for directory in reversed(directories):
                directory.mkdir()
            atomic(state, initial)
            created.append(state)
            atomic(path, data)
            created.append(path)
        except BaseException:
            for target in reversed(created):
                target.unlink(missing_ok=True)
            for directory in directories:
                if directory.exists():
                    try:
                        directory.rmdir()
                    except OSError:
                        pass
            raise
        result["applied"] = True
        return result


def checked_state(data, state, root=None):
    schema(state, "state")
    if state["production_project_id"] != data["production_project_id"]:
        raise Error("STATE_SCOPE_MISMATCH", "project")
    if any(state["script_input"][key] != data["script_input"][key] for key in ("path", "revision")):
        raise Error("STATE_SCOPE_MISMATCH", "script")
    phases = [item["phase"] for item in state["phases"]]
    if sorted(phases) != sorted(data["scope"]["enabled_phases"]):
        raise Error("STATE_SCOPE_MISMATCH", "phases")
    if state["current_phase"] not in phases:
        raise Error("STATE_SCOPE_MISMATCH", "current_phase")
    if state.get("current_task") and not state["current_task"].startswith("N2D-" + state["current_phase"] + "-"):
        raise Error("STATE_SCOPE_MISMATCH", "current_task")
    if state["range"] != data["script_input"]["scope"]:
        raise Error("STATE_SCOPE_MISMATCH", "range")
    if data["scope"].get("workline") and state.get("workline") != data["scope"]["workline"]:
        raise Error("STATE_SCOPE_MISMATCH", "workline")
    if root is not None:
        protected = {root / "production-project.json", root / "production-state.json",
                     (root / data["script_input"]["path"]).resolve()}
        for artifact in state["artifacts"]:
            target = inside(root, artifact["path"])
            if target in protected:
                raise Error("PATH_COLLISION", str(target))
    return state


# B-only helpers consumed by production query and compiler modules.
ConfigError = Error


def read_json(path):
    try:
        data = read(path)
    except Error:
        raise
    except (OSError, ValueError) as exc:
        raise Error("INVALID_JSON", str(exc)) from exc
    if not isinstance(data, dict):
        raise Error("INVALID_JSON", "Expected a JSON object")
    return data


def load_config(path):
    data = read_json(path)
    root, _ = config(path, data)
    return data, root


def script_path(root, data):
    ref = data.get("script_input", {})
    if any(not isinstance(ref.get(k), str) or not ref[k].strip() for k in ("path", "revision")):
        raise Error("SCRIPT_REQUIRED", "path and revision")
    root = Path(root).resolve()
    path = (root / ref["path"]).resolve()
    if not path.is_relative_to(root) and ref.get("external_read_only") is not True:
        raise Error("EXTERNAL_INPUT_NOT_AUTHORIZED", str(path))
    if not path.is_file():
        raise Error("SCRIPT_NOT_FOUND", str(path))
    return path


def read_script(root, data):
    path = script_path(root, data)
    try:
        raw = path.read_bytes()
        content = raw.decode("utf-8")
    except (OSError, UnicodeError) as exc:
        raise Error("SCRIPT_UNREADABLE", str(path)) from exc
    if not content.strip():
        raise Error("SCRIPT_EMPTY", str(path))
    return {"path": str(path), "revision": data["script_input"]["revision"],
            "sha256": hashlib.sha256(raw).hexdigest(), "content": content}


def verify_source_guards(source_guards):
    """Fail closed when any indexed project source changes during compilation."""
    for guard in source_guards or []:
        path = Path(guard["path"])
        try:
            digest = hashlib.sha256(path.read_bytes()).hexdigest()
        except OSError as exc:
            raise ConfigError("PROJECT_SOURCE_CHANGED_DURING_COMPILE", str(path)) from exc
        if digest != guard["sha256"]:
            raise ConfigError("PROJECT_SOURCE_CHANGED_DURING_COMPILE", str(path))


class JsonParser(argparse.ArgumentParser):
    def error(self, message):
        raise Error("INVALID_ARGUMENTS", message)


def main(argv=None):
    parser = JsonParser()
    sub = parser.add_subparsers(dest="operation", required=True)
    for name in ("init", "config", "state", "update-state", "recover"):
        cmd = sub.add_parser(name)
        cmd.add_argument("--config", required=True)
        if name in ("init", "update-state"):
            cmd.add_argument("--input", required=True)
            cmd.add_argument("--apply", action="store_true")
    resource_command = sub.add_parser("resource")
    resource_command.add_argument("id")
    task_command = sub.add_parser("task")
    task_command.add_argument("id")
    task_command.add_argument("--context")
    try:
        args = parser.parse_args(argv)
        if args.operation in ("resource", "task"):
            from production_resources import resource, task
            result = resource(args.id) if args.operation == "resource" else task(
                args.id, context=read(args.context) if args.context else None)
            print(json.dumps({"status": "OK", "result": result}, ensure_ascii=False))
            return 0
        path = Path(args.config).absolute()
        if args.operation == "init":
            result = initialize(path, read(args.input), args.apply)
        else:
            data = read(path)
            root, state_path = config(path, data)
            if args.operation == "config":
                result = data
            elif args.operation == "update-state":
                with lock(path):
                    old = checked_state(data, read(state_path), root)
                    new = checked_state(data, read(args.input), root)
                    # Accepted findings must not be silently reset.
                    accepted = {x["phase"]: x for x in old["phases"] if x["lifecycle"] == "accepted"}
                    if any(accepted.get(x["phase"], x) != x for x in new["phases"]):
                        raise Error("ACCEPTED_STATE_CHANGED", "explicit review required")
                    if args.apply:
                        atomic(state_path, new, replace=True)
                    result = {"state": new, "applied": args.apply}
            else:
                state = checked_state(data, read(state_path), root)
                result = state if args.operation == "state" else {"configuration": data, "state": state}
        print(json.dumps({"status": "OK", "result": result}, ensure_ascii=False))
        return 0
    except (Error, OSError, ValueError) as exc:
        print(json.dumps({"status": "ERROR", "code": getattr(exc, "code", "INVALID_INPUT"),
                          "message": str(exc)}, ensure_ascii=False))
        return 1


if __name__ == "__main__":
    import sys
    sys.modules["production_state"] = sys.modules[__name__]
    raise SystemExit(main())
