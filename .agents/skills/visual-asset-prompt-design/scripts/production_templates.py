"""Deterministic text assembly; asset facts vary, character-board constants do not."""
import hashlib
import re
from production_state import ConfigError
from production_resources import resource

SLOT = re.compile(r"〔([^〕]+)〕")
OPTIONAL = {
    "WHITE-BLOCK": {"必要群体分区人数"},
    "PROP-4": {"若关键叙事信息在背面，将一个非必要格明确替换为背面完整视图；最终只保留确定四格，不增加格数"},
}
IDS = {"CHAR-8", "CHAR-4", "SCENE-MASTER", "SCENE-5", "PROP-1", "PROP-4", "GROUP-3", "WHITE-EMPTY", "WHITE-BLOCK"}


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


def compile_template(template_id, values=None):
    if template_id not in IDS:
        raise ConfigError("UNKNOWN_TEMPLATE", template_id)
    entry = resource("n2d-p10-tpl-" + template_id.lower())
    blocks = re.findall(r"^```text\s*\n(.*?)^```\s*$", entry["content"], re.M | re.S)
    if len(blocks) != 1:
        raise ConfigError("INVALID_TEMPLATE", template_id)
    body = blocks[0]
    slots = SLOT.findall(body)
    optional = OPTIONAL.get(template_id, set())
    if not optional.issubset(slots):
        raise ConfigError("TEMPLATE_CONTRACT_DRIFT", template_id)
    result = {"template_id": template_id, "sha256": hashlib.sha256(body.encode()).hexdigest(),
              "slots": [{"name": s, "required": s not in optional} for s in dict.fromkeys(slots)]}
    if values is None:
        return result
    if not isinstance(values, dict):
        raise ConfigError("INVALID_TEMPLATE_VALUES", template_id)
    validate_slots(values, slots, optional)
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
    result["prompt"] = pattern.sub(replace, body).strip()
    result["semantic_status"] = "NEEDS_REVIEW"
    return result


def derivative_constraints(template_id, back_view_slot=None):
    """Model-facing output constraints; reference roles remain external."""
    constraints = {
        "CHAR-4": "16:9横版四格横向并排：面部特写、正面全身、90度侧面全身、背面全身。背景固定为纯白无缝背景（#FFFFFF），采用柔和、均匀的中性棚拍照明，不继承参考图中的其他背景颜色或光线。保持所附人物身份及未指定改变的体态和造型。仅面部特写清晰表现五官，正侧全身格自然弱化五官，背面不见脸；全身格等尺度、头鞋对齐、完整入画；无其他人物、独立道具、文字或额外格。",
        "CHAR-8": "3:2横版八格，左侧约58%为正面、90度侧面、背面三个等尺度完整全身视图，右侧约42%固定为五格局部特写：④前襟以上正面清晰面部特写，⑤发型轮廓与发质细节，⑥眼眸与眉眼微距，⑦双手与指节细节，⑧领口、配饰及衣料肌理细节。背景固定为纯白无缝背景（#FFFFFF），采用柔和、均匀的中性棚拍照明，不继承参考图中的其他背景颜色或光线。保持所附人物身份及未指定改变的造型；无其他人物、独立道具、文字或额外格。",
        "SCENE-MASTER": "16:9横版单幅无人场景，保持所附空间的固定拓扑、地标及未指定改变的材质。从指定可实现的机位朝指定地标观察，自然空间比例，不为展示盲区改变结构，无人物、人影、动物、分格、标记或水印。",
        "SCENE-5": "16:9横版五格，左侧约2/3为高角全景，右侧约1/3纵排正、背、左、右四个等高视图。保持所附空间拓扑及未指定改变的地标和材质，逐格按指定真实机位、方向及遮挡关系表现；同一世界坐标物理光源及状态一致，画面投影随观察方向变化，无人物、镜像、额外格或任意增删移位。",
        "PROP-1": "16:9横版单幅，仅一件完整居中道具。保持所附物体未指定改变的结构、比例和材质，继承所附参考的纯净中性背景、均匀照明，按指定标注策略保留固有铭文，无人手、人物、额外物体或拼格。",
        "PROP-4": "16:9横版2×2四个等大格，同一物体同一状态，保持所附物体未指定改变的结构、比例及材质。左上正面完整视图，右上45度侧向完整视图，左下顶部俯视，右下指定关键结构特写。纯净中性背景、均匀照明，无人物、人手、额外物体或第五格。",
        "GROUP-3": "16:9横版三格横排：代表成员穿戴细节、3至5名代表成员完整体态、群体远景。保持所附群体未指定改变的制式特征，远景按指定实际群体规模表现，成员自然不同，不复制同一张脸，无剧情背景、额外格或文字。",
        "WHITE-EMPTY": "16:9横版单幅，约45度斜俯视正交轴测、平行投影。保持所附空间几何拓扑，按指定范围剖切，保留真实边界及必要门洞；建筑陈设统一无纹理哑光浅灰白，不继承真实材质及摄影透视。纯净背景、均匀照明，无人物、人偶、额外物件、文字或分格。",
        "WHITE-BLOCK": "16:9横版单幅，约45度斜俯视正交轴测、平行投影。保持所附空间几何拓扑，建筑陈设为哑光浅灰白素模，不继承真实材质及摄影透视。按指定总人数、逐人唯一颜色、位置、姿态、身体与头部朝向及关键道具落点表现；每名角色仅一个简化无五官人偶，无额外人偶、文字、箭头或分格。",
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
