# N2D-P11-FANTASY-M03｜FANTASY 超自然视觉呈现与摄影协作

## 1. 职责与边界

本模块把N2D-P11-FANTASY-M02已确认的超自然机制转化为观众可辨认的视觉信息：来源、作用对象、传播/变化过程、空间尺度、反馈及后态。它保留超自然现象和近身法武的专项观察要求，不定义通用景别、机位、焦段、构图、画幅、运镜、光影或镜间剪辑方法。

通用摄影方法唯一归N2D-ENTRY-P11-CAM（`cinematography-design`）。本模块提出视觉信息需求；具体机位几何、摄影机路径、光学、画框与光影，按问题调用N2D-ENTRY-P11-CAM对应方法。N2D-ENTRY-P11-BLOCK提供空间与主体路径，N2D-ENTRY-P11-ACT提供表演反应，N2D-P11-M07维护动态状态；N2D-ENTRY-P11-EDIT决定镜间组接，`shot-prompt-design`负责模型表达，`audio-editing-design`负责声音。

## 2. 超自然视觉信息检查

| 检查项 | 必须明确 | 事实来源 |
|---|---|---|
| 来源与作用对象 | 效果来自何处、作用于谁/何物 | N2D-P11-FANTASY-M02 / 剧本 |
| 传播与范围 | 已确认的方向、覆盖范围、持续方式及空间关系 | N2D-P11-FANTASY-M02 / N2D-ENTRY-P11-BLOCK |
| 可见变化 | 观众应辨认的形态、亮度、颜色、轮廓或阶段变化 | N2D-P11-FANTASY-M02 / `visual-asset-prompt-design`资产 |
| 反馈与结果 | 对象、护罩、环境或人物出现了哪些已确认反应 | N2D-P11-FANTASY-M02 / N2D-ENTRY-P11-ACT / N2D-P11-M07 |
| 后态与连续 | 效果是否持续、消散、失效或留有痕迹 | N2D-P11-M07 / 当前状态源 |

摄影只选择能够呈现这些事实的观察方案，不创造能量、属性、范围、破坏、伤损或胜负。正侧、俯仰、远近、运动与静止等具体摄影选择均交CAM，不维护第二套选择库。

## 3. 摄影协作与特殊情形

- **空间尺度**：需要同时理解主体与大范围效果时，先明确观众必须辨认的空间关系；合法观察位置与画框由`cinematography-design/SKILL.md#N2D-ENTRY-P11-CAM`决定，空间范围由`scene-blocking-design/SKILL.md#N2D-ENTRY-P11-BLOCK`/`fantasy-combat-design/references/spell-and-energy.md#N2D-P11-FANTASY-M02`确认。
- **能量路径**：只呈现N2D-P11-FANTASY-M02确认的传播方向、形态和作用过程；拖尾、流线或扩散前缘不是默认附加效果。
- **摄影机响应**：只有当主观冲击或环境扰动已被剧情/机制确认时，才提出摄影机反馈需求；具体运动与幅度交CAM，不用震动替代事件结果。
- **画面揭示**：局部细节、整体关系或反应观察按镜头任务选择；是否插入镜头、何时切换由N2D-ENTRY-P11-EDIT决定。
- **非战斗术法**：仪式、持续异象、法阵或静态效果不自动触发近身动作摄影或冲击表现。

## N2D-P11-FANTASY-CAMERA-CLOSE｜4. 近身法武的专项可见性

仅当剧本和`fantasy-combat-design/references/spell-and-energy.md#N2D-P11-FANTASY-M02`确认存在近身法武时读取本节。摄影需求应使观众能够理解：
- 参与主体及其已确认的空间关系；
- 身体/兵器动作与超自然机制之间的因果联系；
- 关键显现、反馈和结果；
- 必要的表演反应及动作后态。

不把远程斗法、持续护体、静态异象或非战斗仪式强行改造成近身交锋。动作节奏与身体/兵器事实归N2D-P11-MARTIAL-M02/N2D-P11-REAL-M02，戏剧节拍归N2D-P11-FANTASY-M01；本模块不定义攻击排序、固定节奏公式或摄影机行为锁。

## N2D-P11-FANTASY-CAMERA-FEEDBACK｜5. 防护反馈与可见证据

| 已确认状态 | 摄影需要呈现的证据 | 不得推定 |
|---|---|---|
| 完整态 | 防护轮廓、覆盖关系或稳定状态仍可辨认 | 接触不自动导致失效 |
| 变化/不稳定态 | 已确认的边缘变化、波动或局部异常 | 不自动推断破防或伤害 |
| 失效态 | 剧本/机制已确认的失效表现及实际后果 | 不自动增加伤损、战败或环境破坏 |
| 余效/消散态 | 持续、减弱、消失或残留的可见状态 | 不凭摄影效果新增实体或永久状态 |

微反馈可以包括已确认的护具/服饰变化、能量轮廓、光照变化或人物反应；必须有对应机制、资产和状态依据。`acting-performance-design/SKILL.md#N2D-ENTRY-P11-ACT`负责表演，`visual-asset-prompt-design`提供静态资产，`fantasy-combat-design/references/spell-and-energy.md#N2D-P11-FANTASY-M02`确认机制，`storyboard-development/references/storyboard-and-state-templates.md#N2D-P11-M07`确认状态。

超常气流、尾流或扩散前缘仅在机制明确支持且有可见原因时呈现；不得把空气扰动当作额外攻击或无源特效。声音反馈交`audio-editing-design`。

## N2D-P11-FANTASY-CAMERA-STATE｜6. 状态、协作与诊改

涉及动态术法、实体状态、持续效果或跨镜继承时，读取`world-state-contract.md#N2D-P11-WORLD-STATE-CONTRACT`、`storyboard-development/references/storyboard-and-state-templates.md#N2D-P11-M07`、`storyboard-development/references/storyboard-and-state-templates.md#N2D-P11-TPL-STATE`、当前状态源及相关`visual-asset-prompt-design`资产。提议注明实体、场镜/相位、前态、可见原因、后态与依据，由`storyboard-development/references/storyboard-and-state-templates.md#N2D-P11-M07`责任方确认写回；切镜不重置状态，不另建账。

- 机制、作用对象、传播和反馈不成立：回N2D-P11-FANTASY-M02。
- 空间、站位或路径不成立：回N2D-ENTRY-P11-BLOCK。
- 人物反应不成立：回N2D-ENTRY-P11-ACT。
- 摄影观察条件不成立：调用N2D-ENTRY-P11-CAM对应方法。
- 镜间顺序、切点或转场不成立：回N2D-ENTRY-P11-EDIT。
- 模型语法、生成段或媒体瑕疵：回`shot-prompt-design`。

设计、诊改、审查及授权修订沿用FANTASY既有任务和共享审查契约。纯诊断不写回；授权修订只修改对应责任源，按既有版本分析影响并复验。无真实媒体时不宣称术法渲染、摄影运动或成片效果已验证。

## N2D-P11-FANTASY-CAMERA-EXAMPLES｜7. 虚构案例

1. **近身法武**：剧本确认剑光与护罩相遇。先明确双方位置、光罩状态变化和人物反应；摄影观察方案由CAM选择，不额外增加冲击波或破防结果。
2. **远程术法**：两人隔庭施法。画面需求是辨认传播方向和作用对象，不因存在术法而插入近身交锋。
3. **非战斗异象**：悬浮符纹照亮房间。确认光源、持续状态和环境反馈后，可用稳定观察呈现变化，不强制冲击运镜。
4. **连续状态**：屏障在人物特写时处于画外，下一镜仍继承其有效状态；摄影画面外不代表世界状态消失。

自检：机制和视觉证据有来源；近身方法仅在适用时触发；通用摄影调用CAM；剪辑交EDIT；状态由N2D-P11-M07维护；模型能力与真实媒体效果未验证时明确标注。
