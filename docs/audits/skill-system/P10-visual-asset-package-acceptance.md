# P10 视觉资产技能包全包验收

**暂不通过。** #768 只审查 #742 下的 visual-asset-prompt-design。基线 `c1068ada`（#767），对照 `d3d7de6c`（#765）。全部 851 项测试通过，但双白模衍生稿会丢失固定画面要求。另有两处专业规则需要统一。建议先处理 #769，再分别处理 #770、#771，按本报告反例复验。合入本报告仅归档证据。

## 1. 决策与复现

以下路径相对 `.agents/skills/visual-asset-prompt-design/`，资源短文件名在 `references/` 下。测试路径相对仓库根。问题 ID 使用同仓库工单号。三项均影响 T04 制作和 T05 核对。

|优先级与判定|断点和影响|修复位置及通过条件|
|---|---|---|
|#769 · S1 confirmed · D4/D5/D7|SKILL.md:163、asset-sheets-and-isometric-blocking.md:29、asset-image-layout-and-purity.md:111–127 锁定纯白无缝背景与均匀中性光。scripts/production_templates.py:73–74 的衍生约束中，空场只写纯净背景、均匀照明，站位两项都没固定。下游只复制正文时无法取得完整约束。|先统一模板固定项来源，见下节。禁止在 Python 另补一套画面文案或用关键词判断专业合格。|
|#770 · S2 confirmed · D3/D4/D5|SKILL.md:61 明定普通单空间仅母版且无白模不读 M08，asset-image-layout-and-purity.md:51 却指向 M08 核对轴线和机位。相同任务同时要求读和不读。|限定 SCENE-MASTER 围栏外说明。普通母版沿用 M04，保留五宫格、复杂空间和白模的 M08 核对；同时断言返回规则和资源清单。|
|#771 · S2 probable · D5/D6|asset-sheets-and-isometric-blocking.md:33 要求逐人唯一色，:67 群体可用灰白或组色分区。与 asset-image-layout-and-purity.md:125、style-library-translation.md:29 及衍生常量逐人唯一色并读时，组内区分不清。|在白模增补段明确组色只约束色系，保留个体辨识和图外映射。验证多人分组、独立角色、无人空场。未观测到实际图片错误。|

**复现 #769。** 取 tests/test_n2d_templates.py:269 的 test_white_derivative_professional_fields，按原样调用 compile_prompt("image", payload)，检查两次成功返回的 prompt。两者均不含“纯白”。站位例中的“均匀照明”来自 composition，将该字段改为“正交轴测。”后仍能编译且无均匀照明。storyboard-director/scripts/production_compile.py:128–138 组合衍生常量与本次变量，基础模板的摘要不会把正文带入。原测试查投影、排除项、字段和依赖状态，未查这两项。返回 NOT_ACCEPTED，不能据此推断已经错误放行作品。

**复现 #770、#771。** 用 tests/test_n2d_resources.py 的 task_with_context，T04、T05 仅开启 scene_design 和 scene_master。实测各有 M04、场景母版，无 M08。test_scene_prop_resource_condition_combinations 穷举八开关 256 组，支持现有装配，但未对照模板说明。另取 WB02 五名可辨成员分两组，开启 standing_white，对照 M08、WHITE-BLOCK、共享风格转译与入口指示另读的增补段。后者在 WHITE-CHECK 结束之后，仅测 task 返回不能覆盖。若全组同色则与逐人唯一色冲突，需消除这种解读。

### #769 补充审查：谁定义最终画面

**结论。** 模板负责可复用的固定画面要求。脚本只解析、选择、装配和检查结构。Agent 根据母版和本次任务填写差异并复核画面语义。双白模已证实丢项；其余七种存在独立维护路径，不能据此判定七种均出错。

基础路径从 asset-image-layout-and-purity.md 各锚点唯一 text 围栏提取正文。衍生路径先取基础模板摘要，再按 storyboard-director/scripts/production_compile.py:109–138 拼接 production_templates.py:63–84 的独立文本与 changes、composition 及专用变量。这样可省去已由参考承载的事实，但要求两处手工保持一致。M07/M10 要求差异表达，未要求 Python 保存第二套画面文案。仅凭当前代码无法推定最初作者意图。

**隔离实验。** 仅在测试进程内包装 production_templates.resource，在每个 text 围栏首行插入“审查标记。”，退出后还原。九种基础模板以非空合成值渲染均含标记，九个 derivative_constraints 返回值均无标记。另用 test_white_derivative_professional_fields 两组有效输入对照 compile_prompt，均为 sha256 变化、prompt 逐字不变。此实验只证明路径分离，具体遗漏由原始输出与专业规定比对确认。未改真实模板。

|模板与 Markdown 行号|两路径保留的共同要求|差异及处置|
|---|---|---|
|CHAR-4 42–47|四格、单脸、全身对齐、纯白与中性光|身份细节由参考承载；保留不遮头、不出现异常无脸的约束。|
|CHAR-8 31–36|3:2、左右比例、三全身及五个局部|基础稿本身依赖四格；衍生 detail_layout 不得重排固定格位。|
|SCENE-MASTER 53–59|单幅无人、真实机位、固定拓扑|空间事实可继承，机位和方向按本次填写。M08 调用条件另归 #770。|
|SCENE-5 65–75|左高角、右四向、物理光源一致|逐格描述是变量；无黑边、无额外留白未在衍生常量明写，需核对最终构图。|
|PROP-1 81–86|单体、居中、无手持|基础填选定中性背景，衍生直接继承参考背景。参考不符合模板时应以确认的模板要求为准。|
|PROP-4 92–98|同物同状态、四格、可替换一个背面|基础与衍生各用不同自然语言字符串替换格位。改为按格位键选择模板片段，保留右上或左下互斥。|
|GROUP-3 102–107|穿戴、代表成员、群体远景|规模为变量；衍生常量未重述选定背景与光影。核对继承依据，不能按人物板直接套用纯白。|
|WHITE-EMPTY 113–117|无人、正交轴测、剖切与边界|“纯净”未限定纯白无缝，均匀照明未明示中性。|
|WHITE-BLOCK 123–128|正交轴测、逐人分色、站位和道具|未固定纯白无缝与均匀中性光，不能依赖 composition 偶然补齐。|

**建议设计，待独立授权。** 在原 Markdown 模板锚点下，按共用固定片段、基础专用片段、衍生专用片段组织，两个模式显式引用相同固定片段。片段标识不进入投喂正文。每条固定要求只维护一份，模式差异仅保留继承指令、字段和编排差异。不要直接复用整份基础稿，也不要从自然语言猜测哪些句子可删。M03 定义适用条件，M07 定义引用与交付，M10 指导 Agent 写变化；脚本不决定人物画幅、光线、构图或内容是否充分。

**迁移与验收。** 现有解析器只接受一个 text 围栏，不能直接增加第二个。先明确片段标识、顺序、缺失与重复拒绝策略及原有查询接口兼容性，再同步修改解析与装配。优先双白模验证，随后按对象分批迁移其他七种。保留现有模板 ID、外部变量、引用状态和旧版本拒绝。测试须覆盖改一处共享片段后两个模式正文均随之变化、仅改专用片段不串入另一模式、未解析标记不泄漏、衍生稿不重写母版事实。版本摘要覆盖实际使用的片段与变量契约。以基准输出对照和专业审阅核对画面，不在生产脚本中检索“纯白”等词作语义验收。具体迁移批次在设计确认后另立工单。

## 2. 七维追踪与反向核查

|维度|依据、实际执行和边界|
|---|---|
|D1 能力|SKILL.md:1–15 限定获准剧本的静态资产、提示词及参考规格。P0-B 提供工作线和只读剧本来源；P1–P9 不作前置条件。创作、媒体生成及其他阶段全包不在本轮。|
|D2 纵向|T01 先查索引与实体，再由 T02 建立或继承风格，按需进 T03/T04，T05 复制与缺项复验。局部修改按对象返回。P11 提供入口事实，缺图像目标回 T04 登记、复验后返回；P12 接线，P13 声音不接管视觉，P14 核来源。|
|D3 横向|下表按自然语言手工推演，再定向调用任务核对装配。tests/test_production_natural_routing_contract.py 约束入口文本；未启动独立模型会话，不能报告自然语言自动路由命中率。见 #770。|
|D4 装配|逐项比较 task 与 resource 正文，检查 ID 不重复；审阅锚点外增补及共用尾节。抽取与编译为两条路径，见 #769。|
|D5 专业规则|检查身份与变体、真实光源与材质、轴线、模板纯净、状态互斥、白模几何、选型与正式交付。见三项发现。|
|D6 事实源|入口负责触发与读序，方法模块负责判断，模板限定画面，图外记录保留来源。重复的白模职责、模板固定项、风格继承在独立入口有消费者，不能只按文本相似度删除。见 #771。|
|D7 验证|全量及专项、正反例、历史差分见后文。原断言范围不足未等同为错误断言。tests/test_p10_style_decision_agent_harness.py 明示真实 Harness 未运行。|

|请求演练|入口与必要条件|反例|
|---|---|---|
|先盘点这场出现的物件|T01，核对连续性时另开 continuity_review|查询无命中仍核对已登记源稿，不直接新建|
|全片想改成水墨风|T02 核对已有确认与变更范围|候选不能自行覆盖已确认版本|
|只换女主发饰|T03，按真实板型和 appearance_variant 选择 M10|不能重设身份；八格 planned 同取四格，existing 不等同已上传|
|书房只做一张母版|先筛 WB，再 T04，见 #770|不因复用自动加五格|
|改雨夜和破损道具|T04，scene_design、prop_design、state_variant、derivative_variants 按事实开启|状态复核不能代替读取差异编译方法|
|复查门口换手后的站位图|T05 按入口、图号和目标验收；缺事实回 P11，缺目标回 T04|不直接在 P11 编造图号、人物动作过程或实际挂载|

## 3. 文件及规则追踪

Git 清单共 88 项。以下 11 项逐项检查，余下 77 项见附表。九份 Markdown 按 LF Unicode 字符统计。运行时扫描只针对本包，未把仓库其他包算入结论。

|文件|字符或检查方式|规则、调用与验收证据|
|---|---:|---|
|SKILL.md|18247|#745/#755 入口、归档与职责。97、127、152 行对照 inventory.md、人读提示词和 records/&lt;WL&gt;/P10/ 独立 JSON。图号与机器 ID 并存，不把 JSON 或管理字段放进投喂块。|
|image-prompt-delivery.md|9346|M01 六族实体及别名匹配；M07 母版依赖、计划与实际、复制测试；#751/#752 图号独立登记，停用不回收，修订沿用、新目标追加。test_published_figure_identity_retirement_and_append。|
|visual-style-and-character-assets.md|5854|#758/#759 M02 包括年龄造型及人物验收，M09 含光线、展开及正式三部分；test_style_and_identity_sections_reach_their_own_end 对照两个完整区间。|
|asset-image-layout-and-purity.md|6452|#760/#761 M03 静态特效与出稿核对，九模板单围栏。test_template_rules_belong_to_the_selected_object 排除四格串场景、五格串道具、群像串白模。新增发现 #770。|
|scene-prop-vfx-assets.md|3221|M04 空间与地标，M05 道具结构和特效静态瞬间，M06 数量、状态、群像。#762/#763 共用尾节独立于 M06；test_scene_file_delivery_keeps_white_targets_in_p10 核对全文件。|
|asset-sheets-and-isometric-blocking.md|4609|#749/#750 WHITE-CHECK 在填条件前按场筛查，M08 处理机位和站位。第65行起须另读，未算入模块。空场例外与完整段站位分开。见 #769–#771。|
|master-reference-derivative-prompt-examples.md|10678|#756/#757 M10 六类方法、A–F、固定模板实例、多参考与完整性；test_derivative_tasks_return_complete_resource_once_only_when_selected 验证变体合并去重。|
|style-library-fit-and-selection.md|5664|#764/#765 T02 八维用于分析，正式 style.md 为来源与媒介、视觉八项、表演四项。test_t02_translates_analysis_into_m09_delivery 对照 M09 次序。|
|style-library-translation.md|4555|#766/#767 逐槽取舍与单次实际采用分开。四组图像有无证据正文相同，MATCHED/MISSING 均 NEEDS_REVIEW；P14 的 style_required 与分组理由另查。|
|scripts/production_templates.py|解析、编译、反例|九个 ID 均以非空合成值编译，无残余变量；空字典均拒绝。tests/test_p10_prompt_examples.py 查独立示例，tests/test_n2d_templates.py 查衍生和引用。见 #769。|
|scripts/style_library.py|载入、派生、验证|按卡校验 schema、身份与媒介；目录与派生结果比对。tests/test_style_library.py 覆盖索引漂移、失效卡、检索及推荐。|

**#742 原始目标。** Git 跟踪文件检索 I0 加数字、§ 加数字、井号加三至四位工单号、docs/implementation、docs/audits、tests/、test_ 前缀及硬编码 .agents/skills/ 均零命中。Markdown 另查小写下划线函数调用形态无命中。结果限于这些模式，不推断任意自由文本无残留。WB01–WB07 是 storyboard-director/scripts/production_records.py:160–169 对 trigger_codes 校验的业务枚举，required 与非空集合一致，删除将破坏记录契约。N2D 标识供资源导航，不能写进投喂正文。

**装配与引用。** 单资源字符数 M01→M10 依次为 2731、3100、1080、1018、739、777、6020、2778、2277、10654；FIGURE-REGISTER 515、WHITE-CHECK 952。九模板 CHAR-4/8、GROUP-3、SCENE-MASTER/5、PROP-1/4、WHITE-EMPTY/BLOCK 依次为 513/553、299、620/844、497/577、619/763。对照 T01–05、两项共享风格和上述资源共 28 项，均实际返回，未把其余标题算成独立资源。T01 默认 M01，连续性开启取 M06；T02 取 M09/M03 和两份风格资源；T03 另取 M02、图号与 M07；T04 先筛白模，再按对象或模板增装方法；T05 按验收对象回查，不默认重选风格。T03/T04 都会读取 style-fit，不等于重新执行 T02。T04/T05 的任务返回已含判据，前置单独查询另计 952 字符。逐个删除默认上下文的 33 个判定键均引发 ConfigError；另开每个默认关闭的布尔条件，逐项比对返回正文。单开 state_variant 与启用 derivative_variants 的职责不同，不能用前者代替 M10。

**跨阶段回归。** #753/#754 对应 tests/test_n2d_resources.py 的 test_figure_supplement_and_video_handoff_resources、test_white_check_shared_by_director_and_independent_block。P11 T01、T02、BLOCK 保留筛查，EDIT 按 white_block 取 M08 与站位模板，不负责重筛。P12 按图号接线，未挂载保留别名与图外计划，只有明确本次纯文生且不引用图片才省略，已分配号不删除。tests/test_n2d_package.py 的 test_visual_style_baseline_coverage_and_groups 对照交付基准与分组。未核验真实生成、项目素材绑定或艺术质量。

## 4. 成本和覆盖

临时样本文件未保留，按 #754、#757、#759、#761 的记录重建。用各版本 tests/test_n2d_resources.py 的 task_with_context 补齐默认值。按返回顺序逐一比对资源 ID 和每项 content 的 LF Unicode 字符数，不计 JSON 外壳、外部补读或模型 token。前 40 项在 f6c8a5f 重跑与 #754 公布数值一致。表中前后两列专指 #765 和 #767，不是整个治理周期的增量。

60 次调用共 58 种规范化任务条件、56 种有序资源清单。追加的两次 scene_master 与前表重复；不同开关也可加载同一组资源。顺序全部一致，44 次仅 style-translation 增加 237 字符，16 次不变。下表空白条件用 default，单列键为 true，冒号标出非布尔取值。条件名以测试 helper 为准。

|序|任务|覆盖默认值的条件|前|后|
|---:|---|---|---:|---:|
|1|P10-T01|default|10579|10579|
|2|P10-T02|default|22072|22309|
|3|P10-T03|default|31635|31872|
|4|P10-T03|character_board:char-4|32148|32385|
|5|P10-T03|character_board:char-8, identity_master_state:planned|32701|32938|
|6|P10-T03|character_board:char-8, identity_master_state:existing|32188|32425|
|7|P10-T03|group_board|32711|32948|
|8|P10-T04|default|30638|30875|
|9|P10-T04|scene_master|32276|32513|
|10|P10-T04|scene_five|35278|35515|
|11|P10-T04|empty_white|35053|35290|
|12|P10-T04|standing_white|34179|34416|
|13|P10-T04|complex_space|34434|34671|
|14|P10-T04|scene_design, complex_space, empty_white, standing_white|35816|36053|
|15|P10-T05|default|21397|21634|
|16|P10-T05|character_board:char-4|27287|27524|
|17|P10-T05|character_board:char-8, identity_master_state:planned|27840|28077|
|18|P10-T05|character_board:char-8, identity_master_state:existing|27327|27564|
|19|P10-T05|group_board|27850|28087|
|20|P10-T05|scene_master|23035|23272|
|21|P10-T05|scene_five|26037|26274|
|22|P10-T05|empty_white|25812|26049|
|23|P10-T05|standing_white|24938|25175|
|24|P10-T05|complex_space|25193|25430|
|25|P10-T05|scene_design, complex_space, empty_white, standing_white|26575|26812|
|26|P11-T01|default|21575|21575|
|27|P11-T02|complex_space:false|22025|22025|
|28|P11-T02|complex_space|25566|25566|
|29|P11-BLOCK-T01|white_block:false|67747|67747|
|30|P11-BLOCK-T01|white_block|71288|71288|
|31|P11-BLOCK-T02|white_block:false|75492|75492|
|32|P11-BLOCK-T02|white_block|79033|79033|
|33|P11-BLOCK-T03|white_block:false|81019|81019|
|34|P11-BLOCK-T03|white_block|84560|84560|
|35|P11-EDIT-T01|white_block:false|53155|53155|
|36|P11-EDIT-T01|white_block|56696|56696|
|37|P11-EDIT-T02|white_block:false|66450|66450|
|38|P11-EDIT-T02|white_block|69991|69991|
|39|P11-EDIT-T03|white_block:false|66441|66441|
|40|P11-EDIT-T03|white_block|69982|69982|
|41|P10-T03|character_board:char-4, appearance_variant|42802|43039|
|42|P10-T03|character_board:char-8, identity_master_state:existing, appearance_variant|42842|43079|
|43|P10-T04|scene_five, derivative_variants|45932|46169|
|44|P10-T04|prop_four, derivative_variants|42608|42845|
|45|P10-T05|appearance_variant|32051|32288|
|46|P10-T05|derivative_variants|32051|32288|
|47|P10-T05|appearance_variant, derivative_variants|32051|32288|
|48|P10-T05|character_board:char-4, group_board, scene_master, scene_design|30001|30238|
|49|P11-T03|real_action:false, martial_action:false, fantasy_action:false, style_fit:false|12593|12830|
|50|P11-T03|real_action:false, martial_action:false, fantasy_action:false, style_fit|20534|20771|
|51|P10-T04|prop_single|31874|32111|
|52|P10-T04|prop_four|31954|32191|
|53|P10-T04|scene_master|32276|32513|
|54|P10-T04|static_vfx|32154|32391|
|55|P10-T04|scene_five, prop_four, standing_white, empty_white|37976|38213|
|56|P10-T05|prop_single|22633|22870|
|57|P10-T05|prop_four|22713|22950|
|58|P10-T05|scene_master|23035|23272|
|59|P10-T05|static_vfx|22913|23150|
|60|P10-T05|scene_five, prop_four, standing_white, empty_white|28735|28972|

再按 test_independent_task_entry_without_style_reselection 的 16 个入口重放。前五项与上表重叠，另增 11 种任务条件，合计 69 种。P13 两个样本不加载共享风格，其余 14 个均加载。未穷举所有开关笛卡尔积、所有 P12 适配条件或 P13 音乐分支。表中视频适配器默认值已由 helper 提供。

|序|任务|覆盖默认值的条件|前|后|
|---:|---|---|---:|---:|
|1|P10-T02|default|22072|22309|
|2|P10-T03|character_board:char-4|32148|32385|
|3|P10-T04|scene_master|32276|32513|
|4|P10-T05|default|21397|21634|
|5|P11-T03|real_action:false, martial_action:false, fantasy_action:false, style_fit:false|12593|12830|
|6|P11-T04|storyboard_artifact:false|25634|25871|
|7|P12-T04|default|20224|20461|
|8|P13-T03|default|13962|13962|
|9|P13-T04|default|10072|10072|
|10|P11-T05|default|25765|26002|
|11|P12-T02|default|29852|30089|
|12|P12-T03|default|37197|37434|
|13|P12-T05|default|36112|36349|
|14|P14-T02|default|13610|13847|
|15|P14-T04|default|36332|36569|
|16|P14-T05|default|13312|13549|

## 5. JSON 逐文件核验

- style-card.schema.json 约束类型和结构，由 load_cards 对每卡执行。
- style-library-fit-rules.json 提供媒介与适配规则，结合推荐、分支及冲突测试。
- style-library-catalog.json 与 derive(cards) 逐项比对一致。编号 67、70 不在当前目录与测试期望集合，不按连续号补造。

下表每行一张实际跟踪卡。逐卡核对文件名、ID、锚点、版本、媒介、11 个候选槽与目录条目，覆盖 74 卡 814 槽。采用结构与索引验证，未逐卡外部考据作者归属或试生成。候选槽不等于正式 STYLE 八项加 PERFORMANCE 四项。

|文件|媒介|版本|槽数|
|---|---|---|---:|
|style-card-01.json|真人|1|11|
|style-card-02.json|真人|1|11|
|style-card-03.json|真人|1|11|
|style-card-04.json|真人|1|11|
|style-card-05.json|真人|1|11|
|style-card-06.json|真人|1|11|
|style-card-07.json|真人|1|11|
|style-card-08.json|真人|1|11|
|style-card-09.json|真人|1|11|
|style-card-10.json|真人|1|11|
|style-card-11.json|真人|1|11|
|style-card-12.json|真人|1|11|
|style-card-13.json|真人|1|11|
|style-card-14.json|真人|1|11|
|style-card-15.json|真人|1|11|
|style-card-16.json|真人|1|11|
|style-card-17.json|真人|1|11|
|style-card-18.json|真人|1|11|
|style-card-19.json|真人|1|11|
|style-card-20.json|真人|1|11|
|style-card-21.json|真人|1|11|
|style-card-22.json|真人|1|11|
|style-card-23.json|真人|1|11|
|style-card-24.json|真人|1|11|
|style-card-25.json|真人|1|11|
|style-card-26.json|真人|1|11|
|style-card-27.json|真人|1|11|
|style-card-28.json|混合|1|11|
|style-card-29.json|二维|1|11|
|style-card-30.json|二维|1|11|
|style-card-31.json|二维|1|11|
|style-card-32.json|真人|1|11|
|style-card-33.json|真人|1|11|
|style-card-34.json|真人|1|11|
|style-card-35.json|真人|1|11|
|style-card-36.json|真人|1|11|
|style-card-37.json|真人|1|11|
|style-card-38.json|真人|1|11|
|style-card-39.json|真人|1|11|
|style-card-40.json|真人|1|11|
|style-card-41.json|真人|1|11|
|style-card-42.json|真人|1|11|
|style-card-43.json|真人|1|11|
|style-card-44.json|真人|1|11|
|style-card-45.json|真人|1|11|
|style-card-46.json|真人|1|11|
|style-card-47.json|分支|1|11|
|style-card-48.json|真人|1|11|
|style-card-49.json|真人|1|11|
|style-card-50.json|真人|1|11|
|style-card-51.json|真人|1|11|
|style-card-52.json|真人|1|11|
|style-card-53.json|真人|1|11|
|style-card-54.json|真人|1|11|
|style-card-55.json|真人|1|11|
|style-card-56.json|真人|1|11|
|style-card-57.json|真人|1|11|
|style-card-58.json|真人|1|11|
|style-card-59.json|真人|1|11|
|style-card-60.json|真人|1|11|
|style-card-61.json|真人|1|11|
|style-card-62.json|二维|1|11|
|style-card-63.json|二维|1|11|
|style-card-64.json|二维|1|11|
|style-card-65.json|三维|1|11|
|style-card-66.json|三维|1|11|
|style-card-68.json|混合|1|11|
|style-card-69.json|二维|1|11|
|style-card-71.json|三维|1|11|
|style-card-72.json|三维|1|11|
|style-card-73.json|三维|1|11|
|style-card-74.json|二维|1|11|
|style-card-75.json|二维|1|11|
|style-card-76.json|二维|1|11|

## 6. 验证记录与退出条件

在基线运行以下命令，未改运行时、测试或作品。对照版本通过 git archive 提取 tests、scripts 和 .agents/skills，显式指定 N2D_REPOSITORY_ROOT。报告 PR 仅触及 docs，按 .github/workflows/validate.yml 路径过滤不触发常规验证。基线 [main CI](https://github.com/dehuadong/novel-to-drama/actions/runs/50690361769) 已通过，不能用作本报告的独立 CI。

|命令|实测|
|---|---|
|python -m unittest discover -s tests -v|851 项通过|
|python scripts/validate_skill_references.py --repo .|引用、锚点与隔离通过|
|python scripts/audit_parallel_orchestrators.py|双总控确定性审计通过|
|python scripts/validate_skills.py --repo . --report-dir /tmp/v768|84 项、0 错误|
|python .agents/skills/visual-asset-prompt-design/scripts/style_library.py validate|74 卡、814 槽通过|

退出条件为复现 #769 的两类衍生正文均保留固定项、#770 的条件与实际读取一致、#771 的多人用色规则有唯一解释，同时重跑相关负例、跨阶段与全量测试。报告不授权实施这些变更，也不代表 #742 其他技能已验收。
