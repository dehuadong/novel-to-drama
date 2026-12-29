# N2D-P11-HORIZONTAL-ROUTING｜P11 横向专业调用与事实源路由

本资源归属 `storyboard-director`，是七个横向专业技能的路由索引。它不建立新阶段，不改变现有专业包职责、任务 ID 或专业判据；`storyboard-development` 仍是唯一整场导演协调主体。

### P11横向专业调用

专业入口直接受理具体问题，不要求先运行整场链。普通建议按所给材料判断，不要求项目状态。整场取舍或多镜统一交付由 `storyboard-development` 协调。先查已有成果，只为未解决的独立问题选下表任务。

**请求定位与修改层。** 用户用“故事板/情绪/光影/节奏/动作”等结果描述问题时，正式项目先读取当前制作状态和已有产物，确定所指的场、镜、相位、面板、生成段、版本及修改对象；不能按孤立词判专业，也不要求用户提供内部编号。目标或层不足以判断且会影响责任归属或授权时，只问可识别的对象、版本、结果或保留要求；能从记录确定的不要重复问。视频段配套预演漏写按 `shot-prompt-design` 的 `shot-prompt-design/SKILL.md#N2D-P12-T04` 处理，原分镜摄影事实回 `cinematography-design` 的 `cinematography-design/SKILL.md#N2D-P11-CAM-T02`；其余跨层对象按事实源回相应技能。

- 只诊断、问原因或“先看看”只读，不写回。
- 只改当前产物的表达或排版、未改变批准事实时留在该产物所属阶段；改导演、空间、表演、摄影、剪辑、动作或状态事实，才进入对应专业的授权修订任务，并只复核实际受影响下游。
- 能从上下文和记录确定的对象版本直接执行；真正造成不同专业或授权方向的歧义才澄清。
- 专业入口直接受理，转交时说明事实源及原因；不以读取共享方法代替执行专业任务。

| 对象与请求示例 | 技能 ID | 入口 | 新建设计 | 诊断与授权修订 | 独立审查 |
|---|---|---|---|---|---|
| 人物可见表演、动作反应、听戏行为（她听到名字为什么没有停顿） | `acting-performance-design` | `N2D-ENTRY-P11-ACT` | `N2D-P11-ACT-T01` | `N2D-P11-ACT-T02` | `N2D-P11-ACT-T03` |
| 摄影机观察位置、焦点、构图、光学及运动（只改跟拍方向或焦点） | `cinematography-design` | `N2D-ENTRY-P11-CAM` | `N2D-P11-CAM-T01` | `N2D-P11-CAM-T02` | `N2D-P11-CAM-T03` |
| 真实空间、人物站位、路径、遮挡及群像（安排人群让出通道） | `scene-blocking-design` | `N2D-ENTRY-P11-BLOCK` | `N2D-P11-BLOCK-T01` | `N2D-P11-BLOCK-T02` | `N2D-P11-BLOCK-T03` |
| 镜间关系、实际切点、组接及转场（检查反应镜是否切早了） | `editing-and-transition-design` | `N2D-ENTRY-P11-EDIT` | `N2D-P11-EDIT-T01` | `N2D-P11-EDIT-T02` | `N2D-P11-EDIT-T03` |
| 追逐、失衡、轻功、写实、武侠、玄幻或混合交锋 | `fight-scene-director` | `N2D-ENTRY-P11-FIGHT` | `N2D-P11-FIGHT-T01` | `N2D-P11-FIGHT-T02` | `N2D-P11-FIGHT-T03` |
| 独立特效、护符异象、特效转场 | `visual-effects-design` | `N2D-ENTRY-P11-VFX` | `N2D-P11-VFX-T01` | `N2D-P11-VFX-T02` | `N2D-P11-VFX-T03` |
| 导演叙事意图、聚焦、观众信息/悬念、节拍、观众张力、叙事时空、视觉母题含义、类型媒介策略、VO/OS叙事功能 | `director-narrative-design` | `N2D-ENTRY-P11-DIR` | `N2D-P11-DIR-T01` | `N2D-P11-DIR-T02` | `N2D-P11-DIR-T03` |

### 同一说法如何分流

问“视角”时，观众跟谁知道真相看叙事，摄影机从哪里拍看摄影。人物怎样停顿看表演，观众何时紧张看叙事。切在哪一拍看剪辑，何时揭示信息看叙事。真实通道看调度，画外空间的暗示看叙事。静态资产归 `visual-asset-prompt-design`，反复出现的含义看叙事。旁白传递什么信息看叙事，后期配音及混音归 `audio-editing-design`。

示例：若人物先看到信而观众不能读到内容，先核现成视点、信纸角度和遮挡能否同时看清反应。成立就沿用。只有信息边界未定、反应缺失或观察位置不可行时，才分别解决相应缺口。多项委托共享同版事实，不因涉及多个术语就重复设计。

- “只查原因”走诊断，“按判据验收”走审查，两者不写回。“把这段改好”核实明确授权范围后走诊改。设计、诊改、审查分别使用该行三项正式任务。
- 局部叙事问题直接交 `director-narrative-design`，依上表区分新建、只查原因、获准修订和独审。
- 追逐、轻功、写实交锋、阵战和战斗变形由 `fight-scene-director` 一次完成，包含摄影、调度、表演、节奏、切点和动作特效。独立异象、非战斗变形、特效转场或单独的视觉效果（例如只改护盾光纹）调用 `visual-effects-design`。仅当另有可独立委托的任务才分开处理。普通表演、纯焦点和仅改切点分别由表演、摄影和剪辑处理。
- 调整导演源镜与续接许可归`storyboard-development`（`storyboard-development/SKILL.md#N2D-P11-T04`），调整实际生成段边界与模型时间映射归`shot-prompt-design`（`shot-prompt-design/SKILL.md#N2D-P12-T01`），视频提示词编译也留在该阶段。发声窗口依分镜，段内同步对白与声音由 `shot-prompt-design` 落位。前置声线与后期独立配音归`audio-editing-design`，按实际段处理拟音、音乐、声桥及混音。

## 资源装配与授权

正式项目执行时遵循 `references/production-workflow-anchors.md#N2D-P11-HORIZONTAL-CALL-CONTRACT`。本索引只定位专业和任务，方法由所选专业按实际条件读取。
