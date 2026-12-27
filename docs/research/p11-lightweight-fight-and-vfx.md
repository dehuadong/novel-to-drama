# P11 动作与视觉特效专项研究

[治理总单 #1094](https://github.com/dehuadong/novel-to-drama/issues/1094) · [研究单 #1095](https://github.com/dehuadong/novel-to-drama/issues/1095) · [职责与迁移设计](../implementation/p11-lightweight-fight-and-vfx-design.md)

## 1. 研究结论与证据边界

用户要求先完整移植指定仓库，再做适配，输出适配为可直接采用的 P11 动作分镜提示词。研究对象是[本仓固定主线](https://github.com/dehuadong/novel-to-drama/tree/24d39c8edfa9b8f6db00955713f4971dc7329331)与 [AIZAO Aloong 署名的 dehuadong/fight-scene-director 指定版本](https://github.com/dehuadong/fight-scene-director/tree/6265df37ae701449ef672f46db65ab15c4af9fc2)。只依据这个副本，不追溯其他分支或上游。

建议先取得一份可独立安装、可对照的完整原版，再将适配限于真正不同的输入权限、输出用途和项目调用。动作编排可以共用一条因果链。非战斗显形、空间变化和转场画面另有设计对象，不能随旧玄幻包一起撤走。仅按技能数量合并会遗漏两个问题：动作包单独执行要付出多少公共流程成本，以及谁给用户交付最终可复制的内容。

证据限固定树、正文、路由、实际资源装配及现有测试能证明的范围。原版没有本仓项目登记、逐镜回传和独立终审。共同覆盖某类题材不证明所有复杂任务效果相当。本文不判定移植成功、真实生成质量或旧总体验收通过。

### 分清专业能力与事实来源

指定仓库把摄影与动作编排放在同一资源中。重击改变人物距离，拉远让观众看清位移，停稳时机决定下一次切镜。把这三步分给三个技能再组装，会让动作导演只剩行动摘要。项目可以给出入口位置、固定摄影风格、已批准的前后切点；整段内部的路径、机位、节奏和特效仍由动作导演一次设计。给一个明确的终点，不应要求先有通往终点的完整分镜。

同一个技能的直接调用与项目调用都以完整动作分镜为交付目标。项目额外需要的是既有版本、登记和相邻镜衔接。原版独立视频输出用于移植对照，适配后的专业独立性用脱离其他技能仍能交出完整分镜来验证。既有治理验证过装配和契约，未直接证明这一点。当前实测限动作路径，不据此推断其他包都已达标或都需重做。

## 2. 完整移植的对照物

源树 `dcd1bf5a8627ef0a302e51fe5d88dabba409f14d`。下表路径相对上述指定版本，区间为原文行号。十项都纳入首次移植。右栏仅用于之后的适配，不得据此先删文件。

|源文件和原任务|原有行为、触发和边界|适配取舍及核验位置|
|---|---|---|
|.gitattributes|文本识别与 Markdown、YAML、TXT 的 LF|原树保留，核 Git 对象，不把换行规则施加给整个制作仓|
|README.md，主要功能、使用方式、安装、语言说明|安装目录、显式调用、语言及许可入口|保留为安装说明依据，运行无需读它|
|LICENSE.txt|署名与许可全文|随原版及衍生分发件携带，检查打包清单，技能说明不承载来源沿革|
|agents/openai.yaml|界面名称、默认请求、禁止隐式调用|先原样验证显式入口，项目由宿主按任务明确选择。不能仅凭描述期待自动触发|
|[SKILL.md](https://github.com/dehuadong/fight-scene-director/blob/6265df37ae701449ef672f46db65ab15c4af9fc2/SKILL.md) 1–49|先看图文，区分已有图、制图、直接设计、不明、修订。内部英文，交流随用户，可复制部分中文|保留顺序、语言和按需读取。归属信息在衍生版分发说明及许可中保留。独立设计无需项目配置|
|[interaction-routing.md](https://github.com/dehuadong/fight-scene-director/blob/6265df37ae701449ef672f46db65ab15c4af9fc2/references/interaction-routing.md) 5–101、102–154|固定中文引导、五类基础缺口、内部信息池、至多三个不重叠关键追问、受托默认|已知不问。独立交互保留，项目给定事实优先，不能把十八项内部检查变为用户表单|
|[choreography-and-camera.md](https://github.com/dehuadong/fight-scene-director/blob/6265df37ae701449ef672f46db65ab15c4af9fc2/references/choreography-and-camera.md) 5–53、54–93|资产分权、强度、角色差异、动作载体、空间推进、攻防循环|直接调用和进入项目都完成整段动作分镜，含摄影、调度、剪辑与动作特效|
|同文件 94–148、149–206|15/30 秒密度、两次重击的不同叙事用途、观察任务、近战/远近/远远/群战、术法召唤变形、能量光与环境|保留独立完整方法。受托节奏建议不覆盖项目结果。特殊光效与已有视觉设定逐项核对|
|[trajectory-workflow.md](https://github.com/dehuadong/fight-scene-director/blob/6265df37ae701449ef672f46db65ab15c4af9fc2/references/trajectory-workflow.md) 5–54、55–103|三条个性化制图提示、通常制作两图、返图图例与路径解释、两个固定起手句|完整保留两个方向，轨迹仅有需求时读。独立制图提示不自动生成或登记图片|
|[output-format.md](https://github.com/dehuadong/fight-scene-director/blob/6265df37ae701449ef672f46db65ab15c4af9fc2/references/output-format.md) 5–60、61–90、91–122|六标题上段、两行镜头、节奏下段、静默复核及整体重写|原版核双段全文。适配后直接写 P11 逐镜正文，保留节奏调整和整段重写，不维持视频稿分支|
|[examples.md](https://github.com/dehuadong/fight-scene-director/blob/6265df37ae701449ef672f46db65ab15c4af9fc2/references/examples.md) 5–26、27–57、58–93、94–108|制图三例、直接近战、轨迹压缩、跟拍切镜和真一镜|需要具体格式、节奏、密度或连续摄影对照时才读。更换人名、地形和配色仍要成立|

**原文的适用边界。** 直接设计常规最短路径是入口、编排和输出，合计 377 行、26,966 个 Unicode 字符。交互转场需要话术时加读交互，轨迹制作涉及引导和个性化示范时加读对应资源。六份 Markdown 共 742 行。不能宣称每个请求都只读三份。

**原版内部需要明确的优先级。** 入口允许补基本信息，交互资源将默认限定于委托项。采用后者限制，防止补造剧情。原例中的速度、颜色和胜负仅代表示范。固定起手句、图形排除和双段输出用于核对原版。适配后将控制意图直接落实到镜头中。时长和镜数只在特定节奏条件下相关，不能转成全项目硬门。

## 3. 现有调用到底重在哪里

本仓三个目录合计 28 份 Markdown、3,503 行。以 tests/test_n2d_resources.py 所用的 production_resources.task 读取真实返回值，按 resources 逐份累加 len(content)，不计 JSON 封装、项目正文、外部图片和模型内部开销。下表的本专业列只取相应 n2d-p11-real-、n2d-p11-martial-、n2d-p11-fantasy- 前缀。计数用于定位依赖，语言不同，不能按字符折算 token 或成本。

|设计入口与唯一附加条件|资源数|全部字符|本专业字符|
|---|---:|---:|---:|
|realistic-combat-design/SKILL.md#N2D-P11-REAL-T01，空上下文|9|39,603|18,411|
|同入口，body_motion=true|13|62,715|29,695|
|martial-combat-design/SKILL.md#N2D-P11-MARTIAL-T01，空上下文|10|39,061|14,241|
|同入口，character_style=true|12|51,856|27,036|
|fantasy-combat-design/SKILL.md#N2D-P11-FANTASY-T01，空上下文|6|27,424|9,674|
|同入口，spell_energy=true|8|33,945|16,077|

**两层调用不可混算。** storyboard-development/SKILL.md#N2D-P11-T03 在 style_fit=false 下，依次以 real_action、martial_action、fantasy_action 为开关，000、001、010、011、100、101、110、111 返回 19,175、19,262、19,268、19,355、19,257、19,344、19,350、19,437 字符。三项全开只追加三个入口共 262 字符。后续独立执行各专业才有上表的开销。写实基础路径中公共交付契约 10,622 字符、横向调用契约 3,890 字符、专业模板与审查 13,166 字符。只合并路由表无法减少这些读取。多任务共用输入未测去重成本，不加总为单镜成本。

可在上述主线仓库根目录复核，测试辅助导入只用于开发测量。

```python
import sys
sys.path.insert(0, "tests")
from test_n2d_resources import task
from itertools import product

for key, condition in (("REAL", "body_motion"), ("MARTIAL", "character_style"), ("FANTASY", "spell_energy")):
    for ctx in ({}, {condition: True}):
        parts = task(f"N2D-P11-{key}-T01", context=ctx)["resources"]
        print(key, ctx, len(parts), sum(len(p["content"]) for p in parts),
              sum(len(p["content"]) for p in parts if p["id"].startswith("n2d-p11-" + key.lower() + "-")))
for flags in product((False, True), repeat=3):
    ctx = dict(zip(("real_action", "martial_action", "fantasy_action"), flags))
    parts = task("N2D-P11-T03", context=dict(ctx, style_fit=False))["resources"]
    print(flags, len(parts), sum(len(p["content"]) for p in parts))
```

## 4. 旧资源逐组处置

下表覆盖三个入口与全部 25 份内部资源。文件名相对各包 references，省略 .md。独立保留旧能力不代表项目仍运行旧任务。旧包本身也读公共资源，单纯移动目录不能证明脱离成功。

|旧包及文件|必须在新路径上能办到|不作为新包常驻内容及原因|
|---|---|---|
|realistic-combat-design 的 SKILL、core、motion-and-feedback|核动因、受力支撑、接触与落空、惯性、失衡到重新稳定。虚构表演保持非实操|从前一结果设计下一动作即可，不另搬身体知识讲义|
|同包 camera、multi-person-scene-design、realistic-combat-style-index、templates-and-review|核观察重点、多人关系、姿态与损伤跨镜。动作导演在两种调用下均完成摄影设计|镜头百科、风格目录、整套工作流模板留旧包|
|martial-combat-design 的 SKILL、core、movement-and-weapon-choreography、character-martial-styles|角色技法差异、武器归属与状态、起落支点、空中方向、能力边界|将武学特点写成行动选择和动作结果，不迁招式或人物风格词库|
|同包 camera-and-impact、group-action、martial-combat-index、scene-and-visual-style-presets、templates-and-review|焦点、交接、空间压力、群体关系、关键反馈可见|沿用动作核心、批准风格及项目回传，避免另一个摄影和风格正本|
|fantasy-combat-design 的 SKILL、core、spell-and-energy、arsenal、camera-and-close-action|媒介、触发者、对象、作用窗口、身体和法器前后态|动作导演自行设计攻防及其显现，非动作异象由特效技能处理。无证据不增能力、代价或胜负|
|同包 battlefield、scale-and-domains、sword-swarms-and-formations、ultimate-arrays|群体来源、数量范围、阵形、领域边界、内外差异、作用与解除|复杂阵法和持续多目标是替代风险，必须以实例验证，不能用“支持法术”勾销|
|同包 ink-vfx、presets、templates-and-review|水墨媒介、遮挡、空间反馈和状态。保留旧记录可读性|纯风格不建立领域事实。保留动作特效能力，解除对旧模板文件的依赖，预设不作为普遍答案|

## 5. 最早可能出错的位置

|证据与状态|影响及优先级|设计要求|
|---|---|---|
|[分镜入口](../../.agents/skills/storyboard-development/SKILL.md) 46–55、121 行，[总控条件](../../.agents/skills/storyboard-director/references/task-definitions.json) 1037–1110 行|高。现行 fantasy_action 包含非战斗现象，历史 true 不能直接解释为战斗|先分辨事件目的和控制对象，保留旧版解释|
|[资源注册](../../.agents/skills/storyboard-director/references/resource-registry.json) 430–438 行，[旧模板](../../.agents/skills/fantasy-combat-design/references/templates-and-review.md) 80 行|阻断直接移除。特效设计记录依附旧包，武侠模板也引用它|先迁唯一定位，核真实装配后撤默认依赖|
|[专业审查](../../.agents/skills/storyboard-development/references/professional-review-contract.md) 38–40 行，[逐镜回传](../../.agents/skills/storyboard-development/references/storyboard-and-state-templates.md) 65–89 行|高。仅换入口会使审查仍追旧任务，或出现虚构实例|保留逐镜摘录、判断和实际版本，独立输出不产生项目验收|
|[生产记录](../../.agents/skills/storyboard-director/scripts/production_records.py) 543 行、[资源解析](../../.agents/skills/storyboard-director/scripts/production_resources.py) 110–118 行、[来源](../../.agents/skills/storyboard-director/scripts/production_provenance.py) 27 行、[开发检查](../../scripts/skill_validation.py) 107–109 行|高。编号、登记、入口发现均有既有约束。九项旧任务和历史专业审查不能整体改名|把历史读取与当前可执行任务区分。逐处验发现、登记、回放和拒绝，不能放宽为任意编号|
|[视频唯一模板](../../.agents/skills/shot-prompt-design/references/video-prompt-template.md) 1–50 行与原独立输出|阻断直接拼接。独立空参考栏与项目实际挂载、控制图、时间和镜头结构语义不同|直接输出分镜，禁止新增独立视频稿及六转九转换器。P12 从分镜编译|
|原版默认与本仓事实源|高。委托下的动漫风格、胜负、15 秒和发光处理可能改变已批准的真人写实、开放结果或无光幻象|先原样建立基线，衍生版逐项覆盖，例外和反例见设计|

判断依据沿用[开发规范](../../AGENTS.md)、[七维框架](../standards/skill-system-comprehensive-audit-framework.md)、[四层协同](../standards/skill-gate-method-collaboration.md)、[源镜与生成段职责](../implementation/p11-p12-direction-and-generation-plan-design.md)、[生产板与预演](../implementation/p11-p12-production-storyboard-and-previs-design.md)及[终审边界](../implementation/p14-quality-control-and-delivery-separation-design.md)。证据支持设计替换路径，尚不足以直接停用三个旧包。
