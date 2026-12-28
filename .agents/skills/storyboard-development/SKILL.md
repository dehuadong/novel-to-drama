---
name: storyboard-development
description: 依据获准剧本及P10视觉资产设计导演节拍、空间调度、人物站位与表演、动作/术法、摄影镜头、文字分镜及按明确交付范围决定的故事板预演（P11）。负责整场协调、导演叙事专业方法调用、镜头表现与取舍、世界状态及跨镜连续性，并承接整场与分镜诊断、导演层专业审查、获授权的局部修订及修订后复验；独立表演、摄影、调度、剪辑或动作请求直接分流至对应专业技能；不负责静态资产母版或P12视频生成段编译。
---

# 导演分镜与故事板设计

把专业成果整合成连贯的导演场稿。先看用户要解决什么，已有方案能否照用，再决定哪些地方需要设计。

## 请求与执行范围

- 只问原因或需要局部建议时，先看给出的片段。单项专业问题可直接交该专业，不要求建项、内部编号或跑完整场。建议不作正式验收。
- 新建整场从场次与节拍开始。已有方案先核同版依据与邻镜，只处理缺口。仅选附件从正式导演源镜与附件进入，沿用有效决定。
- 正式项目的局部委托也要核工作线、版本与授权。诊断或审查保留原稿，修订前确认可改范围，许可撤销即停写。
- 视频段配套预演漏写回 `shot-prompt-design`（`shot-prompt-design/SKILL.md#N2D-P12-T04`），源镜观察错误回摄影诊改。

## 正式项目输入

已建档的制作任务开工及交接前必读 `storyboard-director/references/production-cli.md#N2D-TASK-DELIVERY-AUDIT`。先按实际条件估算与列应交对象，登记后逐项核实；缺项回补后回原任务复验。

以用户指定的获准剧本为唯一剧情依据。核对项目、工作线、场次、授权、已验收的上游登记、实际资产与风格版本。不得擅改对白、关系、事件顺序、行动和结果。正式文字分镜给出续接许可，启用生产板即逐场制源格，剧情格逐场核销。未提供的素材只能列作计划，不要求生成媒体。

直接读剧本时用 `project context --config FILE --workline WORKLINE` 取实际 revision 和 SHA-256，在该产物独立 records JSON 的 `uses` 登记 Ref（scope 为 {project: 实际项目ID}，artifact_id 为 script-input，record_id 为 SCRIPT，revision、sha256 取实际消费值）。间接消费沿 build_dependency 追踪。剧本变化时以 script-input、当前 revision 和 sha256 构造 CHANGE.json，运行 `project affected`。依赖未核实不得称无影响，只有实际复核或修订后才更新消费基线。

## 专业委托与成果采用

需要选专业时查 `storyboard-director/references/p11-horizontal-routing.md#N2D-P11-HORIZONTAL-ROUTING`。正式调用执行 `storyboard-director/references/production-workflow-anchors.md#N2D-P11-HORIZONTAL-CALL-CONTRACT`。同次委托已经完整取得的同版契约直接复用，缺失、换版或另起任务再核。

给出待解决的问题、同版片段、获准事实、可改范围、邻镜出入口、时窗与切点。涉及视觉表达，给出已定风格版本及具体画幅、影像气质、光源、色彩、材质和效果限制。只附相关参考或实际位置。专业自行选择内部方法，一项工作能解决就不按术语拆单。

**自然语言修改入口。** “镜头太平”先辨观众信息、人物反应、实际位置、摄影投影与切点。正式项目从状态和原稿定位对象、版本及相位。只诊断不写回。仅改表达留在当前产物，只有歧义影响结果或授权才追问。

导演叙事专业判断由 `director-narrative-design` 提供。接收以事件、原句、节拍或镜号定位的可用段落，核对依据、前后变化和未决项。保留成立的表达和来源，只补场序、正式镜号和接缝，由阶段整合十栏，不让各专业重复填表。提案冲突按叙事目的、可见性、空间可行性、时间和邻镜连续取舍。只登记实际调用，不能用概括方法替代专业调用，采用已有成果也不等于独立签审。

局部表达有误且授权充分时自修。事实有误回责任源，已验收内容先核重开授权。剧情、结果或冻结决定有歧义交用户裁定。缺必要依据且无合规补救路径时，列出已查证据、阻塞对象和解除条件，仅暂停相关部分。修后重跑原检查、影响查询及阶段全套检查，复核相邻镜与受影响引用，回原对象、原位置继续。

## 任务入口与路由

### 场次与节拍

开工和签收前必读 storyboard-director/references/p0-production-contract.md#N2D-PRODUCTION-DELIVERY-CONTRACT 与本包 N2D-P11-M01。用 project context 列原稿义务，漏项回补后重跑本阶段 check 及受影响下游。

先对照 production-project.json 与 production-state.json，核本工作线获准的只读剧本路径、版本、场次范围和授权。逐项比对 production_spec 的 aspect_ratio、medium 与有效 production_requirements 决定及用户确认依据。真人写实默认值也须用户确认。缺失或冲突时保留已确认项，只请用户裁定受影响项，禁止从剧本、风格或母版推断。
分镜前核对实际剧本版本、声景与全部说话者的固定声线锁版本（voice-profiles.md 与配对 JSON）。缺失、遗漏或新增已确认叙述身份时调用 `audio-editing-design`（`audio-editing-design/SKILL.md#N2D-P13-T01`），补齐复验后回原场。空镜核声景，不造说话人。
整场新建必须调用 `director-narrative-design`（`director-narrative-design/SKILL.md#N2D-P11-DIR-T01`），由专业判断条件并读取适用方法。将交回的叙事目标、观众知情边界、揭示顺序、行动与情绪转折、必留证据和待裁定项按 N2D-P11-M01 转成整场目标和各镜观察任务。局部叙事问题直接交导演叙事专业，不强制整场重做。落稿、映射或核对时再读 `references/director-decision-and-beats.md#N2D-P11-TPL-BEAT`。
核对已确认资产与风格，读 `visual-asset-prompt-design/references/image-prompt-delivery.md#N2D-P10-M01`、`visual-asset-prompt-design/references/visual-style-and-character-assets.md#N2D-P10-M09`。先取 `resource n2d-p10-white-check`（`visual-asset-prompt-design/references/asset-sheets-and-isometric-blocking.md#N2D-P10-WHITE-CHECK`），按 WB01—WB07 逐场筛查，调度或入口改变后复查。

沿本线 artifacts 取已验收且仍有效的当前 revision 的 record_path 和 document.path，验两侧摘要，按 locator 实读对应正文块。先查 inventory 的场、实体与固定图号，核 style 的 style_ref、版本、分支、确认依据与风格演法，再追本场实体、适用变体、image_target 至图号、中文名和提示正文。白模命中时同查对应空场与站位图。方法页不能代替实物。缺损保留原稿，有写权才回资产包同号修复或回声音包补锁，无权只报缺口。复验后回原线、场、镜和相位。

### 空间、站位与表演

引用已验收的场景、道具及风格版本，读 N2D-P11-M07 和 N2D-P11-TPL-SPACE。涉及动态事实必读 N2D-P11-WORLD-STATE-CONTRACT 和 N2D-P11-TPL-STATE。取 `resource n2d-p10-white-check`（`visual-asset-prompt-design/references/asset-sheets-and-isometric-blocking.md#N2D-P10-WHITE-CHECK`），逐场核对 WB01—WB07，再填 complex_space。任一命中填 true，读 `visual-asset-prompt-design/references/asset-sheets-and-isometric-blocking.md#N2D-P10-M08` 和 `visual-asset-prompt-design/references/asset-image-layout-and-purity.md#N2D-P10-TPL-WHITE-BLOCK`。否则填 false 并记依据。查阅不新增交付目标。

先核已有站位、通道、持物和听见时点。已有方案成立就直接采用。

- 站位、朝向、路径、遮挡、群像、道具承托与交接仍需设计或核查时，调用 `scene-blocking-design`（设计 `scene-blocking-design/SKILL.md#N2D-P11-BLOCK-T01`，局部诊改 `scene-blocking-design/SKILL.md#N2D-P11-BLOCK-T02`）。
- 具名人物目标、策略、身体事务、对白、听戏、情绪和反应存在缺口时，调用 `acting-performance-design`（设计 `acting-performance-design/SKILL.md#N2D-P11-ACT-T01`，局部诊改 `acting-performance-design/SKILL.md#N2D-P11-ACT-T02`）。

只调听戏沿用站位，只调通道保留表演。两者都缺才共享同版约束，先核路线和承托，再核可见反应。群像不能替代个体反应，表演不改世界坐标。纯诊断不写回，获准修订按横向调用契约复验并恢复原任务。

### 摄影、动作与视觉特效

按实际委托选择专业，明确 style_fit。接入复杂动作分镜时读 `references/combat-construction-and-load.md#N2D-P11-COMBAT-CONSTRUCTION-AND-LOAD`，展开记录时取同文件 N2D-P11-TPL-ACTION。

- 整场未定的普通镜头观察调用 `cinematography-design`（`cinematography-design/SKILL.md#N2D-P11-CAM-T01`，诊改 `cinematography-design/SKILL.md#N2D-P11-CAM-T02`）设计。直接采用动作镜头的既定机位与调度，不要求另交摄影方案。
- 完整追逐、写实、武侠、阵战或混合交锋调用 `fight-scene-director`（`fight-scene-director/SKILL.md#N2D-P11-FIGHT-T01`），诊改调用 `fight-scene-director`（`fight-scene-director/SKILL.md#N2D-P11-FIGHT-T02`）。提供同版剧情原句、导演意图、目标与结果、权限、造型和能力、场地与起始状态、已有时窗和切点。附上已定视觉风格与具体约束。已有直接设计的动作分镜先核同版依据，合用即采用。由本阶段编排正式镜号与十栏，保留动作因果、调度、摄影、切换、声响和动作特效，核整场预算、邻镜衔接及出口状态，只登记真实调用。
- 独立异象、变形、转场或仅改附属效果调用 `visual-effects-design`（`visual-effects-design/SKILL.md#N2D-P11-VFX-T01`），诊改调用 `visual-effects-design`（`visual-effects-design/SKILL.md#N2D-P11-VFX-T02`）。按镜合入描述，保持动作结果与已定切点。

混合交锋一次完成，另有独立委托才分开处理，不按题材、服饰或画风互斥。普通走动、递物已有可用表现就沿用，静态特效、普通烟火不自动触发。纯摄影不重做机制。读 `visual-asset-prompt-design/references/style-library-translation.md#N2D-STYLE-TRANSLATE` 继承已选风格，style_fit 只控制适配。纯诊断不写回，获准修订复验并恢复原任务。

需要按图规划动作时，随原委托给出同版场景全景基础图（完整提示词或用户实图）、人物当期造型、武器、风格与动作窗。已有可辨轨迹图直接解读；只需动作设计时不追加制图。仅制图准备时必读 `references/storyboard-and-state-templates.md` 的“动作轨迹制图”（`resource n2d-p11-trajectory`），保存三稿和返图指导，等用户返回所选图后恢复本次委托。不得把准备稿当作完成的分镜。

### 正式导演源镜与附件

定源镜时必须读 world-state-contract.md#N2D-P11-WORLD-STATE-CONTRACT 的实际入口与回补方法。逐镜从同版场入口推算，跨场、同场再入及位置或持物改变后分别核。入口事实不清回 N2D-P11-T02，视角与遮挡不清回 N2D-P11-T03，缺匹配图交 `visual-asset-prompt-design/SKILL.md#N2D-P10-T04`。

**交付范围先确认。** 必读 N2D-P11-BOARD-SCOPE，先复用开工决定，核本段适用性后才填 `storyboard_artifact` 和装配条件资源。用户以自然语言选择，无需提供内部编号。

1. 查同工作线、批次、场次及版本的用户决定，适用则复用，纯诊断不重开交付选择。P0-B 只继承用户明确提出的要求，独立任务沿用相同判据。历史缺件、旧布尔值、沉默或缺参数都不是仅文字的决定。
2. 无决定时，依剧本、节拍、空间与动作说明推荐范围、用途和风险。即使推荐只交文字也要请用户确认。启用生产板即按同版源镜与相位全量交付，专项委托单列。
   - 生产故事板按场交 CLEAN_GRID，覆盖全部源镜。先静音看因果、视点与调度，再带声核重音、气口和反应。
   - 剧情推演格按场核对起因、转折和结果，逐场登记触发或免交依据。
   - 人工预演附件仅查历史，不再新增。空间、位置或视线风险退相应专业复核。
   - 逐镜线稿卡沟通构图与机位，列所选镜头，一镜一卡或按明确目的组合。
   - 动作专项预演核对接触与结果，列关键相位。机制触发不等于已选附件。
3. 未答或暂缓时不得传默认值，维持 NEEDS_DECISION。在 `open_questions` 记录对象、推荐、范围和恢复条件，续接同一问题。继续不依赖该决定的准备，不交付本任务。
4. 用户可选文字、采纳推荐、自定组合或明确授权你代选。只执行确认的类型和范围。“都要”仍须逐类确定范围，代选记录授权边界及理由。新批次、工作线、版本变化、扩围、撤回或冲突只重开受影响部分。
5. 在任务记录和 `state.decisions` 保存 decision_id、key、source=user、evidence、decided_at、revision、scope（project/phase/workline）、value 及场镜版本依据。解决对应未决项。仅文字时 value=false、storyboard_artifact=false，不得有 storyboard_panels。选附件时由实际决定映射 true，value 为 `{storyboard_artifact:true, basis:"user_confirmed"|"user_delegated", selections:[{selection_kind, scope_refs:[{kind,id}]}]}`。关闭生产板仍有独立专项委托时，同一对象保留 storyboard_artifact:false、basis 与专项 selections，装配时加载专项方法，不重开生产板。布尔值或资源可读不能代替确认。

先按 N2D-P11-M07 核场序、完整源镜与五项导演意图，再决定应交附件。关闭两板也要核源镜。按每场的剧情转折把节拍落到镜头。先问谁知道什么、做了什么、谁如何反应，再选机位和切点。镜头逐一绑定同名标题，按 N2D-P11-TPL-SHOT 从场头复读到出口。横向设计或授权修订必须回查该实例的实际落栏。诊断与独审保留原结论。

逐镜写主稿及状态增量，必读 N2D-P11-M07 和 N2D-P11-TPL-SHOT。动态事实须合读 N2D-P11-WORLD-STATE-CONTRACT 与 N2D-P11-TPL-STATE。按模板写可见可听结果。无独立静态特效时据实说明，只写确有的可见变化。结构记录与正文一致，供 `shot-prompt-design` 默认人工预演使用，仅文字也不得省略。确认无事件才写“无”，未知留末次事实与待核区间。镜内对白不足调镜头预算，生成容量不足交 shot-prompt-design 重排，保留原词。分镜不代写视频提示词。下游读取 `shot-prompt-design/references/video-prompt-template.md#N2D-P12-M05`、`shot-prompt-design/references/segment-continuity-and-editing.md#N2D-P12-M06` 和 `shot-prompt-design/references/audio-and-dialogue-sync.md#N2D-P12-M07` 转译，不反改源镜。后期声桥和声画预算交 `audio-editing-design`。

已有切点且组接成立时直接采用，跨镜交物核对接触、唯一持有、视线与出口，不重复交接。确需独立组接设计或用户明确委托时调用 `editing-and-transition-design`（`editing-and-transition-design/SKILL.md#N2D-P11-EDIT-T01`），局部诊改调用 `editing-and-transition-design`（`editing-and-transition-design/SKILL.md#N2D-P11-EDIT-T02`）。先核相邻镜视线、方向和状态，镜序由导演确认。纯状态登记回 N2D-P11-M07。纯诊断不写回，获准修订按横向调用契约复验并恢复原任务。

选附件才完整读取 `references/storyboard-and-previs.md#N2D-P11-M08`、所选小节、模板及验收要求，按 `visual-asset-prompt-design/references/style-library-translation.md#N2D-STYLE-TRANSLATE` 核风格。按制作交付契约归档，启用 scene_unit_map 时归入所属集。每类按 selection_kind 分文件，一对 MD/JSON、一条 panel_coverage，每格一条 panel。decision_ref 对应当前 decision_id，核对 basis 与 selection_kind。生产板 scope_refs 按本场全部源镜推导，专项按委托范围。每格 source_refs 可回查，文件内并集覆盖已选目标。缺依据或范围不一致回确认，缺文件、越界或遗漏均不得交付。

### 专业审查与交接

按 N2D-P11-WORLD-STATE-CONTRACT 从本场源镜与前后入口反查同版场稿、图号和实际资产提示词。核对前景遮挡、轴线、头肩朝向、双手占用及道具唯一性，复用结论必须说明哪项空间事实相同，缺证退原入口。

必读 N2D-P11-M07 核完整场序、逐镜顺序、必要相位、五项意图和关系镜告警。先按 N2D-P11-T01 复核场头来源。只变画幅也须逐镜看起幅、关键相位和终幅，复查框内站位、视线、运动、遮挡、构图与邻镜连续性。保留合法横版人物板和原图号。标出受影响的镜号与相位，已有实际映射时再标受影响的生成段，保留旧稿，复核前不交接。局部只回相关对象与方法。
生产板、剧情格或专项启用时必读 N2D-P11-M08。按源镜和相位查每格对应的真实画面说明、可见接触与动作结果，按场查剧情格和依据。集档列场、源镜、应交与实交格数、版式、版次、引用或免交依据，缺项退原场镜，修复后复查相邻入口再交下游。未分段也能独立审查，不要求段号或下游文件。

先按 N2D-P11-TPL-SHOT 用 compile storyboard 回读每个正式场文件，再做 P11 阶段 check。逐镜对照画面、原句和听者反应，核回传建议是否解决原问题，分开验附件。失败按场、镜、栏回原任务，修复后重读该场、复核邻镜和已存在的生成段映射。不得借复验修改独审或替用户改选。

必取 `resource n2d-p11-tpl-shot`（N2D-P11-TPL-SHOT），按同版 ordered_shots 核时间窗、场集小计及交接区间。特殊片长诉求保留用户原意，无法兼顾剧情和演法时列出差额与影响交用户决定，不擅改剧本或倒推初始化时长。
设计、独立签审与整场验收分别判断。按实际范围逐域核适用性、同版独审证据和实际落栏，未触发说明依据。仅对缺证的适用项按下列分工补独审，读取完整方法，不重做已有设计。

- 明确 director_narrative_review。涉及意图、聚焦、观众信息与悬念、节拍、张力、时空、修辞、类型媒介或 VO/OS 时填 true，调用 `director-narrative-design`（`director-narrative-design/SKILL.md#N2D-P11-DIR-T03`）。明确不涉及填 false，省略仍未知。
- 人物表演调用 `acting-performance-design`（`acting-performance-design/SKILL.md#N2D-P11-ACT-T03`），摄影调用 `cinematography-design`（`cinematography-design/SKILL.md#N2D-P11-CAM-T03`），调度调用 `scene-blocking-design`（`scene-blocking-design/SKILL.md#N2D-P11-BLOCK-T03`），剪辑调用 `editing-and-transition-design`（`editing-and-transition-design/SKILL.md#N2D-P11-EDIT-T03`）。
- 按实际对象复核。完整交锋、追逐、战斗变形和混合动作调用 `fight-scene-director`（`fight-scene-director/SKILL.md#N2D-P11-FIGHT-T03`）核因果、受力、身法、持有、轨迹、机位、节奏与后态。独立效果调用 `visual-effects-design`（`visual-effects-design/SKILL.md#N2D-P11-VFX-T03`）核媒介、尺度、传播、遮挡、光影、持续与解除。不为动作附属效果重复派单。

按 `visual-asset-prompt-design/references/style-library-translation.md#N2D-STYLE-TRANSLATE` 核风格继承，读 N2D-P11-M09 及 `references/professional-review-contract.md#N2D-P11-PROFESSIONAL-REVIEW-CONTRACT`。已有完整契约不重读其中证据段；单专业只读诊断或独审按同文件 N2D-P11-PROFESSIONAL-REVIEW-EVIDENCE 登记。汇总九域证据，核对剧情、节拍、空间、摄影、表演、动作、连续性、声音与预算。空间任务必须明确填写 complex_space，摄影任务必须明确填写 style_fit，复核各项触发依据及必读资源。按 N2D-P11-T04 查用户决定和当前 revision，逐类核文件、selection_kind 与 panel_coverage.scope_refs，逐格核 source_refs 的源镜、节拍、相位，以文件内并集核整类覆盖。旧结论、越界、缺件或未决不能放行。

独立结论不替代整场取舍。审查只读，获准返修后才按横向调用契约转责任包诊改，导演叙事修订调用 `director-narrative-design`（`director-narrative-design/SKILL.md#N2D-P11-DIR-T02`）。复验跨镜冲突并恢复原任务。通过验收后交 `shot-prompt-design`，由其按源镜许可编排实际生成段，复核受影响镜头，不改已批准剧情。

## 归档、查找与恢复

登记、查询、编译或修订必读 `storyboard-director/references/p0-production-contract.md#N2D-PRODUCTION-DELIVERY-CONTRACT`。output_paths.storyboards 固定为 P11-storyboards。以 `P11-storyboards/<WL>/` 和 `records/<WL>/P11/` 为根。启用 scene_unit_map 时两侧均加所属 `<UNIT>/`，不得回落平铺。场稿 `<SC>.md`（六位稳定场号）、附件 `panels/<SC>/<selection_kind>.md`、审查 `reviews/<SC>.md` 各配同相对路径 JSON。只建所选类型，旧式单文件面板按类型重建，不自动迁移。人读稿与记录成对登记，状态入口、事件、出口、映射与引用在独立 JSON，不嵌入 Markdown，不另建台账。

分镜前查 production 状态 artifacts 及 `python "<SKILLS_DIR>/storyboard-director/scripts/production.py" project query --config FILE --workline WORKLINE --kind asset --id ID`（别名用 `--kind alias --id ALIAS`）。按 source_locator.path 核实正文、版本与适用范围。未索引、无匹配或路径错误先查登记、文件、record_path、摘要与 locator，不扫目录、不凭文件名或查询失败判定缺失。

静态造型有误调用 `visual-asset-prompt-design`（`visual-asset-prompt-design/SKILL.md#N2D-P10-T03`），场景拓扑、道具或静态特效有误调用 `visual-asset-prompt-design`（`visual-asset-prompt-design/SKILL.md#N2D-P10-T04`）。暂停相关部分，读对应专业方法，按授权修回配置指定的资产根与类别文件，更新真实登记并运行 `project affected`。区分已覆盖与未知，回原场、节拍、镜或事件复验。

下游反馈先按事实源选专业诊改。仅有纵向定位时，节拍回 N2D-P11-T01，站位或表演回 N2D-P11-T02，摄影或机制回 N2D-P11-T03，逐镜或状态回 N2D-P11-T04。调整源镜许可回 N2D-P11-T04，实际改段、模型时间映射或表达留在 `shot-prompt-design`。在原任务保留任务 ID、源路径和版本、生成段、场镜相位、已完成边界、问题、责任源与恢复条件。更新获准修订的源稿及 revision，查影响、复验受影响引用和连续性，再回原文件原段重装继续，不改冻结事实。

## P11正式协调模块与模板资源

按实际任务选读本包方法和模板，已完整读取的同版内容直接复用。

- `director-decision-and-beats.md` 的 N2D-P11-M01、N2D-P11-TPL-BEAT 负责整场取舍与节拍交接。
- `storyboard-and-state-templates.md` 的 N2D-P11-M07 维护逐镜及状态，N2D-P11-TPL-SHOT、N2D-P11-TPL-SPACE、N2D-P11-TPL-STATE 分别用于逐镜、空间、事件。涉及动态状态必读 `world-state-contract.md#N2D-P11-WORLD-STATE-CONTRACT`、主稿与事件模板。画外不等于离场，出口由入口和生效事件推导。
- 整场审查读`storyboard-and-state-templates.md#N2D-P11-M09`。跨专业、授权、影响或恢复读 `professional-review-contract.md#N2D-P11-PROFESSIONAL-REVIEW-CONTRACT`，独立证据按 N2D-P11-PROFESSIONAL-REVIEW-EVIDENCE 登记。
- 已选附件读 `storyboard-and-previs.md` 的 N2D-P11-M08 与适用模板，生产面板用 N2D-P11-TPL-PANEL。
- 独立视觉效果用 `visual-effects-design/SKILL.md#N2D-P11-TPL-VFX`，静态身份回资产源。

## 场分镜交付规范

逐镜交付必读 `storyboard-and-state-templates.md#N2D-P11-TPL-SHOT`，按其中的场头、固定栏序和对白算法填写。场头核对本线剧本版本、成片画幅、表现形式、资产与风格来源，列声线来源，逐句沿用固定音色。VO/OS 区分声源身份与声画关系。必要事实未核实不得交付，保留末次确认事实、未知区间及待查来源。

交付前跨栏核对，发现矛盾回原镜处理。

- 时间预算：对照逐句发声窗与动作相位，确认停顿、反应和后续动作放得下。按同版镜号、相位和镜内区间交接。生成段不足交 `shot-prompt-design`，不删改原词。
- 摄影：景别｜等效焦段｜机位与角度｜运镜及其用途。构图：沿机位路径检查起幅与终幅能否看清叙事目标。光影：核对真实光源、主体受光与场基准。
- 调度：从双地标与通道复核表演动作、接触和持物。剪辑：前镜出口与后镜入口按同一实例和生效顺序衔接，遮挡不能代替离场。
- 每场落实导演叙事的信息焦点、节拍与适用旁白，以及摄影的景别、焦段、机位、构图、光影与投影。按触发补齐视线与微动作、路径遮挡与群像、道具承托、切点与声桥、受力、兵器攻防或超自然作用与反馈。涉及白模时记录入口状态。正文可定位，JSON 记专业来源与正文位置，不能只记已调用。
- 按场次任务的白模判据与调度、摄影方案逐场复查。普通同轴反打不独立触发。命中时按实际入口、相位、出口及道具状态引用 WHITE-EMPTY/WHITE-BLOCK 固定图号。同入口复用，实质变化或缺目标调用 `visual-asset-prompt-design`（`visual-asset-prompt-design/SKILL.md#N2D-P10-T04`）增补并按 `visual-asset-prompt-design/SKILL.md#N2D-P10-T05` 验收。缺导演事实在本场修，复验后回原处。分镜不另写白模出图稿。
- 不设镜数、时长、焦段、运动、反应、反转、动作阶段或格数配额。允许留白、画外音和有依据的越轴重建。时长未经测量只记预算。按确认范围提供附件与可复制提示词。未见媒体不声称已验图，静态预演不能证明运动、口型、接触动力学或视频连续性。

## 正式产物文档头

按制作交付契约中分镜对应行写在可复制块外。权威源只列实际采用的专业任务与 实际方法的注册定位，不用整场协调冒充专业来源。输入列剧本与上游版本。面板列类型、用途、验证点及盲区，审查列被审版本、判据、证据边界与复验去向。
