"""Shared explicit configuration and safe path resolution."""
import hashlib
import json
from pathlib import Path

PARTS = {"screenplay": "P1", "production": "P10"}


class ConfigError(ValueError):
    def __init__(self, code, message):
        super().__init__(message)
        self.code = code


def _strict_object(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ConfigError("DUPLICATE_JSON_KEY", key)
        result[key] = value
    return result


def _reject_constant(value):
    raise ConfigError("INVALID_JSON_CONSTANT", value)


def read_json(path):
    try:
        data = json.loads(Path(path).read_text(encoding="utf-8"),
                          object_pairs_hook=_strict_object, parse_constant=_reject_constant)
    except ConfigError:
        raise
    except (OSError, ValueError) as exc:
        raise ConfigError("INVALID_JSON", str(exc)) from exc
    if not isinstance(data, dict):
        raise ConfigError("INVALID_JSON", "Expected a JSON object")
    return data


def inside(root, value):
    """Resolve a project-owned path, rejecting traversal and symlink escapes."""
    root = Path(root).resolve()
    if not isinstance(value, str) or not value.strip():
        raise ConfigError("INVALID_PATH", "Expected a nonempty path")
    path = (root / value).resolve()
    if not path.is_relative_to(root) or path == root:
        raise ConfigError("PATH_ESCAPE", str(path))
    return path


def load_config(path):
    path = Path(path).resolve()
    data = read_json(path)
    return validate_config(path, data)


def validate_config(path, data):
    if isinstance(data.get("schema_version"), bool) or data.get("schema_version") != 1:
        raise ConfigError("SCHEMA_VERSION", "Expected schema_version 1")
    for key in ("project_id", "title", "root"):
        if not isinstance(data.get(key), str) or not data[key].strip():
            raise ConfigError("MISSING_FIELD", key)
    root = (Path(path).parent / data["root"]).resolve()
    parts = data.get("parts")
    if not isinstance(parts, dict) or not parts or set(parts) - PARTS.keys():
        raise ConfigError("INVALID_PARTS", "Select screenplay and/or production")
    if not isinstance(data.get("inputs"), dict):
        raise ConfigError("MISSING_FIELD", "inputs")
    states = set()
    for name, part in parts.items():
        if not isinstance(part, dict):
            raise ConfigError("INVALID_PART", name)
        state = inside(root, part.get("state_path"))
        if state in states or state == Path(path).resolve():
            raise ConfigError("PATH_COLLISION", str(state))
        states.add(state)
        outputs = part.get("output_paths", {})
        if not isinstance(outputs, dict):
            raise ConfigError("INVALID_OUTPUTS", name)
        for value in outputs.values():
            inside(root, value)
    return data, root


def select_part(data, part):
    if part not in data["parts"]:
        raise ConfigError("PART_NOT_ENABLED", str(part))
    return data["parts"][part]


def script_path(root, data):
    """External scripts require explicit read-only authorization."""
    ref = data["inputs"].get("script_ref")
    if (not isinstance(ref, dict) or not isinstance(ref.get("revision"), str)
            or not ref["revision"].strip()):
        raise ConfigError("SCRIPT_REQUIRED", "script_ref.path and revision required")
    value = ref.get("path")
    if not isinstance(value, str) or not value.strip():
        raise ConfigError("SCRIPT_REQUIRED", "script_ref.path required")
    path = (Path(root) / value).resolve()
    if not path.is_relative_to(Path(root).resolve()) and ref.get("external_read_only") is not True:
        raise ConfigError("EXTERNAL_INPUT_NOT_AUTHORIZED", str(path))
    if not path.is_file():
        raise ConfigError("SCRIPT_NOT_FOUND", str(path))
    return path


def read_script(root, data):
    """Read the selected UTF-8 script and identify its current content, without writing it."""
    path = script_path(root, data)
    try:
        raw = path.read_bytes()
        content = raw.decode("utf-8")
    except (OSError, UnicodeError) as exc:
        raise ConfigError("SCRIPT_UNREADABLE", str(path)) from exc
    if not content.strip():
        raise ConfigError("SCRIPT_EMPTY", str(path))
    return {"path": str(path), "revision": data["inputs"]["script_ref"]["revision"],
            "sha256": hashlib.sha256(raw).hexdigest(), "content": content}


def initialize(config_path, data, *, apply=False, extend=False):
    """Serialize cooperating writers; leave interrupted locks for explicit inspection."""
    import os
    config_path = Path(config_path).resolve()
    if not apply:
        return _initialize(config_path, data, apply=False, extend=extend)
    import hashlib
    # Use the same lock location even if the configuration parent is created later.
    # A stable system temporary directory avoids moving the lock during initialization.
    import tempfile
    digest = hashlib.sha256(os.fsencode(config_path)).hexdigest()
    lock = Path(tempfile.gettempdir()) / ("n2d-init-" + digest + ".lock")
    try:
        stream = lock.open("x", encoding="utf-8")
    except FileExistsError as exc:
        raise ConfigError("INITIALIZATION_LOCKED", str(lock)) from exc
    try:
        with stream:
            stream.write(json.dumps({"pid": os.getpid(), "config": str(config_path)}))
            stream.flush()
            os.fsync(stream.fileno())
        return _initialize(config_path, data, apply=True, extend=extend)
    finally:
        lock.unlink(missing_ok=True)


def _initialize(config_path, data, *, apply=False, extend=False):
    """Plan or create selected states; existing configuration changes only on extension."""
    import os
    import tempfile
    config_path = Path(config_path).resolve()
    data, root = validate_config(config_path, data)
    old = None
    if config_path.exists():
        if not extend:
            raise ConfigError("CONFIG_EXISTS", str(config_path))
        old, old_root = load_config(config_path)
        if old_root != root or any(old[k] != data[k] for k in ("project_id", "title", "schema_version")):
            raise ConfigError("IDENTITY_CHANGED", str(config_path))
        if any(data["parts"].get(k) != v for k, v in old["parts"].items()):
            raise ConfigError("EXISTING_PART_CHANGED", str(config_path))
        if any(data["inputs"].get(k) != v for k, v in old["inputs"].items()):
            raise ConfigError("EXISTING_INPUT_CHANGED", str(config_path))
        for name, part in old["parts"].items():
            state = read_json(inside(root, part["state_path"]))
            if state.get("project_id") != old["project_id"] or state.get("part") != name:
                raise ConfigError("STATE_SCOPE_MISMATCH", name)
    elif extend:
        raise ConfigError("CONFIG_NOT_FOUND", str(config_path))
    added = set(data["parts"]) - set(old["parts"] if old else {})
    if not added:
        raise ConfigError("NO_NEW_PART", str(config_path))
    script = Path(read_script(root, data)["path"]) if "production" in data["parts"] else None
    writes = {}
    for name in sorted(added):
        target = inside(root, data["parts"][name]["state_path"])
        writes[target] = {"schema_version": 1, "project_id": data["project_id"],
                          "part": name, "current_phase": PARTS[name],
                          "status": "pending", "artifacts": [], "open_questions": []}
    targets = set(writes) | {config_path}
    for target in targets:
        if target == script or any(other != target and other.is_relative_to(target) for other in targets):
            raise ConfigError("PATH_COLLISION", str(target))
        if target != config_path or old is None:
            if target.exists():
                raise ConfigError("TARGET_EXISTS", str(target))
        for parent in target.parents:
            if parent.exists() and not parent.is_dir():
                raise ConfigError("INVALID_PARENT", str(parent))
    result = {"config": str(config_path), "root": str(root), "added_parts": sorted(added),
              "state_paths": [str(p) for p in writes], "applied": False}
    if not apply:
        return result
    created, directories = [], []
    temporary = None

    def mkdir(path):
        if not path.exists():
            mkdir(path.parent)
            path.mkdir()
            directories.append(path)

    def create(path, value):
        mkdir(path.parent)
        with path.open("x", encoding="utf-8") as stream:
            created.append(path)
            json.dump(value, stream, ensure_ascii=False, indent=2)
            stream.write("\n")

    try:
        for target, value in writes.items():
            create(target, value)
        if old is None:
            create(config_path, data)
        else:
            with tempfile.NamedTemporaryFile(mode="w", encoding="utf-8", dir=config_path.parent,
                                             delete=False) as stream:
                temporary = Path(stream.name)
                json.dump(data, stream, ensure_ascii=False, indent=2)
                stream.write("\n")
            if read_json(config_path) != old:
                raise ConfigError("CONFIG_CHANGED", str(config_path))
            os.replace(temporary, config_path)
            temporary = None
    except BaseException:
        if temporary is not None:
            temporary.unlink(missing_ok=True)
        for target in reversed(created):
            target.unlink(missing_ok=True)
        for directory in reversed(directories):
            try:
                directory.rmdir()
            except OSError:
                pass
        raise
    result["applied"] = True
    return result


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
