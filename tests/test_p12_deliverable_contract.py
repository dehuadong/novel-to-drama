"""I02 P12 full delivery contract: nine-title body, wiring table and manual previs."""
import hashlib
import json
import subprocess
import sys
import tempfile
import unittest
from copy import deepcopy
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CLI = ROOT / ".agents/skills/storyboard-director/scripts/production.py"
sys.path.insert(0, str(ROOT / "scripts"))
sys.path.insert(0, str(ROOT / ".agents/skills/storyboard-director/scripts"))

import production  # noqa: F401  registers specialist modules
from production_state import ConfigError

PROJECT = "i02-demo"
WL = "line-a"
OUTPUTS = {"assets": "P10-assets", "storyboards": "P11-storyboards",
           "video_prompts": "P12-video-prompts", "audio_prompts": "P13-audio-prompts",
           "delivery": "P14-delivery"}
CATEGORIES = ("protagonists", "recurring-supporting", "episodic-characters", "ensembles",
              "extras", "scenes", "props", "static-vfx", "white-blocks")
FENCE = chr(96) * 3
PROVENANCE_HEADER = (
    "> 权威源：shot-prompt-design / N2D-P12-T05 \u2192 `shot-prompt-design/references/video-prompt-template.md\u0060 §N2D-P12-M05\n"
    "> 输入来源：storyboard-development SC000001 revision r1；P10 已确认风格与资产\n"
    "> 资产引用：图1 渡口茶棚；图2 林晚；图3 周砚；图4 油纸账簿\n> 类型信息：批次/场次范围 剧本版本 取用规则 已有资产复用边界 选型 转译 已选卡 版本 适用媒介 确认来源 例外 模板 方法 设计 继承 母版 变体 参考 状态 WB 触发依据 入口状态 不继承 DIR CAM BLOCK ACT EDIT REAL MARTIAL FANTASY 导演 摄影 调度 表演 剪辑 动作 类型 用途 验证 不能验证 盲区 投喂 被审 对象 判据 证据 结论 责任 复验 生成段 场 镜 相位 模型 画幅 模式 UNIT inventory 上游 范围 不进入 说话身份 覆盖 风格 音频 N2D-P13-T01 N2D-P13-M01 生成声 后期 切点 音乐 听审 冻结 机械 专业 媒体 未决事项\n\n"
)

SCRIPT = (
    "傍晚，渡口茶棚里，林晚坐在木桌西侧，见周砚从下雨的北门进来。\n"
    "林晚：“你总算来了。”\n"
    "周砚走到桌前：“船家说今晚有雨。”\n"
    "周砚内心声：“账册不能给他看。”\n"
)

LOCK_LIN = "青年女中音，声音清亮偏暖，口腔共鸣饱满，标准普通话，语速从容，句尾收束干净。"
LOCK_ZHOU = "成年男中低音，音色沉稳略带哑质感，胸腔共鸣充足，普通话清晰，短句收束利落。"
DESC_LIN = "A clear, warm young adult female voice in a mid register, with bright oral resonance and steady breath. Standard Mandarin with unhurried, clean phrase endings."
DESC_ZHOU = "A steady adult male voice in a mid-low register with a slight husky grain and strong chest resonance. Clear Mandarin consonants with compact sentence endings."


def digest_text(text):
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def ref(artifact, record, revision="r1"):
    return {"scope": {"project": PROJECT, "workline": WL}, "artifact_id": artifact,
            "record_id": record, "revision": revision}


def script_ref():
    return {"scope": {"project": PROJECT}, "artifact_id": "script-input", "record_id": "SCRIPT",
            "revision": "script-r1", "sha256": hashlib.sha256(SCRIPT.encode("utf-8")).hexdigest()}


def make_record(ident, kind, heading, block, data, uses=None):
    return {"id": ident, "kind": kind, "locator": {"heading": heading, "block": block},
            "uses": list(uses or []), "data": data}


def write_pair(root, artifact_id, phase, kind, md_rel, records, md_text, revision="r1"):
    md_rel = md_rel.replace(chr(92), "/")
    record_rel = "records/%s/%s/%s.json" % (WL, phase, md_rel.split("/", 2)[2][:-3])
    md_path, record_path = root / md_rel, root / record_rel
    md_path.parent.mkdir(parents=True, exist_ok=True)
    record_path.parent.mkdir(parents=True, exist_ok=True)
    if "权威源" not in md_text:
        from test_production_layout_v2 import authority
        md_text = "> 权威源：" + authority(kind, str(md_path), records) + "\n" + PROVENANCE_HEADER.split("\n", 1)[1] + md_text
    md_path.write_text(md_text, encoding="utf-8", newline="\n")
    obj = {"schema_version": 2, "artifact_id": artifact_id, "workline": WL, "phase": phase,
           "kind": kind, "revision": revision,
           "document": {"path": md_rel, "sha256": digest_text(md_text)}, "records": records}
    text = json.dumps(obj, ensure_ascii=False, indent=2) + "\n"
    record_path.write_text(text, encoding="utf-8", newline="\n")
    return {"artifact_id": artifact_id, "phase_anchor": "N2D-" + phase, "path": md_rel,
            "record_path": record_rel, "kind": kind, "revision": revision, "workline": WL,
            "sha256": digest_text(md_text), "record_sha256": digest_text(text)}


def video_body(style_extra=None):
    """The concrete nine-title prompt used as the I02 confirmation fixture."""
    return (
        "【画幅风格】\n"
        "9:16竖屏，真人实景写实，傍晚渡口茶棚的安静观察，model=seedance-2.5。\n"
        "【STYLE｜视觉风格 · 全片锁死】\n"
        "成像与形体：真实成年人物比例，自然发丝与皮肤纹理，棉布衣料形态可信。\n"
        "影调：傍晚暖灰主调，暗部保留木纹和脸部层次，亮部不过曝。\n"
        "色彩：暖木褐、茶青与米白色为主，颜色克制，肤色自然。\n"
        "空气介质：雨前潮湿清楚的空气，门外细雨形成轻微雨丝，不遮蔽主体。\n"
        "光学与构图：桌沿略低视点，中景与中近景相接，自然透视，主体清楚。\n"
        "材质：旧木桌、粗陶茶碗、棉麻衣料和纸页纹理清晰可信。\n"
        "特效语言：仅真实雨丝与水汽等自然物理，不添加超自然光效。\n"
        "视觉例外：雨丝只在门口和窗外可见，室内人物与桌面保持清晰。\n"
        "【场景资产】\n"
        "渡口茶棚的空间结构、固定木柱、木桌、长凳、北侧门与时段光影参考 @图片1；油纸账簿的合拢形制与材质参考 @图片4，不固定账簿在桌上的位置。"
        "茶棚木柱、木桌、长凳与北侧门保持原位，账簿在桌面中央。\n"
        "时段光影：主光从北侧门口斜入的傍晚天光 · 柔和的雨前散射光 · 暖灰中带冷青的环境色 · 傍晚、门外雨天 · 暗部由木墙与湿地面反射补光。\n"
        "【核心人物】\n"
        "林晚的面貌、发型与靛青布衫参考 @图片2，不沿用参考图中的姿势；当前无造型变化。" + LOCK_LIN + "\n"
        "周砚的面貌、发型与灰褐短褂参考 @图片3，不沿用参考图中的姿势；当前无造型变化。" + LOCK_ZHOU + "\n"
        "【PERFORMANCE｜表演与动作 · 全片锁死】\n"
        "表演幅度与细节：安静观察，抬眼、手指轻收、目光回避与轻微呼吸传达期待和迟疑。\n"
        "动作动势与物理反馈：自然步幅、重心转换和停步，衣料随手部动作产生轻微反馈，未触碰的账簿保持静止。\n"
        "节奏与运动表现：等待保留真实停顿，短句清楚自然，两次说话之间留下听者反应的时间。\n"
        "摄影与表演配合：略低视点让眼神和手势可读，固定观察保留人物距离，衔接维持同一空间。\n"
        "【站位声明】\n"
        "林晚坐在木桌西侧长凳，面朝北门，双手放在桌沿；周砚从北侧门进入，沿桌东侧走到桌前停住，面向林晚。"
        "油纸账簿在桌面中央，未被触碰。机位沿桌南侧轴线观察。\n"
        "【时间轴分镜】\n"
        "00:00-00:05 [镜头1] 中景 · 35mm等效 · 南侧略低平视 · 固定（同时保留门口与林晚的等待）。"
        "画面主体：林晚坐在木桌西侧抬眼看向门口，双手轻收；周砚从北侧门口走进，沿桌东侧在桌前停住。"
        "门外细雨斜落，暖灰天光从门口透入，林晚脸侧有柔和天光。"
        "镜内相位 00:01.500–00:03.500：周砚由门内侧走到桌边；00:03.500–00:05：林晚抬眼看向周砚。"
        "1.8–3.6s 林晚克制而急切，朝周砚说（4.5字/秒初估）：“你总算来了。”周砚在桌前站定。"
        "声音：茶棚外细雨底声连续，两下脚步与衣料摩擦随动作同步。\n"
        "00:05-00:10 [镜头2] 中近景 · 50mm等效 · 南侧轴内略低视点 · 固定（观察周砚的回避与克制）。"
        "画面主体：周砚站在木桌东侧，目光避开林晚，右手伸向桌上的油纸账簿又停在半空；"
        "林晚的肩部在左前景虚化，听到雨字，林晚停住手。门口天光映亮周砚脸侧，眼睑低垂令眼神光较弱。"
        "镜内相位 00:07.000–00:09.600：周砚右手悬停在账簿上方，目光垂向桌面。"
        "5.6–7.2s 周砚压下声音，沉稳地对林晚说（4.5字/秒初估）：“船家说今晚有雨。”"
        "声音：衣料轻响随右手动作，茶棚雨声底声持续；7.8–9.6秒周砚内心声由后期加入，本段不生成该内心人声，周砚保持闭口。\n"
        "【音效】\n"
        "茶棚屋檐细雨连续底声，木地板受脚步轻颤，衣料声随动作；全段环境声与画内对白清晰优先，本段无生成背景音乐，"
        "周砚内心声与尾部音乐由后期处理。\n"
        "【强制禁止项】\n"
        "禁止换脸换装、改变茶棚门窗与桌椅位置、账簿凭空移动或翻开、主光随反打翻转、重复生成周砚内心人声、"
        "闭口时对口型、新增对白或额外人物、虚构雨声或特效。"
    )


def wiring_md():
    return (
        "# P12 接线\n\n"
        + PROVENANCE_HEADER +
        "## SEG000001｜夜渡茶棚｜素材接线\n\n"
        "| 稳定参考号 | 素材中文名称 | 种类 | 实际来源/目标标题 | 只控制什么 | 不控制什么 | 状态 | 实际平台绑定 |\n"
        "|---|---|---|---|---|---|---|---|\n"
        "| 图1 | 渡口茶棚母版 | 图 | scenes.md 图1 | 空间、固定陈设、时段光影 | 人物外貌、动作或镜头顺序 | 待制作 | 未挂载 |\n"
        "| 图2 | 林晚四格身份母版 | 图 | protagonists.md 图2 | 身份、造型 | 剧情光影、动作、声线 | 待制作 | 未挂载 |\n"
        "| 图3 | 周砚四格身份母版 | 图 | protagonists.md 图3 | 身份、造型 | 剧情光影、动作、声线 | 待制作 | 未挂载 |\n"
        "| 图4 | 油纸账簿单幅道具 | 图 | props.md 图4 | 实体形制与材质 | 人物身份、位置动作 | 待制作 | 未挂载 |\n"
    )


def bind_fixture(root, state):
    """Freeze intentionally paired test data. Stale-input tests edit the files separately."""
    from production_records import locator_text
    arts = {a["artifact_id"]: a for a in state["artifacts"]}
    for art in arts.values():
        if art["kind"] != "previs_prompt":
            continue
        def bind(obj):
            for r in obj["records"]:
                ref = r["data"]["segment_ref"]
                video = arts[ref["artifact_id"]]
                rows = json.loads((root/video["record_path"]).read_text())["records"]
                locator = next(v["locator"] for v in rows if v["id"] == ref["record_id"])
                text = locator_text((root/video["path"]).read_text(), locator)[0]
                r["data"]["feed_sha256"] = digest_text(text)
        _mutate_pair(root, art, bind)


def previs_md():
    return (
        "# P12 人工预演\n\n"
        + PROVENANCE_HEADER
        + "## SEG000001｜夜渡茶棚\n\n"
        "本段要验什么：桌、门、账簿与两人相对位置；周砚手停在账簿上方不触碰，门口雨丝和室内暗部连续。\n风险提示：镜2手可能碰到账册。\n预演提示词：\n"
        "### SEG000001｜第01页\n\n"
        + FENCE + "text\n"
        "生成一张两格横向排列的人工预演故事板，恰好两格。真实傍晚摄影，林晚与周砚的衣着身份固定，"
        "北侧门口天光与木墙反射保持同一世界光源。\n"
        "第1格：〔镜1 中景〕主体位置：林晚坐在木桌西侧，周砚在北门；朝向：两人相对；视线：林晚看向周砚；动作：林晚抬眼，周砚走到桌前，账册合拢在桌面；机位：南侧略低固定机位；光源：暖灰天光从门口透入。\n"
        "第2格：〔镜2 中近景〕主体位置：周砚站在桌东侧，林晚肩部在左前虚化；朝向：面向桌西；视线：目光避开林晚；动作：右手伸向账册上方不触碰；机位：南侧轴内略低固定视点；光源：北门天光。\n"
        "格内不渲染文字、镜号、台词、管理标识或水印；只有两格，无新增故事动作。\n"
        + FENCE + "\n看图先查三点：镜1门在北侧，反向即错；镜2手悬空，触册即错；镜2肩在左前，换边即错。\n"
    )


def voice_md():
    return (
        "# 声音基准\n\n"
        "## 工作线声景基准\n\n"
        "温暖安静的室内静观，细雨与木屋底声克制，人声清晰优先。\n\n"
        "## VOICE-CHAR-1｜林晚\n\n"
        "身份与使用范围：林晚，标准普通话，本工作线基准。\n"
        "参考音频：纯文本声线，无参考音频。\n\n"
        "### VOICE-CHAR-1｜完整音色描述\n\n"
        + FENCE + "text\n" + DESC_LIN + "\n" + FENCE + "\n\n"
        "### VOICE-CHAR-1｜固定声线锁\n\n"
        + FENCE + "text\n" + LOCK_LIN + "\n" + FENCE + "\n\n"
        "## VOICE-CHAR-2｜周砚\n\n"
        "身份与使用范围：周砚，标准普通话，本工作线基准。\n"
        "参考音频：纯文本声线，无参考音频。\n\n"
        "### VOICE-CHAR-2｜完整音色描述\n\n"
        + FENCE + "text\n" + DESC_ZHOU + "\n" + FENCE + "\n\n"
        "### VOICE-CHAR-2｜固定声线锁\n\n"
        + FENCE + "text\n" + LOCK_ZHOU + "\n" + FENCE + "\n"
    )


def image_body(template, *facts):
    from production_templates import compile_template
    slots = [slot["name"] for slot in compile_template(template)["slots"] if slot["required"]]
    return compile_template(template, dict(zip(slots, facts, strict=True)))["prompt"]


def portrait(name):
    facts = {
        "林晚": ("林晚，二十六岁女子，窄肩直背，七头身", "椭圆脸，细长眉，杏眼，左眉尾小痣，直鼻薄唇",
               "乌黑直发低束", "靛青棉布衫配米白内领，深蓝长裙，白袜黑布鞋，木簪"),
        "周砚": ("周砚，三十岁男子，宽肩长腿，七头半身", "方脸，浓眉深眼，高鼻阔口，右颊浅疤",
               "黑色粗发束顶", "灰褐麻布短褂配白色里衣，黑长裤，灰袜黑靴，布腰带"),
    }
    return image_body("CHAR-4", "真人实景写实", "布纹和皮肤毛孔自然可辨", *facts[name])


def scene_body():
    return image_body("SCENE-MASTER", "真人实景写实", "古代江南渡口茶棚，木构", "单层六米见方，北门西窗",
                      "四根木柱、木桌一张居中，两条长凳分列东西，北门到桌前留两米通道", "灰瓦旧木梁，潮湿木地板", "南墙内侧",
                      "北门", "木桌到北门的通道", "保留墙顶与西窗", "傍晚北门冷光投向桌面，雨雾轻薄", "暖灰调")


def prop_body():
    return image_body("PROP-1", "真人写实", "渡口油纸账簿", "长八寸宽五寸", "长方形纸页线装",
                      "黄褐油纸封面，边角微卷", "合拢无破损", "纯白", "轻微俯视", "图内无标注")


def protagonist_md():
    return (
        "# 人物资产\n\n## 林晚\n\n身份与使用范围：成年女子，靛青布衫，渡口茶棚场。\n\n"
        "## 图2｜林晚｜四格身份母版\n\n独立母版，无参考图。\n\n" + FENCE + "text\n"
        + portrait("林晚") + "\n" + FENCE + "\n\n"
        "## 周砚\n\n身份与使用范围：成年男子，灰褐短褂，渡口茶棚场。\n\n"
        "## 图3｜周砚｜四格身份母版\n\n独立母版，无参考图。\n\n" + FENCE + "text\n"
        + portrait("周砚") + "\n" + FENCE + "\n"
    )


def scenes_md():
    return (
        "# 场景资产\n\n## 渡口茶棚\n\n身份与使用范围：渡口茶棚，傍晚雨天，SC000001。\n\n"
        "## 图1｜渡口茶棚｜场景母版\n\n独立母版，无参考图。\n\n" + FENCE + "text\n"
        + scene_body() + "\n" + FENCE + "\n"
    )


def props_md():
    return (
        "# 道具资产\n\n## 油纸账簿\n\n身份与使用范围：闭口账簿，SC000001。\n\n"
        "## 图4｜油纸账簿｜单幅道具\n\n独立母版，无参考图。\n\n" + FENCE + "text\n"
        + prop_body() + "\n" + FENCE + "\n"
    )


def board_md():
    return """## SC000001｜夜渡茶棚
场头：渡口茶棚，傍晚，北门朝河，木桌在门内。
导演意图：让等待变成试探，周砚以天气回避账册。
节拍：林晚等到来人，周砚藏起真实顾虑。
资产：图1渡口茶棚，图2林晚，图3周砚，图4油纸账簿。
空间与初始站位：林晚坐木桌西侧，周砚从北门入。
白模：同轴对话未触发。
光影基准：北门雨光映在湿砖上。
声线来源：林晚与周砚的同版声线档案。
段意图 SEG000001｜视角：观众只比林晚多听到脚步｜轴线：入口在她正前方｜核心动机：缩近揭示回避｜声画节奏：压住真话｜段缝：保留疑问
## SC000001-SH0001｜等候
时间预算：5秒，估算，相位PH1、PH2
叙事任务：林晚抬眼，观众随她认出来人。
摄影：中景，35毫米，南侧略低平视，固定保留门口。
构图：桌沿压低前景，门口人影由虚转实。
调度：林晚原位转向北门，周砚跨过门槛，沿桌东侧走到桌前。
表演与动作：林晚捏住桌沿，开口时松手，周砚收步。
光影：北门暖灰天光照亮周砚肩头。
声音：雨声里脚步停下。
台词：林晚：“你总算来了。”（对周砚，低声，1.8至3.6秒，主重音总算）
剪辑：周砚收步时切近。
## SC000001-SH0002｜回避
时间预算：5秒，估算，相位PH3
叙事任务：周砚借雨转移话题，留下账册疑问。
摄影：中近景，50毫米，南侧轴内略低视点，固定观察周砚。
构图：周砚占右侧，林晚肩部虚在左下。
调度：周砚走到桌前后停在桌东，避开林晚的视线。
表演与动作：周砚垂眼，右手悬停在账簿上方，林晚停住手。
光影：门光沿指节滑过。
声音：雨声压低，衣料轻响。
台词：周砚：“船家说今晚有雨。”（对林晚，平声，0.6至2.2秒，主重音雨）
周砚内心声：“账册不能给他看。”（压低，2.8至4.6秒，主重音不能）
剪辑：停在悬空的手上，留0.4秒静默。
段落镜 SEG000001｜视角：SC000001-SH0001·叙事任务｜轴线：SC000001-SH0001·调度｜核心动机：SC000001-SH0002·摄影｜声画节奏：SC000001-SH0002·声音｜段缝：SC000001-SH0002·剪辑
场出口与衔接：二人隔桌，账册合拢未触碰。
"""


def config_dict():
    return {"schema_version": 2, "production_project_id": PROJECT, "title": "I02 fixture",
            "production_root": ".", "scope": {"enabled_phases": ["P10", "P11", "P12", "P13", "P14"],
                                               "workline": WL},
            "script_input": {"path": "script.md", "revision": "script-r1", "scope": "all",
                             "external_read_only": False},
            "production_spec": {}, "output_paths": OUTPUTS, "records_root": "records",
            "state_file": "production-state.json"}


def build(root, *, extra_edit=None):
    """Write one complete, registered P12 fixture (all three paired artifacts)."""
    root.mkdir(parents=True, exist_ok=True)
    (root / "script.md").write_text(SCRIPT, encoding="utf-8", newline="\n")
    from test_production_acceptance_gates_728 import user_decision
    config = config_dict()
    config["production_spec"] = {"aspect_ratio": "9:16", "medium": "live_action"}
    (root / "production-project.json").write_text(
        json.dumps(config, ensure_ascii=False), encoding="utf-8", newline="\n")
    artifacts = []

    inv = make_record("INV", "inventory", "INV", 0, {
        "unit_ids": ["SC000001"], "scene_ids": ["SC000001"],
        "category_counts": {c: int(c in ("protagonists", "scenes", "props")) for c in CATEGORIES},
        "asset_ids": ["SCENE-1", "CHAR-1", "CHAR-2", "PROP-1"],
        "image_figures": [
            {"figure_number": 1, "image_target_ref": ref("p10-scenes", "SCENE-1-T"), "state": "active"},
            {"figure_number": 2, "image_target_ref": ref("p10-protagonists", "CHAR-1-T"), "state": "active"},
            {"figure_number": 3, "image_target_ref": ref("p10-protagonists", "CHAR-2-T"), "state": "active"},
            {"figure_number": 4, "image_target_ref": ref("p10-props", "PROP-1-T"), "state": "active"},
        ],
        "white_block_checks": [{"scene_id": "SC000001", "trigger_codes": [], "required": False,
                                "evidence_locator": "INV"}],
    })
    artifacts.append(write_pair(root, "p10-inventory", "P10", "asset_inventory",
                                "P10-assets/line-a/inventory.md", [inv],
                                "## INV\n\nP10 inventory.\n"))
    style = make_record("STYLE", "style", "STYLE", 0, {
        "style_ref": {"id": "fixture-confirmed", "version": "1", "branch": "live-action",
                      "confirmation_source": "user confirmed fixture"},
        "slot_decisions": [{"slot": "成像与形体", "decision": "adopted", "locator": "STYLE",
                            "reason": "用户确认"}],
    })
    artifacts.append(write_pair(root, "p10-style", "P10", "style_baseline",
                                "P10-assets/line-a/style.md", [style],
                                "## STYLE\n\n已确认风格：真人实景写实，傍晚暖灰调。\n"))
    asset1 = make_record("CHAR-1", "asset", "林晚", 0, {
        "asset_id": "CHAR-1", "asset_name": "林晚", "category": "protagonists",
        "template_id": "CHAR-4", "aliases": ["林晚"], "reference_roles": ["identity"],
        "source_refs": []})
    target1 = make_record("CHAR-1-T", "image_target", "图2｜林晚｜四格身份母版", 0, {
        "asset_id": "CHAR-1", "category": "protagonists", "template_id": "CHAR-4",
        "reference_roles": ["identity"], "source_refs": [], "asset_ref": ref("p10-protagonists", "CHAR-1")})
    asset2 = make_record("CHAR-2", "asset", "周砚", 0, {
        "asset_id": "CHAR-2", "asset_name": "周砚", "category": "protagonists",
        "template_id": "CHAR-4", "aliases": ["周砚"], "reference_roles": ["identity"],
        "source_refs": []})
    target2 = make_record("CHAR-2-T", "image_target", "图3｜周砚｜四格身份母版", 0, {
        "asset_id": "CHAR-2", "category": "protagonists", "template_id": "CHAR-4",
        "reference_roles": ["identity"], "source_refs": [], "asset_ref": ref("p10-protagonists", "CHAR-2")})
    artifacts.append(write_pair(root, "p10-protagonists", "P10", "asset_supplement",
                                "P10-assets/line-a/characters/protagonists.md",
                                [asset1, target1, asset2, target2], protagonist_md()))
    scene_asset = make_record("SCENE-1", "asset", "渡口茶棚", 0, {
        "asset_id": "SCENE-1", "asset_name": "渡口茶棚", "category": "scenes",
        "template_id": "SCENE-MASTER", "aliases": ["渡口茶棚"], "reference_roles": ["space"],
        "source_refs": []})
    scene_target = make_record("SCENE-1-T", "image_target", "图1｜渡口茶棚｜场景母版", 0, {
        "asset_id": "SCENE-1", "category": "scenes", "template_id": "SCENE-MASTER",
        "reference_roles": ["space"], "source_refs": [], "asset_ref": ref("p10-scenes", "SCENE-1")})
    artifacts.append(write_pair(root, "p10-scenes", "P10", "asset_supplement",
                                "P10-assets/line-a/scenes.md", [scene_asset, scene_target], scenes_md()))
    prop_asset = make_record("PROP-1", "asset", "油纸账簿", 0, {
        "asset_id": "PROP-1", "asset_name": "油纸账簿", "category": "props",
        "template_id": "PROP-1", "aliases": ["油纸账簿"], "reference_roles": ["shape"],
        "source_refs": []})
    prop_target = make_record("PROP-1-T", "image_target", "图4｜油纸账簿｜单幅道具", 0, {
        "asset_id": "PROP-1", "category": "props", "template_id": "PROP-1",
        "reference_roles": ["shape"], "source_refs": [], "asset_ref": ref("p10-props", "PROP-1")})
    artifacts.append(write_pair(root, "p10-props", "P10", "asset_supplement",
                                "P10-assets/line-a/props.md", [prop_asset, prop_target], props_md()))

    board = make_record("BOARD", "storyboard", "SC000001｜夜渡茶棚", 0, {
        "scene_id": "SC000001",
        "ordered_shots": [
            {"shot_id": "SC000001-SH0001", "duration_budget_ms": 5000, "phase_ids": ["PH1", "PH2"],
             "locator": {"heading": "SC000001-SH0001｜等候", "block": 0}, "professional_refs": [],
             "sound_refs": [],
             "camera": {"shot_size": "中景", "equivalent_focal_mm": 35,
                        "angle": "南侧略低平视", "movement": "固定",
                        "purpose": "同时保留门口与林晚的等待"}},
            {"shot_id": "SC000001-SH0002", "duration_budget_ms": 5000, "phase_ids": ["PH3"],
             "locator": {"heading": "SC000001-SH0002｜回避", "block": 0}, "professional_refs": [],
             "sound_refs": [],
             "camera": {"shot_size": "中近景", "equivalent_focal_mm": 50,
                        "angle": "南侧轴内略低视点", "movement": "固定",
                        "purpose": "观察周砚的回避与克制"}},
        ],
        "entry_state": {}, "state_events": [], "exit_state": {},
        "style_ref": ref("p10-style", "STYLE"),
        "white_block_check": {"trigger_codes": [], "required": False,
                              "evidence_locator": {"heading": "SC000001｜夜渡茶棚", "block": 0}},
    })
    shots = board["data"]["ordered_shots"]
    for shot in shots:
        shot["present"] = ["林晚", "周砚"]
    shots[0]["speech"] = [dict(quote="你总算来了。", stress="总算", reaction="周砚收步", start_ms=1800, end_ms=3600)]
    shots[1]["speech"] = [dict(quote="船家说今晚有雨。", stress="雨", reaction="林晚停住手", start_ms=600, end_ms=2200),
                          dict(quote="账册不能给他看。", stress="不能", reaction="右手悬停在账簿上方", start_ms=2800, end_ms=4600)]
    def intent(index, field, excerpt, reason):
        return dict(shot_ref=shots[index]["shot_id"], field=field, excerpt=excerpt, reason=reason)
    board["data"].update(model_key="seedance25", segment_plan=[dict(
        id="SEG000001", order=1, revision="r1", strategy="动作硬切", cut="手悬停，内心声结束后留白",
        entry="桌西等候", exit="周砚右手悬停，账册未动",
        spans=[dict(shot_ref=s["shot_id"], start_ms=0, end_ms=5000, phase_refs=s["phase_ids"]) for s in shots],
        intents={"视角":intent(0,"叙事任务","随她认出来人","观众只比林晚多听到脚步"),
                 "轴线":intent(0,"调度","转向北门","入口在她正前方"),
                 "核心动机":intent(1,"摄影","观察周砚","缩近揭示回避"),
                 "声画节奏":intent(1,"声音","衣料轻响","压住真话"),
                 "段缝":intent(1,"剪辑","留0.4秒静默","保留疑问")})])
    artifacts.append(write_pair(root, "p11-board", "P11", "storyboard",
                                "P11-storyboards/line-a/SC000001.md", [board], board_md()))

    vp1 = make_record("VOICE-CHAR-1", "voice_profile", "VOICE-CHAR-1｜林晚", 0, {
        "speaker_id": "VOICE-CHAR-1", "speaker_kind": "character",
        "character_ref": ref("p10-protagonists", "CHAR-1"), "script_ref": script_ref(),
        "voice_state": "baseline",
        "description_locator": {"heading": "VOICE-CHAR-1｜完整音色描述", "block": 1},
        "lock_locator": {"heading": "VOICE-CHAR-1｜固定声线锁", "block": 1},
        "audio_refs": [],
    })
    vp2 = make_record("VOICE-CHAR-2", "voice_profile", "VOICE-CHAR-2｜周砚", 0, {
        "speaker_id": "VOICE-CHAR-2", "speaker_kind": "character",
        "character_ref": ref("p10-protagonists", "CHAR-2"), "script_ref": script_ref(),
        "voice_state": "baseline",
        "description_locator": {"heading": "VOICE-CHAR-2｜完整音色描述", "block": 1},
        "lock_locator": {"heading": "VOICE-CHAR-2｜固定声线锁", "block": 1},
        "audio_refs": [],
    })
    artifacts.append(write_pair(root, "p13-voice", "P13", "audio_editing_plan",
                                "P13-audio-prompts/line-a/voice-profiles.md",
                                [vp1, vp2], voice_md()))

    def image_item(logical_id, figure, target_artifact, target_record, controls, excludes,
                   representation, rev="r1"):
        return {"logical_id": logical_id, "ref": ref(target_artifact, target_record, rev),
                "representation": representation, "media_type": "image", "necessity": "required",
                "roles": [{"target": "reference", "controls": controls, "excludes": excludes}],
                "excluded_roles": list(excludes), "status": "planned", "figure_number": figure}

    plan_items = [
        image_item("SCENE", 1, "p10-scenes", "SCENE-1-T", ["空间", "固定陈设"], ["人物外貌"], "场景母版"),
        image_item("CHAR-LIN", 2, "p10-protagonists", "CHAR-1-T", ["身份", "造型"], ["光影"], "四格"),
        image_item("CHAR-ZHOU", 3, "p10-protagonists", "CHAR-2-T", ["身份", "造型"], ["光影"], "四格"),
        image_item("PROP-LEDGER", 4, "p10-props", "PROP-1-T", ["形制", "材质"], ["人物身份"], "单幅"),
    ]
    plan = make_record("SEG-PLAN", "reference_plan", "SEG000001｜夜渡茶棚｜素材接线", 0,
                       {"segment_ref": ref("p12-video", "SEG000001"),
                        "reference_plan": plan_items, "reference_bindings": []})
    artifacts.append(write_pair(root, "p12-wiring", "P12", "reference_plan",
                                "P12-video-prompts/line-a/SC000001-wiring.md", [plan], wiring_md()))

    previs = make_record("SEG000001-PREVIS", "previs_prompt", "SEG000001｜夜渡茶棚", 0, {
        "segment_ref": ref("p12-video", "SEG000001"),
        "panels": [
            {"panel_number": 1, "local_shot_number": 1, "shot_ref": "SC000001-SH0001",
             "shot_size": "中景", "page_number": 1},
            {"panel_number": 2, "local_shot_number": 2, "shot_ref": "SC000001-SH0002",
             "shot_size": "中近景", "page_number": 1},
        ],
        "style_ref": ref("p10-style", "STYLE"),
    })
    artifacts.append(write_pair(root, "p12-previs", "P12", "previs_prompt",
                                "P12-video-prompts/line-a/SC000001-previs.md", [previs], previs_md()))

    sounds = [
        make_record("SE-S01", "sound_event", "SE-S01", 0, {
            "owner": "generation", "category": "dialogue", "shot_ref": "SC000001-SH0001",
            "source_ref": "SC000001-SH0001",
            "interval": {"domain": "segment", "start_ms": 1800, "end_ms": 3600},
            "original_text": "你总算来了。", "voice_profile_ref": ref("p13-voice", "VOICE-CHAR-1")}),
        make_record("SE-S02", "sound_event", "SE-S02", 0, {
            "owner": "generation", "category": "dialogue", "shot_ref": "SC000001-SH0002",
            "source_ref": "SC000001-SH0002",
            "interval": {"domain": "segment", "start_ms": 5600, "end_ms": 7200},
            "original_text": "船家说今晚有雨。", "voice_profile_ref": ref("p13-voice", "VOICE-CHAR-2")}),
        make_record("SE-S03", "sound_event", "SE-S03", 0, {
            "owner": "post", "category": "os", "shot_ref": "SC000001-SH0002",
            "source_ref": "SC000001-SH0002",
            "interval": {"domain": "segment", "start_ms": 7800, "end_ms": 9600},
            "original_text": "账册不能给他看。", "voice_profile_ref": ref("p13-voice", "VOICE-CHAR-2")}),
    ]
    sound_records = "\n\n".join("## %s\n\n" % s["id"] + FENCE + "text\n音频事件语义条目。\n" + FENCE for s in sounds)
    segment_data = {
        "plan_revision": "r1",
        "model_key": "seedance25", "planned_generation_duration_ms": 10000,
        "entry_state_ref": ref("p11-board", "BOARD"),
        "exit_state_ref": ref("p11-board", "BOARD"),
        "reference_plan_ref": ref("p12-wiring", "SEG-PLAN"),
        "ordered_spans": [
            {"span_id": "SP1", "shot_ref": "SC000001-SH0001",
             "source_domain": "shot:SC000001-SH0001",
             "source_interval": {"domain": "shot:SC000001-SH0001", "start_ms": 0, "end_ms": 5000},
             "local_interval": {"domain": "segment", "start_ms": 0, "end_ms": 5000},
             "phase_refs": ["PH1", "PH2"]},
            {"span_id": "SP2", "shot_ref": "SC000001-SH0002",
             "source_domain": "shot:SC000001-SH0002",
             "source_interval": {"domain": "shot:SC000001-SH0002", "start_ms": 0, "end_ms": 5000},
             "local_interval": {"domain": "segment", "start_ms": 5000, "end_ms": 10000},
             "phase_refs": ["PH3"]},
        ],
        "sound_refs": [ref("p12-video", s["id"]) for s in sounds],
        "white_block_checks": [{"scene_id": "SC000001", "entry_span_id": "SP1",
                                "trigger_codes": [], "required": False, "entry_white_ref": None}],
        "style_ref": ref("p10-style", "STYLE"),
        "voice_refs": [ref("p13-voice", "VOICE-CHAR-1"), ref("p13-voice", "VOICE-CHAR-2")],
        "shot_map": [
            {"local_shot_number": 1, "shot_ref": "SC000001-SH0001",
             "local_interval": {"domain": "segment", "start_ms": 0, "end_ms": 5000},
             "phase_refs": ["PH1", "PH2"], "professional_refs": []},
            {"local_shot_number": 2, "shot_ref": "SC000001-SH0002",
             "local_interval": {"domain": "segment", "start_ms": 5000, "end_ms": 10000},
             "phase_refs": ["PH3"], "professional_refs": []},
        ],
    }
    segment = make_record("SEG000001", "generation_segment", "SEG000001｜夜渡茶棚｜10秒", 1, segment_data)
    video_md_text = (
        "# 项目 P12 视频提示词\n\n"
        + PROVENANCE_HEADER +
        "## SEG000001｜夜渡茶棚｜10秒\n\n"
        + FENCE + "text\n" + video_body() + "\n" + FENCE + "\n\n"
        + sound_records + "\n"
    )
    artifacts.append(write_pair(root, "p12-video", "P12", "generation_segments",
                                "P12-video-prompts/line-a/SC000001-video.md",
                                [segment] + sounds, video_md_text))

    state = {
        "schema_version": 2, "production_project_id": PROJECT,
        "script_input": {"path": "script.md", "revision": "script-r1", "read_only": True},
        "phases": [{"phase": p, "lifecycle": "pending", "review_status": "not_started"}
                   for p in ("P10", "P11", "P12", "P13", "P14")],
        "workline": WL, "range": "all", "current_phase": "P12", "status": "in_progress",
        "open_questions": [], "artifacts": artifacts,
        "decisions": [user_decision("FRAME", "production_requirements", config["production_spec"],
                                    {"project": PROJECT}),
                      user_decision("TEXT", "storyboard_artifact", False,
                                    {"project": PROJECT, "workline": WL, "phase": "P11"})],
    }
    bind_fixture(root, state)
    (root / "production-state.json").write_text(
        json.dumps(state, ensure_ascii=False), encoding="utf-8", newline="\n")
    if extra_edit is not None:
        extra_edit(root, state, artifacts)
        (root / "production-state.json").write_text(
            json.dumps(state, ensure_ascii=False), encoding="utf-8", newline="\n")
    return state


def run_cli(*args):
    return subprocess.run([sys.executable, str(CLI), *map(str, args)],
                          capture_output=True, text=True, encoding="utf-8")


def register_drawings(t, selected=7):
    """Same underlying shot, three separate image prompts. No real media."""
    bases = [ref("p10-scenes", "SCENE-1-T"), ref("p10-protagonists", "CHAR-1-T"),
             ref("p10-protagonists", "CHAR-2-T"), ref("p10-props", "PROP-1-T")]
    drawings, figures, blocks = [], [], []
    for n, (kind, title, prompt) in enumerate((
        ("INITIAL_PANORAMA", "初始站位全景图", "保留渡口茶棚的北门木柱与旧桌。林晚守在桌边，周砚立于门内，账簿合拢。"),
        ("PERSON_TRAJECTORY", "人物动作轨迹图", "保留初始全景，只标周砚从门内走向桌边的实线与停步节点。"),
        ("DUAL_TRAJECTORY", "双轨迹图", "在初始全景上分别标周砚走向桌边的实线和摄影机随停步减速的蓝线。")
    ), 5):
        heading = f"图{n}｜渡口茶棚｜{title}"
        blocks.append(f"### {heading}\n\n{FENCE}text\n{prompt}\n{FENCE}\n\n")
        drawings.append(make_record(kind, "trajectory_prompt", heading, 1,
            dict(scene_id="SC000001", representation=kind, shot_refs=["SC000001-SH0001"],
                 video_reference=n == selected), bases if n == 5 else [ref("p11-board", "INITIAL_PANORAMA")]))
        figures.append(dict(figure_number=n, image_target_ref=ref("p11-board", kind), state="active"))
    body = t.md_text("p11-board").replace("## SC000001｜", "## 动作轨迹制图\n\n" + "".join(blocks) + "## SC000001｜")
    t.rewrite("p11-board", md_text=body, mutate=lambda o: o["records"].extend(drawings))
    t.rewrite("p10-inventory", mutate=lambda o: o["records"][0]["data"]["image_figures"].extend(figures))
    return drawings


class TrajectoryTests(unittest.TestCase):
    def setUp(self):
        self.t = P12DeliverableContractTests()
        self.addCleanup(self.t.doCleanups)
        self.t.setUp()

    def test_registered_prompts_and_unselected_images(self):
        from production_compile import compile_registered
        t = self.t
        def board():
            return compile_registered("storyboard", t.config, WL, "p11-board", "BOARD")[0]["prompt"]
        original = board()
        drawings = register_drawings(t, None)
        self.assertEqual(original, board())
        for item in drawings:
            result = compile_registered("image", t.config, WL, "p11-board", item["id"])[0]
            self.assertIn(result["prompt"], t.md_text("p11-board"))
            self.assertNotIn("##", result["prompt"])
        video = compile_registered("video", t.config, WL, "p12-video", "SEG000001")[0]
        self.assertNotIn("@图片7", video["prompt"])

    def test_wrong_base_scope_and_figure_recover(self):
        from production_project import records
        from production_state import Error
        t = self.t
        register_drawings(t)
        def patch(field, value):
            def update(obj):
                row = obj["records"][-1]
                if field == "uses":
                    row[field] = value
                else:
                    row["data"][field] = value
            t.rewrite("p11-board", mutate=update)
        for field, value, fix in (
                ("uses", [ref("p11-board", "PERSON_TRAJECTORY")], [ref("p11-board", "INITIAL_PANORAMA")]),
                ("uses", [ref("p11-board", "DUAL_TRAJECTORY")], [ref("p11-board", "INITIAL_PANORAMA")]),
                ("uses", [ref("p11-board", "INITIAL_PANORAMA", "old")], [ref("p11-board", "INITIAL_PANORAMA")]),
                ("shot_refs", ["SC000001-SH0099"], ["SC000001-SH0001"])):
            patch(field, value)
            with self.assertRaises(Error):
                records(t.config, WL)
            patch(field, fix)
            records(t.config, WL)
        body = t.md_text("p11-board")
        for bad in (body.replace("图7｜", "图8｜"), body.replace("## SC000001｜", f"{FENCE}text\n多余块\n{FENCE}\n## SC000001｜")):
            t.rewrite("p11-board", md_text=bad)
            with self.assertRaises(Error):
                records(t.config, WL)
        t.rewrite("p11-board", md_text=body)
        records(t.config, WL)

    def test_registered_trajectory_and_receipt(self):
        from production_compile import compile_registered
        from production_state import Error
        t = self.t
        drawing = register_drawings(t)[-1]
        sid = "SEG000001"
        source = ref("p11-board", drawing["id"])
        controls = ["人物路线", "摄影机运动"]
        excludes = ["身份", "图例"]
        item = dict(logical_id="PATH", representation=drawing["id"], media_type="image",
                    necessity="required", ref=source, figure_number=7, excluded_roles=excludes,
                    roles=[dict(target="渡口双轨迹图", controls=controls, excludes=excludes)])
        clean = t.md_text("p12-wiring")
        md = t.md_text("p12-video").replace("时段光影：", "渡口双轨迹图 @图片7 约束周砚走向桌边及跟随减速的机位。\n时段光影：")
        t.rewrite("p12-video", md_text=md.replace("【强制禁止项】\n", "【强制禁止项】\n禁止路线、箭头、编号、图例与摄影机图标入画。"))
        def apply(status):
            item["status"] = status
            def wire(o):
                p = o["records"][0]["data"]
                p["reference_plan"][4:] = [item]
                p["reference_bindings"] = ([dict(segment_id=sid, logical_id="PATH", order=0, local_token="@图片7")]
                                           if status == "mounted" else [])
            label = dict(planned="计划", provided_unverified="待核验", verified="已核验", mounted="已挂载")[status]
            line = (f"| 图7 | 渡口双轨迹图 | 图 | SC000001.md 图7 | 人物路线、摄影机运动 | 身份、图例 | "
                    f"{label} | {item.get('actual_slot', '未挂载')} |\n")
            t.rewrite("p12-wiring", mutate=wire, md_text=clean + line)
            return compile_registered("video", t.config, WL, "p12-video", sid)[0]
        def permit(enabled):
            def update(o):
                o["records"][-1]["data"]["video_reference"] = enabled
            t.rewrite("p11-board", mutate=update)

        permit(False)
        with self.assertRaises(Error) as caught:
            apply("planned")
        self.assertEqual(caught.exception.code, "INVALID_TRAJECTORY_REFERENCE")
        permit(True)
        item["figure_number"] = 6
        with self.assertRaises(Error) as caught:
            apply("planned")
        self.assertEqual(caught.exception.code, "IMAGE_FIGURE_MISMATCH")
        item["figure_number"] = 7
        planned = apply("planned")
        self.assertIn("@图片7", planned["prompt"])
        self.assertEqual(planned["p12_contract"]["reference_usage"]["mounted"]["image"], 0)
        raw = b"\x89PNG\r\n\x1a\n0000IHDRfixtureIDATIEND0000"
        (t.root/"stub").write_bytes(raw)
        media = item["media_evidence"] = dict(path="stub", media_type="image", segment_id=sid,
                                              ref=source, sha256=hashlib.sha256(raw).hexdigest())
        apply("provided_unverified")
        with self.assertRaises(Error):
            apply("verified")
        media["review"] = dict(reviewer="fixture", finding="人物起点、停步与摄影机线分开")
        apply("verified")
        item.update(actual_slot="@图片1", mount_evidence="receipt.json")
        proof = dict(receipt_id="fixture", segment_id=sid, ref=source, media_type="image", sha256=media["sha256"],
                     logical_id="PATH", local_token="@图片7", actual_slot="@图片1")
        for bad in (dict(segment_id="SEG000002"), dict(local_token="@图片1"), dict(sha256="wrong")):
            (t.root/"receipt.json").write_text(json.dumps({**proof, **bad}))
            with self.assertRaises(Error):
                apply("mounted")
        (t.root/"receipt.json").write_text(json.dumps(proof))
        result = apply("mounted")
        self.assertIn("@图片7", result["prompt"])
        self.assertIn("禁止路线", result["prompt"])
        usage = result["p12_contract"]["reference_usage"]
        self.assertEqual(usage["mounted"]["image"], 1)
        self.assertEqual(usage["slots"], {"@图片1": media["sha256"]})


class P12DeliverableContractTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.state = build(self.root)
        self.config = self.root / "production-project.json"

    def test_eight_views_and_static_effect_use_their_own_contracts(self):
        from test_i03_end_to_end import augment
        from production_compile import compile_registered
        aid = "p10-protagonists"
        detail = image_body("CHAR-8", "保留林晚眉尾痣与低发束，补出木簪雕纹和布鞋缝线")
        title = "图5｜林晚｜八格造型板"
        record = make_record("DETAIL", "image_target", title, 1, dict(
            asset_id="CHAR-1", category="protagonists", template_id="CHAR-8", reference_roles=["identity"],
            asset_ref=ref(aid, "CHAR-1"), source_refs=[ref(aid, "CHAR-1-T")]))
        self.rewrite(aid, md_text=self.md_text(aid) + f"\n## {title}\n\n{FENCE}text\n{detail}\n{FENCE}\n",
                     mutate=lambda obj: obj["records"].append(record))
        static = "账簿边缘凝着一圈青色微光，暖灰纸面映出窄窄的冷光。"
        title = "图6｜微光｜静态特效"
        fields = dict(asset_id="GLOW", category="static-vfx", template_id=None,
                      reference_roles=["light"], source_refs=[])
        self.state["artifacts"].append(write_pair(self.root, "p10-glow", "P10", "asset_supplement",
            "P10-assets/line-a/static-vfx.md", [
                make_record("GLOW", "asset", "微光", 0, fields),
                make_record("GLOW-T", "image_target", title, 1, dict(fields, asset_ref=ref("p10-glow", "GLOW")))],
            f"## 微光\n\n纸面反射。\n\n## {title}\n\n{FENCE}text\n{static}\n{FENCE}\n"))

        def extend(obj):
            inv = obj["records"][0]["data"]
            inv["asset_ids"].append("GLOW")
            inv["category_counts"]["static-vfx"] = 1
            for n, target in enumerate((ref(aid, "DETAIL"), ref("p10-glow", "GLOW-T")), 5):
                inv["image_figures"].append(dict(figure_number=n, image_target_ref=target, state="active"))

        self.rewrite("p10-inventory", mutate=extend)
        augment(self.root, self.state)
        for source, key, expected, figures in ((aid, "DETAIL", detail, [5, 2]), ("p10-glow", "GLOW-T", static, [6])):
            result, _ = compile_registered("image", self.config, WL, source, key)
            self.assertEqual(result["prompt"], expected)
            self.assertEqual([r["figure_number"] for r in result["image_body_reviews"]], figures)
        self.rewrite(aid, mutate=lambda obj: obj["records"][-1]["data"].update(source_refs=[ref(aid, "CHAR-2-T")]))
        with self.assertRaises(ConfigError) as error:
            compile_registered("image", self.config, WL, aid, "DETAIL")
        self.assertEqual(error.exception.code, "IDENTITY_MASTER_MISMATCH")

    def test_image_body_release_and_repair(self):
        from test_i03_end_to_end import augment
        from production_validation import visual_release_checks
        from production_project import records
        from production_templates import check_image_body

        original = portrait("林晚")
        other = portrait("周砚")
        readiness = {"confirmed_spec": {"aspect_ratio": "9:16", "medium": "live_action"}}
        for body, part in (("林晚。", "view"), (original.replace("③严格90度侧面全身、", ""), "view"),
                           (scene_body(), "view"), (other, "identity"),
                           (original.replace("四格横向", "四格\n  横向"), None), (original, None)):
            with self.subTest(part=part), tempfile.TemporaryDirectory() as tmp:
                root = Path(tmp)
                state = build(root)
                people = next(a for a in state["artifacts"] if a["artifact_id"] == "p10-protagonists")
                md = (root / people["path"]).read_text(encoding="utf-8")
                # The original still exists outside the selected block and must not fill it.
                _mutate_pair(root, people, md_text=md.replace(original, body) + "\n## 说明\n" + original)
                augment(root, state)
                cfg = root / "production-project.json"
                frozen = {p: p.read_bytes() for p in root.rglob("*") if p.is_file()}
                _, _, rows, _ = records(cfg, WL)
                checks = visual_release_checks(root, WL, rows, readiness)
                bad = [c for c in checks if c["status"] == "FAIL"]
                self.assertEqual([c["figure_number"] for c in bad], [2] if part else [])
                if part:
                    self.assertEqual(bad[0]["diagnostic"]["evidence"]["part"], part)
                else:
                    check_image_body(body, "CHAR-4", "base")
                for kind, aid, key in (("image", "p10-protagonists", "CHAR-1-T"),
                                       ("package", "p14-delivery", "DELIVERY")):
                    proc = run_cli("compile", kind, "--config", cfg, "--workline", WL,
                                   "--artifact", aid, "--record", key)
                    self.assertEqual(proc.returncode, int(bool(part)), proc.stdout[:500])
                    out = json.loads(proc.stdout)
                    if part:
                        self.assertIsNone(out["result"])
                        diag = out["diagnostics"][0]
                        self.assertEqual(diag["gate_id"], "P10-IMAGE-BODY")
                        self.assertEqual(diag["evidence"], bad[0]["diagnostic"]["evidence"])
                    else:
                        review = next(r for r in out["result"]["image_body_reviews"] if r["figure_number"] == 2)
                        self.assertEqual(review["semantic_status"], "NEEDS_REVIEW")
                        self.assertIn("完整面部结构及识别点", review["review_fields"])
                        if kind == "image":
                            self.assertEqual(out["result"]["prompt"], body)
                self.assertEqual(frozen, {p: p.read_bytes() for p in root.rglob("*") if p.is_file()})

    def test_derived_image_rechecks_the_actual_master(self):
        from production_compile import compile_registered, compile_prompt
        from test_i03_end_to_end import augment
        people = "p10-protagonists"
        base = ref(people, "CHAR-1-T")
        master = dict(asset="CHAR-1-T", template_id="CHAR-4", identity_id="CHAR-1",
                      role="保留面貌及发束", status="planned")
        candidate = dict(schema_version=1, template_id="CHAR-4", creation_mode="derivative",
                         identity_id="CHAR-1", references=[master],
                         values=dict(changes="靛青外衫改成灰色夹袄，保留眉尾痣。",
                                     composition="仍按原四格构图，全身格露出鞋底。"))
        prompt = compile_prompt("image", candidate)["prompt"]
        target = "CHAR-1-COAT"
        title = "图5｜林晚｜换装"
        item = make_record(target, "image_target", title, 1, dict(
            asset_id="CHAR-1", category="protagonists", template_id="CHAR-4", creation_mode="derivative",
            reference_roles=["identity"], asset_ref=ref(people, "CHAR-1"), source_refs=[base]))
        self.rewrite("p10-inventory", mutate=lambda obj: obj["records"][0]["data"]["image_figures"].append(
            dict(figure_number=5, image_target_ref=ref(people, target), state="active")))
        md = self.md_text(people) + f"\n## {title}\n\n{FENCE}text\n{prompt}\n{FENCE}\n"
        self.rewrite(people, md_text=md, mutate=lambda obj: obj["records"].append(item))
        augment(self.root, self.state)

        def read():
            return compile_registered("image", self.config, WL, people, target)[0]

        self.assertEqual(read()["prompt"], prompt)
        for refs, code in (([], "IMAGE_BODY_INVALID"), ([ref(people, "CHAR-2-T")], "IMAGE_BODY_INVALID"),
                           ([ref(people, target)], "BUILD_DEPENDENCY_CYCLE")):
            self.rewrite(people, mutate=lambda obj: obj["records"][-1]["data"].update(source_refs=refs))
            with self.assertRaises(ConfigError) as error:
                read()
            self.assertEqual(error.exception.code, code)
        self.rewrite(people, md_text=md.replace(portrait("林晚"), "林晚。"),
                     mutate=lambda obj: obj["records"][-1]["data"].update(source_refs=[base]))
        with self.assertRaises(ConfigError) as error:
            read()
        self.assertEqual(error.exception.diagnostic["evidence"]["figure_number"], 2)
        self.rewrite(people, md_text=md)
        self.assertEqual([r["figure_number"] for r in read()["image_body_reviews"]], [5, 2])
        self.assertEqual(self.compile_video()["result"]["p12_contract"]["figure_numbers"], [1, 2, 3, 4])

    def test_p10_image_release_uses_real_blocks_and_recovers_same_line(self):
        from production_validation import validate_configured
        from production_compile import compile_registered
        from test_production_acceptance_gates_728 import user_decision

        state_path = self.root / "production-state.json"
        cfg = config_dict()
        cfg["scope"]["authorization_note"] = "fixture P10"
        cfg["production_spec"] = {"aspect_ratio": "9:16", "medium": "live_action"}
        self.config.write_text(json.dumps(cfg))
        state = self.state
        state["artifacts"] = [a for a in state["artifacts"] if a["phase_anchor"] == "N2D-P10"]
        state["decisions"] = [
            user_decision(k, k, v, {"project": PROJECT}) for k, v in
            (("authorization", "fixture P10"), ("scope", "all"), ("production_requirements", cfg["production_spec"]))]
        scene = next(a for a in state["artifacts"] if a["artifact_id"] == "p10-scenes")

        def locate(art, block):
            def edit(obj):
                for r in obj["records"]:
                    if r["kind"] == "image_target":
                        r["locator"]["block"] = block
            _mutate_pair(self.root, art, edit)

        def checks():
            state_path.write_text(json.dumps(state))
            before = {p: p.read_bytes() for p in self.root.rglob("*") if p.is_file()}
            result = validate_configured(self.config, "production", "P10", WL)
            self.assertEqual(before, {p: p.read_bytes() for p in self.root.rglob("*") if p.is_file()})
            return result["checks"]

        def accept(*args):
            candidate = deepcopy(state)
            candidate["phases"][0].update(lifecycle="accepted", review_status="accepted")
            path = self.root / "candidate.json"
            path.write_text(json.dumps(candidate))
            return run_cli("update-state", "--config", self.config, "--input", path, "--apply", *args)

        for art in state["artifacts"]:
            if art is not scene:
                locate(art, 1)
        bad = [c for c in checks() if c["status"] != "PASS"]
        self.assertEqual([(c["record_id"], c["diagnostic"]["code"]) for c in bad],
                         [("SCENE-1-T", "PROMPT_BLOCK_REQUIRED")])
        self.assertEqual(bad[0]["figure_number"], 1)
        before = state_path.read_bytes()
        refusal = json.loads(accept().stdout)
        self.assertEqual(refusal["code"], "ACCEPTANCE_GATE_FAILED")
        self.assertIn("SCENE-1-T:PROMPT_BLOCK_REQUIRED", str(refusal))
        self.assertEqual(before, state_path.read_bytes())
        locate(scene, 2)
        with self.assertRaises(ConfigError) as error:
            checks()
        self.assertEqual(error.exception.code, "INVALID_LOCATOR")
        locate(scene, 1)
        people = next(a for a in state["artifacts"] if a["artifact_id"] == "p10-protagonists")
        def change_heading(heading):
            _mutate_pair(self.root, people, lambda obj: obj["records"][1]["locator"].update(heading=heading))
        change_heading("图3｜周砚｜四格身份母版")
        wrong = next(c for c in checks() if c.get("record_id") == "CHAR-1-T")
        self.assertEqual(wrong["diagnostic"]["code"], "IMAGE_FIGURE_MISMATCH")
        with self.assertRaises(ConfigError) as error:
            compile_registered("image", self.config, WL, "p10-protagonists", "CHAR-1-T")
        self.assertEqual(error.exception.code, "IMAGE_FIGURE_MISMATCH")
        change_heading("图2｜林晚｜四格身份母版")
        original = self.md_text("p10-protagonists")
        _mutate_pair(self.root, people, md_text=original.replace(portrait("林晚"), "林晚。"))
        error, = [c for c in checks() if c["status"] == "FAIL"]
        self.assertEqual(error["diagnostic"]["gate_id"], "P10-IMAGE-BODY")
        before = state_path.read_bytes()
        with tempfile.TemporaryDirectory() as stage:
            for args in ((), ("--staging-dir", stage)):
                refusal = json.loads(accept(*args).stdout)
                self.assertEqual(refusal["code"], "ACCEPTANCE_GATE_FAILED")
                self.assertIn("P10-IMAGE-BODY", str(refusal))
                self.assertEqual(before, state_path.read_bytes())
        _mutate_pair(self.root, people, md_text=original)
        good = checks()
        self.assertTrue(all(c["status"] == "PASS" for c in good), good)
        images = [c for c in good if c["id"] == "P10_IMAGE_PROMPT"]
        self.assertEqual(sorted(c["figure_number"] for c in images), [1, 2, 3, 4])
        for image in images:
            result, _ = compile_registered("image", self.config, WL, image["source"]["artifact_id"],
                                           image["record_id"])
            self.assertIn("16:9", result["prompt"])
        proc = accept()
        self.assertEqual(proc.returncode, 0, proc.stdout)
        self.assertEqual(json.loads(state_path.read_text())["phases"][0]["lifecycle"], "accepted")

        cfg["production_spec"].update(aspect_ratio="16:9", medium="animation_2d")
        self.config.write_text(json.dumps(cfg))
        mismatch = next(c for c in checks() if c["id"] == "P10_STYLE_MEDIUM")
        self.assertEqual(mismatch["diagnostic"]["code"], "STYLE_MEDIUM_MISMATCH")
        style = next(a for a in state["artifacts"] if a["artifact_id"] == "p10-style")
        def switch_style(obj):
            obj["records"][0]["data"]["style_ref"] = {
                "id": "29", "version": "1", "confirmation_source": "用户确认二维新版本"}
        text = (self.root / style["path"]).read_text(encoding="utf-8").replace("真人实景写实", "二维动画")
        _mutate_pair(self.root, style, switch_style, text)
        self.assertEqual(next(c for c in checks() if c["id"] == "P10_STYLE_MEDIUM")["status"], "PASS")
        state["decisions"].pop()
        self.assertEqual(next(c for c in checks() if c["id"] == "P10_STYLE_MEDIUM")["status"], "UNVERIFIED")

    def compile_video(self, expected=0):
        proc = run_cli("compile", "video", "--config", self.config, "--workline", WL,
                       "--artifact", "p12-video", "--record", "SEG000001")
        self.assertEqual(proc.returncode, expected, proc.stdout + proc.stderr)
        return json.loads(proc.stdout)

    def set_frame(self, ratio, medium="live_action"):
        config = json.loads(self.config.read_text(encoding="utf-8"))
        config["production_spec"].update(aspect_ratio=ratio, medium=medium)
        self.config.write_text(json.dumps(config), encoding="utf-8")
        self.state["decisions"][0]["value"] = config["production_spec"]
        self.save_state()

    def test_changed_frame_rejects_old_segment_and_resumes_without_touching_boards(self):
        from production_validation import video_release_checks

        original = self.md_text("p12-video")
        boards = self.md_text("p10-protagonists")
        self.assertIn("16:9横版四格", boards)
        self.assertEqual(self.compile_video()["result"]["p12_contract"]["frame"]["aspect_ratio"], "9:16")
        self.set_frame("16:9")
        snapshot = {p: p.read_bytes() for p in self.root.rglob("*") if p.is_file()}
        failure = self.compile_video(1)
        self.assertIsNone(failure["result"])
        self.assertEqual(failure["diagnostics"][0]["code"], "P12_FRAME_MISMATCH")
        self.assertIn("SEG000001", failure["diagnostics"][0]["message"])
        cfg = json.loads(self.config.read_text(encoding="utf-8"))
        for phase in ("P12", "P14"):
            checks = video_release_checks(self.config, cfg, WL, phase, state=self.state)
            segment = next(c for c in checks if c.get("record_id") == "SEG000001")
            self.assertEqual(segment["diagnostic"]["code"], "P12_FRAME_MISMATCH")
        self.assertEqual(snapshot, {p: p.read_bytes() for p in self.root.rglob("*") if p.is_file()})
        self.rewrite("p12-video", md_text=original.replace("9:16竖屏", "32：18横屏"))
        fixed = self.compile_video()["result"]
        self.assertEqual(fixed["p12_contract"]["frame"]["aspect_ratio"], "16:9")
        self.assertIn("32：18横屏", fixed["prompt"])
        self.assertEqual(self.md_text("p10-protagonists"), boards)

    def test_segment_requires_current_scoped_user_evidence(self):
        decision = self.state["decisions"][0]
        next(p for p in self.state["phases"] if p["phase"] == "P12")["revision"] = "r2"
        for extra in ({"workline": "other"}, {"phase": "P11"}, {"revision": "r1"}):
            decision["scope"] = {"project": PROJECT, **extra}
            self.save_state()
            self.assertEqual(self.compile_video(1)["diagnostics"][0]["code"], "P12_SPEC_UNCONFIRMED")
        decision["scope"] = {"project": PROJECT, "workline": WL, "phase": "P12", "revision": "r2"}
        self.save_state()
        self.compile_video()
        self.state["decisions"].append(dict(decision, decision_id="withdraw", value=None,
                                            decided_at="2026-12-21T00:00:00Z"))
        self.save_state()
        self.assertEqual(self.compile_video(1)["diagnostics"][0]["code"], "P12_SPEC_UNCONFIRMED")

    def test_frame_is_local_to_the_selected_segment_and_section(self):
        original = self.md_text("p12-video")
        other = "\n## SEG000002｜归途｜10秒\n\n" + FENCE + "text\n" + video_body() + "\n" + FENCE + "\n"
        # An adjacent block and a different section cannot supply a missing declaration.
        text = original.replace("木纹和脸部", "16:9参考板的木纹和脸部")
        self.rewrite("p12-video", md_text=text)
        self.compile_video()
        text = text.replace("9:16竖屏，真人实景写实", "真人实景写实")
        self.rewrite("p12-video", md_text=text + other)
        self.assertEqual(self.compile_video(1)["diagnostics"][0]["code"], "P12_FRAME_DECLARATION")

    def test_only_the_segment_frame_declaration_controls_release(self):
        original = self.md_text("p12-video")
        for declaration, code in (
                ("真人写实", "P12_FRAME_DECLARATION"),
                ("仅参考图9:16真人", "P12_FRAME_DECLARATION"),
                ("9:16，不是真人", "P12_MEDIUM_MISMATCH"),
                ("9:16 或 16:9 真人写实", "P12_FRAME_DECLARATION"),
                ("9:16横屏真人写实", "P12_FRAME_MISMATCH"),
                ("9:16竖屏", "P12_MEDIUM_MISMATCH"),
                ("9:16竖屏，真人或三维", "P12_MEDIUM_MISMATCH")):
            with self.subTest(declaration=declaration):
                text = original.replace("9:16竖屏，真人实景写实", declaration)
                self.rewrite("p12-video", md_text=text.replace("木纹和脸部", "9:16画框的木纹和脸部"))
                self.assertEqual(self.compile_video(1)["diagnostics"][0]["code"], code)
        self.set_frame("16:9", "animation_2d")
        self.rewrite("p12-video", md_text=original.replace("9:16竖屏，真人实景写实", "16:9横屏，二维动画"))
        self.assertEqual(self.compile_video(1)["diagnostics"][0]["code"], "P12_STYLE_MEDIUM_MISMATCH")
        self.rewrite("p10-style", mutate=lambda obj: obj["records"][0]["data"].update(
            style_ref={"id": "29", "version": "1", "confirmation_source": "用户确认二维风格"}))
        self.assertEqual(self.compile_video()["result"]["p12_contract"]["frame"]["medium"], "animation_2d")

    def test_registered_model_declaration_and_p14_replay(self):
        from production_compile import compile_registered
        from production_validation import video_release_checks
        from test_production_acceptance_gates_728 import user_decision
        config = json.loads(self.config.read_text())
        config["scope"]["authorization_note"] = "approved"
        config["production_spec"]["video_model"] = dict(
            model_key="seedance25", source="default_execution_path",
            policy_ref="seedance25-v1", authorization_id="grant")
        self.config.write_text(json.dumps(config))
        self.state["decisions"].append(user_decision(
            "grant", "authorization", "approved", {"project": PROJECT}))
        self.save_state()

        def compile_segment():
            return compile_registered("video", self.config, WL, "p12-video", "SEG000001")[0]["prompt"]

        def review():
            return video_release_checks(self.config, config, WL, "P14", state=self.state)

        md = self.md_text("p12-video")
        canonical = "model=seedance-2.5"
        expected = compile_segment()
        self.assertIn(canonical, expected)
        for value in ("", "model=other", "model=seedance25", canonical + "，" + canonical,
                      canonical + "；model=other"):
            with self.subTest(value=value):
                # A mention outside the frame section cannot supply the missing declaration.
                changed = md.replace(canonical, value).replace("禁止换脸换装", canonical + "。禁止换脸换装")
                self.rewrite("p12-video", md_text=changed)
                before = {p: p.read_bytes() for p in self.root.rglob("*") if p.is_file()}
                with self.assertRaises(ConfigError) as error:
                    compile_segment()
                code = "P12_MODEL_LEGACY" if value == "model=seedance25" else "P12_MODEL_DECLARATION"
                self.assertEqual(error.exception.code, code)
                self.assertIn("SEG000001【画幅风格】", str(error.exception))
                self.assertIn(canonical, str(error.exception))
                self.assertEqual([r["diagnostic"]["code"] for r in review() if r["status"] == "FAIL"], [code])
                self.assertEqual(before, {p: p.read_bytes() for p in self.root.rglob("*") if p.is_file()})
                self.rewrite("p12-video", md_text=md)
                self.assertEqual(compile_segment(), expected)
                self.assertEqual([r["status"] for r in review()], ["PASS"] * 5)

    def test_registered_developer_syntax_is_checked_only_inside_the_feed(self):
        from production_compile import compile_registered
        md = self.md_text("p12-video")

        def read():
            return compile_registered("video", self.config, WL, "p12-video", "SEG000001")[0]["prompt"]

        prompt = read()
        for fragment in ("ordered_nodes", "condition_status=exclude", "compile video --input FILE"):
            with self.subTest(fragment=fragment):
                self.rewrite("p12-video", md_text=md.replace("禁止换脸换装", "“" + fragment + "”。禁止换脸换装"))
                with self.assertRaises(ConfigError) as error:
                    read()
                self.assertEqual(error.exception.code, "P12_FEED_PROCESS_LANGUAGE")
                self.rewrite("p12-video", md_text=md + "\n内部说明：" + fragment + "。\n")
                self.assertEqual(read(), prompt)

    def test_recorded_technical_dialogue_is_literal(self):
        old, new = "你总算来了。", "ordered_nodes。"
        self.change_script(old, new)
        self.update_sound_event("SE-S01", original_text=new,
                                interval={"domain": "segment", "start_ms": 1800, "end_ms": 4900})
        md = self.md_text("p12-video").replace(old, new).replace("1.8–3.6s", "1.8–4.9s")
        self.rewrite("p12-video", md_text=md)
        self.assertIn(new, self.compile_video()["result"]["prompt"])
        self.rewrite("p12-video", md_text=md.replace("禁止换脸换装", new + "禁止换脸换装"))
        self.assertEqual(self.compile_video(1)["diagnostics"][0]["code"], "P12_FEED_PROCESS_LANGUAGE")

    def test_registered_delivery_compiles_with_nine_titles(self):
        out = self.compile_video()
        result = out["result"]
        self.assertEqual(result["p12_contract"]["status"], "OK")
        self.assertEqual(result["p12_contract"]["sections"], 9)
        self.assertEqual(result["p12_contract"]["style_slots"], 8)
        self.assertEqual(result["p12_contract"]["performance_slots"], 4)
        self.assertEqual(result["p12_contract"]["shots"], 2)
        self.assertEqual(result["p12_contract"]["previs"], {"pages": 1, "cells": 2})
        self.assertEqual(result["p12_contract"]["figure_numbers"], [1, 2, 3, 4])
        self.assertEqual(result["p12_contract"]["voice_locks"], 2)
        self.assertIn("【STYLE｜视觉风格 · 全片锁死】", result["prompt"])
        self.assertIn("【PERFORMANCE｜表演与动作 · 全片锁死】", result["prompt"])
        self.assertIn(LOCK_LIN, result["prompt"])
        self.assertIn("你总算来了。", result["prompt"])
        self.assertIn("本段不生成该内心人声", result["prompt"])

    def test_video_check_registered_uses_same_delivery_contract(self):
        proc = run_cli("video-check", "--config", self.config, "--workline", WL,
                       "--artifact", "p12-video", "--record", "SEG000001")
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        out = json.loads(proc.stdout)
        self.assertEqual(out["result"]["p12_contract"]["status"], "OK")

    def test_query_and_registration_keep_three_independent_pairs(self):
        state = json.loads((self.root / "production-state.json").read_text(encoding="utf-8"))
        paths = {a["path"] for a in state["artifacts"] if a["phase_anchor"] == "N2D-P12"}
        self.assertEqual(paths, {
            "P12-video-prompts/line-a/SC000001-video.md",
            "P12-video-prompts/line-a/SC000001-wiring.md",
            "P12-video-prompts/line-a/SC000001-previs.md",
        })


    # -- mutation helpers and negative contract evidence ------------------
    def artifact(self, aid):
        return next(a for a in self.state["artifacts"] if a["artifact_id"] == aid)

    def save_state(self):
        (self.root / "production-state.json").write_text(
            json.dumps(self.state, ensure_ascii=False), encoding="utf-8", newline="\n")

    def md_text(self, aid):
        return (self.root / self.artifact(aid)["path"]).read_text(encoding="utf-8")

    def rewrite(self, aid, *, md_text=None, mutate=None, revision=None):
        art = self.artifact(aid)
        md_path = self.root / art["path"]
        json_path = self.root / art["record_path"]
        obj = json.loads(json_path.read_text(encoding="utf-8"))
        if md_text is not None:
            md_path.write_text(md_text, encoding="utf-8", newline="\n")
            obj["document"]["sha256"] = digest_text(md_text)
        if mutate is not None:
            mutate(obj)
        if revision is not None:
            obj["revision"] = revision
            art["revision"] = revision
        json_path.write_text(json.dumps(obj, ensure_ascii=False, indent=2) + "\n",
                             encoding="utf-8", newline="\n")
        art["sha256"] = digest_text(md_path.read_text(encoding="utf-8"))
        art["record_sha256"] = digest_text(json_path.read_text(encoding="utf-8"))
        if aid == "p12-video" and md_text is not None:
            bind_fixture(self.root, self.state)
        self.save_state()

    def edit_prompt(self, old, new):
        prompt = self.compile_video()["result"]["prompt"]
        self.assertIn(old, prompt)
        md = self.md_text("p12-video")
        self.assertIn(prompt, md)
        self.rewrite("p12-video", md_text=md.replace(prompt, prompt.replace(old, new, 1), 1))

    def update_sound_event(self, event_id, **changes):
        def mutate(obj):
            for record in obj["records"]:
                if record["id"] == event_id and record["kind"] == "sound_event":
                    record["data"].update(changes)
                    return
            raise AssertionError(event_id)
        self.rewrite("p12-video", mutate=mutate)

    def test_voice_refs_must_cover_all_dialogue_speakers(self):
        def mutate(obj):
            for record in obj["records"]:
                if record["kind"] == "generation_segment":
                    record["data"]["voice_refs"] = record["data"]["voice_refs"][:1]
        self.rewrite("p12-video", mutate=mutate)
        out = self.compile_video(expected=1)
        self.assertIn("P12_VOICE_REFS_COVERAGE", {d["code"] for d in out["diagnostics"]})

    def test_old_seven_section_body_is_rejected(self):
        from production_video import SECTIONS, parse_prompt_sections
        prompt = self.compile_video()["result"]["prompt"]
        sections = parse_prompt_sections(prompt)
        old_body = "\n\n".join("【%s】\n%s" % (name, sections[name])
                               for name in SECTIONS if name not in (SECTIONS[1], SECTIONS[4]))
        self.rewrite("p12-video", md_text=self.md_text("p12-video").replace(prompt, old_body, 1))
        out = self.compile_video(expected=1)
        self.assertEqual(out["diagnostics"][0]["code"], "P12_SECTION_ORDER")

    def test_missing_style_field_is_rejected(self):
        self.edit_prompt("影调：傍晚暖灰主调，暗部保留木纹和脸部层次，亮部不过曝。\n", "")
        out = self.compile_video(expected=1)
        self.assertEqual(out["diagnostics"][0]["code"], "P12_STYLE_SLOTS")

    def test_generic_style_wording_is_rejected(self):
        self.edit_prompt("影调：傍晚暖灰主调，暗部保留木纹和脸部层次，亮部不过曝。",
                         "影调：沿用风格")
        out = self.compile_video(expected=1)
        self.assertEqual(out["diagnostics"][0]["code"], "P12_STYLE_SLOTS")

    def test_missing_lighting_baseline_is_rejected(self):
        self.edit_prompt(
            "时段光影：主光从北侧门口斜入的傍晚天光 · 柔和的雨前散射光 · 暖灰中带冷青的环境色 · 傍晚、门外雨天 · 暗部由木墙与湿地面反射补光。\n",
            "")
        out = self.compile_video(expected=1)
        self.assertEqual(out["diagnostics"][0]["code"], "P12_LIGHTING_MISSING")

    def test_shot_number_gap_is_rejected(self):
        self.edit_prompt("[镜头2]", "[镜头3]")
        out = self.compile_video(expected=1)
        self.assertEqual(out["diagnostics"][0]["code"], "P12_SHOT_NUMBER_SEQUENCE")

    def test_missing_sound_field_is_rejected(self):
        self.edit_prompt("声音：茶棚外细雨底声连续，两下脚步与衣料摩擦随动作同步。", "")
        out = self.compile_video(expected=1)
        self.assertEqual(out["diagnostics"][0]["code"], "P12_TIMELINE_FIELD_MISSING")

    def test_shot_size_must_match_p11_camera(self):
        self.edit_prompt("00:00-00:05 [镜头1] 中景", "00:00-00:05 [镜头1] 近景")
        out = self.compile_video(expected=1)
        self.assertEqual(out["diagnostics"][0]["code"], "P12_SHOT_SIZE_MISMATCH")

    def test_dialogue_over_budget_is_rejected(self):
        self.edit_prompt("1.8–3.6s", "1.8–2.0s")
        self.update_sound_event("SE-S01", interval={"domain": "segment", "start_ms": 1800, "end_ms": 2000})
        out = self.compile_video(expected=1)
        self.assertEqual(out["diagnostics"][0]["code"], "P12_DIALOGUE_BUDGET_EXCEEDED")

    def test_deleted_generated_dialogue_is_rejected(self):
        self.edit_prompt("1.8–3.6s 林晚克制而急切，朝周砚说（4.5字/秒初估）：“你总算来了。”",
                         "")
        out = self.compile_video(expected=1)
        self.assertEqual(out["diagnostics"][0]["code"], "P12_DIALOGUE_MISSING_FROM_PROMPT")

    def test_false_mount_claim_in_wiring_is_rejected(self):
        old = "| 图2 | 林晚四格身份母版 | 图 | protagonists.md 图2 | 身份、造型 | 剧情光影、动作、声线 | 待制作 | 未挂载 |"
        new = "| 图2 | 林晚四格身份母版 | 图 | protagonists.md 图2 | 身份、造型 | 剧情光影、动作、声线 | 待制作 | 已挂载 @图片1 |"
        md = self.md_text("p12-wiring")
        self.assertIn(old, md)
        self.rewrite("p12-wiring", md_text=md.replace(old, new))
        out = self.compile_video(expected=1)
        self.assertEqual(out["diagnostics"][0]["code"], "P12_UNVERIFIED_MOUNT_CLAIM")

    def test_missing_wiring_row_is_rejected(self):
        md = self.md_text("p12-wiring")
        lines = [line for line in md.splitlines() if not line.startswith("| 图3 |")]
        self.rewrite("p12-wiring", md_text="\n".join(lines) + "\n")
        out = self.compile_video(expected=1)
        self.assertEqual(out["diagnostics"][0]["code"], "P12_WIRING_ROW_MISSING")

    def test_anchor_name_figure_mismatch_is_rejected(self):
        md = self.md_text("p12-wiring").replace("林晚四格身份母版", "无关人物板")
        self.rewrite("p12-wiring", md_text=md)
        out = self.compile_video(expected=1)
        self.assertEqual(out["diagnostics"][0]["code"], "P12_ANCHOR_NAME_MISMATCH")

    def test_previs_missing_cell_is_rejected(self):
        md = self.md_text("p12-previs")
        kept = [line for line in md.splitlines() if not line.startswith("第2格：")]
        self.rewrite("p12-previs", md_text="\n".join(kept) + "\n")
        out = self.compile_video(expected=1)
        self.assertEqual(out["diagnostics"][0]["code"], "P12_PREVIS_CELL_COUNT")

    def test_previs_wrong_shot_size_is_rejected(self):
        md = self.md_text("p12-previs").replace("第1格：〔镜1 中景〕", "第1格：〔镜1 近景〕")
        self.rewrite("p12-previs", md_text=md)
        out = self.compile_video(expected=1)
        self.assertEqual(out["diagnostics"][0]["code"], "P12_PREVIS_SHOT_SIZE_MISMATCH")

    def test_missing_previs_record_is_rejected(self):
        self.rewrite("p12-previs", mutate=lambda obj: obj["records"][0]["data"].update(
            {"segment_ref": ref("p12-video", "MISSING-SEGMENT")}))
        out = self.compile_video(expected=1)
        self.assertEqual(out["diagnostics"][0]["code"], "P12_PREVIS_REQUIRED")

    def test_missing_video_md_is_rejected(self):
        (self.root / self.artifact("p12-video")["path"]).unlink()
        out = self.compile_video(expected=1)
        self.assertEqual(out["diagnostics"][0]["code"], "SOURCE_MISSING")

    def test_legal_md_only_text_change_and_revision_updates_compiled_prompt(self):
        before_output = self.compile_video()["result"]
        before_prompt = before_output["prompt"]
        before_records = json.loads((self.root / self.artifact("p12-video")["record_path"])
                                    .read_text(encoding="utf-8"))["records"]
        old = "表演幅度与细节：安静观察，抬眼、手指轻收、目光回避与轻微呼吸传达期待和迟疑。"
        new = ("表演幅度与细节：安静观察，抬眼、手指轻收、目光回避与轻微呼吸传达期待和迟疑；"
               "拇指在杯沿轻停半拍。")
        md = self.md_text("p12-video").replace(old, new, 1)
        def bump_same_artifact_refs(obj):
            for rec in obj["records"]:
                if rec["kind"] == "generation_segment":
                    for sound_ref in rec["data"]["sound_refs"]:
                        sound_ref["revision"] = "r2"
        self.rewrite("p12-video", md_text=md, revision="r2", mutate=bump_same_artifact_refs)
        # The legal revision of the source record cascades to canonical segment_refs.
        self.rewrite("p12-wiring", mutate=lambda obj: obj["records"][0]["data"]["segment_ref"].update(
            {"revision": "r2"}))
        self.rewrite("p12-previs", mutate=lambda obj: obj["records"][0]["data"]["segment_ref"].update(
            {"revision": "r2"}))
        after_output = self.compile_video()["result"]
        self.assertNotEqual(before_prompt, after_output["prompt"])
        self.assertIn(new, after_output["prompt"])
        self.assertNotIn(old, after_output["prompt"])
        after_records = json.loads((self.root / self.artifact("p12-video")["record_path"])
                                   .read_text(encoding="utf-8"))["records"]
        import re as _re
        def norm(records):
            return json.loads(_re.sub(r'"revision": "[^"]+"', '"revision": "x"',
                                      json.dumps(records, ensure_ascii=False)))
        self.assertEqual(norm([r["data"] for r in before_records]),
                         norm([r["data"] for r in after_records]))
        self.assertNotIn("拇指在杯沿轻停半拍", self.md_text("p12-wiring"))
        self.assertNotIn("拇指在杯沿轻停半拍", json.dumps(after_records, ensure_ascii=False))

    def change_script(self, old, new):
        text = SCRIPT.replace(old, new, 1)
        self.assertNotEqual(text, SCRIPT)
        (self.root / "script.md").write_text(text, encoding="utf-8", newline="\n")
        new_sha = digest_text(text)

        def update_voice_ref(obj):
            for record in obj["records"]:
                if record["kind"] == "voice_profile":
                    record["data"]["script_ref"]["sha256"] = new_sha

        self.rewrite("p13-voice", mutate=update_voice_ref)

    def test_source_dialogue_under_another_speaker_is_rejected(self):
        self.change_script('林晚：“你总算来了。”', '周砚：“你总算来了。”')
        out = self.compile_video(expected=1)
        self.assertIn("P12_DIALOGUE_SOURCE_SPEAKER_MISMATCH",
                      {d["code"] for d in out["diagnostics"]})

    def test_unattributed_quote_is_not_a_verified_source(self):
        self.change_script('林晚：“你总算来了。”', '有人转述：“你总算来了。”')
        out = self.compile_video(expected=1)
        self.assertIn("P12_DIALOGUE_SOURCE_UNVERIFIED",
                      {d["code"] for d in out["diagnostics"]})

    def test_source_line_break_inside_quoted_dialogue_still_matches(self):
        self.change_script('林晚：“你总算来了。”', '林晚：“你总算\n来了。”')
        out = self.compile_video(expected=0)
        self.assertIn("你总算来了。", out["result"]["prompt"])




def _mutate_pair(root, art, mutate=None, md_text=None):
    md_path = root / art["path"]
    json_path = root / art["record_path"]
    obj = json.loads(json_path.read_text(encoding="utf-8"))
    if md_text is not None:
        md_path.write_text(md_text, encoding="utf-8", newline="\n")
        obj["document"]["sha256"] = digest_text(md_text)
    if mutate is not None:
        mutate(obj)
    json_path.write_text(json.dumps(obj, ensure_ascii=False, indent=2) + "\n",
                         encoding="utf-8", newline="\n")
    art["sha256"] = digest_text(md_path.read_text(encoding="utf-8"))
    art["record_sha256"] = digest_text(json_path.read_text(encoding="utf-8"))


def register_image(root, wiring, number, slot):
    """Synthetic header and receipt for the registered path, no actual media."""
    item = next(i for i in wiring["reference_plan"] if i.get("figure_number") == number)
    name = f"stub-{number}"
    raw = b"\x89PNG\r\n\x1a\n0000IHDRfixtureIDAT" + name.encode() + b"IEND0000"
    (root / name).write_bytes(raw)
    key = "panel_ref" if item["representation"] == "CLEAN_GRID" else "ref"
    proof = dict(segment_id=wiring["segment_ref"]["record_id"], media_type="image",
                 sha256=hashlib.sha256(raw).hexdigest(), **{key:item["ref"]})
    links = wiring["reference_bindings"]
    link = dict(segment_id=proof["segment_id"], logical_id=item["logical_id"], local_token=f"@图片{number}")
    links.append(dict(link, order=len(links)))
    item.update(status="mounted", actual_slot=slot, mount_evidence=name+".json",
                media_evidence=dict(proof, path=name, review=dict(reviewer="fixture", finding="核对入口标记")))
    proof.update(link, receipt_id=name, actual_slot=slot)
    (root / item["mount_evidence"]).write_text(json.dumps(proof))


def build_white(root):
    """WB07 fixture request: deliver both the empty tea shed and its two-person entry."""
    state = build(root)
    arts = {a["artifact_id"]: a for a in state["artifacts"]}
    scene_ref = ref("p10-scenes", "SCENE-1-T")
    geom = ["中央木桌", "北侧门", "西窗"]
    occ_lin = {"identity_ref": ref("p10-protagonists", "CHAR-1"),
               "location_anchors": ["中央木桌", "西窗"], "facing": "北侧门",
               "head_facing": "北侧门", "gaze_target": "北侧门", "pose": "坐姿",
               "held_prop_refs": []}
    occ_zhou = {"identity_ref": ref("p10-protagonists", "CHAR-2"),
                "location_anchors": ["北侧门", "中央木桌"], "facing": "中央木桌",
                "head_facing": "中央木桌", "gaze_target": "林晚", "pose": "站姿",
                "held_prop_refs": []}
    props = [{"prop_ref": ref("p10-props", "PROP-1-T"), "holder_ref": None,
              "position": "中央木桌桌面", "state": "合拢未动"}]
    entry = {"scene_ref": scene_ref, "geometry_anchors": geom,
             "occupants": [occ_lin, occ_zhou], "prop_positions": props}
    empty_block = {"scene_ref": scene_ref, "prop_refs": [ref("p10-props", "PROP-1-T")],
                   "base_white_ref": None, "state_key": "geometry",
                   "geometry_anchors": geom, "occupants": [], "prop_positions": []}
    standing_block = {"scene_ref": scene_ref, "prop_refs": [ref("p10-props", "PROP-1-T")],
                      "base_white_ref": ref("p10-white", "SCENE-1-EMPTY"),
                      "state_key": "entry-stand", "geometry_anchors": geom,
                      "occupants": [dict(occ_lin, marker_color="青色"),
                                    dict(occ_zhou, marker_color="灰褐色")],
                      "prop_positions": props}
    white_records = [
        make_record("SCENE-1-EMPTY", "image_target", "图5｜渡口茶棚｜空间空场白模", 0, {
            "asset_id": "SCENE-1", "category": "scenes", "template_id": "WHITE-EMPTY",
            "reference_roles": ["geometry"], "source_refs": [],
            "asset_ref": ref("p10-scenes", "SCENE-1"), "white_block": empty_block}),
        make_record("SCENE-1-BLOCK", "image_target", "图6｜渡口茶棚｜初始站位白模", 0, {
            "asset_id": "SCENE-1", "category": "scenes", "template_id": "WHITE-BLOCK",
            "reference_roles": ["geometry", "blocking"], "source_refs": [],
            "asset_ref": ref("p10-scenes", "SCENE-1"), "white_block": standing_block}),
    ]
    geometry = "北门西窗，中央木桌两凳，北门到桌前留两米通道"
    cut = "由南向北俯视，移除屋顶和南侧近墙，保留北门洞"
    empty = image_body("WHITE-EMPTY", geometry, cut)
    standing = image_body("WHITE-BLOCK", geometry, cut, "二",
                          "青色人偶坐在西窗与木桌之间，身体和头朝北门看灰褐色人偶；灰褐色人偶立于北门和木桌之间，面向木桌转头看青色人偶，相距两米无遮挡",
                          "一册合拢的账簿在中央木桌桌面")
    white_md = (
        f"## 图5｜渡口茶棚｜空间空场白模\n\n{FENCE}text\n{empty}\n{FENCE}\n\n"
        f"## 图6｜渡口茶棚｜初始站位白模\n\n{FENCE}text\n{standing}\n{FENCE}\n")
    white_art = write_pair(root, "p10-white", "P10", "asset_supplement",
                           "P10-assets/line-a/white-blocks.md", white_records, white_md)
    state["artifacts"].append(white_art)

    def update_inventory(obj):
        data = obj["records"][0]["data"]
        data["image_figures"].extend([
            {"figure_number": 5, "image_target_ref": ref("p10-white", "SCENE-1-EMPTY"),
             "state": "active"},
            {"figure_number": 6, "image_target_ref": ref("p10-white", "SCENE-1-BLOCK"),
             "state": "active"},
        ])
        data["white_block_checks"] = [{"scene_id": "SC000001", "trigger_codes": ["WB07"],
                                       "required": True, "evidence_locator": "INV"}]
        data["category_counts"]["white-blocks"] = 1
    _mutate_pair(root, arts["p10-inventory"], mutate=update_inventory)

    def update_board(obj):
        data = obj["records"][0]["data"]
        data["entry_state"] = entry
        data["exit_state"] = entry
        data["white_block_check"] = {"trigger_codes": ["WB07"], "required": True,
                                      "evidence_locator": "BOARD"}
    _mutate_pair(root, arts["p11-board"], mutate=update_board,
                 md_text=(root / arts["p11-board"]["path"]).read_text(encoding="utf-8").replace(
                     "同轴对话未触发", "按用户指定，图5空场与图6入口站位"))

    def update_plan(obj):
        obj["records"][0]["data"]["reference_plan"].append({
            "logical_id": "WHITE-ENTRY", "ref": ref("p10-white", "SCENE-1-BLOCK"),
            "representation": "初始站位白模", "media_type": "image", "necessity": "required",
            "roles": [{"target": "geometry", "controls": ["几何", "站位"],
                       "excludes": ["材质", "外貌"]}],
            "excluded_roles": ["材质", "外貌"], "status": "planned", "figure_number": 6,
        })
    _mutate_pair(root, arts["p12-wiring"], mutate=update_plan)
    wiring_md = (root / arts["p12-wiring"]["path"]).read_text(encoding="utf-8")
    wiring_md += ("| 图6 | 渡口茶棚初始站位白模 | 图 | white-blocks.md 图6 | "
                  "几何、空间、初始站位 | 材质、外貌、服装、光影、动态 | 待制作 | 未挂载 |\n")
    (root / arts["p12-wiring"]["path"]).write_text(wiring_md, encoding="utf-8", newline="\n")
    wiring_json = root / arts["p12-wiring"]["record_path"]
    wiring_obj = json.loads(wiring_json.read_text(encoding="utf-8"))
    wiring_obj["document"]["sha256"] = digest_text(wiring_md)
    wiring_json.write_text(json.dumps(wiring_obj, ensure_ascii=False, indent=2) + "\n",
                           encoding="utf-8", newline="\n")
    arts["p12-wiring"]["sha256"] = digest_text(wiring_md)
    arts["p12-wiring"]["record_sha256"] = digest_text(wiring_json.read_text(encoding="utf-8"))

    prompt = video_body()
    assert prompt in (root / arts["p12-video"]["path"]).read_text(encoding="utf-8")
    new_prompt = prompt.replace(
        "账簿在桌面中央。\n时段光影",
        "账簿在桌面中央。渡口茶棚初始站位白模参考 @图片6，仅控制建筑几何及本段初始站位。\n时段光影", 1)
    new_prompt = new_prompt.replace(LOCK_LIN + "\n", LOCK_LIN + "@图片6 白模中对应青色人偶。\n", 1)
    new_prompt = new_prompt.replace(LOCK_ZHOU + "\n", LOCK_ZHOU + "@图片6 白模中对应灰褐色人偶。\n", 1)
    new_prompt = new_prompt.replace(
        "虚构雨声或特效。",
        "虚构雨声或特效。禁止灰白素模、人偶色块、沙盘剖面、分屏或串位泄漏到最终画面。", 1)
    video_md = (root / arts["p12-video"]["path"]).read_text(encoding="utf-8").replace(prompt, new_prompt, 1)

    def update_video(obj):
        for record in obj["records"]:
            if record["kind"] == "generation_segment":
                record["data"]["white_block_checks"] = [{
                    "scene_id": "SC000001", "entry_span_id": "SP1",
                    "trigger_codes": ["WB07"], "required": True,
                    "entry_white_ref": ref("p10-white", "SCENE-1-BLOCK")}]
    _mutate_pair(root, arts["p12-video"], mutate=update_video, md_text=video_md)
    bind_fixture(root, state)

    (root / "production-state.json").write_text(
        json.dumps(state, ensure_ascii=False), encoding="utf-8", newline="\n")
    return state


class WhiteBlockContractTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.state = build_white(self.root)
        self.config = self.root / "production-project.json"

    def compile_video(self, expected=0):
        proc = run_cli("compile", "video", "--config", self.config, "--workline", WL,
                       "--artifact", "p12-video", "--record", "SEG000001")
        self.assertEqual(proc.returncode, expected, proc.stdout + proc.stderr)
        return json.loads(proc.stdout)

    def artifact(self, aid):
        return next(a for a in self.state["artifacts"] if a["artifact_id"] == aid)

    def edit_prompt(self, old, new):
        prompt = self.compile_video()["result"]["prompt"]
        self.assertIn(old, prompt)
        art = self.artifact("p12-video")
        md = (self.root / art["path"]).read_text(encoding="utf-8")
        self.rewrite("p12-video", md_text=md.replace(prompt, prompt.replace(old, new, 1), 1))

    def rewrite(self, aid, *, md_text=None, mutate=None):
        art = self.artifact(aid)
        _mutate_pair(self.root, art, mutate=mutate, md_text=md_text)
        if aid == "p12-video" and md_text is not None:
            bind_fixture(self.root, self.state)
        (self.root / "production-state.json").write_text(
            json.dumps(self.state, ensure_ascii=False), encoding="utf-8", newline="\n")

    def paired_text(self, aid):
        return (self.root / self.artifact(aid)["path"]).read_text(encoding="utf-8")

    def test_planned_and_mounted_slots_do_not_change_figure_six(self):
        def set_mount(**fields):
            def update(obj):
                plan = obj["records"][0]["data"]["reference_plan"]
                item = next(i for i in plan if i["logical_id"] == "WHITE-ENTRY")
                item.update(fields)
            self.rewrite("p12-wiring", mutate=update)

        planned = self.compile_video()["result"]["prompt"]
        self.assertIn("@图片6", planned)
        set_mount(actual_slot="slot-2")
        self.assertEqual(self.compile_video(1)["diagnostics"][0]["code"], "UNVERIFIED_MOUNT_CLAIM")
        set_mount(status="mounted")
        self.assertEqual(self.compile_video(1)["diagnostics"][0]["code"], "MOUNT_EVIDENCE_REQUIRED")
        set_mount(mount_evidence="fixture:slot-2")
        text = self.paired_text("p12-wiring").replace("动态 | 待制作 | 未挂载 |", "动态 | 已挂载 | slot-3 |")
        self.rewrite("p12-wiring", md_text=text)
        self.assertEqual(self.compile_video(1)["diagnostics"][0]["code"], "P12_WIRING_BINDING_MISMATCH")
        text = text.replace("slot-3", "@图片2")
        def bind(obj):
            register_image(self.root, obj["records"][0]["data"], 6, "@图片2")
        self.rewrite("p12-wiring", md_text=text, mutate=bind)
        self.assertEqual(self.compile_video()["result"]["prompt"], planned)

    def test_white_binding_faults_recover_the_same_segment_and_figures(self):
        baseline = self.compile_video()["result"]
        path = self.root / self.artifact("p10-white")["record_path"]
        original = json.loads(path.read_text(encoding="utf-8"))["records"]
        for field, bad, code in (
            ("location_anchors", ["西窗", "西窗"], "INVALID_WHITE_BLOCK"),
            ("marker_color", "灰褐色", "WHITE_BLOCK_COLOR_COLLISION"),
            ("identity_ref", ref("p10-protagonists", "CHAR-2"), "INVALID_WHITE_BLOCK"),
            ("pose", "站姿", "WHITE_BLOCK_ENTRY_STATE_MISMATCH"),
        ):
            with self.subTest(field=field):
                def damage(obj):
                    obj["records"][1]["data"]["white_block"]["occupants"][0][field] = bad
                self.rewrite("p10-white", mutate=damage)
                self.assertEqual(self.compile_video(1)["diagnostics"][0]["code"], code)
                self.rewrite("p10-white", mutate=lambda obj: obj.update(records=original))
                restored = self.compile_video()["result"]
                self.assertEqual(restored["prompt"], baseline["prompt"])
                self.assertEqual(restored["p12_contract"], baseline["p12_contract"])

    def test_wb06_handoff_invalidates_old_target_only_after_event(self):
        from production_records import require_matching_white, white_state_at
        from production_state import Error

        path = self.root / self.artifact("p10-white")["record_path"]
        empty, standing = [r["data"] for r in json.loads(path.read_text(encoding="utf-8"))["records"]]
        white = standing["white_block"]
        prop = white["prop_positions"][0]
        first, second = white["occupants"]
        prop["holder_ref"] = first["identity_ref"]
        prop["position"] = "手中"
        first["held_prop_refs"] = [prop["prop_ref"]]
        entry = {k: deepcopy(white[k]) for k in ("scene_ref", "geometry_anchors", "occupants", "prop_positions")}
        for actor in entry["occupants"]:
            del actor["marker_color"]
        require_matching_white(dict(entry, occupants=[], prop_positions=[]), empty)
        board = {"entry_state": entry, "ordered_shots": [
            {"shot_id": shot, "phase_ids": []} for shot in ("wide", "reverse", "after")],
            "state_events": []}
        for order, (subject, field, before, after) in enumerate([
            (prop["prop_ref"], "holder_ref", first["identity_ref"], second["identity_ref"]),
            (first["identity_ref"], "held_prop_refs", [prop["prop_ref"]], []),
            (second["identity_ref"], "held_prop_refs", [], [prop["prop_ref"]]),
        ]):
            board["state_events"].append({
                "shot_or_phase_ref": {"kind": "shot", "id": "reverse"}, "story_order": order,
                "instance_ref": subject["record_id"], "changes": {field: {"from": before, "to": after}}})

        def state(shot):
            return white_state_at(board, {"shot_ref": shot, "source_interval": {"start_ms": 0}})

        for shot in ("wide", "reverse"):
            require_matching_white(state(shot), standing)
        changed = state("after")
        self.assertEqual(changed["prop_positions"][0]["holder_ref"], second["identity_ref"])
        with self.assertRaises(Error) as error:
            require_matching_white(changed, standing)
        self.assertEqual(error.exception.code, "WHITE_BLOCK_ENTRY_STATE_MISMATCH")
        require_matching_white(state("wide"), standing)

        # Only an independently bound successor can serve the later phase.
        successor = deepcopy(standing)
        successor["white_block"]["state_key"] = "after-transfer"
        successor["white_block"]["prop_positions"] = deepcopy(changed["prop_positions"])
        for occupant, current in zip(successor["white_block"]["occupants"], changed["occupants"]):
            occupant["held_prop_refs"] = deepcopy(current["held_prop_refs"])
        require_matching_white(changed, successor)
        with self.assertRaises(Error) as prior:
            require_matching_white(state("reverse"), successor)
        self.assertEqual(prior.exception.code, "WHITE_BLOCK_ENTRY_STATE_MISMATCH")
        require_matching_white(state("reverse"), standing)

    def assert_white_route(self, code, owner, method):
        diag = self.compile_video(expected=1)["diagnostics"][0]
        self.assertEqual(diag["code"], code)
        self.assertEqual(diag["status"], "FAIL")
        self.assertEqual(diag["responsible_owner"], owner)
        self.assertIn(method, diag["required_method"])
        self.assertNotIn("RUNTIME-DIAG-", diag["gate_id"])

    def test_missing_required_white_delivery_routes_to_p10(self):
        from production_gate_contract import enrich_envelope
        from production_records import validate_state_pairs
        from production_state import Error

        def remove_targets(obj):
            data = obj["records"][0]["data"]
            data["category_counts"]["white-blocks"] = 0
            data["image_figures"] = data["image_figures"][:-2]

        self.state["artifacts"].remove(self.artifact("p10-white"))
        self.rewrite("p10-inventory", mutate=remove_targets)
        next(p for p in self.state["phases"] if p["phase"] == "P10")["lifecycle"] = "ready_for_review"
        with self.assertRaises(Error) as failure:
            validate_state_pairs(self.root, self.state["artifacts"], self.state)
        self.assertEqual(failure.exception.code, "WHITE_BLOCK_REQUIRED")
        diag = enrich_envelope([{"code": failure.exception.code}])[0]
        self.assertEqual(diag["responsible_owner"], "visual-asset-prompt-design")
        self.assertIn("N2D-P10-T04", diag["required_method"])

    def test_wb06_supplement_and_resume_original_segment(self):
        def change_entry(obj):
            board = obj["records"][0]["data"]
            board["white_block_check"]["trigger_codes"] = ["WB06"]
            for key in ("entry_state", "exit_state"):
                board[key]["prop_positions"][0]["position"] = "中央木桌东侧"

        self.rewrite("p11-board", mutate=change_entry)
        self.assert_white_route("WHITE_BLOCK_TRIGGER_LOST", "shot-prompt-design", "trigger_codes")

        def update_segment(obj, target):
            segment = next(r["data"] for r in obj["records"] if r["kind"] == "generation_segment")
            segment["white_block_checks"][0].update(trigger_codes=["WB06"], entry_white_ref=target)

        self.rewrite("p12-video", mutate=lambda obj: update_segment(obj, ref("p10-white", "SCENE-1-BLOCK")))
        self.assert_white_route("WHITE_BLOCK_ENTRY_STATE_MISMATCH", "storyboard-development", "N2D-P10-T04")
        new_ref = ref("p10-white", "SCENE-1-EAST")
        heading = "图7｜渡口茶棚｜初始站位白模"

        def add_target(obj):
            target = deepcopy(obj["records"][-1])
            target["id"] = new_ref["record_id"]
            target["locator"]["heading"] = heading
            block = target["data"]["white_block"]
            block["state_key"] = "entry-east"
            block["prop_positions"][0]["position"] = "中央木桌东侧"
            obj["records"].append(target)

        def register(obj):
            inventory = obj["records"][0]["data"]
            inventory["white_block_checks"][0]["trigger_codes"] = ["WB06"]
            inventory["image_figures"].append({"figure_number": 7, "image_target_ref": new_ref, "state": "active"})

        old = self.paired_text("p10-white")
        self.rewrite("p10-white", mutate=add_target, md_text=old + f"\n## {heading}\n\n账簿在中央木桌东侧。\n")
        self.rewrite("p10-inventory", mutate=register,
                     md_text=self.paired_text("p10-inventory") + "\n图7｜渡口茶棚｜初始站位白模\n")
        video = self.paired_text("p12-video").replace("@图片6", "@图片7").replace("账簿在桌面中央", "账簿在中央木桌东侧")
        self.rewrite("p12-video", mutate=lambda obj: update_segment(obj, new_ref), md_text=video)
        self.assert_white_route("WHITE_BLOCK_WIRING_MISSING", "shot-prompt-design", "reference_plan")

        def rewire(obj):
            item = next(i for i in obj["records"][0]["data"]["reference_plan"] if i["logical_id"] == "WHITE-ENTRY")
            item.update(ref=new_ref, figure_number=7)

        self.rewrite("p12-wiring", mutate=rewire, md_text=self.paired_text("p12-wiring").replace("图6", "图7"))
        result = self.compile_video()["result"]
        self.assertEqual(result["p12_contract"]["figure_numbers"], [1, 2, 3, 4, 7])
        self.assertIn("@图片7", result["prompt"])
        self.assertNotIn("@图片6", result["prompt"])
        self.assertTrue(self.paired_text("p10-white").startswith(old))
        self.assertEqual(result["p12_contract"]["previs"], {"pages": 1, "cells": 2})
        self.assertEqual(self.paired_text("p12-previs"), previs_md())

    def test_white_block_entry_compiles_with_stable_figure_and_color_binding(self):
        out = self.compile_video()["result"]
        self.assertEqual(out["p12_contract"]["status"], "OK")
        self.assertEqual(out["p12_contract"]["figure_numbers"], [1, 2, 3, 4, 6])
        self.assertIn("渡口茶棚初始站位白模参考 @图片6，仅控制建筑几何及本段初始站位", out["prompt"])
        self.assertIn("@图片6 白模中对应青色人偶", out["prompt"])
        self.assertIn("@图片6 白模中对应灰褐色人偶", out["prompt"])

    def test_role_claim_must_bind_the_entry_and_recover_on_both_paths(self):
        from production_compile import compile_registered
        baseline = self.compile_video()["result"]
        original = self.paired_text("p12-video")
        claim = "@图片6 白模中对应青色人偶"
        for replacement in (
            "@图片1 白模中对应青色人偶", "青色人偶", "青色", "白模中对应青色人偶",
            "@图片2 白模中对应青色人偶", "@图片6 白模中对应灰褐色人偶，禁止青色人偶",
            "@图片6 白模中对应灰褐色人偶，不是青色人偶", "@图片6 不对应青色人偶", "@图片6 未对应青色人偶",
            "@图片6 白模中对应浅青色人偶", "@图片6 白模中对应青色衣服",
            "@图片6 白模。@图片1 对应青色人偶", "@图片6 对应灰褐色人偶。青色人偶",
        ):
            with self.subTest(replacement=replacement):
                self.rewrite("p12-video", md_text=original.replace(claim, replacement, 1))
                diag = self.compile_video(1)["diagnostics"][0]
                self.assertEqual(diag["code"], "P12_WHITE_BLOCK_COLOR_BINDING")
                self.assertEqual(diag["responsible_owner"], "shot-prompt-design")
                self.assertIn("SEG000001", diag["message"])
                self.assertIn("核心人物", diag["message"])
                with self.assertRaises(ConfigError) as caught:
                    compile_registered("video", self.config, WL, "p12-video", "SEG000001")
                self.assertEqual(caught.exception.code, diag["code"])
                self.rewrite("p12-video", md_text=original)
                restored, _ = compile_registered("video", self.config, WL, "p12-video", "SEG000001")
                self.assertEqual(restored["prompt"], baseline["prompt"])
                self.assertEqual(restored["p12_contract"], baseline["p12_contract"])

    def test_ambiguous_marker_is_located_and_not_approved(self):
        original = self.paired_text("p12-video")
        for text in ("@图片6 白模中可能对应青色人偶", "@图片6 对应青色或灰褐色人偶",
                     "@图片6 对应青色底座", "@图片6 青色人偶"):
            with self.subTest(text=text):
                self.rewrite("p12-video", md_text=original.replace("@图片6 白模中对应青色人偶", text, 1))
                diag = self.compile_video(1)["diagnostics"][0]
                self.assertEqual(diag["code"], "P12_WHITE_BLOCK_BINDING_UNASSESSED")
                self.assertEqual(diag["responsible_owner"], "shot-prompt-design")
                for part in ("SP1", "@图片6", "CHAR-1", "核心人物第1行", "未评"):
                    self.assertIn(part, diag["message"])

    def test_exact_figure_numbers_and_separate_entries(self):
        from production_video import _check_marker
        def check(line):
            _check_marker([line], {1}, 6, "青色", "SP1", "林晚", {2})
        check("林晚 @图片1 原位替换 @图片6 西窗旁的青色坐姿人偶")
        check("林晚 @图片1。@图片6 中的青色人偶代表林晚")
        check("林晚 @图片1。@图片6 白模中对应青色人偶，面朝北门")
        for line in ("林晚 @图片1。周砚 @图片2。@图片6 对应青色人偶",
                     "林晚 @图片1。@图片6 中的青色人偶代表周砚",
                     "林晚 @图片10。@图片6 对应青色人偶", "林晚 @图片1。@图片60 对应青色人偶",
                     "林晚 @图片1。@图片6 对应灰褐色人偶。@图片7 对应青色人偶"):
            with self.subTest(line=line), self.assertRaises(ConfigError):
                check(line)

    def test_camera_change_reuses_entry_and_preserves_timed_walk(self):
        def camera(obj):
            shots = obj["records"][0]["data"]["ordered_shots"]
            shots[0]["camera"]["angle"] = "南侧略高俯视"

        self.rewrite("p11-board", mutate=camera)
        self.assertEqual(self.compile_video(1)["diagnostics"][0]["code"], "P12_SHOT_CAMERA_MISMATCH")
        self.rewrite("p12-video", md_text=self.paired_text("p12-video").replace("南侧略低平视", "南侧略高俯视"))
        self.rewrite("p12-previs", md_text=self.paired_text("p12-previs").replace("南侧略低固定", "南侧略高固定"))
        result = self.compile_video()["result"]
        self.assertIn("南侧略高俯视", result["prompt"])
        self.assertIn("周砚由门内侧走到桌边", result["prompt"])
        self.assertIn("@图片6 白模中对应青色人偶", result["prompt"])

    def test_entry_accepts_equivalent_claims_but_cannot_supply_motion(self):
        original = self.paired_text("p12-video")
        clause = "@图片6 白模中对应青色人偶"
        for replacement in ("原位替换 @图片6 西窗旁的青色坐姿人偶", "@图片6 中的青色人偶代表林晚"):
            self.rewrite("p12-video", md_text=original.replace(clause, replacement, 1))
            result = self.compile_video()["result"]
            self.assertIn(replacement, result["prompt"])
            self.assertEqual(result["p12_contract"]["figure_numbers"], [1, 2, 3, 4, 6])
        scope = "仅控制建筑几何及本段初始站位"
        self.rewrite("p12-video", md_text=original.replace(scope, scope + "，不控制机位或移动路线"))
        self.compile_video()
        self.rewrite("p12-video", md_text=original.replace(scope, scope + "及运动轨迹"))
        self.assertEqual(self.compile_video(1)["diagnostics"][0]["code"], "P12_WHITE_BLOCK_RESPONSIBILITY")
        self.rewrite("p12-video", md_text=original)
        wiring = self.paired_text("p12-wiring")
        self.rewrite("p12-wiring", md_text=wiring.replace("几何、空间、初始站位", "几何、初始站位、移动路线"))
        self.assertEqual(self.compile_video(1)["diagnostics"][0]["code"], "P12_WHITE_BLOCK_RESPONSIBILITY")

    def test_entry_claim_scope_and_recovery_on_both_paths(self):
        from production_compile import compile_registered
        original = self.paired_text("p12-video")
        baseline = self.compile_video()["result"]
        claim = "@图片6 白模中对应青色人偶"
        conflict = "P12_WHITE_BLOCK_RESPONSIBILITY"
        review = "P12_WHITE_BLOCK_BINDING_UNASSESSED"
        for suffix, error in (
            ("，不改变初始站位", None),
            ("，面朝北门，手中无物", None),
            ("，机位和移动路线不照此图执行", None),
            ("，不改变初始站位，运镜按分镜执行", None),
            ("，机位和移动路线照此图执行", conflict),
            ("。移动路径按该站位图执行", conflict),
            ("，不指定运镜，但行走轨迹取自此图", conflict),
            ("，面朝南门", review),
            ("，手持账簿", review),
        ):
            with self.subTest(suffix=suffix):
                self.rewrite("p12-video", md_text=original.replace(claim, claim + suffix, 1))
                if error:
                    diag = self.compile_video(1)["diagnostics"][0]
                    self.assertEqual(diag["code"], error)
                    for item in ("SEG000001", "SP1", "CHAR-1", "@图片6", "核心人物第1行"):
                        self.assertIn(item, diag["message"])
                    with self.assertRaises(ConfigError) as caught:
                        compile_registered("video", self.config, WL, "p12-video", "SEG000001")
                    self.assertEqual(caught.exception.code, error)
                else:
                    result = self.compile_video()["result"]
                    direct, _ = compile_registered("video", self.config, WL, "p12-video", "SEG000001")
                    self.assertIn(claim + suffix, result["prompt"])
                    self.assertEqual(result["prompt"], direct["prompt"])
                    self.assertIn("周砚由门内侧走到桌边", direct["prompt"])
                self.rewrite("p12-video", md_text=original)
                restored, _ = compile_registered("video", self.config, WL, "p12-video", "SEG000001")
                self.assertEqual(restored["prompt"], baseline["prompt"])
                self.assertEqual(restored["p12_contract"], baseline["p12_contract"])
        self.assertEqual(self.compile_video()["result"]["prompt"], baseline["prompt"])

    def test_registered_motion_plan_and_static_entry_are_independent(self):
        from production_compile import compile_registered
        # A planned camera sample for this scene, not an uploaded image or a receipt.
        def register(obj):
            plan = obj["records"][0]["data"]
            plan["reference_plan"].append({
                "logical_id": "CAMERA", "ref": ref("p10-scenes", "SCENE-1"),
                "representation": "渡口茶棚运镜样片", "media_type": "video", "necessity": "optional",
                "roles": [{"target": "camera", "controls": ["运镜"], "excludes": ["人物"]}],
                "excluded_roles": ["人物"], "status": "planned"})
            plan["reference_bindings"].append({
                "logical_id": "CAMERA", "segment_id": "SEG000001", "local_token": "@视频1", "order": 0})

        wiring = self.paired_text("p12-wiring") + (
            "| CAMERA | 渡口茶棚运镜样片 | 视频 | 渡口茶棚 | 运镜 | 人物 | 待制作 | 未挂载 |\n")
        self.rewrite("p12-wiring", mutate=register, md_text=wiring)
        claim = "@图片6 白模中对应青色人偶"
        md = self.paired_text("p12-video").replace(claim, claim + "，运镜参考 @视频1", 1)
        self.rewrite("p12-video", md_text=md)
        baseline = self.compile_video()["result"]
        self.assertIn(claim + "，运镜参考 @视频1", baseline["prompt"])
        self.assertEqual(baseline["p12_contract"]["figure_numbers"], [1, 2, 3, 4, 6])
        for wrong in ("运镜参考 @视频10", "机位照此图，运镜参考 @视频1"):
            self.rewrite("p12-video", md_text=md.replace("运镜参考 @视频1", wrong))
            self.assertEqual(self.compile_video(1)["diagnostics"][0]["code"], "P12_WHITE_BLOCK_RESPONSIBILITY")
        self.rewrite("p12-video", md_text=md)

        def controls(name):
            def update(obj):
                role = obj["records"][0]["data"]["reference_plan"][-1]["roles"][0]
                role.update(target=name, controls=[name])
            self.rewrite("p12-wiring", mutate=update, md_text=wiring.replace("| 运镜 |", f"| {name} |"))

        controls("服装")
        self.assertEqual(self.compile_video(1)["diagnostics"][0]["code"], "P12_WHITE_BLOCK_RESPONSIBILITY")
        controls("运镜")
        restored, _ = compile_registered("video", self.config, WL, "p12-video", "SEG000001")
        self.assertEqual(restored["prompt"], baseline["prompt"])

    def test_separate_motion_source_does_not_change_actor_binding(self):
        from production_video import _check_marker
        def check(suffix):
            line = "林晚 @图片1。@图片6 白模中对应青色人偶" + suffix
            _check_marker([line], {1}, 6, "青色", "SP1", "林晚", {2}, video_tokens={"@视频1"})
        check("，运镜参考 @视频1")
        check("。沿用 @视频1 的运镜")
        with self.assertRaises(ConfigError):
            check("，运镜参考 @视频10")
        with self.assertRaises(ConfigError):
            check("，机位按此图，运镜参考 @视频1")

    def test_static_controls_do_not_absorb_separate_motion_reference(self):
        from production_video import _claims_motion
        entry = "渡口茶棚初始站位白模参考 @图片6，仅控制建筑几何及本段初始站位"
        tokens = {"@视频1"}
        self.assertFalse(_claims_motion(entry + "，运镜参考 @视频1", tokens))
        self.assertFalse(_claims_motion("沿用 @视频1 的运镜，" + entry, tokens))
        self.assertTrue(_claims_motion(entry + "及运镜，动作参考 @视频1", tokens))
        self.assertTrue(_claims_motion(entry + "，运镜参考 @视频10", tokens))
        self.assertTrue(_claims_motion("初始站位、运镜参考 @视频1"))

    def test_unregistered_required_entry_cannot_prove_identity(self):
        from test_n2d_p12_integration import segment_payload
        from production_video import compile_video, validate_video
        data = segment_payload()
        compile_video(data)
        data["segment"]["white_block_checks"][0].update(required=True, trigger_codes=["WB07"])
        with self.assertRaises(ConfigError) as caught:
            compile_video(data)
        self.assertEqual(caught.exception.code, "P12_WHITE_BLOCK_BINDING_UNASSESSED")
        self.assertIn(caught.exception.code, [diag["code"] for diag in validate_video(data)["diagnostics"]])

    def test_review_task_assembles_binding_methods_and_examples(self):
        from production_resources import task
        context = dict(model_adapter="seedance25", model_capacity=True, segment_boundaries=True,
                       reference_mapping=True, seven_section_body=True, cross_segment_continuity=True,
                       audio_dialogue_sync=True)
        path = self.root / "context.json"
        path.write_text(json.dumps(context), encoding="utf-8")
        key = "N2D-P12-T04"
        direct = task(key, context=context)
        result = run_cli("task", key, "--context", path)
        self.assertEqual(result.returncode, 0, result.stderr + result.stdout[:400])
        self.assertEqual(json.loads(result.stdout)["result"]["resources"], direct["resources"])
        methods = {item["anchor"]: item["content"] for item in direct["resources"]}
        mapping = methods["N2D-P12-M03"]
        for fact in ("静态白模站位图", "初始位置", "朝向", "遮挡", "entry_white_ref", "identity_ref"):
            self.assertIn(fact, mapping)
        self.assertRegex(
            methods["N2D-P12-M05"],
            r"逐入口逐人.*同一行肯定(?=[^。]*角色名)(?=[^。]*身份图)(?=[^。]*站位图)"
            r"[^。]*颜色与载体[^。]*不跨行拼接.*融合图[^。]*同一句(?=[^。]*原位替换)"
            r"(?=[^。]*双地标)(?=[^。]*载体)[^。]*姿态",
        )
        self.assertIn("按新机位重算", methods["N2D-P12-M06"])
        self.assertIn("图1 不等于图10", methods["N2D-P12-M08"])

    def test_swapped_white_block_colors_are_rejected(self):
        prompt = self.compile_video()["result"]["prompt"]
        swapped = (prompt.replace("@图片6 白模中对应青色人偶", "白模图6中对应暂代色")
                   .replace("@图片6 白模中对应灰褐色人偶", "@图片6 白模中对应青色人偶")
                   .replace("白模图6中对应暂代色", "@图片6 白模中对应灰褐色人偶"))
        art = self.artifact("p12-video")
        md = (self.root / art["path"]).read_text(encoding="utf-8")
        self.rewrite("p12-video", md_text=md.replace(prompt, swapped, 1))
        out = self.compile_video(expected=1)
        self.assertEqual(out["diagnostics"][0]["code"], "P12_WHITE_BLOCK_COLOR_BINDING")

    def test_white_block_anchor_without_geometry_responsibility_is_rejected(self):
        self.edit_prompt("@图片6，仅控制建筑几何及本段初始站位", "@图片6，供参考")
        out = self.compile_video(expected=1)
        self.assertEqual(out["diagnostics"][0]["code"], "P12_WHITE_BLOCK_RESPONSIBILITY")

    def test_white_block_hard_trigger_missing_entry_is_rejected(self):
        baseline = self.compile_video()["result"]["prompt"]

        def point_to(target):
            def update(obj):
                segment = next(r["data"] for r in obj["records"] if r["kind"] == "generation_segment")
                segment["white_block_checks"][0]["entry_white_ref"] = ref("p10-white", target)
            self.rewrite("p12-video", mutate=update)

        point_to("SCENE-1-EMPTY")
        self.assert_white_route("WHITE_BLOCK_ENTRY_TYPE_MISMATCH", "shot-prompt-design", "entry_white_ref")
        point_to("SCENE-1-BLOCK")
        self.assertEqual(self.compile_video()["result"]["prompt"], baseline)

    def test_white_block_wrong_entry_state_is_rejected(self):
        baseline = self.compile_video()["result"]["prompt"]

        def set_position(anchors):
            def update(obj):
                obj["records"][0]["data"]["entry_state"]["occupants"][0]["location_anchors"] = anchors
            self.rewrite("p11-board", mutate=update)

        set_position(["中央木桌", "北侧门"])
        self.assert_white_route("WHITE_BLOCK_ENTRY_STATE_MISMATCH", "storyboard-development", "N2D-P11-M07")
        set_position(["中央木桌", "西窗"])
        self.assertEqual(self.compile_video()["result"]["prompt"], baseline)



if __name__ == "__main__":
    unittest.main()
