---
name: scene-blocking-design
description: 依据获准剧本、P10固定空间与资产及P11有效状态，设计和诊改人物站位、路径、出入口、空间层级、关系权力几何、群像行为、关键道具交互与跨镜连续性，并执行调度专业审查；不负责摄影投影、表演细节或动作机制。
---

# P11 场面调度专业技能

<!-- N2D-ENTRY-P11-BLOCK -->

本技能是纵向 P11 下的横向独立专业入口，不是新的纵向阶段。用户可直接要求调整人物站位、走位、空间关系、群像、道具交接或跨镜连续性；不要求先完成P11整场T01—T05。整场导演意图由P11导演协调，本技能负责获准行为在真实空间中的可执行性与关系表达。

## 任务入口

- **设计｜`N2D-P11-BLOCK-T01`**：建立空间基准、人物入口位置与朝向，组织路径、关系几何、群像事务、道具交互和逐镜空间增量。
- **诊改｜`N2D-P11-BLOCK-T02`**：诊断路径不可达、站位漂移、关系轴线混乱、群像行为失真、道具承托/交接不成立或状态连续性断裂。
- **审查｜`N2D-P11-BLOCK-T03`**：依据空间、信息可达性、实体实例、前后态、路径与继承证据审查调度设计。

## 专业资源与强制阅读

以下路径相对本技能目录。任何调度任务必须完整读取核心方法；具体问题触发对应专业方法。涉及状态的任务不得只凭单镜画面推断。

| 专业对象/任务条件 | 必须完整读取 |
|---|---|
| 任何调度设计、诊断、授权修订或审查 | `references/core.md`（`N2D-P11-BLOCK-M01`）及 `references/blocking-templates-and-review.md`（`N2D-P11-BLOCK-M07`） |
| 空间布局、初始站位、路径、出入口、遮挡、层级或可达性 | `references/spatial-layout-and-paths.md`（`N2D-P11-BLOCK-M02`） |
| 权力、亲疏、压迫、控制、对峙、逃避或关系空间化 | `references/power-geometry-and-relationships.md`（`N2D-P11-BLOCK-M03`） |
| 多人互动、对话群像、旁听/围观、背景事务、群众反应或群体路径 | `references/crowd/crowd-behavior-direction.md`（`N2D-P11-BLOCK-M04`） |
| 关键道具拾取、放置、递交、换手、持有、穿戴、承托、损毁或实例连续性 | `references/prop-interaction-and-state.md`（`N2D-P11-BLOCK-M05`） |
| 跨镜/跨场空间连续性、站位漂移修订、P12空间反馈或跨段交接 | `references/spatial-continuity-and-review.md`（`N2D-P11-BLOCK-M06`）及实际场镜/状态源 |
| 涉及人物、道具、场景实例动态变化 | `../storyboard-development/references/shared/world-state-contract.md`、`N2D-P11-M07`、`N2D-P11-TPL-STATE`、`N2D-P11-TPL-SPACE`和实际状态源 |
| 固定空间/白模、多层多区或明确要求轴测调度输入 | `../visual-asset-prompt-design/references/asset-sheets-and-isometric-blocking.md`（`N2D-P10-M08`）及唯一白模模板 `N2D-P10-TPL-WHITE-BLOCK` |
| 机位侧、画框左右、过肩、轴线或摄影可见性 | 调用 `../cinematography-design/SKILL.md` 及其摄影几何方法；先复原真实站位再判断投影 |
| 跨专业返修、影响分析和原任务恢复 | `../storyboard-development/references/shared/professional-review-contract.md` |

## 输入、输出与职责边界

输入核对正式剧本、导演场/节拍目标、P10人物/场景/道具资产版本及固定结构、画幅、P11有效入口状态与实际镜头源稿。输出沿用既有场/节拍/镜头、空间、状态事件和模板，不另建人物账、道具账、空间账或群像账。

- 纯诊断/审查只报告事实证据、分歧、影响与建议，不写回。
- 授权修订只修改调度责任源；正式动态状态由N2D-P11-M07维护，专业建议不得直接成为状态事实。使用 `project affected` 分析实际依赖，按原判据复验并恢复原任务。
- 静态拓扑、资产身份、材质错误回P10；表演行为回ACT；摄影机位/画框可见性回CAM；剪辑切点回EDIT；动作机制/结果回REAL/MARTIAL/FANTASY；剧本事件不明确时提交用户裁定。
- 复杂空间辅助图仅在文字不足、真实空间复杂或用户明确要求时调用，不强制白模或图像生成。
- 没有真实媒体时，只能验证文字路径、空间关系、状态引用和逻辑，不能声称实拍/生成连续性已验证。

不得为构图便利移动世界实体，不得把画外误判为离场，不得因镜头或生成段边界重置状态，也不得把调度说明转成现实伤害操作教程。
