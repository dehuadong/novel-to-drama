# 视觉资产技能包表达与四层协同专项审查

[工单 #797](https://github.com/dehuadong/novel-to-drama/issues/797) · [父工单 #742](https://github.com/dehuadong/novel-to-drama/issues/742) · 基线 05e25adf168b2101207b4f2f400bb1b298079128

**审查完成，新增专项判据暂不通过。** 人物八格衍生输入在交付方法和执行端之间互相矛盾。按文档填齐会失败，再读同一文档仍可能重复填错。M01 的查询入口示例也无法按所示参数执行。优先对齐输入契约和调用方式，再处理示例边界和表达成本。此次仅提交审查证据，不改运行时。[原验收](P10-visual-asset-package-acceptance.md) 的三项退出条件及[原协同审查](P10-gate-method-recovery-audit.md)是历史证据，不能据此推定本轮新增检查通过。

依据 [AGENTS.md](../../../AGENTS.md#L33-L54)、[四层规范](../../standards/skill-gate-method-collaboration.md)、[七维框架](../../standards/skill-system-comprehensive-audit-framework.md)及[精简设计](../../implementation/skill-trim-742.md)。下文 V 指 visual-asset-prompt-design，D 指 storyboard-director，均在 .agents/skills 下。缩写 M01–M10、T01–T05 均属 N2D-P10。行号对应上述基线。审查单位为连续执行段，表格、示例及其例外与所属方法一起判读。数字衡量阅读量，不能直接作为删减额度。

## 1. 发现与处置顺序

### A1 · S1 已复现 · D4/D5/D6/D7 · 八格衍生稿无法同时满足两个契约

- V/references/image-prompt-delivery.md 60–78 的第 67 行把 detail_layout 和 detail_targets 列为额外必要字段。T03 选择八格、existing、appearance_variant=true 时，以及 T05 对应复核时，M07 随任务返回。该行不是失效的历史说明。
- V/references/asset-image-layout-and-purity.md 27–43 在模板内锁定版式与五个细节位。D/scripts/production_compile.py 171–187 只接受 changes、composition；V/scripts/production_templates.py 22–49 拒绝额外键。测试 test_n2d_assets.py 44–45、test_prompt_references.py 68–79 已保护固定项。
- 按 M07 表逐行取额外键，用同实体、允许的已计划母版和非空合成值调用 compile_prompt。九行允许母版集合与 master_contract 全部相同，八行编译成功，只有 CHAR-8 两键均报 unexpected。不是素材尚未挂载造成的失败。

在仓库根目录，将以下合成数据交给 `python .agents/skills/storyboard-director/scripts/production.py compile image --input -`。仅用于开发复现，不作项目验收。

```json
{"schema_version":1,"template_id":"CHAR-8","creation_mode":"derivative","asset_id":"A","identity_id":"B","references":[{"asset":"master","role":"identity","status":"planned","template_id":"CHAR-4","identity_id":"B","asset_id":"A"}],"values":{"changes":"改为青布冬衣","composition":"全身完整入画","detail_layout":"沿用固定版式","detail_targets":"领口布纹"}}
```

实测退出 1，gate_id 为 RUNTIME-DIAG-INVALID_DERIVATIVE_VALUES，field 为 values，actual 同时报两个 unexpected。诊断指到 V、八格模板、M02 与 M10，未指回矛盾的 M07 表。仅保留 detail_layout 一个额外键仍拒绝。保持身份、引用、模式、画面目标不变，只去掉这两个无效键，原入口退出 0，identity_dependency_status 为 DECLARED_ONLY，semantic_status 为 NEEDS_REVIEW，acceptance_status 为 NOT_ACCEPTED。该对照证明编译契约，不证明服饰描述充分或项目母版已验收。

**建议独立修正**：M07 的八格额外字段改为无，明确具体变化进入 changes，构图只在固定模板允许范围内表达。禁止恢复自由排版或删掉母版引用。新增从实际 M07 表驱动的九行测试，同时保护允许母版集合、拒绝额外字段、错身份拒绝、同一对象修正和原门复验。修订后再核对登记记录、引用版本、人物连续性和阶段验收。此项不需要用户选择新的版式。

### A2 · S2 表达歧义 · D3/D5 · 示例可复制范围

入口 50 对人物造型变体要求纯白无缝背景和均匀中性棚光。M10 190–221 将 A、B 标作最终投喂正文，A 仅要求背景简洁，B 写光线均匀但未锁背景。280–282 又明确自由构图与固定模板的区别。不能据此认定固定模板输出错误。风险在于只复制示例的读者无法从示例本身判定适用范围。把适用边界放到 A/B 之前，明确哪些仅示范差异表达，哪些可作为完整交付；实际固定板仍从模板生成，不在多个示例复制固定项。以独立肖像、固定八格和同一人物年龄变化分别验收。未验证实际图像。

### A3 · 条件说明待澄清 · D2/D3/D4

入口 143 要求群像衍生使用 M10。T03、T05 以 group_board=true 且其余默认时有群像模板及 M06，无 M10；加 appearance_variant=true 时 M10 出现。入口 82 将该开关描述为人物换装、年龄或状态变化。仅改群体人数或构图的衍生目标应如何填条件不够明确。基础群像无需强装 M10，不能把上述默认分支判为程序失败。应先明确同群体规模改变能否沿用实体及何时另建目标；若允许该衍生路径，补充真实条件或明确预读入口，不能虚报换装。以同群体换装、仅规模变化、不同群体、新建基础稿作对照。

### A4 · 表达清理候选 · D1/D6

入口 147 与 M07 86–88 同时说明纯数据开发夹具。正式项目需要登记的 MD/JSON、真实身份来源、版本与记录定位。可去掉运行时的夹具教学，保留“无项目上下文不能证明绑定”和正式项目命令。禁止删掉 CHAR-4 唯一身份依赖。M10 的六组结构稿另按下表收敛。先处理 A1，不把成本优化并入故障修正。

### A5 · S2 已复现 · D2/D4/D7 · M01 的任务命令混用文档锚点与任务 ID

V/references/image-prompt-delivery.md 12 的 task 示例嵌套反引号，参数写成 visual-asset-prompt-design/SKILL.md#N2D-P10-T01，且省略 context。以字面值作为单个参数测试，避免 shell 解释反引号。结果如下。

|task 参数|不带上下文|带明确 continuity_review=false 的上下文|
|---|---|---|
|文档路径加锚点|TASK_NOT_FOUND|TASK_NOT_FOUND|
|N2D-P10-T01|CONTEXT_REQUIRED|OK|

前两类错误的 field 均为 not_structured，不能由该字段直接定位漏填项。已有入口 82 规定必填，独立读 M01 却易误以为仅开启时传入。修正应使用 `task N2D-P10-T01 --context CONTEXT.json`，按真实任务判定 true 或 false。文档路径保留作导航，不作为命令参数。还应核对该行工具不可用时的备用阅读与入口 83–85 的阻断边界，手工读源不得写成机械通过。单独验证命令与诊断，不放宽条件校验。

## 2. 表达审查清单

保留表示该段改变执行或验收。概括保留判定依据和动作。合并以前后入口能取得同等规则为条件。交给 Agent 的是具体实现选择，不能转交事实、硬约束和权限。删除只针对点明的开发说明。补齐表示有执行信息缺口。每行覆盖所列范围，标题、空行、锚点随所在段保留，不因同义重复取消独立入口。

### SKILL.md

|行|处置及执行依据|
|---|---|
|1–21|保留入口、输入版本、范围与自然语言修改路径。修改局部发饰和变更全片风格的授权不同。|
|22–29|合并两处提取说明，保留六类检查、先查再建、增量和连续性条件。T01 单独读取也须能开始。|
|30–42|保留媒介与风格确认区别、无排序分支、继承条件和三部分输出。具体风格取舍交 Agent。|
|43–53|保留四格先于八格、planned 与 existing、群像条件。合并重复版式解释，保留触发与禁止替代。|
|54–65|保留先筛后填、对象独立于模板、静态与动态边界。字段说明可与 82 对齐，不能让 Agent 猜布尔值。|
|66–77|保留逐条复制、缺项回查和用户验收。复核路径不能依赖制作任务已读正文。|
|78–86|保留条件字段、截断续读和新增对象补读。不得只留“按需加载”。|
|87–92|保留四类处理、重复失败检查、同门复验和续接。独立任务返回不含本段，须从入口读取。|
|93–122|保留真实配置、工作线、目录和人机文件映射。不得把路径表压成“按现有项目组织”。|
|123–134|保留查询失败类型、源稿补查、版本及登记。可合并与 M01 相同的成功路径，缺索引不等于不存在。|
|135–150|保留证据、模式、群像规模、道具背面及项目入口。143 补 A3，147 只删 A4 所列夹具教学。|
|151–159|概括人物板重复描述，保留互斥状态、无图交付、超出模板处理和下游分工。|
|160–170|保留图号先后关系与固定标题；六列和八项四项可在必读正本可达后缩为检查提示，不能删入口触发。|
|171–182|保留逐场筛查、空场例外、站位补读、跨段更新与正式文档头。|

### references/asset-image-layout-and-purity.md

|行|处置及执行依据|
|---|---|
|1–26|保留模板选择、人物固定项、静态特效无宫格及纯净复核。不得把无模板当作无要求。|
|27–43、44–60|分别保留八格与四格。前者固定五处细节，后者建立身份；去掉 M07 的竞争字段，模板不改。|
|61–78、79–102|保留母版与五视角的观察条件、方向和光源。普通单空间无白模时不强制 M08。|
|103–122、123–146|保留一格与四格、铭文、背面替换位置和排除项。不能按“背面”关键词推断换格。|
|147–165|保留代表人数与总人数差别、背景光影的继承条件。群像不套独立人物板。|
|166–173、174–188、189–205|保留共用表面、无人空场、站位三种独立职责。两个模式都要带入共用段，不能把灰白环境色覆盖到人偶上。|

### references/asset-sheets-and-isometric-blocking.md

|行|处置及执行依据|
|---|---|
|1–14、15–26|保留空间产物分工和机位矩阵，交 Agent 选择现场可行视点，不凭虚构机位补盲区。|
|27–30、31–38|保留投影、剖切、双地标、逐人唯一色、图外分组、人数和跨段失效条件。|
|39–48|保留依赖、降级和验收。错误白模不得作证，临时说明不能消除已命中的交付义务。|
|49–66|保留 WB01–07 的判据、反例及筛查顺序。只在确定命中后才读判据会造成循环。|
|67–71|保留增补的跨段状态与引用顺序，重复投影说明可概括。此段不在 M08 正文，入口 175 明确补读。|

### references/image-prompt-delivery.md

|行|处置及执行依据|
|---|---|
|1–13、14–28|补 A5 的调用方式。保留别名、查询、六类扫描与实体判定；名称相同不证明同一实体。|
|29–39|保留关联、版本和增量；材质、辨识点选择交 Agent。|
|40–51、52–59|保留记录、正文、接线分层和计划、可用、绑定的证据边界。|
|60–79|逐行对照九种字段和允许母版，补 A1。保留通用槽、可选背面控制及项目记录核对。|
|80–83、84–89|保留静态特效独立请求和身份唯一性，删除 A4 所列开发操作，不删验收前提。|
|90–107、108–115|保留多种参考职责与复制测试。可合并管理文字的同义禁令，不能把引用状态塞进正文。|
|116–122、123–129|保留中文标题、同号视频别名、纯文本例外及图号正本。修订、停用和新增不可合并成简单顺排。|

### references/master-reference-derivative-prompt-examples.md

|行|处置及执行依据|
|---|---|
|1–36、37–53|保留基准与衍生决策表、独立成稿和图外接线示范。状态定义可引用 M07，但仍要区分计划引用与实际输入。|
|54–77、78–99|保留换衣不换人、不同肉身须重判、年龄变化须有依据。廓形、织纹和可见年龄细节交 Agent；把“具体造型”等写作指令收回方法清单。|
|100–121、122–143|保留世界光向、天气反馈、结构损毁例外。两段均可缩短保持项套话，损毁时不得要求原结构同时完整。|
|144–166、167–189|保留道具改变部位与未变结构、多视角可见边界。具体纹理和构图交 Agent；不合并不同对象的反例。|
|190–221|A/B 分别保留身份连续与年龄变化差异，补 A2。不要将未指定完整背景的自由构图片段当作资产板直接投喂。|
|222–249、250–279|C/D 区分光源变化与降雨反馈，E 区分局部破损与换物，F 区分视角扩展与重建。保留每种关键差异的代表作法，不继续扩充同义案例。|
|280–313|保留从自由构图转入固定五格的实际输入对照。不能把上文四视图直接交作五宫格。|
|314–328、329–342、343–351|保留多参考职责、完整性和责任分工。可合并反复出现的 ID 外置说明，保留独立验收入口。|

**优先压缩结构稿而非删除专业示例。** 54–189 共 3552 字符，含六段“可直接编译的正文结构”；190–279 的 A–F 共 2702 字符，另有固定编译实例。前者部分内容仍是“明确服装廓形”等给作者的指令。建议每类保留触发条件、变化、继承、例外和一个已填实示例，删除与清单重复的结构稿句子。先核对 tests/test_p10_prompt_examples.py 的消费者及各模式，不能把整段长度计为可节省量。

### references/scene-prop-vfx-assets.md

|行|处置及执行依据|
|---|---|
|1–12、13–23|保留空间拆分、相邻关系、朝向、光源与尺度。公堂例可概括为地标反打对照，具体建筑样式交 Agent。|
|24–34|保留多视图拓扑、不可见面、核心复用条件。普通母版不得恢复无条件 M08。|
|35–43、44–50|保留道具资产化、单体与多视图条件、特效只取静态瞬间。材质与环境响应交 Agent。|
|51–61、62–67|保留持有转移、数量守恒、破损状态和固定群体资格。不能把背景人群升级为身份母版。|
|68–74|公共尾节未随 M04–M06 返回。白模筛查与登记在入口 56–61、70、171–178 复核。保留独立阅读边界，不能把此节当作已经装配的证据。|

### references/style-library-fit-and-selection.md

|行|处置及执行依据|
|---|---|
|1–14、15–29|保留证据来源、用户偏好与八维画像。举例可缩，不能只凭题材选卡。|
|30–44|保留精确标签、无排序、无媒介候选、冲突四条行动分支。工具状态不能替用户表态。|
|45–61|把通用适配原理概括为逐卡保留、舍弃、风险与依据。首选及确有差异才附备选的要求保留。|
|62–78、79–93|保留明确采纳、另选或授权代选、有效继承与变更范围。未反对不能视为同意。|
|94–118|保留八项视觉和四项表演的输出映射。末尾对象限制可与转译表合并同义部分，先核实单独读选型资源时的约束可达性。|

### references/style-library-translation.md

|行|处置及执行依据|
|---|---|
|1–17、18–30|保留跨阶段槽位分工及按对象限制。相同技法在静态图、镜头和视频中的落点不同。|
|31–36、37–43|保留已选卡全槽取舍与本次实际采用证据的区别、版本和跨阶段验收接口。匹配字符串不证明转译成立。|
|44–46、47–53|具体可见语言交 Agent。保留参考锁的边界、混合媒介与同作者分组例外，避免把候选变成项目事实。|

### references/visual-style-and-character-assets.md

|行|处置及执行依据|
|---|---|
|1–16、17–36|引言未随两个方法锚点返回，媒体边界另见入口 13。概括风格概念和形容词反例，保留八维判断输入，不混作交付栏位。|
|37–47|光从何来、照到哪里、阴影与时段依据必须保留。日景与夜景可保留为对照，阴天例可缩为漫射光的判断条件；不改变棚光。|
|48–70|保留按目标展开、正式三部分、八项与四项顺序。真人示范可缩短，不能将其升为默认媒介。|
|71–89|保留稳定身份、剧情资料外置和辨识差异。套话清单可缩为一个反例，具体骨相和发式由 Agent 依剧本决定。|
|90–103、104–111|保留角色等级表。不同类别改变建板时机、身份和参考义务，不能按出现次数替代。|
|112–125、126–138|保留年龄、情境、形态触发及首次基准的完整顺序。服装重复解释可并回 3.3，互斥状态仍分稿。|
|139–145|保留模板触发与验收。不要复制八格细节位置到人物方法。|

### 数据和脚本

沿用[原逐文件清单](P10-visual-asset-package-acceptance.md)核对 77 份 JSON。74 张实际卡以 Git 跟踪文件为准，按 ID 对照目录，不按最大编号计数。对全部卡解析 parameters、risks、verification_status 并运行库验证。74 个参数对象互异，风险数组只有 12 种，全部来源状态为 research_text_only。重复风险仍有单卡独立读取职责，不能静默从单卡删除。814 槽为候选，使用时只取适用内容。此处验证结构和使用边界，未独立核实历史来源或逐条艺术论断。

|对象|用途与保留边界|
|---|---|
|style-card.schema.json、style-library-catalog.json、style-library-fit-rules.json|分别约束结构、检索目录、适配规则。不能把目录当完整卡或把排序当授权。|
|scripts/style_library.py 15–93、94–146、147–260、261–292、293–387|结构与派生、查询、推荐、结果诊断、抽取和入口。排序依据属于工具，推荐质量与最终选择分别归 Agent 和用户。|
|scripts/production_templates.py 22–58、59–152、153–204、205–252|变量与围栏、双模式布局、格位及摘要、正文编译。保留控制指令清理、依赖及摘要校验。不能用视觉词命中代替验收。|

## 3. 四层责任与原门复验

每行从左到右分别回答必须读取什么、哪些证据可机械验证、专业结论由谁作出、什么情况才交用户。最后一列是返回点。用户列的“沿用”指复用仍有效的确认，不额外询问。没有为纯专业判断新增关键词判据。下表是判据族和例外追踪，未把全部失败组合当成实测。

|文档及条件|脚本能证实的部分|Agent 必须复核|用户保留事项|失败后返回|
|---|---|---|---|---|
|入口 9–15，获准剧本|项目上下文、工作线、revision、摘要及 uses|版本范围、局部修改影响|变更授权或原剧本冲突|恢复已核实输入，再开原任务|
|入口 78–91，全部任务|task 检查上下文字段和实际资源|条件是否真实、正文是否完整、是否另读|沿用|缺项补事实，再跑同 task。截断先按资源续读|
|T01、M01，查询与提取|按范围查询登记、locator|读源稿，区分别名、同名异物、实体与实例|确需更改事实才裁定|核对索引和源稿后重查，不另建平行库|
|T01/T04/T05，M06|条件装配和记录引用|数量、物权、损毁、跨场状态|剧本歧义影响事实时|回责任源补前态，重查连续性|
|T02、STYLE-FIT|校验卡库、媒介、候选及推荐状态|无排序时读卡比较，排除误录|首次采纳、另选、限定委托或真实媒介冲突|重跑推荐并复查版本和范围|
|T02、M09|确认来源、状态及引用结构|八维分析如何形成八项视觉与四项表演|确认、改版、重开|恢复有效决定后重建受影响基准|
|T02–T05、STYLE-TRANSLATE|槽、引用、证据与正文匹配|是否可见、与真实光源和媒介相容|沿用|保留证据修正文或反向核实采用槽，再编译|
|T03、M02/M03、四格|模板、变量、固定片段|同一可见个体、稳定特征及角色等级|不询问固定背景|纠正身份或回源，再编译|
|T03/T05、八格、M07|CHAR-4 身份依赖、唯一引用和版本|细节是否必要，是否误换人物|沿用|按 A1 区分契约缺陷与输入错误|
|T03/T05、群像、M06|group_board 及 group_size|代表与实际人数、服装和光影继承|沿用|核实群体及 A3 的衍生条件|
|T04/T05、M04、母版及五格|模板及观察槽、M08 条件|世界朝向、地标、拓扑、盲区|真实设定冲突才裁定|修实际机位后核对所有受影响视图|
|T04/T05、M05、道具|一格或四格、背面格位与实体|是否需背面、铭文和结构连续|沿用|修正控制项，原四格复验|
|T04/T05、静态特效|独立请求与固定模式冲突|单一静态瞬间及环境反馈|不得自行新增机制|回获准事实，复核独立正文|
|WHITE-CHECK，先于 T04/T05|缺字段、显式布尔值和目标登记|逐场判断 WB01–07 和例外|明确只交空场时核对授权范围|重新筛查，不能关开关消错|
|M08、空场和站位|共享表面、投影模板、依赖与记录|几何、人数、双地标、分组辨识|沿用|导演事实回 P11，缺目标回 T04，换入口重核|
|M10、衍生目标|模板摘要、通用及专用槽、母版|六类实际变化、必要保持、互斥状态|沿用|按原对象与模式重编，不能删引用避错|
|FIGURE-REGISTER、M07|目标、历史图号及登记引用|是否为新目标或原目标修订|纯文生视频例外需明确|回 inventory，复核所有下游别名|
|M07、图外接线|项目记录匹配、引用及状态字段|实际挂载证据、职责排除和复制纯净度|沿用|未绑定不声称已绑定，恢复原引用复查|
|T05、正式交付与下游|实际记录重算阶段门禁|逐条独立复制、完整性、受影响连续性|用户验收及已接受版本重开|修缺项，重跑阶段全套门禁，再回原任务|

### 失败分流与证据边界

- **当前任务自修**。test_prompt_references 的 test_derivative_repair_and_resume、test_translation_repair_cannot_drop_evidence 与 test_n2d_resources 的 test_white_context_repair_and_resume 覆盖有定位差异后同门重跑，不能丢失原始依赖。A1 则需先承认文档冲突，不能让 Agent 自行改模板。
- **回责任源**。test_p10_p12_artifact_routing_acceptance 的 test_archive_lookup_missing_asset_and_original_task_recovery 和 test_p12_deliverable_contract 的白模入口反例覆盖缺图、引用及入口状态。缺空间调度不能由 P10 猜；目标缺失不能要求 P11 造图号；单纯段引用错误留在下游修。
- **用户裁定**。test_style_confirmation_guard_710 覆盖推荐不能写成确认、确认来源、依据。test_n2d_style_task_assembly 覆盖无排序、排序、显式媒介冲突。查到有效确认先复用；无有效决定才提交具体选项和影响。无排序本身不是用户决定。
- **确实阻塞**。损坏模板不能通过变量补画面，见 test_n2d_templates 的 test_scene_contract_damage_is_not_repaired_by_variables。只有无合法恢复路径时才隔离依赖项，记录对象、输入版本、证据、已试路径、解除条件和续接点。相同输入再次命中 A1 应核对正本，不能循环增删字段。此段是处置推演，未实测自主终止循环。
- **恢复**。用原对象、范围、模式、引用和版本复验，检查受影响的图号、连续性、阶段全套门禁及专业成品，再恢复原任务。test_production_acceptance_gates_728 覆盖状态标记不能替代实际重算。未在真实作品上强行改版、发布或重开。test_p10_style_decision_agent_harness 明确不等于独立模型实跑。

## 4. 装配、量测与复现

文件清单以 Git 跟踪为准。V 的 88 个文件中，入口 19127 字符；按第 2 节顺序八份参考分别为 9635、4745、9346、10678、3221、5986、4555、5854。九份 Markdown 合计 73147。口径为 LF Unicode 字符，不计 JSON 外壳、模型 token 或外部补读。无运行时变更，实际节省为零。

重放原验收第 4 节的 60 次调用，含 P10 的 43 次及 P11 的 17 次。56 种有序 ID 清单，累计 2284562 字符。每个返回列表无重复 ID。将 n2d-p10- 前缀与 style-fit、style-translation 共 29 个不同资源逐次与 resource 正文比较，全部相等。只能证明选中内容一致，不能证明已读整个文件。入口 78–91、白模 69/71、场景 70/72/74 等长行不在这些正文内。入口明确要求的另读必须单列，不能因扫描未命中而一律判缺失。

|任务|次数|单次最小至最大|解释|
|---|---:|---:|---|
|T01|1|10579|默认提取，另测连续性，不由该单例推断所有条件|
|T02|1|22631|含两份共享风格资源|
|T03|7|32195–43646|八格已有母版 32992，加造型变体 43646|
|T04|14|31197–47045|五宫格 36391，加衍生条件 47045|
|T05|20|21634–32288|两类变体同时开启也只加载一次 M10|

另以 tests/test_p10_resources.py 的 p10_context 为基准，按 T01、T03、T04、T05 分别逐个省略 1、3、13、16 个字段，33 次均触发 ConfigError。逐个将 31 个布尔字段设为真均能装配。T03/T05 增加八格造型变化，planned 同取四格，existing 不再追加四格，四组 M07 均含 A1 的错误字段。这些探针不等于穷举所有组合。

M10 正文 10654 字符，以上同条件差值均与它相符。选型资源 5986、转译 4555；T03/T04 默认都装配两者。选型与继承用途不同，不能仅凭长度取消其中一项。先给出继承时仍需的条款清单，再判断能否缩短。原 60 项不代表 P12–P14 全覆盖，下游仅引用相关回归。

以下脚本在仓库根目录以 `PYTHONPATH=tests:scripts python` 执行，可重算样本并将九行表作为实际请求输入。测试用 Python 路径分隔符按平台调整。

```python
from pathlib import Path
from test_n2d_resources import task_with_context, resource
from production_compile import compile_prompt, master_contract
from production_state import ConfigError

report = Path("docs/audits/skill-system/P10-visual-asset-package-acceptance.md")
table = report.read_text(encoding="utf-8").split("## 4. 成本和覆盖")[1]
rows = [s for s in table.splitlines() if s.startswith("|") and s.split("|")[1].isdigit()][:60]
assert len(rows) == 60
orders, seen, total = set(), set(), 0
for row in rows:
    n, task_id, spec = row.split("|")[1:4]
    flags = {}
    for item in spec.split(", "):
        if item != "default":
            key, _, value = item.partition(":")
            flags[key] = False if value == "false" else value or True
    items = task_with_context("N2D-" + task_id, flags)["resources"]
    ids = tuple(i["id"] for i in items)
    assert len(ids) == len(set(ids))
    orders.add(ids)
    for i in items:
        rid = i["id"]
        total += len(i["content"])
        if rid.startswith("n2d-p10-") or rid in ("style-fit", "style-translation"):
            assert resource(rid)["content"] == i["content"]
            seen.add(rid)
print(len(orders), len(seen), total)

doc = Path(".agents/skills/visual-asset-prompt-design/references/image-prompt-delivery.md")
rows = [s for s in doc.read_text(encoding="utf-8").splitlines() if s.startswith("| N2D-P10-TPL-")]
assert len(rows) == 9
for row in rows:
    name, extra, sources = [v.strip() for v in row.split("|")[1:4]]
    name = name.removeprefix("N2D-P10-TPL-")
    field, valid = master_contract(name)
    assert valid == set(sources.replace("N2D-P10-TPL-", "").split("、"))
    values = dict(changes="局部变化", composition="完整入画")
    if extra != "无":
        values.update(dict.fromkeys(extra.split("、"), "已核实的视觉事实"))
    ref = dict(asset="master", role="identity" if field == "identity_id" else "structure",
               status="planned", template_id=sorted(valid)[0], identity_id="B", asset_id="A")
    data = dict(schema_version=1, template_id=name, creation_mode="derivative",
                identity_id="B", asset_id="A", references=[ref], values=values)
    try:
        compile_prompt("image", data)
        print(name, "OK")
    except ConfigError as error:
        print(name, error.code, str(error))
```

全量 `python -m unittest discover -s tests -v` 878 项通过。另跑九模板两模式及道具背面 22 组，正文与摘要等于 #795 合并后基线。引用校验、双总控隔离、技能结构 84 项、风格库 74 卡 814 槽通过。已有测试验证八格拒绝额外字段，却未将 M07 字段表作为输入，故与 A1 同时成立。修复应新增双向一致性测试，不能削弱拒绝断言。

**退出条件**：分别修复 A1、A5 并重跑本文表驱动检查及命令对照；对 A2、A3 给出受支持范围及正反例；将 A4 和结构稿精简单列，按入口、全文和实际装配分别量测。涉及上游事实重开时重新检查用户决定与版本。未开展独立 Agent 自主回退、实际成图或全库艺术来源核实，不将这些项目计作通过。#796 另行安排。
