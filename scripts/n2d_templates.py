"""Deterministic text assembly; professional choices remain caller inputs."""
import hashlib
import re
from n2d_core import ConfigError
from n2d_resources import resource

SLOT = re.compile(r"〔([^〕]+)〕")
OPTIONAL = {
    "SCENE-5": {"有真实参考或明确计划参考时：在图像输入侧引用指定母版，仅写本次机位、光照、天气或状态差异，不重复母版已承载的空间、材质和状态事实；无可引用母版时删除本句，并在正文完整写出首次建立所需的空间事实"},
    "WHITE-EMPTY": {"有实际或明确计划场景母版/几何参考时：在图像输入侧引用该参考，只写本次白模所需的几何表达、剖切范围或新增/变化的道具落点，不重复参考已承载的空间布局、固定陈设与比例；不继承摄影机透视和真实材质。无可引用母版/参考时，才完整写出首次建立所需的空间事实"},
    "WHITE-BLOCK": {"有实际或明确计划场景母版/几何参考时：在图像输入侧引用该参考，只写本次站位、剖切或道具落点差异，不重复参考已承载的空间几何、家具和通道；不继承摄影机及真实材质。无可引用参考时，才完整写出本次所需空间事实", "必要群体分区人数"},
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
