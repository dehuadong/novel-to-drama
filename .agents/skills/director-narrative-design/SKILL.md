---
name: director-narrative-design
description: 从导演角度解读获准剧本，设计、诊断、获授权修订及独立审查叙事视角与聚焦、观众知情与悬念、戏剧行动和节拍、观众情绪与张力、叙事时空、视觉母题、类型媒介及VO/OS叙事信息；适用于整剧、单集、场次或局部导演叙事问题，不改剧本事实，不承担整场分镜协调、摄影机位、表演、调度、剪辑实现、动作机制、资产或生成提示词编译。
---

# N2D-ENTRY-P11-DIR｜P11 导演叙事专业技能


本技能是 横向独立专业入口，负责叙事表达决策与专业审查。用户直接指定获准剧本、单集、场次、节拍或局部叙事问题时可独立启动，不要求先完成纵向整场任务或取得剧本开发交接。整场分镜协调、最终镜头取舍和主产物验收仍归 storyboard-development。用户明确指定的正式剧本、`visual-asset-prompt-design` 静态资产以及其他 专业事实源只读引用。

**自然语言局部修订入口。** 用户以结果或感受描述问题时，先按 `storyboard-director/references/p11-horizontal-routing.md#N2D-P11-HORIZONTAL-ROUTING` 从当前状态和已登记产物定位对象、版本及修改层，再选上面的任务；不凭孤立词定专业。只读诊断不写回；只改表达不改变批准事实；修改本专业责任源须明确授权，只复核实际受影响下游。对象或授权不足时只问能分流的问题，不向用户索要内部编号；责任不在本专业时说明依据并转对应技能。 “整场情绪不够/悬念没建立”先核叙事信息、节拍、观众张力与可见表演、镜头、声音各自负责的事；不代替 ACT/CAM/EDIT/`audio-editing-design` 写方案。

## N2D-P11-DIR-T01｜任务入口

### 导演叙事设计

从获准文本及已有场次输入出发建立导演读本、场次作用和实际触发的叙事意图。明确观众应该认识或感受什么、何时取得关键证据及什么暂不揭示；比较真正存在的表达取舍，输出可回指原文的叙事目的、必留证据、约束、待裁定项和下游交接要求。不代替完整逐镜稿、分镜主产物及其他专业责任源。设计目标范围依委托决定，可是全剧、单集、场次或局部。

### N2D-P11-DIR-T02｜导演叙事诊断与授权修订

按实际源版本、原批准叙事意图及场/节拍定位，判断首个问题源：剧本事实、叙事决策、人物/空间/摄影/剪辑等专业实现、声音或版本依赖。纯诊断只读，报告可定位症状、证据、影响、最小修订方案和责任方；证明存在缺口而非只以偏好评价。只有用户明确授权修订，才在现有 `storyboard-development` 源中变更 DIR 责任范围；其他责任源由对应专业获准修订，核对真实影响及原判据后复验并恢复原任务。正式剧本事实变更交用户裁定，不擅自修改。

### N2D-P11-DIR-T03｜导演叙事独立专业审查

对实际交付、已确认输入/版本、已有叙事约定和授权范围逐项核对剧本忠实、观众知情、聚焦连续、节拍因果、张力、时空、视觉修辞、类型策略、适用声部及职责边界。区分确认缺陷、待核实问题与可选择优化；纯审查只读，不替代整场综合验收，不把文本检查、资源装配或状态关闭当作真实媒体/观众效果或用户验收。

## 专业资源与必读条件

三种任务都必须完整读取 `references/script-interpretation.md#N2D-P11-DIR-M01` 和 `references/narrative-review-and-cases.md#N2D-P11-DIR-M10`。 三种任务还必须完整读取 `references/output-templates-and-artifact-mapping.md#N2D-P11-DIR-OUTPUT-TEMPLATES`，按任务权限选用模板并遵守既有 `storyboard-development` storyboard artifact 的正式落盘、版本引用和下游消费契约；不得另建平行文件或 Schema。以下条件须根据当前获准文本、目标范围、现有源稿、专业判据逐项确认。先从实际工作对象判定全部八个布尔键，明确 true/false；不得将未知条件省略、猜成 false 或以空 context 启动。多个条件可同时成立，出现新事实须补齐条件、重新装配后再执行。

| 工作对象或触发条件 | 条件键及必读方法 |
|---|---|
| 叙述来源、主客观聚焦、视角切换或认知归属 | perspective=true，`references/narrative-perspective.md#N2D-P11-DIR-M02`，同时完整读 `director-narrative-design/references/audience-information-and-suspense.md#N2D-P11-DIR-M03` |
| 观众/人物知情差、悬念、惊奇、误导、信息释放或泄漏 | audience_information=true，`references/audience-information-and-suspense.md#N2D-P11-DIR-M03`，同时完整读 `director-narrative-design/references/narrative-perspective.md#N2D-P11-DIR-M02` |
| 全剧/单集读本的场次任务、目标障碍策略、戏剧行动或实质变化点 | dramatic_beats=true，`references/dramatic-action-and-beats.md#N2D-P11-DIR-M04`；节拍中的信息变化同时设 audience_information=true |
| 跨场/整集情绪与张力、等待、压力、释放或余韵 | audience_tension=true，`references/audience-emotion-and-tension.md#N2D-P11-DIR-M05`，同时完整读 `director-narrative-design/references/dramatic-action-and-beats.md#N2D-P11-DIR-M04`；信息差驱动时再设 audience_information=true |
| 叙述时序、压缩延展、省略、回忆、预叙、平行叙事或画外空间关系 | narrative_time_space=true，`references/narrative-time-and-space.md#N2D-P11-DIR-M06`；涉及知情/聚焦变化时同时触发相应条件 |
| 可见物证、环境/道具叙事、视觉母题、隐喻、重复变奏、对照或留白 | visual_rhetoric=true，`references/visual-narrative-and-rhetoric.md#N2D-P11-DIR-M07`；存在泄漏/揭示问题时同时设 audience_information=true |
| 类型承诺、媒介策略、跨集/全片叙事尺度，或全剧导演读本 | genre_medium=true，`references/genre-and-medium-strategy.md#N2D-P11-DIR-M08`；全剧读本同时设 dramatic_beats=true；实际涉及张力、时空或信息时分别触发 |
| 存在或者检查 VO、OS、画外对白、声画反差与叙述声部 | vo_os=true，`references/vo-os-narrative-information.md#N2D-P11-DIR-M09`，同时完整读 `director-narrative-design/references/narrative-perspective.md#N2D-P11-DIR-M02` 及 `director-narrative-design/references/audience-information-and-suspense.md#N2D-P11-DIR-M03` |
| `cross_professional_review=true`：跨专业转交、任何授权修订/影响分析或复验 | 完整读取 `storyboard-development/references/professional-review-contract.md#N2D-P11-PROFESSIONAL-REVIEW-CONTRACT` |
| `upstream_recovery=true`：跨阶段/跨任务回退并恢复原任务 | 完整读取 `storyboard-development/references/professional-review-contract.md#N2D-P11-PROFESSIONAL-REVIEW-CONTRACT` |
| T02 diagnosis / T03 review | 完整读取 `storyboard-development/references/professional-review-contract.md#N2D-P11-PROFESSIONAL-REVIEW-EVIDENCE`（`n2d-p11-professional-review-evidence`）；T02 revision 不登记为独立诊断证据 |

机械资源装配将直接依赖一并返回（聚焦/信息互为必读组合，观众张力随戏剧节拍方法，VO/OS 随聚焦及信息方法）。上述键表示实际问题是否触发；伴随读取不要求伪造额外用户意图。除这些固定伴随方法外，需要其他条件的具体事实必须如实标记，未知时先核对材料/用户决定。不得把另一个包的条件复制给 DIR。仅核对摄影焦点、运镜、表演细节、空间或剪辑技术而不改变叙事意图时应按对象调用实际责任技能，不启动 DIR。

示例：
- 全剧导演读本：确认 dramatic_beats、genre_medium 为 true；其他键根据逐场实际问题确认，而非全选或全 false。
- 审查主观视角跳变并怀疑提前泄漏：perspective 与 audience_information 为 true；核对实际时空转换才触发 narrative_time_space。
- 仅审查现有独白是否复述：vo_os 为 true，装配聚焦、信息和声部方法；没有其他事实不强制完整重做场节拍或情绪张力。
- 单纯叙事张力缺乏起伏：audience_tension 为 true，随节拍；如由不对称知识驱动必须再触发 audience_information。

## 实例登记、输入和交接

正式执行前必须完整读取 `storyboard-director/references/production-workflow-anchors.md#N2D-P11-HORIZONTAL-CALL-CONTRACT`，按照现行任务实例 start/checkpoint/pause/repair/resume/complete 与 recover 使用 production-state.json；装配任务/资源本身不创建执行实例。只有实际跨专业转交、跨责任源修订/影响分析或上游恢复时才装配 `professional-review-contract`；分别使用 `cross_professional_review=true` 与 `upstream_recovery=true`。T02 diagnosis/T03 review 另须登记独立 `professional_review` evidence；T02 revision 不冒充只读审查。保护正在执行的原任务、版本、范围及返回条件；不得接管既有专项 `shot-prompt-design` 恢复、另建状态源或把专业关闭等同 `storyboard-development` accepted。

- 核对正式只读剧本实际路径、revision 与 SHA-256、workline、范围、场/节拍位置、既有批准的叙事意图、相关 `visual-asset-prompt-design` 静态资产及实际产物版本；直接消费剧本必须按现有 `storyboard-development` 消费引用契约登记真实版本，不从文件名猜测。
- 将导演叙事结论定位在现有 `storyboard-development` 场次/节拍源及既有审查交付，区分事实、导演阐释、推断和待裁定，明确观众信息、体验目的、证据与不应改变项。不要另建导演分析台账、主分镜或新 Schema。
- 表演由 acting-performance-design、真实空间由 scene-blocking-design、摄影可见性由 cinematography-design、镜头组接由 editing-and-transition-design 负责；复杂动作与超自然事实由对应机制专业负责。引用其既有结论，确需改变时交实际责任方且核对授权。`shot-prompt-design` 技术分段/提示词与 `audio-editing-design` 声音落实不属 DIR。
- 不强制配镜、节拍/镜长/情绪评分/镜数比例、平台钩子和 VO 字数；不新增未获准事件、台词、人物动机、世界事实或资产。真实媒体与用户验收未验证时分别报告实际范围。
