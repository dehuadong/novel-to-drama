---
name: cinematography-design
description: 根据已确认的导演镜头任务、P10媒介与场景事实及P11人物状态，设计和诊改摄影机位、景别、焦段、构图、轴线、景深、焦点、运镜、光影与画幅可见性，并执行摄影专业审查；不负责改变剧情、人物世界位置、动作机制或剪辑切点。
---

# P11 摄影专业技能

<!-- N2D-ENTRY-P11-CAM -->

本技能是纵向P11下的横向独立专业入口，不是新的纵向阶段。用户可直接指定剧本、场次、镜头、摄影方案或画面可见性问题进入；不要求先完成整场分镜。CAM负责摄影机如何观察已确认事实。

## 任务入口

<!-- N2D-P11-CAM-T01 -->
### 摄影专业设计

从已确认镜头任务推导景别、焦段/光学、机位、构图、景深、焦点、运镜、光影及画幅方案，只输出摄影责任范围内的设计。

<!-- N2D-P11-CAM-T02 -->
### 摄影诊断与授权修订

诊断机位不可达、轴线/过肩错误、遮挡、主体不可见、光源不连续、景别与动作不匹配或运镜路径不成立等问题。纯诊断不写回；取得明确授权后仅修改摄影责任源，并按实际依赖复验、恢复原任务。

<!-- N2D-P11-CAM-T03 -->
### 摄影专业审查

审查摄影组合的物理可行性、画面任务、空间投影、可见信息、风格继承和跨镜视觉连续性。区分已确认缺陷、待核实疑点和优化建议；纯审查不写回，不以文本检查代替媒体验证。

## 必读资源与条件装配

以下路径相对本技能目录。**所有摄影任务必须完整读取N2D-P11-CAM-M01与N2D-P11-CAM-M07**；再按实际摄影对象读取对应专项方法。条件可以同时成立，不因已加载一个模块而跳过另一个模块正文要求。

| 任务/对象条件 | 必须读取或调用 |
|---|---|
| 任何摄影设计、诊断、修订、审查或复验 | `references/camera-core.md#N2D-P11-CAM-M01`（N2D-P11-CAM-M01）及 `references/templates-and-review.md#N2D-P11-CAM-M07`（N2D-P11-CAM-M07） |
| 机位、正反打、过肩、轴线、越轴、顶视图、遮挡或摄影机可达性 | `references/camera-geometry-and-axis.md#N2D-P11-CAM-M02`（N2D-P11-CAM-M02） |
| 焦段、透视、景深、焦点、近摄、推拉或变焦 | `references/optics-and-focus.md#N2D-P11-CAM-M03`（N2D-P11-CAM-M03） |
| 跟拍、环绕、手持、连续路径、复合运镜或镜内运动 | `references/camera-movement.md#N2D-P11-CAM-M04`（N2D-P11-CAM-M04） |
| 构图、主体层级、前中后景、群像可见性、画幅、Eye-Trace或空间揭示 | `references/composition-and-framing.md#N2D-P11-CAM-M05`（N2D-P11-CAM-M05） |
| 光源、阴影、曝光、色温、气氛介质、摄影质感或材质可读性 | `references/lighting-color-and-texture.md#N2D-P11-CAM-M06`（N2D-P11-CAM-M06） |
| 人物/道具/空间动态状态、路径、持物或跨镜继承 | 读取 `storyboard-development/references/world-state-contract.md#N2D-P11-WORLD-STATE-CONTRACT`、`storyboard-development/references/storyboard-and-state-templates.md#N2D-P11-M07`（含 N2D-P11-TPL-STATE）及实际状态源 |
| 真实空间位置、路径、出入口、站位或群像分配 | 调用 `scene-blocking-design` 对应空间/群像方法；摄影几何仍由CAM负责 |
| 动作机制或术法事实 | 调用 `realistic-combat-design`、`martial-combat-design` 或 `fantasy-combat-design` 对应专业方法 |
| 跨专业返修、影响分析、授权及原任务恢复 | 读取 `storyboard-development/references/professional-review-contract.md#N2D-P11-PROFESSIONAL-REVIEW-CONTRACT` |

资源读取不等于专业任务调用。发现动作/术法事实不明确时，必须按真实对象调用对应动作专业方法；摄影不得推断动作结果或新增特效。需要改变机制、结果或状态时回相应责任源并核对授权。

## 输入、输出与职责边界

输入必须核对获准剧本和导演镜头任务、场/节拍/镜/相位及版本、P10场景固定结构/光源/媒介/风格、画幅、P11人物与道具动态状态及已确认表演/动作。摄影输出写入既有P11镜头源稿和正式镜头模板；只写实际机位能够看到的内容，不新增镜头或改变整场结构。

- 纯诊断/审查只报告证据、风险、责任方和建议，不写回。
- 授权修订仅修改摄影责任源；使用既有版本与`project affected`分析受影响对象，按原摄影判据复验并恢复原任务。
- 人物真实位置/路径错误回BLOCK；固定空间、资产身份或光源事实错误回P10；表演行为回ACT；动作机制回REAL/MARTIAL/FANTASY；切点/转场回EDIT；生成段与模型时间语法回P12。
- 摄影设计是观察与投影，不是世界状态。画面不可见不等于实体离场；机位遮挡不构成状态变化。
- 未有真实媒体时只验收文本、机位几何、画面逻辑和引用，不宣称实际摄影或生成效果已验证。

不得把景别、焦段、运镜次数、镜头秒数、设备参数或固定比例设为跨项目硬门槛；选择应服务当前镜头任务与已确认媒介。
