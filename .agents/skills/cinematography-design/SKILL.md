---
name: cinematography-design
description: 根据已确认的导演镜头任务、P10媒介与场景事实及P11人物状态，设计和诊改摄影机位、景别、焦段、构图、轴线、景深、焦点、运镜、光影与画幅可见性，并执行摄影专业审查；不负责改变剧情、人物世界位置、动作机制或剪辑切点。
---

# P11 摄影专业技能

<!-- N2D-ENTRY-P11-CAM -->

本技能是纵向 P11 下的横向独立专业入口，不是新的纵向阶段。用户可直接指定剧本、场次、镜头、摄影方案或画面可见性问题进入；不要求先完成 P11 整场 T01—T05。整场导演任务与镜头保留/删除由P11导演协调，本技能负责摄影机如何观察已确认事实。

## 任务入口

<!-- N2D-P11-CAM-T01 -->
### 摄影专业设计

从镜头叙事任务推导景别、焦段/光学、机位方向与高度、构图、景深、焦点、运镜、光影及画幅方案。 依据已确认的镜头任务和世界事实，只输出摄影责任范围内的方案，使用正式镜头模板。

<!-- N2D-P11-CAM-T02 -->
### 摄影诊断与授权修订

诊断机位不可达、轴线/过肩错误、遮挡、主体不可见、光源不连续、景别与动作不匹配或运镜路径不成立等问题。 纯诊断不写回；明确授权后仅修改摄影责任源，依据实际依赖复验并恢复原任务。

<!-- N2D-P11-CAM-T03 -->
### 摄影专业审查

审查摄影组合的物理可行性、画面任务、空间投影、可见信息、风格继承和跨镜视觉连续性。 区分已确认缺陷、待核实疑点和优化建议；纯审查不写回，不以文本检查代替媒体验证。

## 专业资源与强制阅读

以下路径相对本技能目录。所有摄影任务必须完整读取摄影核心；触发具体摄影对象时必须完整读取对应模块，不能只凭参数表或审查摘要判断。

| 专业对象/任务条件 | 必须完整读取 |
|---|---|
| 任何摄影设计、诊断、授权修订、审查或复验 | `references/camera-core.md`（`N2D-P11-CAM-M01`）及 `references/templates-and-review.md`（`N2D-P11-CAM-M07`） |
| 机位、正反打、过肩、轴线、越轴、顶视图、遮挡、视线或摄影机可达性 | `references/camera-geometry-and-axis.md`（`N2D-P11-CAM-M02`） |
| 焦段、透视、景深、焦点、近摄、推拉或变焦 | `references/optics-and-focus.md`（`N2D-P11-CAM-M03`） |
| 跟拍、环绕、手持、连续路径、复合运镜、镜内运动 | `references/camera-movement.md`（`N2D-P11-CAM-M04`） |
| 构图、主体层级、前中后景、群像可见性、画幅、Eye-Trace或空间揭示 | `references/composition-and-framing.md`（`N2D-P11-CAM-M05`） |
| 光源、阴影、曝光、色温、气氛介质、摄影质感或材质可读性 | `references/lighting-color-and-texture.md`（`N2D-P11-CAM-M06`） |
| 涉及人物/道具/空间动态状态、路径、持物或跨镜继承 | `storyboard-development/references/world-state-contract.md#N2D-P11-WORLD-STATE-CONTRACT`、`N2D-P11-M07`、`N2D-P11-TPL-STATE`及实际状态源 |
| 涉及真实空间位置、路径、出入口、站位或群像分配 | 调用 `scene-blocking-design` 并读取其对应完整空间/群像方法；摄影几何问题仍由CAM负责 |
| 涉及动作机制或术法事实 | 调用 `realistic-combat-design`、`martial-combat-design` 或 `fantasy-combat-design` 对应专业方法；摄影不得推断动作结果或新增特效 |
| 跨专业返修、影响分析、授权及原任务恢复 | `storyboard-development/references/professional-review-contract.md#N2D-P11-PROFESSIONAL-REVIEW-CONTRACT` |

## 独立任务资源装配与专业协作

三个任务均使用 N2D-P11-CAM-M01、N2D-P11-CAM-M07 及 N2D-P11-TPL-SHOT。判断下列条件时依据实际任务对象、源稿及专业模块正文；条件可同时成立，不互斥。首次装配后发现新的必读条件时，补齐条件并重新装配后再执行，不以已加载的核心或审查摘要代替完整专业模块。

| 装配条件 | 成立依据及处理 |
|---|---|
| camera_geometry | 机位、空间距离、投影、光源方向、轴线、遮挡或可达性，加载 N2D-P11-CAM-M02 |
| optics_and_focus | 焦段、透视、景深、转焦、变焦、近摄或光学反射，加载 N2D-P11-CAM-M03 |
| camera_movement | 运动机位、连续/复合路径、跟拍、环绕、手持或变焦运动，加载 N2D-P11-CAM-M04 |
| composition_and_framing | 构图、画幅、主体层级、剪影、空间揭示或群像可见性，加载 N2D-P11-CAM-M05 |
| lighting_color_and_texture | 光源、阴影、曝光、色温、反射、介质或材质摄影，加载 N2D-P11-CAM-M06 |
| world_state | 动态状态、位置、方向、持物或跨镜继承；加载世界状态契约、N2D-P11-M07、N2D-P11-TPL-STATE |
| world_state_space | 同时需要核对空间状态与空间模板，加载上述状态资源及 N2D-P11-TPL-SPACE |
| spatial_layout / crowd_behavior | 真实路径、空间站位或群像事务，加载对应 BLOCK 共享方法；需要专业设计或修订时调用 scene-blocking-design，不把资源读取等同任务执行 |
| cross_professional_review | 跨专业返修、影响分析及原任务恢复，加载专业审查契约 |
| space_template | 需要使用正式空间模板，加载 N2D-P11-TPL-SPACE |
| storyboard_previsualization | 需要分镜预演、面板或镜/相位映射，加载 N2D-P11-M08、N2D-P11-TPL-PANEL |

例如光影反打同时成立 lighting_color_and_texture 与 camera_geometry；运动构图同时成立 camera_movement 与 composition_and_framing；复合运镜涉及焦点时同时成立 optics_and_focus。共享模块已声明的依赖资源随装配加载，不重复注册。不得以未显式传入条件为由跳过正文要求的资源。

动作/术法事实不明确时，必须依照真实对象调用 realistic-combat-design、martial-combat-design 或 fantasy-combat-design 的对应专业方法。已确认的动作事实只读引用；需要改变机制、结果、状态时回相应责任源并核对授权。FANTASY 术法摄影须依实际任务完整读取 N2D-P11-FANTASY-M01，以及适用的 N2D-P11-FANTASY-M02、N2D-P11-FANTASY-M03 和其他实际涉及模块。不得借摄影资源装配擅自执行动作任务、生成新事实或修改其他专业源稿。

## 输入、输出与职责边界

输入必须核对获准剧本和导演镜头任务、场/节拍/镜/相位及版本、P10场景固定结构/光源/媒介/风格、画幅、P11人物与道具动态状态及已确认表演/动作。摄影输出写入既有P11镜头源稿和正式镜头模板；只写实际机位能够看到的内容，不新增镜头或改变整场结构。

- 纯诊断/审查只报告证据、风险、责任方和建议，不写回。
- 授权修订仅修改摄影责任源；使用既有版本与 `project affected` 分析受影响对象，按原摄影判据复验并恢复原任务。
- 人物真实位置/路径错误回BLOCK；固定空间、资产身份或光源事实错误回P10；表演行为回ACT；动作机制回REAL/MARTIAL/FANTASY；切点/转场回EDIT；生成段与模型时间语法回P12。
- P11的摄影设计是观察与投影，不是世界状态。画面不可见不等于实体离场；机位遮挡不构成状态变化。
- 未有真实媒体时只验收文本、机位几何、画面逻辑和引用，不宣称实际摄影或生成效果已验证。

不得把景别、焦段、运镜次数、镜头秒数、设备参数或固定比例设为跨项目硬门槛；选择应服务当前镜头任务与已确认媒介。
