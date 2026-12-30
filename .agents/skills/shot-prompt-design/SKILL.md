---
name: shot-prompt-design
description: 将已验收的P11导演设计与分镜编译为视频生成提示词（P12），负责模型适配、生成段规划与复核、时间轴、参考素材接线、段间连续性及声画同步。适用于视频提示词新建、生成段/时间轴调整、素材映射修订、模型适配、九标题视频正文、段内声画及段间状态诊改；若改变导演设计先定位P11专业任务，不代替P10资产设计或P11导演/分镜决策。
---

# N2D-ENTRY-P12｜镜头生成提示词设计

已建档的制作任务开工及交接前必读 `storyboard-director/references/production-cli.md#N2D-TASK-DELIVERY-AUDIT`。先按实际条件估算与列应交对象，登记后逐项核实；缺项回补后回原任务复验。

直接消费剧本正文的本阶段产物，必须在读取正文时通过 `project context --config FILE --workline WORKLINE` 取得实际剧本 revision 和 SHA-256，并在对应独立 records JSON 记录的 `uses` 中登记 Ref：scope 为 {project: 实际项目ID}，artifact_id 为 script-input，record_id 为 SCRIPT，revision 和 sha256 为本产物实际消费值。仅间接消费剧本的产物沿既有 build_dependency 追踪。不得因查询或其他批次更新而刷新旧消费基线；只有实际复核或修订该产物后才更新其消费引用。剧本变更时以 script-input、当前 revision 和 sha256 构造 CHANGE.json，调用 project affected 核对受影响范围；来源或依赖未验证时不得宣称无影响。

## 阶段职责与边界

`shot-prompt-design`消费`visual-asset-prompt-design`已验收的视觉资产/风格及`storyboard-development`已验收的文字分镜、状态事件和面板设计，形成按生成段组织的视频提示词、参考素材计划及人工预演故事板提示词。默认每 UNIT 完整交付三对独立文件：`<UNIT>-video.md`/`records/WL/P12/<UNIT>-video.json`、`<UNIT>-wiring.md`/对应 JSON、`<UNIT>-previs.md`/对应 JSON；视频正文、素材接线和人工预演不得合并或互相替代。director_segments_v1 每次执行必交生产板和终稿人工预演提示词。仅旧契约按生效决定核对，合法免板不免终稿预演。`storyboard-development`负责镜头和面板设计，`shot-prompt-design`负责生成段编译；`visual-asset-prompt-design`是静态资产与风格事实源。`shot-prompt-design`不得重做导演决策、分镜或资产库，不修改正式剧本。

采用全能素材参考方法，依据生成段的叙事、表演、动作、摄影及声音需求组织文字、图片、视频和音频参考及其职责，按照唯一九标题正文编写视频生成提示词。交付文字提示词及计划引用，不要求实际生成图像、视频或音频，不虚构素材挂载状态。

**自然语言修改入口。** 用户说“这段视频提示词改一下”“预演第二格漏了左侧光”“换成另一模型的写法”时，先从当前状态和已登记的 video、wiring、previs 和记录定位对象、段、页或镜及版本，并核对实际上游事实。原分镜检查/调度/表演/摄影事实错回 `storyboard-development` 或对应横向专业；资产事实回 `visual-asset-prompt-design`；独立配音、音效或音乐回 `audio-editing-design`；仅当前提示词表达、接线、模型适配或人工预演漏写在 `shot-prompt-design` 对应任务内处理（局部诊改 N2D-P12-T04）。不能凭“镜头、情绪、光影”等词重写批准设计。只诊断不写回，改写限于授权范围并只复核受影响段；歧义会改变对象或授权时只问可识别的对象、版本或保留项。

## 双格式读取契约

`shot-prompt-design` 是 Agent 专业任务，不是 JSON 字段拼模板。先经 production-state 登记取得有效版本、`record_path`、`document.path`、`locator` 及 canonical `uses`，再同时读取本次任务依赖的结构化事实与完整专业内容；`human-read` 不表示 Agent 只能读 JSON，也不表示 MD 仅供人工使用。

| 任务 | 必读结构化事实 | 必读专业内容（不得以 ID、摘要或字段存在代替） |
|---|---|---|
| `shot-prompt-design` 视频、接线、预演 | `visual-asset-prompt-design` 固定图号及引用、`storyboard-development` 镜序/时域/状态/事件、声线版本 | `visual-asset-prompt-design` 实际风格及相关资产、白模与参考职责；`storyboard-development` 场头与相关逐镜完整导演决定（叙事任务、摄影、构图、调度、表演、光影、声音、台词、剪辑）；`audio-editing-design` 前置声线完整描述与固定声线锁 |
| `shot-prompt-design` 审查/交付 | 版本、引用、定位、登记与结构校验事实 | 对应范围的完整 video/wiring/previs 正文与上游专业章节 |

结构化事实以 JSON 为准，专业文本以 MD 为准。二者不一致、缺失、定位无效或版本失配时，报告具体对象并回责任源修正、复验后恢复原任务，不猜测、不静默覆盖、不扫描目录替代登记。机械运行时只做确定性定位、提取、装配、格式/时序/引用校验及登记，不承担导演决策、专业语义推断或创作；不得用 JSON 字段拼接、通用模板填槽代替 Agent 专业生成，也不得把完整专业文本复制进 JSON。关键导演决定与完整声线锁只在 MD 中，JSON 保存结构化事实和 locator。

## 任务入口

各任务（含局部诊改）均按 `references/model-adapters.md#N2D-P12-M01` 核模型。旧契约项目用 task --config 继承已登记选择或获授权的 default_execution_path，独立任务可传 context.model_adapter。无有效引用时按 NEEDS_DECISION 回查 production_spec.video_model 来源和授权，不要求重选，不先规划。显式 segment.model_key 冲突报 VIDEO_MODEL_CONFLICT，未指定则继承。规划、编译和审查沿用同一有效引用。

### N2D-P12-T01｜输入与模型契约、生成段规划
director_segments_v1 先定位工作线、单元和决定。已有本范围有效的明确指定，引用原话。否则问“本次采用 Seedance 2.5 全能参考，还是其他模型及模式？适用范围为当前工作线的指定单元。”列出返回的登记备选及其未核项，允许自选。只缺模式就只问模式。未确认仅查指引与能力，不能规划、接线、编译或交付。核准与恢复按 storyboard-director/references/p0-production-contract.md#N2D-VIDEO-MODEL-REFERENCE。

确认后核 storyboard-development/SKILL.md#N2D-P11-T06 同版冻结段及 audio-editing-design/SKILL.md#N2D-P13-T01 前置声线。读 references/model-adapters.md#N2D-P12-M01、references/generation-segment-planning.md#N2D-P12-M02 和 storyboard-development/references/storyboard-and-state-templates.md#N2D-P11-M07。细分、跨段继承或入口变化须在定区间前补读 references/segment-continuity-and-editing.md#N2D-P12-M06。只在父段内投影，复核草稿后交 N2D-P12-T02。下述自主选界及重排仅限旧契约。

开工和签收前必读 storyboard-director/references/p0-production-contract.md#N2D-PRODUCTION-DELIVERY-CONTRACT。用 project context 列原稿义务，漏项回补后重跑本阶段 check 及受影响下游。

按双格式读取契约核对同工作线、单元及修订的已验收输入：`visual-asset-prompt-design` 风格、`storyboard-development` 场头与源镜、`audio-editing-design` 前置声线版本和固定锁。对照 production-project.json 与 production-state.json 核 production_requirements 和 production_spec 的 aspect_ratio、medium。默认真人写实也须用户确认，缺失或冲突只回查对应项。

将已知需求传入 context.video_requirements，必读 `references/model-adapters.md#N2D-P12-M01`，核 capacity_match 及补装配的责任方法。按 `references/generation-segment-planning.md#N2D-P12-M02` 从同版源镜、相位、续接许可和实际发声窗核算并行预算。旧契约可重排分组或许可区间。新版超限先核段内许可位置，不能改变导演段或截断发声。

核实候选覆盖、段缝和已知容量后，将生成段计划交 N2D-P12-T02 接线、N2D-P12-T03 编译，正式映射随 UNIT-video.md 及配对 JSON 登记。未评估或仅部分满足时不得放行投喂正文。

### N2D-P12-T02｜参考素材接线与预演风险预判

必读 `visual-asset-prompt-design/references/style-library-translation.md#N2D-STYLE-TRANSLATE` 和 `references/reference-asset-mapping.md#N2D-P12-M03`。按同版段计划继承已确认风格、资产版本和 inventory 固定图号，不重编号。正文别名按 reference_bindings 与图号核对，计划引用不证明实际挂载。

按 N2D-P12-M03 从本镜缺失的证据选择素材，先看现有视角与动作窗，再定并用范围。把选定的画面和获准声音写到对应镜行。

按 N2D-P12-M03 的源格接口读取同版场稿与导演沟通板，只取实际执行窗内的瞬间。新版按 storyboard-director/references/p0-production-contract.md#N2D-BOARD-LAYOUT 逐执行段分页。无图仍逐格转写。接线时只用 references/storyboard-previsualization.md#N2D-P12-M04 预判风险，不提前制作终稿预演。仅旧契约有效免板段补读 references/generation-segment-planning.md#N2D-P12-M02 直接接镜。

必读 `references/segment-continuity-and-editing.md#N2D-P12-M06` 的入口核对。按 N2D-P12-M03 的三种场景接线逐入口复核获准方案、初始站位、图号、实际槽及回执。按该模块表头逐段生成 UNIT-wiring.md，与正文双向核对，未挂载写“未挂载”。

固定必读 `references/storyboard-previsualization.md#N2D-P12-M04`，此时只预判风险，登记 reference_plan，交接镜号及易错关系，不写终稿附件。

### N2D-P12-T03｜视频提示词、连续性与声画同步

读取接线和原段映射，写入 generation_segment 对应投喂块和 sound_event。写稿校验完成后冻结段版本交预演，禁止在写稿时声明完整交付通过。

按 `visual-asset-prompt-design/references/style-library-translation.md#N2D-STYLE-TRANSLATE` 转译实际采用的风格技法，保留图外继承证据。必读 `references/video-prompt-template.md#N2D-P12-M05` 的九标题正文、`references/segment-continuity-and-editing.md#N2D-P12-M06` 的入口与段缝及 `references/audio-and-dialogue-sync.md#N2D-P12-M07` 的声音归属与同步方法。

逐镜承接摄影与表演事实，镜内相位不另编镜号。按已确认声线锁和获准原文写发声拍，逐句核声源、对象、演法及听者反应。画外 VO/OS 默认后期，原文交 `audio-editing-design`，仅获准在段内生成时写入画面主体。声音栏不复述对白。

同镜多源时先依 N2D-P12-M03 合看首态、接触和收势，按用户选定的切点、取声范围写入本镜。
必读 `references/reference-asset-mapping.md#N2D-P12-M03` 的逐格接线，按 N2D-P12-M05 将导演意图转成可拍的动作与镜行，按 N2D-P12-M07 落发声窗及听者反应。

按 N2D-P12-M05「从已确认事实转译正文」写明成片画幅、表现形式与逐镜视听事实，展开 STYLE 八项和 PERFORMANCE 四项。遮住源稿独立复读，再逐镜双向对照。遗漏或无依据新增回源核实后重写，不靠增删无关字词通过机械检查。

按 N2D-P12-M05 区分融合图原位替换与独立白模，按 N2D-P12-M06 复核入口状态、颜色身份和实际引用。缺导演事实回 `storyboard-development`、缺目标回 `visual-asset-prompt-design`，复验后返回原任务。

按 N2D-P12-M01 用完整正文核 max_text_characters，逐项 satisfied 才放行。去重后仍超限且可分段时，补读 N2D-P12-M02，返回 N2D-P12-T01 重排并重核接线，不截断原文。

### N2D-P12-T04｜终稿预演、专业审查与局部诊改

先必读 references/storyboard-previsualization.md#N2D-P12-M04，从冻结终稿还原应交段，逐段写四项、逐格答六问，登记摘要并核对原镜。再执行下列跨稿检查。

视角缺失、动静冲突或取用范围有误时启用 reference_mapping。涉及取声同步同时启用 audio_dialogue_sync，按 N2D-P12-M08 回查原镜。
读取 N2D-STYLE-TRANSLATE（`visual-asset-prompt-design/references/style-library-translation.md#N2D-STYLE-TRANSLATE`）核对实际继承及局部变化。调用 `references/prompt-quality-review.md#N2D-P12-M08`，执行六步检查、Q0/Q1/Q2分级、十二类反馈诊改及三步复验。开始诊改前，必须逐项明确填写 model_capacity、segment_boundaries、reference_mapping、seven_section_body、cross_segment_continuity、audio_dialogue_sync 六项专业对象判断；storyboard_previsualization 不再作为可跳过开关，`references/storyboard-previsualization.md#N2D-P12-M04` 固定必读并视为本次人工预演诊断对象。对应诊断对象/工作存在时填写 true 并必须完整读取对应模块：模型能力/容量→`references/model-adapters.md#N2D-P12-M01`；生成段边界/时间域→`references/generation-segment-planning.md#N2D-P12-M02`；素材职责/引用接线→`references/reference-asset-mapping.md#N2D-P12-M03`；九标题正文结构→`references/video-prompt-template.md#N2D-P12-M05`；跨段状态/剪辑→`references/segment-continuity-and-editing.md#N2D-P12-M06`；对白/声音同步→`references/audio-and-dialogue-sync.md#N2D-P12-M07`。该类问题不存在时填写 false，不装配对应模块；若本次 capacity_match 新发现已知不足，必须补读 `references/model-adapters.md#N2D-P12-M01` 指向的对应方法及质量审查资源，即使先前判断未识别该问题；unknown 必须补读能力证据契约。资源装配不等于自动执行修订。区分结构检查、专业审查、用户验收和真实媒体效果；计划素材未生成不构成文本交付缺陷。问题回到对应责任源：`visual-asset-prompt-design`静态资产、`storyboard-development`动态设计、`shot-prompt-design`转译/接线或剧本事实。未经授权不修改上游。

涉及融合图、入口变化或上一段截图，必须同时启用 cross_segment_continuity。复核实际段时必须启用 reference_mapping、segment_boundaries、seven_section_body 和 audio_dialogue_sync，先反查源板与镜行，再做专业对读。

实际段复核同时读取同版 MD 与 JSON，按 N2D-P12-M08 从正文逐镜反查源稿、声音事件、接线与预演。疑点未解决不得放行。仅获准修订时写回；只改 MD 专业文本也须同步 document.sha256、revision 与登记摘要，重新执行专业生成并复验正文，不得只改 JSON 或无证据重写。

### N2D-P12-T05｜只读独审与P13/P14交接

独立读取同版终稿、接线、应交预演及豁免依据，逐段从末段倒查。保留 PREVIS-FEED 的定位、版本、摘要、格页数和决定供后续复查。失败退责任任务，复验前不签收，独审不写稿。

按 `visual-asset-prompt-design/references/style-library-translation.md#N2D-STYLE-TRANSLATE` 交接正文外的风格基准及证据。必读 `references/prompt-quality-review.md#N2D-P12-M08`、`references/video-prompt-template.md#N2D-P12-M05` 和 `references/storyboard-previsualization.md#N2D-P12-M04`，独立核九标题完整展开与人工预演交付。不能以源稿已通过、字段齐全或脚本 PASS 代替最终正文验收。

按 N2D-P12-M08 从成稿反查素材分工、剪辑和取声授权。
独立交付前必读 `references/reference-asset-mapping.md#N2D-P12-M03`。逐段只给复核者可复制正文和已授权的可用素材，复述首态、谁对谁做什么、动作结果、声源与出口，再对照板格及场稿。靠猜、靠计划图或靠解释才成立的镜行退回重写，复验原段和相邻接缝。不得留给终审补写。

默认每 UNIT 同时交付并登记 video、wiring、previs 三对独立 MD/JSON：视频逐段独立可复制正文（旧契约题名 `SEG000001｜剧情名称｜目标时长`，新版沿用 N2D-P12-T01 的执行标题，其下恰一个纯文本代码块）；接线表逐段列实际使用素材及职责/排除职责/状态/实际绑定；每段人工预演按页子标题 `SEG000001｜第01页` 给出逐镜格。生成段与 `storyboard-development` 镜/相位映射、素材计划、跨段边界/剪辑意图及待确认项随对应 JSON 登记；管理说明和台账不混入模型正文。计划素材引用合法，不要求真实媒体。`audio-editing-design`只接收声线基准、段内声音事件与归属及必要后期接口，不重复维护原对白；`storyboard-director`复用`shot-prompt-design`唯一质量审查规则。

## 阶段产物归档、查找与专业回退

### 固定归档位置
执行本阶段产物登记、查询、编译或修订时，必须读取 storyboard-director/references/p0-production-contract.md#N2D-PRODUCTION-DELIVERY-CONTRACT。
output_paths.video_prompts 固定为 P12-video-prompts；`shot-prompt-design` 固定目录 P12-video-prompts/<WL>/，每 UNIT 对应 <UNIT>-video.md、<UNIT>-wiring.md、<UNIT>-previs.md 及 records/<WL>/P12/ 同名 JSON；分集 UNIT 为 EP 四位编号，非分集为 SC 六位编号。禁止临时目录命名及旧路径回落。

既有产物先从 production 状态文件 `artifacts` 登记读取真实路径，再通过现有 `project query` 查询稳定ID和版本；不得扫描无关目录、按文件名猜路径或把查询失败直接解释为素材不存在。出现未登记、无匹配或路径诊断时，先核对状态文件、真实文件路径、独立 record_path、摘要与 locator，再判断是否需要补充。更新时只改动`shot-prompt-design`所属文件及必要的既有产物登记。

用户可复制的九标题提示词正文必须与管理头、接线计划、预演页、状态记录和内部机器记录分区。内部JSON、N2D-RECORD及查询字段不得混入模型投喂正文，也不得把后台JSON作为用户交付物。不得另建平行索引或复制完整提示词作为机器台账。

### 上游专业回退与原任务恢复
- 生成段重组、时间分配、模型提示词表达及`shot-prompt-design`自身接线错误留在`shot-prompt-design`；生成段重组不自动修改`storyboard-development`。
- 人物造型、场景、道具及静态特效事实问题回`visual-asset-prompt-design`对应完整任务与专业模块。
- 仅当缺失或确需修订导演事实时定位责任任务：导演意图与节拍回 `storyboard-development/SKILL.md#N2D-P11-T01`，空间、站位与表演回 `storyboard-development/SKILL.md#N2D-P11-T02`，摄影、动作与术法镜头回 `storyboard-development/SKILL.md#N2D-P11-T03`，源镜、相位、状态事件与续接许可回 `storyboard-development/SKILL.md#N2D-P11-T04`。补读方法不授权执行或改源。
- 发现问题时先暂停当前`shot-prompt-design`任务，在现有任务交接/当前工作记录中保留原任务ID、工作线/集号/范围、`shot-prompt-design`文件路径与标题/生成段ID、已完成边界、待解决问题及责任事实源、回归继续条件；不创建新的挂起状态机或历史台账。
- 上游修订写回其所属阶段固定位置并更新真实产物登记；读取实际变更，核对显式引用。每次上游登记产物修订后调用现有 `project affected` 并审阅覆盖未验证诊断；随后回到原`shot-prompt-design`文件及精确生成段继续，只复验实际受影响范围，不重做无关已验收内容。
- 未获授权不得直接修改`visual-asset-prompt-design`/`storyboard-development`事实源；需要用户决定的正式剧本或冻结事实冲突应保留阻塞。

### 执行前资源核验
开始任何`shot-prompt-design`专业设计前，按当前任务入口列出无条件必读资源与条件资源；对每项条件资源明确记录本批可观察触发事实及true/false判断。触发事实存在即完整读取对应模块正文及必要模板/案例，缺少判断不得开始对应专业工作；工具输出截断时必须续读。新增诊断对象或工作范围时，先补读新增适用模块。`references/storyboard-previsualization.md#N2D-P12-M04` 人工预演模块已在 T02/T04/T05 无条件必读，不再是条件资源。模块编号、标题或摘要不能代替完整方法正文。

## 唯一正文与模块导航

- N2D-P12-M01：references/model-adapters.md；模型/平台能力契约。
- N2D-P12-M02：references/generation-segment-planning.md；生成段、时间域及容量规划。
- N2D-P12-M03：references/reference-asset-mapping.md；参考职责、逻辑槽及素材接线。
- N2D-P12-M04：references/storyboard-previsualization.md；人工预演（默认每段必出，T02/T04/T05 固定必读）。
- N2D-P12-M05：references/video-prompt-template.md；唯一九标题正文与自然语言转译。
- N2D-P12-M06：references/segment-continuity-and-editing.md；跨段状态、白模入口、运镜组合与 `storyboard-development` 剪辑意图映射。
- N2D-P12-M07：references/audio-and-dialogue-sync.md；对白、表演、声音归属与时间同步。
- N2D-P12-M08：references/prompt-quality-review.md；唯一质量控制路由、诊改及复验。

九标题正文只在 N2D-P12-M05 维护。模型适配不得复制模板；`storyboard-development`面板设计不得在`shot-prompt-design`重建；`visual-asset-prompt-design`静态资产/风格不得复制。

## 参考资料

- [模型适配契约](references/model-adapters.md)
- [生成段规划](references/generation-segment-planning.md)
- [参考素材接线](references/reference-asset-mapping.md)
- [人工预演提示词](references/storyboard-previsualization.md)
- [唯一视频提示词模板](references/video-prompt-template.md)
- [跨段连续性与剪辑](references/segment-continuity-and-editing.md)
- [对白与声音同步](references/audio-and-dialogue-sync.md)
- [质量审查](references/prompt-quality-review.md)

## 交付原则

普通场景简洁；复杂空间、群像、动作、术法及跨段风险根据镜头实际复杂度确定详略。不要为展示模型能力堆叠镜头运动、VFX、背景动态或参考素材。模型上限不是创作目标。未实际生成/测量的内容不得称为生成成功、媒体验收通过或实测时长。按 N2D-P12-M04 核定应交范围，video/wiring 及应交 previs 必须齐全；不把预演或接线放进 video，不把完整专业文本复制进 JSON，不用机械测试结果冒充专业验收。

## 正式产物文档头

`shot-prompt-design` 正式交付 Markdown 按 `storyboard-director/references/p0-production-contract.md#N2D-PRODUCTION-DELIVERY-CONTRACT`「制作产物文档头（人读）」及 `shot-prompt-design` 对应行写：权威源列实际采用的模型适配/提示词方法、完整任务 ID 及 Markdown 标题标识；输入来源写 `storyboard-development` 场镜/相位和上游版本；video 写对应生成段与已确认模型/画幅/模式，wiring 写所属 UNIT 与上游版本及现有表内逐图职责，previs 写段镜版本、用途、验证点与静态盲区。管理头不进入九标题正文和可复制预演块。
