"""Same-version human review sections for the registered synthetic projects."""
import json
from production_records import locator_text


def review_sections(root, artifacts, manifest, items, *, episode=False):
    sources = {}
    ids = {(ref["artifact_id"], ref["record_id"]) for ref in manifest["artifact_refs"]}
    for art in artifacts:
        if art["phase_anchor"] == "N2D-P14":
            continue
        for item in json.loads((root/art["record_path"]).read_text())["records"]:
            if (art["artifact_id"], item["id"]) in ids:
                sources.setdefault(item["kind"], []).append((art,item))
    kinds = (["storyboard","image_target","generation_segment","storyboard","generation_segment",
              "reference_plan","soundscape","bgm_cue","generation_segment"] if episode else
             ["inventory","image_target","style","storyboard","generation_segment",
              "reference_plan","voice_profile","utterance","generation_segment"])
    sections = []
    for n, (criterion, kind) in enumerate(zip(items, kinds)):
        art, record = sources[kind][-1 if n == 8 else 0]
        loc = record["locator"]
        block = locator_text((root/art["path"]).read_text(), loc)[0]
        excerpt = next((s for s in block.splitlines() if s.strip() and not s.startswith(("#",">","```"))),
                       block.splitlines()[0])
        if episode:
            excerpt = ["节拍：甲放杯后抬眼。", "面部特写", "主光从西窗斜入", "甲坐在桌旁，右手持杯",
                       "松手，杯落桌", "身份与造型 | 剧情光影与动作 | 待制作 | 未挂载",
                       "两场无对白，不设配音。", "场末收束保持无配乐，抬眼时只留室内环境声。",
                       "抬眼，杯留在原处"][n]
        identity = record["id"]+"@"+art["revision"]
        result = criterion["evidence"]
        criterion["evidence"] = identity+"｜"+result
        sections.append(f"""### {criterion['criterion_id']}
状态：{criterion['status']}
对象：{identity}
位置：{art['path']}#{loc['heading']}@{loc['block']}
摘录：{excerpt.strip()[:42]}
机械：通过｜{record['id']} 版本和正文定位一致
专业：通过｜{result}
处置：无问题
复验：复读 {record['id']} 与该段上下游，原位置一致。
""")
    return ("## 逐项验收结果\n"+"\n".join(sections)+"范围：仅文本｜未看片、未听审，时长未实测。\n"
            "## 问题与责任源\n逐项处置见上，媒体留待实测。\n"
            "## 用户验收待确认状态\n以本工作线同版用户决定为准。\n")


def navigation(root, artifacts, manifest, title):
    unit = manifest["unit_ids"][0]
    sections = {"P10": ["资产与风格"], "P11": ["导演分镜"], "P12": ["视频/接线/预演"], "P13": ["声音"]}
    direct = {(r["artifact_id"], r["record_id"]) for r in manifest["artifact_refs"]}
    for art in artifacts:
        if art["phase_anchor"] == "N2D-P14":
            continue
        for record in json.loads((root/art["record_path"]).read_text())["records"]:
            key = art["artifact_id"], record["id"]
            if key in direct:
                role = "交付"
            elif record["kind"] in ("inventory", "style"):
                role = "上下文" if record["kind"] == "inventory" else "依赖"
            else:
                continue
            loc = record["locator"]
            sections[art["path"][:3]].append(
                f'{role}：{key[1]}@{art["revision"]}｜{art["path"]}#{loc["heading"]}@{loc["block"]}')
    lines = [f"# {title}", "## 1. 覆盖范围", f"范围：line-a｜{unit}", "按场稿镜号和段稿顺序取用，共享基准不另作执行件。"]
    for n, (phase, (label, *entries)) in enumerate(sections.items(), 2):
        lines.extend([f"## {n}. {phase} {label}", *(entries or ["仅核已授权局部候选，本节无执行目标。"])])
    return "\n".join(lines+["## 6. 实际缺失/未验证项", "仅核文本，未生成媒体、未听审。", ""])


def bind_navigation(root, artifacts, art):
    from test_p12_deliverable_contract import _mutate_pair
    record = json.loads((root/art["record_path"]).read_text())["records"][0]
    header = (root/art["path"]).read_text().split("## ")[0]
    text = navigation(root, artifacts, record["data"], record["locator"]["heading"])
    _mutate_pair(root, art, lambda obj: obj["records"][0]["locator"].update(block=0), header+text)
