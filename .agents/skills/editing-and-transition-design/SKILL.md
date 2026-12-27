---
name: editing-and-transition-design
description: 依据获准剧本与导演节拍初建剪辑方案，结合已有镜稿和状态事实设计、诊断与审查镜头组接、切点权限、叙事省略、节奏、转场、跨场/跨段连续性及声画剪辑接口；不负责摄影机运动本身、改变P11世界状态、生成段编译或后期声音制作。
---

# N2D-ENTRY-P11-EDIT｜P11 剪辑与转场专业技能

已建档的制作任务开工及交接前必读 `storyboard-director/references/production-cli.md#N2D-TASK-DELIVERY-AUDIT`。先按实际条件估算与列应交对象，登记后逐项核实；缺项回补后回原任务复验。


本技能是横向独立专业入口，不是新的纵向阶段。用户可直接指定镜头顺序、切点、转场、节奏、连续性、生成段边界或声画剪辑问题进入；不要求先完成`storyboard-development`整场五项任务。剪辑专业方法可跨`storyboard-development`/`shot-prompt-design`/`audio-editing-design`/`ai-production-prompt-development`提供剪辑判断，但不因此接管这些阶段的交付职责。执行任一剪辑任务前必须完整读取 `storyboard-director/references/production-workflow-anchors.md#N2D-P11-HORIZONTAL-CALL-CONTRACT` 并登记横向任务实例；资源装配不等于任务执行。

**自然语言局部修订入口。** 用户以结果或感受描述问题时，先按 `storyboard-director/references/p11-horizontal-routing.md#N2D-P11-HORIZONTAL-ROUTING` 从当前状态和已登记产物定位对象、版本及修改层，再选对应任务；不凭孤立词定专业。只读诊断不写回；只改表达不改变批准事实；修改本专业责任源须明确授权，只复核实际受影响下游。对象或授权不足时只问能分流的问题，不向用户索要内部编号；责任不在本专业时说明依据并转对应技能。 “转场突兀/节奏太拖”先核切点授权、相邻镜与段边界和声音意图；生成段边界或声桥不自动成为画面切点。

## N2D-P11-EDIT-T01｜任务入口

### 剪辑与转场设计

依据导演意图确定连续性策略、切点许可、镜头组接、节奏、省略、转场和声画关系。初建标明候选，正式采用须符合切点许可与连续意图。

### N2D-P11-EDIT-T02｜剪辑诊断与授权修订

定位切接、方向、视点、动作阶段、状态继承、节奏或声画关系中的具体故障，提出最小修复。 纯诊断不写回；修订只在授权范围内定位最早责任源并复验原问题。

### N2D-P11-EDIT-T03｜剪辑专业审查

审查镜序、切点合法性、连续性证据、转场功能、对白保护、段界交接及专业职责边界。 分开报告机械检查、专业判断、真实媒体验证及待裁定事项。

## 独立任务装配契约

设计、诊改与独审均须完整读取 `references/core.md#N2D-P11-EDIT-M01`、`references/editing-templates-and-review.md#N2D-P11-EDIT-M06`、`storyboard-development/references/director-decision-and-beats.md#N2D-P11-M01`、`storyboard-development/references/director-decision-and-beats.md#N2D-P11-TPL-BEAT`、`storyboard-development/references/storyboard-and-state-templates.md#N2D-P11-TPL-SHOT`、`storyboard-development/references/storyboard-and-state-templates.md#N2D-P11-M07`、`storyboard-development/references/storyboard-and-state-templates.md#N2D-P11-TPL-STATE` 和 `storyboard-development/references/world-state-contract.md#N2D-P11-WORLD-STATE-CONTRACT`。诊改与独审另读 `storyboard-development/references/storyboard-and-state-templates.md#N2D-P11-M09` 的严重度约定及 `storyboard-development/references/professional-review-contract.md#N2D-P11-PROFESSIONAL-REVIEW-EVIDENCE`。授权修订不登记为独立诊断证据。

按实际对象逐项判断，条件可叠加。发现新条件须补读并重新装配。借读其他专业方法不自动执行其任务。

| 装配条件 | 成立依据及必须装配资源 |
|---|---|
| shot_assembly | 镜序、相邻镜、节奏曲线、叙事省略、蒙太奇、动作与反应组接，`references/shot-assembly-and-rhythm.md#N2D-P11-EDIT-M02` |
| transition_design | 转场设计、替换、诊断、风格审查或普通硬切基础选型，`references/transition-library.md#N2D-P11-EDIT-M03`；涉及镜对取舍同时启用 shot_assembly |
| continuity_boundary | 跨镜、跨场、跨集、跨生成段、隐藏缝、段界重排或状态继承，`references/continuity-and-boundaries.md#N2D-P11-EDIT-M04` |
| audiovisual_editing | J/L切、声桥、对白、反应声、音乐、静默或声画诊改，`references/audiovisual-editing.md#N2D-P11-EDIT-M05` |
| camera_geometry | 机位、轴线、视点与投影问题，`cinematography-design/references/camera-geometry-and-axis.md#N2D-P11-CAM-M02` |
| camera_movement | 运镜及动势组接，`cinematography-design/references/camera-movement.md#N2D-P11-CAM-M04` |
| spatial_layout | 真实路径、位置及空间连续问题，`scene-blocking-design/references/spatial-layout-and-paths.md#N2D-P11-BLOCK-M02`、`scene-blocking-design/references/spatial-continuity-and-review.md#N2D-P11-BLOCK-M06` |
| spatial_reconstruction | 越轴、穿框、升降或横越遮挡转场，`cinematography-design/references/camera-geometry-and-axis.md#N2D-P11-CAM-M02`、`cinematography-design/references/camera-movement.md#N2D-P11-CAM-M04`、`scene-blocking-design/references/spatial-layout-and-paths.md#N2D-P11-BLOCK-M02`、`scene-blocking-design/references/spatial-continuity-and-review.md#N2D-P11-BLOCK-M06` |
| prop_interaction | 道具操作、交接与承托，`scene-blocking-design/references/prop-interaction-and-state.md#N2D-P11-BLOCK-M05` |
| acting_dialogue | 表演、对白、听戏与接收反应，`acting-performance-design/references/core.md#N2D-P11-ACT-M01`、`acting-performance-design/references/dialogue-and-reaction.md#N2D-P11-ACT-M03` |
| acting_emotion | 具体情绪与行为程式，`acting-performance-design/references/core.md#N2D-P11-ACT-M01`、`acting-performance-design/references/emotion-and-choreography.md#N2D-P11-ACT-M04` |
| segment_audio | 段内同步声音或跨段对白切片，`references/audiovisual-editing.md#N2D-P11-EDIT-M05`、`shot-prompt-design/references/audio-and-dialogue-sync.md#N2D-P12-M07`、`shot-prompt-design/references/audio-and-dialogue-sync.md#N2D-P12-TPL-SOUND` |
| music_cue | 独立音乐、Cue、音乐入出与静默，`references/audiovisual-editing.md#N2D-P11-EDIT-M05`、`shot-prompt-design/references/audio-and-dialogue-sync.md#N2D-P12-M07`、`audio-editing-design/references/voice-sound-music-editing.md#N2D-P13-M03` |
| post_audio | 后期声桥、独立声音剪辑及混音，`references/audiovisual-editing.md#N2D-P11-EDIT-M05`、`audio-editing-design/references/voice-sound-music-editing.md#N2D-P13-M04`、`audio-editing-design/SKILL.md#N2D-P13-T04`（读取其交接契约，不自动执行） |
| storyboard_previsualization | 实际面板或相位映射，`storyboard-development/references/storyboard-and-previs.md#N2D-P11-M08`、`storyboard-development/references/storyboard-and-previs.md#N2D-P11-TPL-PANEL` |
| white_block | 复杂空间确需白模方法，`visual-asset-prompt-design/references/asset-sheets-and-isometric-blocking.md#N2D-P10-M08`、`visual-asset-prompt-design/references/asset-image-layout-and-purity.md#N2D-P10-TPL-WHITE-BLOCK` |
| director_review | 整场审查或局部返工，`storyboard-development/references/storyboard-and-state-templates.md#N2D-P11-M09` |
| cross_professional_review | 跨专业转交、任何授权修订/影响分析或复验，`storyboard-development/references/professional-review-contract.md#N2D-P11-PROFESSIONAL-REVIEW-CONTRACT` |
| upstream_recovery | 跨阶段回退或恢复，`storyboard-development/references/professional-review-contract.md#N2D-P11-PROFESSIONAL-REVIEW-CONTRACT`；横向实例/恢复规则沿用基础必读契约 |

普通硬切按基础转场选型，无声音关系时不新增声画方案。涉及专项动作时，按已确定的表现机制选用 `realistic-combat-design/SKILL.md#N2D-ENTRY-P11-REAL`、`martial-combat-design/SKILL.md#N2D-ENTRY-P11-MARTIAL` 或 `fantasy-combat-design/SKILL.md#N2D-ENTRY-P11-FANTASY`，完整读取适用方法。剪辑不能代替动作判据。

## 输入、输出与职责边界

初建无镜稿时，以获准剧本位置、导演意图、节拍和已知事实提出策略、组接建议与切点候选。不得虚构正式镜号、时码、既有许可或生成段映射。

已有镜对设计、诊断、修订及独审核对授权范围、同版源稿与修订号、状态事件和声音事实。涉及已生成的段计划时核对实际镜头与相位映射，缺证时标明待核。独审须有独立证据。输出使用既有`storyboard-development`剪辑/镜头源稿及交接接口，不新建剪辑版世界状态账，也不将`shot-prompt-design`生成段等同于剪辑镜头或切点。

- 纯诊断/审查只提交证据、候选处理和影响，不写回。
- 授权修订只修改剪辑责任源；涉及上游事实先回其专业责任方，使用既有版本与 `project affected` 追踪受影响成果，复验后恢复原任务。
- 摄影机在镜内如何运动由摄影专业判断；人物实际站位/路径由场面调度专业判断；动作和表演事实归对应专业；世界状态由分镜专业维护；生成段、时间域和模型编译归`shot-prompt-design`；配音、音效、音乐及混音制作归`audio-editing-design`。
- 段界本身不授权剪切、省略、动作重置或状态重置；隐藏切和模拟连续必须有可核验依据。
- 未有实际媒体时，只报告文字镜序、切点逻辑、引用映射和设计意图，不宣称成片剪辑或声画效果已验证。

不得为凑镜数、节奏或转场种类强制切镜；保留有意长镜、静默、留白和合法省略。
