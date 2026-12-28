import hashlib
from copy import deepcopy
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

from pathlib import Path as _Path
import sys as _sys
_sys.path.insert(0, str(_Path(__file__).resolve().parents[1] / ".agents/skills/storyboard-director/scripts"))
import production  # Register production specialist modules.
from production_project import records
from test_production_layout_v2 import pair, rec, CATEGORIES
from production_video import (compile_video, validate_segment, validate_segment_sources,
                              SECTIONS, parse_prompt_sections, parse_timeline_section,
                              collect_prompt_anchors, render_section)


def ref(artifact_id, revision, record_id, workline="line-a", project="demo"):
    return {"scope": {"project": project, "workline": workline},
            "artifact_id": artifact_id, "revision": revision, "record_id": record_id}




def _rec_at(ident, kind, heading, block, data):
    return {"id": ident, "kind": kind, "locator": {"heading": heading, "block": block},
            "uses": [], "data": data}


_OUTPUT_FOLDERS = {"P10": "P10-assets", "P11": "P11-storyboards", "P12": "P12-video-prompts",
                   "P13": "P13-audio-prompts", "P14": "P14-delivery"}


def with_intents(text, segments):
    lines = [line for line in text.splitlines(True) if not line.startswith(("段意图 ", "段落镜 "))]
    for seg in segments:
        items = seg["intents"].items()
        title = "段意图 " + seg["id"] + "".join(f"｜{k}：{v['reason']}" for k,v in items)
        footer = "段落镜 " + seg["id"] + "".join(f"｜{k}：{v['shot_ref']}·{v['field']}" for k,v in items)
        lines.insert(next(i for i,t in enumerate(lines) if t.startswith("## SC") and "-SH" in t), title+"\n")
        lines.insert(next(i for i,t in enumerate(lines) if t.startswith("场出口与衔接")), footer+"\n")
    return "".join(lines)


def _write_pair(root, phase, kind, artifact, filename, records, md_text, revision="r1", wl="line-a"):
    """Write a paired I02 MD/JSON artifact at the fixed layout (LF bytes on Windows).
    """
    import hashlib as _hashlib
    md = "%s/%s/%s" % (_OUTPUT_FOLDERS[phase], wl, filename)
    record_path = "records/%s/%s/%s.json" % (wl, phase, filename[:-3])
    md_path, json_path = root / md, root / record_path
    md_path.parent.mkdir(parents=True, exist_ok=True)
    json_path.parent.mkdir(parents=True, exist_ok=True)
    if kind == "storyboard" and records[0]["data"].get("segment_plan"):
        md_text = with_intents(md_text, records[0]["data"]["segment_plan"])
    if "权威源" not in md_text:
        from test_production_layout_v2 import authority
        md_text = "> 权威源：" + authority(kind, str(md_path), records) + "\n" + _P12_TEST_HEADER.split("\n", 1)[1] + md_text
    md_path.write_text(md_text, encoding="utf-8", newline="\n")
    obj = {"schema_version": 2, "artifact_id": artifact, "workline": wl, "phase": phase,
           "kind": kind, "revision": revision,
           "document": {"path": md, "sha256": _hashlib.sha256(md_path.read_bytes()).hexdigest()},
           "records": records}
    text = json.dumps(obj, ensure_ascii=False, indent=2) + "\n"
    json_path.write_text(text, encoding="utf-8", newline="\n")
    return {"artifact_id": artifact, "phase_anchor": "N2D-" + phase, "path": md,
            "record_path": record_path, "kind": kind, "revision": revision, "workline": wl,
            "sha256": _hashlib.sha256(md_path.read_bytes()).hexdigest(),
            "record_sha256": _hashlib.sha256(json_path.read_bytes()).hexdigest()}


_P12_TEST_HEADER = (
    "> 权威源：shot-prompt-design / N2D-P12-T05 → `shot-prompt-design/references/video-prompt-template.md` §N2D-P12-M05\n"
    "> 输入来源：storyboard-development SC000001 revision r1；P10 已确认风格与资产\n"
    "> 资产引用：图1 渡口茶棚；图2 林晚；图3 周砚；图4 油纸账簿\n> 类型信息：批次/场次范围 剧本版本 取用规则 已有资产复用边界 选型 转译 已选卡 版本 适用媒介 确认来源 例外 模板 方法 设计 继承 母版 变体 参考 状态 WB 触发依据 入口状态 不继承 DIR CAM BLOCK ACT EDIT REAL MARTIAL FANTASY 导演 摄影 调度 表演 剪辑 动作 类型 用途 验证 不能验证 盲区 投喂 被审 对象 判据 证据 结论 责任 复验 生成段 场 镜 相位 模型 画幅 模式 UNIT inventory 上游 范围 不进入 说话身份 覆盖 风格 音频 N2D-P13-T01 N2D-P13-M01 生成声 后期 切点 音乐 听审 冻结 机械 专业 媒体 未决事项\n\n"
)

def _prompt_from_sections(data):
    return "\n\n".join(
        "【%s】\n%s" % (name, render_section(data["sections"][name], name, data["segment"], []).strip())
        for name in SECTIONS)


def _wiring_markdown(prompt, references):
    anchors = collect_prompt_anchors(parse_prompt_sections(prompt))
    name_by_figure = {}
    for anchor in anchors:
        for figure in anchor["figures"]:
            name_by_figure.setdefault(figure, anchor.get("display_name") or anchor["name"])
    rows = []
    for item in references:
        if item.get("media_type") != "image":
            continue
        figure = item["figure_number"]
        name = name_by_figure.get(figure, "素材%d" % figure) + "参考"
        rows.append("| 图%d | %s | 图 | 测试夹具 图%d | 身份与造型 | 剧情光影与动作 | 待制作 | 未挂载 |"
                    % (figure, name, figure))
    return ("## SEG000001｜素材接线\n\n"
            "| 稳定参考号 | 素材中文名称 | 种类 | 实际来源/目标标题 | 只控制什么 | 不控制什么 | 状态 | 实际平台绑定 |\n"
            "|---|---|---|---|---|---|---|---|\n" + "\n".join(rows) + "\n")


def _previs_artifact(root, prompt, style_ref, shot_map, revision="segment-r1"):
    sections = parse_prompt_sections(prompt)
    timeline = parse_timeline_section(sections["时间轴分镜"])
    panels, cells = [], []
    for index, line in enumerate(timeline):
        panels.append({"panel_number": index + 1, "local_shot_number": index + 1,
                       "shot_ref": shot_map[index]["shot_ref"], "shot_size": line["size"],
                       "page_number": index // 12 + 1})
        cells.append("第%d格：〔镜%d %s〕主体位置：甲在木桌旁；朝向：侧身朝桌；视线：看向杯沿；动作：把杯放向桌面；机位：平视固定；光源：侧窗柔光。" % (index + 1, index + 1, line["size"]))
    fence = chr(96) * 3
    block = "生成一张%s格人工预演故事板，恰好%d格。\n%s\n格内不渲染文字、镜号或水印。\n" % (
        "一" if len(panels) == 1 else "多", len(panels), "\n".join(cells))
    md = ("## SEG000001｜预演\n\n本段要验什么：杯与手的关系。\n风险提示：镜1杯沿可能被挡。\n预演提示词：\n"
          "### SEG000001｜第01页\n\n" + fence + "text\n" + block + fence + "\n看图先查三点：镜1杯在桌上，悬空即错；镜1手在杯旁，穿杯即错；镜1光从侧面来，逆转即错。\n")
    record = _rec_at("PREVIS-SEG000001", "previs_prompt", "SEG000001｜预演", 0,
                     {"segment_ref": ref("p12-segments", revision, "SEG000001"),
                      "feed_sha256": hashlib.sha256(prompt.strip().encode()).hexdigest(),
                      "panels": panels, "style_ref": style_ref})
    return _write_pair(root, "P12", "previs_prompt", "p12-previs", "SC000001-previs.md",
                       [record], md, revision="previs-r1")


def cup_plan(bounds):
    key = "SC000001-SH0001"
    def link(field, excerpt, reason):
        return dict(shot_ref=key, field=field, excerpt=excerpt, reason=reason)
    return [dict(id=f"SEG{i:06}", order=i, revision="story-r2", strategy="连续动作",
                 cut="手指离杯后保持", handoff="保持杯位置与向窗视线", entry=f"杯位{a}", exit=f"杯位{b}",
                 spans=[dict(shot_ref=key,start_ms=a,end_ms=b,phase_refs=["PHASE-001"],handoff="轴内维持视线")],
                 intents={"视角":link("叙事任务","迟疑","从动作感受犹豫"),
                          "轴线":link("调度","面向西窗","以西窗定轴"),
                          "核心动机":link("摄影","固定观察","手与目光同框"),
                          "声画节奏":link("声音","轻叩","强调落杯"),
                          "段缝":link("剪辑","保持","留出判断时间")})
            for i,(a,b) in enumerate(zip(bounds,bounds[1:]),1)]


def storyboard_payload():
    return {
        "id": "BOARD-001", "kind": "storyboard", "schema_version": 1,
        "scope": {"project": "demo", "workline": "line-a"},
        "scenes": [{"id": "SC000001"}],
        "beats": [{"id": "BEAT-001", "scene_ref": "SC000001",
                   "script_refs": ["script:scene:001"], "narrative_function": "advance"}],
        "actions": [],
        "shots": [{"id": "SC000001-SH0001", "scene_ref": "SC000001", "beat_refs": ["BEAT-001"],
                   "edit_order": 1, "camera": {"world_direction": "toward-door",
                   "screen_left_right": "subject-on-screen-left", "distance": None},
                   "state_event_refs": []}],
        "phases": [{"id": "PHASE-001", "shot_refs": ["SC000001-SH0001"]}],
        "instances": [], "state_events": [], "panels": []
    }


def segment_payload(model="happywan"):
    return {
        "id": "SEG000001", "kind": "generation_segment", "schema_version": 1,
        "scope": {"project": "demo", "workline": "line-a"},
        "source_versions": {"storyboard": "story-r2"},
        "segment": {
            "id": "SEG000001", "plan_revision":"story-r2",
            "model_key": model,
            "planned_generation_duration_ms": 6000,
            "entry_state_ref": ref("p11-storyboard", "story-r2", "BOARD-001"),
            "exit_state_ref": ref("p11-storyboard", "story-r2", "BOARD-001"),
            "reference_plan_ref": ref("p12-reference-plan", "plan-r1", "REFPLAN-001"),
            "ordered_spans": [{
                "shot_ref": "SC000001-SH0001", "source_domain": "shot:SC000001-SH0001",
                "source_interval": {"domain": "shot:SC000001-SH0001", "start_ms": 0, "end_ms": 6000},
                "local_interval": {"domain": "segment", "start_ms": 0, "end_ms": 6000},
                "phase_refs": ["PHASE-001"]
            }],
            "reference_plan": [{
                "logical_id": "CHAR-A", "ref": ref("p10-assets", "asset-r1", "CHAR-001"),
                "representation": "portrait-front", "media_type": "image",
                "necessity": "required", "figure_number": 1, "excluded_roles": ["pose"],
                "roles": [{"target": "identity", "controls": ["face"], "excludes": ["pose"]}],
                "status": "planned"
            }],
            "reference_bindings": [{
                "segment_id": "SEG000001", "logical_id": "CHAR-A", "local_token": "@图1", "order": 0
            }],
            "sound_refs": [],
            "style_ref": ref("p10-style", "r1", "STYLE-FIXTURE"),
            "voice_refs": [],
            "shot_map": [{
                "local_shot_number": 1, "shot_ref": "SC000001-SH0001",
                "local_interval": {"domain": "segment", "start_ms": 0, "end_ms": 6000},
                "phase_refs": ["PHASE-001"], "professional_refs": []
            }],
            "white_block_checks": [{"scene_id": "SC000001", "entry_span_id": "SP1",
                                    "trigger_codes": [], "required": False, "entry_white_ref": None}]
        },
        "sections": {
            "画幅风格": "9:16真人写实，低饱和自然光，model=" + ("seedance-2.5" if model == "seedance25" else model) + "。",
            "STYLE｜视觉风格 · 全片锁死": (
                "成像与形体：真人摄影，成年人物自然比例，肤色与发丝细节真实。\n"
                "影调：午后柔和自然光，暗部保有层次。\n"
                "色彩：低饱和暖灰与木色。\n"
                "空气介质：清晰干净的室内空气。\n"
                "光学与构图：中景与近景自然衔接，浅景深。\n"
                "材质：旧木、棉麻和纸张纹理真实。\n"
                "特效语言：日常真实物理，无额外超自然特效。\n"
                "视觉例外：室内人物保留自然肤色与真实空间。"
            ),
            "场景资产": (
                "甲的外貌与当前造型参考 @图片1；木桌与长凳保持原位。\n"
                "时段光影：主光从西窗斜入 · 柔和散射自然光 · 暖白偏中性 · 午后真实窗光 · 东墙木地反射补光。"
            ),
            "核心人物": "甲的面貌与造型参考 @图片1；神情克制。",
            "PERFORMANCE｜表演与动作 · 全片锁死": (
                "表演幅度与细节：克制观察，抬眼与手指轻收呈现反应。\n"
                "动作动势与物理反馈：自然步幅、重心转换与布料轻微反馈。\n"
                "节奏与运动表现：自然停顿，短句清楚。\n"
                "摄影与表演配合：固定观察让眼神和手势可读。"
            ),
            "站位声明": "@甲坐在桌旁，面向西窗，右手持杯。",
            "时间轴分镜": (
                "00:00-00:06 [镜头1] 中景 · 50mm等效 · 平视 · 固定（人物动作）。"
                "画面主体：@甲坐在桌旁，把杯放向桌面。"
                "镜内相位 00:01.000–00:02.000：@甲松手，杯落桌。"
                "声音：室内环境声与杯底轻响同步。"
            ),
            "音效": "室内轻微环境声；无配乐。",
            "强制禁止项": "不增加额外人物或对白，不改变室内构图。"
        }
    }


class P10P11P12IntegrationTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        (self.root / "script.md").write_text("合成场景：甲在桌旁放下杯。甲：“请坐（停顿）。”", encoding="utf-8", newline="\n")
        config = {'schema_version': 2, 'production_project_id': 'demo', 'title': 'Synthetic integration', 'production_root': '.', 'scope': {'enabled_phases': ['P10','P11','P12','P13','P14']}, 'script_input': {'path':'script.md','revision':'script-r1','scope':'all','external_read_only':False}, 'production_spec': {}, 'output_paths': {"assets":"P10-assets","storyboards":"P11-storyboards","video_prompts":"P12-video-prompts","audio_prompts":"P13-audio-prompts","delivery":"P14-delivery"}, "records_root": "records", 'state_file': 'production-state.json'}
        from test_production_acceptance_gates_728 import user_decision
        config["production_spec"].update(aspect_ratio="9:16", medium="live_action")
        self.config = self.root / "production-project.json"
        self.config.write_text(json.dumps(config, ensure_ascii=False), encoding="utf-8")

        def asset(ident, aliases, category="protagonists"):
            return rec(ident,"asset",{"asset_id":ident,"category":category,"template_id":"CHAR-4","reference_roles":[],"source_refs":[],"aliases":aliases})
        def target(ident, parent, wl="line-a", aid="p10-assets", rev="asset-r1"):
            return rec(ident,"image_target",{"asset_id":parent,"category":"protagonists","template_id":"CHAR-4",
                         "reference_roles":["identity"],"source_refs":[],"asset_ref":ref(aid,rev,parent,wl)})
        board=storyboard_payload()
        board_data={k:v for k,v in board.items() if k not in ("id","kind","uses")}
        board_data.update(scene_id="SC000001",ordered_shots=[{"shot_id":"SC000001-SH0001","duration_budget_ms":6000,"speech":[],
            "phase_ids":["PHASE-001"],"locator":{"heading":"SC000001-SH0001｜放杯","block":0},"professional_refs":[],"sound_refs":[],
            "camera":{"shot_size":"中景","equivalent_focal_mm":50,"angle":"平视","movement":"固定","purpose":"人物动作"}}],
            entry_state={},exit_state={},style_ref={},white_block_check={"trigger_codes":[],"required":False,"evidence_locator":"BOARD-001"})
        board_data.update(model_key="happywan", segment_plan=cup_plan([0,6000]))
        segment=segment_payload()
        seg_data=deepcopy(segment["segment"])
        seg_data.pop("id")
        refs=seg_data.pop("reference_plan")
        seg_data.pop("reference_bindings")
        # Planned image references use fixed figure mapping; mounting is not claimed.
        refs[0].update(figure_number=1,excluded_roles=["pose"])
        seg_data["ordered_spans"][0]["span_id"]="SP1"
        seg_data.update(style_ref=ref("p10-style","r1","STYLE-FIXTURE"),voice_refs=[],
                        white_block_checks=[{"scene_id":"SC000001","entry_span_id":"SP1",
                       "trigger_codes":[],"required":False,"entry_white_ref":None}])
        plan_data={"segment_ref":ref("p12-segments","segment-r1","SEG000001"),"reference_plan":refs,"reference_bindings":[]}
        inv=rec("INV","inventory",{"unit_ids":["SC000001"],"scene_ids":["SC000001"],
                 "category_counts":{x:int(x=="protagonists") for x in CATEGORIES},"asset_ids":["CHAR-PARENT"],
                 "image_figures":[{"figure_number":1,"image_target_ref":ref("p10-assets","asset-r1","CHAR-001"),"state":"active"}],
                 "white_block_checks":[{"scene_id":"SC000001","trigger_codes":[],"required":False,"evidence_locator":"INV"}]})
        articles=[asset("CHAR-PARENT",["甲"]),target("CHAR-001","CHAR-PARENT"),asset("PROP-001",["杯"])]
        from test_p12_deliverable_contract import portrait
        articles[1]["locator"]["heading"] = "图1｜甲｜四格身份母版"
        prompt0=_prompt_from_sections(segment)
        plan_rec=_rec_at("REFPLAN-001","reference_plan","SEG000001｜素材接线",0,plan_data)
        artifacts=[
            pair(self.root,"P10","asset_supplement","p10-assets","characters/protagonists.md",articles,revision="asset-r1",
                 prompt_text={"CHAR-001": portrait("林晚").replace("林晚", "甲")}),
            pair(self.root,"P10","asset_inventory","p10-inventory","inventory.md",[inv],revision="asset-r1"),
            _write_pair(self.root, "P11", "storyboard", "p11-storyboard", "SC000001.md",
                        [_rec_at("BOARD-001", "storyboard", "SC000001｜放杯", 0, board_data)],
                        """## SC000001｜放杯
导演意图：让等待落在杯子上。
节拍：甲放杯后抬眼。
资产：图1甲的身份母版。
空间与初始站位：甲立于桌侧，右手持杯。
白模：单人未触发。
光影基准：窗光从西侧照入。
声线来源：本场取室内底声。
## SC000001-SH0001｜放杯
时间预算：6秒，估算，相位PHASE-001
叙事任务：看见甲从迟疑到动手。
摄影：中景，50毫米，正面平视，固定观察。
构图：手和杯在前，目光落向窗外。
调度：甲停在桌侧，面向西窗。
表演与动作：甲缓慢放下杯，手指松开后抬眼。
光影：窗光落在杯沿。
声音：杯底轻叩木桌。
台词：无
剪辑：在抬眼后保持。
场出口与衔接：杯留桌面，甲望向窗外。
""", revision="story-r2"),
            _write_pair(self.root,"P12","reference_plan","p12-reference-plan","SC000001-wiring.md",[plan_rec],_wiring_markdown(prompt0,refs),revision="plan-r1"),
            _write_pair(self.root,"P12","generation_segments","p12-segments","SC000001-video.md",[rec("SEG000001","generation_segment",seg_data)],"## SEG000001\n\n"+chr(96)*3+"text\n"+prompt0+"\n"+chr(96)*3+"\n",revision="segment-r1"),
            pair(self.root,"P10","asset_supplement","other-line-assets","characters/protagonists.md",[asset("CHAR-001",["other-line"])],revision="other-r1",wl="line-b")]
        style_rec=rec("STYLE-FIXTURE","style",{"style_ref":{"id":"01","version":"1","branch":"live_action","confirmation_source":"用户确认真人风格测试样例"},"slot_decisions":[]})
        style_art=pair(self.root,"P10","style_baseline","p10-style","style.md",[style_rec])
        previs_art=_previs_artifact(self.root,prompt0,segment["segment"]["style_ref"],segment["segment"]["shot_map"])
        artifacts.extend([style_art,previs_art])
        self.artifacts=artifacts
        state = {'artifacts': artifacts, 'schema_version': 2, 'production_project_id': 'demo', 'script_input': {'path':'script.md','revision':'script-r1','read_only':True}, 'phases': [{'phase':phase,'lifecycle':'pending','review_status':'not_started'} for phase in ('P10','P11','P12','P13','P14')], 'range': 'all', 'current_phase': 'P10', 'status': 'pending', 'open_questions': []}
        state["decisions"] = [user_decision("FRAME", "production_requirements",
                                             config["production_spec"], {"project": "demo"}),
                              user_decision("TEXT", "storyboard_artifact", False,
                                            {"project":"demo","workline":"line-a","phase":"P11"})]
        (self.root / "production-state.json").write_text(json.dumps(state, ensure_ascii=False), encoding="utf-8")
        self.data, self.project_root, self.rows, self.project_diagnostics = records(self.config, "line-a")
        self.segment = segment

    def _second_delivery_segment(self, state):
        # Keep each segment's plan, prompt and preview independently addressable.
        for art in state["artifacts"]:
            if art["kind"] == "storyboard":
                rows = json.loads((self.root/art["record_path"]).read_text())["records"]
                rows[0]["data"]["ordered_shots"][0]["duration_budget_ms"] = 12000
                rows[0]["data"]["segment_plan"] = cup_plan([0,6000,12000])
                text = (self.root/art["path"]).read_text().replace("时间预算：6秒","时间预算：12秒")
                art.update(_write_pair(self.root,"P11",art["kind"],art["artifact_id"],"SC000001.md",rows,text,art["revision"]))
            if art["phase_anchor"] != "N2D-P12":
                continue
            raw = (self.root / art["record_path"]).read_text(encoding="utf-8")
            records = json.loads(raw)["records"]
            md = (self.root / art["path"]).read_text(encoding="utf-8")
            def second(text):
                return text.replace("SEG000001", "SEG000002").replace("REFPLAN-001", "REFPLAN-002")
            records.append(json.loads(second(json.dumps(records[0]))))
            if art["kind"] == "generation_segments":
                records[1]["data"]["ordered_spans"][0]["source_interval"].update(start_ms=6000,end_ms=12000)
            continuation = second(md[md.index("## SEG000001"):])
            continuation = (continuation.replace("右手持杯", "杯留在桌面，右手已松开")
                            .replace("把杯放向桌面", "抬眼望向西窗")
                            .replace("视线：看向杯沿", "视线：从杯沿移到西窗")
                            .replace("杯与手的关系。", "松手后是否转看西窗？")
                            .replace("镜1杯沿可能被挡。", "镜1杯可能随手离桌。")
                            .replace("镜1手在杯旁，穿杯即错", "镜1抬眼望向窗，低头即错")
                            .replace("松手，杯落桌", "抬眼，杯留在原处")
                            .replace("室内环境声与杯底轻响同步", "室内环境声持续"))
            md += "\n" + continuation
            art.update(_write_pair(self.root, "P12", art["kind"], art["artifact_id"],
                                   Path(art["path"]).name, records, md, art["revision"]))

    def _delivery_fixture(self, double=False):
        from test_production_layout_v2 import digest
        state_path=self.root/"production-state.json"
        state=json.loads(state_path.read_text())
        sound=rec("SOUND-001","sound_event",{"source_ref":"SC000001-SH0001","owner":"post",
            "interval":{"domain":"segment","start_ms":0,"end_ms":6000,"status":"planned"}})
        cue=rec("CUE-001","bgm_cue",{"cue_id":"CUE-001","cue_version":"1",
            "scope_ref":{"scene":"SC000001"},"narrative_function":"场末收束","music_state":"exit",
            "source_layer":"P13","relation_to_p12":"none","time_basis":"unset",
            "cue_design_status":"planned","audio_asset_status":"not_created","review_status":"text_reviewed",
            "rights_status":"unknown","sound_event_ref":ref("p13-audio","audio-r1","SOUND-001")})
        state["artifacts"].append(pair(self.root,"P13","audio_editing_plan","p13-audio",
            "SC000001-audio.md",[sound,cue],revision="audio-r1"))
        if double:
            state["artifacts"] = [a for a in state["artifacts"] if a["workline"] == "line-a"]
            self._second_delivery_segment(state)
            from test_p12_deliverable_contract import bind_fixture
            bind_fixture(self.root,state)
        state_path.write_text(json.dumps(state))
        _,_,rows,_=records(self.config,"line-a")
        by_id={r["id"]:r for r in rows}
        refs=[{"scope":{"project":"demo"},"artifact_id":"script-input","record_id":"SCRIPT",
            "revision":"script-r1","sha256":digest(self.root/"script.md")}]
        for ident in ("CHAR-001","BOARD-001","REFPLAN-001","SEG000001","SOUND-001","CUE-001"):
            row=by_id[ident]
            refs.append({"scope":row["scope"],"artifact_id":row["source_locator"]["artifact_id"],
                "record_id":ident,**row["version"]})
        targets=[f"T{i}" for i in range(len(refs))]
        data={"unit_ids":["SC000001"],"artifact_refs":refs,
              "coverage":{"expected_target_ids":targets,"target_map":{t:[r] for t,r in zip(targets,refs)}},
              "unverified_items":[]}
        def invoke():
            manifest=rec("MANIFEST","delivery_manifest",data)
            artifact=pair(self.root,"P14","delivery_manifest","delivery","delivery.md",[manifest],
                prompt_text={"MANIFEST":"交付索引：引用已冻结的上游文件，不复制模型正文。"})
            from p14_review_fixture import bind_navigation
            bind_navigation(self.root, state["artifacts"], artifact)
            state["artifacts"]=[a for a in state["artifacts"] if a["artifact_id"]!="delivery"]+[artifact]
            state_path.write_text(json.dumps(state))
            return subprocess.run([sys.executable,str(ROOT/".agents/skills/storyboard-director/scripts/production.py"),
                "compile","package","--config",str(self.config),"--workline","line-a",
                "--artifact","delivery","--record","MANIFEST"],capture_output=True,text=True)
        if double:
            review = rec("REVIEW", "delivery_review", {
                "manifest_ref": ref("delivery", "r1", "MANIFEST"),
                "review_status": "needs_user_review", "items": []})
            state["artifacts"].append(pair(self.root, "P14", "delivery_review", "review", "review.md", [review]))
            for key in ("PREVIS-SEG000001", "REFPLAN-002", "SEG000002", "PREVIS-SEG000002"):
                row = by_id[key]
                item = {"scope": row["scope"], "artifact_id": row["source_locator"]["artifact_id"],
                        "record_id": key, **row["version"]}
                refs.append(item)
                targets.append(key)
                data["coverage"]["target_map"][key] = [item]
        return data, invoke, by_id

    def test_p14_package_consumes_all_production_source_families(self):
        data, invoke, by_id = self._delivery_fixture()
        refs = data["artifact_refs"]
        targets = data["coverage"]["expected_target_ids"]
        missing = invoke()
        self.assertNotEqual(missing.returncode, 0)
        self.assertIn("P14_UNMAPPED_DELIVERY_TARGET", missing.stdout)
        self.assertIn("PREVIS-SEG000001", missing.stdout)
        preview = by_id["PREVIS-SEG000001"]
        refs.append({"scope":preview["scope"], "artifact_id":preview["source_locator"]["artifact_id"],
                     "record_id":preview["id"], **preview["version"]})
        targets.append("previs")
        data["coverage"]["target_map"]["previs"] = [refs[-1]]
        run=invoke()
        self.assertEqual(run.returncode,0,run.stdout+run.stderr)
        result=json.loads(run.stdout)
        self.assertEqual(result["coverage"]["covered"],8)
        self.assertEqual(result["coverage"]["referenced"],8)
        self.assertTrue({r["record_id"] for r in result["input_versions"]["resolved"]} >=
            {"SCRIPT","CHAR-001","BOARD-001","REFPLAN-001","SEG000001","SOUND-001","CUE-001"})
        self.assertEqual(result["result"]["acceptance_status"],"NOT_ACCEPTED")
        self.assertEqual(result["result"]["semantic_status"],"NEEDS_REVIEW")
        self.assertNotIn("实际提示词 SEG000001",result["result"]["prompt"])
        for target in targets:
            value=data["coverage"]["target_map"].pop(target)
            self.assertNotEqual(invoke().returncode,0)
            data["coverage"]["target_map"][target]=value
        old_hash=refs[4]["sha256"]
        refs[4]["sha256"]="0"*64
        self.assertNotEqual(invoke().returncode,0)
        refs[4]["sha256"]=old_hash
        scope=refs[-1]["scope"]
        refs[-1]["scope"]={"project":"demo","workline":"line-b"}
        self.assertNotEqual(invoke().returncode,0)
        refs[-1]["scope"]=scope
        data["unverified_items"]=["尚未生成任何媒体"]
        partial=invoke()
        self.assertEqual(partial.returncode,2,partial.stdout)
        self.assertEqual(json.loads(partial.stdout)["result"]["acceptance_status"],"NOT_ACCEPTED")

    def test_delivery_continuity_survives_registration_and_signoff(self):
        from unittest.mock import patch
        from production_compile import compile_registered
        from production_package import validate_package
        data, invoke, _ = self._delivery_fixture(double=True)
        nodes = [r for r in data["artifact_refs"] if r["record_id"].startswith("SEG")]
        left, right = nodes
        edge = {"id": "B1", "from_ref": left, "to_ref": right, "kinds": ["hard_cut"],
                "exit": "甲松手，杯落桌。", "entry": "杯留在桌上，甲右手已松开。",
                "allowed_changes": ["抬眼"], "text_evidence": "前段放杯，后段抬眼，不重放落杯。",
                "wiring_evidence": "两段都用图1确定甲的面貌。",
                "judgment": "needs_review", "sound_bridge": {"required": False}}
        review = {"ordered_nodes": nodes, "pairs": [edge]}
        data["continuity_review"] = review
        cli = [sys.executable, str(ROOT / ".agents/skills/storyboard-director/scripts/production.py")]

        def command(*args):
            run = subprocess.run([*cli, *map(str, args)], capture_output=True, text=True)
            return json.loads(run.stdout)

        good = invoke()
        self.assertEqual(good.returncode, 0, good.stdout)
        with patch("production_package.validate_package", wraps=validate_package) as validate:
            result, _ = compile_registered("package", self.config, "line-a", "delivery", "MANIFEST")
        direct = validate.call_args.args[0]
        self.assertEqual(direct["continuity_review"], review)
        blocks = {item["ref"]["record_id"]: item["execution_text"]
                  for item in direct["ordered_batches"][0]["artifact_refs"]}
        self.assertIn("松手，杯落桌", blocks["SEG000001"])
        self.assertIn("抬眼，杯留在原处", blocks["SEG000002"])
        self.assertEqual(result["acceptance_status"], "NOT_ACCEPTED")
        self.assertEqual(result["package_validation"]["status"], "OK")
        direct["unit_ids"] = data["unit_ids"]
        source = self.root / "direct.json"

        def check_issue(diag, code):
            self.assertEqual(diag["gate_id"], "P14-DELIVERY-PACKAGE-RELEASE")
            self.assertEqual(diag["responsible_owner"], "ai-production-prompt-development")
            self.assertEqual(diag["unit_ids"], ["SC000001"])
            cause = next(item for item in diag["causes"] if item["code"] == code)
            self.assertTrue(cause["location"].startswith("continuity_review"))
            if code == "CONTINUITY_REVIEW_REQUIRED":
                self.assertEqual(set(cause["segment_ids"]), {"SEG000001", "SEG000002"})
            if code.startswith("BOUNDARY_"):
                self.assertEqual({cause["left"], cause["right"]}, {"SEG000001", "SEG000002"})

        def check_release(code):
            phase = command("check", "--config", self.config, "--workline", "line-a", "--phase", "P14")
            gate = next(c for c in phase["result"]["checks"] if c["id"] == "P14_DELIVERY_PACKAGE")
            self.assertEqual(gate["status"], "FAIL" if code else "PASS")
            if code:
                check_issue(gate["diagnostic"], code)
            state = self.root / "production-state.json"
            frozen = state.read_bytes()
            candidate = json.loads(frozen)
            candidate["phases"][-1].update(lifecycle="accepted", review_status="accepted")
            request = self.root / "candidate.json"
            request.write_text(json.dumps(candidate), encoding="utf-8")
            with tempfile.TemporaryDirectory() as stage:
                for extra in ([], ["--staging-dir", stage]):
                    response = command("update-state", "--config", self.config,
                                       "--input", request, "--apply", *extra)
                    # Other approvals are deliberately absent in this synthetic project.
                    self.assertEqual(response["code"], "ACCEPTANCE_GATE_FAILED", response)
                    if code:
                        check_issue(response["diagnostics"][0], code)
                    else:
                        self.assertFalse(any(d.get("gate_id") == "P14-DELIVERY-PACKAGE-RELEASE"
                                             for d in response.get("diagnostics", [])))
                        self.assertIn("P14_REVIEW_BODY", str(response["diagnostics"]))
                        self.assertIn("USER_DECISION_RECORD_REQUIRED", response["message"])
                    self.assertEqual(state.read_bytes(), frozen)

        for code, bad in (
            ("CONTINUITY_REVIEW_REQUIRED", None),
            ("CONTINUITY_ORDER_REQUIRED", {}),
            ("INVALID_CONTINUITY_REVIEW", []),
            ("BOUNDARY_PAIR_MISSING", dict(review, pairs=[])),
            ("BOUNDARY_PAIR_DUPLICATE", dict(review, pairs=[edge, dict(edge, id="B2")])),
            ("BOUNDARY_PAIR_NOT_ADJACENT", dict(review, ordered_nodes=[right, left])),
            ("BOUNDARY_ENDPOINT_VERSION_MISMATCH", dict(review, pairs=[dict(edge, to_ref=dict(right, revision="old"))])),
            (None, review),
        ):
            with self.subTest(code=code):
                for payload in (direct, data):
                    if bad is None:
                        payload.pop("continuity_review", None)
                    else:
                        payload["continuity_review"] = bad
                source.write_text(json.dumps(direct), encoding="utf-8")
                raw = command("compile", "package", "--input", source)
                registered = json.loads(invoke().stdout)
                for output in (raw, registered):
                    if code:
                        self.assertEqual(output["status"], "ERROR")
                        check_issue(output["diagnostics"][0], code)
                    else:
                        self.assertEqual(output["status"], "OK", output["diagnostics"])
                        self.assertEqual(output["result"]["acceptance_status"], "NOT_ACCEPTED")
                check_release(code)

    def test_image_cli_project_reference_and_output_protection(self):
        from production_templates import compile_template
        from test_production_layout_v2 import digest
        slots=compile_template("CHAR-4")["slots"]
        values={slot["name"]:"已确认描述" for slot in slots if slot["required"]}
        body=compile_template("CHAR-4",values)["prompt"]
        a=self.artifacts[0]
        doc=json.loads((self.root/a["record_path"]).read_text())
        parent_ref=ref("p10-assets","asset-r1","CHAR-PARENT")
        def register(source,body):
            doc["records"][1]["uses"]=[source]
            a.update(pair(self.root,"P10","asset_supplement","p10-assets","characters/protagonists.md",doc["records"],
                          revision="asset-r1",prompt_text={"CHAR-001":body}))
            state_path=self.root/"production-state.json"
            state=json.loads(state_path.read_text());state["artifacts"][0]=a
            state_path.write_text(json.dumps(state))
        register(parent_ref,body)
        def invoke(*extra):
            return self.invoke_cli("compile","image","--config",self.config,"--workline","line-a","--artifact","p10-assets","--record","CHAR-001",*extra)
        original=(self.root/a["path"]).read_bytes()
        run=invoke()
        self.assertEqual(run.returncode,0,run.stdout+run.stderr)
        result=json.loads(run.stdout)
        self.assertEqual({r["record_id"] for r in result["input_versions"]["resolved"]},{"CHAR-001","CHAR-PARENT"})
        for key in ("path","record_path"):
            prior=(self.root/a[key]).read_bytes()
            self.assertNotEqual(invoke("--output",self.root/a[key]).returncode,0)
            self.assertEqual((self.root/a[key]).read_bytes(),prior)
        self.assertEqual((self.root/a["path"]).read_bytes(),original)
        register(parent_ref,"参考[REF:CHAR-001]")
        self.assertNotEqual(invoke().returncode,0)
        register(dict(parent_ref,revision="old"),body)
        self.assertNotEqual(invoke().returncode,0)
        register(ref("other-line-assets","other-r1","CHAR-001","line-b"),body)
        self.assertNotEqual(invoke().returncode,0)

    def test_project_style_source_resolution(self):
        from production_compile import compile_prompt
        baseline=compile_prompt("image",{"schema_version":1,"asset_type":"static_vfx","prompt":"真人写实静态光团。","style_ref":{"id":"09","version":"1"}})["style_baseline"]
        baseline["confirmation_source"]="fixture user confirmation"
        style=rec("STYLE","style",{"style_ref":baseline,"slot_decisions":[]})
        state_path=self.root/"production-state.json"
        state=json.loads(state_path.read_text())
        new_style=pair(self.root,"P10","style_baseline","p10-style","style.md",[style])
        state["artifacts"]=[new_style if a["artifact_id"]=="p10-style" else a for a in state["artifacts"]]
        state_path.write_text(json.dumps(state))
        data=segment_payload()
        data["style_ref"]=ref("p10-style","r1","STYLE")
        def invoke():
            return self.registered_video_cli(("compile","video"),data)
        run=invoke()
        self.assertEqual(run.returncode,0,run.stdout+run.stderr)
        result=json.loads(run.stdout)["result"]
        self.assertEqual(result["style_inheritance_status"],"RECORD_MATCHED")
        self.assertEqual(result["style_source"]["record_id"],"STYLE")
        for bad in (ref("p10-style","old","STYLE"),ref("other-line-assets","other-r1","CHAR-001","line-b"),ref("p10-assets","asset-r1","PROP-001")):
            data["style_ref"]=bad
            self.assertNotEqual(invoke().returncode,0)

    def test_compiled_style_baseline_inheritance(self):
        from production_compile import compile_prompt
        from production_state import ConfigError
        image = compile_prompt("image", {"schema_version": 1, "asset_type": "static_vfx",
            "prompt": "真人写实，淡金色半透明球状光团，灰石表面微弱反光。",
            "style_ref": {"id": "09", "version": "1"}})
        baseline = image["style_baseline"]
        board = storyboard_payload()
        board["panels"] = [{"id": "PANEL-001", "source_refs": [{"kind": "shot", "id": "SC000001-SH0001"}],
                            "selection_kind": "production"}]
        preview = {"schema_version": 1, "storyboard": board,
                   "source_versions": {"storyboard": "story-r2"},
                   "page_header": {"rows": 1, "columns": 1, "reading_order": "从左至右",
                                   "page_aspect": "16:9", "panel_aspect": "16:9"},
                   "ordered_panels": [{"panel_id": "PANEL-001", "cell": 1, "text": "甲坐在桌旁，右手持杯。"}],
                   "shared_constraints": "真人写实，自然光。",
                   "continuity_constraints": "保持人物身份及桌椅位置。",
                   "negative_constraints": "不增加人物。",
                   "style_ref": {"id": baseline["id"], "version": baseline["version"]},
                   "inherited_style": baseline}
        compiled_preview = compile_prompt("preview", preview)
        self.assertEqual(compiled_preview["style_baseline"], baseline)
        self.assertEqual(compiled_preview["style_inheritance_status"], "DECLARED_MATCH")
        self.assertNotIn("球状光团", compiled_preview["prompt"])
        data = segment_payload()
        data["style_ref"] = {"id": baseline["id"], "version": baseline["version"]}
        data["inherited_style"] = dict(compiled_preview["style_baseline"])
        result = compile_prompt("video", data)
        self.assertEqual(result["style_baseline"], baseline)
        self.assertEqual(result["style_inheritance_status"], "DECLARED_MATCH")
        self.assertIn("把杯放向桌面", result["prompt"])
        self.assertNotIn("球状光团", result["prompt"])
        for field, bad in (("id", "01"), ("version", "invalid"), ("sha256", "invalid"),
                           ("branch", "animation_2d"), ("hybrid_roles", {"character": "二维", "background": "三维"})):
            data["inherited_style"] = dict(baseline, **{field: bad})
            with self.assertRaisesRegex(ConfigError, "confirmed style baseline differs"):
                compile_prompt("video", data)
        data["inherited_style"] = baseline
        del data["style_ref"]
        with self.assertRaises(ConfigError):
            compile_prompt("video", data)

    def test_p10_p11_p12_records_validate_and_compile_end_to_end(self):
        result = validate_segment(self.segment)
        self.assertEqual(result["status"], "OK", result["diagnostics"])
        integrated = validate_segment_sources(self.segment, self.rows)
        self.assertEqual(integrated["status"], "OK", integrated["diagnostics"])
        self.assertEqual(integrated["coverage"], {"shots": 1, "phases": 1, "assets": 1})
        compiled = compile_video(self.segment)
        self.assertEqual(compiled["section_order"], list(SECTIONS))
        self.assertIn("@图片1", compiled["prompt"])
        self.assertEqual(compiled["semantic_status"], "NEEDS_REVIEW")

    def test_revision_change_only_invalidates_segments_using_changed_artifact(self):
        state_path = self.root / "production-state.json"
        state = json.loads(state_path.read_text(encoding="utf-8"))
        state["artifacts"].append(pair(self.root,"P10","asset_supplement","p10-independent",
            "characters/recurring-supporting.md",[rec("CHAR-002","asset",{"asset_id":"CHAR-002",
             "category":"recurring-supporting","template_id":"CHAR-4","reference_roles":[],"source_refs":[],
             "aliases":["乙"]})],revision="independent-r1"))
        state_path.write_text(json.dumps(state), encoding="utf-8")
        first = self.segment
        second = segment_payload()
        second["segment"]["id"] = "SEG000002"
        second["segment"]["reference_bindings"][0]["segment_id"] = "SEG000002"
        second["segment"]["reference_plan"][0]["ref"] = ref(
            "p10-independent", "independent-r1", "CHAR-002")
        second["segment"]["reference_plan"][0]["figure_number"] = 2
        second["sections"] = {k: (v.replace("@图片1", "@图片2").replace("甲", "乙") if isinstance(v, str) else v)
                              for k, v in second["sections"].items()}
        # A separate registered reference plan, not a copy of the first plan.
        target_ref=ref("p10-independent","independent-r1","TARGET-002")
        parent=rec("CHAR-002","asset",{"asset_id":"CHAR-002","category":"recurring-supporting",
            "template_id":"CHAR-4","reference_roles":[],"source_refs":[],"aliases":["乙"]})
        target=rec("TARGET-002","image_target",{"asset_id":"CHAR-002","category":"recurring-supporting",
            "template_id":"CHAR-4","reference_roles":["identity"],"source_refs":[],
            "asset_ref":ref("p10-independent","independent-r1","CHAR-002")})
        independent_index=next(i for i,a in enumerate(state["artifacts"]) if a["artifact_id"]=="p10-independent")
        state["artifacts"][independent_index]=pair(self.root,"P10","asset_supplement","p10-independent",
            "characters/recurring-supporting.md",[parent,target],revision="independent-r1")
        inv_art=next(x for x in state["artifacts"] if x["artifact_id"]=="p10-inventory")
        inv_records=json.loads((self.root/inv_art["record_path"]).read_text())["records"]
        inv_records[0]["data"]["image_figures"].append({"figure_number":2,"image_target_ref":target_ref,"state":"active"})
        inv_art.update(pair(self.root,"P10","asset_inventory","p10-inventory","inventory.md",inv_records,revision="asset-r1"))
        second["segment"]["reference_plan"][0]["ref"]=target_ref
        second["segment"]["reference_plan_ref"]=ref("p12-reference-plan","plan-r1","REFPLAN-002")
        plan_art=next(x for x in state["artifacts"] if x["artifact_id"]=="p12-reference-plan")
        plan_records=json.loads((self.root/plan_art["record_path"]).read_text())["records"]
        second_refs=deepcopy(second["segment"]["reference_plan"])
        second_refs[0].update(figure_number=2,excluded_roles=["pose"])
        plan_records.append(rec("REFPLAN-002","reference_plan",{"segment_ref":ref("p12-segments","segment-r1","SEG000002"),
            "reference_plan":second_refs,"reference_bindings":[]}))
        plan_art.update(pair(self.root,"P12","reference_plan","p12-reference-plan","SC000001-wiring.md",plan_records,revision="plan-r1"))
        state_path.write_text(json.dumps(state),encoding="utf-8")
        _, _, rows, diagnostics = records(self.config, "line-a")
        for data in (first, second):
            self.assertEqual(validate_segment_sources(data, rows, diagnostics)["status"], "OK")
        unchanged = compile_video(second)
        self.revise_asset_file(state)
        state_path.write_text(json.dumps(state), encoding="utf-8")
        _, _, rows, diagnostics = records(self.config, "line-a")
        stale = validate_segment_sources(first, rows, diagnostics)
        self.assertEqual(stale["status"], "ERROR")
        self.assertIn("PROJECT_REFERENCE_STALE", {d["code"] for d in stale["diagnostics"]})
        self.assertEqual(validate_segment_sources(second, rows, diagnostics)["status"], "OK")
        self.assertEqual(unchanged, compile_video(second))
        first["segment"]["reference_plan"][0]["ref"]["revision"] = "asset-r2"
        plan_records[0]["data"]["reference_plan"][0]["ref"]["revision"]="asset-r2"
        inv_records[0]["data"]["image_figures"][0]["image_target_ref"]["revision"]="asset-r2"
        inv_art.update(pair(self.root,"P10","asset_inventory","p10-inventory","inventory.md",inv_records,revision="asset-r2"))
        plan_art.update(pair(self.root,"P12","reference_plan","p12-reference-plan","SC000001-wiring.md",plan_records,revision="plan-r2"))
        first["segment"]["reference_plan_ref"]["revision"]="plan-r2"
        state_path.write_text(json.dumps(state),encoding="utf-8")
        _, _, rows, diagnostics=records(self.config,"line-a")
        self.assertEqual(validate_segment_sources(first, rows, diagnostics)["status"], "OK")

    def revise_asset_file(self, state):
        from test_production_layout_v2 import digest
        for artifact in state["artifacts"]:
            if artifact["artifact_id"] == "p10-assets":
                path=self.root/artifact["record_path"]
                obj=json.loads(path.read_text())
                obj["revision"]="asset-r2"
                for item in obj["records"]:
                    if item["kind"]=="image_target":
                        item["data"]["asset_ref"]["revision"]="asset-r2"
                path.write_text(json.dumps(obj,ensure_ascii=False))
                artifact.update(revision="asset-r2",record_sha256=digest(path))

    def test_affected_traces_segment_to_delivery_batch(self):
        import hashlib
        source = self.root / "P10-assets/line-a/characters/protagonists.md"
        before = hashlib.sha256(source.read_bytes()).hexdigest()
        state_path = self.root / "production-state.json"
        state = json.loads(state_path.read_text(encoding="utf-8"))
        self.revise_asset_file(state)
        state_path.write_text(json.dumps(state), encoding="utf-8")
        package = {"scope": {"project": "demo", "workline": "line-a"},
                   "ordered_batches": [
                       {"id": "video", "artifact_refs": [{
                           "ref": ref("p12-segments", "segment-r1", "SEG000001"),
                           "covers_target_ids": ["video-target"]}]},
                       {"id": "independent", "artifact_refs": [{
                           "ref": ref("p11-storyboard", "story-r2", "BOARD-001"),
                           "covers_target_ids": ["board-target"]}]}]}
        change = self.root / "change.json"
        change.write_text(json.dumps({"artifact_id": "p10-assets", "revision": "asset-r1",
                                      "sha256": before, "record_id": "CHAR-001",
                                      "package": package}), encoding="utf-8")
        snapshots = {p: p.read_bytes() for p in self.root.iterdir() if p.is_file()}
        proc = subprocess.run([sys.executable, str(ROOT / ".agents/skills/storyboard-director/scripts/production.py"),
                               "project", "affected", "--config", str(self.config),
                               "--workline", "line-a", "--input", str(change)],
                              capture_output=True, text=True, encoding="utf-8")
        self.assertEqual(proc.returncode, 2, proc.stdout + proc.stderr)
        result = json.loads(proc.stdout)["result"]
        self.assertEqual({row["id"] for row in result["records"]}, {"CHAR-001", "SEG000001", "REFPLAN-001", "PREVIS-SEG000001"})
        self.assertEqual(result["affected_batches"], [
            {"id": "video", "target_ids": ["video-target"]}])
        self.assertEqual(snapshots, {p: p.read_bytes() for p in snapshots})

    def test_affected_package_rejects_invalid_mapping_and_requires_shared_access(self):
        from production_project import affected
        from production_state import ConfigError
        state_path = self.root / "production-state.json"
        state = json.loads(state_path.read_text(encoding="utf-8"))
        next(a for a in state["artifacts"] if a["artifact_id"]=="other-line-assets")["shared_with"] = ["line-a"]
        state_path.write_text(json.dumps(state), encoding="utf-8")
        item = {"ref": ref("other-line-assets", "other-r1", "CHAR-001", "line-b"),
                "covers_target_ids": ["target"]}
        batch = {"id": "shared", "artifact_refs": [item]}
        package = {"scope": {"project": "demo", "workline": "line-a"},
                   "ordered_batches": [batch]}
        def run():
            return affected(self.config, "line-a", "other-line-assets", "old",
                            "0" * 64, source_workline="line-b", package=package)
        result = run()
        self.assertEqual(result["affected_batches"], [])
        self.assertIn("CROSS_WORKLINE_REFERENCE", {d["code"] for d in result["diagnostics"]})
        item["shared"] = True
        self.assertEqual(run()["affected_batches"], [{"id": "shared", "target_ids": ["target"]}])
        item["covers_target_ids"] = "target"
        with self.assertRaises(ConfigError):
            run()
        item["covers_target_ids"] = ["target"]
        package["ordered_batches"].append(batch)
        with self.assertRaises(ConfigError):
            run()

    def test_unknown_p11_shot_is_rejected(self):
        data = json.loads(json.dumps(self.segment))
        data["segment"]["ordered_spans"][0]["shot_ref"] = "SHOT-MISSING"
        data["segment"]["ordered_spans"][0]["source_domain"] = "shot:SHOT-MISSING"
        data["segment"]["ordered_spans"][0]["source_interval"]["domain"] = "shot:SHOT-MISSING"
        data["segment"]["shot_map"][0]["shot_ref"] = "SHOT-MISSING"
        result = validate_segment_sources(data, self.rows)
        self.assertEqual(result["status"], "ERROR")
        self.assertIn("P11_SHOT_NOT_FOUND", {x["code"] for x in result["diagnostics"]})

    def test_phase_must_map_to_the_referenced_shot(self):
        data = json.loads(json.dumps(self.segment))
        board = next(x for x in self.rows if x["kind"] == "storyboard")
        board["payload"]["phases"][0]["shot_refs"] = []
        result = validate_segment_sources(data, self.rows)
        self.assertEqual(result["status"], "ERROR")
        self.assertTrue({"UPSTREAM_STORYBOARD_MISSING_PHASE_SHOT_MAPPING",
                         "P11_PHASE_SHOT_MAPPING_MISMATCH"} & {x["code"] for x in result["diagnostics"]})

    def test_trajectory_reference_scope_and_reuse(self):
        board = next(r for r in self.rows if r["kind"] == "storyboard")
        data = json.loads(json.dumps(self.segment))
        segment = data["segment"]
        for kind in ("INITIAL_PANORAMA", "PERSON_TRAJECTORY", "DUAL_TRAJECTORY"):
            source = ref("p11-storyboard", "story-r2", kind)
            p = dict(representation=kind, video_reference=True, shot_refs=["SC000001-SH0001"])
            rows = self.rows + [dict(board, kind="trajectory_prompt", id=kind, payload=p)]
            item = dict(segment["reference_plan"][0], logical_id="ROUTE", representation=kind,
                        figure_number=7, ref=source)
            segment["reference_plan"][1:] = [item]
            for sid in ("SEG000001", "SEG000002"):
                segment["id"] = sid
                segment["reference_bindings"][0]["segment_id"] = sid
                result = validate_segment_sources(data, rows)
                self.assertNotEqual(result["status"], "ERROR", result)
            for field, bad in (("video_reference", False), ("shot_refs", ["SC000001-SH0002"]),
                               ("representation", "other")):
                old, p[field] = p[field], bad
                self.assertIn("INVALID_TRAJECTORY_REFERENCE", {d["code"] for d in
                              validate_segment_sources(data, rows)["diagnostics"]})
                p[field] = old
            source["scope"]["workline"] = "line-b"
            self.assertEqual(validate_segment_sources(data, rows)["status"], "ERROR")
            source["scope"]["workline"] = "line-a"
            source["revision"] = "old"
            self.assertEqual(validate_segment_sources(data, rows)["status"], "ERROR")

    def test_stale_storyboard_revision_is_rejected(self):
        data = json.loads(json.dumps(self.segment))
        data["source_versions"]["storyboard"] = "story-old"
        result = validate_segment_sources(data, self.rows)
        self.assertIn("STORYBOARD_SOURCE_VERSION_MISMATCH", {x["code"] for x in result["diagnostics"]})

    def test_stale_p10_asset_revision_is_rejected(self):
        data = json.loads(json.dumps(self.segment))
        data["segment"]["reference_plan"][0]["ref"]["revision"] = "asset-old"
        result = validate_segment_sources(data, self.rows)
        self.assertIn("PROJECT_REFERENCE_STALE", {x["code"] for x in result["diagnostics"]})

    def test_p10_reference_must_not_cross_workline_without_explicit_shared_resolution(self):
        data = json.loads(json.dumps(self.segment))
        data["segment"]["reference_plan"][0]["ref"]["scope"]["workline"] = "line-b"
        result = validate_segment_sources(data, self.rows)
        self.assertIn("PROJECT_REFERENCE_NOT_FOUND", {x["code"] for x in result["diagnostics"]})


    def test_explicitly_shared_p10_asset_can_be_resolved_across_worklines(self):
        state_path = self.root / "production-state.json"
        state = json.loads(state_path.read_text(encoding="utf-8"))
        for artifact in state["artifacts"]:
            if artifact["artifact_id"] == "other-line-assets":
                artifact["shared_with"] = ["line-a"]
        state_path.write_text(json.dumps(state, ensure_ascii=False), encoding="utf-8")
        _, _, rows, diagnostics = records(self.config, "line-a")
        data = json.loads(json.dumps(self.segment))
        data["segment"]["reference_plan"][0]["ref"] = ref(
            "other-line-assets", "other-r1", "CHAR-001", workline="line-b")
        result = validate_segment_sources(data, rows, diagnostics)
        self.assertEqual(result["status"], "OK", result["diagnostics"])
        shared = next(row for row in rows if row["id"] == "CHAR-001" and row["scope"]["workline"] == "line-b")
        self.assertEqual(shared["access"], {"requested_workline": "line-a", "shared": True})

    def test_asset_reference_without_record_id_is_rejected_when_ambiguous(self):
        data = json.loads(json.dumps(self.segment))
        del data["segment"]["reference_plan"][0]["ref"]["record_id"]
        result = validate_segment_sources(data, self.rows)
        self.assertIn("PROJECT_REFERENCE_AMBIGUOUS", {x["code"] for x in result["diagnostics"]})

    def test_plan_placeholder_is_valid_without_media_file(self):
        result = validate_segment_sources(self.segment, self.rows)
        self.assertEqual(result["status"], "OK", result["diagnostics"])
        item = self.segment["segment"]["reference_plan"][0]
        self.assertEqual(item["status"], "planned")
        self.assertNotIn("actual_slot", item)
        self.assertNotIn("mount_evidence", item)


    def test_unknown_generation_duration_remains_partial_across_integration(self):
        data = json.loads(json.dumps(self.segment))
        del data["segment"]["planned_generation_duration_ms"]
        result = validate_segment_sources(data, self.rows)
        self.assertEqual(result["status"], "PARTIAL")
        self.assertIn("GENERATION_DURATION_UNSPECIFIED", {x["code"] for x in result["diagnostics"]})

    def test_reference_plan_ref_must_resolve_to_registered_plan(self):
        data = json.loads(json.dumps(self.segment))
        data["segment"]["reference_plan_ref"]["artifact_id"] = "missing-plan"
        result = validate_segment_sources(data, self.rows)
        self.assertIn("PROJECT_REFERENCE_NOT_FOUND", {x["code"] for x in result["diagnostics"]})

    def test_entry_and_exit_state_refs_must_resolve_to_same_p11_record(self):
        data = json.loads(json.dumps(self.segment))
        data["segment"]["exit_state_ref"]["record_id"] = "OTHER-BOARD"
        result = validate_segment_sources(data, self.rows)
        self.assertIn("PROJECT_REFERENCE_NOT_FOUND", {x["code"] for x in result["diagnostics"]})


    def test_malformed_source_version_map_is_diagnostic_not_exception(self):
        data = json.loads(json.dumps(self.segment))
        data["source_versions"] = None
        result = validate_segment_sources(data, self.rows)
        self.assertEqual(result["status"], "ERROR")
        self.assertIn("STORYBOARD_SOURCE_VERSION_MISMATCH", {x["code"] for x in result["diagnostics"]})

    def test_malformed_upstream_shot_collection_is_diagnostic_not_exception(self):
        board = next(x for x in self.rows if x["kind"] == "storyboard")
        board["payload"]["shots"] = None
        result = validate_segment_sources(self.segment, self.rows)
        self.assertEqual(result["status"], "ERROR")
        self.assertIn("UPSTREAM_STORYBOARD_INVALID_COLLECTION", {x["code"] for x in result["diagnostics"]})


    def test_p10_reference_from_another_project_is_rejected(self):
        data = json.loads(json.dumps(self.segment))
        data["segment"]["reference_plan"][0]["ref"]["scope"]["project"] = "another-project"
        result = validate_segment_sources(data, self.rows)
        self.assertIn("REFERENCE_PROJECT_MISMATCH", {x["code"] for x in result["diagnostics"]})

    def test_p11_payload_scope_must_match_indexed_scope(self):
        board = next(x for x in self.rows if x["kind"] == "storyboard")
        board["payload"]["scope"]["workline"] = "another-line"
        result = validate_segment_sources(self.segment, self.rows)
        self.assertIn("P11_RECORD_SCOPE_MISMATCH", {x["code"] for x in result["diagnostics"]})

    def test_shot_source_domain_must_match_exact_p11_shot(self):
        data = json.loads(json.dumps(self.segment))
        data["segment"]["ordered_spans"][0]["source_domain"] = "shot:SHOT-OTHER"
        data["segment"]["ordered_spans"][0]["source_interval"]["domain"] = "shot:SHOT-OTHER"
        result = validate_segment_sources(data, self.rows)
        self.assertIn("P11_SHOT_SOURCE_DOMAIN_MISMATCH", {x["code"] for x in result["diagnostics"]})


    def test_p10_asset_content_digest_must_match_resolved_source(self):
        data = json.loads(json.dumps(self.segment))
        data["segment"]["reference_plan"][0]["ref"]["sha256"] = "0" * 64
        result = validate_segment_sources(data, self.rows)
        self.assertIn("PROJECT_REFERENCE_STALE", {x["code"] for x in result["diagnostics"]})


    def run_video_check(self, payload, *args):
        if "--workline" in args:
            return self.registered_video_cli(("video-check",),payload)
        source = self.root / "segment-input.json"
        source.write_text(json.dumps(payload, ensure_ascii=False), encoding="utf-8")
        return subprocess.run([
            sys.executable, str(ROOT / ".agents/skills/storyboard-director/scripts/production.py"), "video-check",
            "--input", str(source), *map(str, args)
        ], capture_output=True, text=True, encoding="utf-8")

    def test_video_check_cli_resolves_p10_p11_sources_when_project_is_supplied(self):
        proc = self.run_video_check(self.segment, "--config", self.config, "--workline", "line-a")
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        result = json.loads(proc.stdout)
        self.assertEqual(result["status"], "OK")
        self.assertEqual(result["result"]["cross_stage"]["status"], "OK")
        self.assertEqual(result["result"]["cross_stage"]["coverage"]["shots"], 1)

    def test_video_check_cli_rejects_unresolved_p11_shot(self):
        data = json.loads(json.dumps(self.segment))
        data["segment"]["ordered_spans"][0]["shot_ref"] = "SHOT-MISSING"
        data["segment"]["ordered_spans"][0]["source_domain"] = "shot:SHOT-MISSING"
        data["segment"]["ordered_spans"][0]["source_interval"]["domain"] = "shot:SHOT-MISSING"
        proc = self.run_video_check(data, "--config", self.config, "--workline", "line-a")
        self.assertEqual(proc.returncode, 1)
        self.assertIn("P11_SHOT_NOT_FOUND", {x["code"] for x in json.loads(proc.stdout)["diagnostics"]})

    def test_video_check_cli_requires_config_and_workline_together(self):
        proc = self.run_video_check(self.segment, "--config", self.config)
        self.assertEqual(proc.returncode, 1)
        self.assertEqual(json.loads(proc.stdout)["diagnostics"][0]["code"], "INVALID_PROJECT_COMPILE")


    def configure_video_model(self, key=None, source="confirmed"):
        data = json.loads(self.config.read_text(encoding="utf-8"))
        state_path = self.root / "production-state.json"
        state = json.loads(state_path.read_text(encoding="utf-8")) if state_path.is_file() else {}
        decisions = [item for item in state.get("decisions", []) if item.get("key") != "video_model"]
        if key is None:
            data["production_spec"].pop("video_model", None)
        else:
            decision_id = "D-VIDEO-MODEL-%d" % (len(state.get("decisions", [])) + 1)
            decision = {"decision_id": decision_id, "key": "video_model",
                        "value": {"model_key": key, "source": source},
                        "scope": {"project": data["production_project_id"], "phase": "P12"},
                        "source": "user", "evidence": "用户确认本项目视频模型：" + key,
                        "decided_at": "2026-12-20T00:00:00Z", "revision": str(len(state.get("decisions", [])) + 1)}
            decisions.insert(0, decision)
            data["production_spec"]["video_model"] = {"model_key": key, "source": source,
                                                        "decision_id": decision_id}
        if state_path.is_file():
            state["decisions"] = decisions
            state_path.write_text(json.dumps(state, ensure_ascii=False), encoding="utf-8")
        self.config.write_text(json.dumps(data), encoding="utf-8")
        return hashlib.sha256(self.config.read_bytes()).hexdigest()

    def invoke_cli(self, *args, payload=None):
        return subprocess.run(
            [sys.executable, str(ROOT / ".agents/skills/storyboard-director/scripts/production.py"),
             *map(str, args)], input=json.dumps(payload) if payload is not None else None,
            capture_output=True, text=True, encoding="utf-8")

    def registered_video_cli(self, operation, data, extra=()):
        """Publish a frozen synthetic candidate in an isolated project, then exercise real CLI."""
        import shutil
        from production_video import SECTIONS, render_section
        with tempfile.TemporaryDirectory() as directory:
            root=Path(directory)/"project"
            shutil.copytree(self.root,root)
            config=root/"production-project.json"
            state_path=root/"production-state.json"
            state=json.loads(state_path.read_text())
            # A different requested workline may not consume the registered segment.
            wl=data["scope"]["workline"]
            cfg=json.loads(config.read_text())
            if data["scope"]["project"] != cfg["production_project_id"]:
                # Explicit config identity mismatch, not silently rewriting candidate scope.
                cfg["production_project_id"]=data["scope"]["project"]
                config.write_text(json.dumps(cfg))
            segment=deepcopy(data["segment"])
            segment.pop("id")
            references=segment.pop("reference_plan")
            segment.pop("reference_bindings")
            segment.setdefault("model_key",None)
            for i,span in enumerate(segment["ordered_spans"],1):
                span.setdefault("span_id","SP"+str(i))
            # Independent image targets are explicit synthetic evidence for multiple requested views.
            assets=state["artifacts"][0]
            inv=state["artifacts"][1]
            asset_doc=json.loads((root/assets["record_path"]).read_text())
            inv_doc=json.loads((root/inv["record_path"]).read_text())
            for i,item in enumerate(references,1):
                item["excluded_roles"]=["pose"]
                item["figure_number"]=i
                if i>1:
                    target=deepcopy(asset_doc["records"][1])
                    target["id"]="TARGET-"+str(i)
                    target["locator"]["heading"]=target["id"]
                    asset_doc["records"].append(target)
                    item["ref"]=ref("p10-assets","asset-r1",target["id"])
                    inv_doc["records"][0]["data"]["image_figures"].append(
                        {"figure_number":i,"image_target_ref":item["ref"],"state":"active"})
            state["artifacts"][0]=pair(root,"P10","asset_supplement","p10-assets","characters/protagonists.md",asset_doc["records"],revision="asset-r1")
            state["artifacts"][1]=pair(root,"P10","asset_inventory","p10-inventory","inventory.md",inv_doc["records"],revision="asset-r1")
            style_ref=data.get("style_ref",segment.get("style_ref"))
            segment.update(style_ref=style_ref,voice_refs=[],white_block_checks=[{"scene_id":"SC000001",
                           "entry_span_id":segment["ordered_spans"][0]["span_id"],"trigger_codes":[],"required":False,"entry_white_ref":None}])
            segment.setdefault("shot_map",[{"local_shot_number":1,"shot_ref":"SC000001-SH0001",
                "local_interval":{"domain":"segment","start_ms":0,"end_ms":6000},
                "phase_refs":["PHASE-001"],"professional_refs":[]}])
            plan=_rec_at("REFPLAN-001","reference_plan","SEG000001｜素材接线",0,{"segment_ref":ref("p12-segments","segment-r1","SEG000001"),
                     "reference_plan":references,"reference_bindings":[]})
            prompt=_prompt_from_sections(data)
            state["artifacts"][3]=_write_pair(root,"P12","reference_plan","p12-reference-plan","SC000001-wiring.md",
                [plan],_wiring_markdown(prompt,references),revision="plan-r1")
            fence=chr(96)*3
            video_md="## SEG000001\n\n"+fence+"text\n"+prompt+"\n"+fence+"\n"
            state["artifacts"][4]=_write_pair(root,"P12","generation_segments","p12-segments","SC000001-video.md",
                [rec("SEG000001","generation_segment",segment)],video_md,revision="segment-r1")
            previs_index=next(i for i,a in enumerate(state["artifacts"]) if a["artifact_id"]=="p12-previs")
            state["artifacts"][previs_index]=_previs_artifact(root,prompt,style_ref,segment["shot_map"])
            if hasattr(self, "clock_plan"):
                # Supply all companion windows even when exercising just the selected clock.
                for art in (state["artifacts"][i] for i in (3, 4, previs_index)):
                    doc = json.loads((root/art["record_path"]).read_text())
                    seed = json.dumps(doc["records"][0])
                    text = (root/art["path"]).read_text()
                    header, body = text.split("## SEG000001", 1)
                    items = []
                    for window in self.clock_plan:
                        sid = window["id"]
                        def adapt(value):
                            return value.replace("SEG000001", sid).replace("REFPLAN-001", "REFPLAN-"+sid[-3:])
                        item = json.loads(adapt(seed))
                        if item["kind"] == "generation_segment" and sid != "SEG000001":
                            span = window["spans"][0]
                            duration = span["end_ms"] - span["start_ms"]
                            value = item["data"]
                            value["planned_generation_duration_ms"] = duration
                            part = value["ordered_spans"][0]
                            part["source_interval"].update(start_ms=span["start_ms"], end_ms=span["end_ms"])
                            part["local_interval"]["end_ms"] = value["shot_map"][0]["local_interval"]["end_ms"] = duration
                        items.append(item)
                        header += adapt("## SEG000001" + body) + "\n"
                    art.update(_write_pair(root, "P12", art["kind"], art["artifact_id"],
                                           Path(art["path"]).name, items, header, art["revision"]))
            state_path.write_text(json.dumps(state))
            options=tuple(config if str(x)==str(self.config) else x for x in extra)
            snapshot={p:p.read_bytes() for p in root.rglob("*") if p.is_file()}
            proc=self.invoke_cli(*operation,"--config",config,"--workline",wl,"--artifact","p12-segments","--record","SEG000001",*options)
            self.assertEqual(snapshot,{p:p.read_bytes() for p in root.rglob("*") if p.is_file()})
            return proc

    def assert_video_cli(self, operation, data, code, *, project=True, extra=()):
        proc = self.registered_video_cli(operation,data,extra) if project else self.invoke_cli(*operation,"--input","-",*extra,payload=data)
        self.assertEqual(proc.returncode, code, proc.stdout + proc.stderr)
        return json.loads(proc.stdout)

    def authorized_default(self):
        from test_production_acceptance_gates_728 import user_decision
        cfg = json.loads(self.config.read_text())
        cfg["scope"]["authorization_note"] = "按已授权路径制作"
        cfg["production_spec"]["video_model"] = {
            "model_key": "seedance25", "source": "default_execution_path",
            "policy_ref": "seedance25-v1", "authorization_id": "A"}
        state = json.loads((self.root / "production-state.json").read_text())
        state["decisions"] = [user_decision("A", "authorization", cfg["scope"]["authorization_note"],
                                            {"project": "demo", "workline": "line-a"})] + state["decisions"]
        return cfg, state

    def test_default_path_reuses_authorization_without_model_signature(self):
        from production_validation import video_release_checks
        cfg, state = self.authorized_default()
        path = self.root / "production-state.json"
        path.write_text(json.dumps(state))
        self.config.write_text(json.dumps(cfg))
        snapshot = (self.config.read_bytes(), path.read_bytes())
        args = ("--config", self.config, "--workline", "line-a")
        proc = self.invoke_cli("task", "N2D-P12-T01", *args)
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        selected = json.loads(proc.stdout)["result"]["adapter_selection"]
        self.assertEqual(selected["sources"], [{"source": "project_default_execution_path",
                         "key": "seedance25", "policy_ref": "seedance25-v1", "authorization_id": "A"}])
        selected.pop("capabilities")
        gate = video_release_checks(self.config, cfg, "line-a", "P12", state=state)[0]
        self.assertEqual((gate["status"], gate["sources"]), ("PASS", selected["sources"]))
        data = segment_payload("seedance25")
        del data["segment"]["model_key"]
        for op in (("compile", "video"), ("video-check",)):
            result = self.assert_video_cli(op, data, 0)
            self.assertEqual(result["result"]["adapter_selection"], selected)
            conflict = self.assert_video_cli(op, segment_payload(), 1)
            self.assertEqual(conflict["diagnostics"][0]["code"], "VIDEO_MODEL_CONFLICT")
        state["decisions"][0]["value"] = None
        path.write_text(json.dumps(state))
        for op in (("compile", "video"), ("video-check",)):
            result = self.registered_video_cli(op, data)
            self.assertEqual(json.loads(result.stdout)["status"], "NEEDS_DECISION")
        self.assertEqual(video_release_checks(self.config, cfg, "line-a", "P12", state=state)[0]["status"], "FAIL")
        path.write_bytes(snapshot[1])
        self.assert_video_cli(("compile", "video"), data, 0)
        self.assertEqual(snapshot, (self.config.read_bytes(), path.read_bytes()))
        del cfg["production_spec"]["video_model"]
        self.config.write_text(json.dumps(cfg))
        for op in (("compile", "video"), ("video-check",)):
            missing = self.registered_video_cli(op, segment_payload())
            self.assertEqual(json.loads(missing.stdout)["status"], "NEEDS_DECISION")

    def test_default_path_rejects_unbound_scope_switch_and_withdrawal(self):
        from production_resources import resolve_execution_model
        from production_state import Error
        from test_production_acceptance_gates_728 import user_decision
        for problem in ("missing", "wrong-id", "expired", "mixed", "switch", "cross-line", "wrong-phase",
                        "stale", "disabled", "changed", "withdrawn", "tie", "explicit", "model-withdrawal"):
            cfg, state = self.authorized_default()
            ref = cfg["production_spec"]["video_model"]
            records = state["decisions"]
            grant = records[0]
            if problem == "missing":
                records.clear()
            elif problem == "wrong-id":
                ref["authorization_id"] = "other"
            elif problem == "expired":
                ref["policy_ref"] = "seedance25-v0"
            elif problem == "mixed":
                ref["decision_id"] = "A"
            elif problem == "switch":
                ref["model_key"] = "happywan"
            elif problem == "cross-line":
                grant["scope"]["workline"] = "line-b"
            elif problem == "wrong-phase":
                grant["scope"]["phase"] = "P10"
            elif problem == "stale":
                grant["scope"]["revision"] = "retired"
            elif problem == "disabled":
                cfg["scope"]["enabled_phases"].remove("P12")
            elif problem == "changed":
                cfg["scope"]["authorization_note"] = "different"
            elif problem in ("withdrawn", "tie"):
                records.append(user_decision("B", "authorization", None, grant["scope"],
                    grant["decided_at"] if problem == "tie" else "2026-12-21T00:00:00Z"))
            else:
                value = {"model_key": "happywan", "source": "confirmed"} if problem == "explicit" else None
                records.append(user_decision("B", "video_model", value, grant["scope"]))
            with self.subTest(problem=problem), self.assertRaises(Error) as caught:
                resolve_execution_model(cfg, records, state, "line-a")
            self.assertEqual(caught.exception.code, "NEEDS_DECISION")

    def test_default_path_capacity_boundaries_and_missing_limit(self):
        from production_resources import model_capability, task
        from unittest.mock import patch
        cfg, state = self.authorized_default()
        caps = model_capability("seedance25")
        limit = caps["max_duration_seconds"] * 1000

        def measure(duration):
            result = task("N2D-P12-T01", context={"video_requirements": {
                "planned_generation_duration_ms": duration}}, project_config=cfg,
                decision_scope={"workline": "line-a"}, decisions=state["decisions"], state=state)
            self.assertEqual(result["adapter_selection"]["key"], "seedance25")
            return next(r for r in result["capacity_match"]["checks"] if r["field"] == "max_duration_seconds")

        for delta, status in ((-1, "satisfied"), (0, "satisfied"), (1, "exceeded")):
            row = measure(limit + delta)
            self.assertEqual((row["status"], row["requirement"], row["limit"]),
                             (status, limit + delta, caps["max_duration_seconds"]))
        with patch("production_resources.model_capability", return_value=dict(caps, max_duration_seconds=None)) as read:
            row = measure(limit)
            self.assertEqual((row["status"], row["reason"]), ("unknown", "MODEL_DURATION_LIMIT_UNKNOWN"))
            self.assertEqual([call.args[0] for call in read.call_args_list], ["seedance25"])
        self.assertEqual(measure(limit)["status"], "satisfied")

    def test_video_decision_consumer_scope_and_recovery(self):
        self.configure_video_model("seedance25")
        path = self.root / "production-state.json"
        state = json.loads(path.read_text())
        next(p for p in state["phases"] if p["phase"] == "P12")["revision"] = "r2"
        decision = state["decisions"][0]
        data = segment_payload("seedance25")
        del data["segment"]["model_key"]
        for line, revision, allowed in (("line-b", "r2", False), ("line-a", "r1", False),
                                        ("line-a", "r2", True)):
            decision["scope"].update(workline=line, revision=revision)
            path.write_text(json.dumps(state), encoding="utf-8")
            snapshot = path.read_bytes()
            for name in ("N2D-P12-T01", "N2D-P14-T04"):
                task = self.invoke_cli("task", name, "--config", self.config, "--workline", "line-a")
                self.assertEqual(json.loads(task.stdout)["status"], "OK" if allowed else "NEEDS_DECISION")
            for operation in (("compile", "video"), ("video-check",)):
                proc = self.registered_video_cli(operation, data)
                self.assertEqual(json.loads(proc.stdout)["status"], "OK" if allowed else "NEEDS_DECISION")
            self.assertEqual(snapshot, path.read_bytes())

    def test_project_model_inheritance_across_all_three_entries(self):
        from production_resources import model_capability
        for source, key in (("confirmed", "seedance25"), ("default_execution_path", "happywan")):
            with self.subTest(source=source):
                data = segment_payload(key)
                del data["segment"]["model_key"]
                digest = self.configure_video_model(key, source)
                state_bytes = (self.root / "production-state.json").read_bytes()
                config_bytes = self.config.read_bytes()
                args = ("--config", self.config, "--workline", "line-a")
                task_result = self.invoke_cli("task", "N2D-P12-T01", *args)
                self.assertEqual(task_result.returncode, 0, task_result.stdout + task_result.stderr)
                result = json.loads(task_result.stdout)
                expected = {"key": key, "status": "registered",
                            "sources": [{"source": "project_" + source, "key": key}]}
                selected = result["result"]["adapter_selection"]
                resources = {r["id"]: r["content"] for r in result["result"]["resources"]}
                self.assertIn("production_spec.video_model", resources["video-model-reference"])
                self.assertIn("video-check", resources["video-model-cli"])
                self.assertNotIn("## 制作状态登记与恢复", resources["video-model-reference"])
                self.assertNotIn("## 初始化与状态命令", resources["video-model-cli"])
                self.assertEqual(selected["capabilities"], model_capability(key))
                self.assertEqual({k: v for k, v in selected.items() if k != "capabilities"}, expected)
                self.assertEqual(result["scope"]["project"], "demo")
                self.assertEqual(result["scope"]["workline"], "line-a")
                self.assertEqual(result["input_versions"]["project_config_sha256"], digest)
                for operation in (("compile", "video"), ("video-check",)):
                    result = self.assert_video_cli(operation, data, 0)
                    self.assertEqual(result["result"]["adapter_selection"], expected)
                    self.assertEqual(result["input_versions"]["project_config_sha256"], digest)
                self.assertEqual(self.config.read_bytes(), config_bytes)
                self.assertEqual((self.root / "production-state.json").read_bytes(), state_bytes)
                self.assertNotIn("model_key", data["segment"])

    def test_model_explicit_agreement_and_conflict_in_all_entries(self):
        self.configure_video_model("happywan", "default_execution_path")
        context = self.root / "context.json"
        for key, code in (("happywan", 0), ("seedance25", 1)):
            with self.subTest(key=key):
                context.write_text(json.dumps({"model_adapter": key}), encoding="utf-8")
                task = self.invoke_cli("task", "N2D-P12-T01", "--config", self.config, "--context", context)
                self.assertEqual(task.returncode, code, task.stdout + task.stderr)
                data = segment_payload()
                data["segment"]["model_key"] = key
                for result, source in (
                    (json.loads(task.stdout), "task_explicit"),
                    *[(self.assert_video_cli(operation, data, code), "segment_explicit")
                      for operation in (("compile", "video"), ("video-check",))]):
                    if code:
                        self.assertEqual(result["diagnostics"][0]["code"], "VIDEO_MODEL_CONFLICT")
                        self.assertIn("happywan", result["diagnostics"][0]["message"])
                        self.assertIn("seedance25", result["diagnostics"][0]["message"])
                        self.assertIsNone(result["result"])
                    else:
                        self.assertEqual(result["result"]["adapter_selection"]["sources"], [
                            {"source": "project_default_execution_path", "key": key},
                            {"source": source, "key": key}])

    def test_missing_and_unregistered_models_need_decision(self):
        data = segment_payload()
        del data["segment"]["model_key"]
        for key in (None, "existing-unregistered-model"):
            self.configure_video_model(key)
            status = "unspecified" if key is None else "unregistered"
            task = self.invoke_cli("task", "N2D-P12-T01", "--config", self.config)
            self.assertEqual(task.returncode, 2, task.stdout + task.stderr)
            body = json.loads(task.stdout)
            self.assertEqual(body["status"], "NEEDS_DECISION")
            self.assertIsNone(body["result"])
            self.assertIn("video_model", body["diagnostics"][0]["message"])
            for operation in (("compile", "video"), ("video-check",)):
                result = self.assert_video_cli(operation, data, 1)
                self.assertEqual(result["status"], "ERROR")
                self.assertEqual(result["adapter_selection"]["status"], status)
                self.assertEqual(result["adapter_selection"]["key"], key)
                self.assertIn("MODEL_CAPACITY_UNCONFIRMED", {d["code"] for d in result["diagnostics"]})
                self.assertIn("VIDEO_MODEL_SELECTION_REQUIRED" if key is None else "VIDEO_MODEL_UNREGISTERED",
                              {d["code"] for d in result["diagnostics"]})

    def test_independent_explicit_model_and_project_without_reference(self):
        self.configure_video_model()
        context = self.root / "context.json"
        context.write_text(json.dumps({"model_adapter": "happywan"}), encoding="utf-8")
        task = self.invoke_cli("task", "N2D-P12-T01", "--context", context)
        self.assertEqual(task.returncode, 0, task.stdout + task.stderr)
        self.assertEqual(json.loads(task.stdout)["result"]["adapter_selection"]["sources"],
                         [{"source": "task_explicit", "key": "happywan"}])
        task = self.invoke_cli("task", "N2D-P12-T01", "--context", context, "--config", self.config)
        self.assertEqual(task.returncode, 2, task.stdout + task.stderr)
        self.assertEqual(json.loads(task.stdout)["status"], "NEEDS_DECISION")
        self.assertIn("project model", json.loads(task.stdout)["diagnostics"][0]["message"])
        for project in (False, True):
            for operation in (("compile", "video"), ("video-check",)):
                result = self.assert_video_cli(operation, segment_payload(), 0, project=project)
                self.assertEqual(result["result"]["adapter_selection"],
                                 {"key": "happywan", "status": "registered",
                                  "sources": [{"source": "segment_explicit", "key": "happywan"}]})

    def test_long_shot_source_clock_continues_past_single_generation_limit(self):
        self.configure_video_model("seedance25")
        data = segment_payload("seedance25")
        del data["segment"]["model_key"]
        span = data["segment"]["ordered_spans"][0]
        def source_window(start):
            file = self.root/"production-state.json"
            state = json.loads(file.read_text())
            art = next(a for a in state["artifacts"] if a["kind"]=="storyboard")
            rows = json.loads((self.root/art["record_path"]).read_text())["records"]
            rows[0]["data"]["ordered_shots"][0]["duration_budget_ms"] = 45000
            plans = cup_plan([0, 27000, 33000, 39000, 45000])
            target = next(s for s in plans if s["spans"][0]["start_ms"] == start)
            target["id"], plans[0]["id"] = plans[0]["id"], target["id"]
            self.clock_plan = plans
            rows[0]["data"]["segment_plan"] = plans
            text = (self.root/art["path"]).read_text().replace("时间预算：6秒","时间预算：45秒")
            art.update(_write_pair(self.root,"P11",art["kind"],art["artifact_id"],"SC000001.md",rows,text,art["revision"]))
            file.write_text(json.dumps(state))
        # Two adjacent six-second windows in one 45-second source shot.
        for start in (27000, 33000):
            source_window(start)
            span["source_interval"].update(start_ms=start, end_ms=start + 6000)
            result = self.assert_video_cli(("compile", "video"), data, 0)["result"]
            self.assertEqual(result["p12_contract"]["shots"], 1)
            self.assertEqual(result["p12_contract"]["frame"]["aspect_ratio"], "9:16")
        span["source_interval"].update(start_ms=39001, end_ms=45001)
        rejected = self.assert_video_cli(("compile", "video"), data, 1)
        self.assertEqual(rejected["diagnostics"][0]["code"], "P11_SHOT_INTERVAL_MISMATCH")
        source_window(39000)
        span["source_interval"].update(start_ms=39000, end_ms=45000)
        self.assert_video_cli(("video-check",), data, 0)

    def test_inherited_model_capacity_really_enforced_in_compile_and_check(self):
        self.configure_video_model("seedance25")
        data = segment_payload()
        del data["segment"]["model_key"]
        # 15001 characters passes the other registered model but not the inherited one.
        explicit = segment_payload()
        length = len(compile_video(explicit)["prompt"])
        data["sections"]["画幅风格"] += "字" * (15001 - length)
        for operation in (("compile", "video"), ("video-check",)):
            result = self.assert_video_cli(operation, data, 1)
            self.assertIn("MODEL_TEXT_LIMIT_EXCEEDED", {d["code"] for d in result["diagnostics"]})
        self.configure_video_model("happywan")
        for operation in (("compile", "video"), ("video-check",)):
            self.assert_video_cli(operation, data, 0)
        self.configure_video_model("seedance25")
        data = segment_payload()
        del data["segment"]["model_key"]
        data["segment"]["planned_generation_duration_ms"] = 35000
        data["segment"]["ordered_spans"][0]["source_interval"]["end_ms"] = 35000
        data["segment"]["ordered_spans"][0]["local_interval"]["end_ms"] = 35000
        context = self.root / "requirements.json"
        context.write_text(json.dumps({"video_requirements": {
            "planned_generation_duration_ms": 35000,
            "reference_counts": {"image": 1, "video": 0, "audio": 0}}}), encoding="utf-8")
        task = self.invoke_cli("task", "N2D-P12-T01", "--config", self.config, "--context", context)
        self.assertEqual(task.returncode, 0, task.stdout + task.stderr)
        task_match = json.loads(task.stdout)["result"]["capacity_match"]
        compiled = self.assert_video_cli(("compile", "video"), data, 1)
        checked = self.assert_video_cli(("video-check",), data, 1)
        self.assertEqual(compiled["capacity_match"], checked["result"]["capacity_match"])
        self.assertEqual(task_match["status"], "unmet")
        self.assertEqual(task_match["diagnostics"], compiled["capacity_match"]["diagnostics"])
        self.assertIn("MODEL_DURATION_EXCEEDED", json.dumps(compiled["diagnostics"]))

    def test_requirement_matching_three_cli_entries_use_same_registered_limits(self):
        self.configure_video_model("seedance25")
        config_before = self.config.read_bytes()
        data = segment_payload("seedance25")
        del data["segment"]["model_key"]
        length = len(compile_video(segment_payload("seedance25"))["prompt"])
        context = self.root / "requirements.json"
        for chars in (length, 15001):
            with self.subTest(chars=chars):
                demand = {"planned_generation_duration_ms": 6000,
                          "reference_counts": {"image": 1, "video": 0, "audio": 0},
                          "prompt_characters": chars}
                context.write_text(json.dumps({"video_requirements": demand}), encoding="utf-8")
                task = self.invoke_cli("task", "N2D-P12-T01", "--config", self.config,
                                       "--context", context)
                self.assertEqual(task.returncode, 0, task.stdout + task.stderr)
                task_result = json.loads(task.stdout)["result"]
                candidate = json.loads(json.dumps(data))
                candidate["sections"]["画幅风格"] += "字" * (chars - length)
                expected_code = 0 if chars == length else 1
                compiled = self.assert_video_cli(("compile", "video"), candidate, expected_code)
                checked = self.assert_video_cli(("video-check",), candidate, expected_code)
                compiled_match = compiled["result"]["capacity_match"] if expected_code == 0 else compiled["capacity_match"]
                checked_match = checked["result"]["capacity_match"]
                self.assertEqual(compiled_match, checked_match)
                self.assertEqual(task_result["capacity_match"]["status"], compiled_match["status"])
                task_checks = [{k: v for k, v in row.items() if k != "requirement_source"}
                               for row in task_result["capacity_match"]["checks"]]
                compile_checks = [{k: v for k, v in row.items() if k != "requirement_source"}
                                  for row in compiled_match["checks"]]
                self.assertEqual(task_checks, compile_checks)
                expected_sources = [{"source": "project_confirmed", "key": "seedance25"}]
                self.assertEqual(task_result["adapter_selection"]["sources"], expected_sources)
                self.assertEqual((compiled["result"] if expected_code == 0 else compiled)["adapter_selection"]["sources"],
                                 expected_sources)
                self.assertEqual(checked["result"]["adapter_selection"]["sources"], expected_sources)
                self.assertEqual(compiled_match["status"], "satisfied" if expected_code == 0 else "unmet")
        self.assertEqual(self.config.read_bytes(), config_before)

    def test_adjusted_reference_and_text_plan_recheck_same_project_sources(self):
        self.configure_video_model("seedance25")
        sources = ("script.md", *(a["path"] for a in self.artifacts), *(a["record_path"] for a in self.artifacts), "production-project.json", "production-state.json")
        source_bytes = {name: (self.root / name).read_bytes() for name in sources}
        original = segment_payload("seedance25")
        del original["segment"]["model_key"]
        required = original["segment"]["reference_plan"][0]
        for i in range(30):
            extra = deepcopy(required)
            extra.update(logical_id=f"OPTIONAL-{i}", representation=f"redundant-view-{i}", necessity="optional")
            original["segment"]["reference_plan"].append(extra)
        original["sections"]["画幅风格"] += "低饱和自然光。" * 2400
        snapshot = deepcopy(original)
        context = self.root / "requirements.json"

        def check_task(demand):
            context.write_text(json.dumps({"video_requirements": demand}), encoding="utf-8")
            run = self.invoke_cli("task", "N2D-P12-T01", "--context", context,
                                  "--config", self.config, "--workline", "line-a")
            self.assertEqual(run.returncode, 0, run.stdout + run.stderr)
            return json.loads(run.stdout)["result"]

        first = check_task({"planned_generation_duration_ms": 6000,
                            "reference_counts": {"image": 31, "video": 0, "audio": 0},
                            "prompt_characters": 16000})
        self.assertEqual(first["capacity_match"]["status"], "unmet")
        self.assertTrue({"n2d-p12-m03", "n2d-p12-m05", "n2d-p12-m08"} <=
                        {r["id"] for r in first["resources"]})
        # Remove only optional redundant views, then the known repeated text.
        ref_revision = deepcopy(original)
        ref_revision["segment"]["reference_plan"] = [deepcopy(required)]
        for candidate, reason in ((original, "MODEL_REFERENCE_COUNT_EXCEEDED"),
                                  (ref_revision, "MODEL_TEXT_LIMIT_EXCEEDED")):
            compiled = self.assert_video_cli(("compile", "video"), candidate, 1)
            checked = self.assert_video_cli(("video-check",), candidate, 1)
            self.assertEqual(compiled["capacity_match"], checked["result"]["capacity_match"])
            self.assertIn(reason, {d["code"] for d in compiled["capacity_match"]["diagnostics"]})
            self.assertIsNone(compiled["result"])
        revised = deepcopy(ref_revision)
        revised["sections"]["画幅风格"] = segment_payload("seedance25")["sections"]["画幅风格"]
        estimated = len(compile_video(segment_payload("seedance25"))["prompt"])
        second = check_task({"planned_generation_duration_ms": 6000,
                             "reference_counts": {"image": 1, "video": 0, "audio": 0},
                             "prompt_characters": estimated})
        compiled = self.assert_video_cli(("compile", "video"), revised, 0)
        checked = self.assert_video_cli(("video-check",), revised, 0)
        self.assertEqual(second["capacity_match"]["status"], "satisfied")
        self.assertEqual(compiled["result"]["capacity_match"], checked["result"]["capacity_match"])
        self.assertEqual(compiled["result"]["capacity_match"]["status"], "satisfied")
        self.assertEqual(first["adapter_selection"]["key"], second["adapter_selection"]["key"])
        self.assertEqual(compiled["result"]["adapter_selection"]["sources"],
                         [{"key": "seedance25", "source": "project_confirmed"}])
        self.assertEqual(revised["segment"]["ordered_spans"], original["segment"]["ordered_spans"])
        self.assertEqual(revised["segment"]["reference_plan"], [required])
        self.assertEqual(revised["segment"]["reference_bindings"], original["segment"]["reference_bindings"])
        self.assertEqual(revised["source_versions"], original["source_versions"])
        self.assertEqual(original, snapshot)
        self.assertEqual({name: (self.root / name).read_bytes() for name in sources}, source_bytes)

    def test_requirement_match_unassessed_and_nonvideo_task(self):
        context = self.root / "model.json"
        context.write_text(json.dumps({"model_adapter": "seedance25"}), encoding="utf-8")
        result = self.invoke_cli("task", "N2D-P12-T01", "--context", context)
        self.assertEqual(result.returncode, 0)
        self.assertEqual(json.loads(result.stdout)["result"]["capacity_match"]["status"], "not_evaluated")
        unregistered = self.root / "requirements.json"
        unregistered.write_text(json.dumps({"model_adapter": "unregistered", "video_requirements":
                                      {"planned_generation_duration_ms": 1000}}), encoding="utf-8")
        result = self.invoke_cli("task", "N2D-P12-T01", "--context", unregistered)
        self.assertEqual(result.returncode, 2)
        self.assertEqual(json.loads(result.stdout)["status"], "NEEDS_DECISION")
        result = self.invoke_cli("task", "N2D-P0B-T01", "--context", unregistered)
        self.assertEqual(result.returncode, 0)
        self.assertNotIn("capacity_match", json.loads(result.stdout)["result"])

    def test_video_model_scope_and_config_read_only(self):
        self.configure_video_model("happywan")
        saved = self.config.read_bytes()
        data = segment_payload()
        for scope in ({"project": "other", "workline": "line-a"},
                      {"project": "demo", "workline": "line-b"}):
            data["scope"] = scope
            for operation in (("compile", "video"), ("video-check",)):
                result = self.assert_video_cli(operation, data, 1)
                self.assertIn(result["diagnostics"][0]["code"], ("STATE_SCOPE_MISMATCH","REGISTERED_RECORD_NOT_FOUND"))
        data = segment_payload()
        result = self.assert_video_cli(("compile", "video"), data, 1,
                                       extra=("--output", self.config))
        self.assertEqual(result["diagnostics"][0]["code"], "OUTPUT_OVERWRITES_PROJECT_SOURCE")
        self.assertEqual(self.config.read_bytes(), saved)
        config = json.loads(saved)
        config["scope"]["workline"] = "line-b"
        self.config.write_text(json.dumps(config), encoding="utf-8")
        result = self.invoke_cli("task", "N2D-P12-T01", "--config", self.config, "--workline", "line-a")
        self.assertEqual(result.returncode, 1)
        self.assertEqual(json.loads(result.stdout)["diagnostics"][0]["code"], "PROJECT_SCOPE_MISMATCH")

    def test_task_config_only_and_non_video_task_not_affected(self):
        self.configure_video_model("happywan")
        state_path = self.root / "production-state.json"
        saved_state = state_path.read_bytes()
        state_path.unlink()
        without_state = self.invoke_cli("task", "N2D-P12-T01", "--config", self.config)
        self.assertEqual(without_state.returncode, 2, without_state.stdout + without_state.stderr)
        self.assertEqual(json.loads(without_state.stdout)["status"], "NEEDS_DECISION")
        state_path.write_bytes(saved_state)
        result = self.invoke_cli("task", "N2D-P12-T01", "--config", self.config)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertEqual(json.loads(result.stdout)["result"]["adapter_selection"]["key"], "happywan")
        baseline = self.invoke_cli("task", "N2D-P0B-T01")
        with_config = self.invoke_cli("task", "N2D-P0B-T01", "--config", self.config)
        self.assertEqual(with_config.returncode, 0, with_config.stdout + with_config.stderr)
        self.assertEqual(json.loads(baseline.stdout)["result"], json.loads(with_config.stdout)["result"])
        self.assertNotIn("adapter_selection", json.loads(with_config.stdout)["result"])

    def test_invalid_video_model_reference_rejected_by_config_schema(self):
        original = json.loads(self.config.read_text(encoding="utf-8"))
        for value in (None, "happywan", {}, {"model_key": " ", "source": "confirmed"},
                      {"model_key": "happywan", "source": "guessed"},
                      {"model_key": "happywan", "source": "confirmed", "max_duration_seconds": 100}):
            with self.subTest(value=value):
                original["production_spec"]["video_model"] = value
                self.config.write_text(json.dumps(original), encoding="utf-8")
                result = self.invoke_cli("task", "N2D-P12-T01", "--config", self.config)
                self.assertEqual(result.returncode, 1)
                self.assertEqual(json.loads(result.stdout)["diagnostics"][0]["code"], "SCHEMA_INVALID")

    def test_stale_dependency_inside_p11_source_is_not_discarded(self):
        diagnostics = [{"code": "STALE_REFERENCE", "id": "BOARD-001",
                        "ref": ref("p10-assets", "asset-old", "CHAR-001")}]
        result = validate_segment_sources(self.segment, self.rows, diagnostics)
        self.assertIn("PROJECT_INDEX_STALE_REFERENCE", {x["code"] for x in result["diagnostics"]})
        self.assertEqual(result["status"], "ERROR")

    def test_unverified_selector_dependency_remains_partial(self):
        diagnostics = [{"code": "SELECTOR_COVERAGE_UNVERIFIED", "id": "BOARD-001",
                        "ref": {"selector": "portrait-front"}}]
        result = validate_segment_sources(self.segment, self.rows, diagnostics)
        self.assertIn("PROJECT_INDEX_SELECTOR_COVERAGE_UNVERIFIED", {x["code"] for x in result["diagnostics"]})
        self.assertEqual(result["status"], "PARTIAL")

    def test_project_query_does_not_leak_other_workline_records(self):
        other = [row for row in self.rows if row["scope"]["workline"] == "line-b"]
        self.assertEqual(other, [])



    def test_span_time_and_phases_must_match_shot_map(self):
        from production_video import validate_segment
        for field in ("interval", "phase"):
            with self.subTest(field=field):
                data = deepcopy(self.segment)
                if field == "interval":
                    data["segment"]["ordered_spans"][0]["local_interval"]["start_ms"] = 1000
                    expected = "P12_SPAN_SHOT_MAP_INTERVAL"
                else:
                    data["segment"]["shot_map"][0]["phase_refs"] = []
                    expected = "P12_SPAN_SHOT_MAP_PHASES"
                result = validate_segment(data)
                self.assertEqual(result["status"], "ERROR")
                self.assertIn(expected, {d["code"] for d in result["diagnostics"]})
                self.assertTrue(all(d.get("gate_id") == "P12-SPAN-SHOTMAP"
                                    for d in result["diagnostics"] if d["code"] == expected))


    def test_registered_video_rejects_non_storyboard_boundary_and_stale_source_version(self):
        for label in ("wrong_kind", "stale_version"):
            with self.subTest(label=label):
                data = deepcopy(self.segment)
                if label == "wrong_kind":
                    style = next(row for row in self.rows if row["kind"] == "style")
                    bad_ref = {"scope": style["scope"],
                               "artifact_id": style["source_locator"]["artifact_id"],
                               "record_id": style["id"],
                               "revision": style["version"]["revision"]}
                    data["segment"]["entry_state_ref"] = bad_ref
                    data["segment"]["exit_state_ref"] = bad_ref
                    needle = "entry_state_ref"
                else:
                    data["segment"]["source_versions"] = {"storyboard": "story-old"}
                    needle = "source_versions.storyboard"
                result = self.assert_video_cli(("compile", "video"), data, 1)
                self.assertEqual(result["diagnostics"][0]["code"], "VIDEO_SOURCE_INVALID")
                self.assertIn(needle, result["diagnostics"][0]["message"])


if __name__ == "__main__":
    unittest.main()
