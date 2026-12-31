---
name: storyboard-director
description: 统筹用户授权剧本的 P10—P14 制作提示词开发。适用于只读剧本接入、独立初始化、阶段调度、七个横向专业直达、局部修订、跨阶段恢复、质检与交付验收协调。
---

# N2D-ENTRY-STORYBOARD-DIRECTOR｜导演分镜提示词总控（storyboard-director）

已建档的制作任务开工及交接前必读 `references/production-cli.md#N2D-TASK-DELIVERY-AUDIT`。先按实际条件估算与列应交对象，登记后逐项核实。写交付稿和复验时必读 references/p0-production-contract.md#N2D-PRODUCTION-DELIVERY-CONTRACT 的制作产物文档头，按本次装配逐条核实责任任务、方法章节和使用位置。缺项回补后回原任务复验。

## 唯一职责边界

`storyboard-director` 独立管理制作项目的身份、范围、授权和状态。按阶段路由组织专业协作、跨阶段恢复、独立机械总审与交付。由用户决定是否签收。

用户可直接交来合集、分集、多文件、混合材料中的成稿、消息、已选定稿或独立交付稿。只读用户指定的正文，核对来源位置、版本及适用范围。正式对白以同版原文为准，不自行改写。

## 启动与恢复

首次接手、建项或调整制作范围时执行 P0-B。已存在制作项目先用 recover 核配置、状态和有效决定，再读指定剧本及登记的同版产物。只问仍影响本次执行的缺项。正式视觉设计前必须按 references/p0-production-contract.md 核验用户确认与范围。

P0-B 的契约、JSON Schema 和状态 Schema 分别位于：
- `references/p0-production-contract.md`
- `references/production-project.schema.json`
- `references/production-state.schema.json`

独立机械入口为 `scripts/production.py`，命令见 `references/production-cli.md`。配置、状态及任务和资源注册表由本技能持有。

## N2D-ENTRY-P0B｜P0-B：制作项目独立初始化

### N2D-P0B-T01：确认制作项目身份与剧本输入

先读 references/p0-production-contract.md 的剧本输入契约。逐段区分成稿与素材，评估表演、动作、状态、重音、场次因果及可制作性。已有同版同域决定直接引用，否则先给建议和取舍，等用户选择。按用户指定的项目、剧本位置、修订和范围登记只读输入，实读后核摘要。外部剧本标明只读，不推断版本。已有明确集目时从授权原文逐集核对范围与稳定单元号。

### N2D-P0B-T02：确认制作范围、规格与授权

新建由 init 固定 production_spec.planning_contract 为 director_segments_v1。恢复先按登记版本分流，旧决定仅供原稿只读复核。director_segments_v1 下，P11 文字分镜后按场交导演人工预演，专项仅到 P11 再问。P12 生产板与终稿预演为默认交付。P0-B 不问三板、专项、预算或模型，不代填决定。保留项目、剧本、画幅、表现、风格与场景方案确认。以下两板选择和到期点只适用旧契约。

旧契约启用分镜时分别推荐两板。生产板按全场源镜与相位推导应交格，逐场核剧情格。按镜头在真实生成段中的出现关系组板，默认逐段对照同版投喂终稿做人工预演。

逐集复用同项目、工作线和版本的 storyboard_artifact 决定。无有效选择留 NEEDS_DECISION 和 open_questions，允许无关建档。沉默或“继续”不表示关闭。旧 false 只免生产板。明确关闭两板才在同一 value 记 storyboard_artifact:false 和 final_previs:false。单板改选、专项及例外按授权逐段核，撤回或换版重核。

director_segments_v1 按场交导演人工预演，整单元只读复核后由 storyboard-development/SKILL.md#N2D-P11-T06 选界。P12 按冻结段逐段适配。以下立项模型估段只沿用旧契约。

立项第三节依公共交付契约估段数下界，时长未知写原因。另算字符批次，登记段缝策略、范围和约束。第五节列两板、剧情格和逐格消费到期点，第六节列检查，第七节留续跑位置。

核阶段、工作线和授权。成片画幅（9:16、16:9 或自定）和表现形式（默认展示真人写实，另有二维、三维、混合）两项均须用户明确选择。继承有效决定，未答留待决，不写默认值。沿用执行路径，不问平台、时长或模型。不把风格设为建项必答项。登记已确认来源，缺时由 `visual-asset-prompt-design` 盘点后推荐并取得用户确认。

场景单独决定，不改变画幅或两板。先读 `visual-asset-prompt-design/references/scene-prop-vfx-assets.md#N2D-P10-M04`，按剧本说明普通单景、五视图与站位分离、实景轴测融合的用途。沿用有效选择并保留原话。序号、已有图片、询问或“继续”不足以改选。未决只暂停相关选图。

在 decisions 记 scene_scheme。全片写回立项规格，scope 从 project 到 workline，局部须成对指定 scene_id 和 geometry_revision。换版重核。每个空间版本只选 single、separate、fused 之一，明确委托才记 delegated 并依空间事实说明取舍。纯白模用 separate，融合不默认追加白模，不因槽位不足改选。缺授权或同域冲突只问影响生产的差异。

### N2D-P0B-T03：规划制作目录与初始文件

按 references/p0-production-contract.md#N2D-PRODUCTION-DELIVERY-CONTRACT 规划目录与配对文件。在确认的制作根预览 production-project.json、production-state.json，按获准集目规划交付目录与独立集档，展示已有决定、待决与授权边界。

### N2D-P0B-T04：核对剧本输入与制作成果

核剧本版本、只读权限、已有成果及决定适用域。不扫描项目目录猜测替代剧本。仅在用户指定比较稿时核对原文变化和实际引用。发生变化时重做预览。改稿另由用户独立委托，制作不自行启动改稿，不以目标时长推定改词权。复核同号跨线及跨集变体的生效位置。

### N2D-P0B-T05：独立初始化交付

按 references/production-cli.md 的初始化命令先 dry-run，用户确认同一 preview-id 后才显式 apply。交付配置、状态、输入、目录和下一入口。仅授权建档可保留待决。恢复按 readiness 补缺后返回原任务，不重问有效决定。

获准开工时必须按 references/p0-production-contract.md#N2D-PRODUCTION-DELIVERY-CONTRACT 核集目，按 references/production-cli.md 的分集建档步骤运行 scripts/audit_contract.py --init。回读全片立项包和总索引，按工作线与授权名册确定范围。未制作单元不建空表，有实际任务、计划或实物时追查对应依据，未核项保留，回原任务。

恢复时先按工作线与单元确认任务依据。未切换沿用旧登记，已切换按制作状态关联原证据。查阅不触发切换，切换须单独获准。开工按本次实际装配计量，超额先重排任务。恢复、阶段收口、单集或全片验收及指定导出时，不用历史执行预算判定成品。另读 `references/production-cli.md` 的「独立总审、跨集复验和离线交付」。按授权集序核同版实物与跨集承接，回补复验后返回原定位。未指定导出时原位交付。

## P10—P14 阶段路由

按请求对象、目的及交付权限分流。给这一场分段或重排导演段，交 storyboard-development/SKILL.md#N2D-P11-T06；给已定段适配视频模型，交 shot-prompt-design/SKILL.md#N2D-P12-T01 核用户确认。只看这一招的动作预演，交 storyboard-development/SKILL.md#N2D-P11-T04，仅选所指动作；只诊断招式受力则按横向专业直达。混合请求先补缺失的镜相位、专项与整场复核，再定导演段，最后按已确认模型逐段组板。只读请求不触发重编。

| 阶段 | 专业技能/责任方 | 入口 | 主要交付 |
|---|---|---|---|
| P10 | `visual-asset-prompt-design` | `N2D-ENTRY-P10` | 风格、人物身份、场景、道具及静态特效供分镜和视频引用 |
| P11 | `storyboard-development`（唯一整场协调）+ `director-narrative-design`（横向叙事专业） | `N2D-ENTRY-P11` / `N2D-ENTRY-P11-DIR` | 整合专业成果，交付节拍、源镜、表演、切点、连续状态、续接许可、新版人工预演与导演生成段，旧版按决定交生产板 |
| P12 | `shot-prompt-design` | `N2D-ENTRY-P12` | 按冻结段与续接许可排执行区间、生产故事板、模型时间轴、素材接线和段内同步对白与声音，交视频提示词及终稿人工预演 |
| P13 | `audio-editing-design` | `N2D-ENTRY-P13` | 固定声线与声音身份供分镜和视频提前使用，按实际段设计后期配音、环境、拟音、音乐、声桥和混音 |
| P14 | `ai-production-prompt-development` | `N2D-ENTRY-P14` | 只做覆盖、连续性、展开、冲突和交付审查，复核九项依据和六节交付，提交候选结论 |

### 按请求选择入口

普通咨询凭所给材料直达专业，不要求建项或登记。整场取舍和跨镜整合交 `storyboard-development`。明确的专业请求直接调用完整技能名，锚点只定位，不替代技能调用。先采用已有成果，仅为独立缺口另行委托。

正式项目先查当前状态、最近交付与同版产物，定位对象和范围，区分新建、阶段执行、局部修订、诊断审查与恢复。结果描述或混合请求按 `references/p11-horizontal-routing.md#N2D-P11-HORIZONTAL-ROUTING` 判修改层和责任方。只查原因不改源，只改表达留在原产物，改事实须核授权。仅在歧义影响归属或授权时澄清，不要求内部编号。

共享同版事实，正式横向委托按单个活动实例执行。容量不足先由 `shot-prompt-design` 重排，涉及源镜或发声窗口回分镜。登记错误核实际记录。涉及上游设计错误的局部修订先修专业事实源，由获准的责任方更新实际版本、验收状态和依赖，只复验受影响下游，回原任务及位置。

交付前按 `storyboard-development/SKILL.md#N2D-P11-T04` 的「交付范围先确认」复核已有决定及依据。只装配获准范围，未决不得默认 `storyboard_artifact=false` 跳过，不另设选择稿。

## 状态与验收

正式项目实际执行专业任务时，按 [横向调用契约](references/production-workflow-anchors.md#N2D-P11-HORIZONTAL-CALL-CONTRACT) 核现有实例、许可、证据及恢复。同次委托已读全且上下文仍可用的同版公共契约直接复用。独立执行、跨会话、条件或版本变化时重核，缺什么补读什么。

制作配置和状态分别使用 `production-project.json`、`production-state.json`，Schema 见本技能 references。阶段状态采用 `pending`、`in_progress`、`blocked`、`ready_for_review`、`accepted`；内容审查状态独立记录。机械检查不等于专业内容审查或用户验收。

制作工作线只交付文字提示词、参考素材规划和必要的提示词展开稿；不声称实际生成图像、视频或音频。模型参数只采用用户确认或已核实的能力资料，未确认字段留空，不得以旧 CLI 能力推断实际平台能力。

## 禁止事项

- 项目初始化、配置、状态及资源装配仅使用本技能定义的契约与机械入口。
- 不修改用户指定的只读剧本输入。
- 不将 `ai-production-prompt-development` 误称为总控。
