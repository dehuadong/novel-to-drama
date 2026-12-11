# 导演及横向专业技能八包实施设计（已确认）

依据 [专项研究](../research/p11-combat-specialist-engines-research.md) R01—R07，研究工单：[Issue #242](https://github.com/dehuadong/novel-to-drama/issues/242)；八包专业技能实施总工单：[Issue #244](https://github.com/dehuadong/novel-to-drama/issues/244)。本设计已确认，后续实施按 Issue #244 的分批任务与验收记录推进；本方案属于技能开发，不涉及作品创作。

## 1. 范围与架构
重构 storyboard-development，新增 acting-performance-design、cinematography-design、scene-blocking-design、editing-and-transition-design、realistic-combat-design、martial-combat-design、fantasy-combat-design，均位于 .agents/skills/。不新增纵向阶段。剪辑跨P11/P12/P13/P14调用，保留 audio-editing-design 名称及阶段交付职责。各包具备独立入口、设计、诊改、审查、完整专业资源、模板及案例。故事板、FACS、群像、光学及通用审查采用资源模块化，不再拆包。

## 2. 路由与任务契约
总控 description、横向路由及各阶段入口必须明确技能名、完整任务标识、实际资源路径及必读条件。直接专项任务不依赖整场任务完成或P0—P9状态；核对实际剧本、资产、场镜、版本及授权。整场导演协调专业包，混合动作按节拍和实际机制选择，不按题材硬选。非战斗超自然表现调用玄幻包。普通表演动作归表演包，非超自然动态环境归摄影与状态职责。仅诊断或审查不修改产物，授权修订才写回责任源。P12/P13/P14发现上游问题回责任包，使用既有 project affected 机制并恢复原任务，不自动回P9。
| 技能 | 入口 | 设计、诊改、审查任务 |
|---|---|---|
| acting-performance-design | N2D-ENTRY-P11-ACT | N2D-P11-ACT-T01、N2D-P11-ACT-T02、N2D-P11-ACT-T03 |
| cinematography-design | N2D-ENTRY-P11-CAM | N2D-P11-CAM-T01、N2D-P11-CAM-T02、N2D-P11-CAM-T03 |
| scene-blocking-design | N2D-ENTRY-P11-BLOCK | N2D-P11-BLOCK-T01、N2D-P11-BLOCK-T02、N2D-P11-BLOCK-T03 |
| editing-and-transition-design | N2D-ENTRY-P11-EDIT | N2D-P11-EDIT-T01、N2D-P11-EDIT-T02、N2D-P11-EDIT-T03 |
| realistic-combat-design | N2D-ENTRY-P11-REAL | N2D-P11-REAL-T01、N2D-P11-REAL-T02、N2D-P11-REAL-T03 |
| martial-combat-design | N2D-ENTRY-P11-MARTIAL | N2D-P11-MARTIAL-T01、N2D-P11-MARTIAL-T02、N2D-P11-MARTIAL-T03 |
| fantasy-combat-design | N2D-ENTRY-P11-FANTASY | N2D-P11-FANTASY-T01、N2D-P11-FANTASY-T02、N2D-P11-FANTASY-T03 |

## 3. 专业任务与模块提案
各包独立入口及任务标识见第2节。所有专业模块均须具备明确的设计、诊改及审查调用条件；诊改涉及具体专业问题时必须读取对应方法及审查资源。

| 模块完整标识 | 资源候选与必读条件 |
|---|---|
| N2D-P11-REAL-M01 | core.md：写实设计、诊改、审查均必读；R1核心七层 |
| N2D-P11-REAL-M02 | motion-and-feedback.md：复杂动作或接触反馈时必读；动力、物理、防守三态 |
| N2D-P11-REAL-M03 | camera.md：动作镜头设计时必读；写实摄影 |
| N2D-P11-REAL-M04 | style-library/：角色动作风格或组合设计时必读对应索引及资源；保留风格特征 |
| N2D-P11-REAL-M05 | multi-opponent.md：多人交锋必读 |
| N2D-P11-REAL-M06 | templates-and-review.md：设计输出及审查必读 |
| N2D-P11-MARTIAL-M01 | core.md：武侠设计、诊改、审查均必读 |
| N2D-P11-MARTIAL-M02 | choreography.md：武侠身法、兵器、动作编排时必读 |
| N2D-P11-MARTIAL-M03 | camera-and-impact.md：武侠镜头或冲击表现时必读 |
| N2D-P11-MARTIAL-M04 | moves-and-presets/：角色动作风格、兵器或场景交互设计时必读对应资源 |
| N2D-P11-MARTIAL-M05 | group-action.md：多人交锋必读 |
| N2D-P11-MARTIAL-M06 | templates-and-review.md：设计输出及审查必读 |
| N2D-P11-FANTASY-M01 | core.md：玄幻动作、斗法及非战斗术法设计、诊改、审查均必读 |
| N2D-P11-FANTASY-M02 | spell-and-energy.md：术法/能量动态表现必读；法术五件套、生命周期、四态、十三类元素分层资源 |
| N2D-P11-FANTASY-M03 | camera-and-close-action.md：玄幻镜头必读摄影部分；法武近身才读近身部分 |
| N2D-P11-FANTASY-M04 | domains-and-formations/：法阵、巨物、群体术法、大尺度时必读对应资源 |
| N2D-P11-FANTASY-M05 | battlefield.md：玄幻群战、形态变化或一镜到底群战时必读对应章节 |
| N2D-P11-FANTASY-M06 | arsenal-and-presets/：神通、角色动作签名或场景表现设计时必读对应资源 |
| N2D-P11-FANTASY-M07 | templates-and-review.md：设计输出及审查必读 |

表中模块为导航分组，不意味着将原资源全文压缩成单文件。每个模块下具体文件、模板和触发条件由条款级映射确定；不允许仅凭概括替代完整专业方法。影视动作资源保留可见表演、风格、虚构机制，不引入现实伤害操作教程。


### 其他四包模块及必读条件
| 完整模块标识 | 专业方法及触发 |
|---|---|
| N2D-P11-ACT-M01 | 表演核心五支柱；表演任务必读 |
| N2D-P11-ACT-M02 | 档案、身体事务；角色表演设计必读 |
| N2D-P11-ACT-M03 | 对白、听戏、反应；对话任务必读 |
| N2D-P11-ACT-M04 | 情绪递进、程式；关键情绪或程式表演必读 |
| N2D-P11-ACT-M05 | FACS工作流、字典、26组配方；精细表情或关键细微情绪必读对应资源 |
| N2D-P11-ACT-M06 | 表演模板及认症复验；交付、诊改、审查必读 |
| N2D-P11-CAM-M01 | 四轴八档、摄影任务；摄影任务必读 |
| N2D-P11-CAM-M02 | 摄影几何、轴线；机位及空间投影设计必读 |
| N2D-P11-CAM-M03 | 光学、焦段、景深、焦点；镜头光学设计必读 |
| N2D-P11-CAM-M04 | 运镜范式；运动镜头设计必读 |
| N2D-P11-CAM-M05 | 构图、空间、画幅；构图及取景设计必读 |
| N2D-P11-CAM-M06 | 光影、色彩、质感；摄影光影设计必读，继承P10风格 |
| N2D-P11-CAM-M07 | 摄影模板及诊改；交付、诊改、审查必读 |
| N2D-P11-BLOCK-M01 | 调度核心；调度任务必读 |
| N2D-P11-BLOCK-M02 | 平面、初始位、路径、S0—S4；站位路径必读，复杂空间调用N2D-P10-M08 |
| N2D-P11-BLOCK-M03 | 权力几何；权力、亲疏、对峙设计必读 |
| N2D-P11-BLOCK-M04 | 对话群像、A/B/C、R/P/S、错峰；多人互动必读对应资源 |
| N2D-P11-BLOCK-M05 | 道具实例、承托、转交；关键道具交互必读 |
| N2D-P11-BLOCK-M06 | 空间连续性；跨镜空间及调度审查必读 |
| N2D-P11-BLOCK-M07 | 调度模板及诊改；交付、诊改、审查必读 |
| N2D-P11-EDIT-M01 | 四策略、切点许可、禁切区；剪辑任务必读 |
| N2D-P11-EDIT-M02 | 五维组接、节奏、省略；组接节奏设计必读 |
| N2D-P11-EDIT-M03 | 基础六式、创意转场库；转场设计必读 |
| N2D-P11-EDIT-M04 | 边界、隐藏缝、状态；跨镜或生成段衔接必读 |
| N2D-P11-EDIT-M05 | J/L切、声桥、静默、对白保护；声画剪辑必读 |
| N2D-P11-EDIT-M06 | 剪辑模板及诊改；交付、诊改、审查必读 |

## 4. 共享资源与机械装配
共享候选路径为 storyboard-development/references/shared/world-state-contract.md、professional-review-contract.md、combat-construction-and-load.md；通用摄影归 cinematography-design/references/，群像归 scene-blocking-design/references/crowd/，剪辑归 editing-and-transition-design/references/，动作转译归 shot-prompt-design/references/。各路径以 .agents/skills/ 为根。具体文件及锚点由I01条款映射确定。共享资源不是独立技能。允许必要重复强化，不复制竞争流程。每包入口自行声明共享资源及触发，不假定总控已读。沿用 task-definitions.json、resource-registry.json、required_resources、conditional_resources、context_choices 和资源依赖；注册实际文件/锚点而非目录摘要。混合场次允许多包，不用互斥题材枚举。检查 n2d_resources.py extract 的专业锚点边界及 include_nested_anchors，检查 validate_skills.py 与测试的编号假设；必要时最小修正，不新建调度器或注册schema。测试精确截取、无串读、条件装配、依赖无环及独立任务无整场强制依赖。

## 5. 迁移与产物边界
保留并深化 N2D-P11-M01 导演决策、N2D-P11-M07 世界状态、N2D-P11-M08 故事板、N2D-P11-M09 整场审查；保留 N2D-P11-T01、N2D-P11-T02、N2D-P11-T03、N2D-P11-T04、N2D-P11-T05 的协调与交付职责。
| 旧模块 | 迁移目标 |
|---|---|
| N2D-P11-M02 | 场面调度、统一状态 |
| N2D-P11-M03 | 表演、专项动作 |
| N2D-P11-M04 | 摄影、剪辑 |
| N2D-P11-M05 | 三动作包及共享构思 |
| N2D-P11-M06 | 玄幻、摄影及状态 |
逐条迁移有效方法、模板、范例及触发条件，接线并验证后删除旧独立模块、文件、注册及有效调用引用，不留兼容简化入口。分批开发期间旧路径维持main可用。I02—I09在同一实施集成分支上通过独立PR逐批验收，未完成的专业包不进入main可发现技能目录；各批基于最新集成分支并核对main变化。I10完成原子切换，I11集成验收后以独立发布PR合入main。不得仅以未注册或description弱化作为禁止发现的保证。N2D-P12-M06 保留生成边界转译，N2D-P13-M04 保留后期声画预算与阶段协调，剪辑专业方法迁出。N2D-P12-M01 模型能力、N2D-P12-M02 生成段、N2D-P12-M05 七段式、N2D-P12-M07 声画、N2D-P12-M08 审查保持职责；P14调用专业审查。
P11沿现有 scenes/beats/shots/phases/instances/state_events/panels/actions 及 camera、beat_refs、state_event_refs、source_refs、projection_ref；表演档案先使用既有文字源稿关联资产ID，P13沿 edit_link 等现有记录。I01核对字段、模板、版本与实际产物路径，不假定所有细节已有结构字段，不新增平行台账。P10固定资产与空间，P11动态世界状态，摄影投影与世界事实分离；P12生成段不等于剪辑点。故事板保留生产面板、剧情推演、人工预演、线稿、动作相位映射及重编，面板不隐式创建切点。计划素材合法，不强制实图。P11整场审查、各包专业审查、P14综合验收分工，机械检查不代替语义判断。

## 6. 实施批次
设计经用户确认并合并后，从最新main创建实施集成分支，分批独立PR以该分支为目标，每批关联Issue及验收项；最终发布PR以main为目标。
| 批次 | 范围 | 验收 |
|---|---|---|
| I01 | R01—R07去重资源清单、条款级映射、旧五模块能力及字段映射、机械锚点设计 | 每项来源章节、目标文件、完整方法/模板、触发、适配或排除理由；未映射资源不得实施 |
| I02 | 写实动作包 | 写实单人、多人、局部诊改及模板 |
| I03 | 武侠动作包 | 身法、兵器、节奏、摄影及模板 |
| I04 | 玄幻术法包 | 非战斗术法、远程、小尺度、法阵、群战 |
| I05 | 人物表演包 | 五支柱、听戏、FACS触发、群像协作 |
| I06 | 摄影包 | 四轴八档、光学、运镜、构图及风格继承 |
| I07 | 场面调度包 | 狭室、群像、道具、合法越轴及状态 |
| I08 | 剪辑转场包 | 四策略、隐藏缝、生成专用边界、J/L切 |
| I09 | 整场导演、故事板、共享审查资源 | 统一场镜状态、面板映射、专业诊改 |
| I10 | 总控、P11/P12/P13/P14、注册及机械接线，旧五模块删除 | 原子切换、无旧路径、直接调用、混合场、回退恢复 |
| I11 | 七维集成验收 | 合成场景及现有测试回归，不修改作品 |
I01确定共享资源依赖图及先行建设清单；I02开始前须在集成分支通过独立先行PR完成三个动作包所依赖的通用摄影核心、动作构思与负载、世界状态及审查契约，后续I06/I09深化时复核已用接口，不重复建设。I02—I09构建包时使用已验收共享资源，未正式接线前不宣称新执行链可用。每批检查依赖及main实际内容。不得将资源目录级研究当作全文迁移完成。

## 7. 七维验收矩阵
依据 [七维审查框架](../standards/skill-system-comprehensive-audit-framework.md)。
| 维度 | 验收证据 |
|---|---|
| 能力定义 | 八包description与入口覆盖设计、诊改、审查及非战斗术法；无职责重叠执行路径 |
| 纵向流程 | 独立剧本进入制作；P11整场、P12编译、P13声画、P14交付不改变阶段契约 |
| 横向路由 | 自然语言专项任务、混合动作、P12反馈、P13剪辑修订、纯审查无写回 |
| 锚点与装配 | 全部完整ID、实际资源、嵌套截取、条件真/假、依赖无环；FACS/群像/复杂空间正反触发 |
| 专业规则一致性 | 逐条来源映射、完整模板、冲突裁决、无固定未核实模型参数、无强制实图 |
| 职责与事实源 | 固定资产/动态状态/摄影投影/生成边界/剪辑点分离；版本影响与原任务恢复 |
| 测试有效性 | 合成正反例、实际资源内容断言、旧路径删除检查、回归测试；不以CI证明艺术质量 |
设计审查与实施验收区分：本矩阵为验收要求，实施证据由Issue/PR记录。专业质量审查不等于技能开发七维审查。

## 8. 非目标
不新增阶段、不迁移历史作品、不修改剧本、不要求真实图像视频、不强制首尾帧、不采纳未经核实模型限制或固定配额、不重构P0—P9及无关P10/P12/P13/P14能力。真实成片效果不作为当前文本验收的虚假证明。
