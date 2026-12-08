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
    # Prefer the heading after the anchor when it is a child of the preceding
    # section heading. This supports anchor-before-heading task/module sections.
    anchor_id = re.search(r"<!--\s*([^\s|]+)", lines[pos]).group(1)
    heading_matches_anchor = bool(after) and anchor_id in lines[after[0][0]]
    use_after = bool(after) and (
        not before
        or heading_matches_anchor
        or any(line.strip() for line in lines[before[-1][0]+1:pos])
    )
    if use_after:
        start, level = pos, after[0][1]
        end = next((i for i, n in after[1:] if n <= level), len(lines))
    elif before:
        start, level = before[-1]
        end = next((i for i, n in after if n <= level), len(lines))
    elif after:
        start, level = pos, after[0][1]
        end = next((i for i, n in after[1:] if n <= level), len(lines))
    else:
        start, end = pos, len(lines)

    # With anchors before headings, the next section's anchor appears before
    # its heading. Stop at that anchor to avoid leaking the next task/module.
    next_anchor = re.compile(
        r"^\s*<!--\s*N2D-(?:ENTRY-)?P\d+(?:-T\d+|-M\d+)?\b"
    )
    later_anchors = [i for i in visible if i > pos and next_anchor.search(lines[i])]
    if later_anchors:
        end = min(end, later_anchors[0])
    return "".join(lines[start:end])


def _read_resource(resource_id, root, entries):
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


def dependency_order(ids, entries, missing, cycle):
    ordered, active, done = [], set(), set()
    def visit(key):
        if key in active:
            raise ConfigError(cycle, key)
        if key in done:
            return
        if key not in entries:
            raise ConfigError(missing, key)
        active.add(key)
        deps = entries[key].get("dependencies", [])
        if not isinstance(deps, list) or any(not isinstance(d, str) for d in deps):
            raise ConfigError("INVALID_DEPENDENCIES", key)
        for dep in deps:
            visit(dep)
        active.remove(key)
        done.add(key)
        ordered.append(key)
    for key in ids:
        visit(key)
    return ordered


def resource(resource_id, root=ROOT):
    entries = index(root, "resource-registry.json", "resources")
    order = dependency_order([resource_id], entries, "RESOURCE_NOT_FOUND", "RESOURCE_DEPENDENCY_CYCLE")
    result = _read_resource(resource_id, root, entries)
    result["resolved_dependencies"] = [_read_resource(key, root, entries) for key in order[:-1]]
    return result


def condition(rule, context):
    if not isinstance(rule, dict) or rule.get("op") not in {"exists", "eq", "in"}:
        raise ConfigError("INVALID_CONDITION", str(rule))
    key = rule.get("key")
    if not isinstance(key, str):
        raise ConfigError("INVALID_CONDITION", str(rule))
    if rule["op"] == "exists":
        return key in context
    if key not in context:
        if rule.get("optional") is True:
            return False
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
    context = {} if context is None else context
    if not isinstance(context, dict):
        raise ConfigError("INVALID_CONTEXT", "expected object")
    for key, choices in entry.get("context_choices", {}).items():
        if key not in context:
            raise ConfigError("NEEDS_DECISION", key)
        if not any(type(context[key]) is type(choice) and context[key] == choice for choice in choices):
            raise ConfigError("INVALID_CONTEXT", key)
    for key, choices in entry.get("optional_context_choices", {}).items():
        if key in context and not any(type(context[key]) is type(choice) and context[key] == choice for choice in choices):
            raise ConfigError("INVALID_CONTEXT", key)
    if task_id in {"N2D-P10-T03", "N2D-P10-T05"} and context.get("character_board") == "char-8":
        if context.get("identity_master_state") not in ("existing", "planned"):
            raise ConfigError("NEEDS_DECISION", "identity_master_state")
    selected = list(entry["required_resources"])
    for item in entry.get("conditional_resources", []):
        if condition(item["condition"], context or {}):
            selected.append(item["resource_id"])
    order = dependency_order([task_id], entries, "TASK_DEPENDENCY_MISSING", "TASK_DEPENDENCY_CYCLE")
    registry = index(root, "resource-registry.json", "resources")
    adapter_selection = None
    if entry.get("resolve_model_adapter"):
        key = context.get("model_adapter")
        adapters = {}
        for rid, item in registry.items():
            if "model_key" not in item:
                continue
            model_key = item["model_key"]
            if not isinstance(model_key, str) or not model_key.strip() or model_key in adapters:
                raise ConfigError("INVALID_ADAPTER_REGISTRY", str(model_key))
            adapters[model_key] = rid
        if key is not None and (not isinstance(key, str) or not key.strip()):
            raise ConfigError("INVALID_CONTEXT", "model_adapter")
        rid = adapters.get(key)
        adapter_selection = {"key": key, "resource_id": rid,
                             "capabilities": registry[rid]["model_capabilities"] if rid else None,
                             "status": "registered" if rid else "unregistered" if key else "unspecified"}
        if rid:
            selected.append(rid)
    resources = dependency_order(selected, registry, "RESOURCE_NOT_FOUND", "RESOURCE_DEPENDENCY_CYCLE")
    return {**entry, **({"adapter_selection": adapter_selection} if adapter_selection is not None else {}),
            "dependency_order": order[:-1],
            "resources": [_read_resource(r, root, registry) for r in resources]}
