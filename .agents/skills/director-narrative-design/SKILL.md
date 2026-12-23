---
name: director-narrative-design
description: 从导演角度解读获准剧本，设计、诊断、获授权修订及独立审查叙事视角与聚焦、观众知情与悬念、戏剧行动和节拍、观众情绪与张力、叙事时空、视觉母题、类型媒介及 VO/OS 叙事信息。适用于全剧、单集、场次或局部，不改剧本事实，不承担整场协调、表演、摄影、调度、剪辑实现、动作机制、资产或提示词编译。
---

# N2D-ENTRY-P11-DIR｜导演叙事

已建档的制作任务开工及交接前必读 `storyboard-director/references/production-cli.md#N2D-TASK-DELIVERY-AUDIT`。先按实际条件估算与列应交对象，登记后逐项核实；缺项回补后回原任务复验。

横向独立专业入口。用户指定获准剧本和范围即可启动，无须先完成整场任务或取得剧本开发交接。剧本、资产和其他专业源只读。整场分镜协调、最终镜头取舍和主产物验收交 `storyboard-development`。

**自然语言局部修订入口。** 按 `storyboard-director/references/p11-horizontal-routing.md#N2D-P11-HORIZONTAL-ROUTING` 从工作线状态与登记产物核对象、版本及修改层，再区分设计、求诊、改稿或独审。只读诊断不写回。对象或授权不足时只问影响分流的问题，不索要内部编号。责任不在本专业时说明依据并转交。比如“情绪不够”先查观众是否理解风险，再查人物反应能否看见，不凭关键词配镜或加戏。

## N2D-P11-DIR-T01｜导演叙事设计

从获准文本建立读本，定位场次作用，无镜号按原文定位。比较实际取舍，将观众目标、必留证据及出现时机、暂不揭示项和待裁定项交 `storyboard-development`，按授权写回所属场稿叙事段。

## N2D-P11-DIR-T02｜导演叙事诊断与授权修订

对照实际版本、原意图与场或节拍查首因。诊断只读，独立登记症状、证据、影响、责任和最小建议。仅经用户明确授权才改原场稿获准叙事段，须核协作、影响，按原判据复验并恢复原任务。其他源交责任方，剧本事实变更交用户裁定。

## N2D-P11-DIR-T03｜导演叙事独立专业审查

只读核对版本、授权、约定与交付。按原判据查忠实度、聚焦与知情、节拍因果、张力、时空、修辞、类型、声部和职责。独立登记缺陷、优化建议与未验证项，交 `storyboard-development` 汇总，不替代整场验收。

## 专业资源与必读条件

三类任务均须完整读取 `references/script-interpretation.md#N2D-P11-DIR-M01`、`references/narrative-review-and-cases.md#N2D-P11-DIR-M10`、`references/output-templates-and-artifact-mapping.md#N2D-P11-DIR-OUTPUT-TEMPLATES`。按模板区分正式分镜、独立校验与只读证据。

先据文本、范围、源稿和判据逐项给八键赋 true 或 false。可同时触发，未知先补查，禁止用空上下文或全假避读。触发即完整读取对应方法。固定随读不改变事实判断，新证据出现须重判并重新装配。

|触发条件|条件键与方法|
|---|---|
|叙述来源、主客观聚焦、视角转换或认知归属|perspective=true，`references/narrative-perspective.md#N2D-P11-DIR-M02`|
|观众与人物知情、悬念、惊奇、误导、揭示或泄漏|audience_information=true，`references/audience-information-and-suspense.md#N2D-P11-DIR-M03`|
|全剧或单集读本、场次功能、目标障碍策略、戏剧行动或实质变化|dramatic_beats=true，`references/dramatic-action-and-beats.md#N2D-P11-DIR-M04`|
|局部或跨场的观众张力、等待、压力、释放或余韵|audience_tension=true，`references/audience-emotion-and-tension.md#N2D-P11-DIR-M05`，必随读戏剧行动|
|时序、压缩延展、省略、回忆、预叙、平行叙事或画外空间|narrative_time_space=true，`references/narrative-time-and-space.md#N2D-P11-DIR-M06`|
|物证、环境与道具叙事、母题、隐喻、变奏、对照或留白|visual_rhetoric=true，`references/visual-narrative-and-rhetoric.md#N2D-P11-DIR-M07`|
|类型承诺、媒介策略、跨集或全片尺度、全剧读本|genre_medium=true，`references/genre-and-medium-strategy.md#N2D-P11-DIR-M08`，全剧读本还须开启戏剧行动|
|存在或检查 VO、OS、画外对白、声画反差或叙述声部|vo_os=true，`references/vo-os-narrative-information.md#N2D-P11-DIR-M09`|

聚焦与观众信息任一触发均联读两者，声部也必随读两者。仅查独白复述不强开节拍或张力。节拍改变知情、信息差驱动张力或母题泄漏时另设 audience_information=true，仅查载体不推定泄漏。回忆等引起聚焦或知情变化时分别开启相应条件。

另判两个协作条件，任一成立必读 `storyboard-development/references/professional-review-contract.md#N2D-P11-PROFESSIONAL-REVIEW-CONTRACT`。

- 专业转交、任何授权修订（含本专业自修）、影响分析或复验设 `cross_professional_review=true`。
- 跨阶段或跨任务回退续接设 `upstream_recovery=true`。
- 只读诊断和独审必读 `storyboard-development/references/professional-review-contract.md#N2D-P11-PROFESSIONAL-REVIEW-EVIDENCE`，独立登记 `professional_review`。单纯独审不自动触发协作。授权修订不作只读登记。

## 实例与交接

执行前必读 `storyboard-director/references/production-workflow-anchors.md#N2D-P11-HORIZONTAL-CALL-CONTRACT`。装配不创建实例。按 production-state.json 使用 start/checkpoint/pause/repair/resume/complete 与 recover，保留原工作线、对象、范围、位置、版本、完成边界和返回条件。不得另建状态或接管 `shot-prompt-design` 专项恢复。

核剧本路径、revision、SHA-256、批准意图、相关 `visual-asset-prompt-design` 资产和源稿版本。正式直接消费登记真实引用。结论回所属场与节拍，区分事实、阐释、推断及待裁定项，不另建台账。修订后重新装配，查实际依赖与相邻连续性，复验后回原实例。

仅问实现时直接调用责任技能。人物反应交 `acting-performance-design`，站位路径交 `scene-blocking-design`，摄影可见性交 `cinematography-design`，组接交 `editing-and-transition-design`，声音落实交 `audio-editing-design`，生成段和提示词交 `shot-prompt-design`。动作机制由对应专业核实。

不增未获准事件、对白、动机、世界事实或资产。不强定镜数、时长、评分、平台钩子或旁白字数。专业完成、真实媒体验证、观众实测和用户验收分别报告。
