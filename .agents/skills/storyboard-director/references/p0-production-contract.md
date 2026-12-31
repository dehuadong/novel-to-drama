# P0-B：导演分镜提示词独立初始化契约

本契约属于 `storyboard-director`，适用于 P10—P14 制作工作线。

## 剧本输入契约
剧本是只读制作内容输入。单文件沿用用户指定的可读路径、修订/版本标识和适用范围。项目外文件标记 external_read_only: true。只读输入不得被本技能修改。合集、乱序分集、消息和混合文件按 references/production-cli.md 的多来源命令取出指定正文，保留原位置，不另造合稿。用户提供定稿或独立交付包时只取明确选用的文件、版本及范围，不追查开发记录，不凭导出日期、目录名或较新稿号换版。

### 判断是否可以直接制作

逐集按场次或事件读。能看出谁在何处、面对什么阻力、做了什么、局面怎样改变，即使没有对白或固定格式也可评估。只有情节概述、人物笔记或小说中的几句对白，先说明缺少哪场可演的行动和结果。混合稿逐段标出已成稿、需补和缺失范围，保留可用部分；附录、例文不混入正片。无编号电影按实际场名和起止行定位。异稿先请用户指定，重复内容保留可回查出处，断片、乱码、缺集各自报告，不能借邻集猜出正文。

每项沿用“原文位置与动作或原句 → 演员和观众能确定什么 → 缺口影响 → 建议、权限与取舍”交回，合并相同证据。已有表达足够就说明可沿用的理由，不强求五个栏目。

- 表演看说话目标、对象、视线与可见反应。克制或沉默可用停手、避开视线等变化支撑，不能凭情绪标签加戏。
- 动作核起势、阻力、持续与落点，查人物能否从原位置到达，动作先后及同步是否可演。
- 状态沿上下场核情绪、伤势、进出、站位、持物及知情。物件换手缺事件须退回，不可用镜头遮过去。
- 重音核关键词改变谁的判断，停顿、呼吸和反应峰值有无空间。先核原句与说话人，时长紧只提出取舍。
- 场次因果核触发、行动、后果与下场入口。选动作承接、空镜、声音或硬切要能说明保留的信息。另查人物失真、提前泄底、时空冲突、效果条件和实现成本。

### 用户选择与换版

建议原样沿用、仅补表演调度、润色、改编、退回补稿或暂缓。已有明确选择核同一项目、范围、版本、原话和正文后复用。拒绝、试改、待签仍用有效旧稿；无选定稿则止于诊断。只补时核语气视线与反应、动作始末、场内状态、重音、因果、场间接法六项，逐处可追到获准原句或动作。缺事件、改词或新结局交用户另行委托，制作不代写。交给独立创作方的内容限获准原文、定位、问题、边界与用户决定。

收到改稿，先按用户许可逐处对照，再核具体回签。锁定逐字核标点、顺序与说话人；轻改核句内口语、信息、动机；导演式合拆或动作替述要保留核心事件、伏笔及揭示时点；深改按约定核人物和结局边界；自定义收窄到人、场、句，域外保留原件。逐字、语义和揭示时点保护叠加。自然、定长或区间与改词权分别继承，单集覆盖互不连带。授权修改不能代替回签。局部接受把未变原稿与已签片段按原顺序组成有效范围，复核接缝后再选。签后变文回到原件核对。

## 配置与状态
- 配置：制作根下 production-project.json，符合 production-project.schema.json。
- 状态：制作根下 production-state.json，符合 production-state.schema.json。
- 两个文件只描述本制作项目。
- 制作根由用户明确确认。

按 SKILL.md 的 N2D-P0B-T01—N2D-P0B-T05 执行。先生成 dry-run 内容，展示剧本输入引用、版本、只读属性、制作规格、启用阶段、输出目录和状态初始值；用户确认后才创建。已有文件必须先读取、比较和合并；不得覆盖或伪造 accepted 状态。

## 用户确认与恢复

先展示项目、只读剧本、工作线、阶段和授权。对当前范围已确认的项只回显依据。成片画幅与表现形式分列，可明确一次确认清单，也可逐项答复。

|配置 production_spec|展示及判据|
|---|---|
|aspect_ratio|9:16、16:9 或自定正整数宽高比，半角冒号。等比约分核对，保留原回答。不得拿四格母版版式替代。|
|medium|默认展示真人写实（待用户确认）live_action。另有二维 animation_2d、三维 animation_3d、混合 hybrid。混合时保留用户限定的组合要求。旧 live-action 仅作明确别名。|

只确认画幅时只问表现形式。禁止按题材、风格、历史项目、沉默或“继续”代填。配置值本身不证明已同意。发布平台与成片、分集、镜头、生成段时长均不进入建项决定。用户明确的特殊时长要求原样交 P11。P12 从模型注册表读能力上限。

同项目的 scope 对应剧本范围，authorization 对应授权说明，production_requirements 的 value 只记录用户明确确认的创作字段。分次回答按字段核同域最新决定，撤回用 null，冲突保留待决。核真实来源、时间、版本及适用维度。视频模型引用单独核验。旧整包值只比较有效创作字段，不把旧平台、时长或执行引用当成视觉确认。

新建固定 production_spec.planning_contract 为 director_segments_v1。未标记的既有场稿按登记实物区分：segment_plan 只读原场稿；source_intents 配源格及原 P12 计划只读原执行版。未知标记、混用两种计划、导演段或执行引用缺标记，停止相关交付。旧 production、manual_previs、免板、模型默认值不作新交付依据。

恢复时先核 readiness，按实际工作线和阶段运行 check。缺证据可继续只读核查或获准建档，停止依赖它的正式视觉设计和签收。仅补相应缺项并复查，回原工作线及任务。不得重建覆盖已有项目。

## P0-B 与 P10 风格职责边界

建项不要求风格选型。已有 confirmed 风格只登记来源，否则由 `visual-asset-prompt-design` 先盘点剧本与资产需求（`visual-asset-prompt-design/SKILL.md#N2D-P10-T01`），再分析、检索、适配并推荐（`visual-asset-prompt-design/SKILL.md#N2D-P10-T02`）。推荐后须取得用户明确采纳、另选或授权代选才写 confirmed。只确认画幅、授权全流程或未回复均保留 recommended／待确认，下游不得锁定。

## N2D-VIDEO-MODEL-REFERENCE｜已有视频模型引用

director_segments_v1 在 P0-B 允许未绑定，P11 独立规划。进入 shot-prompt-design/SKILL.md#N2D-P12-T01 时，状态 decisions 沿用 decision_id、key=video_model、外层 source=user、scope、原话 evidence、decided_at 和 revision。明确选择的 value 例如 {"model_key":"seedance25","source":"confirmed","mode":"全能参考"}。项目级 production_spec.video_model 须为该值加 decision_id。局部仅在对应执行记录的 video_model 保存同样引用，未建记录先读决定，不改项目值。

按单元（含工作线）、工作线、项目依次取最具体范围，同范围核最新时间、阶段及适用版本。撤回、同刻冲突、失效或缺证返回 NEEDS_DECISION。配置、默认、继续和沉默均不授权。恢复 P12 用 recover --config FILE --workline WORKLINE --unit UNIT 核原范围和现行版本，换模型须重算执行映射及受影响的接线、板与声音，保留导演段。下列默认路径及双字段值只适用旧契约。

旧契约进入 P12 前核 `production_spec.video_model` 与状态 decisions。已有合法路径直接沿用，建项不问选模，不把默认写成用户原话。

- 已授权的 Seedance 2.5 默认路径登记 `{"model_key":"seedance25","source":"default_execution_path","policy_ref":"seedance25-v1","authorization_id":"D-AUTH"}`。用实际项目授权 ID 替换示例。限定 P12 已启用、授权覆盖本次操作、授权值与 scope.authorization_note 一致。该版本只绑定此模型，不授予账号、费用或变更权限。
- 用户明确选择用 confirmed 和 decision_id。旧 default_execution_path 已有 decision_id 也可沿用。两者均须绑定有效 video_model 用户记录，值精确为 {model_key,source}，不混用规则引用。
- 按项目、工作线、P12 及修订核最新证据。已有适用模型决定、冲突或撤销不得回落默认。缺依据时 NEEDS_DECISION，先查原授权，再向用户核实未决事项。换路、增费或权限变化须另获授权。

任务 model_adapter、片段 model_key 与项目路径冲突即停。能力只查注册表，缺项不得借别路。恢复原工作线与片段复查，禁止回写配置。非视频任务不解析模型。

## 制作状态登记与恢复

- `phases` 记录各启用阶段的生命周期和独立内容审查状态；`current_phase`、`current_task`、`status` 记载当前执行位置，不等同于阶段验收。
- `range` 继承已确认的剧本适用范围；`workline` 仅在已明确工作线时登记，不凭空生成。涉及工作线的查询、恢复或跨线引用必须有明确工作线。
- `artifacts` 是本制作状态内的产物登记，记录真实路径、身份、所属工作线及适用的文件修订、交付版本、阶段和依赖；跨线共享须明确 `shared_with`。文件修订与交付版本不混用。
- `open_questions` 保留未决事项及恢复所需的现有任务记录；不新增公共状态或额外台账。
- 初始化产物为空，当前阶段取启用的最早阶段，状态为 pending，不填 current_task。open_questions 中 P0-B: 前缀只标记缺项。解决后移除对应标记，保留其他任务的未决和恢复记录。以实际决定和当前范围重算，不凭问题列表签收。

## N2D-PRODUCTION-DELIVERY-CONTRACT｜Schema 2 正式文件与记录契约

**从获准原稿核覆盖。** 直接进入阶段或经总控开工、回补、签收时，必读 references/production-cli.md#N2D-TASK-DELIVERY-AUDIT。先查 coverage.source 的工作线、版本、授权范围、场次、逐次发言和未决项，再读对应原文。保留原行号和同行次序。逐段核人物、空间、动作转折和道具状态，写明复用、合并、仅声音或排除理由与实际去向。机械通过不能代替专业核读。

场号唯一可解时沿用原登记。否则对照原稿上下文、空间关系、动作延续及已有登记，核实所属场号与单元。启用资产盘点时，仅在 inventory 的 data.source_spans 登记授权内闭区间，不得覆盖明确编号、重叠或缩小授权范围。同版盘点说明的归入行段和场号须与登记一致。未启用盘点时在场稿或范围审查处定位。

待判发言按原文、称谓、应答关系及同行次序核实身份。仅在授权范围内确认片段不承载剧情或发言时排除，不能因人物未入画排除旁白或画外音。归属、身份或排除依据不明时保留未决，补证后回原任务复验，仅授权或改编边界改变才请用户决定。

每条独占一行，用全角 `｜` 分隔原稿位置、操作、依据和目标，后两项不得留空。以下仅示范格式，行号和同行次序从 1 起，依据与目标须按本次原稿及登记核实，示例值均须替换为实际值：
- 若第 3 至 4 行已核归同一场，`[{"first_line":3,"last_line":4,"scene_id":"SC000001"}]` 对应 `原稿 L3-4｜归入｜动作承接该场上一行且地点未变｜SC000001`。
- 若第 5 行第 2 次发言已核实身份，写 `原稿 L5#2｜发言｜应答称谓与署名一致｜记录员`。
- 若第 1 行仅为版本标记，写 `原稿 L1｜排除｜仅标明修订日期｜版本说明`。

配置必须声明 schema_version=2，output_paths 固定恰为 assets=P10-assets、storyboards=P11-storyboards、video_prompts=P12-video-prompts、audio_prompts=P13-audio-prompts、delivery=P14-delivery；records_root=records。状态 schema_version=2。禁止路径覆盖、旧配置回落和目录扫描。工作线为 [A-Za-z0-9][A-Za-z0-9_-]*，禁止 shared。以下路径均相对制作根，WL 替换为真实工作线：

| 人读目录 | 固定文件 |
|---|---|
| P10-assets/WL | inventory.md、style.md、characters/protagonists.md、characters/recurring-supporting.md、characters/episodic-characters.md、characters/ensembles.md、characters/extras.md、scenes.md、props.md、static-vfx.md、white-blocks.md |
| P11-storyboards/WL | SC000001.md；面板按 selection_kind 分为 panels/<SC>/production.md、panels/<SC>/story_deduction.md、panels/<SC>/manual_previs.md、panels/<SC>/line_art.md、panels/<SC>/action_previs.md（manual_previs 仅查历史）；审查 reviews/SC000001.md |
| P12-video-prompts/WL | UNIT-video.md、UNIT-wiring.md、UNIT-previs.md（终稿后仅应交段，全免在集档列依据） |
| P13-audio-prompts/WL | voice-profiles.md、UNIT-audio.md |
| P14-delivery/WL | delivery.md、review.md |

`storyboard-development` 按 production_spec.planning_contract 分流。director_segments_v1 默认按场交 director_previs，专项依据 storyboard_extras。按下述同根同名路径配对，启用 scene_unit_map 时在两侧 panels 前同加 UNIT。详见 storyboard-development/references/storyboard-and-previs.md#N2D-P11-M08-DIRECTOR。以下五类与两板决定仅适用旧契约。

旧契约面板五类按 `selection_kind` 各成独立 MD/JSON 对：`P11-storyboards/<WL>/panels/<SC>/<selection_kind>.md` 与 `records/<WL>/P11/panels/<SC>/<selection_kind>.json`，`<selection_kind>` 仅取 `production`、`story_deduction`、`manual_previs`、`line_art`、`action_previs`；人工预演附件仅查历史，其他按有效选择和应交范围建立。旧 `panels/<SC>.md` 不再作为正式或兼容输入，不自动迁移；需继续生产时按类型布局重建。每格一条 panel 记录；每文件恰一条 `panel_coverage`（同 artifact 的 JSON records，非新文件），`selection_kind` 与文件一致，`scope_refs` 为已确认必须覆盖的精确目标，同文件 `panel.source_refs` 并集须覆盖全部 `scope_refs`。`scope_refs` 按类型自身单位（镜头、节拍或相位），生产板覆盖本场全部源镜，剧情格逐场核销，专项可按确认范围局部交付。

`panel_coverage.decision_ref` 必须指向当前 P11 的 `storyboard_artifact` 用户决策 `decision_id`；`basis` 必须等于确认记录中的 `user_confirmed` 或 `user_delegated`。线稿和动作专项的 `selection_kind` 与 `scope_refs` 精确对应委托。源格按本场完整镜序，投喂组板按视频实际计划，剧情格按场登记。关闭生产板仍保留同一决定中另行委托的专项及依据。复用同版同范围的 storyboard_artifact 决定，旧 false 只免 P11。两板关闭须明确 storyboard_artifact 与 final_previs 均为 false。缺证或决定冲突须补问，逐段例外在定段后按 `shot-prompt-design/SKILL.md#N2D-P12-T01` 核对，不扩至全线。只写文字时 `value=false` 且不得存在已确认范围之外的面板文件；`true` 却缺已确认范围文件、引用假 decision_id、范围不一致或 revision 已失效均不通过。

SC 为六位稳定正整数，镜为 SC000001-SH0001，段为 SEG000001，UNIT 分集为 EP0001、非分集为 SC000001；新增不重排。每份 MD 对应 records/WL/阶段/同相对文件名.json，不创建第二份机器记录库。只创建实际授权对象。

### 全片立项与逐单元登记

建项时把已有明确授权的集目随原决定一起登记，保留用户证据。用同一 decisions 数组的 delivery_units，适用域恰为 project、workline、revision（剧本修订）。value.scope 与 script_input.scope 一致，units 按获准顺序列稳定 id、原稿 range 和已知 title。非分集用场号。缺集目、适用域冲突或授权不清时回到 N2D-P0B-T02 核缺项，不从已有稿件、最大集号或命令参数推定授权。新建档既不扫描目录也不以资产清单为前提。

制作根下的交付目录用于管理与外发分区。管理文件不配对正式产物记录，不进入投喂稿。

| 相对位置 | 建档后须打开核对的内容 |
| --- | --- |
| 交付/00_立项包.md | 全片一份。锁台账从有效决定读取，核来源、时间、版本及适用域。再核基准表、多段判定与段缝规划、预算报账、交付契约核销表、机检记录、后续阶段门 |
| 交付/总索引.md | 按工作线与授权顺序逐项核集名、范围、前后集、未制作状态、跨集引用、未核项和交付去向。缺文件重新预览重建 |
| 交付/WL/分集登记/UNIT.md | 首次实际核销或明确计划时保存摘要。全片要求按作用域继承，只记本集特有事实和例外。核本集首尾和段缝，不复制全片锁。人工依据、回补和回执只追加到受控区之后 |
| 交付/WL/跨集共用/资产与承接.md | 从原资产取身份、图号和来源定位。按表头每个生效单元单列唯一行号、变体或持物状态、段镜和出处。新补行重跑建档刷新索引，按标记回原集复核，不覆盖旧结论 |
| 交付/WL/对外交付/UNIT/ | 预留路径。建档不导出成品，内部管理资料不可外发 |

仅在原授权已有时长时以 duration_ms 记录毫秒依据，seam 记录已知承接要求。以现有执行路径的单段能力作除数向上取整，段数为下界。逐集核出口、入口的姿态、位置、持物与声画关系，未知明确待核，分镜核时窗，视频提示词核段界。不得新增时长或选模必答项。

按 references/production-cli.md#N2D-TASK-DELIVERY-AUDIT 估算前，在 delivery_units 的单元条目内用 lines 记录已授权剧本的闭区间行号，从 1 起。多单元或局部输入必须定位；单单元覆盖完整输入时可直接使用全文。需要细分时用 parts 按顺序列每场或每段的 id、kind 和终止行 end，例如 `"lines":[2,9],"parts":[{"id":"SC000001","kind":"scene","end":5},{"id":"SC000002","kind":"scene","end":9}]`。核实边界与原稿一致，最后一项必须覆盖至末行。缺少位置时回原授权依据查明，不能擅补范围。

旧七节登记核原基准，未开工空页与无页同等处理。不得从目录、旧索引或查阅件推定授权与完成。预算和检查明细见当次返回。开工用本次总额减去保留量与预计输出，只按合法场段分批。每批都要容纳完整共享材料，放不下时先核任务范围与真实额度。复算输入沿用原条件、引用和对象，旧额度只作历史记录。“任务契约与核销历史”仅在事实变化时追加回执，未切换的单元保留复算输入、条件、未交义务、专业依据、定位及复核凭证。已切换的单元按可选 task_basis 读取条件、独立计划和同版证据引用。共用事实只存一份，按工作线和单元引用。原登记留作溯源，专业复核原文仍归原档。无字段按旧规则读，禁止自动升级或回删历史。按最新回执复验，未展开、未执行、仅局部检查或缺专业判断均不得宣布整集完成。

跨集总审必须先读 `ai-production-prompt-development/references/prompt-assembly-and-review.md#N2D-P14-M05`。用获准顺序取前集最后一段和后集第一段，从各自的实稿核姿态、持物、位置和声音。后集集档受控区外单独一行写 `跨集复核 · ` 后接一个单行 JSON 对象，沿用 continuity_review.pairs 的单对结构。from_ref、to_ref 指两段同版登记。exit、entry 分别摘录两段实际出口、入口原文，text_evidence 解释承接，wiring_evidence 指明两端接线，allowed_changes 列获准差异。按实际切法、声桥和专业判断填写 kinds、sound_bridge、judgment。仅单集授权时标记边界未核，不开邻集。专业人员复核差异有无依据，逐字命中不能代替连续性判断。

补登资产与承接表时，原资产和来源定位均写可回查图号，段镜填实际生成段 ID 或镜号。核原身份和受影响段的接线，仅把确有依据的状态变化带到生效单元。按 references/production-cli.md#N2D-TASK-DELIVERY-AUDIT 重算，保留原失败和修复依据。

### 多集布局（`scene_unit_map`）

`inventory.unit_ids` 承载工作线内的 UNIT（如 EP0001）。存在多个 UNIT，或已提供 `scene_unit_map` 时，必须提供显式映射：对象键恰为 `inventory.scene_ids`，值为对应 `unit_ids` 之一，且全部 `unit_ids` 均被使用。不得从文件名反推集属，也不得把 workline 当集号或每集另建工作线。

多集布局的 P11 每场按所属 UNIT 位于 `P11-storyboards/<WL>/<UNIT>/<SC>.md`，面板在 `<UNIT>/panels/<SC>/<selection_kind>.md`，审查在 `<UNIT>/reviews/<SC>.md`，机器记录在 `records/<WL>/P11/<UNIT>/...`；P11 路径必须与 `scene_unit_map` 一致。P14 按 UNIT 出交付视图：`P14-delivery/<WL>/<UNIT>/delivery.md`、`review.md`，机器记录在 `records/<WL>/P14/<UNIT>/...`；该 manifest 的 `unit_ids` 必须恰为对应的 `[UNIT]`。P12/P13 保留 `<UNIT>-...` 文件命名。未启用 `scene_unit_map` 的既有单 UNIT 布局（含只有一个 `EP` 集的旧项目）保留现行工作线平铺路径；同一工作线不混用两套路径。

P10 仍以 `P10-assets/<WL>/...` 为工作线共享层，不按集复制身份母版或风格。`asset`、`variant`、`image_target` 可选 `unit_ids`（非空、唯一，且必须属于 `inventory.unit_ids`）标注集内归属或本集新增；省略表示工作线共享。后续集复用同一资产或变体时必须引用原稳定 asset_id、图号及版本，不新建同形目标或重排图号。首次出场或入口事实沿用既有 `source_refs`、场镜及 state／white_block 入口状态引用记录，不新增平行台账。

每个 artifact 登记 phase_anchor、kind、workline、artifact_id、revision、path、record_path、sha256、record_sha256，原 shared_with、depends_on、交付状态继续保持。JSON 顶层恰为 schema_version、artifact_id、workline、phase、kind、revision、document（path、sha256）、records。每记录恰为 id、kind、locator（heading、block）、uses、data；heading 是唯一真实标题文字，block=0 为章节，正整数为该节纯文本代码块序号。data 保存专业结构化事实，禁止复制完整长提示词或机器记录到 Markdown。稳定图号从 inventory.image_figures 查询对应 image_target_ref；不得更改旧号或停用后复用。场景方案按 N2D-P0B-T02 复核。库存按场关联决定与有效图号。融合目标归 scenes.md，按 visual-asset-prompt-design/references/image-prompt-delivery.md#N2D-P10-M07 核 scene_layout 及母版来源。白模目标使用明确的 white_block 结构及入口状态引用；专业触发与正文由对应阶段执行。

发布前在项目根之外的临时目录按正式相对路径准备候选 MD/JSON 及新状态（两份文件摘要和 revision 一致）。使用现有 update-state --config FILE --input STATE --staging-dir STAGE 默认预检；用户授权写入后加 --apply。失败不替换现有正式对和状态。正常查询读取唯一已登记 record_path，检查摘要、locator 和引用。

旧 schema 1 仅能通过 project migrate-layout --config FILE 迁移预检，明确授权后 --apply；冲突、缺少确定目录映射、专业字段或 locator 时报告阻塞，不能凭空补写。成功后原件保留为迁移备份，不作为正常读取路径。


`storyboard-development` 空间白模匹配使用场分镜中的 entry_state（scene_ref、geometry_anchors、occupants、prop_positions）；角色 identity_ref、道具 prop_ref 的稳定 record_id 对应原 state_events.instance_ref，沿用 changes.from/to、story_order 和 shot_or_phase_ref。事件在完整镜/相位结束后进入下一入口状态；镜内切分必须有相位或明确 at_ms（镜内毫秒）作为证据，不能假定中途已完成事件。`shot-prompt-design` 按实际进入场的 span_id 检查触发覆盖，并与已登记白模几何、人和道具位置比较；缺失或不匹配拒绝使用旧站位图。文字和图片内容的语义一致性仍需专业验收。

`ai-production-prompt-development` coverage 使用 expected_target_ids 与 target_map（目标ID→完整 canonical Ref 数组），不复制提示词；artifact_refs 保存完整 canonical Ref，按实际引用登记及摘要核验。target_map 必须覆盖预期目标且不引用清单外记录或版本，并按项目/工作线/产物/记录完整身份比对，不能按同名记录匹配；unverified_items 非空时输出部分验证，不能表示用户已验收。

`storyboard-development` professional_review 数据的 target_locator 表示被审查的原任务定位，与外层 locator（本审查章节位置）分离。同场依次追加独立审查记录，发布前核对已有记录及原文前缀，不覆盖既有审查结果；专业审查查询与普通制作上下文分离。

### 制作产物文档头（人读）

正式交付的 Markdown 产物的标题下、可复制纯文本提示词块外，须按本类产物写溯源文档头。统一字段为 `权威源`、`输入来源`，以及仅在实际存在引用时写的 `资产引用`；各类按下表补充专属信息。无适用内容时不写空栏，不把模板当 schema，不新增 JSON 字段。溯源头不得写进任何模型提示词代码块，不替代专业审查，不把计划写成已生成/已挂载/已试听。

`权威源` 写实际采用的规范技能 ID、完整任务 ID、资源相对路径与 Markdown 标题中的稳定章节标识（如 `audio-editing-design/references/voice-sound-music-editing.md#N2D-P13-M01`，标题为角色声音基准）。全篇共用的方法写文件头，某一节/对象单独用了其他方法就在该节旁写；不登记未用过的专业或整场协调，不用裸编号或当前工作目录的物理路径。`输入来源` 写实际读到的剧本/上游对象与 revision、范围（不重抄机器 uses）。`资产引用` 只写确实使用/计划的稳定图号、名称、职责及状态。



每条按「责任技能 / 完整任务 ID → 资源所属技能/references/文件.md#完整锚点（单文件特效方法用 visual-effects-design/SKILL.md#N2D-P11-TPL-VFX）（单文件特效方法用 visual-effects-design/SKILL.md#N2D-P11-TPL-VFX）」写全，多条用中文分号分隔。兼容路径后接「§锚点」或「的 锚点」。例如以下场稿在确认复杂空间后采用跨包站位方法。

> 权威源：storyboard-development / N2D-P11-T01 → storyboard-development/references/director-decision-and-beats.md#N2D-P11-M01；storyboard-development / N2D-P11-T02 → visual-asset-prompt-design/references/asset-sheets-and-isometric-blocking.md#N2D-P10-M08

文件头至少有一条负责此产物的主任务。只用于局部的方法在对应标题下写「本节权威源」或「本对象权威源」，同样写全每条关系。物件、镜或声音具体怎样运用该方法，写在对应正文或复核说明。依赖方法用实际所属包定位，不必抄列整棵依赖树。引用横向专业时须可回到本工作线、单元和对象的实际调用或同版审查依据。仅登记了可调用的专业不算已采用。

用当前安装位置重读每一条所指章节。条件方法回同一任务核实触发输入，缺证时保留未核。按路径、条目序号、行号回查原稿，区分职责选错、条件未命中、方法装配缺失与章节损坏。先修责任源，再读方法、复核成果使用处并重跑原任务和阶段检查。机械定位不能证明专业运用恰当。

**类型信息。** 在首个代码块前用 `类型信息：` 写明下表对应的专属信息。可直接写附件名称，用自然语言说明用途、验证点和局限。剧本与上游版本等事实在相应字段交代一次即可。

文档头检查核对必填字段、重复、空值、占位和方法定位。类别、覆盖范围、作用域与版本沿用已有登记和依赖检查。专业审查结合原稿和实际依据判断方法运用、事实与设计的区分、验证范围和盲区。关键词或简称不能证明专业采用，机械通过不代表专业验收。缺证时标明未核实项，回到责任源补核并复验。

| 产物 | 本类须补充的文档头信息 |
|---|---|
| `visual-asset-prompt-design` inventory | 批次/场次范围、剧本版本与取用规则、已有资产复用边界。 |
| `visual-asset-prompt-design` style.md | N2D-P10-T02 选型/转译方法、已选卡与版本、适用媒介、确认来源、已批准例外。 |
| `visual-asset-prompt-design` 人物/场景/道具/静态特效出图稿 | 对应生成/设计方法与模板；剧本事实与专业设计补充分开；母版/变体继承关系；本目标的计划参考与绑定状态。 |
| `visual-asset-prompt-design` 白模目标 | WB 触发依据、来源场/镜与入口状态、继承与明确不继承的内容。 |
| `storyboard-development` 场分镜 | 实际采用的导演叙事、摄影、调度、表演、剪辑、动作及视觉特效等任务与方法、剧本及上游版本；不同专业责任落在对应小节。 |
| `storyboard-development` 面板与预演附件 | 附件类型、用途、来源场/镜/相位与版本；要验证什么、不能验证什么；是否进入投喂。按五类文件分别写本类的覆盖声明与 panel_coverage。 |
| 专业审查 | 被审对象与当前版本、审查方法与判据、证据范围、结论、责任方与复验去向。 |
| `shot-prompt-design` UNIT-video.md | 对应生成段、`storyboard-development` 场/镜/相位版本与跨度、基础方法、已确认模型/画幅/模式约束；接线职责另见 wiring。 |
| `shot-prompt-design` UNIT-wiring.md | 所属 UNIT、上游 inventory/片段及版本、适用范围；逐素材职责、状态、实际绑定仍按现有接线表。 |
| `shot-prompt-design` UNIT-previs.md | 对应生成段/镜版本、人工预演用途、验证点与静态盲区、不进入视频参考输入。 |
| `audio-editing-design` voice-profiles.md | N2D-P13-T01／N2D-P13-M01、说话身份覆盖范围、剧本与风格继承、纯文本/参考音频状态。 |
| `audio-editing-design` UNIT-audio.md | 对应 UNIT/生成段版本、生成声与后期声归属、画面切点依据；不改 `editing-and-transition-design`；音乐/听审状态。 |
| `ai-production-prompt-development` delivery.md／review.md | 覆盖范围与冻结版本、被审对象、机械/专业语义/真实媒体三类证据边界、未决事项。 |

其他剧本开发域的产物不属于本契约的登记或资源范围；不得借用本目录契约。

## N2D-BOARD-LAYOUT｜故事板分页与画布

按场级附件或单次执行区间单独排版。人工预演、剧情推演格、线稿分镜、动作预演、生产板、终稿预演共用下表。先按专业依据选取瞬间、合格或拆格，再按实际格数从左到右、从上到下排。每 12 格满一页，余数按表排，整除不补页。短行居中，不画空位。分页不得删镜、改时码、重置动作或产生剪辑点。

|本页格数|1|2|3|4|5|6|7|8|9|10|11|12|
|---|---|---|---|---|---|---|---|---|---|---|---|---|
|逐行格数|1|2|3|2/2|3/2|3/3|4/3|4/4|3/3/3|4/4/2|4/4/3|4/4/4|

画布按指定页、指定板、工作线、默认 16:9 的顺序取首个适用值。用正整数宽高比，约成最简比，支持 9:16、4:3、3:4、21:9 等。画布不改变成片画幅。竖画布仍照表排，调整留白，保留每格成片安全区和关键动作。跨页复核视线、手物关系和运动进度。

分页稿逐页用唯一三级标题“对象｜第01页”（对象为本场附件标识或执行记录标识），标题下恰一个 text 块。首行依次声明实际格数、逐行格数、画布和成片。例：22 格的第二页写“恰好10格，逐行4/4/2，画布16:9，成片9:16”，随后写制图要求，再逐行写“第13格：画面”至“第22格：画面”。格号仅供编排，纯图不绘制编号或文字。同一导演段的下个执行区间另起页，格号接续。

配对记录 pages 逐页写 page（从 1 起）、canvas_ratio、frame_ratio、row_counts（逐行整数数组）、first_cell、last_cell、panels（本页按序唯一格 ID）、locator（heading 为完整页标题，block 为 1）、revision。逐页对照同版有序格记录，合并来源不重复计格。历史单块及未登记 pages 的旧版预演沿原版式查阅，不以旧矩形或旧页替代分页稿。

## 分批决定与签收

先按只读集场投影向用户展示工作线、剧本修订、任务、集序、原场及行号，说明是制作、复核还是分批签收。只按用户明确授权的用途登记。旧决定保留原义，不从历史制作记录补认签收。

```bash
python "<SKILLS_DIR>/storyboard-director/scripts/production.py" project batch --config FILE --workline WL --input REQUEST
```

先预览。把返回的 result.decision 原样放入同一请求的 decision，补齐用户决定的 decision_id、source=user、evidence、带时区的 decided_at 和 revision，再以同一命令加 `--apply` 追加到原状态 decisions。用户证据必须能定位原话，禁止代填。输入或依赖有变时重新预览，用户未批准变更则保持原状。

|请求 key|请求的其余字段|使用边界|
|---|---|---|
|batch_scope|phase、task、按目录排序的 unit_ids 数组、purpose（produce 制作、review 复核、accept 分批签收），单集可给 scene|源行、修订和目录决定从授权原件取得。单场不能申请整集签收。|
|batch_accept|scope_id 指向 accept 用途的决定、review 写明专业结论与采用位置、edges 按集序逐项给出 left、right 和 evidence|仅签指定阶段与整集。逐边核对前集出口和后集入口、人物持物、声音与版本。无批内相邻边时用空数组。|
|batch_reopen|receipt_id 指向待重开的签收决定|修改前由用户确认旧值，重开保留历史，原签收授权不可再次使用。涉及多份冻结依据时逐份核对。|

已启动批次的项目正式编译使用登记实物并传 `--batch-id` 指向 produce 决定。只读复核继续用 `--units`。全剧接受仍走原完整核验，局部签收不改阶段状态。恢复与返修见阶段验收说明。
