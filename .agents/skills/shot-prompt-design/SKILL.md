---
name: shot-prompt-design
description: 将已验收的P11导演设计与分镜编译为视频生成提示词（P12），负责模型适配、生成段拆分、时间轴、参考素材接线、段间连续性及声画同步。适用于视频提示词新建、生成段/时间轴调整、素材映射修订、模型适配、七段式视频正文、段内声画及段间状态诊改；若改变导演设计先定位P11专业任务；不代替P10资产设计或P11导演/分镜决策。
---

# 镜头生成提示词设计

<!-- N2D-ENTRY-P12 | skill: shot-prompt-design | phase: N2D-P12 -->

## 阶段职责与边界

P12消费P10已验收的视觉资产/风格及P11已验收的文字分镜、状态事件和面板设计，形成按生成段组织的视频提示词、参考素材计划及必要的预演提示词。P11负责镜头和面板设计，P12负责生成段编译；P10是静态资产与风格事实源。P12不得重做导演决策、分镜或资产库，不修改正式剧本。

采用全能素材参考方法，依据生成段的叙事、表演、动作、摄影及声音需求组织文字、图片、视频和音频参考及其职责，按照七段式模板编写视频生成提示词。交付文字提示词及计划引用，不要求实际生成图像、视频或音频，不虚构素材挂载状态。

## 任务入口

各任务继承已确认的模型注册标识，按 N2D-P12-M01 读取能力配置；直接进入局部调整或诊改时同样适用。模型未确认时继续文字设计，容量核验标记 PARTIAL。

<!-- N2D-P12-T01 -->
### N2D-P12-T01｜输入与模型契约、生成段规划

按已确认模型及版本传入 model_adapter（模型注册标识），读取统一能力配置；未注册时按 N2D-P12-M01 建立能力记录。

调用 N2D-P12-M01、N2D-P12-M02。继承用户已确认的模型、平台入口、画幅及P10/P11版本；已有选型不重复询问。记录能力依据及待确认项；将已确认的模型注册标识写入生成段 segment.model_key，后续接线、编译及审查继承该标识。将P11场/节拍/镜/相位规划为生成段，允许单镜、多镜或镜内相位拆分；生成段边界不自动成为剪辑点。建立本地时间、全片计划时间、镜内相位与剪辑时间的独立映射。

<!-- N2D-P12-T02 -->
### N2D-P12-T02｜参考素材接线与预演判断

读取 `../visual-asset-prompt-design/references/style-library/translation.md`（N2D-STYLE-TRANSLATE），继承已确认风格及参考职责。调用 N2D-P12-M01、N2D-P12-M03。当本批交付明确包含故事板/预演素材的生成段映射，或P11交接明确标记该段必须预演时，必须完整读取 N2D-P12-M04；仅存在普通分镜或常规素材映射时不调用M04。复用P10资产ID、版本及参考职责，复用P11面板和相位映射。区分逻辑槽、素材编号、具体图格、计划引用、素材生产状态和实际平台挂载；计划素材占位是合法提示词内容，不要求媒体先生成。不得虚构实际@槽位或已挂载状态。

<!-- N2D-P12-T03 -->
### N2D-P12-T03｜视频提示词、连续性与声画同步

按 N2D-STYLE-TRANSLATE（`../visual-asset-prompt-design/references/style-library/translation.md`）转译实际采用的风格技法，保留图外继承证据。调用 N2D-P12-M01、N2D-P12-M05、N2D-P12-M06、N2D-P12-M07。使用唯一七段式正文模板；段首写净初始态，状态变化写入时间轴，段末引用P11出口状态。对白逐字继承获准剧本；动作声、对白、环境声按时间并行组织。P12负责段内声画同步，P13负责独立配音/音乐提示词及跨段混音剪辑。不得强制一镜一提示词，不得擅自增加剧情动作或改变因果。

<!-- N2D-P12-T04 -->
### N2D-P12-T04｜专业审查与局部诊改

读取 N2D-STYLE-TRANSLATE（`../visual-asset-prompt-design/references/style-library/translation.md`）核对实际继承及局部变化。调用 N2D-P12-M01、N2D-P12-M08，执行六步检查、Q0/Q1/Q2分级、十二类反馈诊改及三步复验。当诊断涉及模型能力/容量时，必须读取 N2D-P12-M01；涉及生成段边界/时间域时，必须读取 N2D-P12-M02；涉及素材职责/引用接线时，必须读取 N2D-P12-M03；涉及故事板/预演时，必须读取 N2D-P12-M04；涉及七段式正文结构或内容时，必须读取 N2D-P12-M05；涉及跨段状态/剪辑时，必须读取 N2D-P12-M06；涉及对白/声音同步时，必须读取 N2D-P12-M07。一次诊改触及多个类别时，逐项读取全部对应模块。区分结构检查、专业审查、用户验收和真实媒体效果；计划素材未生成不构成文本交付缺陷。问题回到对应责任源：P10静态资产、P11动态设计、P12转译/接线或剧本事实。未经授权不修改上游。

<!-- N2D-P12-T05 -->
### N2D-P12-T05｜独立交付与P13/P14交接

按 N2D-STYLE-TRANSLATE（`../visual-asset-prompt-design/references/style-library/translation.md`）交接风格基准及证据，不混入正文。调用 N2D-P12-M05、N2D-P12-M08完成七段式正文及交付复核。输出可维护源稿、每段独立可复制正文、生成段与P11镜/相位映射、素材接线计划、跨段边界/剪辑意图及必要待确认项。管理头和台账不混入模型正文；正文必须完整展开七段式，不残留未填专业变量或“同上”。计划素材引用可以保留，不要求真实媒体。P13只接收段内声音基准与必要后期接口，不重复维护原对白；P14复用P12唯一质量审查规则。

## 唯一正文与模块导航

- N2D-P12-M01：references/model-adapters.md；模型/平台能力契约。
- N2D-P12-M02：references/generation-segment-planning.md；生成段、时间域及容量规划。
- N2D-P12-M03：references/reference-asset-mapping.md；参考职责、逻辑槽及素材接线。
- N2D-P12-M04：references/storyboard-previsualization.md；当交付范围包含故事板/预演素材映射或P11交接标记必须预演时读取。
- N2D-P12-M05：references/video-prompt-template.md；唯一七段式正文与自然语言转译。
- N2D-P12-M06：references/segment-continuity-and-editing.md；跨段状态、运镜组合、剪辑转场。
- N2D-P12-M07：references/audio-and-dialogue-sync.md；对白、表演、声音与时间同步。
- N2D-P12-M08：references/prompt-quality-review.md；唯一质量控制路由、诊改及复验。

七段式只在 N2D-P12-M05 维护。模型适配不得复制模板；P11面板设计不得在P12重建；P10静态资产/风格不得复制。

## 任务前资源完整读取阻断

每次进入N2D-P12-T01—N2D-P12-T05，先依据本批实际问题与交付范围生成任务上下文，并执行 `python scripts/n2d.py task N2D-P12-Txx --context CONTEXT.json`。T01填写 `model_adapter`；T02填写 `storyboard_previsualization`；T04分别填写 `model_capability_issue`、`segment_timing_issue`、`reference_mapping_issue`、`previsualization_issue`、`video_body_issue`、`continuity_editing_issue`、`audio_dialogue_issue`；T05填写 `model_adapter`。所有问题类别布尔值必须明确填写true或false，不得省略条件字段。缺少这些判定时不得以默认false跳过资源。

任务返回的全部资源正文及其必要模板/案例须完整读取后才可开始对应设计。输出被截断时按资源ID执行 `python scripts/n2d.py resource <资源ID>` 续读；仍不完整时读取注册路径的完整正文，直至完整覆盖模块锚点。触发事实存在而资源未读完时，停止对应专业设计；新增问题类别时先补读新增资源。

## 产物归档、查找与登记

### 固定归档位置

先运行 `python scripts/n2d.py config --config FILE --part production`，以返回的项目根为路径解析根，以 `part.output_paths.video_prompts` 为P12生成提示词根；未声明 `video_prompts` 时使用项目根下的 `P12-video-prompts`。显式配置路径优先，路径必须位于项目根内。工作线以当前配置及production状态确认；不得凭会话猜测路径。同一配置中的多个工作线若共享路径会产生文件冲突，必须先在项目配置中明确不冲突的工作线路径，不得临时创建第二套目录规则。

新产物按实际集号保存为 `episode-001.md`、`episode-002.md` 等稳定文件。一个文件可以包含该集多个生成段，但每个生成段须有稳定ID、明确的P11镜头/相位来源和可独立复制的七段式正文。不得按“一镜一提示词”强行拆分，也不得按生成段数量随机新建文件。既有作品先从production状态 `artifacts` 读取实际登记路径，不批量迁移。

### 上游资产与分镜查找

1. 从production状态 `artifacts` 读取当前workline登记的P10资产、P11分镜及相关预演记录；分别使用 `--kind asset`、`--kind alias`、`--kind variant`、`--kind storyboard`、`--kind generation_segment` 或 `--kind reference_plan` 查询明确登记记录，并以 `--id ID` 指定稳定记录ID。
2. 按返回的 `source_locator.path` 读取真实源文件及正文，核对资产/分镜身份、版本、状态、镜头/相位映射及素材引用职责；计划引用不等于真实媒体已生成或挂载。
3. 查询返回 `UNINDEXED_SOURCE`、`NO_INDEXED_RECORDS`、`NO_INDEXED_MATCH`、路径错误或登记诊断时，先核对production状态 `artifacts`、源文件、N2D-RECORD锚点和JSON围栏；不得把查询失败当成上游产物不存在。不得扫描无关目录。
4. P10资产缺失或静态身份/场景/道具事实错误时，记录当前P12任务ID、集号、生成段ID及引用对象，返回N2D-P10对应完整任务和专业模块；P11导演节拍、空间、站位、动作、摄影、镜头或预演设计错误时，返回N2D-P11对应完整任务和专业模块。不得在P12正文里覆盖或重做上游专业事实。
5. 上游修订后，读取实际变更文件及更新后的登记，核对引用该来源的生成段；只复核受影响生成段，保留不受影响的段落。

### 正文与机器记录分区

每个生成段的七段式投喂正文必须完整、独立可复制，不含内部ID、管理字段、JSON或N2D-RECORD。机器记录使用现有 `<!-- N2D-RECORD: ID -->` 锚点及JSON围栏，放在用户正文之外，并与production状态 `artifacts` 登记的真实文件路径一致。生成段记录kind为 `generation_segments`，素材职责映射记录kind为 `reference_plan`；同一文件可含多个稳定记录，但不得复制完整七段式提示词到索引记录。

### 上游修订后的原任务恢复

需要返回P10/P11时，在现有任务交接/当前工作记录中保留：原任务ID、workline/集号、原文件路径、生成段ID及标题锚点、当前完成边界、问题类别、上游任务/模块及恢复条件。上游修订和登记更新后，使用源artifact_id、最新revision、文件SHA-256及 `scope: {project, workline}` 构造CHANGE.json；局部记录变化可附record_id。运行 `python scripts/n2d.py project affected --config FILE --workline WORKLINE --input CHANGE.json` 核对显式登记依赖并审阅 `DEPENDENCY_COVERAGE_UNVERIFIED` 等诊断；该结果不提供语义影响自动推断。回到原文件原生成段位置，按原范围继续并复核受影响引用，不重做无关生成段。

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

普通场景简洁；当生成段包含复杂空间、群像、动作、术法或跨段连续性对象时，按对应专业事实展开必要细节。不要为展示模型能力堆叠镜头运动、VFX、背景动态或参考素材。模型上限不是创作目标。未实际生成/测量的内容不得称为生成成功、媒体验收通过或实测时长。
