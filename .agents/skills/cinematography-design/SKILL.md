---
name: cinematography-design
description: 根据已确认的导演镜头任务、P10媒介与场景事实及P11人物状态，设计和诊改摄影机位、景别、焦段、构图、轴线、景深、焦点、运镜、光影与画幅可见性，并执行摄影专业审查；不负责改变剧情、人物世界位置、动作机制或剪辑切点。
---

# N2D-ENTRY-P11-CAM｜P11 摄影专业技能


本技能是横向独立专业入口。用户可直接指定剧本、场次、镜头、摄影方案或画面可见性问题进入，不要求先完成整场分镜。CAM只决定摄影机如何观察已确认事实。专业任务执行前完整读取并遵循 `storyboard-director/references/production-workflow-anchors.md#N2D-P11-HORIZONTAL-CALL-CONTRACT`，登记实例；资源装配不等于执行。

**自然语言局部修订入口。** 用户以结果或感受描述问题时，先按 `storyboard-director/references/p11-horizontal-routing.md#N2D-P11-HORIZONTAL-ROUTING` 从当前状态和已登记产物定位对象、版本及修改层，再选上面的任务；不凭孤立词定专业。只读诊断不写回；只改表达不改变批准事实；修改本专业责任源须明确授权，只复核实际受影响下游。对象或授权不足时只问能分流的问题，不向用户索要内部编号；责任不在本专业时说明依据并转对应技能。 “镜头太平/光影没层次”先核实际镜头任务及已批准摄影设计；只遗漏转译回 `shot-prompt-design`，不凭词重选风格或改世界状态。

## N2D-P11-CAM-T01｜任务入口

### 摄影专业设计

依据已确认的镜头任务和上游事实，形成摄影机位、景别、光学、构图、焦点、运镜、光影及画幅方案；只交付摄影责任范围内的决定。

### N2D-P11-CAM-T02｜摄影诊断与授权修订

定位摄影设计中的物理可行性、空间投影、画面可见性、光影连续性或镜间视觉连续性问题。诊断只读；获明确授权后仅修订摄影责任源，按N2D-P11-CAM-M07复验。只有实际跨专业转交、任何授权修订/影响分析或复验时才启用 `cross_professional_review=true`；跨阶段回退时启用 `upstream_recovery=true`。

### N2D-P11-CAM-T03｜摄影专业审查

独立审查摄影方案及其与已确认事实的符合性，区分已确认缺陷、待核实疑点和优化建议。只读，不自行修改事实或摄影源，文本审查不冒充媒体验证；仅在实际跨专业协作时启用 `cross_professional_review=true`。

## 必读资源与条件装配

以下专项文件路径相对本技能的 `references/` 目录。全部任务必读下表通用资源。按实际对象逐项判断条件；多个条件可同时成立，未知不猜为false，发现新条件须补读并重新装配。

| 触发条件 | 必读资源 |
|---|---|
| 所有摄影设计、诊断、修订、审查与复验（必需资源） | `camera-core.md#N2D-P11-CAM-M01`（`n2d-p11-cam-m01`）、`templates-and-review.md#N2D-P11-CAM-M07`（`n2d-p11-cam-m07`）；N2D-P11-TPL-SHOT随交付资源装配 |
| `camera_geometry=true`：机位、正反打、过肩、轴线、越轴、遮挡、摄影机可达性或复杂空间机位辅助 | `camera-geometry-and-axis.md#N2D-P11-CAM-M02`（`n2d-p11-cam-m02`） |
| `optics_and_focus=true`：焦段、视角、透视、景深、焦点、近摄、推拉或变焦 | `optics-and-focus.md#N2D-P11-CAM-M03`（`n2d-p11-cam-m03`） |
| `camera_movement=true`：跟拍、环绕、手持、连续路径或复合镜内运动 | `camera-movement.md#N2D-P11-CAM-M04`（`n2d-p11-cam-m04`） |
| `composition_and_framing=true`：构图、画框层级、视觉重心、群像可见性或画幅适配 | `composition-and-framing.md#N2D-P11-CAM-M05`（`n2d-p11-cam-m05`） |
| `lighting_color_and_texture=true`：光源、照明、阴影、曝光、色彩、材质或介质连续性 | `lighting-color-and-texture.md#N2D-P11-CAM-M06`（`n2d-p11-cam-m06`） |

跨专业协作与上游恢复资源按各任务实际条件装配。T02 diagnosis/T03 review 独立证据规则为必读；完整跨专业协作契约仅在实际跨专业转交、任何授权修订/影响分析或复验时装配。

| 条件键 | 触发条件 | 条件资源与用途 |
|---|---|---|
| `world_state=true` | 摄影决定依赖人物、道具或场景实例的动态位置、姿态、持有、伤损、交接、持续效果或跨镜继承 | 完整读取 `storyboard-development/references/world-state-contract.md#N2D-P11-WORLD-STATE-CONTRACT`（资源 `n2d-p11-world-state-contract`）、`storyboard-development/references/storyboard-and-state-templates.md#N2D-P11-M07`（`n2d-p11-m07`）及 `storyboard-development/references/storyboard-and-state-templates.md#N2D-P11-TPL-STATE`（`n2d-p11-tpl-state`）；核对实际状态源及版本。N2D-P11-M07维护动态世界状态事实，CAM只读取并表现其摄影可见性。 |
| `spatial_layout=true` | 涉及真实空间拓扑、初始站位、路径、出入口、空间层级、遮挡或可达性判断 | 读取 `scene-blocking-design/references/spatial-layout-and-paths.md#N2D-P11-BLOCK-M02`（`n2d-p11-block-m02`）。BLOCK负责空间事实；CAM负责摄影机位置、观察方向和画面投影。该资源在注册表中的依赖包含世界状态及 ``storyboard-development/references/storyboard-and-state-templates.md#N2D-P11-TPL-SPACE``；按注册依赖装配，不另建空间事实源。 |
| `crowd_behavior=true` | 涉及多人互动、对话群像、旁听/围观、背景事务、群众反应或群体路径，并影响摄影取景/可见性 | 读取 `scene-blocking-design/references/crowd-behavior-direction.md#N2D-P11-BLOCK-M04`（`n2d-p11-block-m04`）。BLOCK负责群像行为和空间组织；CAM只负责群像的摄影呈现与画框可见性。 |
| `cross_professional_review=true` | 实际发生跨专业转交、任何授权修订/影响分析或复验 | 读取 `storyboard-development/references/professional-review-contract.md#N2D-P11-PROFESSIONAL-REVIEW-CONTRACT`（`n2d-p11-professional-review-contract`）；CAM自身摄影诊断、修订及复验细则仍以`cinematography-design/references/templates-and-review.md#N2D-P11-CAM-M07`为准。 |
| `space_template=true` | 本任务需要读取或引用正式空间记录模板 | 读取 `storyboard-development/references/storyboard-and-state-templates.md#N2D-P11-TPL-SPACE`（`n2d-p11-tpl-space`）。该模板承载既有空间记录，不授予CAM修改BLOCK空间事实的权限。 |
| `storyboard_previsualization=true` | 当前任务明确要求故事板/面板/预演映射，或任务上下文已显式将该条件设为true | 读取 `storyboard-development/references/storyboard-and-previs.md#N2D-P11-M08`（`n2d-p11-m08`）及 `storyboard-development/references/storyboard-and-previs.md#N2D-P11-TPL-PANEL`（`n2d-p11-tpl-panel`）。N2D-P11-M08消费已批准镜头、相位、状态及资产引用；不重新设计镜头或创建事实。需要故事板/预演时先按 `storyboard-development/SKILL.md#N2D-P11-T04` 的交付范围确认流程取得用户决定；未获确认或未决时不得装配，不因空间复杂或风险建议自动制作。文字预演不得冒充实际图像/视频或媒体验证。 |
| `world_state_space=true` | 同一任务需要联合核对动态世界状态与空间实例/空间记录，且条件上下文明确启用该组合 | 完整读取世界状态契约 `storyboard-development/references/world-state-contract.md#N2D-P11-WORLD-STATE-CONTRACT`（`n2d-p11-world-state-contract`）、状态方法 `storyboard-development/references/storyboard-and-state-templates.md#N2D-P11-M07`（`n2d-p11-m07`）、状态模板 `storyboard-development/references/storyboard-and-state-templates.md#N2D-P11-TPL-STATE`（`n2d-p11-tpl-state`）及空间模板 `storyboard-development/references/storyboard-and-state-templates.md#N2D-P11-TPL-SPACE`（`n2d-p11-tpl-space`）；动态状态仍由N2D-P11-M07维护，空间事实仍由BLOCK维护。 |
| `upstream_recovery=true` | 跨阶段/跨任务回退并恢复原任务位置 | 读取 `storyboard-development/references/professional-review-contract.md#N2D-P11-PROFESSIONAL-REVIEW-CONTRACT`；保留原任务、版本、对象位置和恢复条件。 |
| T02 diagnosis / T03 review | 独立只读诊断或专业审查 | 读取 `storyboard-development/references/professional-review-contract.md#N2D-P11-PROFESSIONAL-REVIEW-EVIDENCE`（`n2d-p11-professional-review-evidence`）；T02 revision 不登记为独立诊断证据。 |

真实空间/群像需专业判断或修订时调用 `scene-blocking-design`；表演调用 `acting-performance-design`；写实/武侠/超常动作机制分别调用 `realistic-combat-design`、`martial-combat-design` 或 `fantasy-combat-design`。已确认结论只读引用；需要专业决定时调用相应任务，不以资源读取代替。事实冲突或缺失回责任源核实，不用摄影掩盖或补造。

## 最小输入与交付边界

进入任务时，确认用户指定的剧本/镜头任务、适用场次与镜头范围、源稿版本，以及当前摄影决定所依赖的已确认场景、媒介、人物/道具状态和其他专业事实。缺少会影响摄影判断的关键事实时，明确标记待确认项，不自行补造。

摄影决定写入项目既有`storyboard-development`镜头源稿及其正式模板，不另建摄影台账或平行状态源。详细摄影字段、判断步骤、交付记录、诊断证据、修订影响分析和复验结构分别以N2D-P11-CAM-M01至N2D-P11-CAM-M07及其既有模板为准。

## 职责边界与回退

- CAM负责摄影机观察、画面投影和摄影可见性；不改变剧情、人物/道具世界位置、表演/动作机制、场景固定结构、剪辑切点、生成段或声音事实。
- 人物真实位置、路径、群像及空间事实回BLOCK及N2D-P11-M07状态源；表演行为回ACT；动作/术法机制回对应动作专业包；静态场景、资产、媒介及风格事实回`visual-asset-prompt-design`；剪辑切点与组接回EDIT；生成段和模型编译问题回`shot-prompt-design`；声音事实回`audio-editing-design`。
- 画外或遮挡只描述摄影可见性，不代表实体离场、状态变化或空间事实改变。画框位置不能替代世界空间位置。
- 诊断、授权修订、复验和恢复按N2D-P11-CAM-M07及共享契约执行。
- 没有真实媒体或实际生成结果时，只报告文本、几何、画面逻辑和引用层面的检查结果，不宣称摄影或生成效果已验证。

不得把景别、焦段、运镜次数、镜头秒数、设备参数或固定比例设为跨项目硬门槛；选择应服务当前镜头任务与已确认媒介。
