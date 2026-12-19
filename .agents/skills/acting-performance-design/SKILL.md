---
name: acting-performance-design
description: 为获准剧本中的角色设计可观察表演、身体事务、对白听戏、情绪递进与精细面部表现，并诊断、审查和修订既有表演设计；不负责摄影、群像空间、动作机制或剧本改写。
---

# N2D-ENTRY-P11-ACT｜P11 人物表演专业技能


本技能是 横向独立专业入口，可独立接收用户指定的剧本、场次、角色、节拍、镜头或表演问题。只处理人物表演责任范围；整场导演协调由 storyboard-development 负责。任何T01/T02/T03执行前必须完整读取 `storyboard-director/references/production-workflow-anchors.md#N2D-P11-HORIZONTAL-CALL-CONTRACT` 并登记横向任务实例；资源装配不等于任务执行。


**自然语言局部修订入口。** 用户以结果或感受描述问题时，先按 `storyboard-director/references/p11-horizontal-routing.md#N2D-P11-HORIZONTAL-ROUTING` 从当前状态和已登记产物定位对象、版本及修改层，再选上面的任务；不凭孤立词定专业。只读诊断不写回；只改表达不改变批准事实；修改本专业责任源须明确授权，只复核实际受影响下游。对象或授权不足时只问能分流的问题，不向用户索要内部编号；责任不在本专业时说明依据并转对应技能。 人物情绪或“没演出来”先分导演叙事与观众张力、人物可见表演、镜头可见性、`shot-prompt-design` 转译和 `audio-editing-design` 配音，不默认重做表演。

## N2D-P11-ACT-T01｜任务入口

### 人物表演设计

依据正式剧本、人物设定、`visual-asset-prompt-design`角色资产及现有`storyboard-development`产物，设计角色目标、行为策略、身体事务、对白、听者反应、情绪和镜头可见表演。不得改写剧本事实，不建立平行表演台账。

### N2D-P11-ACT-T02｜既有表演诊断与授权修订

定位症状、证据、候选原因、影响及最小修订建议。纯诊断不写回；只有获得明确修订授权后，才修改ACT责任源，并按既有版本依赖复验。

### N2D-P11-ACT-T03｜人物表演专业审查

按ACT专业判据检查角色一致性、表演因果、台词原文、听戏时序、情绪余态及面部动作可见性。区分已确认缺陷、待核实疑点和优化建议；文本审查不冒充真实媒体验证。

## 专业资源与强制阅读

以下路径相对本技能目录。任何任务先读取核心方法 `acting-performance-design/references/core.md#N2D-P11-ACT-M01` 和交付/审查契约 `acting-performance-design/references/templates-and-review.md#N2D-P11-ACT-M06`；其余资源按条件触发，触发后必须完整读取。

| 条件 | 必读资源 |
|---|---|
| 所有设计、诊断、修订、审查 | `references/core.md#N2D-P11-ACT-M01`、`references/templates-and-review.md#N2D-P11-ACT-M06` |
| `character_profile=true`：重复角色档案、身体事务、步态或跨场行为漂移 | `references/character-performance.md#N2D-P11-ACT-M02` |
| `dialogue_or_listening=true`：对白、说话人/听者、重音、停顿或长台词 | `references/dialogue-and-reaction.md#N2D-P11-ACT-M03` 及正式剧本原文 |
| `emotional_arc_or_choreography=true`：重大情绪转折、克制隐忍、连续舞蹈/演武/仪式 | `references/emotion-and-choreography.md#N2D-P11-ACT-M04` |
| `facs_detail=true`：明确要求FACS/AU/微表情，或关键精细面部表现 | `references/facs-and-micro-expression.md#N2D-P11-ACT-M05` |
| `au_dictionary_lookup=true`：AU形态不确定、易混AU或用户要求完整字典 | `references/facs-au-dictionary.md`；由 `au_dictionary_lookup=true` 独立触发，不因普通FACS任务自动加载 |
| `emotion_recipe_lookup=true`：需要选择具体情绪配方 | `references/facs-emotion-recipes.md`；由 `emotion_recipe_lookup=true` 独立触发，配方仅为候选 |
| `world_state=true`：位置、姿态、持物、伤损或动态状态 | `storyboard-development/references/world-state-contract.md#N2D-P11-WORLD-STATE-CONTRACT` 及 N2D-P11-M07、N2D-P11-TPL-STATE 和实际状态源 |
| `cross_professional_review=true`：跨专业转交、任何授权修订/影响分析或复验 | `storyboard-development/references/professional-review-contract.md#N2D-P11-PROFESSIONAL-REVIEW-CONTRACT` |
| `upstream_recovery=true`：跨阶段/跨任务回退、恢复原任务 | `storyboard-development/references/professional-review-contract.md#N2D-P11-PROFESSIONAL-REVIEW-CONTRACT` |
| `crowd_behavior=true`：表演设计涉及群像反应、旁听或背景行为 | `scene-blocking-design/references/crowd-behavior-direction.md#N2D-P11-BLOCK-M04` |
| `camera_focus=true`：表演可见性依赖焦点/景深选择 | `cinematography-design/references/optics-and-focus.md#N2D-P11-CAM-M03` |
| `camera_movement=true`：表演行为依赖镜内摄影运动 | `cinematography-design/references/camera-movement.md#N2D-P11-CAM-M04` |
| T02 diagnosis / T03 review | `storyboard-development/references/professional-review-contract.md#N2D-P11-PROFESSIONAL-REVIEW-EVIDENCE`（`n2d-p11-professional-review-evidence`）；T02 revision 不登记为独立诊断证据 |
| `beat_template=true` / `action_template=true` / `shot_template=true` / `state_template=true` / `space_template=true`：本任务实际使用对应模板时，读取 storyboard-development 中的唯一正本；动作记录引用 ``storyboard-development/references/combat-construction-and-load.md#N2D-P11-TPL-ACTION`` | storyboard-development 中对应模板正本 |

T02 以 `diagnosis` 模式只读诊断、T03 以 `review` 模式审查时，须读取 `n2d-p11-professional-review-evidence` 并登记独立 `professional_review` artifact；T02 以 `revision` 模式授权修订时不登记为独立诊断证据。条件装配只加载实际触发的专业资源；资源读取不等于执行该专业任务。

## 输入、输出与协作契约

输入核对获准剧本及revision、场/节拍/镜定位、角色ID与`visual-asset-prompt-design`资产版本、既有表演源稿、入口状态、镜头可见条件及本次授权。正式剧本、`visual-asset-prompt-design`资产、N2D-P11-M07动态状态源分别维护事件/对白、静态身份、动态事实；ACT方法由本技能维护。

输出写入既有`storyboard-development`场/节拍/镜头源稿及其模板，不建立平行表演台账。内部目标分析、AU编号和诊断信息不复制进`shot-prompt-design`投喂正文。

跨专业问题只向责任方提交必要证据和需求：剧本事实回剧本责任方；静态身份/造型回`visual-asset-prompt-design`；动态状态回 N2D-P11-M07；空间/群像回 BLOCK；摄影可见性回 CAM；切点/组接回 EDIT；动作机制回 REAL、MARTIAL 或 FANTASY；叙事意图由 DIR 提供专业判断、N2D-P11-M01整场协调。声音身份与制作沿用`visual-asset-prompt-design`/`audio-editing-design`事实及职责。

纯诊断不写回；建议不构成授权。只有明确授权才修改ACT责任源，并按专业评审契约执行影响分析、复验和原任务恢复。没有真实媒体时，只报告文本、结构和设计逻辑检查，不宣称面部、运动、口型或声音效果已验证。
