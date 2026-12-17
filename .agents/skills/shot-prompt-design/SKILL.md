---
name: shot-prompt-design
description: 将已验收的P11导演设计与分镜编译为视频生成提示词（P12），负责模型适配、生成段拆分、时间轴、参考素材接线、段间连续性及声画同步。适用于视频提示词新建、生成段/时间轴调整、素材映射修订、模型适配、七段式视频正文、段内声画及段间状态诊改；若改变导演设计先定位P11专业任务；不代替P10资产设计或P11导演/分镜决策。
---

# 镜头生成提示词设计

<!-- N2D-ENTRY-P12 | skill: shot-prompt-design | phase: N2D-P12 -->

直接消费剧本正文的本阶段产物，必须在读取正文时通过 `project context --config FILE --workline WORKLINE` 取得实际剧本 revision 和 SHA-256，并在对应独立 records JSON 记录的 `uses` 中登记 Ref：scope 为 {project: 实际项目ID}，artifact_id 为 script-input，record_id 为 SCRIPT，revision 和 sha256 为本产物实际消费值。仅间接消费剧本的产物沿既有 build_dependency 追踪。不得因查询或其他批次更新而刷新旧消费基线；只有实际复核或修订该产物后才更新其消费引用。剧本变更时以 script-input、当前 revision 和 sha256 构造 CHANGE.json，调用 project affected 核对受影响范围；来源或依赖未验证时不得宣称无影响。

## 阶段职责与边界

P12消费P10已验收的视觉资产/风格及P11已验收的文字分镜、状态事件和面板设计，形成按生成段组织的视频提示词、参考素材计划及必要的预演提示词。P11负责镜头和面板设计，P12负责生成段编译；P10是静态资产与风格事实源。P12不得重做导演决策、分镜或资产库，不修改正式剧本。

采用全能素材参考方法，依据生成段的叙事、表演、动作、摄影及声音需求组织文字、图片、视频和音频参考及其职责，按照七段式模板编写视频生成提示词。交付文字提示词及计划引用，不要求实际生成图像、视频或音频，不虚构素材挂载状态。

## 任务入口

各任务必须使用 N2D-P12-M01 的统一模型引用与能力读取契约；有项目时通过 task 的 --config 继承该项目已有已确认模型或默认执行路径，直接进入局部调整或诊改时同样适用。无模型引用或未注册时继续文字设计，容量核验标记 PARTIAL。若 capacity_match 出现不足，必须依 N2D-P12-M01 的调整与复核规则读取对应专业方法；保持项目既定模型，不将容量不足转为选型。

<!-- N2D-P12-T01 -->
### N2D-P12-T01｜输入与模型契约、生成段规划

通过 task --config 读取项目视频模型引用；独立任务可显式传入 context.model_adapter（模型注册标识）。按 N2D-P12-M01 读取统一能力配置、核对来源及冲突；已有实际分镜和明确生成需求时，传入 context.video_requirements，逐项读取 capacity_match 的需求、登记上限、证据及结论后再规划生成段。缺少需求时不虚构值、不将未评估视作满足。已知不足按 N2D-P12-M01 的既定模型内调整与复核执行，读取匹配后补装配的责任方法。

调用 N2D-P12-M01、N2D-P12-M02。继承用户已确认的模型、平台入口、画幅及P10/P11版本；已有选型不重复询问。记录能力依据及待确认项；生成段已有明确模型时保留 segment.model_key；未显式指定时通过同一项目配置继承，独立生成段可直接提供该标识。编译与审查使用同一有效引用。将P11场/节拍/镜/相位规划为生成段，允许单镜、多镜或镜内相位拆分；生成段边界不自动成为剪辑点。建立本地时间、全片计划时间、镜内相位与剪辑时间的独立映射。

<!-- N2D-P12-T02 -->
### N2D-P12-T02｜参考素材接线与预演交付判定

读取 `visual-asset-prompt-design/references/style-library-translation.md#N2D-STYLE-TRANSLATE`（N2D-STYLE-TRANSLATE），继承已确认风格及参考职责。调用 N2D-P12-M03，并明确填写 `storyboard_previsualization`：当本批交付范围包含故事板/预演素材的生成段映射，或P11交接明确标记该段必须预演时，填写 `true` 并必须完整读取 N2D-P12-M04 及其对应预演用途规则；仅有普通分镜或常规素材映射、且P11未标记预演要求时，填写 `false`，不调用 N2D-P12-M04。不得以笼统风险感受代替交付范围和P11交接事实。复用P10资产ID、版本及参考职责，复用P11面板和相位映射。区分逻辑槽、素材编号、具体图格、计划引用、素材生产状态和实际平台挂载；计划素材占位是合法提示词内容，不要求媒体先生成。不得虚构实际@槽位或已挂载状态。

<!-- N2D-P12-T03 -->
### N2D-P12-T03｜视频提示词、连续性与声画同步

按 N2D-STYLE-TRANSLATE（`visual-asset-prompt-design/references/style-library-translation.md#N2D-STYLE-TRANSLATE`）转译实际采用的风格技法，保留图外继承证据。调用 N2D-P12-M05、N2D-P12-M06、N2D-P12-M07。使用唯一七段式正文模板；段首写净初始态，状态变化写入时间轴，段末引用P11出口状态。对白逐字继承获准剧本；动作声、对白、环境声按时间并行组织。P12负责段内声画同步；P13负责独立配音/音乐提示词、声音桥、跨段声音剪辑与混音，不改变P11已批准的画面镜序、切点及转场。不得强制一镜一提示词，不得擅自增加剧情动作或改变因果。

<!-- N2D-P12-T04 -->
### N2D-P12-T04｜专业审查与局部诊改

读取 N2D-STYLE-TRANSLATE（`visual-asset-prompt-design/references/style-library-translation.md#N2D-STYLE-TRANSLATE`）核对实际继承及局部变化。调用 N2D-P12-M08，执行六步检查、Q0/Q1/Q2分级、十二类反馈诊改及三步复验。开始诊改前，必须逐项明确填写 `model_capacity`、`segment_boundaries`、`reference_mapping`、`storyboard_previsualization`、`seven_section_body`、`cross_segment_continuity`、`audio_dialogue_sync` 七项判断；对应诊断对象/工作存在时填写 `true` 并必须完整读取对应模块：模型能力/容量→N2D-P12-M01；生成段边界/时间域→N2D-P12-M02；素材职责/引用接线→N2D-P12-M03；故事板/预演→N2D-P12-M04；七段式正文结构→N2D-P12-M05；跨段状态/剪辑→N2D-P12-M06；对白/声音同步→N2D-P12-M07。该类问题不存在时填写 `false`，不装配对应模块；若本次 capacity_match 新发现已知不足，必须补读 N2D-P12-M01 指向的对应方法及质量审查资源，即使先前判断未识别该问题；unknown 必须补读能力证据契约。资源装配不等于自动执行修订。区分结构检查、专业审查、用户验收和真实媒体效果；计划素材未生成不构成文本交付缺陷。问题回到对应责任源：P10静态资产、P11动态设计、P12转译/接线或剧本事实。未经授权不修改上游。

<!-- N2D-P12-T05 -->
### N2D-P12-T05｜独立交付与P13/P14交接

按 N2D-STYLE-TRANSLATE（`visual-asset-prompt-design/references/style-library-translation.md#N2D-STYLE-TRANSLATE`）交接风格基准及证据，不混入正文。调用 N2D-P12-M08、N2D-P12-M05完成交付复核；N2D-P12-M05是七段式正文唯一来源，交付前必须逐节核对七段完整展开、无模板变量及“同上”。输出可维护源稿、每段独立可复制正文、生成段与P11镜/相位映射、素材接线计划、跨段边界/剪辑意图及必要待确认项。管理头和台账不混入模型正文；正文必须完整展开七段式，不残留未填专业变量或“同上”。计划素材引用可以保留，不要求真实媒体。P13只接收段内声音基准与必要后期接口，不重复维护原对白；P14复用P12唯一质量审查规则。

## 阶段产物归档、查找与专业回退

### 固定归档位置
执行本阶段产物登记、查询、编译或修订时，必须读取 storyboard-director/references/p0-production-contract.md#N2D-PRODUCTION-DELIVERY-CONTRACT。
output_paths.video_prompts 固定为 P12-video-prompts；P12 固定目录 P12-video-prompts/<WL>/，每 UNIT 对应 <UNIT>-video.md、<UNIT>-wiring.md、<UNIT>-previs.md 及 records/<WL>/P12/ 同名 JSON；分集 UNIT 为 EP 四位编号，非分集为 SC 六位编号。禁止临时目录命名及旧路径回落。

既有产物先从 production 状态文件 `artifacts` 登记读取真实路径，再通过现有 `project query` 查询稳定ID和版本；不得扫描无关目录、按文件名猜路径或把查询失败直接解释为素材不存在。出现未登记、无匹配或路径诊断时，先核对状态文件、真实文件路径、独立 record_path、摘要与 locator，再判断是否需要补充。更新时只改动P12所属文件及必要的既有产物登记。

用户可复制的七段式提示词正文必须与管理头、接线计划、状态记录和内部机器记录分区。内部JSON、N2D-RECORD及查询字段不得混入模型投喂正文，也不得把后台JSON作为用户交付物。不得另建平行索引或复制完整提示词作为机器台账。

### 上游专业回退与原任务恢复
- 生成段重组、时间分配、模型提示词表达及P12自身接线错误留在P12；生成段重组不自动修改P11。
- 人物造型、场景、道具及静态特效事实问题回P10对应完整任务与专业模块。
- 导演节拍、空间站位、表演、动作、摄影或镜头设计问题回P11对应专业任务：空间/站位/表演回 `N2D-P11-T02`，摄影/动作/术法镜头回 `N2D-P11-T03`，逐镜分镜/状态事件回 `N2D-P11-T04`。
- 发现问题时先暂停当前P12任务，在现有任务交接/当前工作记录中保留原任务ID、工作线/集号/范围、P12文件路径与标题/生成段ID、已完成边界、待解决问题及责任事实源、回归继续条件；不创建新的挂起状态机或历史台账。
- 上游修订写回其所属阶段固定位置并更新真实产物登记；读取实际变更，核对显式引用。每次上游登记产物修订后调用现有 `project affected` 并审阅覆盖未验证诊断；随后回到原P12文件及精确生成段继续，只复验实际受影响范围，不重做无关已验收内容。
- 未获授权不得直接修改P10/P11事实源；需要用户决定的正式剧本或冻结事实冲突应保留阻塞。

### 执行前资源核验
开始任何P12专业设计前，按当前任务入口列出无条件必读资源与条件资源；对每项条件资源明确记录本批可观察触发事实及true/false判断。触发事实存在即完整读取对应模块正文及必要模板/案例，缺少判断不得开始对应专业工作；工具输出截断时必须续读。新增诊断对象或工作范围时，先补读新增适用模块。模块编号、标题或摘要不能代替完整方法正文。

## 唯一正文与模块导航

- N2D-P12-M01：references/model-adapters.md；模型/平台能力契约。
- N2D-P12-M02：references/generation-segment-planning.md；生成段、时间域及容量规划。
- N2D-P12-M03：references/reference-asset-mapping.md；参考职责、逻辑槽及素材接线。
- N2D-P12-M04：references/storyboard-previsualization.md；仅在本批交付包含故事板/预演生成段映射，或P11交接明确要求该段预演时调用。
- N2D-P12-M05：references/video-prompt-template.md；唯一七段式正文与自然语言转译。
- N2D-P12-M06：references/segment-continuity-and-editing.md；跨段状态、运镜组合、P11剪辑意图的生成段映射与实现约束。
- N2D-P12-M07：references/audio-and-dialogue-sync.md；对白、表演、声音与时间同步。
- N2D-P12-M08：references/prompt-quality-review.md；唯一质量控制路由、诊改及复验。

七段式只在 N2D-P12-M05 维护。模型适配不得复制模板；P11面板设计不得在P12重建；P10静态资产/风格不得复制。

## 参考资料

- [模型适配契约](references/model-adapters.md)
- [生成段规划](references/generation-segment-planning.md)
- [参考素材接线](references/reference-asset-mapping.md)
- [故事板预演编译](references/storyboard-previsualization.md)
- [唯一视频提示词模板](references/video-prompt-template.md)
- [跨段连续性与剪辑](references/segment-continuity-and-editing.md)
- [对白与声音同步](references/audio-and-dialogue-sync.md)
- [质量审查](references/prompt-quality-review.md)

## 交付原则

普通场景简洁；复杂空间、群像、动作、术法及跨段风险根据镜头实际复杂度确定详略。不要为展示模型能力堆叠镜头运动、VFX、背景动态或参考素材。模型上限不是创作目标。未实际生成/测量的内容不得称为生成成功、媒体验收通过或实测时长。
