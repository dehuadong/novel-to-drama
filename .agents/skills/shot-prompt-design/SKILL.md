---
name: shot-prompt-design
description: 将已验收的P11导演设计与分镜编译为视频生成提示词（P12），负责模型适配、生成段复核、时间轴、参考素材接线、段间连续性及声画同步。适用于视频提示词新建、生成段/时间轴调整、素材映射修订、模型适配、九标题视频正文、段内声画及段间状态诊改；若改变导演设计先定位P11专业任务，不代替P10资产设计或P11导演/分镜决策。
---

# N2D-ENTRY-P12｜镜头生成提示词设计

已建档的制作任务开工及交接前必读 `storyboard-director/references/production-cli.md#N2D-TASK-DELIVERY-AUDIT`。先按实际条件估算与列应交对象，登记后逐项核实；缺项回补后回原任务复验。


直接消费剧本正文的本阶段产物，必须在读取正文时通过 `project context --config FILE --workline WORKLINE` 取得实际剧本 revision 和 SHA-256，并在对应独立 records JSON 记录的 `uses` 中登记 Ref：scope 为 {project: 实际项目ID}，artifact_id 为 script-input，record_id 为 SCRIPT，revision 和 sha256 为本产物实际消费值。仅间接消费剧本的产物沿既有 build_dependency 追踪。不得因查询或其他批次更新而刷新旧消费基线；只有实际复核或修订该产物后才更新其消费引用。剧本变更时以 script-input、当前 revision 和 sha256 构造 CHANGE.json，调用 project affected 核对受影响范围；来源或依赖未验证时不得宣称无影响。

## 阶段职责与边界

`shot-prompt-design`消费`visual-asset-prompt-design`已验收的视觉资产/风格及`storyboard-development`已验收的文字分镜、状态事件和面板设计，形成按生成段组织的视频提示词、参考素材计划及人工预演故事板提示词。默认每 UNIT 完整交付三对独立文件：`<UNIT>-video.md`/`records/WL/P12/<UNIT>-video.json`、`<UNIT>-wiring.md`/对应 JSON、`<UNIT>-previs.md`/对应 JSON；视频正文、素材接线和人工预演不得合并或互相替代。默认人工预演为必出，不依赖可选的 `storyboard-development` 制作故事板或面板附件。`storyboard-development`负责镜头和面板设计，`shot-prompt-design`负责生成段编译；`visual-asset-prompt-design`是静态资产与风格事实源。`shot-prompt-design`不得重做导演决策、分镜或资产库，不修改正式剧本。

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

各任务必须使用 `shot-prompt-design/references/model-adapters.md#N2D-P12-M01` 的统一模型引用与能力读取契约；有项目时通过 task 的 --config 继承该项目已有已确认模型或默认执行路径，直接进入局部调整或诊改时同样适用。无有效引用时按 NEEDS_DECISION 回查 production_spec.video_model 的登记、来源和授权，不要求用户另选模型；不得先规划生成段或输出可投喂正文。容量核验为 unknown、partial、not_evaluated 时同样不得视为满足或交付，只有逐项 satisfied 才能编译。若 capacity_match 出现不足，必须依 `shot-prompt-design/references/model-adapters.md#N2D-P12-M01` 的调整与复核规则读取对应专业方法；保持项目既定模型，不将容量不足转为选型。

### N2D-P12-T01｜输入与模型契约、生成段规划

开工和签收前必读 storyboard-director/references/p0-production-contract.md#N2D-PRODUCTION-DELIVERY-CONTRACT 与本包 N2D-P12-M02。用 project context 列原稿义务，漏项回补后重跑本阶段 check 及受影响下游。

通过 task --config 读取项目视频模型引用；独立任务可显式传入 context.model_adapter（模型注册标识）。项目接受已登记的显式选择或获授权的 default_execution_path。缺有效路径时处理 NEEDS_DECISION，不得规划生成段。按 `shot-prompt-design/references/model-adapters.md#N2D-P12-M01` 读取统一能力配置、核对来源及冲突；已有实际分镜和明确生成需求时，传入 context.video_requirements，逐项读取 capacity_match 的需求、登记上限、证据及结论后再复核生成段。缺少需求时不虚构值、不将未评估视作满足。已知不足按 `shot-prompt-design/references/model-adapters.md#N2D-P12-M01` 的既定模型内调整与复核执行，读取匹配后补装配的责任方法。

调用 `shot-prompt-design/references/model-adapters.md#N2D-P12-M01`、`shot-prompt-design/references/generation-segment-planning.md#N2D-P12-M02`。先按双格式读取契约读取 `visual-asset-prompt-design` 已确认风格、`storyboard-development` 场头与逐镜导演事实、`audio-editing-design` 前置声线版本和固定锁，再按源镜许可编排实际生成段并登记映射。对照 production-project.json 与 production-state.json，按本线 P12 有效范围和版本逐项核 production_requirements 与 production_spec 的 aspect_ratio、medium。默认真人写实也须用户确认，缺失或冲突只回查对应项。按已登记路径读取模型能力，生成段 model_key 必须等于有效确认的已注册模型。显式 segment.model_key 与项目引用不一致时报告 VIDEO_MODEL_CONFLICT，不静默覆盖；未显式指定时继承同一项目配置。编译与审查使用同一有效引用。

在有效模型及其 max_duration_seconds 内，读取 `storyboard-development` 源镜与续接许可，按 N2D-P12-M02 计算实际计划，复核场/节拍/镜/相位，允许单镜、多镜或镜内相位拆分；每段 planned_generation_duration_ms 不得超过该上限。生成段边界不自动成为剪辑点。每个 generation_segment 记录至少含 model_key、planned_generation_duration_ms、entry_state_ref、exit_state_ref、reference_plan_ref、ordered_spans、sound_refs、white_block_checks、style_ref、voice_refs、shot_map；shot_map 逐项含 local_shot_number、shot_ref、local_interval、phase_refs、professional_refs。建立本地时间、全片计划时间、镜内相位与剪辑时间的独立映射；按 N2D-P12-M02 的本地时码语法（00:00-00:04；非整秒三位小数，整数不补 .000）与镜号规则输出。逐句对白按 `storyboard-development` 的实际发声区间核算预算：普通中文主要对白 4.5 字/秒初估，只有普通短促且未指定演法的次要对白才可用 6 字/秒；停顿、气口、拖长等演法另留时间，按发声窗计算而非整镜时长。超预算按 N2D-P12-M02 复核时窗并先重排本段；涉及切点或表演变更回 `storyboard-development`；不删改原文。

### N2D-P12-T02｜参考素材接线与预演风险预判

读取 `visual-asset-prompt-design/references/style-library-translation.md#N2D-STYLE-TRANSLATE`（N2D-STYLE-TRANSLATE），继承已确认风格及参考职责。固定必读 `shot-prompt-design/references/storyboard-previsualization.md#N2D-P12-M04`（人工预演）；按同版决定区分生产板与终稿预演范围。调用 `shot-prompt-design/references/reference-asset-mapping.md#N2D-P12-M03`，复用 `visual-asset-prompt-design` 资产身份、版本、已登记固定图号及参考职责，复用 `storyboard-development` 镜头/相位映射。不得在 `shot-prompt-design` 重新分配或改写图号。投喂正文使用用户可读别名：图像为 `@图片N`（N 就是 inventory 既有固定图号，不按分段或上传顺序重编号），视频、音频沿用 reference_bindings 中 `@视频N`、`@音频N` 与 logical_id 的绑定。稳定 ID、「图N」只用于登记与接线，不直接进入模型正文。别名不是上传槽位证明：计划态素材仍可使用，实际平台绑定仅在取得真实媒体并核实槽后按接线单登记。区分素材状态、计划引用和实际挂载；不得虚构 actual_slot、文件或已挂载状态；无真实音频参考不造音频号。

按 N2D-P12-M03 从本镜缺失的证据选择素材，先看现有视角与动作窗，再定并用范围。把选定的画面和获准声音写到对应镜行。
先按 `storyboard-development/references/storyboard-and-previs.md#N2D-P11-M08` 实读各场源格并按实际段组板，再按 N2D-P12-M03 从板格接到每个源镜出现项。无图仍逐格转写。仅有效免板段按 N2D-P12-M02 直接接镜。生产板、可选纯图参考和终稿人工预演分别核对。

每次接线必读 N2D-P12-M03 的三种场景接线和 N2D-P12-M06 的入口核对。逐入口选择已获准的普通实景、实景配独立白模或融合图，复核入口引用、固定图号、实际槽及回执。按 N2D-P12-M03 的表头生成 `UNIT-wiring.md`：`稳定参考号｜素材中文名称｜种类｜实际来源/目标标题｜只控制什么｜不控制什么｜状态｜实际平台绑定`。每素材逐段一行、每项写明具体职责和不承担职责、与正文图号双向核对；静态图号精确承接 inventory 的 image_target，生产板图号按 N2D-P12-M03 核首格引用；未挂载写“未挂载”。空间白模按 N2D-P12-M06 核对入口状态及固定图号；引用的白模行只控制几何与初始站位，不控制材质、人物外貌、服装、光影或后续动态；不将预演故事板自动作为首尾帧或视频输入。

按 N2D-P12-M04 只预判风险，登记 reference_plan，交接镜号及易错关系。此时预演未到期，不写终稿附件。

### N2D-P12-T03｜视频提示词、连续性与声画同步

读取接线和原段映射，写入 generation_segment 对应投喂块和 sound_event。写稿校验完成后冻结段版本交预演，禁止在写稿时声明完整交付通过。

按 N2D-STYLE-TRANSLATE（`visual-asset-prompt-design/references/style-library-translation.md#N2D-STYLE-TRANSLATE`）转译实际采用的风格技法，保留图外继承证据。调用 N2D-P12-M05、N2D-P12-M06、N2D-P12-M07。使用 N2D-P12-M05 唯一九标题正文，顺序固定：画幅风格、STYLE｜视觉风格 · 全片锁死、场景资产、核心人物、PERFORMANCE｜表演与动作 · 全片锁死、站位声明、时间轴分镜、音效、强制禁止项。STYLE 的八项（成像与形体、影调、色彩、空气介质、光学与构图、材质、特效语言、视觉例外）与 PERFORMANCE 的四项（表演幅度与细节、动作动势与物理反馈、节奏与运动表现、摄影与表演配合）全部写针对本作品的执行语言；场景资产逐场景写时段光影五要素；每镜严格按 `00:00-00:04 [镜头1] 景别 · 等效焦段 · 机位角度 · 运镜（用途）。画面主体：… 声音：…` 书写，并逐镜承接 `storyboard-development` 摄影与表演事实。镜头头部之后只保留 `画面主体：` 与 `声音：` 各一次，发声拍内联在画面主体；镜内相位写在同一镜行内的具体局部时码，不另编镜号；真实剪切才新镜行。

原对白逐字保留在画面主体的发声拍里：用段内时码标出实际发声区间，说话人、对象、语气、语言、口音、停顿与演法写在朗读原文外；画内生成对白按拍对口型。获准生成的画外人声按拍标明声源与画内人物不对口型；画外 VO/OS 默认后期，只在声音栏留时窗、反应与“后期加入，本段不生成人声”，原文由 `audio-editing-design` 执行，不复制进投喂正文；仅已获准段内生成时才作为发声拍写入画面主体。声音栏描述同步音效、环境和层次，不复述对白。无对白直接省略发声拍，不写空占位、独立 `台词：` 栏或新旧混写。每段核心人物按 `audio-editing-design` 已确认声线原样继承紧凑固定声线锁（即使暂不说话也锁声线，不因此造台词），画外说话者在核心人物另列不入画声音身份；有真实音频参考才写参考音频号及职责。STYLE/PERFORMANCE 是固定扩展槽，不重排或省略。空白、占位、仅卡名、「同上」、泛泛风格词不得交付；默认人工预演按 T02，不后置。

同镜多源时先依 N2D-P12-M03 合看首态、接触和收势，按用户选定的切点、取声范围写入本镜。
必读 `shot-prompt-design/references/reference-asset-mapping.md#N2D-P12-M03` 的逐格接线，按 N2D-P12-M05 将导演意图转成可拍的动作与镜行，按 N2D-P12-M07 落发声窗及听者反应。

每段先按 N2D-P12-M05 核成片画幅和表现形式，再对照接线与人工预演复查实际构图。每次起草九栏正文，先按 N2D-P12-M05「从已确认事实转译正文」：从已确认源稿写清首帧站位、动作变化、光影与声画，不把专业说明原文或栏目名直接当模型指令。正文不得出现阶段代号、任务 ID、字段名、工作线、流程安排，不得以“按P11”“按既定设计”“见前文”等代指本应写出的视听事实，也不得把“身份与当前造型职责”“站位身份”等空泛标签当用途。正式对白原文按来源保留。完稿遮住源稿独立复读，确认能复述首帧、动作、持物、声源与末态，再逐镜对照源稿查漏增；遗漏或无依据新增回源核实后重写，不靠增删无关字词通过机械检查。

融合图按 N2D-P12-M05 还原表面并逐人原位替换。独立空间白模已命中时，场景资产写 「场景中文名 + 初始站位白模参考 @图片N，仅控制建筑几何及本段初始站位」；核心人物将角色图与白模人偶颜色/身份一对一绑定；站位声明写空间锚、朝向与位移；强制禁止项禁止灰白素模、人偶色块、沙盘剖面、分屏、串位等视觉泄漏。入口状态匹配按 N2D-P12-M06；旧状态图、错色、漏挂、错误引用不得通过；缺导演事实回 `storyboard-development`、缺目标回 `visual-asset-prompt-design`，复验后返回原任务。

对白与动作/声音可并行预算，同时完成的内容按时间覆盖核算；按有效模型的实际 max_text_characters（如 Seedance 2.5 已确认的 15000）核对整段正文字符数，超出时，先收敛无关重复，再按 N2D-P12-M01 调整与 N2D-P12-M02 评估分段，不截断、不删原文、不伪造能力或时长。

### N2D-P12-T04｜终稿预演、专业审查与局部诊改

先必读 shot-prompt-design/references/storyboard-previsualization.md#N2D-P12-M04，从冻结终稿还原应交段，逐段写四项、逐格答六问，登记摘要并核对原镜。再执行下列跨稿检查。

视角缺失、动静冲突或取用范围有误时启用 reference_mapping。涉及取声同步同时启用 audio_dialogue_sync，按 N2D-P12-M08 回查原镜。
读取 N2D-STYLE-TRANSLATE（`visual-asset-prompt-design/references/style-library-translation.md#N2D-STYLE-TRANSLATE`）核对实际继承及局部变化。调用 `shot-prompt-design/references/prompt-quality-review.md#N2D-P12-M08`，执行六步检查、Q0/Q1/Q2分级、十二类反馈诊改及三步复验。开始诊改前，必须逐项明确填写 model_capacity、segment_boundaries、reference_mapping、seven_section_body、cross_segment_continuity、audio_dialogue_sync 六项专业对象判断；storyboard_previsualization 不再作为可跳过开关，`shot-prompt-design/references/storyboard-previsualization.md#N2D-P12-M04` 固定必读并视为本次人工预演诊断对象。对应诊断对象/工作存在时填写 true 并必须完整读取对应模块：模型能力/容量→`shot-prompt-design/references/model-adapters.md#N2D-P12-M01`；生成段边界/时间域→`shot-prompt-design/references/generation-segment-planning.md#N2D-P12-M02`；素材职责/引用接线→`shot-prompt-design/references/reference-asset-mapping.md#N2D-P12-M03`；九标题正文结构→`shot-prompt-design/references/video-prompt-template.md#N2D-P12-M05`；跨段状态/剪辑→`shot-prompt-design/references/segment-continuity-and-editing.md#N2D-P12-M06`；对白/声音同步→`shot-prompt-design/references/audio-and-dialogue-sync.md#N2D-P12-M07`。该类问题不存在时填写 false，不装配对应模块；若本次 capacity_match 新发现已知不足，必须补读 `shot-prompt-design/references/model-adapters.md#N2D-P12-M01` 指向的对应方法及质量审查资源，即使先前判断未识别该问题；unknown 必须补读能力证据契约。资源装配不等于自动执行修订。区分结构检查、专业审查、用户验收和真实媒体效果；计划素材未生成不构成文本交付缺陷。问题回到对应责任源：`visual-asset-prompt-design`静态资产、`storyboard-development`动态设计、`shot-prompt-design`转译/接线或剧本事实。未经授权不修改上游。

涉及融合图、入口变化或上一段截图，必须同时启用 cross_segment_continuity。复核实际段时必须启用 reference_mapping、segment_boundaries、seven_section_body 和 audio_dialogue_sync，先反查源板与镜行，再做专业对读。

复核必须同时读取 MD 与 JSON：确认九标题顺序、八项 STYLE、四项 PERFORMANCE、五要素光影、逐镜时码/镜号/五项镜头头、显式 `画面主体：` 与 `声音：`、发声拍的段内时码与说话人、`storyboard-development` 摄影一致性、对白原文与按发声窗计的 4.5/6 字/秒预算、固定图号、@图片N 与中文名同接线表双向对应、正文无阶段代号与空转指且最终执行稿可独立阅读、白模入口与颜色身份、预演展开镜序、合镜理由与页序、画外/后期声音归属、声线锁。旧七栏、缺扩展块、空栏、空泛风格、错景别/跳号、错图号、旧 @中文名（图N）锚点、阶段代号、空转指、缺应交预演、错白模入口、虚假绑定、删对白、独立 `台词：` 栏、空占位或新旧混写均失败。合法只改 MD 专业文本时，同步更新 document.sha256、revision 与登记摘要，重新执行专业生成并复验正文；不得只改 JSON 字段或无证据重写。

### N2D-P12-T05｜只读独审与P13/P14交接

独立读取同版终稿、接线、应交预演及豁免依据，逐段从末段倒查。保留 PREVIS-FEED 的定位、版本、摘要、格页数和决定供后续复查。失败退责任任务，复验前不签收，独审不写稿。

按 N2D-STYLE-TRANSLATE（`visual-asset-prompt-design/references/style-library-translation.md#N2D-STYLE-TRANSLATE`）交接风格基准及证据，不混入正文。调用 `shot-prompt-design/references/prompt-quality-review.md#N2D-P12-M08`、`shot-prompt-design/references/video-prompt-template.md#N2D-P12-M05` 完成交付复核，并必读 `shot-prompt-design/references/storyboard-previsualization.md#N2D-P12-M04` 的人工预演交付规则；`shot-prompt-design/references/video-prompt-template.md#N2D-P12-M05` 是九标题正文唯一来源，交付前必须逐节核对全部展开、无模板变量及“同上”。 交付前还必须遮去上游正文独立复读最终执行稿，逐镜与源稿双向查漏增；不能以源稿已通过、字段齐全或脚本 PASS 代替最终正文验收。

按 N2D-P12-M08 从成稿反查素材分工、剪辑和取声授权。
独立交付前必读 `shot-prompt-design/references/reference-asset-mapping.md#N2D-P12-M03`。逐段只给复核者可复制正文和已授权的可用素材，复述首态、谁对谁做什么、动作结果、声源与出口，再对照板格及场稿。靠猜、靠计划图或靠解释才成立的镜行退回重写，复验原段和相邻接缝。不得留给终审补写。

默认每 UNIT 同时交付并登记 video、wiring、previs 三对独立 MD/JSON：视频逐段独立可复制正文（题名 `SEG000001｜剧情名称｜目标时长`，其下恰一个纯文本代码块）；接线表逐段列实际使用素材及职责/排除职责/状态/实际绑定；每段人工预演按页子标题 `SEG000001｜第01页` 给出逐镜格。生成段与 `storyboard-development` 镜/相位映射、素材计划、跨段边界/剪辑意图及待确认项随对应 JSON 登记；管理说明和台账不混入模型正文。计划素材引用合法，不要求真实媒体。`audio-editing-design`只接收声线基准、段内声音事件与归属及必要后期接口，不重复维护原对白；`ai-production-prompt-development`复用`shot-prompt-design`唯一质量审查规则。

## 阶段产物归档、查找与专业回退

### 固定归档位置
执行本阶段产物登记、查询、编译或修订时，必须读取 storyboard-director/references/p0-production-contract.md#N2D-PRODUCTION-DELIVERY-CONTRACT。
output_paths.video_prompts 固定为 P12-video-prompts；`shot-prompt-design` 固定目录 P12-video-prompts/<WL>/，每 UNIT 对应 <UNIT>-video.md、<UNIT>-wiring.md、<UNIT>-previs.md 及 records/<WL>/P12/ 同名 JSON；分集 UNIT 为 EP 四位编号，非分集为 SC 六位编号。禁止临时目录命名及旧路径回落。

既有产物先从 production 状态文件 `artifacts` 登记读取真实路径，再通过现有 `project query` 查询稳定ID和版本；不得扫描无关目录、按文件名猜路径或把查询失败直接解释为素材不存在。出现未登记、无匹配或路径诊断时，先核对状态文件、真实文件路径、独立 record_path、摘要与 locator，再判断是否需要补充。更新时只改动`shot-prompt-design`所属文件及必要的既有产物登记。

用户可复制的九标题提示词正文必须与管理头、接线计划、预演页、状态记录和内部机器记录分区。内部JSON、N2D-RECORD及查询字段不得混入模型投喂正文，也不得把后台JSON作为用户交付物。不得另建平行索引或复制完整提示词作为机器台账。

### 上游专业回退与原任务恢复
- 生成段重组、时间分配、模型提示词表达及`shot-prompt-design`自身接线错误留在`shot-prompt-design`；生成段重组不自动修改`storyboard-development`。
- 人物造型、场景、道具及静态特效事实问题回`visual-asset-prompt-design`对应完整任务与专业模块。
- 导演节拍、空间站位、表演、动作、摄影或镜头设计问题回 对应专业任务：空间/站位/表演回 `N2D-P11-T02`，摄影/动作/术法镜头回 `N2D-P11-T03`，逐镜分镜/状态事件回 `N2D-P11-T04`。
- 发现问题时先暂停当前`shot-prompt-design`任务，在现有任务交接/当前工作记录中保留原任务ID、工作线/集号/范围、`shot-prompt-design`文件路径与标题/生成段ID、已完成边界、待解决问题及责任事实源、回归继续条件；不创建新的挂起状态机或历史台账。
- 上游修订写回其所属阶段固定位置并更新真实产物登记；读取实际变更，核对显式引用。每次上游登记产物修订后调用现有 `project affected` 并审阅覆盖未验证诊断；随后回到原`shot-prompt-design`文件及精确生成段继续，只复验实际受影响范围，不重做无关已验收内容。
- 未获授权不得直接修改`visual-asset-prompt-design`/`storyboard-development`事实源；需要用户决定的正式剧本或冻结事实冲突应保留阻塞。

### 执行前资源核验
开始任何`shot-prompt-design`专业设计前，按当前任务入口列出无条件必读资源与条件资源；对每项条件资源明确记录本批可观察触发事实及true/false判断。触发事实存在即完整读取对应模块正文及必要模板/案例，缺少判断不得开始对应专业工作；工具输出截断时必须续读。新增诊断对象或工作范围时，先补读新增适用模块。`shot-prompt-design/references/storyboard-previsualization.md#N2D-P12-M04` 人工预演模块已在 T02/T04/T05 无条件必读，不再是条件资源。模块编号、标题或摘要不能代替完整方法正文。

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
