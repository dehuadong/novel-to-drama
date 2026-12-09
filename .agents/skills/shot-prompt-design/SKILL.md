---
name: shot-prompt-design
description: 将已验收的P11导演设计与分镜编译为视频生成提示词（P12），负责模型适配、生成段拆分、时间轴、参考素材接线、段间连续性及声画同步。适用于视频提示词新建、生成段/时间轴调整、素材映射修订、模型适配、七段式视频正文、段内声画及段间状态诊改；若改变导演设计先定位P11专业任务；不代替P10资产设计或P11导演/分镜决策。
---

# 镜头生成提示词设计

<!-- N2D-ENTRY-P12 | skill: shot-prompt-design | phase: N2D-P12 -->

## 阶段职责与边界

P12消费P10已验收的视觉资产/风格及P11已验收的文字分镜、状态事件和面板设计，形成按生成段组织的视频提示词、参考素材计划及必要的预演提示词。P11负责镜头和面板设计，P12负责生成段编译；P10是静态资产与风格事实源。P12不得重做导演决策、分镜或资产库，不修改正式剧本。所有P12任务均须遵守本文件“产物归档与跨阶段任务管理”：读取当前workline/range，按真实任务归属登记T02素材计划和T03生成段，使用精确版本Ref；发现上游问题时按专业事实源回退并保存原任务恢复上下文，不得把归档与回退只留给T05收尾处理。

采用全能素材参考方法，依据生成段的叙事、表演、动作、摄影及声音需求组织文字、图片、视频和音频参考及其职责，按照七段式模板编写视频生成提示词。交付文字提示词及计划引用，不要求实际生成图像、视频或音频，不虚构素材挂载状态。

## 任务入口

各任务继承已确认的模型注册标识，按 N2D-P12-M01 读取能力配置；直接进入局部调整或诊改时同样适用。模型未确认时继续文字设计，容量核验标记 PARTIAL。

<!-- N2D-P12-T01 -->
### N2D-P12-T01｜输入与模型契约、生成段规划

按已确认模型及版本传入 model_adapter（模型注册标识），读取统一能力配置；未注册时按 N2D-P12-M01 建立能力记录。

调用 N2D-P12-M01、N2D-P12-M02。继承用户已确认的模型、平台入口、画幅及P10/P11版本；已有选型不重复询问。记录能力依据及待确认项；将已确认的模型注册标识写入生成段 segment.model_key，后续接线、编译及审查继承该标识。将P11场/节拍/镜/相位规划为生成段，允许单镜、多镜或镜内相位拆分；生成段边界不自动成为剪辑点。建立本地时间、全片计划时间、镜内相位与剪辑时间的独立映射。

<!-- N2D-P12-T02 -->
### N2D-P12-T02｜参考素材接线与按需预演

读取 `../visual-asset-prompt-design/references/style-library/translation.md`（N2D-STYLE-TRANSLATE），继承已确认风格及参考职责。调用 N2D-P12-M03；高风险空间、群像、动作或连续性问题才按需调用 N2D-P12-M04。复用P10资产ID、版本及参考职责，复用P11面板和相位映射。区分逻辑槽、素材编号、具体图格、计划引用、素材生产状态和实际平台挂载；计划素材占位是合法提示词内容，不要求媒体先生成。不得虚构实际@槽位或已挂载状态。

<!-- N2D-P12-T03 -->
### N2D-P12-T03｜视频提示词、连续性与声画同步

按 N2D-STYLE-TRANSLATE（`../visual-asset-prompt-design/references/style-library/translation.md`）转译实际采用的风格技法，保留图外继承证据。调用 N2D-P12-M05、N2D-P12-M06、N2D-P12-M07。使用唯一七段式正文模板；段首写净初始态，状态变化写入时间轴，段末引用P11出口状态。对白逐字继承获准剧本；动作声、对白、环境声按时间并行组织。P12负责段内声画同步，P13负责独立配音/音乐提示词及跨段混音剪辑。不得强制一镜一提示词，不得擅自增加剧情动作或改变因果。

<!-- N2D-P12-T04 -->
### N2D-P12-T04｜专业审查与局部诊改

读取 N2D-STYLE-TRANSLATE（`../visual-asset-prompt-design/references/style-library/translation.md`）核对实际继承及局部变化。调用 N2D-P12-M08，执行六步检查、Q0/Q1/Q2分级、十二类反馈诊改及三步复验。区分结构检查、专业审查、用户验收和真实媒体效果；计划素材未生成不构成文本交付缺陷。问题回到对应责任源：P10静态资产、P11动态设计、P12转译/接线或剧本事实。未经授权不修改上游。

<!-- N2D-P12-T05 -->
### N2D-P12-T05｜独立交付与P13/P14交接

按 N2D-STYLE-TRANSLATE（`../visual-asset-prompt-design/references/style-library/translation.md`）交接风格基准及证据，不混入正文。调用 N2D-P12-M08完成交付复核。输出可维护源稿、每段独立可复制正文、生成段与P11镜/相位映射、素材接线计划、跨段边界/剪辑意图及必要待确认项。管理头和台账不混入模型正文；正文必须完整展开七段式，不残留未填专业变量或“同上”。计划素材引用可以保留，不要求真实媒体。P13只接收段内声音基准与必要后期接口，不重复维护原对白；P14复用P12唯一质量审查规则。

## 唯一正文与模块导航

- N2D-P12-M01：references/model-adapters.md；模型/平台能力契约。
- N2D-P12-M02：references/generation-segment-planning.md；生成段、时间域及容量规划。
- N2D-P12-M03：references/reference-asset-mapping.md；参考职责、逻辑槽及素材接线。
- N2D-P12-M04：references/storyboard-previsualization.md；按需预演提示词编译。
- N2D-P12-M05：references/video-prompt-template.md；唯一七段式正文与自然语言转译。
- N2D-P12-M06：references/segment-continuity-and-editing.md；跨段状态、运镜组合、剪辑转场。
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

## 产物归档与跨阶段任务管理

本节只规定P12产物管理、共享登记和任务交接，不改变上方任何专业创作方法、七段式正文或模型能力配置。

### 阶段自主归档

P12自行决定本项目实际视频提示词/生成段及素材计划的目录、文件命名和分批组织。优先沿用项目已采用的P12路径；不得依赖P0固定目录，不递归扫描猜测旧产物，也不得为共享索引复制七段式正文或另建生成段台账。

现有专业主源按实际任务登记：
- `reference_plan`：归属 `N2D-P12-T02`，包含本批次素材映射及逻辑槽/表示/职责/状态等实际计划信息。
- `generation_segments`：归属 `N2D-P12-T03`，包含生成段记录、P11镜头/相位映射、时间轴、边界状态、七段式正文及显式来源引用。

每个登记源必须有稳定 `artifact_id`、revision、实际相对项目根路径、`owner_phase=P12`、准确 `owner_task`、workline及range。记录ID由源文件内 `N2D-RECORD` 锚点稳定标识。修改内容必须提升revision；仅移动路径时保持artifact_id和内容版本不变。

### 共享登记与精确查询

使用现有共享生产索引登记实际存在的P12源，不另建第二份可编辑manifest。登记命令示例：

```bash
python scripts/n2d.py workflow artifact-register --config <项目配置> --artifact-id A-P12-REFERENCE-<批次> --owner-phase P12 --owner-task N2D-P12-T02 --path <实际素材计划文件> --revision r1 --kind reference_plan --workline <工作线> --range <批次>
python scripts/n2d.py workflow artifact-register --config <项目配置> --artifact-id A-P12-SEGMENTS-<批次> --owner-phase P12 --owner-task N2D-P12-T03 --path <实际生成段文件> --revision r1 --kind generation_segments --workline <工作线> --range <批次>
```

查询生成段或素材计划时，必须明确项目配置、workline和单一range/batch；不得用跨批次全量结果代替当前任务范围。P12视频编译和video-check也必须传入与提示词scope一致的 `--range`。

```bash
python scripts/n2d.py project query --config <项目配置> --workline <工作线> --range <批次> --kind generation_segment
python scripts/n2d.py project query --config <项目配置> --workline <工作线> --range <批次> --kind reference_plan
python scripts/n2d.py compile video --input <生成段请求> --config <项目配置> --workline <工作线> --range <批次>
```

P10/P11引用使用canonical Ref，必须包含项目、workline、range、artifact_id、record_id（适用时）、revision及可用的SHA256。P10全局资产可引用其真实登记的 `range=all`；P11故事板和P12素材计划必须匹配当前生成批次或明确登记为全范围共享。不得仅凭文件存在推断引用有效。 若故事板图像/预演产物实际作为视频生成参考素材，必须在P12素材计划中登记实际使用的面板/图像版本、用途及精确引用；仅存在故事板不代表P12已经使用。

### 上游问题回退与原任务恢复

按专业事实源路由，不在P12用视频提示词文字掩盖上游设计问题：
- 静态人物造型/服饰、场景固定结构、道具及静态特效问题：回P10对应资产任务（人物通常为 `N2D-P10-T03`；场景/道具按实际对象调用 `N2D-P10-T04`）。
- 动作、表演、站位、空间关系、摄影机运动、镜头表现或故事板面板问题：回P11对应任务（空间动作 `N2D-P11-T02`、摄影镜头 `N2D-P11-T03`、分镜故事板 `N2D-P11-T04`）。
- 生成段拆分、时间轴、素材接线、七段式措辞及段间连续性问题：留在P12对应任务。

挂起P12任务时，保存原任务锚点、workline/range、原因、回退任务、恢复条件和精确恢复位置；并通过 `--recovery-context` 记录结构化问题归属、修改目标、范围限制、来源Ref、受影响记录及复核范围。示例：

```bash
python scripts/n2d.py workflow suspend --config <项目配置> --task N2D-P12-T03 --by-task N2D-P10-T03 --workline <工作线> --range <批次> --reason <具体问题> --resume-condition <上游审查及归档条件> --resume-locator <原文件/生成段/镜头/正文位置> --recovery-context '{"issue_phase":"P10","issue_description":"人物服饰资产错误","change_target":"修订对应资产","scope_limit":"仅复核引用该资产的生成段","source_refs":[{"artifact_id":"A-P10-...","record_id":"...","revision":"r1"}],"updated_refs":[{"artifact_id":"A-P10-...","record_id":"...","revision":"r2"}],"affected_record_ids":["SEG-..."],"recheck_scope":"受影响生成段","upstream_review":"P10专业审查通过"}'
```

上游产物完成归档并通过所属阶段专业审查后，使用项目影响查询确定真实受影响的P12生成段，只复核必要范围，再按恢复条件调用 `workflow resume`。不得默认重做整批；恢复后保留原任务及挂起历史。

### 故事板保护与阶段交付

仅调整P12生成段、时间轴或模型表达，不得自动修改P11镜头或故事板。若判断故事板可能需要更新，先向用户说明涉及面板、当前版本、P12是否已实际引用及下游影响，并等待明确授权。未获确认时保留原验收版本；可独立继续的P12工作继续，受阻部分挂起。

P12-T05交付报告必须列明实际输入及版本、生成段和素材计划的路径/ID/revision、批次覆盖、P10/P11引用版本、模型注册标识、专业审查、未决事项、回退/恢复记录及P13/P14接口。所有P12任务完成并准备好真实产物后，使用现有 `phase-submit` 提交报告和P12产物Ref；阶段状态进入 `awaiting_user_confirmation`。只有用户明确验收后才执行 `phase-confirm`。不得自动进入P13/P14。

## 交付原则

普通场景简洁，复杂空间、群像、动作、术法及跨段风险按需详细。不要为展示模型能力堆叠镜头运动、VFX、背景动态或参考素材。模型上限不是创作目标。未实际生成/测量的内容不得称为生成成功、媒体验收通过或实测时长。
