"""Shared explicit configuration and safe path resolution."""
import json
from pathlib import Path

PARTS = {"screenplay": "P1", "production": "P10"}


class ConfigError(ValueError):
    def __init__(self, code, message):
        super().__init__(message)
        self.code = code


def read_json(path):
    try:
        data = json.loads(Path(path).read_text(encoding="utf-8"))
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
    if data.get("schema_version") != 1:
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
    if not isinstance(ref, dict) or not ref.get("revision"):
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
