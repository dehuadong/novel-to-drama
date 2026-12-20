---
name: storyboard-development
description: 依据获准剧本及P10视觉资产设计导演节拍、空间调度、人物站位与表演、动作/术法、摄影镜头、文字分镜及按明确交付范围决定的故事板预演（P11）。负责整场协调、导演叙事专业方法调用、镜头表现与取舍、世界状态及跨镜连续性，并承接整场与分镜诊断、导演层专业审查、获授权的局部修订及修订后复验；独立表演、摄影、调度、剪辑或动作请求直接分流至对应专业技能；不负责静态资产母版或P12视频生成段编译。
---

# N2D-ENTRY-P11｜P11 分镜与故事板设计


直接消费剧本正文的本阶段产物，必须在读取正文时通过 `project context --config FILE --workline WORKLINE` 取得实际剧本 revision 和 SHA-256，并在对应独立 records JSON 记录的 `uses` 中登记 Ref：scope 为 {project: 实际项目ID}，artifact_id 为 script-input，record_id 为 SCRIPT，revision 和 sha256 为本产物实际消费值。仅间接消费剧本的产物沿既有 build_dependency 追踪。不得因查询或其他批次更新而刷新旧消费基线；只有实际复核或修订该产物后才更新其消费引用。剧本变更时以 script-input、当前 revision 和 sha256 构造 CHANGE.json，调用 project affected 核对受影响范围；来源或依赖未验证时不得宣称无影响。

## 执行原则
`storyboard-development`以已验收剧本为唯一剧情依据，以`visual-asset-prompt-design`资产身份、场景固定结构、已选画风和必要模板为输入。`storyboard-development`设计导演节拍、世界空间中的人物动作、摄影机投影及状态事件；不承担`shot-prompt-design`生成段编译，也不改写剧情。主产物为文字分镜，空间图/故事板/预演附件按用户确认的交付范围决定是否制作。允许计划素材占位，不要求真实图片、视频或音频。

## 专业调用与整场协调

从本技能直接进入时，先读取 `storyboard-director/references/p11-horizontal-routing.md#N2D-P11-HORIZONTAL-ROUTING` 及 `storyboard-director/references/production-workflow-anchors.md#N2D-P11-HORIZONTAL-CALL-CONTRACT`。局部诊改、独立审查或单一专业设计按表直接调用，完成后返回发起任务，不要求运行整场五任务。直接指定多个专业问题时分别处理，共用剧本版本和场镜定位。

**自然语言修改入口。** 用户以“第三场故事板不对、情绪不够、镜头太平、光影没层次”等结果或感受提出要求时，先从当前状态、已有产物和最近交付定位场、镜、相位、面板及版本，再据事实源选纵向任务、专业包或下游。不能凭孤立词直接定专业：观众知情与张力先看导演叙事，人物情绪看可见表演，机位与单镜摄影看 CAM，站位路径看 BLOCK，切点看 EDIT；视频段配套预演漏写按 `shot-prompt-design` 的 `shot-prompt-design/SKILL.md#N2D-P12-T04`，原分镜摄影事实错误回 `cinematography-design/SKILL.md#N2D-P11-CAM-T02`。只诊断或“先看看/为什么”不写回；只改当前产物表达不改变批准事实；改专业事实须明确授权并只复核实际受影响下游。能从状态和产物确定的对象版本不重复问，确会影响专业或授权时才问用户可识别的对象、范围或保留项，不要求内部编号。

整场由导演保留节拍、镜头取舍和最终整合权。导演叙事专业判断由 `director-narrative-design` 提供；本技能负责整场协调、专业间取舍与最终整合，不以 `storyboard-development/references/director-decision-and-beats.md#N2D-P11-M01` 的既有概括内容替代 DIR 的完整方法。以下任务中的专业设计入口用于新建；诊改或审查改选同一行对应任务。纵向注册资源仍按触发条件读取，用于核对纵向接口与模板，不能用概括方法替代专业调用。各包返回专业判据、证据、必要的状态提议与未决项，不另建分镜正本。

## 任务入口与路由
### N2D-P11-T01｜场次与节拍
整场新建设计必须调用 `director-narrative-design` 的 ``director-narrative-design/SKILL.md#N2D-P11-DIR-T01``，按本场范围明确八项专业条件并装配对应完整方法资源，取得导演读本、视角/聚焦、观众信息与悬念、行动节拍、观众张力、叙事时空、视觉修辞、类型媒介及 VO/OS 的适用叙事依据；与获准剧本版本、`visual-asset-prompt-design`资产及风格共同核对。随后由纵向导演协调将叙事依据转化为整场节拍目标，调用 `storyboard-development/references/director-decision-and-beats.md#N2D-P11-M01` 及其他适用专业，复用 `visual-asset-prompt-design/references/image-prompt-delivery.md#N2D-P10-M01`、`visual-asset-prompt-design/references/visual-style-and-character-assets.md#N2D-P10-M09`。DIR 的专业设计任务是独立横向任务，不建立对五项纵向任务的依赖，也不替代整场协调。 先用 `resource n2d-p10-white-check` 读取 `visual-asset-prompt-design/references/asset-sheets-and-isometric-blocking.md#N2D-P10-WHITE-CHECK`，按 WB01—WB07 逐场筛查，调度或入口变化后复查。
### N2D-P11-T02｜空间、站位与表演
局部回退先分流：站位、路径、群像或道具交接问题调用 `scene-blocking-design` 的 N2D-P11-BLOCK-T02；个体表演、对白、听戏或反应问题调用 `acting-performance-design` 的 N2D-P11-ACT-T02。纯诊断不写回；获准修订后按横向调用契约复验并恢复原任务，不重跑整场设计。

整场协调时，T02按问题对象组织两个专业责任方：涉及真实空间基准、人物站位/朝向/路径、遮挡、群像区域或道具承托交接时调用 `scene-blocking-design` 的 N2D-P11-BLOCK-T01；涉及具名人物目标、策略、身体行为、对白、听戏、情绪或可见反应时调用 `acting-performance-design` 的 N2D-P11-ACT-T01。两类问题并存时先核定BLOCK空间约束，再由ACT设计人物在该空间中的可执行表演；不得以群像组织替代具名个体表演，也不得由ACT改写世界坐标。
同时读取 `storyboard-development/references/storyboard-and-state-templates.md#N2D-P11-M07` 的状态记录契约。`visual-asset-prompt-design`场景/道具静态资产与风格事实按既有资产ID和版本引用，不在`storyboard-development`复制母版。先用 `resource n2d-p10-white-check` 读取 `visual-asset-prompt-design/references/asset-sheets-and-isometric-blocking.md#N2D-P10-WHITE-CHECK`，按 WB01—WB07 逐场筛查，再填 complex_space。任一命中填 true，读取 `visual-asset-prompt-design/references/asset-sheets-and-isometric-blocking.md#N2D-P10-M08` 和 `visual-asset-prompt-design/references/asset-image-layout-and-purity.md#N2D-P10-TPL-WHITE-BLOCK`。仅查阅模板不新增交付目标。无触发填 false 并记录依据。
### N2D-P11-T03｜摄影、动作与术法镜头
局部回退先分流：摄影机位/投影/构图/运镜调用 `cinematography-design` 的 N2D-P11-CAM-T02；写实身体动作机制调用 `realistic-combat-design` 的 N2D-P11-REAL-T02；武侠身法/兵器机制调用 `martial-combat-design` 的 N2D-P11-MARTIAL-T02；术法或非战斗超自然机制调用 `fantasy-combat-design` 的 N2D-P11-FANTASY-T02。纯诊断不写回；获准修订后按横向调用契约复验并恢复原任务，不重跑整场设计。

摄影任务调用 `cinematography-design` 的 N2D-P11-CAM-T01，摄影机只观察已确认的空间、表演与动作事实。每个动作段按真实机制分流：real_action=true 时调用 `realistic-combat-design` 的 N2D-P11-REAL-T01；martial_action=true 时调用 `martial-combat-design` 的 N2D-P11-MARTIAL-T01；fantasy_action=true 时调用 `fantasy-combat-design` 的 N2D-P11-FANTASY-T01。混合场按镜头/动作段/相位分别判断，多个条件可同时为真；不得按作品题材、服饰或画风互斥选包。普通日常走动、坐下、递物、扶人等表演事务由 `acting-performance-design` 处理，不因一般身体接触自动触发动作机制包。纯摄影调整不重做动作机制；普通烟雾、火焰、光影或静态VFX资产不自动触发FANTASY。
读取 `visual-asset-prompt-design/references/style-library-translation.md#N2D-STYLE-TRANSLATE`（N2D-STYLE-TRANSLATE），继承已确认风格基准，按实际镜头任务转译适用候选，不重新选型。style_fit只用于既有风格适配条件，不代替动作机制分流。
### N2D-P11-T04｜分镜与故事板、预演

**交付范围先确认（装配本任务及 N2D-P11-M08 前）**

用户可用自然语言说要看故事板、走位预演或修改某张面板，不需要懂内部字段。进入本任务前，先在始终可读的本入口完成交付选择；不能先填 `storyboard_artifact`，再由条件读取的 `storyboard-development/references/storyboard-and-previs.md#N2D-P11-M08` 决定是否制作。

1. 查同工作线、批次、场次适用的已确认用户决定，须能追溯来源、适用对象/版本、选择和范围；已有适用决定（含用户明确只要文字或点名附件）直接执行，不重复询问；纯诊断不重开交付选择。P0-B 只继承用户明确提出的要求；历史缺件、旧布尔值、沉默或缺参数都不是“只要文字”。
2. 无决定时，依据剧本、导演节拍、空间调度与动作设计，说明可选用途与风险，向用户推荐类型、逐类型的覆盖单位与具体范围及理由（不预设任何类型的固定数量或全镜要求）。五类用途：生产故事板衔接关键画面与动作相位；剧情推演格核对场级节拍与因果；人工预演附件检查空间、位置与视线；逐镜线稿卡沟通构图与机位；动作专项预演检查关键动作相位、接触与结果。即使推荐只交文字也要请用户确认；风险只支持推荐，动作专业方法触发不等于用户已选附件。逐类范围至少明确：生产故事板是“逐镜核对”还是选定关键画面/相位及依据；剧情推演格是所选节拍／叙事瞬间；人工预演是具体风险及相关场/镜/相位；逐镜线稿卡是所选镜头（一镜一卡或按明确目的组合）；动作专项预演是所选关键相位。技术术法不因术语相似而扩大范围。
3. 未回复或暂缓时，用现有 `open_questions` 保留待决对象、已有推荐、可选范围和恢复条件；不得传默认 `storyboard_artifact`，任务维持 NEEDS_DECISION。可继续不依赖该选择的准备，不宣布本任务交付。恢复沿用原问题，不重复建项。
4. 用户可采纳推荐、明确只要文字、选择任意组合或明确授权你代选。决定后，在现有任务记录和 `state.decisions` 保存 `decision_id`、source=user、evidence、decided_at、revision、scope（project/phase/workline）及 `value`，逐类记明适用场次/镜/版本范围、`scope_refs`（精确目标 ID）、选择及用途；若是授权代选，另记授权边界和判断依据，并解决对应未决项。“都需要”只确认五类，逐一确定各类型的范围后才可制作；不得把一个类型或一张代表格的范围推广给其他类型。覆盖范围是用户决定：模型只能依实际剧本/分镜提出建议，只有用户明确采纳、另行指定或明确授权代选才可记录为已确认；模型不得自行确认。新批次、新工作线、范围扩大、改口或冲突只重开受影响部分，不跨范围沿用。
5. 仅文字映射 `storyboard_artifact=false`；选中任一附件映射 `true`，只执行确认的类型和范围；明确授权代选则按实际选择映射。布尔合法或资源能装配都不是确认凭证。机器确认值：`false` 时不得有 `storyboard_panels`；`true` 时 `value` 取 `{storyboard_artifact:true, basis:"user_confirmed"|"user_delegated", selections:[{selection_kind, scope_refs:[{kind,id}]}]}`，只写用户实际采纳或授权代选的范围。每个类型文件的 `panel_coverage.decision_ref` 必须等于当前用户决定的 `decision_id`，`basis`、`selection_kind`、`scope_refs` 必须分别与确认值精确一致；确认范围应有对应文件，范围外文件或 `true` 却没有文件都不通过。各类型 `scope_refs` 是必须被本类型面板 `source_refs` 覆盖的目标；校验只认确认范围，不设全镜、全场所有节拍或固定格数门槛。交付复核必须核对用户决定依据、实际范围和产物；缺依据或范围不一致时退回确认，不判交付通过。
局部回退先分流：切点与组接调用 `editing-and-transition-design` 的 N2D-P11-EDIT-T02，纯状态登记问题由 N2D-P11-M07 责任方核对。纯诊断不写回，获准修订后按横向调用契约复验并恢复原任务，不重跑整场设计。
涉及切点、组接、反应镜插入或转场时调用 `editing-and-transition-design` 的 N2D-P11-EDIT-T01。摄影与调度先核对相邻镜头的视线、方向与状态，再由导演确认镜头顺序。生成段边界转译交由 `shot-prompt-design`（`shot-prompt-design`），后期声桥与声画预算交由 `audio-editing-design`（`audio-editing-design`）。
按 N2D-STYLE-TRANSLATE（`visual-asset-prompt-design/references/style-library-translation.md#N2D-STYLE-TRANSLATE`）核对面板风格与继承证据。完成逐镜文字分镜与状态增量，调用 `storyboard-development/references/storyboard-and-state-templates.md#N2D-P11-M07`；按已确认的交付范围填写 `storyboard_artifact`。五类附件以 `selection_kind` 分文件：生产故事板、剧情推演格、人工预演附件、逐镜线稿卡、动作专项预演分别在 `P11-storyboards/<WL>/panels/<SC>/<selection_kind>.md` 及同名 `records/<WL>/P11/panels/<SC>/<selection_kind>.json`，只建所选类型；每格一条 `panel` 记录，文件内有一条 `panel_coverage` 覆盖声明。选择生产故事板、剧情推演格、线稿卡、人工预演附件或动作专项预演中任一项时，完整读取 `references/storyboard-and-previs.md#N2D-P11-M08` 及所选小节、对应模板和验收要求；仅文字与状态记录时填 `storyboard_artifact=false`，不装配 N2D-P11-M08、不制作附件。

**正文写可转译的可见、可听事实。** 人读分镜的调度、表演与动作、摄影、光影及声音写清对象、位置、朝向、起势—变化—落点、光源与可听见的结果；不把“由P11/P12处理”“按P11声音计划”“按既定站位就位”“见前文”等阶段分工或流程指代当专业内容，这类管理说明只留在版本、交接或记录区。静态特效如确定没有独立目标，就直说无需独立静态特效，并写出风、叶、衣摆、光等实际可见的动态表现；不把下游阶段名当答案。下游据这些事实按 N2D-P12-M05 转译为模型正文，P11 不代写九栏提示词，也不能省掉其应转译的可见事实。

跨阶段交付接口：`storyboard-development/SKILL.md#N2D-P11-T04` 在 `storyboard-development` 完成交付前必须形成逐镜关键帧/面板所需的主体、景别、机位、空间、动作相位、光影与声音事实，写入逐镜分镜正文及结构化记录；供 `shot-prompt-design` 从已批准镜头/相位直接编写默认人工预演。`shot-prompt-design` 默认人工预演不依赖可选 `storyboard-development` 制作故事板/面板（storyboard_artifact=false 也只表示不交付可选附件，不豁免上述逐镜事实）。
### N2D-P11-T05｜专业审查与交接
按本次审查范围明确 `director_narrative_review`。覆盖导演叙事意图、聚焦、观众信息/悬念、节拍、观众张力、叙事时空、视觉修辞、类型媒介或 VO/OS 时，调用 `director-narrative-design` 的独立审查任务 `N2D-P11-DIR-T03`，按审查对象装配对应完整方法与审查资源；仅在明确授权修订时另行进入 DIR-T02，不由审查任务自行写回。随后按实际覆盖范围调用其他专业技能审查：`acting-performance-design`（N2D-P11-ACT-T03）、`cinematography-design`（N2D-P11-CAM-T03）、`scene-blocking-design`（N2D-P11-BLOCK-T03）、`editing-and-transition-design`（N2D-P11-EDIT-T03）、`realistic-combat-design`（N2D-P11-REAL-T03）、`martial-combat-design`（N2D-P11-MARTIAL-T03）、`fantasy-combat-design`（N2D-P11-FANTASY-T03）。合并 DIR 与其他专业证据并核对跨镜冲突，不自动执行修订。DIR 独立审查结论作为导演叙事维度证据，不替代整场综合判断，也不自动批准返修。获准返修时按总控表选责任包诊改任务，按横向调用契约复验并恢复原任务。
读取 N2D-STYLE-TRANSLATE（`visual-asset-prompt-design/references/style-library-translation.md#N2D-STYLE-TRANSLATE`），审查风格基准及实际变化。审查剧情忠实、空间可拍性、动作因果、连续性、台词、映射及交接；调用 `storyboard-development/references/storyboard-and-state-templates.md#N2D-P11-M09`，通过验收后交付`shot-prompt-design`。 交付复核时，核对 `storyboard-development/SKILL.md#N2D-P11-T04` 的用户决定来源、适用范围与实际交付产物；逐类核对当前 artifact revision、`selection_kind` 与文件一致、`panel_coverage.scope_refs` 与用户确认一致、范围内每个目标被某格的 `source_refs` 覆盖、逐格记录与源镜/节拍/相位一致；旧 revision 的审查结论不能给当前版本放行。缺依据或超出确认范围时退回确认，不判交付通过，不以布尔值或资源装配替代。

模块可按实际任务迭代，不是不可回退的机械瀑布。`storyboard-development/SKILL.md#N2D-P11-T02`必须明确填写 complex_space；`storyboard-development/SKILL.md#N2D-P11-T03`必须明确填写 real_action、martial_action、fantasy_action、style_fit；`storyboard-development/SKILL.md#N2D-P11-T04`的 `storyboard_artifact` 只能由上述已确认交付范围映射，不能作为代用户选择或跳过故事板的默认值。其他触发事实存在时必须读取对应模块，不得因熟悉模板或时间限制省略；确认不需要时标记 false 并不装配。风险或事实存在只支持推荐，不替代用户确认。`shot-prompt-design`生成段规划后可回填映射并复核受影响镜头，但不得反向改变已验收剧情。

## 产物归档、查找与跨阶段回退

### 固定归档位置
执行本阶段产物登记、查询、编译或修订时，必须读取 storyboard-director/references/p0-production-contract.md#N2D-PRODUCTION-DELIVERY-CONTRACT。
output_paths.storyboards 固定为 P11-storyboards；`storyboard-development` 正式分镜固定为 P11-storyboards/<WL>/<SC>.md（一场一文件，SC六位稳定编号）；多集 `inventory.scene_unit_map` 启用时，场分镜、面板和审查改按所属 UNIT 归入 `P11-storyboards/<WL>/<UNIT>/`，并遵守 contract 的 UNIT 路径规则；五类面板按 `selection_kind` 分文件使用 `P11-storyboards/<WL>/panels/<SC>/<selection_kind>.md`（`production`、`story_deduction`、`manual_previs`、`line_art`、`action_previs`，只用所选类型），独立审查使用 `reviews/<SC>.md`；每文件与 records/<WL>/P11/ 下同相对路径 JSON 一一对应，不使用分集源稿、批次号或旧路径回落。旧 `panels/<SC>.md` 不再作为正式或兼容输入，不自动迁移或改写既有文件；如需继续生产，必须按新的分类型布局重建对应面板。

逐镜文字分镜保存在固定场 Markdown，世界状态入口/事件/出口、面板映射及引用保存在对应独立 JSON；不另建状态台账。MD/JSON 对以同一 storyboard artifact 登记，禁止 Markdown 内嵌机器记录。

### P10资产查找与缺失回退
开始分镜前，从production状态文件 `artifacts` 读取`visual-asset-prompt-design`资产的真实登记路径，再使用 `python "<SKILLS_DIR>/storyboard-director/scripts/production.py" project query --config FILE --workline WORKLINE --kind asset --id ID` 或 `--kind alias --id ALIAS` 查找稳定ID、版本和来源路径。按返回的 `source_locator.path` 读取真实资产正文，核对本场适用性；不得扫描无关目录、按文件名猜路径或把查询失败直接解释为资产不存在。出现 `UNINDEXED_SOURCE`、`NO_INDEXED_RECORDS`、`NO_INDEXED_MATCH`、路径错误或登记缺失时，先核对state artifacts、真实文件、独立 record_path、摘要与 locator。

若人物造型、场景拓扑、道具实体/材质/静态状态缺失或错误，暂停当前`storyboard-development`任务并回到`visual-asset-prompt-design`对应任务：人物回 ``visual-asset-prompt-design/SKILL.md#N2D-P10-T03``，场景/道具/静态特效回 ``visual-asset-prompt-design/SKILL.md#N2D-P10-T04``；按对象完整读取相应`visual-asset-prompt-design`专业模块。`visual-asset-prompt-design`修订写回配置指定资产根及所属类别文件，更新真实artifact登记后，调用 `project affected` 并审阅未验证覆盖诊断；返回原`storyboard-development`文件及原场/节拍/镜/状态事件位置，仅复核受影响范围。

### P12反馈与原任务恢复
若`shot-prompt-design`发现导演节拍、空间站位、表演、动作因果、摄影机位/构图或世界状态问题，先按总控表直接进入责任包诊改。下游只提供纵向任务号时，按以下协调入口的局部回退规则转交，不启动整场前置链：导演节拍回 `N2D-P11-T01`，空间/站位/表演回 `N2D-P11-T02`，摄影/动作/术法镜头回 `N2D-P11-T03`，逐镜分镜/状态事件回 `N2D-P11-T04`。`shot-prompt-design`生成段拆分、时间映射或平台提示词表达问题留在`shot-prompt-design`，不因此改动`storyboard-development`。

暂停上游前，在现有`shot-prompt-design`任务交接/当前工作记录中保留原任务ID、`shot-prompt-design`文件路径、生成段ID、对应`storyboard-development`场/节拍/镜/相位、已完成边界、待解决问题、责任事实源和恢复条件；不创建新状态机或历史台账。`storyboard-development`修订后更新`storyboard-development`源稿及artifact revision，执行 `project affected`，再返回原`shot-prompt-design`文件和精确生成段位置继续，只复验实际受影响范围。未经授权不得修改正式剧本或已冻结事实。


## P11正式协调模块与模板资源

- N2D-P11-M01：`references/director-decision-and-beats.md`，负责整场导演决策、跨专业协调与节拍整合；消费 DIR 的导演叙事专业结论，不重复专业分析。
- N2D-P11-M07、N2D-P11-M09：`references/storyboard-and-state-templates.md` 中两个独立锚点，负责分镜/状态与整场审查。
- N2D-P11-M08：`references/storyboard-and-previs.md`，按已确认交付范围条件装配的故事板和预演专业方法。
- N2D-P11-TPL-BEAT：`references/director-decision-and-beats.md`。
- N2D-P11-TPL-SHOT、TPL-SPACE、TPL-STATE：`references/storyboard-and-state-templates.md` 中各自独立锚点。
- N2D-P11-TPL-PANEL：`references/storyboard-and-previs.md` 中的面板模板。
- N2D-P11-TPL-ACTION：`references/combat-construction-and-load.md` 中唯一通用动作记录模板；REAL/MARTIAL/FANTASY及实际消费者引用同一正本。
- N2D-P11-TPL-VFX：`fantasy-combat-design/references/templates-and-review.md#N2D-P11-TPL-VFX` 中FANTASY专业模板正本；动态机制归FANTASY，静态VFX资产仍归`visual-asset-prompt-design`。
- 空间/群像、人物表演、摄影、剪辑及动作/术法机制分别由BLOCK、ACT、CAM、EDIT、REAL、MARTIAL、FANTASY横向专业入口负责；`storyboard-development`纵向任务保留协调、导演裁决、主分镜/状态和整场审查职责。

## 跨阶段接口
`visual-asset-prompt-design`提供人物/场景/道具/静态VFX身份与固定事实；`storyboard-development`只记录动态站位、表演、动作、镜头投影和世界状态变化。`visual-asset-prompt-design`白模模板是唯一事实源，`storyboard-development`引用而不复制。`storyboard-development`状态入口+事件推导出口；镜头投影不等于世界状态，画面外不等于离场。`shot-prompt-design`按镜/相位映射生成段与时间区间；`audio-editing-design`继承声画意图；`ai-production-prompt-development`复核交付。镜头、面板、动作相位、生成段、剪辑镜不是同一单位。

## 分镜交付要求
每镜按适用性说明叙事任务、景别、摄影机位置/观察方向/高度、可见范围、起终构图、主运镜、表演/动作、原对白与发声方式、声音意图、状态事件及切点/连续运动意图。不得为了字段完整虚构台词、动作、光源变化或未知距离。人物心理须转为演员可执行、摄影机可记录的行为。动作须让观众看懂空间、方向、接触、反馈和结果。光线继承`visual-asset-prompt-design`场景基准，仅写必要变化。

## 禁止的机械化规则
不设固定镜数、秒数、焦段、运镜比例、空镜/对白/动作/VFX配额；不强制每句切听者、不强制每场权力逆转、不强制七阶段动作或固定面板数。静止、留白、同景别反打、画外音、合理越轴重建及持续特效均可成立。未经实际制作和测量，镜头时长只标为预算。不得擅改剧本对白、事件顺序或动作结果；发现事实缺口提交用户裁定。

## 交付与验证边界
输出文字分镜、必要的空间调度说明以及在交付范围明确包含故事板/预演时提供可复制提示词。不得声称生成或查看不存在的图像/视频；静态预演不能证明真实运动、口型同步、接触动力学或视频连续性。技能开发测试与作品创作分离；不把CI写入创作流程。

## 场分镜交付规范

### 场头与逐镜唯一人读格式
每场 MD 固定：场标题（SC ID、剧情标题）→导演意图与节拍→场景/人物/道具实际使用的 `visual-asset-prompt-design` 固定图号与中文名称清单（唯一映射，不新增号）→空间与初始站位（含白模触发逐项结果、角色/道具状态及适用白模固定图号）→场景光影基准→按顺序连续编号的逐镜分镜→场出口与衔接。机器 ID 映射/事件/引用在 JSON；正文写可见事实。
每镜必须存在以下字段且顺序固定，不得删栏、以“按需/自由发挥/见专业包/同上”代替决定；不知/无事件写明确“无”，不捏造：
```text
## SC000001-SH0001｜镜头 01
时间预算：X 秒（估算）
叙事任务：
摄影：景别｜等效焦段｜机位与角度｜运镜及其用途
构图：起幅、终幅、可见主体、背景与空间层次
调度：起始位置、朝向、视线、位移及终态
表演与动作：可见行为、神态、动作因果/接触/反馈
光影：继承场基准的具体可见表现及该镜真实变化
声音：环境、拟音、画外声及实际叙事作用
台词：说话者、对象、原文、演法（语气/语速/语言/口音/停顿）、实际发声区间与相应动作相位
剪辑：与上镜关系、本镜出口与下一镜关系
```
- 焦段由 CAM 决定不是一律某值，固定镜写固定，静态写原位，空镜写环境主体与无人，无台词写“无”，无光变写明确继承光源与可见影调。镜头预算为估算，未制作不称实测；不设固定镜数/秒数/焦段/运镜比例。
- 对白原文逐字保留；每句写说话人、对象、原文、演法（语气/语速/语言/口音/停顿）、实际发声区间及相应动作相位，按需交代听者反应、气口和后续动作。普通中文主要对白 4.5 字/秒初估，普通短促未指定演法的次要对白才可用 6 字/秒，指定演法/停顿另计，标点不算发音字；逐句记字数/语速/气口/发声窗预算，时间和动作并行覆盖核算不重复相加；不足回 `storyboard-development` 调整预算或生成段划分，不删改原文。
- 每场必调用 DIR/CAM，按实际调用 BLOCK/ACT/EDIT 与 REAL/MARTIAL/FANTASY（逐镜相位判断，混合可同时命中，不题材互斥）。所有必调用成果须在正文有定位，JSON 记录专业来源引用和正文定位，不只记“已调用”。专项最低决定：DIR 信息焦点/节拍/VO；ACT 视线/微动作/演法/听者反应；CAM 景别焦段机位构图/光影投影；BLOCK 空间锚/位移/遮挡/群像/道具与白模入口；EDIT 切点/接续/声桥；REAL 动力链受力；MARTIAL 身法兵器攻防；FANTASY 触发/路径/作用/反馈。`storyboard-development` 不写最终 `shot-prompt-design` 模型语法，`shot-prompt-design` 不改已确认的导演、表演、摄影、剪辑、动作或因果。


### 前置声线与白模接口
- **`storyboard-development/SKILL.md#N2D-P11-T01` 开始该场导演分镜前必检查所涉说话者及声景基准**（`audio-editing-design/SKILL.md#N2D-P13-T01` 已登记 voice-profiles.md/.json）：读取固定音色/声线锁版本；`storyboard-development` 场头声明本场角色声线来源，每句台词写该声音的实际演法（对象、情绪、语速、气息、停连、重音、听者反应、实际发声区间与相应动作相位），不每句重造音色；VO/OS 另写声源身份与声画关系。缺失先补 T01；新增已确认叙述身份或发现遗漏说话者回 T01，不跳原台词，不把独立旁白冒充画内人物。
- **白模触发逐场复查**：`storyboard-development/SKILL.md#N2D-P11-T01`、`scene-blocking-design`、`cinematography-design` 按 `visual-asset-prompt-design/references/asset-sheets-and-isometric-blocking.md#N2D-P10-WHITE-CHECK` 和导演调度方案逐项判断 WB01—WB07；任一命中 complex_space=true（普通同轴正反打不独立触发），按 P10-T04/T05 的 WHITE-EMPTY/WHITE-BLOCK 目标登记引用其固定图号；`storyboard-development` 只给入口、镜相位变化、出口和道具状态，**不另写白模出图稿**，缺匹配目标回 P10-T04 增补、缺导演事实在本场修，复验后恢复原任务。`shot-prompt-design` 只从相应镜相位构成实际段入口，不新造导演事实；同一入口状态复用同号，实质变化由 `visual-asset-prompt-design` 新号，不重走前段。
- P11-T04 在交付前形成逐镜主体、景别、机位、空间、动作相位、光影和声音事实（含 `shot-prompt-design` 默认人工预演所需），不依赖可选 `storyboard-development` 生产故事板/面板（storyboard_artifact=false 也不豁免）。`shot-prompt-design` 读取 `shot-prompt-design/references/video-prompt-template.md#N2D-P12-M05`、`shot-prompt-design/references/segment-continuity-and-editing.md#N2D-P12-M06`、`shot-prompt-design/references/audio-and-dialogue-sync.md#N2D-P12-M07` 的输入以本场人读正文为专业源。
- 发现上游 `visual-asset-prompt-design` 视觉风格或 `storyboard-development` 导演事实冲突，按原任务责任源修正后恢复；不另建台账。

## 正式产物文档头

`storyboard-development` 正式交付 Markdown 按 `storyboard-director/references/p0-production-contract.md#N2D-PRODUCTION-DELIVERY-CONTRACT`「制作产物文档头（人读）」及 `storyboard-development` 对应行写：权威源列逐场分镜实际采用的 DIR/CAM/BLOCK/ACT/EDIT/REAL/MARTIAL/FANTASY 等任务和 Markdown 标题标识，不把未用专业或整场协调挂作专业来源；输入来源写剧本/上游版本。面板/预演另写类型、用途、验证点与不能验证事项，审查写被审当前版本、判据、证据边界与复验去向。管理头只在可复制提示词块外。
