"""Text-only P11 panel to P12 previs-prompt compiler.

A panel is not a shot or an edit point. This adapter compiles an explicit
panel prompt and its source mapping; it does not invent visual content.
"""
from n2d_core import ConfigError

USES = {"production", "story_deduction", "manual_previs", "line_art", "action_previs"}
SOURCE_KINDS = {"shot", "phase", "beat"}


def compile_preview(payload):
    if not isinstance(payload, dict) or payload.get("schema_version") != 1:
        raise ConfigError("INVALID_SCHEMA", "schema_version must be 1")
    scope = payload.get("scope")
    if not isinstance(scope, dict) or not scope.get("project") or not scope.get("workline"):
        raise ConfigError("MISSING_SCOPE", "project and workline are required")
    panels = payload.get("panels")
    if not isinstance(panels, list) or not panels:
        raise ConfigError("MISSING_PANELS", "at least one P11 panel is required")
    seen, lines, refs = set(), ["故事板文字预演提示词（不生成图片；面板边界不代表切镜）"], []
    for panel in panels:
        if not isinstance(panel, dict) or not isinstance(panel.get("id"), str) or not panel["id"].strip():
            raise ConfigError("INVALID_PANEL", str(panel))
        panel_id = panel["id"]
        if panel_id in seen:
            raise ConfigError("DUPLICATE_PANEL", panel_id)
        seen.add(panel_id)
        if panel.get("selection_kind") not in USES:
            raise ConfigError("INVALID_PREVIS_USE", panel_id)
        sources = panel.get("source_refs")
        if not isinstance(sources, list) or not sources:
            raise ConfigError("MISSING_PANEL_SOURCE", panel_id)
        for ref in sources:
            if not isinstance(ref, dict) or ref.get("kind") not in SOURCE_KINDS or not isinstance(ref.get("id"), str) or not ref["id"].strip():
                raise ConfigError("INVALID_PANEL_SOURCE", panel_id)
        if panel.get("creates_cut") is True:
            raise ConfigError("PANEL_BOUNDARY_IS_NOT_CUT", panel_id)
        prompt = panel.get("previs_prompt", panel.get("prompt"))
        if prompt is None:
            fields = ("composition", "subject_action", "space", "lighting", "must_preserve", "must_not_add")
            missing = [field for field in fields if not isinstance(panel.get(field), str) or not panel[field].strip()]
            if missing:
                raise ConfigError("MISSING_PANEL_PROMPT_FIELDS", panel_id + ":" + ",".join(missing))
            prompt = "\\n".join([
                "构图/机位：" + panel["composition"],
                "主体与动作相位：" + panel["subject_action"],
                "空间/遮挡：" + panel["space"],
                "道具实例与状态：" + str(panel.get("props_state", "无额外道具状态说明")),
                "光源及环境：" + panel["lighting"],
                "风格继承：" + str(panel.get("style", "继承已确认风格")),
                "必须保留：" + panel["must_preserve"],
                "不得新增：" + panel["must_not_add"],
            ])
        if not isinstance(prompt, str) or not prompt.strip():
            raise ConfigError("MISSING_PANEL_PROMPT", panel_id)
        lines.extend(["", f"【预演面板 {panel_id}】",
                      f"用途：{panel['selection_kind']}",
                      "来源映射：" + ", ".join("{}:{}".format(x["kind"], x["id"]) for x in sources),
                      prompt.strip()])
        refs.append({"panel_id": panel_id, "source_refs": sources})
    return {"scope": scope, "prompt": "\n".join(lines), "panels": refs,
            "coverage": {"panels": len(panels), "source_mappings": sum(len(x["source_refs"]) for x in refs)},
            "semantic_status": "NEEDS_REVIEW", "media_readiness": "NOT_APPLICABLE"}
