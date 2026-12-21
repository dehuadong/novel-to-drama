"""Deterministic text assembly; asset facts vary, character-board constants do not."""
import hashlib
import json
import re
from production_state import ConfigError
from production_resources import resource

SLOT = re.compile(r"〔([^〕]+)〕")
OPTIONAL = {
    "WHITE-BLOCK": {"必要群体分区人数"},
    "PROP-4": {"若关键叙事信息在背面，将一个非必要格明确替换为背面完整视图；最终只保留确定四格，不增加格数"},
}
IDS = {"CHAR-8", "CHAR-4", "SCENE-MASTER", "SCENE-5", "PROP-1", "PROP-4", "GROUP-3", "WHITE-EMPTY", "WHITE-BLOCK"}


LEGACY = {"GROUP-3"}
BACK_POSITIONS = ("右上", "左下")
BACK_CONTROL = next(iter(OPTIONAL["PROP-4"]))
SURFACE = "n2d-p10-white-fixed"
CONTROL = re.compile(r"@(?:layout|order|base|derive|fixed|use|choice|back)(?![a-z0-9-])")


def validate_slots(values, slots, optional=(), *, derivative=False, layout=False):
    """Report only differences from the active template or derivative contract."""
    issues = {}
    for key in slots:
        value = values.get(key)
        if value is None and key in optional:
            continue
        if key not in values:
            issues[key] = "missing"
        elif not isinstance(value, str):
            issues[key] = "type"
        elif not value.strip():
            issues[key] = "blank"
        elif "〔" in value or "〕" in value:
            issues[key] = "placeholder"
        elif layout and CONTROL.search(value):
            issues[key] = "layout-control"
    extra = sorted(set(values) - set(slots))
    issues.update(dict.fromkeys(extra, "unexpected"))
    if not issues:
        return
    code = "UNKNOWN_TEMPLATE_SLOT" if extra else "INVALID_OR_MISSING_SLOT"
    if derivative:
        code = "INVALID_DERIVATIVE_VALUES"
    field = "values." + next(iter(issues)) if len(issues) == 1 else "values"
    detail = ", ".join(f"{key}: {problem}" for key, problem in issues.items())
    raise ConfigError(code, detail, diagnostic={"field": field, "actual": issues,
                                              "limit": "仅填写模板定义的槽，必填值为无未替换占位符的非空文本"})


def _body(entry):
    blocks = re.findall(r"^```text[ \t]*\n(.*?)^```[ \t]*$", entry["content"], re.M | re.S)
    if len(blocks) != 1 or not blocks[0].strip() or "```" in blocks[0]:
        raise ConfigError("INVALID_TEMPLATE", entry.get("id", "template"))
    return blocks[0]


def _layout(template_id):
    """Resolve both modes once, using only the dependencies for the selected template."""
    def reject(detail):
        raise ConfigError("TEMPLATE_CONTRACT_DRIFT", f"{template_id}: {detail}")

    try:
        entry = resource("n2d-p10-tpl-" + template_id.lower())
    except ConfigError as exc:
        raise ConfigError("TEMPLATE_CONTRACT_DRIFT", f"{template_id}: {exc.code} {exc}") from exc
    lines = _body(entry).splitlines()
    if (type(entry.get("layout")) is not int or entry["layout"] != 1 or lines[0] != "@layout 1"
            or entry.get("anchor") != "N2D-P10-TPL-" + template_id):
        reject("layout version or anchor")
    deps = entry.get("resolved_dependencies", [])
    surface = None
    if template_id in ("WHITE-EMPTY", "WHITE-BLOCK"):
        if (entry.get("dependencies") != [SURFACE] or len(deps) != 1
                or deps[0].get("id") != SURFACE or deps[0].get("dependencies")
                or deps[0].get("anchor") != "N2D-P10-WHITE-FIXED"):
            reject(SURFACE)
        surface = _body(deps[0]).strip()
        if len(surface.splitlines()) != 1 or surface.startswith("@"):
            reject(SURFACE)
    elif entry.get("dependencies") or deps:
        reject("unexpected dependency")
    parts, orders, choices = {}, {}, {}
    back = None
    for line in lines[1:]:
        if not line.strip():
            continue
        if line.startswith("@back "):
            if template_id != "PROP-4" or back is not None:
                reject("back")
            back = line[len("@back "):].strip()
            if not back or any(mark in back for mark in "@〔〕"):
                reject("back")
            continue
        match = re.fullmatch(r"@(fixed|base|derive|use|choice|order) ([a-z][a-z0-9-]*) (.+)", line)
        if not match:
            reject(line)
        kind, key, value = match.groups()
        if kind == "order":
            if key not in ("base", "derivative") or key in orders:
                reject(key)
            orders[key] = value.split()
            continue
        if key in parts:
            reject(key)
        if kind == "choice":
            position, _, value = value.partition(" ")
            if template_id != "PROP-4" or position not in BACK_POSITIONS or position in choices.values():
                reject(key)
            choices[key] = position
        if kind == "use":
            if surface is None or key != "surface" or value != SURFACE:
                reject(key)
            value = surface
        literal = SLOT.sub("", value) if kind == "base" else value
        if not value.strip() or "@" in value or "〔" in literal or "〕" in literal:
            reject(key)
        parts[key] = (kind, value)
    if template_id == "PROP-4":
        if back is None or choices != dict(zip(("side", "top"), BACK_POSITIONS)):
            reject("choice/back")
        for key, position in choices.items():
            parts[key] = ("choice", {"position": position, "default": parts[key][1], "back": back})
    if surface is not None and parts.get("surface", (None,))[0] != "use":
        reject("surface")
    required_fixed = {
        "PROP-1": ("view", "studio", "framing", "exclusions"),
        "PROP-4": ("view", "studio", "front", "consistency", "exclusions"),
        "CHAR-4": ("studio",),
        "CHAR-8": ("studio",),
        "SCENE-MASTER": ("view", "geometry", "exclusions"),
        "SCENE-5": ("view", "geometry", "lighting", "exclusions"),
    }
    for key in required_fixed.get(template_id, ()):
        if key not in parts or parts[key][0] != "fixed":
            reject(key)
    result = {}
    for mode, private in (("base", "base"), ("derivative", "derive")):
        keys = orders.get(mode, [])
        expected = {k for k, (kind, _) in parts.items() if kind in ("fixed", "use", "choice", private)}
        if set(keys) != expected or len(keys) != len(expected):
            reject(mode + " order")
        if template_id == "PROP-4":
            grid = ["front", "side", "top", "detail" if mode == "base" else "focus"]
            if [key for key in keys if key in grid] != grid:
                reject(mode + " grid")
        result[mode] = [(key, parts[key][1]) for key in keys]
    return result


def _digest(contract):
    raw = json.dumps(contract, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
    return hashlib.sha256(raw.encode()).hexdigest()


def _render(parts, target=None):
    lines = []
    for _, value in parts:
        if isinstance(value, dict):
            position = value["position"]
            value = position + "：" + value["back" if target == position else "default"]
        lines.append(value)
    return "\n".join(lines)


def invalid_back_view(field, value, allowed=()):
    return ConfigError("INVALID_BACK_VIEW_SLOT", f"{field}: {value!r}",
                       diagnostic={"field": field, "actual": value, "limit": list(allowed)})


def _select(template_id, target, field):
    allowed = BACK_POSITIONS if template_id == "PROP-4" else ()
    if target is not None and target not in allowed:
        raise invalid_back_view(field, target, allowed)
    return target


def _layout_digest(template_id, mode, parts, slots):
    controls = {}
    if template_id == "PROP-4":
        controls[BACK_CONTROL if mode == "base" else "back_view_slot"] = BACK_POSITIONS
    return _digest({"layout": 1, "template_id": template_id, "mode": mode, "parts": parts,
                    "slots": slots, "optional_controls": controls})


def _base(template_id, layout):
    if layout:
        body = _render(layout["base"])
    else:
        body = _body(resource("n2d-p10-tpl-" + template_id.lower()))
    slots = SLOT.findall(body)
    optional = OPTIONAL.get(template_id, set())
    if not optional.issubset(slots) or (layout and (not slots or len(slots) != len(set(slots)))):
        raise ConfigError("TEMPLATE_CONTRACT_DRIFT", template_id)
    fields = [{"name": s, "required": s not in optional} for s in dict.fromkeys(slots)]
    digest = (_layout_digest(template_id, "base", layout["base"], fields) if layout
              else hashlib.sha256(body.encode()).hexdigest())
    return {"template_id": template_id, "sha256": digest, "slots": fields}, body


def _checked_prompt(template_id, prompt):
    if template_id not in LEGACY and (CONTROL.search(prompt) or "〔" in prompt or "〕" in prompt):
        raise ConfigError("TEMPLATE_CONTRACT_DRIFT", template_id + ": unresolved control")
    return prompt


def compile_template(template_id, values=None):
    if template_id not in IDS:
        raise ConfigError("UNKNOWN_TEMPLATE", template_id)
    layout = None if template_id in LEGACY else _layout(template_id)
    result, body = _base(template_id, layout)
    slots = [field["name"] for field in result["slots"]]
    optional = OPTIONAL.get(template_id, set())
    if values is None:
        return result
    if not isinstance(values, dict):
        raise ConfigError("INVALID_TEMPLATE_VALUES", template_id)
    validate_slots(values, slots, optional, layout=bool(layout))
    control_slot = BACK_CONTROL if template_id == "PROP-4" else None
    if control_slot:
        target = _select(template_id, values.get(control_slot), "values." + control_slot)
        body = _render(layout["base"], target)
    pattern = re.compile(r"〔([^〕]+)〕(。?)")
    def replace(match):
        v = values.get(match[1])
        if v is None or match[1] == control_slot:
            return ""
        return v.strip().rstrip("。") + match[2] if match[2] else v.strip()
    result["prompt"] = _checked_prompt(template_id, pattern.sub(replace, body).strip())
    result["semantic_status"] = "NEEDS_REVIEW"
    return result


def derivative_constraints(template_id, back_view_slot=None):
    """Model-facing output constraints; reference roles remain external."""
    if template_id not in IDS:
        raise ConfigError("UNKNOWN_TEMPLATE", template_id)
    target = _select(template_id, back_view_slot, "back_view_slot")
    if template_id not in LEGACY:
        return _render(_layout(template_id)["derivative"], target)
    constraints = {
        "GROUP-3": "16:9横版三格横排：代表成员穿戴细节、3至5名代表成员完整体态、群体远景。保持所附群体未指定改变的制式特征，远景按指定实际群体规模表现，成员自然不同，不复制同一张脸，无剧情背景、额外格或文字。",
    }
    return constraints[template_id]


def compile_derivative(template_id, required, values, back_view_slot):
    layout = None if template_id in LEGACY else _layout(template_id)
    base, _ = _base(template_id, layout)
    if BACK_CONTROL in values:
        raise invalid_back_view("values." + BACK_CONTROL, values[BACK_CONTROL])
    validate_slots(values, required, derivative=True, layout=bool(layout))
    slots = [{"name": key, "required": True} for key in required]
    if layout:
        target = _select(template_id, back_view_slot, "back_view_slot")
        fixed = _render(layout["derivative"], target)
        digest = _layout_digest(template_id, "derivative", layout["derivative"], slots)
    else:
        fixed = derivative_constraints(template_id, back_view_slot)
        digest = _digest({"base_template_sha256": base["sha256"],
                          "constraints": derivative_constraints(template_id), "slots": slots,
                          "optional_controls": {}})
    prompt = "\n".join((fixed, *(values[key].strip() for key in required)))
    return {"template_id": template_id, "base_template_sha256": base["sha256"], "sha256": digest,
            "slots": slots, "prompt": _checked_prompt(template_id, prompt), "semantic_status": "NEEDS_REVIEW"}
