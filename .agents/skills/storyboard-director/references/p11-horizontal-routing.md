# N2D-P11-HORIZONTAL-ROUTING｜P11 横向专业调用与事实源路由


本资源归属 `storyboard-director`，是 八个横向专业技能的路由索引。它不建立新阶段，不改变现有专业包职责、任务 ID 或专业判据；`storyboard-development` 仍是唯一整场导演协调主体。

### P11横向专业调用

直接指定剧本、场镜或局部问题时，先判断实际问题对象及需要改变/审查的事实源，再按用户意图选行。调用目标技能，定位正式入口及任务，执行 [工作流的横向调用契约](references/production-workflow-anchors.md#N2D-P11-HORIZONTAL-CALL-CONTRACT)。即使当前在 `shot-prompt-design`、`audio-editing-design` 或 `ai-production-prompt-development`，也不要求先运行整场五任务。整场导演取舍或多镜统一交付由 `storyboard-development` 协调，再按事实调用相关专业包。

**请求定位与修改层。** 用户用“故事板/情绪/光影/节奏/动作”等结果描述问题时，先读取当前制作状态和已有产物，确定所指的场、镜、相位、面板、生成段、版本及修改对象；不能按孤立词判专业，也不要求用户提供内部编号。目标或层不足以判断且会影响责任归属或授权时，只问可识别的对象、版本、结果或保留要求；能从记录确定的不要重复问。视频段配套预演漏写按 `shot-prompt-design` 的 `shot-prompt-design/SKILL.md#N2D-P12-T04` 处理，原分镜摄影事实回 `cinematography-design` 的 `cinematography-design/SKILL.md#N2D-P11-CAM-T02`；其余跨层对象按事实源回相应技能。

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
| 写实身体运动、接触与反馈（检查失衡后跨镜姿态） | `realistic-combat-design` | `N2D-ENTRY-P11-REAL` | `N2D-P11-REAL-T01` | `N2D-P11-REAL-T02` | `N2D-P11-REAL-T03` |
| 武侠身法、武器招式及动作机制（设计轻功的银幕节奏） | `martial-combat-design` | `N2D-ENTRY-P11-MARTIAL` | `N2D-P11-MARTIAL-T01` | `N2D-P11-MARTIAL-T02` | `N2D-P11-MARTIAL-T03` |
| 依赖超自然规则的异象及动态机制（复核护符为何跨镜消失） | `fantasy-combat-design` | `N2D-ENTRY-P11-FANTASY` | `N2D-P11-FANTASY-T01` | `N2D-P11-FANTASY-T02` | `N2D-P11-FANTASY-T03` |
| 导演叙事意图、聚焦、观众信息/悬念、节拍、观众张力、叙事时空、视觉母题含义、类型媒介策略、VO/OS叙事功能 | `director-narrative-design` | `N2D-ENTRY-P11-DIR` | `N2D-P11-DIR-T01` | `N2D-P11-DIR-T02` | `N2D-P11-DIR-T03` |

### DIR 请求的语义判别

以下对象归 DIR，按请求模式分别进入设计、只读诊改或独立审查：

- 导演剧本解读、创作阐释与全剧/单集/场次叙事功能。
- 谁在感知、叙事聚焦、视角限制及视角切换。
- 观众与人物分别知道什么、信息何时揭示、悬念/惊奇/戏剧反讽如何成立。
- 戏剧行动、人物目标/障碍/策略的叙事作用、节拍变化及潜台词行动。
- 观众情绪与张力的累积、反差、延迟、峰谷和释放；不等同于人物表演情绪。
- 故事时间、叙述顺序、省略/延展、平行线及宏观叙事空间。
- 视觉母题、象征、隐喻、重复/变奏的叙事含义；不决定资产实体身份。
- 类型承诺、媒介叙事尺度及表达策略。
- VO/OS 的叙事功能、信息差及画面非复述；不写新台词、不负责声音制作。

**不得按关键词机械触发 DIR。** “视角”若问摄影机从哪里拍，归 CAM；若问观众跟谁知道/感知，归 DIR。“情绪”若问演员如何表现，归 ACT；若问观众情绪如何累积，归 DIR。“节奏”若问镜头何时切，归 EDIT；若问叙事信息/行动如何展开，归 DIR。“空间”若问人物站在哪里或如何移动，归 BLOCK；若问叙事时空结构/画外空间的信息意义，归 DIR。“母题”若问静态资产是什么，归 `visual-asset-prompt-design`；若问重复视觉元素的叙事含义，归 DIR。“声音”若问配音、音效或音乐执行，归 `audio-editing-design`；若问 VO/OS 在叙事中承担什么信息功能，归 DIR。

### 专业边界与混合请求

| 问题对象 | 责任专业 |
|---|---|
| 叙事聚焦、观众知识范围、信息揭示 | DIR |
| 摄影机观察位置、焦点及构图 | CAM |
| 观众情绪与戏剧张力 | DIR |
| 人物情绪与实际可见表演 | ACT |
| 叙事时间、叙述顺序与信息呈现 | DIR |
| 镜头组接与实际切点 | EDIT |
| 真实空间、站位及行动路径 | BLOCK |
| 视觉母题的叙事含义 | DIR |
| 静态资产身份及实体事实 | `visual-asset-prompt-design` |
| VO/OS 叙事功能 | DIR |
| 正式剧本台词事实 | 用户明确指定的正式剧本及版本 |
| 具体声音与后期执行 | `audio-editing-design` |
| 视频生成段及提示词编译 | `shot-prompt-design` |
| 写实、武侠及玄幻动作机制 | REAL / MARTIAL / FANTASY |

多专业请求按实际问题拆分，例如“这个人物先看到信封，观众却不应知道信件内容；摄影还要保留他的反应”应分别由 DIR 决定观众信息边界、ACT 提供可见反应、CAM 验证可读机位；不把所有事项交给其中一个专业。共享同一正式剧本版本、场/节拍定位和未改变事实。只读取共享方法不等于执行其他包任务。

- “只查原因”走诊断，“按判据验收”走审查，两者不写回。“把这段改好”核实明确授权范围后走诊改。设计、诊改、审查分别使用该行三项正式任务。
- 局部叙事问题直接进入 DIR-T02 或 DIR-T03，不要求先运行整场链，也不强制重跑 `storyboard-development` 五项纵向任务；明确要求新建导演叙事设计时进入 DIR-T01。
- 混合动作场面仍分别调用 REAL、MARTIAL、FANTASY；例如“诊断落地失衡、轻功转身和法阵持续三处问题”分别调用 `N2D-P11-REAL-T02`、`N2D-P11-MARTIAL-T02`、`N2D-P11-FANTASY-T02`。普通听戏归 ACT，纯焦点调整归 CAM，镜间切点归 EDIT，真实站位归 BLOCK。
- 调整导演源镜与续接许可归`storyboard-development`（`storyboard-development/SKILL.md#N2D-P11-T04`），调整实际生成段边界与模型时间映射归`shot-prompt-design`（`shot-prompt-design/SKILL.md#N2D-P12-T01`）；配音归`audio-editing-design`，音效、混音等声音执行同样由`audio-editing-design`负责。

## 资源装配与授权

必须完整读取 `references/production-workflow-anchors.md#N2D-P11-HORIZONTAL-CALL-CONTRACT` 并执行其契约。DIR 任务入口及十个方法资源由 `director-narrative-design` 自身任务定义与资源注册负责装配；总控路由只确定专业任务，不以摘要替代方法全文。
