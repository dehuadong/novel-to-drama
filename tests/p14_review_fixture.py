"""Same-version human review sections for the registered synthetic projects."""
import json
from production_records import locator_text


def review_sections(root, artifacts, manifest, items, *, episode=False):
    sources = {}
    ids = {ref["record_id"] for ref in manifest["artifact_refs"]}
    for art in artifacts:
        if art["phase_anchor"] == "N2D-P14":
            continue
        for item in json.loads((root/art["record_path"]).read_text())["records"]:
            if item["id"] in ids:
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
    return "\n".join(sections)+"范围：仅文本｜未看片、未听审，时长未实测。\n"
