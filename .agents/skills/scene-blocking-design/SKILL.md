---
name: scene-blocking-design
description: 依据获准剧本、P10固定空间与资产及P11有效状态，设计和诊改人物站位、路径、出入口、空间层级、关系权力几何、群像行为、关键道具交互与跨镜连续性，并执行调度专业审查；不负责摄影投影、表演细节或动作机制。
---

# N2D-ENTRY-P11-BLOCK｜P11 场面调度专业技能


本技能是横向独立专业入口，不是新的纵向阶段。用户可直接要求调整人物站位、走位、空间关系、群像、道具交接或跨镜连续性；不要求先完成`storyboard-development`整场T01—T05。整场导演意图由 `storyboard-development` 整场导演协调，本技能负责获准行为在真实空间中的可执行性与关系表达。任何T01/T02/T03执行前必须完整读取 `storyboard-director/references/production-workflow-anchors.md#N2D-P11-HORIZONTAL-CALL-CONTRACT` 并登记横向任务实例；资源装配不等于任务执行。

**自然语言局部修订入口。** 用户以结果或感受描述问题时，先按 `storyboard-director/references/p11-horizontal-routing.md#N2D-P11-HORIZONTAL-ROUTING` 从当前状态和已登记产物定位对象、版本及修改层，再选上面的任务；不凭孤立词定专业。只读诊断不写回；只改表达不改变批准事实；修改本专业责任源须明确授权，只复核实际受影响下游。对象或授权不足时只问能分流的问题，不向用户索要内部编号；责任不在本专业时说明依据并转对应技能。 “站位奇怪/交接没接稳”先核 `visual-asset-prompt-design` 固定空间与道具、调度路径承托、表演动作与 CAM 投影，不把画框位置当世界位置。

先用 `resource n2d-p10-white-check` 读取 `visual-asset-prompt-design/references/asset-sheets-and-isometric-blocking.md#N2D-P10-WHITE-CHECK`，按 WB01—WB07 逐场筛查，再填 white_block。设计、诊断和审查均须核对，纯诊断和审查只报告缺项。

## N2D-P11-BLOCK-T01｜任务入口

### 场面调度设计

建立空间基准、人物入口位置与朝向，组织路径、关系几何、群像事务、道具交互和逐镜空间增量。 依据获准剧本、有效状态与导演任务，只输出调度责任范围的设计及正式模板所需信息。

### N2D-P11-BLOCK-T02｜调度诊断与授权修订

诊断路径不可达、站位漂移、关系轴线混乱、群像行为失真、道具承托/交接不成立或状态连续性断裂。 纯诊断不写回；明确授权后仅修改调度责任源，核对实际影响并复验原任务。

### N2D-P11-BLOCK-T03｜场面调度专业审查

依据空间、信息可达性、实体实例、前后态、路径与继承证据审查调度设计。 区分已确认缺陷、待核实疑点及优化建议，纯审查不写回，不以文字核验冒充真实媒体验证。

## 专业资源与强制阅读

以下路径相对本技能目录。任何调度任务必须完整读取核心方法；具体问题触发对应专业方法。涉及状态的任务不得只凭单镜画面推断。

| 专业对象/任务条件 | 必须完整读取 |
|---|---|
| 任何调度设计、诊断、授权修订或审查 | `references/core.md`（`N2D-P11-BLOCK-M01`）及 `references/blocking-templates-and-review.md`（`N2D-P11-BLOCK-M07`）；调度交付及连续性审查另必读 `references/spatial-continuity-and-review.md`（`N2D-P11-BLOCK-M06`） |
| 空间布局、初始站位、路径、出入口、遮挡、层级或可达性 | `references/spatial-layout-and-paths.md`（`N2D-P11-BLOCK-M02`） |
| 权力、亲疏、压迫、控制、对峙、逃避或关系空间化 | `references/power-geometry-and-relationships.md`（`N2D-P11-BLOCK-M03`） |
| 多人互动、对话群像、旁听/围观、背景事务、群众反应或群体路径 | `references/crowd-behavior-direction.md`（`N2D-P11-BLOCK-M04`） |
| 关键道具拾取、放置、递交、换手、持有、穿戴、承托、损毁或实例连续性 | `references/prop-interaction-and-state.md`（`N2D-P11-BLOCK-M05`） |
| 跨镜/跨场空间连续性、站位漂移修订、`shot-prompt-design`空间反馈或跨段交接 | `references/spatial-continuity-and-review.md`（`N2D-P11-BLOCK-M06`）及实际场镜/状态源 |
| 涉及人物、道具、场景实例动态变化 | `storyboard-development/references/world-state-contract.md#N2D-P11-WORLD-STATE-CONTRACT`、`N2D-P11-M07`、`N2D-P11-TPL-STATE`、`N2D-P11-TPL-SPACE`和实际状态源 |
| 白模筛查命中或独立空间辅助需要 | `visual-asset-prompt-design/references/asset-sheets-and-isometric-blocking.md#N2D-P10-M08`（`N2D-P10-M08`）及唯一白模模板 `N2D-P10-TPL-WHITE-BLOCK` |
| 机位侧、画框左右、过肩、轴线或摄影可见性 | 调用 `cinematography-design` 及其摄影几何方法；先复原真实站位再判断投影 |
| `cross_professional_review=true`：跨专业转交、任何授权修订/影响分析或复验 | `storyboard-development/references/professional-review-contract.md#N2D-P11-PROFESSIONAL-REVIEW-CONTRACT`（资源ID `n2d-p11-professional-review-contract`） |
| `upstream_recovery=true`：跨阶段/跨任务回退并恢复原任务位置 | `storyboard-development/references/professional-review-contract.md#N2D-P11-PROFESSIONAL-REVIEW-CONTRACT` |

## 独立任务资源装配与专业协作

三个独立任务均通过 ``scene-blocking-design/references/core.md#N2D-P11-BLOCK-M01`` 的资源依赖闭包读取 `scene-blocking-design/references/core.md#N2D-P11-BLOCK-M01`、`scene-blocking-design/references/blocking-templates-and-review.md#N2D-P11-BLOCK-M07`、世界状态契约、`storyboard-development/references/storyboard-and-state-templates.md#N2D-P11-M07`、`storyboard-development/references/storyboard-and-state-templates.md#N2D-P11-TPL-STATE`、`storyboard-development/references/storyboard-and-state-templates.md#N2D-P11-TPL-SPACE`。T01设计任务与T03专业审查将 ``scene-blocking-design/references/spatial-continuity-and-review.md#N2D-P11-BLOCK-M06`` 作为必需资源；T02仅在实际涉及跨镜/跨场/跨段、空间连续性或调度交付时，将 `spatial_continuity=true` 并装配 ``scene-blocking-design/references/spatial-continuity-and-review.md#N2D-P11-BLOCK-M06``。跨段交接另按 `segment_boundary=true` 装配 `shot-prompt-design` 边界方法与模板。条件可同时成立，不互斥；未提供的可选条件按未触发处理，布尔值以外的值由任务定义拒绝。

T02以 `diagnosis` 模式执行只读诊断、T03执行 `review` 模式时，必须登记独立 `professional_review` 证据；两者必需读取 `n2d-p11-professional-review-evidence`。T02以 `revision` 模式执行授权修订时，该资源虽随T02任务装配，但修订过程不因此被记作一次独立诊断或审查。完整跨专业协作契约 `n2d-p11-professional-review-contract` 仍仅在 `cross_professional_review=true` 时装配。

| 条件键 | T01 设计 | T02 诊断/修订 | T03 审查 | 装配资源（注册ID → 正式锚点） | 触发边界 |
|---|---|---|---|---|---|
| `spatial_layout` | 条件 | 条件 | 条件 | `n2d-p11-block-m02` → `N2D-P11-BLOCK-M02` | 空间布局、初态、路径、出入口、层级、遮挡或可达性 |
| `relationship_geometry` | 条件 | 条件 | 条件 | `n2d-p11-block-m03` → `N2D-P11-BLOCK-M03`（依赖 `N2D-P11-BLOCK-M02`） | 权力、亲疏、压迫、对峙或通道控制的空间化 |
| `crowd_behavior` | 条件 | 条件 | 条件 | `n2d-p11-block-m04` → `N2D-P11-BLOCK-M04`（依赖 `N2D-P11-BLOCK-M03` / `N2D-P11-BLOCK-M02`） | 多人互动、旁听/围观、背景事务或群体路径 |
| `prop_interaction` | 条件 | 条件 | 条件 | `n2d-p11-block-m05` → `N2D-P11-BLOCK-M05` | 道具持有、拾放、交接、承托、穿戴、损毁或实例连续性 |
| `spatial_continuity` | 必需 `N2D-P11-BLOCK-M06` | 条件 `N2D-P11-BLOCK-M06` | 必需 `N2D-P11-BLOCK-M06` | `n2d-p11-block-m06` → `N2D-P11-BLOCK-M06` | T02涉及跨镜/跨场/跨段、站位漂移、空间反馈或调度交付时设为true；T01/T03已由基线装配 `N2D-P11-BLOCK-M06` |
| `white_block` | 条件 | 条件 | 条件 | `n2d-p10-m08` → `N2D-P10-M08`；`n2d-p10-tpl-white-block` → `N2D-P10-TPL-WHITE-BLOCK` | 任一判据命中必须开启；多层多区等独立辅助需求仍可开启；不强制生成图像 |
| `camera_geometry` | 条件 | 条件 | 条件 | `n2d-p11-cam-m02` → `N2D-P11-CAM-M02`（含摄影基础依赖） | 机位、过肩、轴线、画框方向、顶视图或摄影投影；BLOCK仍以真实空间为事实源 |
| `camera_composition` | 条件 | 条件 | 条件 | `n2d-p11-cam-m05` → `N2D-P11-CAM-M05`（依赖`N2D-P11-CAM-M01` / `N2D-P11-CAM-M02`） | 构图、画幅、群像可见性；不把投影当空间事实 |
| `acting_dialogue` | 条件 | 条件 | 条件 | `n2d-p11-act-m01` → ``acting-performance-design/references/core.md#N2D-P11-ACT-M01``；`n2d-p11-act-m03` → ``acting-performance-design/references/dialogue-and-reaction.md#N2D-P11-ACT-M03`` | 对白、听戏及具体反应；读取不等于代替ACT设计表演 |
| `acting_emotion` | 条件 | 条件 | 条件 | `n2d-p11-act-m01` → `N2D-P11-ACT-M01`；`n2d-p11-act-m04` → `N2D-P11-ACT-M04` | 表演情绪及行为程式；具体表演仍归ACT |
| `cross_professional_review` | 条件 | 条件 | 条件 | `n2d-p11-professional-review-contract` → `N2D-P11-PROFESSIONAL-REVIEW-CONTRACT` | 仅在跨专业转交、任何授权修订/影响分析或复验时设为true；不等于自动执行其他专业任务或授予写回权 |
| `director_review` | 条件 `N2D-P11-M09` | 必需 `N2D-P11-M09` | 必需 `N2D-P11-M09` | `n2d-p11-m09` → `N2D-P11-M09` | T01仅在触发整场审查/局部返工时加载；T02/T03基线必需，用于严重度与审查流程 |
| `beat_template` | 条件 | 条件 | 条件 | `n2d-p11-tpl-beat` → `N2D-P11-TPL-BEAT` | 正式节拍模板确实用于当前交付时 |
| `shot_template` | 条件 | 条件 | 条件 | `n2d-p11-tpl-shot` → `N2D-P11-TPL-SHOT` | 正式镜头模板确实用于当前交付时 |
| `storyboard_previsualization` | 条件 | 条件 | 条件 | `n2d-p11-m08` → `N2D-P11-M08`；`n2d-p11-tpl-panel` → `N2D-P11-TPL-PANEL` | 面板预演、镜头/相位映射确实进入任务时 |
| `segment_boundary` | 条件`shot-prompt-design` | 条件BLOCK+`shot-prompt-design` | 条件`shot-prompt-design` | `n2d-p11-block-m06` → `N2D-P11-BLOCK-M06`；`n2d-p12-m06` → `N2D-P12-M06`；`n2d-p12-tpl-boundary` → `N2D-P12-TPL-BOUNDARY` | 跨生成段交接或`shot-prompt-design`空间反馈涉及段缝；T01/T03的 `N2D-P11-BLOCK-M06`已基线加载，T02由此条件加载 |
| `upstream_recovery` | 条件 | 条件 | 条件 | `n2d-p11-professional-review-contract`（`storyboard-development/references/professional-review-contract.md#N2D-P11-PROFESSIONAL-REVIEW-CONTRACT`） | 跨阶段/跨任务回退与原任务恢复；横向实例/恢复规则沿用基础必读契约 |
| T02 `diagnosis` / T03 `review` | 不适用 | 必需证据规则 | 必需证据规则 | `n2d-p11-professional-review-evidence` → `N2D-P11-PROFESSIONAL-REVIEW-EVIDENCE` | T02诊断与T03审查登记独立 `professional_review` artifact；T02 revision不冒充诊断/审查 |

共享专业模块的传递依赖随资源装配读取，不等于已执行对应专业任务。需要改变摄影、表演、复杂动作或术法事实时，依实际问题调用 `cinematography-design`、`acting-performance-design`、`realistic-combat-design`、`martial-combat-design`、`fantasy-combat-design` 对应专业方法；仅在获得相应授权后由责任源修订。涉及复杂影视动作须读取适用的共享动作构思方法。涉及剪辑与生成段策略分别交 `editing-and-transition-design` 和 `shot-prompt-design`；不在调度中另定切点、模型规则或生成边界。不得仅因机械条件未填写而跳过正文必读要求。

## 输入、输出与职责边界

输入核对正式剧本、导演场/节拍目标、`visual-asset-prompt-design`人物/场景/道具资产版本及固定结构、画幅、`storyboard-development`有效入口状态与实际镜头源稿。输出沿用既有场/节拍/镜头、空间、状态事件和模板，不另建人物账、道具账、空间账或群像账。

- 纯诊断/审查只报告事实证据、分歧、影响与建议，不写回。
- 授权修订只修改调度责任源；正式动态状态由N2D-P11-M07维护，专业建议不得直接成为状态事实。使用 `project affected` 分析实际依赖，按原判据复验并恢复原任务。
- 静态拓扑、资产身份、材质错误回`visual-asset-prompt-design`；表演行为回ACT；摄影机位/画框可见性回CAM；剪辑切点回EDIT；动作机制/结果回REAL/MARTIAL/FANTASY；剧本事件不明确时提交用户裁定。
- 白模目标由 `visual-asset-prompt-design` 登记。无图可用文字或二维图继续推演，不能取消已命中的目标。
- 没有真实媒体时，只能验证文字路径、空间关系、状态引用和逻辑，不能声称实拍/生成连续性已验证。

不得为构图便利移动世界实体，不得把画外误判为离场，不得因镜头或生成段边界重置状态，也不得把调度说明转成现实伤害操作教程。
