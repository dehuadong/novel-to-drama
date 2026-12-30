---
name: storyboard-development
description: 依据获准剧本与视觉资产做整场协调、场次节拍、镜头表现与取舍、站位与逐镜设计，核世界状态连续性，交付导演源镜、续接许可、导演生成段、导演人工预演与获准专项。承接整场与分镜诊断、导演层专业审查、获授权的局部修订和修订后复验。独立请求直达导演叙事、人物表演、摄影、场面调度、剪辑、完整动作分镜或独立视觉特效专业。静态资产归 P10，视频生成段编译、新版生产故事板与终稿人工预演归 P12。
---

# 导演分镜与故事板设计

把专业成果整合成连贯的导演场稿。先看用户要解决什么，已有方案能否照用，再决定哪些地方需要设计。

## 请求与执行范围

**自然语言请求。** 只问原因或局部建议时凭片段判断。单项专业问题可直接交该专业，不要求建项、内部编号或跑完整场。建议不作正式验收。正式项目先从状态和同版原稿定位工作线、对象、相位、邻镜与授权。只诊断或审查保留原稿，不写回。获准只改表达时留在当前产物，改事实先回责任源。仅在歧义影响责任或权限时澄清。

新建整场从场次与节拍开始。已有方案先查可用成果，选附件直接进正式导演源镜与附件。视频终稿预演漏格调用 `shot-prompt-design`（`shot-prompt-design/SKILL.md#N2D-P12-T04`），源镜观察错误回摄影诊改。

## 正式项目输入

已建档的制作任务开工及交接前必读 `storyboard-director/references/production-cli.md#N2D-TASK-DELIVERY-AUDIT`。先按实际条件估算与列应交对象，登记后逐项核实；缺项回补后回原任务复验。

以用户指定的获准剧本为唯一剧情依据。核对项目、工作线、场次、授权、已验收的上游登记、实际资产与风格版本。不得擅改对白、关系、事件顺序、行动和结果。正式文字分镜给出续接许可，启用生产板即逐场制源格，剧情格逐场核销。未提供的素材只能列作计划，不要求生成媒体。

直接读剧本时用 `project context --config FILE --workline WORKLINE` 取实际 revision 和 SHA-256，在该产物独立 records JSON 的 `uses` 登记 Ref（scope 为 {project: 实际项目ID}，artifact_id 为 script-input，record_id 为 SCRIPT，revision、sha256 取实际消费值）。间接消费沿 build_dependency 追踪。剧本变化时以 script-input、当前 revision 和 sha256 构造 CHANGE.json，运行 `project affected`。依赖未核实不得称无影响，只有实际复核或修订后才更新消费基线。

## 专业委托与成果采用

需要选专业时查 `storyboard-director/references/p11-horizontal-routing.md#N2D-P11-HORIZONTAL-ROUTING`。授权、活动实例与恢复执行 `storyboard-director/references/production-workflow-anchors.md#N2D-P11-HORIZONTAL-CALL-CONTRACT`。同次委托已经完整取得的同版契约直接复用，独立进入、缺失、换版或授权变化再核。

给出待解决的问题、同版片段、获准事实、可改范围、邻镜出入口、时窗与切点。涉及视觉表达，给出已定风格版本及具体画幅、影像气质、光源、色彩、材质和效果限制。只附相关参考或实际位置。专业自行选择内部方法，一项工作能解决就不按术语拆单。

导演叙事专业判断由 `director-narrative-design` 提供。按事件、原句、节拍或镜号核同版成果的依据、变化和未决项。保留成立的表达与来源，只处理缺口或执行明确专项。冲突按叙事目的、可见性、空间可行性、时间与邻镜连续性取舍。完整成果只补场序、正式镜号和接缝，由导演统一落栏。只登记真实调用，不能用概括方法替代专业调用。查方法、采用旧稿均不作新实例或独审。

授权撤销即停写。已验收内容先核重开授权。剧情、结果或冻结决定有歧义交用户裁定。缺必要依据且无合规补救路径时，列出已查证据、阻塞对象和解除条件，仅暂停相关部分。修后重跑原检查、影响查询及阶段全套检查，复核相邻镜与受影响引用，回原对象、原位置继续。

## 任务入口与路由

### 场次与节拍

开工和签收前必读 storyboard-director/references/p0-production-contract.md#N2D-PRODUCTION-DELIVERY-CONTRACT 与本包 N2D-P11-M01。用 project context 列原稿义务，漏项回补后重跑本阶段 check 及受影响下游。

对照 production-project.json、production-state.json 核本线只读剧本路径、版本、场次与授权。以 production_requirements 决定及凭证核 production_spec 的 aspect_ratio 和 medium。真人写实默认值也须用户确认。仅缺失或冲突项交用户裁定，不从剧本、风格或母版推断。
分镜前核对实际剧本版本、声景与全部说话者的固定声线锁版本（voice-profiles.md 与配对 JSON）。缺失、遗漏或新增已确认叙述身份时调用 `audio-editing-design`（`audio-editing-design/SKILL.md#N2D-P13-T01`），补齐复验后回原场。空镜核声景，不造说话人。
整场新建必须调用 `director-narrative-design`（`director-narrative-design/SKILL.md#N2D-P11-DIR-T01`），由其选读方法。将叙事目标、观众知情边界、揭示顺序、行动与情绪转折、必留证据和待裁定项按 N2D-P11-M01 转成场目标、节拍和各镜观察任务。同版续作只补缺口，诊断只读，修订后回原场核相邻节拍。落稿与核对读 `references/director-decision-and-beats.md#N2D-P11-TPL-BEAT`。
核对已确认资产与风格，读 `visual-asset-prompt-design/references/image-prompt-delivery.md#N2D-P10-M01`、`visual-asset-prompt-design/references/visual-style-and-character-assets.md#N2D-P10-M09`。取 `resource n2d-p10-white-check`，按 WB01—WB07 逐场记录 required、全部 trigger_codes 与依据。普通同轴反打不独立触发。按 N2D-P11-M07 内的 N2D-P11-TPL-SHOT 核获准方案与实际入口，调度或入口改变后复查。

按本线 artifacts 有效 revision 核 record_path、document.path 和双方摘要，由 locator 实读正文。查 inventory 的场、实体和固定图号，核 style_ref、版本、分支、确认依据与风格演法，追变体和 image_target 至图号、中文名与提示正文。缺损留原稿，无权只报缺口。获准按 N2D-P11-T04 补空间目标，复验回原线场镜与相位。

### 空间、站位与表演

按 N2D-P11-M07 内的 N2D-P11-TPL-SPACE 核已验场景、道具和风格版本。复用同版状态，推导按 N2D-P11-WORLD-STATE-CONTRACT，事件用 N2D-P11-TPL-STATE。按 `visual-asset-prompt-design/references/asset-sheets-and-isometric-blocking.md#N2D-P10-WHITE-CHECK` 逐场核对 WB01—WB07，再填 complex_space。任一命中（含已批准融合）填 true，读 `visual-asset-prompt-design/references/asset-sheets-and-isometric-blocking.md#N2D-P10-M08` 和 `visual-asset-prompt-design/references/asset-image-layout-and-purity.md#N2D-P10-TPL-WHITE-BLOCK`。否则填 false 并记依据。此条件只控制方法复核，不授权选型或追加目标。独立白模表面与纯色背景要求不套用到融合图。

先核同版节拍、地标、通道、持物和听见时点，采用成立的方案。

- 站位、朝向、路径、遮挡、群像、道具承托与交接仍需设计或核查时，调用 `scene-blocking-design`（设计 `scene-blocking-design/SKILL.md#N2D-P11-BLOCK-T01`，局部诊改 `scene-blocking-design/SKILL.md#N2D-P11-BLOCK-T02`）。
- 具名人物目标、策略、身体事务、对白、听戏、情绪和反应存在缺口时，调用 `acting-performance-design`（设计 `acting-performance-design/SKILL.md#N2D-P11-ACT-T01`，局部诊改 `acting-performance-design/SKILL.md#N2D-P11-ACT-T02`）。

只调听戏沿用站位，只调通道保留表演和摄影依据。两者都缺先核路线与承托，再核个体可见反应。按入口、生效事件与出口交回站位，把重音、听戏和反应落到对白窗口、相位及邻镜。纯诊断不写回，获准修订按横向调用契约回源复验并恢复原任务。

### 摄影、动作与视觉特效

接入复杂动作分镜时读 `references/combat-construction-and-load.md#N2D-P11-COMBAT-CONSTRUCTION-AND-LOAD`，展开记录时取同文件 N2D-P11-TPL-ACTION。

- 整场未定的普通镜头观察调用 `cinematography-design`（`cinematography-design/SKILL.md#N2D-P11-CAM-T01`，诊改 `cinematography-design/SKILL.md#N2D-P11-CAM-T02`）设计。按观察任务核机位、视角、景别、光学、构图、运动和光影能否显出关键变化，核镜间匹配，不改世界坐标。
- 完整追逐、写实、武侠、阵战或混合交锋调用 `fight-scene-director`（`fight-scene-director/SKILL.md#N2D-P11-FIGHT-T01`），诊改调用 `fight-scene-director`（`fight-scene-director/SKILL.md#N2D-P11-FIGHT-T02`）。提供同版剧情原句、导演意图、目标与结果、权限、造型和能力、场地与起始状态、已有时窗和切点。附上已定视觉风格与具体约束。同版方案合用即整体采用，补正式镜号，保留受力因果、调度、摄影、表演、节奏、切换、声响和动作特效，核时窗、接缝与后态。
- 独立异象、变形、转场或仅改附属效果调用 `visual-effects-design`（`visual-effects-design/SKILL.md#N2D-P11-VFX-T01`），诊改调用 `visual-effects-design`（`visual-effects-design/SKILL.md#N2D-P11-VFX-T02`）。按触发、媒介、传播、作用和解除交回源镜与持续状态，保持动作结果与已定切点。

混合交锋不按题材或画风拆单。普通走动与递物可沿用，静态效果和普通烟火不自动触发。纯摄影不重做机制。读 `visual-asset-prompt-design/references/style-library-translation.md#N2D-STYLE-TRANSLATE` 继承已选风格，明确 style_fit，只控制适配。纯诊断不写回，获准修订回责任专业复验并恢复原任务。

需要按图规划动作时，随原委托给出同版场景全景基础图（完整提示词或用户实图）、人物当期造型、武器、风格与动作窗。已有可辨轨迹图直接解读；只需动作设计时不追加制图。仅制图准备时必读 `references/storyboard-and-state-templates.md` 的“动作轨迹制图”（`resource n2d-p11-trajectory`），保存三稿和返图指导，等用户返回所选图后恢复本次委托。不得把准备稿当作完成的分镜。

### 正式导演源镜与附件

定源镜时必读 `world-state-contract.md#N2D-P11-WORLD-STATE-CONTRACT`。从同版入口和已确认生效事件逐镜推导，跨场和再入重核。入口事实不清回 N2D-P11-T02，投影不清回 N2D-P11-T03。错绑只修引用。确缺匹配目标按权限调用 `visual-asset-prompt-design`（`visual-asset-prompt-design/SKILL.md#N2D-P10-T04`）增补，按 `visual-asset-prompt-design/SKILL.md#N2D-P10-T05` 验收，查影响后回原镜原位，不另写出图稿。

**交付范围先确认。** director_segments_v1 必读 references/storyboard-and-previs.md#N2D-P11-M08-DIRECTOR 和 N2D-BOARD-LAYOUT。文字后默认按场交 director_previs，专项按 storyboard_extras 实际点名范围装配，未答继续独立工作。附件选择不减专业设计。以下三项只适用旧契约。

旧契约必读 N2D-P11-BOARD-SCOPE。先查同项目、工作线、单元、场段、版本与凭证，复用有效决定。P0-B 只继承用户明确提出的要求，纯诊断不重开交付选择。改选、overrides、例外、撤回或冲突只重核受影响范围。

1. 无有效选择时请用户确认，按节拍、空间和动作风险说明用途并推荐。用户可只要文字、采纳推荐、自定组合或明确授权代选。未答或暂缓时不得传默认值，维持 NEEDS_DECISION，在 open_questions 留对象、建议、范围与恢复条件。沉默、“继续”、缺件或上下文布尔值不能代选。继续无关工作，相关交付不放行。
2. 用户决定按上述契约记入 state.decisions。旧 false 仅免生产板。明确关闭两板才在同一对象同时关闭，单免终稿预演保留生产选择。终稿人工预演由 `shot-prompt-design` 依同版终稿逐段核实，manual_previs 仅历史只读，不新增、不抵扣。
3. production 按场交 CLEAN_GRID，覆盖全部应交源镜与相位。story_deduction 逐场核剧情转折及触发或免交依据。line_art 按选镜核构图，action_previs 按关键相位核接触与结果。独立专项保留 basis、selections 与实际范围。由决定推导 panel_methods 再装配，即使 storyboard_artifact 为 false 也可加载获准专项方法，不重开生产板。

必读 N2D-P11-M07。按场序将节拍、知情变化和反应落实到观察位置与切点。两板关闭也核完整源镜、五项意图与续接许可。逐实例核设计或授权修订的版本、实际落栏、原文与取舍，独审只读。

用 N2D-P11-M07 中的 N2D-P11-TPL-SHOT 与适用的 N2D-P11-TPL-STATE写可见可听结果与状态增量，静态特效据实注明。仅文字也须配对记录，供 `shot-prompt-design` 默认人工预演使用，免交按有效决定。确认无事件才写“无”，未知留末次事实与待核区间。镜内对白不足调镜头预算，生成容量不足交 shot-prompt-design 重排，保留原词。不预建段计划，后期声音交 `audio-editing-design`。

已有切点且组接成立时直接采用，跨镜交物核对接触、唯一持有、视线与出口，不重复交接。确需独立组接设计或用户明确委托时调用 `editing-and-transition-design`（`editing-and-transition-design/SKILL.md#N2D-P11-EDIT-T01`），局部诊改调用 `editing-and-transition-design`（`editing-and-transition-design/SKILL.md#N2D-P11-EDIT-T02`）。按相邻镜视线、方向和状态核留切、转场与声画衔接，镜序由导演确认。纯状态登记回 N2D-P11-M07。纯诊断不写回，获准修订按横向调用契约复验并恢复原任务。

旧契约选附件才读 `references/storyboard-and-previs.md#N2D-P11-M08` 内适用方法、模板及验收要求，按 `visual-asset-prompt-design/references/style-library-translation.md#N2D-STYLE-TRANSLATE` 核风格。按制作交付契约分类归档，启用 scene_unit_map 时归入所属集。核对决定、文件内来源并集与实际范围，缺件或越界不得交付。

### 专业审查与交接

按 N2D-P11-WORLD-STATE-CONTRACT 从前后入口反查同版场稿、图号和实际提示词。核轴线、遮挡、头肩、占手与道具唯一性。按 N2D-P11-TPL-SHOT 核触发、获准方案和入口，复用须说明相同事实，缺证回 N2D-P11-T04。

按 N2D-P11-T01 核场头来源。必读 N2D-P11-M07 核场镜顺序、必要相位、五项意图与关系镜告警。只变画幅也逐镜核起幅、关键相位和终幅的站位、视线、运动、遮挡、构图与邻镜连续性。保留合法横版人物板、图号和旧稿，标明受影响镜号与相位，复核前不交接。
按 N2D-P11-T04 核当前 revision 与决定。director_segments_v1 按 N2D-P11-M08-DIRECTOR 复核默认人工预演和已选专项，逐格反查原镜。旧契约生产板、剧情格或专项启用时必读 N2D-P11-M08。按场核剧情格依据，逐格查画面说明、接触与结果。集档列场、源镜、应交与实交格数、版式、版次、引用或免交依据。未分段可独审，无需段号或下游文件。

逐场按 N2D-P11-TPL-SHOT 用 compile storyboard 回读，再做 P11 阶段 check。逐镜核画面、原句、听者反应与回传效果，附件分验。失败按场镜栏回源，修后重读本场，复核邻镜并标明、复核受影响的已有段映射。不得借复验修改独审或替用户改选。

按同版 ordered_shots 核时间窗、场集小计及交接区间。特殊片长诉求保留用户原意，无法兼顾剧情和演法时列出差额与影响交用户决定，不擅改剧本或倒推初始化时长。
设计、独立签审与整场验收分别判断。按实际范围逐域核适用性、同版独审证据和实际落栏，未触发说明依据。仅对缺证的适用项按下列分工补独审，读取完整方法，不重做已有设计。

- 明确 director_narrative_review。涉及意图、聚焦、观众信息与悬念、节拍、张力、时空、修辞、类型媒介或 VO/OS 时填 true，调用 `director-narrative-design`（`director-narrative-design/SKILL.md#N2D-P11-DIR-T03`）。明确不涉及填 false，省略仍未知。
- 人物表演调用 `acting-performance-design`（`acting-performance-design/SKILL.md#N2D-P11-ACT-T03`），摄影调用 `cinematography-design`（`cinematography-design/SKILL.md#N2D-P11-CAM-T03`），调度调用 `scene-blocking-design`（`scene-blocking-design/SKILL.md#N2D-P11-BLOCK-T03`），剪辑调用 `editing-and-transition-design`（`editing-and-transition-design/SKILL.md#N2D-P11-EDIT-T03`）。
- 按实际对象复核。完整交锋、追逐、战斗变形和混合动作调用 `fight-scene-director`（`fight-scene-director/SKILL.md#N2D-P11-FIGHT-T03`）核因果、受力、身法、持有、轨迹、机位、节奏与后态。独立效果调用 `visual-effects-design`（`visual-effects-design/SKILL.md#N2D-P11-VFX-T03`）核媒介、尺度、传播、遮挡、光影、持续与解除。不为动作附属效果重复派单。

按 `visual-asset-prompt-design/references/style-library-translation.md#N2D-STYLE-TRANSLATE` 核风格继承，读 N2D-P11-M09 及 `references/professional-review-contract.md#N2D-P11-PROFESSIONAL-REVIEW-CONTRACT`。完整契约含证据段。单专业只读诊断或独审按同文件 N2D-P11-PROFESSIONAL-REVIEW-EVIDENCE 登记。汇总九域证据。空间任务必须明确填写 complex_space，摄影任务必须明确填写 style_fit，复核各项触发依据及必读资源。逐类核文件、selection_kind 与 panel_coverage.scope_refs，逐格核 source_refs 的源镜、节拍、相位，以文件内并集核整类覆盖。旧结论、越界、缺件或未决不能放行。

审查只读，获准返修后才按横向调用契约转责任包诊改，导演叙事修订调用 `director-narrative-design`（`director-narrative-design/SKILL.md#N2D-P11-DIR-T02`）。复验跨镜冲突并恢复原任务。新版复核通过后转 N2D-P11-T06。仅旧版验收后交 `shot-prompt-design` 按续接许可组段。下游依实际出现位置和切入时点取分离 entry_white_ref 或融合 entry_layout_ref，互斥，不写入源镜。

### 导演生成段规划与交接

director_segments_v1 下，“给这一场分段”进 N2D-P11-T06。先核授权 UNIT、N2D-P11-T05 同版只读复核及按场人工预演。必读 N2D-P11-M07、N2D-P11-WORLD-STATE-CONTRACT、references/director-segment-planning.md#N2D-P11-M10。需要重核整场时用 scene_review 读 N2D-P11-M09。仅本任务可在原场稿末节及配对记录写导演段。缺许可或相位回 N2D-P11-T04，缺专业依据回原任务，局部诊断不写源。复读全部出现项、两侧交接和实际正文，再核阶段门。

## 归档、查找与恢复

登记、查询、编译或修订必读 `storyboard-director/references/p0-production-contract.md#N2D-PRODUCTION-DELIVERY-CONTRACT`。output_paths.storyboards 固定为 P11-storyboards。以 `P11-storyboards/<WL>/` 和 `records/<WL>/P11/` 为根。启用 scene_unit_map 时两侧均加所属 `<UNIT>/`，不得回落平铺。场稿 `<SC>.md`（六位稳定场号）、附件 `panels/<SC>/<selection_kind>.md`、审查 `reviews/<SC>.md` 各配同相对路径 JSON。只建所选类型，旧式单文件面板按类型重建，不自动迁移。人读稿与记录成对登记，状态入口、事件、出口、映射与引用在独立 JSON，不嵌入 Markdown，不另建台账。

分镜前查 production 状态 artifacts 及 `python "<SKILLS_DIR>/storyboard-director/scripts/production.py" project query --config FILE --workline WORKLINE --kind asset --id ID`（别名用 `--kind alias --id ALIAS`）。按 source_locator.path 核实正文、版本与适用范围。未索引、无匹配或路径错误先查登记、文件、record_path、摘要与 locator，不扫目录、不凭文件名或查询失败判定缺失。

静态造型有误调用 `visual-asset-prompt-design`（`visual-asset-prompt-design/SKILL.md#N2D-P10-T03`），场景拓扑、道具或静态特效有误调用 `visual-asset-prompt-design`（`visual-asset-prompt-design/SKILL.md#N2D-P10-T04`）。暂停相关部分，读对应专业方法，按授权修回配置指定的资产根与类别文件，更新真实登记并运行 `project affected`。区分已覆盖与未知，回原场、节拍、镜或事件复验。

下游反馈先按事实源选专业诊改。仅有纵向定位时，节拍回 N2D-P11-T01，站位或表演回 N2D-P11-T02，摄影或机制回 N2D-P11-T03，逐镜或状态回 N2D-P11-T04。调整源镜许可回 N2D-P11-T04，实际改段、模型时间映射或表达留在 `shot-prompt-design`。在原任务保留任务 ID、源路径和版本、生成段、场镜相位、已完成边界、问题、责任源与恢复条件。更新获准修订的源稿及 revision，查影响、复验受影响引用和连续性，再回原文件原段重装继续，不改冻结事实。

## P11正式协调模块与模板资源

同次委托复用完整同版资源。N2D-P11-M07 已含逐镜、空间和状态模板，N2D-P11-M08 已含生产板模板 N2D-P11-TPL-PANEL，仅缺所需片段时独取。
独立视觉效果用 `visual-effects-design/SKILL.md#N2D-P11-TPL-VFX`，静态身份回资产源。

## 场分镜交付规范

逐镜交付使用主稿内的逐镜主模板，缺该片段才独取 `storyboard-and-state-templates.md#N2D-P11-TPL-SHOT`。按其中的场头、固定栏序和对白算法填写。场头核对本线剧本版本、成片画幅、表现形式、资产与风格来源，列声线来源，逐句沿用固定音色。VO/OS 区分声源身份与声画关系。必要事实未核实不得交付，保留末次确认事实、未知区间及待查来源。

交付前跨栏核对，发现矛盾回原镜处理。

- 沿机位路径核起幅、关键相位与终幅。主体受光、视线和遮挡能否让观众在应知时看到变化，听者反应和切点能否落在实际时窗内？
- 以双地标核通道、接触、承托及动作反馈。按同一实例核前镜出口和后镜入口，共同接触保持原承托，接稳且松手才转移唯一持有与占手。提议、遮挡、画框左右及生成段边界不改世界事实。
- 静态身份、造型、材质与拓扑取已确认资产，动态事实由分镜确认。按逐镜主模板复核实际入口和固定图号。正文可定位，配对 JSON 核来源、版本和摘句。
- 不设镜数、时长、焦段、运动、反应、反转、动作阶段或格数配额。允许留白、画外音和有依据的越轴重建。时长未经测量只记预算。按确认范围提供附件与可复制提示词。未见媒体不声称已验图，静态预演不能证明运动、口型、接触动力学或视频连续性。

## 正式产物文档头

按制作交付契约中分镜对应行写在可复制块外。权威源只列实际采用的专业任务与实际方法的注册定位，不用整场协调冒充专业来源。输入列剧本与上游版本。面板列类型、用途、验证点及盲区，审查列被审版本、判据、证据边界与复验去向。
