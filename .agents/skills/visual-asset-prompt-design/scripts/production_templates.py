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


LEGACY = {"CHAR-4", "CHAR-8", "SCENE-MASTER", "SCENE-5", "PROP-1", "PROP-4", "GROUP-3"}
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
    """Resolve both modes once. The registry supplies a single leaf dependency."""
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
    if (entry.get("dependencies") != [SURFACE] or len(deps) != 1
            or deps[0].get("id") != SURFACE or deps[0].get("dependencies")
            or deps[0].get("anchor") != "N2D-P10-WHITE-FIXED"):
        reject(SURFACE)
    surface = _body(deps[0]).strip()
    if len(surface.splitlines()) != 1 or surface.startswith("@"):
        reject(SURFACE)
    parts, orders = {}, {}
    for line in lines[1:]:
        if not line.strip():
            continue
        match = re.fullmatch(r"@(fixed|base|derive|use|order) ([a-z][a-z0-9-]*) (.+)", line)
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
        if kind == "use":
            if key != "surface" or value != SURFACE:
                reject(key)
            value = surface
        literal = SLOT.sub("", value) if kind == "base" else value
        if not value.strip() or "@" in value or "〔" in literal or "〕" in literal:
            reject(key)
        parts[key] = (kind, value)
    if "surface" not in parts or parts["surface"][0] != "use":
        reject("surface")
    result = {}
    for mode, private in (("base", "base"), ("derivative", "derive")):
        keys = orders.get(mode, [])
        expected = {k for k, (kind, _) in parts.items() if kind in ("fixed", "use", private)}
        if set(keys) != expected or len(keys) != len(expected):
            reject(mode + " order")
        result[mode] = [(key, parts[key][1]) for key in keys]
    return result


def _digest(contract):
    raw = json.dumps(contract, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
    return hashlib.sha256(raw.encode()).hexdigest()


def _layout_digest(template_id, mode, parts, slots):
    return _digest({"layout": 1, "template_id": template_id, "mode": mode, "parts": parts,
                    "slots": slots, "optional_controls": {}})


def _base(template_id, layout):
    if layout:
        body = "\n".join(text for _, text in layout["base"])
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
    control_slot = None
    if template_id == "PROP-4":
        control_slot = next(iter(optional))
        target = values.get(control_slot)
        if target is not None:
            views = {"右上": "右上：45度侧向完整视图", "左下": "左下：顶部俯视"}
            if target not in views:
                raise ConfigError("INVALID_BACK_VIEW_SLOT", target)
            if body.count(views[target]) != 1:
                raise ConfigError("TEMPLATE_CONTRACT_DRIFT", target)
            body = body.replace(views[target], target + "：背面完整视图", 1)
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
    if template_id in IDS and template_id not in LEGACY:
        if back_view_slot is not None:
            raise ConfigError("INVALID_BACK_VIEW_SLOT", str(back_view_slot))
        return "\n".join(text for _, text in _layout(template_id)["derivative"])
    constraints = {
        "CHAR-4": "16:9横版四格横向并排：面部特写、正面全身、90度侧面全身、背面全身。背景固定为纯白无缝背景（#FFFFFF），采用柔和、均匀的中性棚拍照明，不继承参考图中的其他背景颜色或光线。保持所附人物身份及未指定改变的体态和造型。仅面部特写清晰表现五官，正侧全身格自然弱化五官，背面不见脸；全身格等尺度、头鞋对齐、完整入画；无其他人物、独立道具、文字或额外格。",
        "CHAR-8": "3:2横版八格，左侧约58%为正面、90度侧面、背面三个等尺度完整全身视图，右侧约42%固定为五格局部特写：④前襟以上正面清晰面部特写，⑤发型轮廓与发质细节，⑥眼眸与眉眼微距，⑦双手与指节细节，⑧领口、配饰及衣料肌理细节。背景固定为纯白无缝背景（#FFFFFF），采用柔和、均匀的中性棚拍照明，不继承参考图中的其他背景颜色或光线。保持所附人物身份及未指定改变的造型；无其他人物、独立道具、文字或额外格。",
        "SCENE-MASTER": "16:9横版单幅无人场景，保持所附空间的固定拓扑、地标及未指定改变的材质。从指定可实现的机位朝指定地标观察，自然空间比例，不为展示盲区改变结构，无人物、人影、动物、分格、标记或水印。",
        "SCENE-5": "16:9横版五格，左侧约2/3为高角全景，右侧约1/3纵排正、背、左、右四个等高视图。保持所附空间拓扑及未指定改变的地标和材质，逐格按指定真实机位、方向及遮挡关系表现；同一世界坐标物理光源及状态一致，画面投影随观察方向变化，无人物、镜像、额外格或任意增删移位。",
        "PROP-1": "16:9横版单幅，仅一件完整居中道具。保持所附物体未指定改变的结构、比例和材质，继承所附参考的纯净中性背景、均匀照明，按指定标注策略保留固有铭文，无人手、人物、额外物体或拼格。",
        "PROP-4": "16:9横版2×2四个等大格，同一物体同一状态，保持所附物体未指定改变的结构、比例及材质。左上正面完整视图，右上45度侧向完整视图，左下顶部俯视，右下指定关键结构特写。纯净中性背景、均匀照明，无人物、人手、额外物体或第五格。",
        "GROUP-3": "16:9横版三格横排：代表成员穿戴细节、3至5名代表成员完整体态、群体远景。保持所附群体未指定改变的制式特征，远景按指定实际群体规模表现，成员自然不同，不复制同一张脸，无剧情背景、额外格或文字。",
    }
    if template_id not in constraints:
        raise ConfigError("UNKNOWN_TEMPLATE", template_id)
    fixed = constraints[template_id]
    if back_view_slot is not None:
        views = {"右上": "右上45度侧向完整视图", "左下": "左下顶部俯视"}
        if template_id != "PROP-4" or not isinstance(back_view_slot, str) or back_view_slot not in views:
            raise ConfigError("INVALID_BACK_VIEW_SLOT", str(back_view_slot))
        fixed = fixed.replace(views[back_view_slot], back_view_slot + "背面完整视图", 1)
    return fixed


def compile_derivative(template_id, required, values, back_view_slot):
    layout = None if template_id in LEGACY else _layout(template_id)
    base, _ = _base(template_id, layout)
    validate_slots(values, required, derivative=True, layout=bool(layout))
    slots = [{"name": key, "required": True} for key in required]
    if layout:
        if back_view_slot is not None:
            raise ConfigError("INVALID_BACK_VIEW_SLOT", str(back_view_slot))
        fixed = "\n".join(text for _, text in layout["derivative"])
        digest = _layout_digest(template_id, "derivative", layout["derivative"], slots)
    else:
        fixed = derivative_constraints(template_id, back_view_slot)
        digest = _digest({"base_template_sha256": base["sha256"],
                          "constraints": derivative_constraints(template_id), "slots": slots,
                          "optional_controls": {"back_view_slot": ["右上", "左下"]} if template_id == "PROP-4" else {}})
    prompt = "\n".join((fixed, *(values[key].strip() for key in required)))
    return {"template_id": template_id, "base_template_sha256": base["sha256"], "sha256": digest,
            "slots": slots, "prompt": _checked_prompt(template_id, prompt), "semantic_status": "NEEDS_REVIEW"}
