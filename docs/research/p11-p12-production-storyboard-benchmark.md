# P11 生产故事板、P12 投喂与终稿预演对标研究

[研究工单 #969](https://github.com/dehuadong/novel-to-drama/issues/969) · [整改设计](../implementation/p11-p12-production-storyboard-and-previs-design.md) · 2026-12-23

## 1. 范围与判定

对照 [参考库固定版本](https://github.com/lixiaoxiao9888-create/manju-laoli-skill/blob/cbc8e437bf3404b8dad4c0694977e1b954f08127/short-drama-director/SKILL.md) 与 [本仓主线](https://github.com/dehuadong/novel-to-drama/blob/b972eaf555c5787ba363eaecd09bb2bed6443e82/AGENTS.md)。沿用[阶段执行研究](manju-laoli-stage-execution-and-state-checks.md)和[交付契约研究](manju-laoli-delivery-contract-and-stage-audit.md)，本次追问一格画面如何从源镜进入实际投喂稿，再如何从终稿反查。限定制作侧，未审剧本开发及动作专业包内部算法。

最大差距在应交范围的来源。参考方案先有段和镜，再逐段交板。本仓可以先选少量镜，再把选择集合作为覆盖分母。仅增加“必须有面板”仍会漏镜。第二个差距是产物的使用方向。制作板向前驱动编写，终稿预演向后检查转译结果。镜数相同不能证明内容重复，也不能证明已承接。

## 2. 参考方案的实证链

|环节及依据|输入、方法与交付|核实边界与下游|
|---|---|---|
|开场 [short-drama-director/SKILL](https://github.com/lixiaoxiao9888-create/manju-laoli-skill/blob/cbc8e437bf3404b8dad4c0694977e1b954f08127/short-drama-director/SKILL.md#L220)、[check_locks](https://github.com/lixiaoxiao9888-create/manju-laoli-skill/blob/cbc8e437bf3404b8dad4c0694977e1b954f08127/short-drama-director/scripts/check_locks.py#L201-L205)|用户选择黑白故事板或暂不需要，锁来源与证据。区分资产板式和故事板开关。多段先明确能力、衔接策略和限制|锁核有效决定。关闭时总控明列两项豁免，未选不能推成关闭。锁值本身不代表产物已交|
|段缝 [segment-splicing](https://github.com/lixiaoxiao9888-create/manju-laoli-skill/blob/cbc8e437bf3404b8dad4c0694977e1b954f08127/short-drama-director/references/segment-splicing.md#L20-L99)、[validate_seedance_segment_map](https://github.com/lixiaoxiao9888-create/manju-laoli-skill/blob/cbc8e437bf3404b8dad4c0694977e1b954f08127/sd-qc-engine/scripts/validate_seedance_segment_map.py#L110-L145)|明确换机位硬切或末尾稳停等衔接策略，按边界确认进出场和相邻段接续。分镜落实出口，投喂层按真实可用材料衔接|段表脚本核段身份、镜集合、时长等结构，不产生导演判断。不要由存在脚本推定每次生产已调用|
|文字分镜 [sd-storyboard-engine/SKILL](https://github.com/lixiaoxiao9888-create/manju-laoli-skill/blob/cbc8e437bf3404b8dad4c0694977e1b954f08127/sd-storyboard-engine/SKILL.md#L155-L157)|承接导演、表演、调度与资产。逐镜场景、画面内容、状态、光影、色调、台词、重音、人声、音效。确无内容显式表达|分镜逐镜硬自检，视频提示词栏位通过不能替代。场景、动作和声音均需去向|
|生产板 [storyboard-sheet](https://github.com/lixiaoxiao9888-create/manju-laoli-skill/blob/cbc8e437bf3404b8dad4c0694977e1b954f08127/sd-storyboard-engine/references/storyboard-sheet-template.md#L29-L73)、[纯图模板](https://github.com/lixiaoxiao9888-create/manju-laoli-skill/blob/cbc8e437bf3404b8dad4c0694977e1b954f08127/sd-storyboard-engine/references/storyboard-sheet-template.md#L90-L125)|每段独立，格回指源镜及相位。入口、过程、接触、顶点、结果、反应、出口按动作选取。横版 16:9 纸面，纯白底、极细纯黑线，无色、灰洗、阴影、文字、箭头或编号。标注版只沟通|[出图标准](https://github.com/lixiaoxiao9888-create/manju-laoli-skill/blob/cbc8e437bf3404b8dad4c0694977e1b954f08127/sd-storyboard-engine/references/storyboard-sheet-template.md#L173-L179)要求多镜叙事、打戏、重场，单镜过场可说明豁免，用户点名必出。清单逐段列版式与格数，不能跨段共用|
|剧情格 [plot-deduction](https://github.com/lixiaoxiao9888-create/manju-laoli-skill/blob/cbc8e437bf3404b8dad4c0694977e1b954f08127/sd-storyboard-engine/references/plot-deduction-grid.md#L95-L109)|按场推演起承转合，重场、多人互动、点名触发。按情节选 4、6、9 格|纯过渡、空镜等逐场说明。场级节拍与生产镜数分别核，不互相抵扣|
|投喂 [sd-feed-engine/SKILL](https://github.com/lixiaoxiao9888-create/manju-laoli-skill/blob/cbc8e437bf3404b8dad4c0694977e1b954f08127/sd-feed-engine/SKILL.md#L63-L83)、[逐格交接](https://github.com/lixiaoxiao9888-create/manju-laoli-skill/blob/cbc8e437bf3404b8dad4c0694977e1b954f08127/sd-storyboard-engine/references/storyboard-sheet-template.md#L161-L169)|逐格将相位、站位、视线写进时间轴。导演意图转成可见动作和构图。面板号、状态语法、出口标签退出投喂正文|文字承接必做。实际纯图可单独入册，按段标用途，默认不挂。出口构图供段缝判断，不能冒充已有截图|
|终稿预演 [p45-previs](https://github.com/lixiaoxiao9888-create/manju-laoli-skill/blob/cbc8e437bf3404b8dad4c0694977e1b954f08127/sd-storyboard-engine/references/p45-previs-storyboard.md#L29-L95)|分镜技能提供方法，投喂稿完成后另交附件。逐段核验目标、风险、预演绘图提示词、看图三点。逐格标段内镜号与景别，写位置、朝向、视线、动作、机位、光源|用于人工检查，不占视频槽。错误由格追到终稿镜行、调度或资产。未见图不能报通过看图。长项目简化必须逐段说明|
|交付 [audit_contract](https://github.com/lixiaoxiao9888-create/manju-laoli-skill/blob/cbc8e437bf3404b8dad4c0694977e1b954f08127/short-drama-director/scripts/audit_contract.py#L402-L461)、[check_p45](https://github.com/lixiaoxiao9888-create/manju-laoli-skill/blob/cbc8e437bf3404b8dad4c0694977e1b954f08127/sd-storyboard-engine/scripts/check_p45.py#L103-L226)、[run_stage](https://github.com/lixiaoxiao9888-create/manju-laoli-skill/blob/cbc8e437bf3404b8dad4c0694977e1b954f08127/run_stage.py#L87-L89)|总审识别 CT4-SBD、CT5-P45，专项查段、四项、六问、占位、镜号、景别。--segments 给出应交段数，--feed 传实际投喂稿|总审靠文字指纹及站位、场景模式推断。多段计数分支没有独立拦截。显式未附文字可能通过，不能核实每份附件。阶段调用此处只传文件，不能推定完成跨稿复核|

### 冲突的判读

- 模板旧条按相位拆格，修订条按镜数定格，且允许注明合并理由。采用修订优先，保留相位在镜内的完整顺序。合并不能删源镜。终稿预演与生产板的例外分别裁决。
- 总控开场第八项统管两板，附件专章强调默认附及风险硬门。总控关闭优先，启用后按专业模板和高风险条件执行。显式关闭与旧版“只交 P11 文字”的作用域不同。
- 纯图模板默认关闭挂载，第八节允许入册。两者分别约束默认动作和可用能力。纯黑线画面只能检查构图等，不承担实拍色彩或明暗证据。
- 生产登记的七节结构证明一个项目的操作顺序。不能把登记中的资产板式、场景方案或旧选项序号当成新版开场第八项的用户授权。

## 3. 生产登记与脚本实测

经授权材料的九份分集登记均列 P3 故事板、P4.5 与专项检查。首份登记分三段，8、7、11 格对应 26 镜，另列三场剧情格。终稿三组，预演仍为 8、7、11 格，记录一次动作描述告警及处置。另一登记记录过面板指纹补正。此处只保留匿名计数，不提交作品。未取得对应逐格稿、实际图片和挂载回执，不能认定内容相同、均已看图或已执行带投喂稿的检查。

使用固定版本 check_p45.py 内置三格样例调用 check_text，输入文件名符合附件后缀。仅附件通过，指定 expected_segments=2 报 P457。提供依次中景、中近景、近景的三镜投喂文本通过，仅将第一镜改特写报 P45A。该结果证明参数会改变检查深度，不能外推至实际作品。

## 4. 本仓七维检查与资源追踪

以制作总控 [任务定义](https://github.com/dehuadong/novel-to-drama/blob/b972eaf555c5787ba363eaecd09bb2bed6443e82/.agents/skills/storyboard-director/references/task-definitions.json)、[资源注册](https://github.com/dehuadong/novel-to-drama/blob/b972eaf555c5787ba363eaecd09bb2bed6443e82/.agents/skills/storyboard-director/references/resource-registry.json)、[任务执行](https://github.com/dehuadong/novel-to-drama/blob/b972eaf555c5787ba363eaecd09bb2bed6443e82/.agents/skills/storyboard-director/scripts/production_contract.py) 为装配入口。采用 test_task_contract 的临时项目、当前配置和有效决定调用 assemble，表中列与本问题直接相关的实际资源，省略公共项。定位以技能名和锚点为准。

|维度及入口|正文、装配、脚本与测试|结论|
|---|---|---|
|D1 职责 [storyboard-development](https://github.com/dehuadong/novel-to-drama/blob/b972eaf555c5787ba363eaecd09bb2bed6443e82/.agents/skills/storyboard-development/SKILL.md#L55-L74) / N2D-P11-T04|[面板规则](https://github.com/dehuadong/novel-to-drama/blob/b972eaf555c5787ba363eaecd09bb2bed6443e82/.agents/skills/storyboard-development/references/storyboard-and-previs.md#L16-L46)明许部分选镜。[开工契约](https://github.com/dehuadong/novel-to-drama/blob/b972eaf555c5787ba363eaecd09bb2bed6443e82/.agents/skills/storyboard-director/references/p0-production-contract.md#L60-L67)以场、类型和决定定义覆盖|生产与专项共用同一选择规则，无法要求每段全镜|
|D2 顺序 [shot-prompt-design](https://github.com/dehuadong/novel-to-drama/blob/b972eaf555c5787ba363eaecd09bb2bed6443e82/.agents/skills/shot-prompt-design/SKILL.md) / N2D-P12-T01|n2d-p12-m01、m02、模型资料与 CLI。[生成段规划](https://github.com/dehuadong/novel-to-drama/blob/b972eaf555c5787ba363eaecd09bb2bed6443e82/.agents/skills/shot-prompt-design/references/generation-segment-planning.md#L1-L14)在 P11 后才组段。audit_contract.py 开工仅算下界与待核原因|P11 先交板却缺可依赖的实际段界。不能反向要求先有 P12 正式文件|
|D3 横向 storyboard-development / N2D-P11-T01 至 N2D-P11-T05|导演叙事、调度、表演、摄影、剪辑及命中的动作实例回传进入场稿。[逐镜模板](https://github.com/dehuadong/novel-to-drama/blob/b972eaf555c5787ba363eaecd09bb2bed6443e82/.agents/skills/storyboard-development/references/storyboard-and-state-templates.md#L51-L71)十栏保留时长与剪辑|色调、重音、动作相位等须按事实查落点。专项线稿和面板存在不足以证明已消费回传|
|D4 装配 storyboard-development / N2D-P11-T04、N2D-P11-T05|关闭仅取 n2d-p11-m07 与风格等，开启加 n2d-p11-m08。审查取 n2d-p11-m09 与风格。上下文改真而决定仍假会拒绝|条件装配有效。决定前的判型、逐段清单、关闭后的豁免仍需有必读来源|
|D5 模板 shot-prompt-design / N2D-P12-T02、N2D-P12-T03|前者取 m03、m04，后者取 m05、m06、m07，均取 m01 与风格。[接线矩阵](https://github.com/dehuadong/novel-to-drama/blob/b972eaf555c5787ba363eaecd09bb2bed6443e82/.agents/skills/shot-prompt-design/references/reference-asset-mapping.md#L16)合称故事板和预演图，[预演模板](https://github.com/dehuadong/novel-to-drama/blob/b972eaf555c5787ba363eaecd09bb2bed6443e82/.agents/skills/shot-prompt-design/references/storyboard-previsualization.md#L1-L20)排除预演图|参考类型语义冲突。先预演后编写缺少终稿独立反查时点|
|D6 来源 shot-prompt-design / N2D-P12-T04、N2D-P12-T05|审查取 m01 至 m08，交接取 m01、m04、m05、m08。[视频编译](https://github.com/dehuadong/novel-to-drama/blob/b972eaf555c5787ba363eaecd09bb2bed6443e82/.agents/skills/shot-prompt-design/scripts/production_video.py#L1534-L1590)查 shot_map 与预演格，[决定检查](https://github.com/dehuadong/novel-to-drama/blob/b972eaf555c5787ba363eaecd09bb2bed6443e82/.agents/skills/storyboard-director/scripts/production_validation.py#L254-L357)核已选范围|源镜与预演有绑定，未见按应交生产板逐格核销镜行的完整链。接线和编译必须读同一来源|
|D7 验证 [记录核验](https://github.com/dehuadong/novel-to-drama/blob/b972eaf555c5787ba363eaecd09bb2bed6443e82/.agents/skills/storyboard-director/scripts/production_records.py) 与 [独立面板检查](https://github.com/dehuadong/novel-to-drama/blob/b972eaf555c5787ba363eaecd09bb2bed6443e82/.agents/skills/storyboard-development/scripts/production_preview.py)|[面板测试](https://github.com/dehuadong/novel-to-drama/blob/b972eaf555c5787ba363eaecd09bb2bed6443e82/tests/test_p11_panel_delivery_files.py#L69-L81)的部分选镜正例实际是 line_art。test_task_contract 的全任务装配循环默认关闭附件|应保留线稿局部合法测试，另加 production 缺镜负例。不能把面板文件配对等同阶段通过|

### 路由推演与返修

以下为按入口和方法走查，未在独立模型会话中测自然语言命中率。

|自然请求|责任与期望|禁止误判|
|---|---|---|
|只画第二镜机位线稿|storyboard-development / N2D-P11-T04，按明确范围给线稿|不能核销全段生产板|
|整集做故事板再写视频词|制作总控读同范围决定，P11 逐段后 P12 编写|不可只取几个高风险镜|
|给第二段挂上已出的故事板|shot-prompt-design / N2D-P12-T02 对照来源段、图号、版本和实际槽证据|不可用人工预演附件补位|
|终稿反打左右颠倒|shot-prompt-design / N2D-P12-T04 倒查镜行。源调度错回 storyboard-development / N2D-P11-T02，复查相邻出口|不能只改预演图描述|
|只查视频稿，不改剧本|按当前工作线只读核对，缺源报未评|不启动剧本开发或越权写入|

### 现行基线的可重复验证

```bash
PYTHONPATH=tests python -m unittest test_p11_panel_delivery_files test_production_acceptance_gates_728.StoryboardDecisionScopeTests test_p12_deliverable_contract test_task_contract test_delivery_init test_n2d_p12_integration
```

138 项通过，仅覆盖现有行为。以下独立反例从仓库根执行，两个源镜只登记首镜，当前 validate_state_pairs 正常返回。此处故意隔离配对层，不声称整集验收通过。

```python
# PYTHONPATH=tests python
from test_p11_panel_delivery_files import TypedPanelFileTests, coverage, panel, validate_state_pairs
case = TypedPanelFileTests()
case.setUp()
try:
    one = [{"kind": "shot", "id": "SC000001-SH0001"}]
    case.add_panels("production", [coverage("production", one), panel("P1", "production", one)])
    validate_state_pairs(case.root, case.artifacts)
finally:
    case.doCleanups()
```

### 去重后的问题

|编号与严重度|已核实的缺口及影响|对应设计验收|
|---|---|---|
|B1 S1|按声明选镜核销，生产板可少镜，专项正例容易被误用|A1、A2|
|B2 S1|实际段界后置，跨场与镜内拆段缺少板的权威定位|A2、A3|
|B3 S1|P12 已核源镜和预演格，仍缺生产格逐一去向及终稿反查时序|A4、A6|
|B4 S1|接线矩阵混称两种图，存在错误挂载风险|A5|
|B5 S2|旧选型、文字豁免与新锁作用域不一致，容易把历史决定扩大|A1、A7|
|B6 S2|单入口测试不能覆盖跨稿、跨集、装配分支与人工判断|A6、A7、A8|

以上为专项范围内的高置信度发现。风险描述不代表已在真实作品中发生。未执行全仓测试、真实媒体生成或平台投喂。

## 5. 方法对照与可执行性补查

[全阶段研究工单 #971](https://github.com/dehuadong/novel-to-drama/issues/971) 单独跟踪其他阶段。下表列明不能用文件齐全证明的专业能力。B7 至 B10 为 S1，依据固定版本正文与装配，可确认设计缺口，不推断本仓各横向包都没有相关知识。

|缺口|参考方法及触发|现有落点、遗漏与拟验收|
|---|---|---|
|B7 意图进入镜行|[分镜前五项与段末映射](https://github.com/lixiaoxiao9888-create/manju-laoli-skill/blob/cbc8e437bf3404b8dad4c0694977e1b954f08127/sd-storyboard-engine/SKILL.md#L87-L95)和[投喂继承](https://github.com/lixiaoxiao9888-create/manju-laoli-skill/blob/cbc8e437bf3404b8dad4c0694977e1b954f08127/sd-feed-engine/SKILL.md#L63-L83)要求视角、空间权力、动机、动静与声音、段缝逐条兑现|storyboard-development / N2D-P11-T01 已有导演叙事入口。单有“已调用”及十栏不能证明五项分别到哪一镜。需从投喂效果反查导演理由，验 A9|
|B8 对话、节奏与画格设计|[镜头经济与听戏](https://github.com/lixiaoxiao9888-create/manju-laoli-skill/blob/cbc8e437bf3404b8dad4c0694977e1b954f08127/sd-storyboard-engine/references/shot-economy-and-acting.md)、[剧情格](https://github.com/lixiaoxiao9888-create/manju-laoli-skill/blob/cbc8e437bf3404b8dad4c0694977e1b954f08127/sd-storyboard-engine/references/plot-deduction-grid.md)、[长对白关系镜](https://github.com/lixiaoxiao9888-create/manju-laoli-skill/blob/cbc8e437bf3404b8dad4c0694977e1b954f08127/sd-storyboard-engine/SKILL.md#L203)及[告警](https://github.com/lixiaoxiao9888-create/manju-laoli-skill/blob/cbc8e437bf3404b8dad4c0694977e1b954f08127/short-drama-director/scripts/validate_prompt.py#L70-L72)|场稿已有表演与镜头栏。缺少在交接时检查重音、听者反应和空间关系的方法实例。告警需专业处置，不以镜型词命中代替判断。验 A9、A10|
|B9 素材与编译|[触发与质量门](https://github.com/lixiaoxiao9888-create/manju-laoli-skill/blob/cbc8e437bf3404b8dad4c0694977e1b954f08127/sd-feed-engine/references/feed-mode-and-gates.md)、[工程语言清洗](https://github.com/lixiaoxiao9888-create/manju-laoli-skill/blob/cbc8e437bf3404b8dad4c0694977e1b954f08127/sd-feed-engine/references/engineering-language-cleanup.md#L33-L144)|现行 video 编译已有素材、时码、镜头和声音检查。需对无图、计划、实物三种条件分别说明怎样改写，避免将计划接线当成实际输入。验 A11|
|B10 适配脱节|[模型适配正文](https://github.com/dehuadong/novel-to-drama/blob/b972eaf555c5787ba363eaecd09bb2bed6443e82/.agents/skills/shot-prompt-design/references/model-adapters.md#L52-L65)第 56 行直接把入口操作交给开发目录，第 60 行引用指南章节。其余已有需求匹配、字符上限及声音示例|[注册数据](https://github.com/dehuadong/novel-to-drama/blob/b972eaf555c5787ba363eaecd09bb2bed6443e82/.agents/skills/storyboard-director/references/resource-registry.json#L1951-L2050)持有两模型数字和证据，正文缺完整按模型查用的方法。P12 五任务都能加载该模块，装配成功仍会带入外部依赖。验 A12、A13|

### 数量检查为何不能代替模型方法

[总控解析和需求匹配](https://github.com/dehuadong/novel-to-drama/blob/b972eaf555c5787ba363eaecd09bb2bed6443e82/.agents/skills/storyboard-director/scripts/production_resources.py#L268-L355)接收时长、参考类型、分类数量、总量、文本字符。[阶段脚本](https://github.com/dehuadong/novel-to-drama/blob/b972eaf555c5787ba363eaecd09bb2bed6443e82/.agents/skills/shot-prompt-design/scripts/production_video.py#L137-L159)用实际段计划复用该判定。[接续来源核验](https://github.com/dehuadong/novel-to-drama/blob/b972eaf555c5787ba363eaecd09bb2bed6443e82/.agents/skills/shot-prompt-design/scripts/production_video.py#L843-L861)已有完整源范围与前序段要求，能发现截短的来源。它没有据此证明双向延长、前插或两端补齐的输入和输出语义。不能为支持新任务直接删掉前序校验。

从工作树按登记模型调用 production_resources.model_capability 和 match_video_requirements。reference_counts 按图、视频、音频顺序，时间为毫秒。以下是注册数据的数值匹配，未访问厂商或测量模型输出。

|模型|时长、参考、字符|实测|
|---|---|---|
|seedance25|30000，30/10/10，15000|satisfied|
|seedance25|以上分别单独改为 30001、31 张图、15001 字符|三次均 unmet，31 张图同时超过分类与派生总数|
|happywan|45000，50/10/10，25000|satisfied，仍为用户提供未独立核验|
|happywan|45001，50/10/10，25001|unmet，时长和字符两项超限|

[开工契约](https://github.com/dehuadong/novel-to-drama/blob/b972eaf555c5787ba363eaecd09bb2bed6443e82/.agents/skills/storyboard-director/references/p0-production-contract.md#L39-L43)已有授权默认路径。不能因模块概括性“未确认先询问”而重复要求有效默认路径的用户选模型。专业规则说明、执行资格和数值匹配须分开测试。
