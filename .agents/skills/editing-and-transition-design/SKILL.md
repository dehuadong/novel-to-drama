---
name: editing-and-transition-design
description: 基于获准导演节拍、镜头源稿和既有状态事实设计、诊断与审查镜头组接、切点权限、叙事省略、节奏、转场、跨场/跨段连续性及声画剪辑接口；不负责摄影机运动本身、改变P11世界状态、生成段编译或后期声音制作。
---

# P11 剪辑与转场专业技能

<!-- N2D-ENTRY-P11-EDIT -->

本技能是纵向 P11 下的横向独立专业入口，不是新的纵向阶段。用户可直接指定镜头顺序、切点、转场、节奏、连续性、生成段边界或声画剪辑问题进入；不要求先完成P11整场T01—T05。剪辑专业方法可跨P11/P12/P13/P14提供剪辑判断，但不因此接管这些阶段的交付职责。

## 任务入口

- **设计｜`N2D-P11-EDIT-T01`**：依据导演意图确定连续性策略、切点许可、镜头组接、节奏、省略、转场和声画关系。
- **诊改｜`N2D-P11-EDIT-T02`**：定位切接、方向、视点、动作阶段、状态继承、节奏或声画关系中的具体故障，提出最小修复。
- **审查｜`N2D-P11-EDIT-T03`**：审查镜序、切点合法性、连续性证据、转场功能、对白保护、段界交接及专业职责边界。

## 专业资源与强制阅读

以下路径相对本技能目录。所有剪辑任务必须读取核心与交付审查资源；对象触发时必须完整读取对应方法。

| 专业对象/任务条件 | 必须完整读取 |
|---|---|
| 任何剪辑设计、诊断、授权修订、审查或复验 | `references/core.md`（`N2D-P11-EDIT-M01`）及 `references/editing-templates-and-review.md`（`N2D-P11-EDIT-M06`） |
| 镜头排序、相邻镜衔接、节奏曲线、动作/反应组接、叙事省略或蒙太奇 | `references/shot-assembly-and-rhythm.md`（`N2D-P11-EDIT-M02`）及当前获准镜头源稿 |
| 转场设计、替换、诊断或风格审查 | `references/transition-library.md`（`N2D-P11-EDIT-M03`）；涉及相邻镜取舍时同时读取 N2D-P11-EDIT-M02 |
| 跨镜、跨场、跨集、跨生成段、隐藏缝、段界重排或状态继承 | `references/continuity-and-boundaries.md`（`N2D-P11-EDIT-M04`）、`N2D-P11-M07`、`../shot-prompt-design/references/generation-segment-planning.md`（`N2D-P12-M02`）、`../shot-prompt-design/references/segment-continuity-and-editing.md`（`N2D-P12-M06`）及实际边界映射 |
| J-cut、L-cut、声桥、对白/反应声剪辑、静默点、音乐入出或声画诊改 | `references/audiovisual-editing.md`（`N2D-P11-EDIT-M05`）；只调整画面硬切且无声音关系时，不新增声音方案 |
| 涉及动态实体、人物/道具状态及跨镜事实 | `../storyboard-development/references/shared/world-state-contract.md`、`N2D-P11-M07`、`N2D-P11-TPL-STATE`和实际状态源 |
| 涉及真实空间/机位、动作机制或表演事实 | 分别调用 `../scene-blocking-design/SKILL.md`、`../cinematography-design/SKILL.md`、`../realistic-combat-design/SKILL.md`、`../martial-combat-design/SKILL.md`、`../fantasy-combat-design/SKILL.md` 或 `../acting-performance-design/SKILL.md` 对应完整方法；剪辑不代替其专业判据 |
| 跨专业审查、授权、影响分析和原任务恢复 | `../storyboard-development/references/shared/professional-review-contract.md`；跨阶段回退另读总控 `../ancient-text-to-drama/references/workflow-anchors.md` 的回退与变更传播章节 |

## 输入、输出与职责边界

输入核对获准剧本与导演决定、镜头源稿及revision、镜/相位与实际生成段映射、有效状态事件、声音事实和本次授权。输出使用既有P11剪辑/镜头源稿及交接接口，不新建剪辑版世界状态账，也不将P12生成段等同于剪辑镜头或切点。

- 纯诊断/审查只提交证据、候选处理和影响，不写回。
- 授权修订只修改剪辑责任源；涉及上游事实先回其专业责任方，使用既有版本与 `project affected` 追踪受影响成果，复验后恢复原任务。
- 摄影机在镜内如何运动归CAM；人物实际站位/路径归BLOCK；动作和表演事实归对应专业；世界状态由 N2D-P11-M07 维护；生成段、时间域和模型编译归P12；配音、音效、音乐及混音制作归P13。
- 段界本身不授权剪切、省略、动作重置或状态重置；隐藏切和模拟连续必须有可核验依据。
- 未有实际媒体时，只报告文字镜序、切点逻辑、引用映射和设计意图，不宣称成片剪辑或声画效果已验证。

不得为凑镜数、节奏或转场种类强制切镜；保留有意长镜、静默、留白和合法省略。
