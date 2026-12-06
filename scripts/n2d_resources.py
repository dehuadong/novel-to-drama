"""Resolve registered resources without guessing paths or anchors."""
import re
from pathlib import Path
from n2d_core import ConfigError, inside, read_json

ROOT = Path(__file__).resolve().parents[1]
REGISTRY = ".agents/skills/ancient-text-to-drama/references"


def index(root, filename, key):
    data = read_json(inside(root, REGISTRY + "/" + filename))
    if data.get("schema_version") != 1 or not isinstance(data.get(key), list):
        raise ConfigError("INVALID_REGISTRY", filename)
    result = {}
    for item in data[key]:
        if not isinstance(item, dict) or not isinstance(item.get("id"), str):
            raise ConfigError("INVALID_ENTRY", filename)
        if item["id"] in result:
            raise ConfigError("DUPLICATE_ID", item["id"])
        result[item["id"]] = item
    return result


def extract(text, anchor):
    lines = text.splitlines(keepends=True)
    visible = []
    fence = None
    for i, line in enumerate(lines):
        match = re.match(r"^\s*(`{3,}|~{3,})", line)
        if match:
            token = match.group(1)
            if fence is None:
                fence = token
            elif token[0] == fence[0] and len(token) >= len(fence):
                fence = None
            continue
        if fence is None:
            visible.append(i)
    pattern = re.compile(r"^\s*<!--\s*" + re.escape(anchor) + r"(?=\s|\||-->)")
    hits = [i for i in visible if pattern.search(lines[i])]
    if len(hits) != 1:
        raise ConfigError("ANCHOR_MISSING" if not hits else "ANCHOR_AMBIGUOUS", anchor)
    pos = hits[0]
    headings = [(i, len(re.match(r"^(#{1,6})\s", lines[i]).group(1)))
                for i in visible if re.match(r"^(#{1,6})\s", lines[i])]
    before = [(i, n) for i, n in headings if i < pos]
    after = [(i, n) for i, n in headings if i > pos]
    if before and not any(line.strip() for line in lines[before[-1][0]+1:pos]):
        start, level = before[-1]
        end = next((i for i, n in after if n <= level), len(lines))
    elif after:
        start, level = pos, after[0][1]
        end = next((i for i, n in after[1:] if n <= level), len(lines))
    else:
        start, end = pos, len(lines)
    return "".join(lines[start:end])


def resource(resource_id, root=ROOT):
    entries = index(root, "resource-registry.json", "resources")
    if resource_id not in entries:
        raise ConfigError("RESOURCE_NOT_FOUND", resource_id)
    entry = entries[resource_id]
    path = inside(root, entry["path"])
    try:
        content = path.read_text(encoding="utf-8")
    except OSError as exc:
        raise ConfigError("RESOURCE_UNREADABLE", str(path)) from exc
    if entry.get("anchor"):
        content = extract(content, entry["anchor"])
    return {**entry, "content": content}


def condition(rule, context):
    if not isinstance(rule, dict) or rule.get("op") not in {"exists", "eq", "in"}:
        raise ConfigError("INVALID_CONDITION", str(rule))
    key = rule.get("key")
    if not isinstance(key, str):
        raise ConfigError("INVALID_CONDITION", str(rule))
    if rule["op"] == "exists":
        return key in context
    if key not in context:
        raise ConfigError("NEEDS_DECISION", key)
    if rule["op"] == "eq":
        return context[key] == rule.get("value")
    values = rule.get("values")
    if not isinstance(values, list):
        raise ConfigError("INVALID_CONDITION", key)
    return context[key] in values


def task(task_id, root=ROOT, context=None):
    entries = index(root, "task-definitions.json", "tasks")
    if task_id not in entries:
        raise ConfigError("TASK_NOT_FOUND", task_id)
    entry = entries[task_id]
    selected = list(entry["required_resources"])
    for item in entry.get("conditional_resources", []):
        if condition(item["condition"], context or {}):
            selected.append(item["resource_id"])
    for dependency in entry["dependencies"]:
        if dependency not in entries:
            raise ConfigError("TASK_DEPENDENCY_MISSING", dependency)
    return {**entry, "resources": [resource(r, root) for r in dict.fromkeys(selected)]}
