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
IDS = {"CHAR-8", "CHAR-4", "SCENE-MASTER", "SCENE-5", "SCENE-FUSED", "PROP-1", "PROP-4", "GROUP-3", "WHITE-EMPTY", "WHITE-BLOCK"}


BACK_POSITIONS = ("右上", "左下")
BACK_CONTROL = next(iter(OPTIONAL["PROP-4"]))
SURFACE = "n2d-p10-white-fixed"
CONTROL = re.compile(r"@(?:layout|order|base|derive|fixed|use|choice|back)(?![a-z0-9-])")


def validate_slots(values, slots, optional=(), *, derivative=False):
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
        elif CONTROL.search(value):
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
        "GROUP-3": ("view", "left", "middle", "right", "exclusions"),
        "CHAR-4": ("studio",),
        "CHAR-8": ("studio",),
        "SCENE-FUSED": ("view", "geometry", "exclusions"),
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
        # A single view extracted from a grid is not a new master.
        if template_id == "SCENE-MASTER" and mode == "derivative":
            if parts.get("target-view", (None,))[0] != "derive" or keys[:1] != ["target-view"]:
                reject("target-view")
            expected.remove("view")
        if set(keys) != expected or len(keys) != len(expected):
            reject(mode + " order")
        if template_id == "PROP-4":
            grid = ["front", "side", "top", "detail" if mode == "base" else "focus"]
            if [key for key in keys if key in grid] != grid:
                reject(mode + " grid")
        result[mode] = [("view" if key == "target-view" else key, parts[key][1]) for key in keys]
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
    body = _render(layout["base"])
    slots = SLOT.findall(body)
    optional = OPTIONAL.get(template_id, set())
    if not optional.issubset(slots) or not slots or len(slots) != len(set(slots)):
        raise ConfigError("TEMPLATE_CONTRACT_DRIFT", template_id)
    fields = [{"name": s, "required": s not in optional} for s in slots]
    digest = _layout_digest(template_id, "base", layout["base"], fields)
    return {"template_id": template_id, "sha256": digest, "slots": fields}, body


DERIVATIVE_FIELDS = {
    "CHAR-4": (),
    "CHAR-8": (),
    "SCENE-FUSED": ("boundary", "materials", "restoration", "people_count", "regions", "blocking", "prop_positions"),
    "SCENE-MASTER": ("camera_position", "view_direction"),
    "SCENE-5": ("high_view", "front_view", "rear_view", "left_view", "right_view", "physical_light"),
    "PROP-1": ("camera_position", "marking"),
    "PROP-4": ("detail_target", "marking"),
    "GROUP-3": ("group_size",),
    "WHITE-EMPTY": ("cutaway",),
    "WHITE-BLOCK": ("people_count", "blocking", "prop_positions", "cutaway"),
}


def master_contract(template_id):
    allowed = {
        "CHAR-4": {"CHAR-4"},
        "CHAR-8": {"CHAR-4"},
        "SCENE-FUSED": {"SCENE-MASTER"},
        "SCENE-MASTER": {"SCENE-MASTER", "SCENE-5"},
        "SCENE-5": {"SCENE-MASTER", "SCENE-5"},
        "PROP-1": {"PROP-1", "PROP-4"},
        "PROP-4": {"PROP-1", "PROP-4"},
        "GROUP-3": {"GROUP-3"},
        "WHITE-EMPTY": {"SCENE-MASTER", "SCENE-5", "WHITE-EMPTY"},
        "WHITE-BLOCK": {"SCENE-MASTER", "SCENE-5", "WHITE-EMPTY", "WHITE-BLOCK"},
    }[template_id]
    field = "identity_id" if template_id in ("CHAR-4", "CHAR-8") else "asset_id"
    return field, allowed


def _compact(text):
    return "".join(text.split())


def _layout_gap(parts, mode, template_id, text, back):
    """Match literal boundaries in order. Never guess values by splitting free prose on lines."""
    tokens = []
    for key, spec in parts:
        value = _render([(key, spec)], back)
        for name in OPTIONAL.get(template_id, ()):
            # The optional crowd breakdown shares the preceding free field.
            value = value.replace("〔" + name + "〕。", "").replace("〔" + name + "〕", "")
        for i, piece in enumerate(SLOT.split(value)):
            if piece:
                tokens.append((key, i % 2, _compact(piece)))
    pos = 0
    for index, (key, slot, literal) in enumerate(tokens):
        if not slot:
            if not text.startswith(literal, pos):
                return pos, key
            pos += len(literal)
            continue
        # A free value may contain commas or full stops. Anchor its end to
        # the following literal, including the next heading after punctuation.
        if index + 1 == len(tokens):
            return (len(text), None) if text[pos:] else (pos, key + "." + literal)
        _, _, boundary = tokens[index + 1]
        if index + 2 == len(tokens):
            end = len(text) - len(boundary)
        else:
            if boundary in ("。", "，") and not tokens[index + 2][1]:
                boundary += tokens[index + 2][2]
            end = text.find(boundary, pos)
        if end < 0:
            missing = tokens[index + 2][0] if index + 2 < len(tokens) and not tokens[index + 2][1] else key
            return pos, missing
        if end <= pos or not text[pos:end].strip("。，、；："):
            return pos, key + "." + literal
        pos = end
    if mode == "derivative":
        if _empty_change(text[pos:]):
            return pos, "changes"
    elif pos != len(text):
        return pos, "trailing"
    return pos, None


def select_primary(template_id, candidates, marked):
    """Never infer authority from the order of references."""
    if marked:
        if len(marked) != 1 or marked[0] not in candidates:
            return None
        if template_id != "CHAR-8":
            return marked[0]
    return candidates[0] if len(candidates) == 1 else None


def derivative_slots(template_id, delta):
    names = ("changes", "composition") + DERIVATIVE_FIELDS[template_id]
    mandatory = {"changes"}
    if template_id == "WHITE-BLOCK":
        mandatory.update(("people_count", "blocking", "prop_positions"))
    return [{"name": name, "required": not delta or name in mandatory} for name in names]


def _delta_parts(parts, target):
    return [(key, value) for key, value in parts
            if target and isinstance(value, dict) and value["position"] == target]


def _empty_change(text):
    return _compact(text).strip("。，、；：.!！") in ("", "同上", "无变化", "完全一致", "保持不变", "沿用原图")


def check_source_copy(prompt, source, evidence):
    source = _compact(source)
    if source and source in _compact(prompt):
        image_body_error(evidence, "source_copy")


def check_image_body(prompt, template_id, mode, *, evidence=None, layout=None, back=None, delta=False):
    """One selected layout, one actual block. Only template literals are compared."""
    details = dict(evidence or {}, template_id=template_id, creation_mode=mode)

    def reject(part):
        image_body_error(details, part)

    text = _compact(prompt)
    if not text or CONTROL.search(prompt) or re.search(r"〔|〕|N2D-|\{\{.*?\}\}", text):
        reject("body")
    if re.search(r"\[REF:|(?:按|依照|遵循|不继承|参考图或|根据|采用|照搬|遵守|使用|沿用)(?:第?\d+号)?风格卡|风格卡(?:中的|编号|处理)|"
                 r"不继承参考图|(?:【变体母版】|【差异】)|(?:待审核|待绑定|待确认|待上传)|"
                 r"(?:来源图号|接线说明|验收状态|参考职责|source_refs|template_id)[:：]", text):
        reject("workflow")
    if mode not in ("base", "derivative") or (delta and mode != "derivative"):
        reject("creation_mode")
    if template_id is None and details.get("category") == "static-vfx" and mode == "base":
        return ["静态特效的单一可见瞬间、依附位置与排除项"]
    if not isinstance(template_id, str) or template_id not in IDS:
        reject("template_id")
    if back is not None and (template_id != "PROP-4" or back not in BACK_POSITIONS):
        reject("back_view_slot")
    if template_id in ("SCENE-MASTER", "SCENE-5", "SCENE-FUSED"):
        view = dict((layout or _layout(template_id))[mode])["view"]
        if ("21:9" in text and "21:9" not in view) or ("16:9" in text and "16:9" not in view):
            reject("view")
    if template_id in ("WHITE-EMPTY", "WHITE-BLOCK") and re.search(r"实景等轴测站位图|保留真实材质|真实材质与光照", text):
        reject("surface")
    if template_id == "SCENE-FUSED" and re.search(r"无纹理哑光|纯白无缝背景|灰白模型|白模材质|均匀中性光", text):
        reject("surface")
    layout = layout or _layout(template_id)
    parts = layout[mode]
    if mode == "derivative":
        if delta:
            if _empty_change(text) or _empty_change(prompt.strip().splitlines()[0]):
                reject("changes")
            if any(_compact(dict(value)["view"]) in text for value in layout.values()):
                reject("source_copy")
            if back and _compact(_render(_delta_parts(parts, back), back)) not in text:
                reject("back_view_slot")
            return [slot["name"] for slot in derivative_slots(template_id, True) if slot["required"]]
        if text.count(_compact(dict(parts)["view"])) > 1:
            reject("source_copy")
    choices = (None, *BACK_POSITIONS) if template_id == "PROP-4" and back is None else (back,)
    gaps = []
    for choice in choices:
        gap = _layout_gap(parts, mode, template_id, text, choice)
        if gap[1] is None:
            if mode == "derivative":
                return [slot["name"] for slot in derivative_slots(template_id, False)]
            return [name for _, value in parts if isinstance(value, str)
                    for name in SLOT.findall(value) if name != BACK_CONTROL]
        gaps.append(gap)
    reject(max(gaps, key=lambda gap: gap[0])[1])


def image_body_error(details, part):
    number = details.get("figure_number")
    subject = f"图{number}" if number is not None else "候选图"
    raise ConfigError("IMAGE_BODY_INVALID",
                      f"{subject} {details.get('template_id')} {details.get('creation_mode')} "
                      f"block={details.get('block')} {part}",
                      diagnostic={"field": "image_target." + part, "actual": details,
                                  "limit": "本图所选模式的完整模板及同版继承依据",
                                  "evidence": dict(details, part=part), "reason": part})


def _checked_prompt(template_id, prompt):
    if CONTROL.search(prompt) or "〔" in prompt or "〕" in prompt:
        raise ConfigError("TEMPLATE_CONTRACT_DRIFT", template_id + ": unresolved control")
    return prompt


def scene_layout_for(template_id, values):
    layout = _layout(template_id)
    if template_id != "SCENE-MASTER" or not isinstance(values, dict) or "scene_frame" not in values:
        return layout, values
    values = values.copy()
    frame = values.pop("scene_frame")
    ratio = frame.get("aspect_ratio") if isinstance(frame, dict) else None
    if (not isinstance(ratio, str) or not re.fullmatch(r"[1-9][0-9]{0,4}:[1-9][0-9]{0,4}", ratio)
            or int(ratio.split(":")[0]) <= int(ratio.split(":")[1])
            or frame.get("environment") != "indoor" or frame.get("size") not in ("medium", "large")
            or frame.get("lateral_route") is not True or frame.get("supports_wide") is not True
            or not isinstance(frame.get("capability_evidence"), str) or not frame["capability_evidence"].strip()):
        raise ConfigError("INVALID_SCENE_FRAME", "scene_frame: 21:9 条件缺失，回到默认 16:9")
    return {mode: [(key, value.replace("16:9", "21:9") if key == "view" else value)
                   for key, value in parts] for mode, parts in layout.items()}, values


def compile_template(template_id, values=None):
    if template_id not in IDS:
        raise ConfigError("UNKNOWN_TEMPLATE", template_id)
    layout, values = scene_layout_for(template_id, values)
    result, body = _base(template_id, layout)
    slots = [field["name"] for field in result["slots"]]
    optional = OPTIONAL.get(template_id, set())
    if values is None:
        return result
    if not isinstance(values, dict):
        raise ConfigError("INVALID_TEMPLATE_VALUES", template_id)
    validate_slots(values, slots, optional)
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
    check_image_body(result["prompt"], template_id, "base", layout=layout, back=values.get(control_slot))
    result["semantic_status"] = "NEEDS_REVIEW"
    return result


def derivative_constraints(template_id, back_view_slot=None):
    """Model-facing output constraints; reference roles remain external."""
    if template_id not in IDS:
        raise ConfigError("UNKNOWN_TEMPLATE", template_id)
    target = _select(template_id, back_view_slot, "back_view_slot")
    return _render(_layout(template_id)["derivative"], target)


def compile_derivative(template_id, required, values, back_view_slot, *, delta=False):
    layout, values = scene_layout_for(template_id, values)
    base, _ = _base(template_id, layout)
    if BACK_CONTROL in values:
        raise invalid_back_view("values." + BACK_CONTROL, values[BACK_CONTROL])
    slots = derivative_slots(template_id, delta)
    names = tuple(slot["name"] for slot in slots)
    if tuple(required) != names:
        raise ConfigError("TEMPLATE_CONTRACT_DRIFT", template_id + ": derivative fields")
    optional = {slot["name"] for slot in slots if not slot["required"] and slot["name"] not in values}
    if delta and template_id in ("SCENE-MASTER", "SCENE-5"):
        views = set(DERIVATIVE_FIELDS[template_id]) - {"physical_light"}
        if views.intersection(values):
            optional.difference_update(views)
    validate_slots(values, names, optional, derivative=True)
    if _empty_change(values["changes"]):
        raise ConfigError("INVALID_DERIVATIVE_VALUES", "values.changes: 需要实际可见变化，未变化直接复用",
                          diagnostic={"field": "values.changes", "actual": values["changes"], "limit": "可见变化"})
    target = _select(template_id, back_view_slot, "back_view_slot")
    parts = layout["derivative"]
    # Both selectable back views belong to the contract. Render only the replacement.
    contract = [item for item in parts if isinstance(item[1], dict)] if delta else parts
    digest = _layout_digest(template_id, "delta" if delta else "derivative", contract, slots)
    if delta:
        parts = _delta_parts(parts, target)
    lines = [values[key].strip() for key in names if key in values]
    if parts:
        lines.insert(0, _render(parts, target))
    prompt = "\n".join(lines)
    check_image_body(prompt, template_id, "derivative", layout=layout, back=target, delta=delta)
    return {"template_id": template_id, "base_template_sha256": base["sha256"], "sha256": digest,
            "slots": slots, "prompt": _checked_prompt(template_id, prompt), "semantic_status": "NEEDS_REVIEW",
            "source_comparison": "NOT_EVALUATED", "output_basis": "delta" if delta else "conversion"}


def check_registered_image(prompt, row, figure, rows):
    """Resolve registered basis from canonical records, never from the length of the text."""
    from production_project import reference_targets
    data = row["payload"]
    loc = row["source_locator"]
    template = data["template_id"]
    mode = data.get("creation_mode", "base")
    category = data["category"]
    evidence = dict(figure_number=figure, template_id=template, creation_mode=mode,
                    category=category, record_id=row["id"], path=loc["path"], **loc["locator"])

    def reject(part):
        image_body_error(evidence, part)

    def resolve(ref):
        targets, error = reference_targets(ref, row["scope"]["project"], rows)
        if error or len(targets) != 1 or targets[0]["version"]["revision"] != ref["revision"]:
            reject("source_refs")
        target = targets[0]
        if ref.get("sha256") and ref["sha256"] != target["version"]["sha256"]:
            reject("source_refs")
        return target

    if figure is None:
        raise ConfigError("IMAGE_FIGURE_MISSING", row["id"])
    asset = resolve(data["asset_ref"])
    if asset["kind"] not in ("asset", "variant") or asset["payload"]["asset_id"] != data["asset_id"]:
        reject("asset_ref")
    if (asset["payload"]["category"] != category
            and not (category == "white-blocks" and asset["payload"]["category"] == "scenes")):
        reject("category")
    allowed = {"scenes": ("SCENE-FUSED", "SCENE-MASTER", "SCENE-5", "WHITE-EMPTY", "WHITE-BLOCK"),
               "white-blocks": ("WHITE-EMPTY", "WHITE-BLOCK"), "props": ("PROP-1", "PROP-4"),
               "static-vfx": (None,)}
    if template not in allowed.get(category, ("CHAR-4", "CHAR-8", "GROUP-3")):
        reject("template_id")
    white = data.get("white_block") or {}
    if template in ("WHITE-EMPTY", "WHITE-BLOCK") and not white:
        reject("white_block")
    if mode not in ("base", "derivative") or (template is None and mode != "base"):
        reject("creation_mode")
    if loc["locator"]["block"] != 1:
        reject("block")
    masters = []
    delta = False
    if mode == "derivative" or template in ("CHAR-8", "SCENE-FUSED"):
        _, compatible = master_contract(template)
        refs = list(data["source_refs"])
        if white:
            refs.append(white.get("base_white_ref") or white["scene_ref"])
        basis = {data["asset_id"]}
        if asset["kind"] == "variant" and template != "CHAR-8":
            basis.add(resolve(asset["payload"]["parent_asset_ref"])["payload"]["asset_id"])
        for ref in refs:
            source = resolve(ref)
            if (source["kind"] == "image_target" and source["payload"]["template_id"] in compatible
                    and source["payload"]["asset_id"] in basis and source not in masters):
                masters.append(source)
        anchor = white.get("base_white_ref") or white.get("scene_ref") or (data.get("scene_layout") or {}).get("scene_ref")
        if anchor:
            primary = resolve(anchor)
            if primary not in masters:
                reject("source_refs")
        else:
            roles = data.get("reference_roles", [])
            marked = [resolve(ref) for ref, role in zip(refs, roles) if role in ("primary", "主来源")]
            primary = select_primary(template, masters, marked)
            if primary is None:
                reject("source_refs")
        if template in ("CHAR-4", "CHAR-8") and data.get("identity_id") != primary["payload"].get("identity_id"):
            reject("identity_id")
        delta = mode == "derivative" and primary["payload"]["template_id"] == template
        if template == "SCENE-MASTER" and "scene_frame" in data:
            delta = False
    layout = scene_layout_for(template, data)[0] if template is not None else None
    if template == "SCENE-MASTER" and "geometry_anchors" in data and mode == "base":
        anchors = data["geometry_anchors"]
        if (not isinstance(anchors, list) or any(not isinstance(a, str) or _compact(a) not in _compact(prompt)
                                                 for a in anchors)):
            reject("geometry_anchors")
    if template == "SCENE-FUSED":
        scene = data.get("scene_layout")
        if not scene or not data["source_refs"]:
            reject("scene_layout")
        fields = ["materials", "lighting", *(
            ("ceiling", "walls") if scene["environment"] == "indoor" else ("sky", "terrain"))]
        facts = [scene[key] for key in fields] + scene["geometry_anchors"]
        for person in scene["occupants"]:
            facts.extend([person["marker_color"], person["marker_carrier"], *person["location_anchors"],
                          person["pose"], person["facing"], person["head_facing"], person["gaze_target"],
                          person["spacing"], person["occlusion"]])
        facts.extend(pos["position"] for pos in scene["prop_positions"])
        facts.extend(pos["hand"] for pos in scene["prop_positions"] if pos.get("holder_ref"))
        if any(_compact(value) not in _compact(prompt) for value in facts):
            reject("scene_layout")
        if scene["environment"] == "outdoor" and re.search(r"通顶高墙|封闭室内|恢复屋顶", _compact(prompt)):
            reject("environment")
        for r in data["source_refs"]:
            source = resolve(r)
            if source not in masters:
                masters.append(source)
    pending = check_image_body(prompt, template, mode, evidence=evidence, layout=layout,
                               back=data.get("back_view_slot"), delta=delta)
    if template == "CHAR-4" and mode == "base":
        # Names are optional. Flag only an explicit conflict with another registered subject.
        identity = dict(layout[mode])["identity"]
        prefix, _, separator = (SLOT.split(identity) + ["", ""])[:3]
        own = asset["payload"].get("asset_name")
        if isinstance(own, str) and own and own not in prompt:
            for other in rows:
                if other["kind"] != "asset" or other["scope"] != row["scope"]:
                    continue
                candidate = other["payload"]
                name = candidate.get("asset_name")
                if (candidate.get("template_id") == template and candidate["asset_id"] != data["asset_id"]
                        and isinstance(name, str) and name and _compact(prefix + name + separator) in _compact(prompt)):
                    reject("identity")
    if mode == "derivative":
        evidence.update(output_basis="delta" if delta else "conversion", source_comparison="NOT_EVALUATED")
    return dict(evidence, review_fields=pending, semantic_status="NEEDS_REVIEW"), masters
