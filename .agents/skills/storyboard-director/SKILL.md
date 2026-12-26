---
name: storyboard-director
description: 统筹用户已授权剧本的 P10—P14 AI影视制作提示词开发，包括视觉资产、导演分镜、八个P11横向专业包（含DIR导演叙事）、镜头/生成段提示词、声音剪辑及最终覆盖审查验收。适用于制作项目独立初始化、直接接收外部只读剧本、阶段路由、局部修订、制作域跨专业回退与验收协调。
---

# N2D-ENTRY-STORYBOARD-DIRECTOR｜导演分镜提示词总控（storyboard-director）

首次缺导演入口或回填影响已回传稿时按 `references/production-cli.md#N2D-FIRST-ENTRY` 办理受限调度并恢复原任务。交接内逐项执行 `references/production-workflow-anchors.md#N2D-P11-HORIZONTAL-CALL-CONTRACT`，只返回已按同版场稿复验的入口。

核分集与全片回传依据时必读 `references/production-cli.md#P10-AUDIT-READ-SCOPE`。

已建档的制作任务开工及交接前必读 `references/production-cli.md#N2D-TASK-DELIVERY-AUDIT`。先按实际条件估算与列应交对象，登记后逐项核实。写交付稿和复验时必读 references/p0-production-contract.md#N2D-PRODUCTION-DELIVERY-CONTRACT 的制作产物文档头，按本次装配逐条核实责任任务、方法章节和使用位置。缺项回补后回原任务复验。


## 唯一职责边界

本技能是 `visual-asset-prompt-design`—`ai-production-prompt-development` 制作提示词开发的独立总控入口，负责本项目初始化、专业技能协调、状态管理与成果验收。

- `visual-asset-prompt-design`：`visual-asset-prompt-design`
- `storyboard-development`：`storyboard-development` 是唯一整场导演协调主体；并按任务事实调用八个横向专业技能：`acting-performance-design`、`cinematography-design`、`scene-blocking-design`、`editing-and-transition-design`、`realistic-combat-design`、`martial-combat-design`、`fantasy-combat-design`、`director-narrative-design`。
- `shot-prompt-design`：`shot-prompt-design`
- `audio-editing-design`：`audio-editing-design`
- `ai-production-prompt-development`：`ai-production-prompt-development`（阶段验收技能，不是总控）。

用户明确指定的剧本文件作为只读制作输入，可以是仓库内文件或外部文件。输入必须明确路径、版本及适用范围。

## 启动与恢复

已登记盘点正文路径无效时，必须先读 references/production-cli.md#N2D-INVENTORY-PATH-REPAIR，按权限先预检再决定能否只修复定位。

首次接手、建项或调整制作范围时执行 P0-B。已存在制作项目先用 recover 核配置、状态和有效决定，再读指定剧本及登记的同版产物。只问仍影响本次执行的缺项。正式视觉设计前必须按 references/p0-production-contract.md 核验用户确认与范围。

P0-B 的契约、JSON Schema 和状态 Schema 分别位于：
- `references/p0-production-contract.md`
- `references/production-project.schema.json`
- `references/production-state.schema.json`

独立机械入口为 `scripts/production.py`，使用方法见 `references/production-cli.md`。配置、状态和任务/资源注册表由本技能持有。初始化默认 dry-run，用户确认后显式 apply。`visual-asset-prompt-design`—`ai-production-prompt-development` 通过规范阶段技能入口及独立制作 CLI 执行。

## N2D-ENTRY-P0B｜P0-B：制作项目独立初始化


### N2D-P0B-T01：确认制作项目身份与剧本输入

按 references/p0-production-contract.md#N2D-PRODUCTION-DELIVERY-CONTRACT 先定位授权原句。按用户指定的项目、剧本路径、修订和范围登记只读输入，实读后核摘要。外部剧本标明只读，不推断版本。已有明确集目时从授权原文逐集核对范围与稳定单元号。

### N2D-P0B-T02：确认制作范围、规格与授权

启用分镜先定两板。取同项目、工作线和版本的 storyboard_artifact 决定，说明每段生产板供编写、每段终稿预演供人工反查，推荐启用。无有效选择保留 NEEDS_DECISION 和 open_questions，允许无关建档，禁止把沉默或“继续”记作关闭。已确认则逐集引用同一决定。按 storyboard-development/references/storyboard-and-previs.md#N2D-P11-BOARD-SCOPE 登记开关、专项与例外。未定段不填假镜号，技术性错录按 references/production-cli.md 的初始化与状态命令回原凭据修正。立项第三节按已知时长除以模型上限向上取整，仅给段数下界，未知写原因。另算字符批次。登记段缝策略、适用范围及已有约束。第五节列两板、逐场剧情格与逐格消费的到期点，第六节列检查，第七节留续跑位置。

确认启用阶段、工作线及授权。分别确认成片画幅（9:16、16:9 或自定）和视觉表现形式（默认展示真人写实，另有二维、三维、混合）。两项均须用户明确选择；已有有效决定直接继承。只答画幅、沉默、题材或授权全流程都不能代选。未答留待决，不写默认值。建项不问发布平台、时长或模型。继承既定执行路径。不把风格设为建项必答项；已有确认风格登记来源，否则交 P10-T02 推荐并由用户确认。

场景方案单独确认。先读 visual-asset-prompt-design/references/scene-prop-vfx-assets.md#N2D-P10-M04，对照剧本说明普通单景、五视图与站位分离、实景轴测融合分别解决什么。沿用有明确含义的有效选择，保留用户原话。选择序号、已有图片、询问可行性或“继续”不足以改选。全片决定写回立项规格，局部决定只覆盖获准的工作线、场景与几何版本。未决只暂停相关选图，先做不受影响的资产。

在现有 decisions 记 key=scene_scheme，value 为 single、separate、fused 或明确委托的 delegated。scope 从 project 到 workline，再到 scene_id 与 geometry_revision，局部两项成对填写。换版重核。明确要求纯白模时选 separate。委托时按空间事实记录取舍，未获授权或同范围决定冲突时只问影响生产的差异。场景方案不改变成片画幅或故事板决定。

### N2D-P0B-T03：规划制作目录与初始文件

按 references/p0-production-contract.md#N2D-PRODUCTION-DELIVERY-CONTRACT 规划目录与配对文件。在确认的制作根预览 production-project.json、production-state.json，按获准集目规划交付目录与独立集档，展示已有决定、待决与授权边界。

### N2D-P0B-T04：核对剧本输入与制作成果

依 references/p0-production-contract.md#N2D-PRODUCTION-DELIVERY-CONTRACT 对照逐集原行、首末动作与跨集承接。核剧本版本、只读权限、已有成果及决定适用域。不扫描项目目录猜测替代剧本。发生变化时重做预览。复核同号跨线及跨集变体的生效位置。

### N2D-P0B-T05：独立初始化交付

先核范围预览，未定位不得开工。按 references/production-cli.md 的初始化命令核预览，用户确认后才 apply。交付配置、状态、输入、目录和下一入口。仅授权建档可保留待决。恢复按 readiness 补缺后返回原任务，不重问有效决定。

获准开工时必须按 references/p0-production-contract.md#N2D-PRODUCTION-DELIVERY-CONTRACT 核集目，按 references/production-cli.md 的分集建档步骤运行 scripts/audit_contract.py --init。首集也单独建档。回读七节立项包、集档及总索引，未核项保留，回原任务。

恢复、阶段收口、单集或全片验收及指定导出时，必读 references/production-cli.md#N2D-TASK-DELIVERY-AUDIT 的独立总审步骤。按授权集序核同版实物与跨集承接，回补复验后返回原定位。未指定导出时原位交付。

## P10—P14 阶段路由

| 阶段 | 专业技能/责任方 | 入口 | 主要交付 |
|---|---|---|---|
| P10 | `visual-asset-prompt-design` | `N2D-ENTRY-P10` | 视觉风格、人物/场景/道具/特效资产提示词 |
| P11 | `storyboard-development`（唯一整场协调）+ `director-narrative-design`（横向叙事专业） | `N2D-ENTRY-P11` / `N2D-ENTRY-P11-DIR` | 导演叙事依据、整场节拍、逐镜分镜、空间/世界状态及按范围确定的故事板 |
| P12 | `shot-prompt-design` | `N2D-ENTRY-P12` | 生成段、时间轴、参考素材接线和视频提示词 |
| P13 | `audio-editing-design` | `N2D-ENTRY-P13` | 配音、环境/动作声、音乐、声桥及剪辑设计 |
| P14 | `ai-production-prompt-development` | `N2D-ENTRY-P14` | 覆盖、连续性、引用展开、冲突审查与交付验收 |

### P11 八个横向专业技能路由

八个横向专业技能均属于 专业能力，不构成额外阶段。依据实际修改对象调用，不因当前阶段或任务熟悉程度省略必需的专业模块。

| 专业对象 | 技能 | 责任范围 |
|---|---|---|
| 人物表演 | `acting-performance-design` | 可见表演、动作反应、情绪行为和人物声音表现 |
| 摄影 | `cinematography-design` | 机位、构图、镜头光学、运动及视觉连续性 |
| 空间/群像调度 | `scene-blocking-design` | 空间拓扑、人物站位、路径、轴线和群体运动 |
| 剪辑/转场 | `editing-and-transition-design` | 镜间关系、切点、转场及节奏组织 |
| 写实动作 | `realistic-combat-design` | 写实动作因果、接触、反馈与战术可读性 |
| 武侠动作 | `martial-combat-design` | 武侠动作设计、武器/招式与动作节奏 |
| 玄幻动作 | `fantasy-combat-design` | 术法、特效动作机制、视觉反馈及规则连续性 |
| 导演叙事 | `director-narrative-design` | 导演剧本解读、叙事视角、观众信息与悬念、戏剧行动/节拍、观众情绪/张力、叙事时空、视觉修辞、类型媒介策略及 VO/OS 叙事功能 |

完整专业任务分流及授权执行必须读取 `references/p11-horizontal-routing.md#N2D-P11-HORIZONTAL-ROUTING` 与 `references/production-workflow-anchors.md#N2D-P11-HORIZONTAL-CALL-CONTRACT`。

### 路由执行规则

先依据当前状态、已有产物和最近交付定位用户指代的实际对象及版本，再判断其要求改变或判断的对象，不以“视角、情绪、节奏、镜头”等孤立关键词触发专业包。叙事焦点/观众知识/信息揭示/观众情绪张力/宏观叙事时间与空间/视觉母题含义/类型媒介叙事/VO-OS叙事功能归 DIR；摄影机观察位置、焦点、构图归 CAM；人物情绪与可见表演归 ACT；镜间组接和实际切点归 EDIT；真实空间站位与行动路径归 BLOCK；静态资产身份归 `visual-asset-prompt-design`；正式台词事实归用户明确指定的正式剧本及版本；声音实现归 `audio-editing-design`；生成段编译归 `shot-prompt-design`。混合问题按责任事实拆分，可并行路由并共享正式剧本定位。

1. 先判定任务是新建、完整阶段执行、局部修订、诊断审查、专业事实回退或既有成果恢复。
2. 只读取本制作项目配置、制作状态、用户授权剧本输入和本轮必要的上游资产/分镜成果。
3. 按事实源路由：`visual-asset-prompt-design`资产身份归`visual-asset-prompt-design`；导演节拍、空间、表演、摄影、动作及分镜状态归 `storyboard-development` 或对应横向技能；实际段界归 storyboard-development，模型时轴与视频提示词归`shot-prompt-design`；独立后期声音归`audio-editing-design`；`ai-production-prompt-development`只做覆盖、连续性、展开、冲突和交付审查。
4. 调用规范技能名并进入指定阶段入口；专业任务调用对应专业技能入口。锚点只定位，不替代技能调用。
5. 局部修订先修专业事实源，再依据真实引用关系复核受影响下游；不机械重跑整个制作阶段。
6. `ai-production-prompt-development`发现上游事实错误时，返回产生该事实的专业技能修正；`ai-production-prompt-development`不覆盖或重写上游专业决策。
7. 更新本制作状态中的实际产物版本、验收状态和受影响依赖。

**从结果描述定位修改层。** 用户以“故事板不对、情绪不够、镜头太平、光影没层次”等结果或感受提出问题或要求时，先读取当前制作状态和已有产物，确定指代的场、镜、相位、面板、生成段及版本，再判断是诊断、改表达还是改专业事实。只诊断或“先看看/为什么”只读；改表达留在该产物所属阶段，不改已批准的设计事实；改导演、摄影、表演、调度、剪辑、动作或状态事实才进入对应专业技能的授权修订。不能凭孤立词直接定专业，也不凭一句评价重做整场。能从状态或产物确定的对象、版本和未提及范围不重复问；对象或修改层歧义会影响专业或授权时，才问用户可识别的对象、范围、保留项，不要求内部编号。专业入口可直接受理，不要求先回总控。

开工时确定两板，进入分镜交付前再按 `storyboard-development/SKILL.md#N2D-P11-T04` 的「交付范围先确认」流程读取已有用户决定；无决定时推荐并等待确认，未决保留在现有 `open_questions`，不得默认 `storyboard_artifact=false` 跳过。确认后只装配所选范围，交付时核对决定依据；总控不另设选择稿。

## 状态与验收

`storyboard-development` 每次独立专业调用或整场协调中的专业执行前，必须执行 [横向调用契约](references/production-workflow-anchors.md#N2D-P11-HORIZONTAL-CALL-CONTRACT) 的实例登记、暂停、返修、复验和恢复规则；使用既有制作状态，不新增任务台账。

制作配置和状态分别使用 `production-project.json`、`production-state.json`，Schema 见本技能 references。阶段状态采用 `pending`、`in_progress`、`blocked`、`ready_for_review`、`accepted`；内容审查状态独立记录。机械检查不等于专业内容审查或用户验收。

`visual-asset-prompt-design`—`ai-production-prompt-development` 只交付文字提示词、参考素材规划和必要的提示词展开稿；不声称实际生成图像、视频或音频。模型参数只采用用户确认或已核实的能力资料，未确认字段留空，不得以旧 CLI 能力推断实际平台能力。

## 禁止事项

- 项目初始化、配置、状态及资源装配仅使用本技能定义的契约与机械入口。
- 不修改用户指定的只读剧本输入。
- 不将 `ai-production-prompt-development` 误称为总控。
