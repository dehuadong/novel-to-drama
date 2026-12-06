"""Deterministic text assembly; professional choices remain caller inputs."""
import hashlib
import re
from n2d_core import ConfigError
from n2d_resources import resource

SLOT = re.compile(r"〔([^〕]+)〕")
OPTIONAL = {
    "SCENE-5": {"有真实参考或明确计划参考时写入：继承指定母版的布局、材质和状态，仅改变观察机位；无需参考时删除本句；始终保留完整空间事实"},
    "WHITE-EMPTY": {"有实际场景参考或明确计划参考时写：继承其空间布局、固定陈设与比例，不继承摄影机透视和材质；无需参考时删除此句"},
    "WHITE-BLOCK": {"有实际场景参考或明确计划参考时写：继承几何、家具和通道，不继承摄影机及真实材质；无需参考时删除此句", "必要群体分区人数"},
    "PROP-4": {"若关键叙事信息在背面，将一个非必要格明确替换为背面完整视图；最终只保留确定四格，不增加格数"},
}
IDS = {"CHAR-8", "CHAR-4", "SCENE-MASTER", "SCENE-5", "PROP-1", "PROP-4", "GROUP-3", "WHITE-EMPTY", "WHITE-BLOCK"}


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
    if set(values) - set(slots):
        raise ConfigError("UNKNOWN_TEMPLATE_SLOT", str(sorted(set(values) - set(slots))))
    for s in slots:
        v = values.get(s)
        if v is None and s in optional:
            continue
        if not isinstance(v, str) or not v.strip() or "〔" in v or "〕" in v:
            raise ConfigError("INVALID_OR_MISSING_SLOT", s)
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
