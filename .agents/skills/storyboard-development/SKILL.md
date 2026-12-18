---
name: storyboard-development
description: 依据获准剧本及P10视觉资产设计导演节拍、空间调度、人物站位与表演、动作/术法、摄影镜头、文字分镜及按明确交付范围决定的故事板预演（P11）。负责整场协调、导演叙事专业方法调用、镜头表现与取舍、世界状态及跨镜连续性，并承接整场与分镜诊断、导演层专业审查、获授权的局部修订及修订后复验；独立表演、摄影、调度、剪辑或动作请求直接分流至对应专业技能；不负责静态资产母版或P12视频生成段编译。
---

# P11 分镜与故事板设计

<!-- N2D-ENTRY-P11 | skill: storyboard-development | phase: N2D-P11 -->

直接消费剧本正文的本阶段产物，必须在读取正文时通过 `project context --config FILE --workline WORKLINE` 取得实际剧本 revision 和 SHA-256，并在对应独立 records JSON 记录的 `uses` 中登记 Ref：scope 为 {project: 实际项目ID}，artifact_id 为 script-input，record_id 为 SCRIPT，revision 和 sha256 为本产物实际消费值。仅间接消费剧本的产物沿既有 build_dependency 追踪。不得因查询或其他批次更新而刷新旧消费基线；只有实际复核或修订该产物后才更新其消费引用。剧本变更时以 script-input、当前 revision 和 sha256 构造 CHANGE.json，调用 project affected 核对受影响范围；来源或依赖未验证时不得宣称无影响。

## 执行原则
P11以已验收剧本为唯一剧情依据，以P10资产身份、场景固定结构、已选画风和必要模板为输入。P11设计导演节拍、世界空间中的人物动作、摄影机投影及状态事件；不承担P12生成段编译，也不改写剧情。主产物为文字分镜，空间图/故事板/预演附件根据明确的预演交付需求与风险决定是否制作。允许计划素材占位，不要求真实图片、视频或音频。

## 专业调用与整场协调

从本技能直接进入时，先读取 `storyboard-director/references/p11-horizontal-routing.md#N2D-P11-HORIZONTAL-ROUTING` 及 `storyboard-director/references/production-workflow-anchors.md#N2D-P11-HORIZONTAL-CALL-CONTRACT`。局部诊改、独立审查或单一专业设计按表直接调用，完成后返回发起任务，不要求运行整场五任务。直接指定多个专业问题时分别处理，共用剧本版本和场镜定位。

整场由导演保留节拍、镜头取舍和最终整合权。导演叙事专业判断由 `director-narrative-design` 提供；本技能负责整场协调、专业间取舍与最终整合，不以 N2D-P11-M01 的既有概括内容替代 DIR 的完整方法。以下任务中的专业设计入口用于新建；诊改或审查改选同一行对应任务。纵向注册资源仍按触发条件读取，用于核对纵向接口与模板，不能用概括方法替代专业调用。各包返回专业判据、证据、必要的状态提议与未决项，不另建分镜正本。

## 任务入口与路由
<!-- N2D-P11-T01 -->
### N2D-P11-T01｜场次与节拍
整场新建设计必须调用 `director-narrative-design` 的 `N2D-P11-DIR-T01`，按本场范围明确八项专业条件并装配对应完整方法资源，取得导演读本、视角/聚焦、观众信息与悬念、行动节拍、观众张力、叙事时空、视觉修辞、类型媒介及 VO/OS 的适用叙事依据；与获准剧本版本、P10资产及风格共同核对。随后由纵向导演协调将叙事依据转化为整场节拍目标，调用 N2D-P11-M01 及其他适用专业，复用 N2D-P10-M01、N2D-P10-M09。DIR 的专业设计任务是独立横向任务，不建立对五项纵向任务的依赖，也不替代整场协调。
<!-- N2D-P11-T02 -->
### N2D-P11-T02｜空间、站位与表演
局部回退先分流：站位、路径、群像或道具交接问题调用 `scene-blocking-design` 的 N2D-P11-BLOCK-T02；个体表演、对白、听戏或反应问题调用 `acting-performance-design` 的 N2D-P11-ACT-T02。纯诊断不写回；获准修订后按P11横向调用契约复验并恢复原任务，不重跑整场设计。

整场协调时，T02按问题对象组织两个专业责任方：涉及真实空间基准、人物站位/朝向/路径、遮挡、群像区域或道具承托交接时调用 `scene-blocking-design` 的 N2D-P11-BLOCK-T01；涉及具名人物目标、策略、身体行为、对白、听戏、情绪或可见反应时调用 `acting-performance-design` 的 N2D-P11-ACT-T01。两类问题并存时先核定BLOCK空间约束，再由ACT设计人物在该空间中的可执行表演；不得以群像组织替代具名个体表演，也不得由ACT改写世界坐标。
同时读取 N2D-P11-M07 的状态记录契约。P10场景/道具静态资产与风格事实按既有资产ID和版本引用，不在P11复制母版。多层/多区/垂直空间关系且文字空间基准不足以表达走位，或用户明确要求白模辅助调度时，必须完整读取 N2D-P10-M08 及唯一白模模板 N2D-P10-TPL-WHITE-BLOCK；否则明确记录本场不需要白模，不调用该模块。
<!-- N2D-P11-T03 -->
### N2D-P11-T03｜摄影、动作与术法镜头
局部回退先分流：摄影机位/投影/构图/运镜调用 `cinematography-design` 的 N2D-P11-CAM-T02；写实身体动作机制调用 `realistic-combat-design` 的 N2D-P11-REAL-T02；武侠身法/兵器机制调用 `martial-combat-design` 的 N2D-P11-MARTIAL-T02；术法或非战斗超自然机制调用 `fantasy-combat-design` 的 N2D-P11-FANTASY-T02。纯诊断不写回；获准修订后按P11横向调用契约复验并恢复原任务，不重跑整场设计。

摄影任务调用 `cinematography-design` 的 N2D-P11-CAM-T01，摄影机只观察已确认的空间、表演与动作事实。每个动作段按真实机制分流：real_action=true 时调用 `realistic-combat-design` 的 N2D-P11-REAL-T01；martial_action=true 时调用 `martial-combat-design` 的 N2D-P11-MARTIAL-T01；fantasy_action=true 时调用 `fantasy-combat-design` 的 N2D-P11-FANTASY-T01。混合场按镜头/动作段/相位分别判断，多个条件可同时为真；不得按作品题材、服饰或画风互斥选包。普通日常走动、坐下、递物、扶人等表演事务由 `acting-performance-design` 处理，不因一般身体接触自动触发动作机制包。纯摄影调整不重做动作机制；普通烟雾、火焰、光影或静态VFX资产不自动触发FANTASY。
读取 `visual-asset-prompt-design/references/style-library-translation.md#N2D-STYLE-TRANSLATE`（N2D-STYLE-TRANSLATE），继承已确认风格基准，按实际镜头任务转译适用候选，不重新选型。style_fit只用于既有风格适配条件，不代替动作机制分流。
<!-- N2D-P11-T04 -->
### N2D-P11-T04｜分镜与故事板、预演
局部回退先分流：切点与组接调用 `editing-and-transition-design` 的 N2D-P11-EDIT-T02，纯状态登记问题由 N2D-P11-M07 责任方核对。纯诊断不写回，获准修订后按P11横向调用契约复验并恢复原任务，不重跑整场设计。
涉及切点、组接、反应镜插入或转场时调用 `editing-and-transition-design` 的 N2D-P11-EDIT-T01。摄影与调度先核对相邻镜头的视线、方向与状态，再由导演确认镜头顺序。生成段边界转译交由 `shot-prompt-design`（P12），后期声桥与声画预算交由 `audio-editing-design`（P13）。
按 N2D-STYLE-TRANSLATE（`visual-asset-prompt-design/references/style-library-translation.md#N2D-STYLE-TRANSLATE`）核对面板风格与继承证据。完成逐镜文字分镜与状态增量，调用 N2D-P11-M07，并明确填写 storyboard_artifact。当交付范围包含生产故事板、剧情推演格、线稿卡或人工预演附件时，必须完整读取 N2D-P11-M08 及对应模板和验收要求；当交付仅包含文字分镜与状态记录时，明确填写 storyboard_artifact=false，不装配N2D-P11-M08、不制作故事板或预演附件。

I02 接口：N2D-P11-T04 在 P11 完成交付前必须形成逐镜关键帧/面板所需的主体、景别、机位、空间、动作相位、光影与声音事实，写入逐镜分镜正文及结构化记录；供 P12 从已批准镜头/相位直接编写默认人工预演。P12 默认人工预演不依赖可选 P11 制作故事板/面板（storyboard_artifact=false 也只表示不交付可选附件，不豁免上述逐镜事实）。
<!-- N2D-P11-T05 -->
### N2D-P11-T05｜专业审查与交接
按本次审查范围明确 `director_narrative_review`。覆盖导演叙事意图、聚焦、观众信息/悬念、节拍、观众张力、叙事时空、视觉修辞、类型媒介或 VO/OS 时，调用 `director-narrative-design` 的独立审查任务 `N2D-P11-DIR-T03`，按审查对象装配对应完整方法与审查资源；仅在明确授权修订时另行进入 DIR-T02，不由审查任务自行写回。随后按实际覆盖范围调用其他专业技能审查：`acting-performance-design`（N2D-P11-ACT-T03）、`cinematography-design`（N2D-P11-CAM-T03）、`scene-blocking-design`（N2D-P11-BLOCK-T03）、`editing-and-transition-design`（N2D-P11-EDIT-T03）、`realistic-combat-design`（N2D-P11-REAL-T03）、`martial-combat-design`（N2D-P11-MARTIAL-T03）、`fantasy-combat-design`（N2D-P11-FANTASY-T03）。合并 DIR 与其他专业证据并核对跨镜冲突，不自动执行修订。DIR 独立审查结论作为导演叙事维度证据，不替代整场综合判断，也不自动批准返修。获准返修时按总控表选责任包诊改任务，按横向调用契约复验并恢复原任务。
读取 N2D-STYLE-TRANSLATE（`visual-asset-prompt-design/references/style-library-translation.md#N2D-STYLE-TRANSLATE`），审查风格基准及实际变化。审查剧情忠实、空间可拍性、动作因果、连续性、台词、映射及交接；调用 N2D-P11-M09，通过验收后交付P12。

模块可按实际任务迭代，不是不可回退的机械瀑布。N2D-P11-T02必须明确填写 complex_space；N2D-P11-T03必须明确填写 real_action、martial_action、fantasy_action、style_fit；N2D-P11-T04必须明确填写 storyboard_artifact。触发事实存在时必须读取对应模块，不得因熟悉模板或时间限制省略；触发事实不存在时明确标记 false 并不装配该模块。故事板/预演是否制作按T04的交付范围决定，不得使用模糊措辞作为调用判断。P12生成段规划后可回填映射并复核受影响镜头，但不得反向改变已验收剧情。

## 产物归档、查找与跨阶段回退

### 固定归档位置
执行本阶段产物登记、查询、编译或修订时，必须读取 storyboard-director/references/p0-production-contract.md#N2D-PRODUCTION-DELIVERY-CONTRACT。
output_paths.storyboards 固定为 P11-storyboards；P11 正式分镜固定为 P11-storyboards/<WL>/SC000001.md（一场一文件，SC六位稳定编号）；实际生产面板使用 panels/SC000001.md，独立审查使用 reviews/SC000001.md；每文件与 records/<WL>/P11/ 下同相对路径 JSON 一一对应，不使用分集源稿、批次号或旧路径回落。

逐镜文字分镜保存在固定场 Markdown，世界状态入口/事件/出口、面板映射及引用保存在对应独立 JSON；不另建状态台账。MD/JSON 对以同一 storyboard artifact 登记，禁止 Markdown 内嵌机器记录。

### P10资产查找与缺失回退
开始分镜前，从production状态文件 `artifacts` 读取P10资产的真实登记路径，再使用 `python "<SKILLS_DIR>/storyboard-director/scripts/production.py" project query --config FILE --workline WORKLINE --kind asset --id ID` 或 `--kind alias --id ALIAS` 查找稳定ID、版本和来源路径。按返回的 `source_locator.path` 读取真实资产正文，核对本场适用性；不得扫描无关目录、按文件名猜路径或把查询失败直接解释为资产不存在。出现 `UNINDEXED_SOURCE`、`NO_INDEXED_RECORDS`、`NO_INDEXED_MATCH`、路径错误或登记缺失时，先核对state artifacts、真实文件、独立 record_path、摘要与 locator。

若人物造型、场景拓扑、道具实体/材质/静态状态缺失或错误，暂停当前P11任务并回到P10对应任务：人物回 `N2D-P10-T03`，场景/道具/静态特效回 `N2D-P10-T04`；按对象完整读取相应P10专业模块。P10修订写回配置指定资产根及所属类别文件，更新真实artifact登记后，调用 `project affected` 并审阅未验证覆盖诊断；返回原P11文件及原场/节拍/镜/状态事件位置，仅复核受影响范围。

### P12反馈与原任务恢复
若P12发现导演节拍、空间站位、表演、动作因果、摄影机位/构图或世界状态问题，先按总控表直接进入责任包诊改。下游只提供纵向任务号时，按以下协调入口的局部回退规则转交，不启动整场前置链：导演节拍回 `N2D-P11-T01`，空间/站位/表演回 `N2D-P11-T02`，摄影/动作/术法镜头回 `N2D-P11-T03`，逐镜分镜/状态事件回 `N2D-P11-T04`。P12生成段拆分、时间映射或平台提示词表达问题留在P12，不因此改动P11。

暂停上游前，在现有P12任务交接/当前工作记录中保留原任务ID、P12文件路径、生成段ID、对应P11场/节拍/镜/相位、已完成边界、待解决问题、责任事实源和恢复条件；不创建新状态机或历史台账。P11修订后更新P11源稿及artifact revision，执行 `project affected`，再返回原P12文件和精确生成段位置继续，只复验实际受影响范围。未经授权不得修改正式剧本或已冻结事实。


## P11正式协调模块与模板资源

- N2D-P11-M01：`references/director-decision-and-beats.md`，负责整场导演决策、跨专业协调与节拍整合；消费 DIR 的导演叙事专业结论，不重复专业分析。
- N2D-P11-M07、N2D-P11-M08、N2D-P11-M09：`references/storyboard-and-state-templates.md` 中三个独立锚点，分别负责分镜/状态、面板预演及整场审查。
- N2D-P11-TPL-BEAT：`references/director-decision-and-beats.md`。
- N2D-P11-TPL-SHOT、TPL-SPACE、TPL-STATE、TPL-PANEL：`references/storyboard-and-state-templates.md` 中各自独立锚点。
- N2D-P11-TPL-ACTION：`references/combat-construction-and-load.md` 中唯一通用动作记录模板；REAL/MARTIAL/FANTASY及实际消费者引用同一正本。
- N2D-P11-TPL-VFX：`fantasy-combat-design/references/templates-and-review.md#N2D-P11-TPL-VFX` 中FANTASY专业模板正本；动态机制归FANTASY，静态VFX资产仍归P10。
- 空间/群像、人物表演、摄影、剪辑及动作/术法机制分别由BLOCK、ACT、CAM、EDIT、REAL、MARTIAL、FANTASY横向专业入口负责；P11纵向任务保留协调、导演裁决、主分镜/状态和整场审查职责。

## 跨阶段接口
P10提供人物/场景/道具/静态VFX身份与固定事实；P11只记录动态站位、表演、动作、镜头投影和世界状态变化。P10白模模板是唯一事实源，P11引用而不复制。P11状态入口+事件推导出口；镜头投影不等于世界状态，画面外不等于离场。P12按镜/相位映射生成段与时间区间；P13继承声画意图；P14复核交付。镜头、面板、动作相位、生成段、剪辑镜不是同一单位。

## 分镜交付要求
每镜按适用性说明叙事任务、景别、摄影机位置/观察方向/高度、可见范围、起终构图、主运镜、表演/动作、原对白与发声方式、声音意图、状态事件及切点/连续运动意图。不得为了字段完整虚构台词、动作、光源变化或未知距离。人物心理须转为演员可执行、摄影机可记录的行为。动作须让观众看懂空间、方向、接触、反馈和结果。光线继承P10场景基准，仅写必要变化。

## 禁止的机械化规则
不设固定镜数、秒数、焦段、运镜比例、空镜/对白/动作/VFX配额；不强制每句切听者、不强制每场权力逆转、不强制七阶段动作或固定面板数。静止、留白、同景别反打、画外音、合理越轴重建及持续特效均可成立。未经实际制作和测量，镜头时长只标为预算。不得擅改剧本对白、事件顺序或动作结果；发现事实缺口提交用户裁定。

## 交付与验证边界
输出文字分镜、必要的空间调度说明以及在交付范围明确包含故事板/预演时提供可复制提示词。不得声称生成或查看不存在的图像/视频；静态预演不能证明真实运动、口型同步、接触动力学或视频连续性。技能开发测试与作品创作分离；不把CI写入创作流程。

## I03 专业交付补编（§5）

### 场头与逐镜唯一人读格式
每场 MD 固定：场标题（SC ID、剧情标题）→导演意图与节拍→场景/人物/道具实际使用的 P10 固定图号与中文名称清单（唯一映射，不新增号）→空间与初始站位（含 §4.3 白模触发逐项结果、角色/道具状态及适用白模固定图号）→场景光影基准→按顺序连续编号的逐镜分镜→场出口与衔接。机器 ID 映射/事件/引用在 JSON；正文写可见事实。
每镜必须存在以下字段且顺序固定，不得删栏、以“按需/自由发挥/见专业包/同上”代替决定；不知/无事件写明确“无”，不捏造：
```text
## SC000001-SH0001｜镜头 01
时间预算：X 秒（估算）
叙事任务：
摄影：景别｜等效焦段｜机位与角度｜运镜及其用途
构图：起幅、终幅、可见主体、背景与空间层次
调度：起始位置、朝向、视线、位移及终态
表演与动作：可见行为、神态、动作因果/接触/反馈
光影：继承场基准的具体可见表现及该镜真实变化
声音：环境、拟音、画外声及实际叙事作用
台词：说话者、对象、原文、演法（语气/语速/语言/口音/停顿）、实际发声区间与相应动作相位
剪辑：与上镜关系、本镜出口与下一镜关系
```
- 焦段由 CAM 决定不是一律某值，固定镜写固定，静态写原位，空镜写环境主体与无人，无台词写“无”，无光变写明确继承光源与可见影调。镜头预算为估算，未制作不称实测；不设固定镜数/秒数/焦段/运镜比例。
- 对白原文逐字保留；每句写说话人、对象、原文、演法（语气/语速/语言/口音/停顿）、实际发声区间及相应动作相位，按需交代听者反应、气口和后续动作。普通中文主要对白 4.5 字/秒初估，普通短促未指定演法的次要对白才可用 6 字/秒，指定演法/停顿另计，标点不算发音字；逐句记字数/语速/气口/发声窗预算，时间和动作并行覆盖核算不重复相加；不足回 P11 调整预算或生成段划分，不删改原文。
- 每场必调用 DIR/CAM，按实际调用 BLOCK/ACT/EDIT 与 REAL/MARTIAL/FANTASY（逐镜相位判断，混合可同时命中，不题材互斥）。所有必调用成果须在正文有定位，JSON 记录专业来源引用和正文定位，不只记“已调用”。专项最低决定见设计 §5.3：DIR 信息焦点/节拍/VO；ACT 视线/微动作/演法/听者反应；CAM 景别焦段机位构图/光影投影；BLOCK 空间锚/位移/遮挡/群像/道具与白模入口；EDIT 切点/接续/声桥；REAL 动力链受力；MARTIAL 身法兵器攻防；FANTASY 触发/路径/作用/反馈。P11 不写最终 P12 模型语法，P12 不改已确认的导演、表演、摄影、剪辑、动作或因果。


### 前置声线与白模接口
- **N2D-P11-T01 开始该场导演分镜前必检查所涉说话者及声景基准**（N2D-P13-T01 已登记 voice-profiles.md/.json）：读取固定音色/声线锁版本；P11 场头声明本场角色声线来源，每句台词写该声音的实际演法（对象、情绪、语速、气息、停连、重音、听者反应、实际发声区间与相应动作相位），不每句重造音色；VO/OS 另写声源身份与声画关系。缺失先补 T01；新增已确认叙述身份或发现遗漏说话者回 T01，不跳原台词，不把独立旁白冒充画内人物。
- **§4.3 白模触发逐场复查**：P11-T01/BLOCK/CAM 按导演调度方案逐项判断 WB01—WB07；任一命中 complex_space=true（普通同轴正反打不独立触发），按 P10-T04/T05 的 WHITE-EMPTY/WHITE-BLOCK 目标登记引用其固定图号；P11 只给入口、镜相位变化、出口和道具状态，**不另写白模出图稿**，缺匹配目标回 P10-T04 增补、缺导演事实在本场修，复验后恢复原任务。P12 只从相应镜相位构成实际段入口，不新造导演事实；同一入口状态复用同号，实质变化由 P10 新号，不重走前段。
- P11-T04 在交付前形成逐镜主体、景别、机位、空间、动作相位、光影和声音事实（含 P12 默认人工预演所需），不依赖可选 P11 生产故事板/面板（storyboard_artifact=false 也不豁免）。P12 读取 N2D-P12-M05、N2D-P12-M06、N2D-P12-M07 的输入以本场人读正文为专业源。
- 发现上游 P10 视觉风格或 P11 导演事实冲突，按原任务责任源修正后恢复；不另建台账。
