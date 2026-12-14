---
name: acting-performance-design
description: 为获准剧本中的角色设计可观察表演、身体事务、对白听戏、情绪递进与精细面部表现，并诊断、审查和修订既有表演设计；适用于角色表演、反应、台词承载、跨镜表演连续性及表演问题回退，不负责摄影机位、群像空间分配、动作机制或剧本改写。
---

# P11 人物表演专业技能

<!-- N2D-ENTRY-P11-ACT -->

本技能是纵向 P11 下的横向独立专业入口，不是新的纵向阶段。用户可直接指定剧本、场次、角色、节拍、镜头或表演问题进入本技能；不要求先完成 P11 整场 T01—T05。整场导演意图由 P11 导演协调入口维护，本技能只处理人物表演责任范围。

## 任务入口

<!-- N2D-P11-ACT-T01 -->
### 人物表演设计

依据正式剧本、人物设定、P10角色资产和P11现有场/节拍/镜头，设计角色目标、战术、节拍、身体事务、对白、听者反应、情绪及镜头可见表演。保持人物动机、事件、关系和台词事实不变；只输出ACT责任范围内的表演设计，并引用现有P11产物，不建立平行表演台账。

<!-- N2D-P11-ACT-T02 -->
### 既有表演诊断与授权修订

定位既有表演中的具体症状，区分事实错误、表演逻辑问题、行为呈现问题、连续性问题和跨专业问题。纯诊断只提交症状、证据、候选原因、影响与最小修订建议，不写回；只有获得明确修订授权后，才修改ACT责任源，并按既有版本依赖和原任务复验流程闭环。

<!-- N2D-P11-ACT-T03 -->
### 人物表演专业审查

按ACT专业判据检查角色一致性、表演因果、台词原文、听戏时序、情绪余态、面部动作可见性及职责边界。区分已确认缺陷、待核实疑点和优化建议；纯审查不写回，不以文本审查冒充真实媒体效果验证。

## 专业资源与强制阅读

以下路径相对本技能目录。任务开始先完整读取核心方法；触发条件成立时，必须完整读取对应资源，不得以摘要或未说明条件的跳读代替。

| 专业对象/任务条件 | 必须完整读取 |
|---|---|
| 任何表演设计、诊断、修订或审查 | `references/core.md`；交付、诊改、审查及复验另必读 `references/templates-and-review.md`（`N2D-P11-ACT-M06`） |
| 重复角色稳定表演档案、身体事务、步态或跨场行为漂移 | `references/character-performance.md`（`N2D-P11-ACT-M02`） |
| 存在对白、说话人/听者、重音、停顿、抢话或长台词承载 | `references/dialogue-and-reaction.md`（`N2D-P11-ACT-M03`）及正式剧本原文 |
| 重大情绪转折、克制隐忍、心理冲击、连续舞蹈/演武/仪式性程式动作 | `references/emotion-and-choreography.md`（`N2D-P11-ACT-M04`） |
| 用户明确要求FACS/AU/微表情，或特写/大特写中的精细面部表现、口是心非、关键细微情绪、表情稳定性问题 | `references/facs-and-micro-expression.md`（`N2D-P11-ACT-M05`）；由 `facs_detail=true` 独立触发，不为普通文戏强制制作AU表 |
| AU形态/定义不确定、易混AU需要核对，或用户明确要求查阅完整AU字典 | `references/facs-au-dictionary.md`（`N2D-P11-ACT-AU-DICTIONARY`）；将 `au_dictionary_lookup=true` 传入ACT任务，独立装配完整AU字典；不得因 `facs_detail=true` 自动加载，也不得将其设为普通FACS任务的强制资源 |
| 需要比较/选择具体情绪表演候选配方，或用户明确要求查阅A—E情绪配方库 | `references/facs-emotion-recipes.md`（`N2D-P11-ACT-EMOTION-RECIPES`）；将 `emotion_recipe_lookup=true` 传入ACT任务，独立装配配方库；配方仅为候选，AU形态须回查AU字典；不得因 `facs_detail=true` 或 `au_dictionary_lookup=true` 自动加载 |
| 涉及位置、姿态、持物、伤损、实例或跨镜动态状态 | `.agents/skills/storyboard-development/references/world-state-contract.md#N2D-P11-WORLD-STATE-CONTRACT`、其中指定的 `N2D-P11-M07`、`N2D-P11-TPL-STATE`、实际状态源及相关P10资产 |
| 涉及两个及以上专业责任方、跨专业返修、影响分析或原任务恢复 | `.agents/skills/storyboard-development/references/professional-review-contract.md#N2D-P11-PROFESSIONAL-REVIEW-CONTRACT` |
| 需要填写节拍、动作、镜头或状态模板 | `.agents/skills/storyboard-development/references/director-decision-and-beats.md#N2D-P11-M01`、`.agents/skills/storyboard-development/references/combat-construction-and-load.md#N2D-P11-COMBAT-CONSTRUCTION-AND-LOAD`、`.agents/skills/storyboard-development/references/combat-construction-and-load.md#N2D-P11-TPL-ACTION` 中对应模板正本；通用动作记录使用其中 N2D-P11-TPL-ACTION |

## 输入、输出与职责边界

输入必须核对获准剧本及revision、精确场/节拍/镜定位、角色稳定ID与P10资产版本、既有表演源稿、P11入口状态、实际镜头景别/角度/遮挡及本次授权。正式剧本是事件、人物关系和对白事实源；P10是身份、外观及静态资产事实源；N2D-P11-M07/N2D-P11-TPL-STATE是动态状态事实源；ACT模块是表演方法事实源。

输出写入既有P11场/节拍/镜头源稿及其已有模板，不建立平行表演台账。内部目标、战术分析、AU编号、诊断代码和模板不复制进P12投喂正文；P12只转译已批准的可见行为。

- 纯诊断/审查只提交症状、证据、原因判断、影响和建议，不写回。
- 只有明确授权修订才修改ACT责任源；使用既有版本与 `project affected` 分析实际影响，复验后恢复原任务位置。
- 剧本事件、人物关系或对白需要改变时退回剧本责任方；静态身份/服饰错误回P10；空间站位/群像分配回 `scene-blocking-design`；摄影可见性回 `cinematography-design`；切点回 `editing-and-transition-design`；动作机制回 `realistic-combat-design`、`martial-combat-design` 或 `fantasy-combat-design`；声音身份与制作回P13。
- 未取得真实媒体时，只能报告文本、结构和设计逻辑检查，不宣称面部、运动、口型或声音效果已验证。

不得为制造戏剧性虚构人物动机、前史、伤病、台词或情绪结果；不得将FACS用于现实人物心理判断，也不得将虚构表演转成现实伤害操作教程。
