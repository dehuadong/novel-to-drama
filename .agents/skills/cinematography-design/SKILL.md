---
name: cinematography-design
description: 从获准剧本场次或已有镜头进入，设计机位、轴线、景别、焦段、焦点、运镜、构图、画幅与光影，执行摄影诊断、授权修订及独立审查。
---

# N2D-ENTRY-P11-CAM｜摄影与镜头语言

已建档的制作任务开工及交接前必读 `storyboard-director/references/production-cli.md#N2D-TASK-DELIVERY-AUDIT`。先按实际条件估算与列应交对象，登记后逐项核实；缺项回补后回原任务复验。

横向独立专业入口。先读 `storyboard-director/references/production-workflow-anchors.md#N2D-P11-HORIZONTAL-CALL-CONTRACT`，通读本文件任务与条件，登记实例和返回位置。装配不授写权。

**自然语言局部修订入口。** 先读 `storyboard-director/references/p11-horizontal-routing.md#N2D-P11-HORIZONTAL-ROUTING`，据工作线、当前状态和已登记产物定位对象、版本及修改层。“镜头太平”先对照观众要看见什么、源稿怎样表现、下游实际写了什么。叙事意图交 `director-narrative-design`，反应设计交 `acting-performance-design`，取景、焦点或明暗使反应不可辨时查摄影，仅漏译交 `shot-prompt-design`。责任不在本专业时带证据转交。只读诊断不写回，改源须明确授权。对象或授权不足时只问影响分流的问题，不索取内部编号。

## N2D-P11-CAM-T01｜摄影设计

按获准剧本位置和观看目标提出摄影候选，未建镜不要求旧镜号。先读本技能入口及条件表选方法，获准落稿后将摄影决定交 `storyboard-development` 整合，回原场次续接。

## N2D-P11-CAM-T02｜摄影诊断与授权修订

对照同版镜头与入口条件选定的原判据定位首因。诊断只读，独立登记证据。明确授权后才修摄影责任源，启用 `cross_professional_review=true`，查影响、复验并回原任务。

## N2D-P11-CAM-T03｜摄影独立审查

只读指定版本，按入口条件检查可达性、必要信息和连续性，独立登记缺陷、疑点、建议及未验项，带结论返回原位置。

## 执行前的必读条件

核对剧本版本、场次范围、观察目标及涉及的空间、媒介和状态依据。已有镜头定位至源稿版本、镜和相位。每项任务必读 `references/camera-core.md#N2D-P11-CAM-M01` 和 `references/templates-and-review.md#N2D-P11-CAM-M07`。逐项判定下表，成立设真并完整读取，明确不涉及设假。未知不作假值，先查证，缺关键依据暂停相关判断。中途发现新条件须补读并重新装配。

| 条件 | 判断依据与必读方法 |
|---|---|
| `camera_geometry` | 机位可达、方向、轴线、过肩反打或遮挡投影读 `references/camera-geometry-and-axis.md#N2D-P11-CAM-M02`。 |
| `optics_and_focus` | 焦段、视角、透视、景深、跟焦、近摄、反射或变焦读 `references/optics-and-focus.md#N2D-P11-CAM-M03`。 |
| `camera_movement` | 设计或核查固定与运动选择、直推后拉、横移、摇摄、俯仰、滚转、升降、跟拍、环绕、手持或复合路径读 `references/camera-movement.md#N2D-P11-CAM-M04`。 |
| `composition_and_framing` | 主次、遮挡、群像取景、画幅重构和安全区读 `references/composition-and-framing.md#N2D-P11-CAM-M05`。 |
| `lighting_color_and_texture` | 光源、阴影、曝光、色彩、材质及介质连续性读 `references/lighting-color-and-texture.md#N2D-P11-CAM-M06`。 |

纯变焦查光学，不因收紧画框判定位移。滑动变焦合读运动、几何和光学。固定镜中主体移动可只调整焦点。眼戏被前肩遮挡又失焦，合查几何、构图和光学。剪影须合查构图和光色，能辨姿态未必能读眼神。

| 条件 | 事实与协作资源 |
|---|---|
| `world_state` | 涉及位置、姿态、占手、交接、伤损、持续效果或跨镜继承，核同版事件并读 `storyboard-development/references/world-state-contract.md#N2D-P11-WORLD-STATE-CONTRACT`、`storyboard-development/references/storyboard-and-state-templates.md#N2D-P11-M07` 和 `storyboard-development/references/storyboard-and-state-templates.md#N2D-P11-TPL-STATE`。 |
| `spatial_layout` | 核拓扑、站位、出入口、路径、遮挡或净空读 `scene-blocking-design/references/spatial-layout-and-paths.md#N2D-P11-BLOCK-M02`。 |
| `crowd_behavior` | 多人互动、旁听、背景事务或群体路径影响取景时读 `scene-blocking-design/references/crowd-behavior-direction.md#N2D-P11-BLOCK-M04`。 |
| `space_template` | 引用正式空间记录读 `storyboard-development/references/storyboard-and-state-templates.md#N2D-P11-TPL-SPACE`。 |
| `world_state_space` | 联查动态事件与空间实例，合读上述状态三项与空间模板。判断真实站位另查空间布局。 |
| `storyboard_previsualization` | 先按 `storyboard-development/SKILL.md#N2D-P11-T04` 核本项目、工作线、阶段版本、附件类型和范围的有效用户决定。否决不制作，未决、撤销或过期先请求决定。仅获准范围内需要映射才启用并读 `storyboard-development/references/storyboard-and-previs.md#N2D-P11-M08` 和 `storyboard-development/references/storyboard-and-previs.md#N2D-P11-TPL-PANEL`。显式真不能替代批准。 |
| `cross_professional_review` | 多方共审、专业转交、核权、授权修订、影响分析或复验时完整读取 `storyboard-development/references/professional-review-contract.md#N2D-P11-PROFESSIONAL-REVIEW-CONTRACT`。 |
| `upstream_recovery` | 跨任务或跨阶段回退续接时读同一完整契约，独立判断两键。 |

独立诊断和独审必读 `storyboard-development/references/professional-review-contract.md#N2D-P11-PROFESSIONAL-REVIEW-EVIDENCE`。仅登记证据不触发完整协作。画外或遮挡只改变可见性，不能据此改状态。摄影选择服从观看目标，不设跨项目参数或镜数配额。
