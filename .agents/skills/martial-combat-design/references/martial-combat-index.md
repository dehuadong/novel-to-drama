# N2D-P11-MARTIAL-M04｜MARTIAL 招式、武学风格与预设资源索引

## 1. 模块职责

本模块为武侠动作设计提供可选择的招式资源入口、角色武学风格参考、场景交互候选和视觉风格预设。它回答：

- 当前角色的动作风格应如何与其已确认的人物设定、能力和兵器相协调；
- 当前动作任务适合检索哪一类招式/兵器资源；
- 场景有哪些可供导演评估的环境表现候选；
- 哪些视觉风格参考与项目已确认的`visual-asset-prompt-design`风格基准相容。

本模块不负责重新编排具体动作链，不决定人物胜负、伤亡或场景破坏，也不创建项目人物、兵器、场景或风格资产。

## 2. 必读条件与资源装配

### 2.1 必须读取本模块

执行以下任一MARTIAL任务时，必须先读取本索引：

- 为角色建立、调整或诊断武学风格/动作签名；
- 选择或比较武侠招式、兵器风格及动作资源；
- 评估招式与既有场景的交互候选；
- 选择、校准或诊断武侠视觉风格；
- 审查角色武学风格、兵器表现或场景预设是否越过已确认资产与剧情事实。

### 2.2 对应资源必须读取

| 当前任务 | 必须读取 |
|---|---|
| 角色武学风格设计/诊改/审查 | `character-martial-styles.md` 全文 |
| 招式类别、武器风格或招式资源选择 | 本索引第4节及 `character-martial-styles.md` 第3节；具体动作结构同时读取`martial-combat-design/references/movement-and-weapon-choreography.md#N2D-P11-MARTIAL-M02` |
| 场景交互候选或环境预设评估 | `scene-and-visual-style-presets.md` 全文；涉及真实空间/状态时读取`visual-asset-prompt-design`及`storyboard-development/references/storyboard-and-state-templates.md#N2D-P11-M07` |
| 视觉风格选择、风格一致性诊改 | `scene-and-visual-style-presets.md` 第4节及项目`visual-asset-prompt-design`风格卡 |
| 混合武侠/超自然机制 | 读取本索引第5节，并调用`fantasy-combat-design/SKILL.md#N2D-ENTRY-P11-FANTASY`对应专业资源；不得仅凭题材名称分流 |

不能因任务看似简单而跳过对应资源。若任务只涉及`martial-combat-design/references/movement-and-weapon-choreography.md#N2D-P11-MARTIAL-M02`动作编排或`martial-combat-design/references/camera-and-impact.md#N2D-P11-MARTIAL-M03`摄影/冲击，仍按各自模块触发条件读取，不将`martial-combat-design/references/martial-combat-index.md#N2D-P11-MARTIAL-M04`当作替代方法。

## 3. 角色武学风格与场景预设索引

- 角色动作风格、武学人格候选及适配规则：见 `character-martial-styles.md`。
- 20类场景交互候选：见 `scene-and-visual-style-presets.md` 第3节。
- 5类视觉风格候选：见 `scene-and-visual-style-presets.md` 第4节。

上述均为通用参考资源，不是项目资产登记表。实际人物、兵器、服饰、场景拓扑、地标、天气、光照、材质及风格基准，以项目已确认的`visual-asset-prompt-design`资产和正式剧本/场镜事实为准。

## 4. 招式资源选择入口

N2D-P11-MARTIAL-M04负责招式类别检索、角色风格匹配及资源选择；N2D-P11-MARTIAL-M02负责把已选择的动作意图落实为可读、连续、非操作性的身体/兵器运动设计。

| 招式资源类别 | N2D-P11-MARTIAL-M04选择时关注 | 详细动作设计责任 |
|---|---|---|
| 剑类与拔刀/收剑表现 | 角色流派、兵器身份、出剑/收剑所承载的信息、与角色动作签名是否一致 | N2D-P11-MARTIAL-M02 |
| 刀类 | 角色使用单/双手兵器的既定设定、动作气质、画面轮廓与节奏倾向 | N2D-P11-MARTIAL-M02 |
| 枪/长兵器类 | 角色与长兵器的既定关系、空间占用、远近距离的戏剧功能 | N2D-P11-MARTIAL-M02 |
| 拳掌/徒手类 | 角色是否具备相应设定、动作气质及与兵器风格的统一性 | N2D-P11-MARTIAL-M02；写实格斗机制转N2D-ENTRY-P11-REAL |
| 软兵器/伞/链类 | 兵器身份、柔性运动的画面识别、与服装/场景的连续性 | N2D-P11-MARTIAL-M02 |
| 复合招式/跨兵器组合 | 是否有剧本和人物能力依据、是否保持角色风格一致 | N2D-P11-MARTIAL-M02；群体组织转N2D-P11-MARTIAL-M05，超自然机制转N2D-ENTRY-P11-FANTASY |

`martial-combat-design/references/martial-combat-index.md#N2D-P11-MARTIAL-M04`不复制`martial-combat-design/references/movement-and-weapon-choreography.md#N2D-P11-MARTIAL-M02`的动作节拍、起止姿态、运动轨迹、身体发力链、兵器连续性和接触反馈规则。选定类别后，必须交由`martial-combat-design/references/movement-and-weapon-choreography.md#N2D-P11-MARTIAL-M02`完成动作构思；需要摄影表现时再调用`martial-combat-design/references/camera-and-impact.md#N2D-P11-MARTIAL-M03`与`cinematography-design/SKILL.md#N2D-ENTRY-P11-CAM`。

## 5. R1/R2/R3与风格分流

- **R1写实身体机制：** 真实格斗或写实身体动作机制归N2D-ENTRY-P11-REAL。不得因为某种招式名称看起来传统或武侠，就把现实格斗方法包装为MARTIAL。
- **R2武侠机制：** 以作品设定支持的武侠身法、兵器、招式和非超自然动作表现为主，由MARTIAL负责。R2不等于高燃、国漫、能量特效或固定武术门派。
- **R3超自然机制：** 法术、能量、法阵、法相、空间法则及超自然领域归N2D-ENTRY-P11-FANTASY。若一段场面由物理兵器动作进入超自然能力，按动作机制变化分段协作，不以整场题材替代判断。

风格媒介与动作机制是不同维度：真人写实、3D动画、水墨、二次元等视觉选择不能单独决定R1/R2/R3。

## 6. 与相邻模块的职责边界

| 资源/模块 | 正式职责 | N2D-P11-MARTIAL-M04不得替代 |
|---|---|---|
| N2D-P11-MARTIAL-M01 | 武侠核心构思、法则与导演判断 | 不重建战斗动机、赌注、核心法则 |
| N2D-P11-MARTIAL-M02 | 身法、兵器、动作节拍、动作连续性 | 不在N2D-P11-MARTIAL-M04重复动作编排 |
| N2D-P11-MARTIAL-M03 | 武侠动作摄影、冲击表现 | 不复制摄影机行为锁、摄影几何或冲击规则 |
| N2D-P11-MARTIAL-M05 | 多人交锋、群战组织 | 不建设多人站位或战线调度模板 |
| N2D-P11-MARTIAL-M06 | 输出模板与专业审查 | 不建立第二套审查/交付模板 |
| N2D-ENTRY-P11-CAM | 通用摄影几何、焦段、机位、光学、运镜 | 不提出竞争性的通用摄影规则 |
| N2D-ENTRY-P11-BLOCK | 场景空间、人物站位、路径、群像和道具交互状态 | 不把预设描述当成真实空间或状态 |
| N2D-ENTRY-P11-ACT | 角色表演、情绪、反应、对白表演 | 不以武学风格代替人物表演 |
| N2D-ENTRY-P11-FANTASY | 超自然能力、术法、能量、法阵/法相 | 不把修仙招式或元素法术纳入普通R2 |
| P10 | 人物、服饰、兵器、场景、风格等静态资产 | 不建立或覆盖资产母版 |
| `storyboard-development` N2D-P11-M07 | 动态世界状态和状态事件 | 不创建并行状态账 |
| P12 | 自然语言提示词、句法、模型契约、生成段 | 不输出模型参数或提示词模板作为N2D-P11-MARTIAL-M04规则 |

## 7. 设计与诊改的最小决策顺序

1. 核对正式剧本、角色设定、人物能力、`visual-asset-prompt-design`角色/兵器/场景资产及已确认风格。
2. 判定动作机制属于R1、R2还是R3；混合机制按具体段落拆分判断。
3. 检索角色风格候选及招式类别，选择与人物既有设定相容的资源；不因库中存在某项资源就强行加入。
4. 若需要环境交互，读取场景预设候选，再逐项核对实际场景是否确有对应物件、结构和状态。
5. 将招式类别与角色风格选择交给N2D-P11-MARTIAL-M02完成具体动作编排；摄影任务交N2D-P11-MARTIAL-M03/N2D-ENTRY-P11-CAM；多人交锋交N2D-P11-MARTIAL-M05/N2D-ENTRY-P11-BLOCK。
6. 检查是否改变角色能力、胜负、伤亡、兵器身份、场景拓扑或破坏结果；超出既有事实的内容必须取得授权。
7. 诊断/审查任务只输出证据、问题与责任源，不写回；只有获得明确修订授权后，才修改对应责任源并恢复原任务复验。

## 8. 安全与来源适配纪律

- 招式资源只用于影视动作构思与画面辨识，不转写成现实可执行的攻击、擒拿、关节控制、脆弱部位攻击、绞杀或致伤步骤。
- 来源中的固定距离、速度、半径、百分比、特效尺寸、角色画幅占比、镜头时长及模型参数不构成项目事实或硬性规则。
- 不复制来源中的角色姓名、角色身份、固定性格、专属兵器或绝对行为铁律作为本项目人物设定。
- 不把元素色、粒子、能量拖尾、符文或法阵当作普通武侠动作的默认视觉。
- 不将参考场景中的断碑、竹林、铁索、建筑、冰层、熔岩或其他物件自动视为可破坏、可攀爬、可踏蹬或可交互对象。
- 不把场景/风格预设转成`shot-prompt-design`投喂模板；`storyboard-development`保留结构化设计意图，`shot-prompt-design`按已核实模型契约编译。

## 9. 使用前自检

- [ ] 已读取本索引及本任务触发的完整`martial-combat-design/references/martial-combat-index.md#N2D-P11-MARTIAL-M04`资源。
- [ ] 已核对正式剧本、角色设定和`visual-asset-prompt-design`资产版本。
- [ ] 已区分动作机制R1/R2/R3与视觉媒介风格。
- [ ] 招式类别选择没有替代N2D-P11-MARTIAL-M02动作编排。
- [ ] 角色风格候选没有覆盖既有角色身份、能力、兵器或服饰。
- [ ] 场景预设没有替代`visual-asset-prompt-design`空间母版或N2D-P11-M07动态状态。
- [ ] 没有将来源固定数值、修仙特效、现实伤害步骤或模型参数迁入项目规则。
- [ ] 纯诊断/审查未写回；授权修订已回到责任源并按原任务复验。
