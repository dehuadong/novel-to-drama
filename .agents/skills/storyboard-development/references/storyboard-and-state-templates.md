# 分镜、世界状态与故事板模板


## N2D-P11-M07｜分镜与世界状态

### 职责、主产物与事实源

完整逐镜文字分镜是`storyboard-development`的主产物。N2D-P11-M07维护场、节拍、镜头、动作、动作相位、实体实例及状态事件之间的引用关系，并以场入口快照和有依据的状态事件推导场内后续状态及出口状态。它不另建人物账、道具账、空间账、群像账或连续性台账；正式状态仍写入`storyboard-development`既有分镜源稿或既有文件。

各层对象不可互相替代：

- **场（scene）**：剧本中的连续戏剧空间/时空单元及其入口条件。场拥有入口状态上下文；跨场哪些事实继承，必须按剧本事实和已确认状态判断。
- **节拍（beat）**：场内叙事任务、信息变化或行动结果的组织单位。节拍引用剧本原文定位并承接导演意图；它不是镜头、动作相位、面板或生成段。
- **镜头（shot）**：摄影机连续观察的一段镜头设计，是逐镜主稿和摄影投影的主要单位。镜头属于一个场，可引用一个或多个节拍；不得凭面板数量或生成段数量推断镜头数。
- **动作（action）**：故事世界中的行为/行动对象。动作可跨镜头、节拍或相位持续；动作ID只标识行动，不代表状态事件已经发生。动作结果须由可见行为、剧本事实或已确认机制支持。
- **动作相位（phase）**：同一动作或镜头内可观察的阶段/时刻，例如起始、过程、接触、顶点、结果、反应、出口。相位可映射一个或多个镜头；不是切点，也不是必填的七步清单。
- **实体实例（instance）**：故事世界中被追踪的具体人物、道具或其他可变实体。资产身份/静态基准由`visual-asset-prompt-design`提供；实例引用必须稳定，不能因同名、同演员或外观相似而合并两个实体。
- **状态事件（state_event）**：对某一实体实例的已确认动态变化，具有前态、变化原因、后态和故事内生效顺序。事件引用镜头或相位作为可观察/可定位依据；它不是镜头描述的同义重复。
- **故事板面板（panel）**：对镜头、节拍或相位的视觉化观察/预演表达。面板是呈现载体，不自动产生新事实、动作、镜头或剪辑点。
- **生成段（generation segment）**：`shot-prompt-design`为模型执行、时间域和素材接线建立的下游单元。一个生成段可覆盖一个或多个已批准镜头/相位；生成段边界不改变`storyboard-development`世界状态，也不等于剪辑点。

### 职责边界与协作

| 内容 | 唯一责任源 | N2D-P11-M07的处理方式 |
|---|---|---|
| 人物/场景/道具身份、造型、固定拓扑、材质及静态VFX资产 | `visual-asset-prompt-design`相应资产与版本 | 引用资产ID/版本；不复制资产母版，不把动态变化写回静态资产 |
| 场入口、动态世界状态、状态事件及可推导出口 | `storyboard-development` N2D-P11-M07 / TPL-STATE | 维护唯一动态事实源；确认事件依据、顺序和继承范围 |
| 导演叙事专业依据（读本、视角/聚焦、观众信息/悬念、戏剧行动/节拍、张力、时空、视觉修辞、类型媒介、VO/OS） | DIR 对应专业任务及其版本化交付 | 引用专业结论及适用范围；不在 N2D-P11-M07 重做叙事分析 |
| 整场导演目标、节拍组织、跨专业协调与获准切点 | `storyboard-development` N2D-P11-M01及明确导演授权 | 承接已批准的导演整合决定并映射到既有场/节拍/镜头；不重新判断 DIR 专业问题或擅自批准切点 |
| 人物表演、动作机制、空间调度、摄影及剪辑专业方案 | ACT、REAL/MARTIAL/FANTASY、BLOCK、CAM、EDIT各自专业源 | 接收专业输入并建立准确引用；不代替专业判据 |
| 摄影机位置、画框可见性、景别、光学及画面投影 | CAM专业源；空间事实由`visual-asset-prompt-design`/BLOCK提供 | 记录或引用摄影投影；不把画框变化当作世界状态变化 |
| 生成段、时间区间、模型能力、提示词编译与参考接线 | `shot-prompt-design` | 输出已批准镜头/相位/状态引用；不在N2D-P11-M07内定义`shot-prompt-design`时间域 |
| 后期配音、音效、音乐及混音 | `audio-editing-design` | 仅提供镜头/动作/声源事实引用，不建立声音Cue或音轨台账 |
| 跨阶段交付审查 | `ai-production-prompt-development` | 提供可追溯源稿与未决状态；不授予状态写回权 |

专业包可以提出状态变更，但建议不是事实。动态状态正式写回由N2D-P11-M07责任方维护；涉及静态资产错误回`visual-asset-prompt-design`，剧本事实/结果不明确则提交剧本责任方或用户裁定。跨专业共同使用既有世界状态接口与审查契约，不复制状态副本。

### 场入口、事件与出口推导

#### 1. 场入口快照

场入口快照是该场开始时仍然有效、且会影响本场叙事/调度/摄影/动作连续性的状态基线。只列本场确实需要追踪的项目，不重复`visual-asset-prompt-design`资产档案，也不为了填满字段而编造信息。

按实际需要记录或引用：

- 人物实例：身份/造型资产版本、已确认伤损、位置、朝向、姿态、当前事务及相关持物；
- 道具实例：稳定实例身份、当前持有者/手位，或已确认的承托面、落点、穿戴/连接状态；
- 空间可变事实：已移动的家具、打开/关闭的门窗、可改变的障碍物及其当前状态；
- 持续效果：已有机制明确且跨镜仍有效的术法/特效、环境变化或其他持续状态；
- 其他对本场动作因果或连续性有直接影响的已确认事实。

静态建筑结构、固定陈设、人物固有外观和道具资产身份引用`visual-asset-prompt-design`；新场景的固定拓扑与摄影轴线不得从上一场的画面左右关系推断。跨场继承身份、伤损、持物等仍有效事实；进入新空间时重新定位人物、道具及轴线。时空省略、换场移动或状态重置必须有剧本/既有事件依据。

#### 2. 状态事件的因果完整性

每个正式事件至少能从既有模板表达并追溯以下语义：事件定位（镜/相位）、实体实例、前态、可见动作/原因、后态、生效顺序及后续继承范围。该清单解释既有模板，不是新增schema字段。

- **前态**必须来自场入口或此前已确认且已生效的事件；缺失/未知不得补猜。
- **原因**必须是剧本明确事件、画面可见行为或已确认的专业机制；摄影构图、剪辑提案、生成模型要求本身不是原因。
- **后态**必须是原因可推导的结果。若动作尚未完成、接触尚未成立或结果仍不确定，保留中间态/未验证状态，不提前写成最终状态。
- **生效顺序**按故事内实际先后排列，不按文件行序、面板顺序、剪辑顺序或生成段顺序代替。多个事件先后影响同一实体时，后一个事件的前态必须与前一有效事件的后态相容。
- **事件原子性**：一个事件包含的多个字段变化应有共同因果；若其中一项前提不成立，不得只应用一半并声称事件完成。
- **无变化**不登记空事件；未知不等于不变；解除/消失/离场也必须有依据，不得把“未出现在画面”解释成状态解除。
- **事件跨镜/相位**时，明确它实际发生或完成的可观察位置；不要把动作开始镜、接触镜、结果镜混为一个不分时序的瞬间。

#### 3. 出口与中间态

场出口状态由入口快照加按故事顺序有效应用的事件推导。只在下游边界确有需要、且既有产物要求时记录边界快照；不得复制一份全量状态表。

对每个被追踪实例，结论应区分：

- **已确认变化**：有完整前态、原因、后态和顺序，事件可应用；
- **已确认不变**：有依据证明该期间未发生相关变化；不能仅因没有事件记录就推断不变；
- **未知/未验证**：当前资料不能确认状态或事件是否发生，保留最后一个已确认状态并明确未知区间；
- **中间态**：行为仍在进行或物理/机制结果尚未完成，例如接收者正在接近道具但尚未接稳；
- **解除/终止**：持续效果、连接或约束已通过明确事件解除；不能把暂时不可见当作解除；
- **跨场继承**：只继承仍有效且有依据的事实；新空间的位置、轴线和局部关系按新场入口重新建立。

### 镜头、动作相位与摄影投影

逐镜文字分镜是主数据源。镜头主稿应先明确叙事任务和镜头连续观察内容，再写摄影机位、画面可见性、表演/动作、声音意图、状态事件引用及切点/连续运动意图。不得把状态字段写成镜头画面描述的重复副本。

镜头、相位和面板的关系按真实内容明确引用：

- 一个镜头可以没有动作相位（静态观察镜头），也可以包含多个相位；
- 一个动作可以跨多个镜头或节拍；同一相位也可被多个镜头从不同视点观察；
- 一个面板可引用镜头、相位或节拍作为来源；面板可用于生产故事板、剧情推演、人工预演、线稿或动作预演；
- 一镜多面板不意味着多镜；多个面板不自动授权切镜；面板边界不构成剪辑点；
- 只有导演/剪辑责任方确认的切点或连续运动意图才决定叙事剪辑关系；`shot-prompt-design`生成段切分不替代该决定。

摄影投影是世界事实在某一摄影机视点下的可见子集。镜头记录画内/画外、遮挡、视线、画框边界和机位观察方向；世界状态仍由 `storyboard-development` 维护。人物/道具画外或被遮挡，只能说明当前不可见，不代表离场、消失、被拿走或状态重置。摄影机改变位置、焦段、景别、焦点或构图，可改变可见性而不改变世界事实。若投影与状态源冲突，先核对机位、空间和事件时序，不得直接改写状态事实来迎合画面。

### 镜级状态

镜头入口状态由所属场的有效入口快照及此前已生效事件推导，不为每个镜头复制全量状态。镜头只引用本镜实际发生或需要核对的状态事件；没有变化时不创建空事件。若某项事实在镜头开始时仍未知，镜头不得把它默认为初始值。

逐镜填写时，至少核对：
- 镜头所属场与节拍引用是否明确，镜头观察的是哪个故事时刻；
- 角色/道具实例是否与场入口及此前事件为同一实例；
- 镜头起始时有效的持有、姿态、位置、伤损及持续效果是否可由入口和事件推导；
- 本镜可见的动作/接触/反应是否真的使状态变化生效，或只是状态变化的准备过程；
- 镜头结束时哪些变化已完成、哪些仍为中间态、哪些因遮挡或省略而未验证；
- 摄影机投影是否只改变可见性，而没有被误写为人物/道具移动或离场。

同一动作跨镜时，前镜出口与后镜入口必须在故事事实层连续；如两镜之间存在省略，说明其依据及可确认边界。不得以“下一镜画面如此”反向补造上一镜未发生的事件。

### 现有结构化字段：支持边界与使用规则

当前 <SKILLS_DIR>/storyboard-development/scripts/production_storyboard.py 的结构校验实际识别以下顶层集合及引用字段。它只验证显式结构和引用，不推断专业语义：

| 对象 | 当前实际读取/校验的字段 | 当前检查内容 |
|---|---|---|
| scenes | id | 场对象ID唯一；当前校验器不校验场入口快照的内部字段 |
| beats | id、scene_ref、script_refs、narrative_function、action_refs | 场引用存在；剧本定位非空；叙事任务非空；动作引用可解析 |
| shots | id、scene_ref、beat_refs、camera、planned_duration、state_event_refs | 场/节拍/事件引用可解析；必须有节拍映射和非空camera对象；时长为非负数 |
| phases | id、shot_refs、state_event_refs、action_ref、interval | 镜头/事件/动作引用可解析；必须映射镜头；interval若存在须为对象；允许相位时间区间重叠 |
| actions | 字符串ID，或含字符串id的对象 | 只收集/校验动作ID；不校验动作对象的其他语义字段 |
| instances | id | 实体实例ID唯一；当前校验器不校验实例状态快照的内部字段 |
| state_events | id、instance_ref、changes、source_locator、story_order、shot_or_phase_ref | 实例引用存在；changes为非空对象；来源定位非空对象；story_order为非负整数；镜头/相位引用有效且存在反向事件引用 |
| panels | id、source_refs、projection_ref、selection_kind、creates_cut | 来源必须明确引用shot/phase/beat；投影引用若提供须有效；selection_kind限已实现枚举；creates_cut=true会报隐式切点错误 |

当前代码没有证明或保证以下内容：scene入口快照的内部字段语义；`visual-asset-prompt-design`资产版本与实例身份的业务一致性；camera对象内部结构及摄影几何；changes中每个状态字段的业务类型/单位；实体实例在不同场景间的身份同一性；事件因果是否真实；story_order是否符合剧情；动作与事件的完整时间关系；跨场继承的正确性；投影是否忠实于世界状态；`shot-prompt-design`生成段映射或剪辑点批准。以上必须通过`storyboard-development/references/storyboard-and-state-templates.md#N2D-P11-M07`文本源稿、专业方法和人工语义推演核验，不得宣称已由脚本验证。

<SKILLS_DIR>/storyboard-director/scripts/production_resources.py 的 extract 及当前资源注册只负责按锚点截取资源正文，不验证状态语义。`storyboard-development/references/storyboard-and-state-templates.md#N2D-P11-M07`资源注册为 n2d-p11-m07，目标锚点为 `storyboard-development/references/storyboard-and-state-templates.md#N2D-P11-M07`，include_nested_anchors=true；N2D-P11-M08为独立注册项，位于 `storyboard-development/references/storyboard-and-previs.md`；两者必须分别提取并确认边界不串入相邻模块。

### N2D-P11-TPL-SHOT｜逐镜主模板

场ID/节拍ID｜镜ID｜预计时长（预算）及剪辑顺序｜叙事任务｜景别｜摄影机位置/观察方向/高度｜必要焦段与景深｜起幅构图及可见主体/背景｜主运镜目标、路径、速度及终幅｜表演/动作起势、过程、接触、结果及反应｜原台词/说话者/对象/画内外/演法/实际发声区间及相应动作相位/语义气口｜环境声/动作声/必要声桥｜状态事件引用｜切点或连续运动意图。

字段按适用性填写；无台词、无动作、无光线变化时不虚构。时长标记为估算或预算，未经实际制作和测量不得称为实测。台词保持获准原文；标点不是动作时间戳。镜头状态事件引用只引用已存在的正式事件，不在镜头行内另写一份独立状态账。

**为下游转译保留事实。** 调度写入口世界位置、朝向、姿态、占手与遮挡，并写明本段变化；表演与动作写可见起势、接触、承重、释放、惯性与结果；摄影写机位、视线与投影；声音写声源、发声窗及画内/画外和后期归属。不要以“按P11入口站位”“由P11/P12处理”“交P12”“见前文”等岗位安排或流程指代代替这些事实，也不只写“身份与当前造型职责”“天然真实”之类空标签。阶段、任务和交接安排只写在管理区。P11不写视频九栏正文，但交付给下游的事实必须让下游不猜也能转译。

**I03 固定交付字段（覆盖上列摘要为最低格式）**：每场人读 MD 按 §5.1 固定场头（SC ID/剧情标题、导演意图与节拍、`visual-asset-prompt-design` 图号/中文名清单、空间与初始站位、§4.3 白模触发结果及固定图号、场景光影基准、逐镜、场出口）；每镜按固定顺序必须出现以下字段、不得删栏或用“按需/同上”代替：
`时间预算 / 叙事任务 / 摄影：景别｜等效焦段｜机位与角度｜运镜及其用途 / 构图 / 调度 / 表演与动作 / 光影 / 声音 / 台词 / 剪辑`。固定镜写固定、静态写原位、空镜写环境主体与无人、无台词写“无”、无光变写继承光源与可见影调。时间预算为估算，不称实测。`visual-asset-prompt-design` 图号/中文名不新增、不重排；§4.3 WB01—WB07 命中场必须有匹配 WHITE-EMPTY/WHITE-BLOCK 目标引用，`storyboard-development` 不另写白模出图稿；缺目标回 P10-T04。台词原文逐字保留；每句写说话人、对象、原文、演法、实际发声区间及相应动作相位，按需交代听者反应、气口和后续动作；缺导演依据时 `shot-prompt-design` 不增编。普通主要中文对白4.5字/秒初估，仅普通短促未指定演法次要对白可用6字/秒，指定演法另留时间；逐句给字数/语速/气口与发声窗预算。专业成果必须实际进入场头/镜头正文并在 JSON 记来源引用及正文定位，不只记“已调用”。


#### 声音意图的按需表达

“环境声/动作声/必要声桥”沿用逐镜主模板中的现有字段，不另增列。只在声音的空间关系、物理来源或跨镜延续会影响叙事理解、表演反应或后续生成可读性时，补充以下信息；普通镜头不必逐项填写：

- **声源与可见性**：声音来自谁/何物/何种环境；属于画内、画外还是暂不可见声源。只有剧本或场景事实支持时才指定声源，不为营造氛围擅自增加敲门、鸟鸣、兵器声等事件。
- **空间关系**：按需要说明声源相对人物或摄影机的方向、远近、遮挡及所在空间。优先用门外、廊下、人物身后、隔墙另一侧等场景地标描述；未知距离保持相对描述，不编造米数、方位角或声学测量。
- **移动与听者反应**：声源是否接近、远离、经过或停止；人物是否听见、转头、停顿或继续原有动作。声音变化与表演反应应有因果依据，不强制所有人物同步反应。
- **物理反馈**：仅当动作声音对观众理解动作有帮助时，描述接触材质、重量感、速度/力度及其可听结果，例如木底鞋踏在石阶上的清脆硬响、重物落在厚布上的闷响。不要把材质形容词扩展成固定音效库或混音参数。
- **环境连续性与声桥**：标明持续雨声、风声、人群底噪等在切镜后延续、变化或中断；如声源移动或空间改变，说明听感变化的叙事原因。镜头切换不自动令持续声音重置，也不要求每次切镜都另写声桥。

示例（原创结构示例，非作品事实）：
- 画外声源：人物在室内听见门外廊下的脚步由远及近，脚步停在门前；镜头仍留在人物反应上，不虚构敲门声。
- 材质反馈：人物将木匣轻放在石桌上，短促硬质接触声与落稳动作同步；不额外指定音量或均衡参数。
- 跨镜连续：雨声从室内人物镜延续到门外空镜；切镜后只因门窗遮挡和空间视点变化而调整描述，不另造一场降雨。

`storyboard-development` 在此记录镜头/场景需要观众听见什么、声源关系及其叙事作用，不编写完整后期音轨或混音方案。生成段内声音事件由`shot-prompt-design`的N2D-P12-M07承接；独立后期配音、音效、音乐及剪辑处理由`audio-editing-design`的N2D-P13-M01、N2D-P13-M02、N2D-P13-M03、N2D-P13-M04负责。`storyboard-development` 不得复制这些阶段的声音台账，也不指定固定dB、电平、声道或混音门限。

### N2D-P11-TPL-STATE｜状态事件模板

场入口快照：有效人物身份/造型/伤损、位置/朝向/姿态、道具实例/持有者/手位/落点、空间可变物及持续特效（仅列当前适用项）。
事件：镜/相位ID｜实体ID｜前态｜可见动作/原因｜后态｜生效顺序｜后续继承范围。
场末及必要边界快照由入口+事件推导。交接物品须先由接收者拿稳再由原持有者松手；放置物品须接触承托面；离手须有可推导落点。状态变化必须有可见原因或剧本已明确的机制。若事件存在未验证前态、原因、后态或顺序，不得将其作为已确认出口事实。

#### 状态事件填写与生效规则

1. **先定实体，再写变化**：事件引用稳定实体实例；资产ID/版本用于确认静态身份，实例ID用于区分本场中被追踪的具体实体。不可把“同一角色的另一个道具”或“同款道具”合并为同一实例。
2. **先读取当前有效前态**：从场入口和此前已确认事件取得；未知字段保留未知，不得用常识补值。
3. **写清可见原因**：描述发生变化的实际行为/机制及其可观察证据；纯摄影遮挡、镜头切换、剪辑省略、面板顺序或生成段切分不是状态事件。
4. **确认生效点**：接触、接稳、松手、落地、解除等不同结果可能发生在不同相位；按故事内真实顺序分别表达，不能把尚未完成的动作提前写成完成态。
5. **核对前后态一致**：同一实体后续事件的前态必须与前一已生效事件的后态一致；若存在并行或重叠动作，必须说明可并存的事实依据，不能按文件顺序掩盖冲突。
6. **推导出口**：按生效顺序应用有效事件；任何冲突或未知均保留为未验证，不得用最后一条文字覆盖前态冲突。
7. **标记继承范围**：跨镜/跨场仍有效的事实继续继承；只在当前镜头可见的摄影信息不进入世界状态；已解除的状态须有明确解除事件。

### N2D-P11-TPL-SPACE｜空间与群像模板

场ID/资产版本｜固定方位基准与垂直层级｜门窗/通道/障碍/固定物/真实光源｜人物初始位置（双地标、朝向、视线、姿态、手位、事务）｜群体区域与实际人数/密度（区分在场与入画）｜关键道具实例及承托｜主要轴线及机位可用区｜节拍中的路径/阻挡/接触/落点｜场末有效变化。

静态建筑、固定陈设、资产身份与风格引用`visual-asset-prompt-design`，不复制资产全文；复杂空间调用`visual-asset-prompt-design`白模唯一模板的条件仍按`visual-asset-prompt-design`既有规则。无真实图可用文字或二维平面描述，不阻塞文字分镜。不得虚构地理北、精确距离或测绘数据；未知距离用相对地标描述。

空间/群像填写应区分：
- **实际在场**：故事空间中确实存在的角色/群体，即使当前不入画；
- **当前入画**：摄影机视野内可见的主体，不等于全部在场人员；
- **画外但可感知**：位于当前画框外，可能被画内人物听见/看见/感知；是否被人物感知须有距离、遮挡、注意力和信息可达性依据；
- **离场/进入**：只有实际路径或剧本明确的时空变化才能改变在场状态，不能由镜头取景推断。
群体人数/密度只记录已知或有依据的估算，区分实数、估算与未知；不把画面可见人数当作场内总人数。

### 原创正反判例：状态边界

以下为结构判据，不属于作品事实，不增加 schema，也不表示生成媒体。须依已确认的动作和生效顺序写前态、过程和出口，不能为填模板补造。

| 情形 | 正判据 | 反例 |
|---|---|---|
| 道具交接 | 甲仍持有 → 乙承托 → 甲撤回后乙独立持有；承托与松手按实际动作分开，无共同承托阶段不硬造 | 递出即写乙持有，之后无依据回退到甲 |
| 跨镜、跨生成段推门 | 手触门把 → 门开启中间态 → 全开；镜序与门态不因 `shot-prompt-design` 拆段重置 | 段界把门态重置为关闭或未知 |
| 画外人物 | 门外人物不入画仍在场；声音与路径须有依据，未入画不新建实例 | 单人近景把画外者写成离场 |
| 摄影投影改变 | 机位或遮挡变化可让未移动的乙入画；世界状态不变，不生成位移事件 | 把乙入画写成从门外走进来 |
| 未知、解除、不变 | 仅遮挡是可见性未知；明确熄灭或解除才终止；没有变化证据不等于不变 | 看不到即登记解除；无事件即认定不变 |
| 跨场继承 | 身份、服装、伤损、持物可继承；新场位置、朝向、轴线重定位 | 以旧场画面左右替代新场空间，换场清空伤损 |
| 合法省略 | 动作与结果足以确认时可记录收纳等结果；不足以确认则留未知 | 为填表补造伸手、接信或落地事件 |

故事板与预演是否需要制作、做哪些类型，由 N2D-P11-T04 在阶段入口确认；确认后的方法见 `storyboard-and-previs.md#N2D-P11-M08`，此处不重复选择规则。


### 七态动作相位库

动作相位可从起始、过程、接触、顶点、结果、反应、出口中选择。它们用于描述可见变化，不是七镜要求，也不强制每个动作具备全部状态。一个长镜可以包含多个相位；多个面板仍可映射到同一镜头。无动作的静态镜头不强制建立动作相位。

## N2D-P11-M09｜内容审查与局部返工

### 1. 职责、入口与必读规则

`storyboard-development/references/storyboard-and-state-templates.md#N2D-P11-M09`负责`storyboard-development`整场审查的范围组织、九项审查域分配、专业结论汇总、跨专业冲突协调及局部返工编排。它不拥有各专业判据，不代替专业包执行诊断/审查，不是统一评分器、第二套问题数据库、状态机或事实台账。专业结论必须由对应责任包按自己的完整方法作出。

所有`storyboard-development/references/storyboard-and-state-templates.md#N2D-P11-M09`整场审查、跨专业协调和局部返工任务必须完整读取本节、`storyboard-development/references/professional-review-contract.md#N2D-P11-PROFESSIONAL-REVIEW-CONTRACT` 及本次实际被审对象和版本。按实际审查域读取下表指定的专业方法与事实源；不适用的审查域说明不触发依据，不无差别装配全部专业包。

- 涉及导演叙事判断时，调用 ``director-narrative-design/SKILL.md#N2D-P11-DIR-T03``；涉及整场导演目标、节拍组织或切点授权时读取 `storyboard-development/references/director-decision-and-beats.md#N2D-P11-M01`。
- 涉及逐镜、动作相位、动态状态或实例时读取本文件 ``storyboard-development/references/storyboard-and-state-templates.md#N2D-P11-M07``、``storyboard-development/references/storyboard-and-state-templates.md#N2D-P11-TPL-SHOT``、``storyboard-development/references/storyboard-and-state-templates.md#N2D-P11-TPL-STATE``及 `storyboard-development/references/world-state-contract.md#N2D-P11-WORLD-STATE-CONTRACT`。
- 涉及面板、线稿或预演时读取 `storyboard-and-previs.md#N2D-P11-M08` 及 `storyboard-and-previs.md#N2D-P11-TPL-PANEL`。
- 涉及ACT/CAM/BLOCK/EDIT/REAL/MARTIAL/FANTASY判据时，调用对应专业T03或诊断任务，并读取 ``acting-performance-design/references/templates-and-review.md#N2D-P11-ACT-M06``、``cinematography-design/references/templates-and-review.md#N2D-P11-CAM-M07``、``scene-blocking-design/references/blocking-templates-and-review.md#N2D-P11-BLOCK-M07``、``editing-and-transition-design/references/editing-templates-and-review.md#N2D-P11-EDIT-M06``、``realistic-combat-design/references/templates-and-review.md#N2D-P11-REAL-M06``、``martial-combat-design/references/templates-and-review.md#N2D-P11-MARTIAL-M06``、``fantasy-combat-design/references/templates-and-review.md#N2D-P11-FANTASY-M07``、``director-narrative-design/references/narrative-review-and-cases.md#N2D-P11-DIR-M10`` 中本次适用的方法；不得用 ``storyboard-development/references/storyboard-and-state-templates.md#N2D-P11-M09`` 摘要替代。
- 涉及生成段、模型契约或提示词质量时，交`shot-prompt-design`对应任务及 ``shot-prompt-design/references/prompt-quality-review.md#N2D-P12-M08``；涉及配音、音效、音乐或混音时，读取 ``audio-editing-design/references/voice-sound-music-editing.md#N2D-P13-M01``—``audio-editing-design/references/voice-sound-music-editing.md#N2D-P13-M04``。``storyboard-development/references/storyboard-and-state-templates.md#N2D-P11-M09`` 只核对 `storyboard-development` 交接事实，不代替`shot-prompt-design`/`audio-editing-design`审查。
- 直接消费剧本正文时，按`storyboard-development`入口取得真实revision/SHA-256，并沿既有独立 records JSON uses登记；不得从会话摘要或文件名猜测版本。

### 2. N2D-P11-M09整场审查与协调流程

1. **固定范围与基线。** 确认项目/工作线、剧本和源稿版本、当前被审 artifact revision、实际覆盖的集/场/节拍/镜/相位/状态事件/面板/生成段，以及未覆盖范围。审查结论必须指向当前版本；旧 v1 的审查不能给当前 v2 放行。
2. **判定审查域。** 按下表逐项判断适用性，明确哪些需要专业包独立判断；不适用项写明理由，不把未执行的检查默认为通过。
3. **调用专业责任方。** 为实际触发的对象装配对应T02/T03和专业方法，传递稳定对象ID、版本、证据定位及待判断问题。读取资源不等于执行任务；``storyboard-development/references/storyboard-and-state-templates.md#N2D-P11-M09`` 不代替专业包得出结论。
4. **汇总与协调。** 区分已确认事实、专业判断、推断和待裁定；明确判据责任方、问题责任源、主责与协作方。专业冲突由各自责任方按专业判据复核，`N2D-P11-M09` 只协调证据、处理顺序和导演/用户裁定点。
5. **交付与回退。** 汇总覆盖范围、专业结论及其源版本、未验证项、责任分配和下一步。纯诊断/审查只读；获准修订、影响分析、原任务恢复及复验统一遵循共享专业审查契约第7—8节，不在 `N2D-P11-M09` 复制第二套流程。

### 3. 九项整场审查域与专业责任路由

每项都必须依据实际交付检查。表中“必读”是触发后必须完整读取的资源；它不是把所有专业包无差别装配到每一场戏的要求。某域不适用时明确说明原因。审查面板交付前，逐类核对已确认 `scope_refs` 与当前文件 `panel_coverage` 一致、逐格 `source_refs` 覆盖全部 scope、MD来源声明与JSON一致；不因某类型未覆盖全场而先验判错，也不因只交了一张代表性面板而放行“逐镜核对型”范围。

| 审查域 | 必须核对的对象与证据 | 触发后必须读取的专业方法/事实源 | 常见问题与责任回退 |
|---|---|---|---|
| **1. 剧本忠实** | 获准剧本revision/SHA、集/场/段落定位；事件顺序、人物身份与关系、对白原文/说话人、行动、因果及结果；与`storyboard-development`节拍/镜头实际表达逐项对照 | 获准剧本；DIR-T03（涉及叙事解读/专业判据时）；N2D-P11-M01（整场导演整合决定）；涉及状态时N2D-P11-M07/N2D-P11-TPL-STATE；涉及对白表演时N2D-P11-ACT-M03/N2D-P11-ACT-M06 | 擅改事件、关系、台词或结果，回剧本责任方并提交用户裁定；N2D-P11-M09不得补写剧本缺口 |
| **2. 节拍与镜头功能** | 场/节拍目标、信息变化、镜头叙事任务、重复信息、留白/静止、不同主体反应、镜头经济和获准切点 | DIR-T03（叙事节拍、信息控制及观众体验专业判断）；`storyboard-development/references/director-decision-and-beats.md#N2D-P11-M01`（整场节拍组织与导演取舍）；`storyboard-development/references/storyboard-and-state-templates.md#N2D-P11-M07`/`storyboard-development/references/storyboard-and-state-templates.md#N2D-P11-TPL-SHOT`；涉及表演反应读`acting-performance-design/references/dialogue-and-reaction.md#N2D-P11-ACT-M03`/`acting-performance-design/references/templates-and-review.md#N2D-P11-ACT-M06`；涉及镜头冗余、组接或切点读`editing-and-transition-design/references/editing-templates-and-review.md#N2D-P11-EDIT-M06`及触发的`editing-and-transition-design/references/core.md#N2D-P11-EDIT-M01`/`editing-and-transition-design/references/shot-assembly-and-rhythm.md#N2D-P11-EDIT-M02`；涉及转场读`editing-and-transition-design/references/transition-library.md#N2D-P11-EDIT-M03`，跨镜/跨场/跨段边界读`editing-and-transition-design/references/continuity-and-boundaries.md#N2D-P11-EDIT-M04`，声画剪辑/声桥/静默读`editing-and-transition-design/references/audiovisual-editing.md#N2D-P11-EDIT-M05`；摄影功能问题读`cinematography-design/references/templates-and-review.md#N2D-P11-CAM-M07` | 节拍无叙事任务、镜头无增量、反应重复或错误删减；导演目标/切点回`storyboard-development/references/director-decision-and-beats.md#N2D-P11-M01`，表演回ACT，剪辑回EDIT，摄影回CAM。不得强制镜数、反应切或固定节奏配额 |
| **3. 空间与摄影** | `visual-asset-prompt-design`固定拓扑/场景版本、人物位置/朝向/路径/可达性、轴线、机位、观察方向、画框左右、遮挡、视线、焦点和光源连续 | 涉及空间/路径/群像读`scene-blocking-design/references/blocking-templates-and-review.md#N2D-P11-BLOCK-M07`、`scene-blocking-design/references/spatial-continuity-and-review.md#N2D-P11-BLOCK-M06`及触发的`scene-blocking-design/references/core.md#N2D-P11-BLOCK-M01`—`scene-blocking-design/references/prop-interaction-and-state.md#N2D-P11-BLOCK-M05`；涉及机位/摄影几何/光学/运镜/构图/光影读`cinematography-design/references/templates-and-review.md#N2D-P11-CAM-M07`及触发的`cinematography-design/references/camera-core.md#N2D-P11-CAM-M01`—`cinematography-design/references/lighting-color-and-texture.md#N2D-P11-CAM-M06`；固定结构回查`visual-asset-prompt-design` | 穿越固定结构、路径不可达、机位不可达、反打投影错误、把画外误判离场；空间/路径回BLOCK，摄影投影回CAM，固定资产回`visual-asset-prompt-design`，动态状态由`storyboard-development/references/storyboard-and-state-templates.md#N2D-P11-M07`维护 |
| **4. 表演与动作** | 角色意图的可见行为、身体事务、对白/听戏/反应、情绪/精细表情触发、动作前态—过程—接触/作用—反馈—结果、接触承重及群体信息可达性 | 表演读`acting-performance-design/references/templates-and-review.md#N2D-P11-ACT-M06`及触发的`acting-performance-design/references/core.md#N2D-P11-ACT-M01`—`acting-performance-design/references/facs-and-micro-expression.md#N2D-P11-ACT-M05`；写实动作读`realistic-combat-design/references/templates-and-review.md#N2D-P11-REAL-M06`及触发的`realistic-combat-design/references/core.md#N2D-P11-REAL-M01`—`realistic-combat-design/references/multi-person-scene-design.md#N2D-P11-REAL-M05`；武侠动作读`martial-combat-design/references/templates-and-review.md#N2D-P11-MARTIAL-M06`及触发的`martial-combat-design/references/core.md#N2D-P11-MARTIAL-M01`—`martial-combat-design/references/group-action.md#N2D-P11-MARTIAL-M05`；超常机制读`fantasy-combat-design/references/templates-and-review.md#N2D-P11-FANTASY-M07`及触发的`fantasy-combat-design/references/core.md#N2D-P11-FANTASY-M01`—`fantasy-combat-design/references/arsenal.md#N2D-P11-FANTASY-M06`；空间/状态另读BLOCK/`storyboard-development/references/storyboard-and-state-templates.md#N2D-P11-M07` | 心理未转为可观察行为、动作因果/反馈不成立、机制混淆、群体反应无信息来源；分别回ACT、REAL、MARTIAL、FANTASY或BLOCK，不由`storyboard-development/references/storyboard-and-state-templates.md#N2D-P11-M09`代写专业方案 |
| **5. 状态与资产** | 人物/道具实例身份、持有者与手位、位置/姿态/伤损、交接/承托/落点、持续效果、场入口与出口推导、`visual-asset-prompt-design`资产身份/外观/固定拓扑/材质/风格版本 | 必须读取`storyboard-development/references/storyboard-and-state-templates.md#N2D-P11-M07`、`storyboard-development/references/storyboard-and-state-templates.md#N2D-P11-TPL-STATE`及`storyboard-development/references/world-state-contract.md#N2D-P11-WORLD-STATE-CONTRACT`；静态资产问题读取`visual-asset-prompt-design`对应资产源与任务 | 实例复制、状态无因跳变、接稳/松手顺序错误、镜外等于离场、动态状态写回静态资产；动态事实回`storyboard-development/references/storyboard-and-state-templates.md#N2D-P11-M07`，静态身份/拓扑/材质回`visual-asset-prompt-design` |
| **6. 术法与特效** | 已确认机制、施术者/媒介/触发、作用对象、形态/尺度/空间位置、遮挡、环境反馈、持续/终止状态及媒介/风格兼容；区分静态资产与动态事件 | 动态术法/VFX读`fantasy-combat-design/references/templates-and-review.md#N2D-P11-FANTASY-M07`及触发的`fantasy-combat-design/references/core.md#N2D-P11-FANTASY-M01`—`fantasy-combat-design/references/arsenal.md#N2D-P11-FANTASY-M06`；静态符咒/法阵/特效资产读取`visual-asset-prompt-design`对应资产源；涉及状态时`storyboard-development/references/storyboard-and-state-templates.md#N2D-P11-M07`/`storyboard-development/references/storyboard-and-state-templates.md#N2D-P11-TPL-STATE` | 未授权新增能力/目标/破坏、机制与结果不符、静态/动态混淆、空间尺度或遮挡不成立；动态机制回FANTASY，静态资产回`visual-asset-prompt-design`，空间回BLOCK，摄影回CAM，状态回`storyboard-development/references/storyboard-and-state-templates.md#N2D-P11-M07` |
| **7. 台词、声音与预算** | 原对白、说话人、顺序、画内外属性、语义气口/发声时点；声音意图的声源/空间/物理反馈/跨镜延续；时长预算依据及计划/实测区别 | 原文回获准剧本；对白/听戏读`acting-performance-design/references/dialogue-and-reaction.md#N2D-P11-ACT-M03`/`acting-performance-design/references/templates-and-review.md#N2D-P11-ACT-M06`；镜头预算与声音意图核对`storyboard-development/references/storyboard-and-state-templates.md#N2D-P11-M07`/`storyboard-development/references/storyboard-and-state-templates.md#N2D-P11-TPL-SHOT`；段内同步读`shot-prompt-design/references/audio-and-dialogue-sync.md#N2D-P12-M07`；提示词中声音质量读`shot-prompt-design/references/prompt-quality-review.md#N2D-P12-M08`；后期配音/音效/音乐/混音读`audio-editing-design`对应`audio-editing-design/references/voice-sound-music-editing.md#N2D-P13-M01`—`audio-editing-design/references/voice-sound-music-editing.md#N2D-P13-M04` | 台词被改写、声音来源不明、声画时间冲突、虚构Cue/音轨或把预算当实测；台词回剧本/ACT，段内生成同步回`shot-prompt-design`，后期声音回`audio-editing-design`，时长无实测不写实际时间码 |
| **8. 面板与映射** | 五类是否按 selection_kind 分文件且只含本类；每格一条 panel 记录、panel ID、逐格 source_refs/projection_ref、面板与shot/phase/beat映射、面板顺序；每文件一条 panel_coverage，scope_refs 与T04确认一致且被本文件 panel.source_refs 并集覆盖（不预设全镜/全部节拍）；预演素材真实状态及镜头/相位/剪辑点边界 | 必须读取`storyboard-development/references/storyboard-and-previs.md#N2D-P11-M08`及`storyboard-development/references/storyboard-and-previs.md#N2D-P11-TPL-PANEL`；逐镜/相位/状态依据读`storyboard-development/references/storyboard-and-state-templates.md#N2D-P11-M07`/`storyboard-development/references/storyboard-and-state-templates.md#N2D-P11-TPL-SHOT`/`storyboard-development/references/storyboard-and-state-templates.md#N2D-P11-TPL-STATE`；摄影投影问题读CAM | 面板ID失效/猜测映射、一镜多相位误判多镜、面板边界被当切点、无素材却声称看图；映射/面板回`storyboard-development/references/storyboard-and-previs.md#N2D-P11-M08`，镜头/状态回`storyboard-development/references/storyboard-and-state-templates.md#N2D-P11-M07`，摄影回CAM，剪辑授权回`storyboard-development/references/director-decision-and-beats.md#N2D-P11-M01`/EDIT |
| **9. 交接`shot-prompt-design`** | `storyboard-development` 已批准的镜头/相位/状态引用、生成段实际覆盖与时间区间、素材引用状态、未决问题、风格/资产版本和交接边界；核对`shot-prompt-design`未反向改写剧情/镜头事实 | 必须读取 `storyboard-development/references/storyboard-and-state-templates.md#N2D-P11-M07`及对应镜/状态源；涉及段界读`shot-prompt-design/references/generation-segment-planning.md#N2D-P12-M02`/`shot-prompt-design/references/segment-continuity-and-editing.md#N2D-P12-M06`；涉及提示词审查、模型契约或生成质量读`shot-prompt-design/references/prompt-quality-review.md#N2D-P12-M08`及当前模型契约 | 镜/相位映射缺失、生成段与镜头/切点混淆、未批准事实进入提示词、`shot-prompt-design`派生文本错误回写 `storyboard-development`；上游事实回对应责任方，生成段/编译/模型问题留`shot-prompt-design`。`storyboard-development/references/storyboard-and-state-templates.md#N2D-P11-M09`不替代`shot-prompt-design`质量审查 |

**判据分层：** ``storyboard-development/references/storyboard-and-state-templates.md#N2D-P11-M09`` 可指出“需要由某专业包判断”的问题，但不能仅凭整场清单宣布该专业通过。ACT/CAM/BLOCK/EDIT/REAL/MARTIAL/FANTASY的完整判据、例外和触发条件始终以对应专业入口和审查模块为准。一个问题可有多个协作方，但必须明确一个主问题责任源；如多个责任源确需修改，逐项确认授权和写回范围。

### 4. 证据、授权与回退的唯一规则来源

审查对象定位、证据层级、严重度/验证状态、问题交接字段、授权写回、`project affected`、原任务恢复及复验规则，统一遵循 `storyboard-development/references/professional-review-contract.md#N2D-P11-PROFESSIONAL-REVIEW-CONTRACT` 第2—8节。`N2D-P11-M09` 不重述字段清单、严重度定义或通用恢复步骤，不创建新的问题ID、报告Schema或依赖台账。

``storyboard-development/references/storyboard-and-state-templates.md#N2D-P11-M09`` 仅补充`storyboard-development`整场协调所需的信息：每个适用审查域的结论和覆盖范围、被调用专业任务及其证据/版本引用、主问题责任源与协作方、跨专业冲突及裁定状态、未验证范围和恢复条件。任何专业结论必须能回到责任包的独立证据；``storyboard-development/references/storyboard-and-state-templates.md#N2D-P11-M09`` 汇总不能覆盖或改写原结论。

### 5. 审查交付与退出条件

沿用现有`storyboard-development` storyboard artifact、任务记录和Issue，不新建审查报告数据库。交付至少说明：

- 本次审查模式、对象/版本、实际覆盖范围及未覆盖范围；
- 九项审查域逐项结论，或明确标记不适用/未验证及理由；
- 每项专业判断的责任包、任务ID、源版本和证据定位；
- 跨专业冲突、主责任源、协作方、用户/导演裁定事项；
- 已确认影响、未知依赖、修订授权状态和原任务恢复条件；
- 文本/结构、专业语义、真实媒体及用户验收各自实际覆盖到哪里。

退出条件：

- 适用审查域均有可追溯结论，未执行或不适用项未伪装成通过；
- 专业问题已由判据所有者判断，跨专业冲突有明确责任源和处理顺序；
- 纯诊断/审查没有写回；用户保留决定没有被擅自补全；
- 授权修订按共享契约完成影响分析及原任务复验，未知覆盖明确保留；
- 没有真实媒体时明确保留媒体验证缺口，不把CI、PR合并或资源装配当成专业验收。

本模块不规定固定镜头数、秒数、焦段、景别/反应/音乐配额、动作相位数或评分权重；不复制专业包判据、`shot-prompt-design`质量审查规则或`ai-production-prompt-development`跨阶段交付清单。
