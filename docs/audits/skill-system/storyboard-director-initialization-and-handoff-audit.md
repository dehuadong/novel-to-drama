# 制作项目初始化与 P10—P14 交接审查

[#892](https://github.com/dehuadong/novel-to-drama/issues/892) · [总工单 #888](https://github.com/dehuadong/novel-to-drama/issues/888) · [整改设计](../../implementation/storyboard-director-initialization-and-handoff.md) · [上批 P10 报告](P10-visual-asset-reference-and-delivery-coverage-review.md)

审查基线为 45d7b59da77edaac6fe1f21f97d71bd9ecb70bd3。与 #889 之前的 82faebea 比，唯一增量为上批报告。对比 #742 首批 PR #743 的基线 e8a135b458613404e3f46abb2028082c38b8f3e5，GitHub 返回 126 个差异文件，其中总控 12 个，涉及三份注册与门禁 JSON 及九个脚本。总控入口与独立 P0-B 契约均无差异。当前制作门禁**不能证明交付符合用户决定**。同一份已编译的竖屏真人稿在改成横屏二维的故障样本里仍通过终审检查。仅限另一工作线的授权也能通过。建议阻止这两类结果进入正式验收。

## 1. 判据与证据等级

对照 [七维框架](../../standards/skill-system-comprehensive-audit-framework.md)、[四层协同](../../standards/skill-gate-method-collaboration.md)、[旧初始化方案](../../implementation/p0b-p10-production-decision-system-design.md) 和 [决定权设计](../../implementation/production-gates-and-decision-rights-design.md)。下文路径相对 [storyboard-director](../../../.agents/skills/storyboard-director)，跨包以技能名标识。行号指基线。

|历史依据|保留的决定及本次适用边界|
|---|---|
|#667、#669、#671，旧方案 72–84、115–120|固定背景和模板由规则负责。用户已有风格先核适用性。缺风格由 P10 形成专业推荐。旧方案第 80 行含平台和时长，按 #892 新决定撤出建项。未决要有责任方，不能把专业判断推回用户。|
|#670、#676，旧方案 138–152|不增生图或视频模型选择问卷。已有执行路径要保留来源。能力、真实账号权限、作品发布平台分属不同问题。|
|#702、#728，决定权设计 38–50|分镜交付、范围、授权、更换已定路径、批准内容变更、例外降级与实质风险取舍由用户决定。沉默不能解释为拒绝附件。|
|#892 §5–6|默认展示真人写实，用户确认表现形式与画幅。P10 风格另确认。既定 Seedance 2.5 路径可复用。时间来自剧情与分镜，单次上限来自注册表。|

以上追溯可定位的决定，不能从历史 PR 已合并推定某个作品已确认。缺来源的旧字段只标待核。S1 表示可能越权或放行错误交付，S2 表示可能错误询问、阻断或误判，S3 为维护成本。编号为本报告局部索引。

## 2. 从入口逐项反查到终审

|问题、维度、责任|原文或执行路径|证据、影响与处理|
|---|---|---|
|01 S1，D6/D7，总控|scripts/production_validation.py 309–321 只传 project。production_decisions.py 50–60 按请求键子集匹配|将原 authorization 限到 line-b / P10，经 update-state 写入，line-a 的 P10、P14 都返回 OK。另把 scope 凭证限定旧 revision 或 line-b，P10 也 OK。相反，直接跨线 compile 拒绝。授权检查需按决定类型核完整范围，不能以编译隔离替代。|
|02 S1，D2/D5，总控及 P10–P14|references/production-project.schema.json 95 起只细化 video_model。production_validation.py 311 把整份 production_spec 同决定值比较|只改配置画幅，P10 PARTIAL。同步更换配置和同值凭证，保持旧稿，P14 OK 且正文仍为竖屏真人。单改 16:9、二维加横屏、三维、混合、缺两键、空字符串加数值 123 均有漏检。medium、aspect_ratio 为实验键，当前没有统一契约。故障注入测试读取端，不代表正式变更命令能写入所有变体。|
|03 S2，D1/D5，总控与 visual-asset-prompt-design|SKILL.md 39–41 “目标媒介/画幅/时长”，P10 SKILL.md 33 及 references/style-library-fit-and-selection.md 9、24 “平台、目标时长”“媒介未明确”|旧口径允许延迟到风格筛选才问。只启用 P10 且规格为空的样本可 init 并取 T02。资源可读不等于可以使用默认推荐作正式选择。需前移用户确认，清理三处反向依赖。|
|04 S2，D2/D4，总控|SKILL.md 21–53、references/p0-production-tasks.md 1–7、production_state.py 157–207、214–258|预览无写入，apply 生成配置、状态及剧本摘要，open_questions 初值为空。首次 check 有三条 USER_DECISION_RECORD_REQUIRED。补齐三条后只剩 NO_INDEXED_RECORDS。初始无资产正常，缺决定不能通过猜测解决。T05 必须交代证据如何进入状态及恢复。|
|05 S2，D5/D6，总控与 shot-prompt-design|references/p0-production-contract.md 18–24、production-cli.md 35–50、production_resources.py 612–623、production_decisions.py 70–108|配置指向默认 seedance25 但缺匹配记录时 P12-T01 返回 NEEDS_DECISION。补 D-VID 后通过。应区分项目明确选择与已授权默认路径，沿用有效证据，禁止把默认写成用户原话。|
|06 S1，D2/D7，分阶段验收|production_validation.py 137–175、295–394，production_records.py 819–845，production_provenance.py 1–6|原夹具图1 block=0 时阶段检查与包编译通过，单取图1报 PROMPT_BLOCK_REQUIRED。修为首个正文块后四个目标均可编译。P13 仅有声线时 check OK，但申请 accepted 被 INCOMPLETE_PHASE_DELIVERY 拒绝。P14 样本 REVIEW 保留 needs_user_review，状态转换仍可通过。应分别呈现结构、可提取性、人工未决与签收资格。|
|07 S2，D3/D5，验收索引|references/production-phase-validation.md 26–27 仍写“按需”“七段式视频正文”，production-cli.md 100 称“按需项目检查入口”|应明确动作触发与签收检查时点，P12 由当前专业模板裁定九标题与条件正文。此处只修引用设计，不接管 #822。|
|08 S3，D4，总控|references/resource-registry.json、task-definitions.json 首五项，production_resources.py 51–178、602–634|五任务各带完整交付契约。资源独取必需，连续会话重复装配有成本。优先保留独取和版本一致性，未证明安全前不删依赖。|

### 2.1 总控清单及实际装配

Git 跟踪 25 文件，共 21,064 行。入口 1、参考 11、脚本 13。以下为按初始化交接责任划分的核对表，未把脚本无关分支计为逐行语义验收。

|定位|核查结论|
|---|---|
|SKILL.md 1–20、21–53、55–80、82–97、98–110|保留独立外部输入、五任务、八专业包分工、局部直接路由及禁止越权。第 23 行含现有产物，第 53 行续作清单省略它，第 87 行重新要求。统一恢复入口并指明实际要打开的配对文件。|
|references 下 p0-production-contract.md 1–34、35–76、77–115，p0-production-tasks.md|区分初始化配置、固定目录及正文来源。T03 生成规划，不预建全部成果。已有目标由 init 拒绝覆盖，恢复须走读、比较和授权更新。|
|production-workflow-anchors.md 1–25、26–58，p11-horizontal-routing.md，production-phase-validation.md，production-cli.md|横向按原任务与相位恢复。索引只路由，不产生执行许可。检查 07 的旧口径，保留共享读取、明示引用及停点。|
|production-project.schema.json、production-state.schema.json、mechanical-gate-contract.json、resource-registry.json、task-definitions.json|配置与状态分离。37 项门禁、213 项资源、53 项任务为全注册表分母。不可按某个错误码出现次数推断授权有效。16 个总控路径资源独取均非空。|
|scripts 下 production.py 725–752、production_runtime.py、production_resources.py、production_gate_contract.py|查命令入口、技能根发现、条件资源与诊断。仅启用 P10 时 P11-T01 可读，check P11 返回 PHASE_OUTSIDE_PART。读取方法与执行分开。|
|production_state.py、production_decisions.py、production_migration.py、production_recovery.py|检查配置位置、外部脚本只读、作用域、已验收重开和现场恢复。迁移及恢复不得补造用户决定。旧工程迁移未在本样本实跑。|
|production_records.py、production_project.py、production_compile.py、production_provenance.py、production_validation.py|按配对发布、查询、定位、编译、来源头、逐阶段重算追踪。来源头只证明标签与定位条件，不能证明内容真实。影响分析保留 #891 的旧值反例。|

P0-B T01–05 依次返回 7,369、8,292、7,479、7,336、7,357 个 Unicode 字符。每次含 7,245 字符交付契约，T02 另含 733 字符模型引用。共 37,833，按同版资源 ID 去重为 8,853。不是计费 token。T02 自身 314 字符，注册副本换成合法 T01 或父入口后分别读出 124、909 字符，改不存在的 T09 得 ANCHOR_MISSING。仅保留标题仍可由 extract 返回非空字符串。定位成功须再对照任务语义与段落边界。

按 task-definitions 的 P0-B 和纵向任务 29 项，取 context_choices 笛卡尔积，可选项追加省略，直接调用 production_resources.task。只缓存注册表与同版资源读取，逐返回核非空、ID 唯一及依赖顺序。无项目上下文共 303,259 次，270,418 返回，32,841 需要决定。其中 P10 为 303,143 次，32,772 需要决定。另 69 次为 P12 五任务和 P14-T04，补项目及决定后 69/69 返回。另逐键删除必填、以整数 1 替换、加 bad 键及传数组，共 161 次，INVALID_CONTEXT 83、CONTEXT_REQUIRED 48、INVALID_TASK_CONTEXT 29、NEEDS_DECISION 1。未穷举自由文本、外部 24 项专业任务和全部工程状态组合。
## 3. 同一隔离项目的交付与拒收

使用 tests/test_p12_deliverable_contract.py 的夜渡茶棚文本及 test_i03_end_to_end.py 的后期和交付扩展。所有凭证为测试数据，未代表真实用户。夹具生成器只向暂存区供给产物，项目从 init 开始。候选状态通过 update-state --staging-dir 发布，逐阶段检查全 PASS 后才请求正式状态转换，转换内部重算门禁。未直接给正例写入 accepted。负例直接注入的状态只用于测试读取端。工程 i02-demo，line-a，script-r1，场 SC000001，产物 r1。

配对文件均在下表目录的 line-a 下，记录位于 records/line-a/阶段/同相对路径.json。按 state.artifacts 的 record_path 取记录，核 document.path、版本及摘要，再循 locator 与 uses 打开原句。不能以首条记录覆盖整份文件的内容审查。

|目录与文件|记录数与最小定位|交接实物与限制|
|---|---|---|
|P10-assets/inventory.md|1，INV|林晚、周砚、渡口茶棚、油纸账簿，图1–4。查询四个 image_target。清单是夹具简稿。|
|P10-assets/style.md|1，STYLE|真人实景暖灰，分支 live-action。与筛选代码 live_action 需显式映射。仅一个槽决定，不能证明完整风格转译。|
|P10-assets/characters/protagonists.md|4，CHAR-1-T、CHAR-2-T|图2、3 对应四格母版，取各标题首块。母版纸面布局 16:9 不等于成片画幅。|
|P10-assets/scenes.md|2，SCENE-1-T|图1 木桌与北侧门，首块可编译；原 block=0 是 06 反例。|
|P10-assets/props.md|2，PROP-1-T|图4 合拢账簿，独取成功。|
|P11-storyboards/SC000001.md|1，BOARD|两个 5 秒镜头、三个相位。用户夹具明确仅文字，未用缺面板倒推选择。|
|P13-audio-prompts/voice-profiles.md|2，VOICE-CHAR-1/2|P12 发布时已登记两人声线。核周砚固定声线与后期内心声。|
|P12-video-prompts/SC000001-wiring.md|1，SEG-PLAN|图号与目标接线，缺文件时检查拒绝。|
|同目录 SC000001-previs.md|1，SEG000001-PREVIS|预演稿与镜头对应，未生成图像。|
|同目录 SC000001-video.md|4，SEG000001、SE-S01 至 S03|正文为 9:16、真人实景写实，10 秒。P13 使用 SE-S03，不能重复生成对白。|
|P13-audio-prompts/SC000001-audio.md|4，AUD-OS-1 等|周砚“账册不能给他看。”落在 7.8–9.6 秒。音频检查计 9 条、1 段、linked_records=0，不据此宣称每条已核。配乐起点同时写 7.8 秒和 9.6 秒后，需专业复核。|
|P14-delivery/delivery.md|1，DELIVERY|编译覆盖 12/12 个声明目标，即剧本与 11 份上游文件各首条。不能推出每个对象都在覆盖表内。|
|同目录 review.md|1，REVIEW|DLV-09 保留 needs_review。未实测媒体，未获用户签收。|

### 3.1 故障回放与恢复

- 正例合计 13 对、25 条记录。P10–P14 各 6、8、10、12、14 项检查通过。分别移走 inventory、场分镜、wiring、voice-profiles、delivery 的 MD 后，对应阶段均报 SOURCE_MISSING，逐个原字节恢复后均回 OK。恢复命令、检查、查询及编译只读对照，29 文件摘要一致。
- 单独移除 scope、production_requirements、authorization 或 storyboard_artifact，终审均 PARTIAL。移除 video_model 则 ERROR。更改剧本修订号得 STATE_SCOPE_MISMATCH，错线编译 PROJECT_SCOPE_MISMATCH。重复决定 DECISION_ID_DUPLICATE，重复产物 DUPLICATE_ARTIFACT，混类 INVALID_DELIVERY_PATH，错版及空证据 SCHEMA_INVALID，Agent 来源 DECISION_SOURCE_NOT_USER。恢复快照后重检 OK。
- 通过 match_video_requirements 对 seedance25 仅传 planned_generation_duration_ms，29,999 和 30,000 未超限，整体 partial，30,001 报 MODEL_DURATION_EXCEEDED。注册表 1951–1966 与 2006–2018 属不同路径，禁止借用另一条的 45 秒。
- 只读“看看镜头太平的原因”依入口 94 行定位原镜，不写回。“改一下”多目标无法消歧先问范围。“只改这段措辞”回当前产物，改机位返回摄影责任方。设计、诊断、局修、独审与暂停返回对照 test_production_runtime.py 410、507、713 及 test_production_natural_routing_contract.py。此为规则和自动测试证据，未取得独立会话自然语言工具轨迹。

### 3.2 重放方法

在基线仓库根用 Python 3.10+ 运行下列代码。保持 tests 可导入，勿对真实项目运行。前半是修正定位后的正例，末尾两次 P14 成功是当前缺陷的复现条件。整改后应分别拒收。复查 06 时移除首块修正并观察首个 image 失败，单独保留未修定位的检查路径作对照。

```python
import json, sys, tempfile
from pathlib import Path
sys.path.insert(0, "tests")
import test_p12_deliverable_contract as t
import test_i03_end_to_end as e
from test_production_acceptance_gates_728 import user_decision as decision

tmp = tempfile.TemporaryDirectory()
base = Path(tmp.name)
root, stage, inp = base/"project", base/"stage", base/"input.json"
root.mkdir()
cfg, state = root/"production-project.json", root/"production-state.json"
def run(*args, data=None, status="OK"):
    if data is not None:
        inp.write_text(json.dumps(data), encoding="utf-8")
        args += ("--input", inp)
    proc = t.run_cli(*args, "--config", cfg)
    obj = json.loads(proc.stdout)
    assert obj["status"] == status, obj
    return obj.get("result")
def load():
    return json.loads(state.read_text(encoding="utf-8"))
def check(phase, status="OK"):
    return run("check", "--phase", phase, "--workline", t.WL, status=status)
def compile_one(kind, aid, rid):
    return run("compile", kind, "--artifact", aid, "--record", rid, "--workline", t.WL)

project = t.config_dict()
project["scope"]["authorization_note"] = "fixture only"
model = dict(model_key="seedance25", source="default_execution_path")
spec = dict(aspect_ratio="9:16", medium="live_action", video_model=dict(model, decision_id="D-VID"))
project["production_spec"] = spec
(root/"script.md").write_text(t.SCRIPT, encoding="utf-8", newline="\n")
run("init", data=project)
assert not cfg.exists() and not state.exists()
run("init", "--apply", data=project)
run("recover")
check("P10", "PARTIAL")
run("task", "N2D-P12-T01", "--workline", t.WL, status="NEEDS_DECISION")
scope = dict(project=t.PROJECT)
s = load()
s["decisions"] = [decision("D-"+k,k,v,scope) for k,v in
                  [("scope","all"),("production_requirements",spec),("authorization","fixture only")]]
run("update-state","--apply",data=s)
check("P10","PARTIAL")
s["decisions"].extend([decision("D-VID","video_model",model,scope),
    decision("D-B","storyboard_artifact",False,dict(scope,phase="P11",workline=t.WL))])
run("update-state","--apply",data=s)
run("task","N2D-P12-T01","--workline",t.WL)
arts = t.build(stage)["artifacts"]
for a in arts:
    if a["phase_anchor"] == "N2D-P10":
        t._mutate_pair(stage,a,lambda obj: [r["locator"].update(block=1)
            for r in obj["records"] if r["kind"]=="image_target"])
e.augment(stage,dict(artifacts=arts))
for phase in project["scope"]["enabled_phases"]:
    s = load()
    s.update(current_phase=phase,status="in_progress")
    known = {a["artifact_id"] for a in s["artifacts"]}
    s["artifacts"] += [a for a in arts if a["artifact_id"] not in known and
        (a["phase_anchor"]=="N2D-"+phase or (phase=="P12" and a["artifact_id"]=="p13-voice"))]
    run("update-state","--apply","--staging-dir",stage,data=s)
    if phase=="P10":
        for aid,rid in [("scenes","SCENE-1-T"),("protagonists","CHAR-1-T"),
                        ("protagonists","CHAR-2-T"),("props","PROP-1-T")]:
            assert compile_one("image","p10-"+aid,rid)["prompt"]
    checks = check(phase)["checks"]
    assert all(c["status"]=="PASS" for c in checks)
    print(phase,len(checks))
    next(x for x in s["phases"] if x["phase"]==phase).update(lifecycle="accepted",review_status="accepted")
    run("update-state","--apply",data=s)
compile_one("package","p14-delivery","DELIVERY")
run("recover")
saved = state.read_bytes()
s = load()
s["decisions"][2]["scope"].update(phase="P10",workline="line-b")
run("update-state","--apply",data=s)
check("P14")
state.write_bytes(saved)
spec.update(aspect_ratio="16:9",medium="animation_2d")
s = load()
s["decisions"][1]["value"] = spec
cfg.write_text(json.dumps(project),encoding="utf-8")
state.write_text(json.dumps(s),encoding="utf-8")
check("P14")
print(compile_one("video","p12-video","SEG000001")["prompt"][:28])
tmp.cleanup()
```

## 4. 验收边界

|层级|结论与后续责任|
|---|---|
|单批|两文记录证据与整改方案，运行时未变。问题 01–08 均未实施。|
|整包|25 文件按责任核对，29 项纵向装配量测覆盖当前声明条件。未完成首次治理前差异的逐对象语义核验、横向 24 任务全组合及所有脚本分支的语义复验。不得签收整包。|
|跨阶段|同一文戏项目完成正例、缺件拒收和恢复。未覆盖多工作线共享授权全组合、多集、全套面板与真实媒体。P13 音乐语义归声音专业复核。|
|历史补验|#888 §2 的入口、包内简称、跨包光学引用和实物分开核查。引用检查与回归只证明现有断言。合法父锚漏检已在本包复现，对 inspect_reference_text 注入八例，正确简称、全名和中文紧邻正确简称均无报错，完整路径错锚和错包分别报 REFERENCE_ANCHOR_COUNT_0、MISSING_REFERENCE_TARGET。简称错锚、中文紧邻错锚和不存在的简称文件均漏检。等长替换等其余旧变体归共同验证器补验。#889 旧样本三项未核可通过三条决定消除，不能据此关闭 #891。|
|合并与恢复|按 #892 核两文件、树、CI 路径及复测。出现证据漂移回到同版暂存项目，重新核对受影响结论。执行记录留工单。|

无独立签收依据的项目保留未决。不得把夹具通过当成作品通过，亦不得据静态复核断言真实用户曾被越权操作。
