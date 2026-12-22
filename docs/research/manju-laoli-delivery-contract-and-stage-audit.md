# 老李漫剧从 P0A 到 P5 如何决定、制作与核销交付

[研究工单 #950](https://github.com/dehuadong/novel-to-drama/issues/950) · 2026-12-22 · [前次调查](manju-laoli-stage-execution-and-state-checks.md)的补充。研究基线为[上游 V9.0.0 快照](https://github.com/lixiaoxiao9888-create/manju-laoli-skill/tree/cbc8e437bf3404b8dad4c0694977e1b954f08127)与本仓 [03c05d64](https://github.com/dehuadong/novel-to-drama/commit/03c05d6421d0718f29a68de1a7d8d422cdd5a596)。文中阶段号默认指上游。仅作开发研究，不改变本仓生产要求。

**关键问题是先知道应该交什么。** 项目有两段戏，只拿第一段写得再完整，也不能从这一段推出全片已完成。上游给出了三种互补的做法，分别是开工时列交付义务、制作时按专业权威源逐项写、收尾时对照成稿检查。在实际代码里，最能说明差别的是同一份一段预演稿，走统一入口通过，直接告知专检“应有两段”则明确报缺第 2 段。

## 1. 谁负责启动，谁能确认完成

[总控执行要求](https://github.com/lixiaoxiao9888-create/manju-laoli-skill/blob/cbc8e437bf3404b8dad4c0694977e1b954f08127/short-drama-director/SKILL.md#L96-L102)把锁台账放在建表之前。[逐阶段强制读取表](https://github.com/lixiaoxiao9888-create/manju-laoli-skill/blob/cbc8e437bf3404b8dad4c0694977e1b954f08127/short-drama-director/SKILL.md#L602-L610)指明触发点、必读资料和硬产出。执行者从此确定任务承诺，开工打印核销表或按强制读取表手建，逐节回查方法、逐项打勾。最后将实际稿件交给专检和契约审计。打印表返回标准输出，执行者负责保存和使用。终检重新解析传入的稿件，没有读取并逐行销掉开工那张表。

[根目录 run_stage.py](https://github.com/lixiaoxiao9888-create/manju-laoli-skill/blob/cbc8e437bf3404b8dad4c0694977e1b954f08127/run_stage.py#L50-L102)是单次命令分派器。每次给它一个阶段和一个文件。它不自动问用户、不跑初始化、不接管各阶段产物，也不会因为运行 P4 就补跑 P0、P1、P2、P45。直接执行子技能时，只有该技能明确要求执行、且确实执行的检查有效。

| 时点与输入 | 该形成的内容及其去向 | 脚本实际入口及回补责任 |
| --- | --- | --- |
| P0·1 / P0A，任务委托、材料与用户选择 | 素材来源、条件调研依据、立项基准、锁台账、交付及素材形态 | P0 调总控 [check_locks.py](https://github.com/lixiaoxiao9888-create/manju-laoli-skill/blob/cbc8e437bf3404b8dad4c0694977e1b954f08127/short-drama-director/scripts/check_locks.py#L42-L75)。缺保留选择回用户，已有选择漏记回立项。来源已登记不能证明调研已做。 |
| P0B，有可分析的剧本或大纲，分镜前 | 分节拍选镜依据、风险限制交分镜。已有剧本可直接分析，不能只按编号推断顺序 | 无 P0B 根命令。决策技能负责选型，分镜技能负责采用，后续仅有部分自动核对。 |
| P1，有剧本开发任务 | 剧本、世界与人物锚、因果及称呼、表演档案，供后续资产和调度使用 | 根 P1 调 [剧本专检](https://github.com/lixiaoxiao9888-create/manju-laoli-skill/blob/cbc8e437bf3404b8dad4c0694977e1b954f08127/sd-script-engine/scripts/validate_episode.py#L1-L20)，按市场检查剧本体量、开篇等。默认 domestic。设定或台词缺失回剧本源。 |
| P2 / P2.5，按剧本提取资产 | 人物、道具、场景三清单及状态汇总，再按选择写具体图号和提示词 | [资产技能直接要求](https://github.com/lixiaoxiao9888-create/manju-laoli-skill/blob/cbc8e437bf3404b8dad4c0694977e1b954f08127/sd-asset-engine/SKILL.md#L99-L108)运行总控的 [分块专检](https://github.com/lixiaoxiao9888-create/manju-laoli-skill/blob/cbc8e437bf3404b8dad4c0694977e1b954f08127/short-drama-director/scripts/check_asset_blocks.py#L62-L139)，根 P2 也调用它。漏对象回提取，已有对象缺字段回对应模板。 |
| P3，资产和决策就绪 | 场面调度、角色位置与道具、逐镜分镜、面板与图形清单 | 无 P3 根命令。[空间引擎](https://github.com/lixiaoxiao9888-create/manju-laoli-skill/blob/cbc8e437bf3404b8dad4c0694977e1b954f08127/short-drama-director/scripts/spatial_lock_engine.py#L39-L90)可对结构化空间卡推算左右与朝向。轴线、动作和选镜是否服务剧情仍由分镜复核。 |
| P4，定稿分镜、资产、段缝与声音 | 逐单元投喂正文、引用和边界信息 | 根 P4 同时要求 [gate_check.py](https://github.com/lixiaoxiao9888-create/manju-laoli-skill/blob/cbc8e437bf3404b8dad4c0694977e1b954f08127/sd-feed-engine/scripts/gate_check.py#L527-L555) 与契约 CLI 成功。前者按配置调用总控投喂检查。默认模型 2.5、画幅 16:9，未从 P0 文件自动装载。缺句可另以 [剧本对投喂稿](https://github.com/lixiaoxiao9888-create/manju-laoli-skill/blob/cbc8e437bf3404b8dad4c0694977e1b954f08127/sd-feed-engine/scripts/script_feed_diff.py#L96-L141)逐句比对。 |
| P4.5，预演附件 | 独立的项目预演故事板 Markdown，逐段写验什么、风险、格子和看图要点。产出是提示词 | 根 P45 对传入的附件跑 [check_p45.py](https://github.com/lixiaoxiao9888-create/manju-laoli-skill/blob/cbc8e437bf3404b8dad4c0694977e1b954f08127/sd-storyboard-engine/scripts/check_p45.py#L18-L28)。缺段回预演，场面关系错回 P3。主稿提到附件不会启动此检查。 |
| P5，实际交付范围内的文件 | 接线、连续性、检查结果与人工复核，回到缺项所属阶段修后复查 | [质检技能](https://github.com/lixiaoxiao9888-create/manju-laoli-skill/blob/cbc8e437bf3404b8dad4c0694977e1b954f08127/sd-qc-engine/SKILL.md#L80-L96)指导执行，无 P5 根命令。[连续性台账](https://github.com/lixiaoxiao9888-create/manju-laoli-skill/blob/cbc8e437bf3404b8dad4c0694977e1b954f08127/sd-qc-engine/references/continuity-ledger.md#L1-L20)给出记录方法，投喂检查或报告文件本身不能证明逐镜核过。 |

根 P4 通过后的预览与打包另有选项。专检散布于总控和子技能，连资产专检也在总控。根入口的五个参数值、技能数量和制作阶段数不能互相替代。

## 2. P0A 锁的是选择，证据有多强

[八项与多段附加项](https://github.com/lixiaoxiao9888-create/manju-laoli-skill/blob/cbc8e437bf3404b8dad4c0694977e1b954f08127/short-drama-director/scripts/check_locks.py#L42-L75)是代码真正要求的集合。每行有 name、value、src、ev、ts，位于 LOCK-LEDGER 起止标记之间。[核对逻辑](https://github.com/lixiaoxiao9888-create/manju-laoli-skill/blob/cbc8e437bf3404b8dad4c0694977e1b954f08127/short-drama-director/scripts/check_locks.py#L110-L225)先找区块和行，按原名检查重复，再按别名取首条，检查来源、证据、时间和值域。

| 锁项 | 机械判定 | 下游还要确认 |
| --- | --- | --- |
| 市场、〇·1 素材来源 | 国内与海外互斥。来源行有共通证据检查，没有专属选项枚举 | 市场参数是否实际传到 P1，来源触发的调研是否完成 |
| A 模型、B 画幅 | 分别只能识别一种支持值，模型 2.6 / 2.5 / 2.0，画幅 16:9 / 9:16 / 21:9 | 实际传参和提示词是否一致 |
| 角色板式、场景方案 | 四格与八格互斥，场景在单场景、分开、融合方案中排冲突 | 对应角色和场景是否逐个产出所选形式 |
| 故事板、I 风格 | 故事板判要或不要。风格须非空，未写真人、3D、2D 基底会警告 | 豁免适用范围，授权风格的真实槽位如何落实 |
| D 段缝 | 多段才列必需，识别数字选项或定格、硬切、空镜、转场等词 | 每处实际衔接是否可用，不能从一个关键词推定 |

- L3 只收 user。L4 排除空证据、代填词并要求引号或勾选等标记。L5 匹配日期外形。它们不能验证真实对话、日期有效性或原话与选值相符。下文有反例。
- 根 P0 靠显式 --multi-segment。契约复用同一检查，却从“投喂单元 2”等有限文本模式推断多段。[决策技能仍称 D 默认](https://github.com/lixiaoxiao9888-create/manju-laoli-skill/blob/cbc8e437bf3404b8dad4c0694977e1b954f08127/sd-decision-engine/SKILL.md#L27-L32)，与多段时的检查要求有差异。初始化的“前置五道锁”还列 C、M，不能当作可执行的必填项集合。
- [契约读取台账](https://github.com/lixiaoxiao9888-create/manju-laoli-skill/blob/cbc8e437bf3404b8dad4c0694977e1b954f08127/short-drama-director/scripts/audit_contract.py#L145-L202)优先用正文内联块。无块时可按“锁台账见：文件名”读稿件目录下的相对路径，允许子目录，拒绝绝对和越界路径。不是任意扫描。读取到的内容用于锁校验，其他从主稿提取的板式、场景和故事板选择不能据此假定都继承了外部锁。

## 3. P0B 从剧情动作到分镜的依据

[决策技能](https://github.com/lixiaoxiao9888-create/manju-laoli-skill/blob/cbc8e437bf3404b8dad4c0694977e1b954f08127/sd-decision-engine/SKILL.md#L15-L75)接收剧本段落、大纲或分集剧本。先把一段戏切成 3–5 个能说清动作和情绪的节拍，再查[情境映射](https://github.com/lixiaoxiao9888-create/manju-laoli-skill/blob/cbc8e437bf3404b8dad4c0694977e1b954f08127/sd-decision-engine/references/context-mapping.md#L1-L26)，先基础 12 类、再进阶 3 类，无匹配询问用户，可用 EX01。核心组合 80% 按表锁定，辅助 15% 选 1–2 条，增强 5% 每段最多一镜且限峰值。按[构图限制](https://github.com/lixiaoxiao9888-create/manju-laoli-skill/blob/cbc8e437bf3404b8dad4c0694977e1b954f08127/sd-decision-engine/references/forbidden-zone-whitelist.md#L1-L24)区分 A 类有条件解锁与 B 类必须规避。

[六列表](https://github.com/lixiaoxiao9888-create/manju-laoli-skill/blob/cbc8e437bf3404b8dad4c0694977e1b954f08127/sd-decision-engine/references/emotion-anchor-table.md#L17-L40)记录节拍、情绪关键词、服务的剧本动作、情境 ID、核心组合摘要、解锁雷区。另有情境对照、分镜数量的一句话理由，命中时附雷区清单。它们是分镜设计依据。举例说，人物伸手拦住要离开的人，需明确这一步是试探还是下决心，依据哪一拍选择机位，哪一镜承接，哪一条限制仍生效。只有镜头词，无法回答这些问题。

[CT1-P0B](https://github.com/lixiaoxiao9888-create/manju-laoli-skill/blob/cbc8e437bf3404b8dad4c0694977e1b954f08127/short-drama-director/scripts/audit_contract.py#L261-L265)仅在 full 中同时搜表名、E01–E15 模式和 80%。不解析表行、动作、比例、禁区或实际镜头。单独 EX01 反而可能误拒。[投喂检查](https://github.com/lixiaoxiao9888-create/manju-laoli-skill/blob/cbc8e437bf3404b8dad4c0694977e1b954f08127/short-drama-director/scripts/validate_prompt.py#L3880-L3895)在传入状态时调用 [STATE-8/9](https://github.com/lixiaoxiao9888-create/manju-laoli-skill/blob/cbc8e437bf3404b8dad4c0694977e1b954f08127/short-drama-director/scripts/sd_core.py#L295-L310)，核心组合按中点分词后搜整篇，缺词为警告。面板存在但完全解析不到镜行才触发此处的 STATE-9。根 P4 未转交 --state。生成全片情绪曲线的 [独立工具](https://github.com/lixiaoxiao9888-create/manju-laoli-skill/blob/cbc8e437bf3404b8dad4c0694977e1b954f08127/short-drama-director/scripts/generate_emotion_curve.py#L1-L10)也不核六列表。

## 4. 逐项核对开工表与交付代码

[契约数组](https://github.com/lixiaoxiao9888-create/manju-laoli-skill/blob/cbc8e437bf3404b8dad4c0694977e1b954f08127/short-drama-director/scripts/audit_contract.py#L61-L93)把交付项、权威源、应出现的形式放在一行。沿数组列出的文件名追查，省略目录的引用需定位到实际所属技能，例如 [asset-spatial-ledger.md](https://github.com/lixiaoxiao9888-create/manju-laoli-skill/blob/cbc8e437bf3404b8dad4c0694977e1b954f08127/short-drama-director/references/asset-spatial-ledger.md#L1-L10) 在总控。[初始化](https://github.com/lixiaoxiao9888-create/manju-laoli-skill/blob/cbc8e437bf3404b8dad4c0694977e1b954f08127/short-drama-director/scripts/audit_contract.py#L96-L132)只生成清单和取用提示，下面按运行分支逐项列出可证明的上限。没有独立分支仅指该核销器，不能据此推断其他脚本均无检查。

| 清单项 | 应回读的依据与产出 | 终检实际判定及未覆盖处 |
| --- | --- | --- |
| CT1-P0A | 总控立项与选择 | 调锁检查，细节见第 2 节。脚本加载异常为警告。 |
| CT1-P0B | 情境映射、六列表、雷区 | 三个文本条件，见第 3 节。 |
| CT1-P1A | [设定依据](https://github.com/lixiaoxiao9888-create/manju-laoli-skill/blob/cbc8e437bf3404b8dad4c0694977e1b954f08127/sd-script-engine/references/story-bible-and-ip.md#L1-L9)，世界锚与人物锚 | [full](https://github.com/lixiaoxiao9888-create/manju-laoli-skill/blob/cbc8e437bf3404b8dad4c0694977e1b954f08127/short-drama-director/scripts/audit_contract.py#L267-L275) 查两个卡名及身份外观三件套，未数角色。 |
| CT1-P1B | [台词方法](https://github.com/lixiaoxiao9888-create/manju-laoli-skill/blob/cbc8e437bf3404b8dad4c0694977e1b954f08127/sd-script-engine/references/dialogue-naturalization.md#L1-L9)，因果、关系、称呼变化 | 列在开工表，未发现对应独立判定。 |
| CT1-P1C | [表演方法](https://github.com/lixiaoxiao9888-create/manju-laoli-skill/blob/cbc8e437bf3404b8dad4c0694977e1b954f08127/short-drama-director/references/acting-direction.md#L1-L9)，角色表演主档案 | full 查档案标志和破功句式，未逐人核驱动、声线与习惯。 |
| CT2-P2L | [三清单与状态](https://github.com/lixiaoxiao9888-create/manju-laoli-skill/blob/cbc8e437bf3404b8dad4c0694977e1b954f08127/sd-asset-engine/references/three-list-extraction.md#L1-L12) | 列在开工表，未发现独立判定。三个类型都出现也可能漏掉一人。 |
| CT2-CHR | [角色模板](https://github.com/lixiaoxiao9888-create/manju-laoli-skill/blob/cbc8e437bf3404b8dad4c0694977e1b954f08127/sd-asset-engine/references/character-portrait-templates.md#L1-L10) | [四格或八格的特征组合](https://github.com/lixiaoxiao9888-create/manju-laoli-skill/blob/cbc8e437bf3404b8dad4c0694977e1b954f08127/short-drama-director/scripts/audit_contract.py#L277-L308)，整篇查找且归一空白和部分大小写。明确 M0 且无图号时豁免 CT2 资产模板。 |
| CT2-SCN | [场景模板](https://github.com/lixiaoxiao9888-create/manju-laoli-skill/blob/cbc8e437bf3404b8dad4c0694977e1b954f08127/sd-asset-engine/references/scene-grid-template.md#L1-L12)及空间事实 | [单场景分支较严](https://github.com/lixiaoxiao9888-create/manju-laoli-skill/blob/cbc8e437bf3404b8dad4c0694977e1b954f08127/short-drama-director/scripts/audit_contract.py#L310-L354)，融合分支也收格图，其余分支收格图、单图或融合图，不能证明双图真的齐全。 |
| CT2-PRP | [道具模板](https://github.com/lixiaoxiao9888-create/manju-laoli-skill/blob/cbc8e437bf3404b8dad4c0694977e1b954f08127/sd-asset-engine/references/prop-template.md#L1-L12) | [单体或视图词与禁手持等条件](https://github.com/lixiaoxiao9888-create/manju-laoli-skill/blob/cbc8e437bf3404b8dad4c0694977e1b954f08127/short-drama-director/scripts/audit_contract.py#L356-L368)。[资产页旧自检](https://github.com/lixiaoxiao9888-create/manju-laoli-skill/blob/cbc8e437bf3404b8dad4c0694977e1b954f08127/sd-asset-engine/SKILL.md#L98-L99)仍强制四格，存在差异。 |
| CT3-STY | [参数库](https://github.com/lixiaoxiao9888-create/manju-laoli-skill/blob/cbc8e437bf3404b8dad4c0694977e1b954f08127/short-drama-director/references/style-bible/director-param-library.md#L1-L8)与[风格正文](https://github.com/lixiaoxiao9888-create/manju-laoli-skill/blob/cbc8e437bf3404b8dad4c0694977e1b954f08127/short-drama-director/references/style-bible/style-prefix-blocks.md#L1-L9) | [内置 24 项词典](https://github.com/lixiaoxiao9888-create/manju-laoli-skill/blob/cbc8e437bf3404b8dad4c0694977e1b954f08127/short-drama-director/scripts/audit_contract.py#L370-L393)，识别到卡后至少两词。未匹配可无结果。没有逐槽读取权威文档。 |
| CT4-BLK | [调度方法](https://github.com/lixiaoxiao9888-create/manju-laoli-skill/blob/cbc8e437bf3404b8dad4c0694977e1b954f08127/short-drama-director/references/blocking-direction.md#L1-L10) | [full](https://github.com/lixiaoxiao9888-create/manju-laoli-skill/blob/cbc8e437bf3404b8dad4c0694977e1b954f08127/short-drama-director/scripts/audit_contract.py#L395-L412) 查空间或场景坐标系加权力几何，没有重放人物和道具移动。 |
| CT4-SBD | [逐镜模板](https://github.com/lixiaoxiao9888-create/manju-laoli-skill/blob/cbc8e437bf3404b8dad4c0694977e1b954f08127/sd-storyboard-engine/references/storyboard-sheet-template.md#L1-L10)与图形清单 | full 查故事板图、面板或格子标记及图形化清单，识别到不要故事板可豁免。未逐镜验九字段。 |
| CT5-P4F | [段缝](https://github.com/lixiaoxiao9888-create/manju-laoli-skill/blob/cbc8e437bf3404b8dad4c0694977e1b954f08127/short-drama-director/references/segment-splicing.md#L1-L9)和[模型适配](https://github.com/lixiaoxiao9888-create/manju-laoli-skill/blob/cbc8e437bf3404b8dad4c0694977e1b954f08127/short-drama-director/references/model-adapters.md#L1-L9) | [只需站位声明、时间轴分镜两个标题](https://github.com/lixiaoxiao9888-create/manju-laoli-skill/blob/cbc8e437bf3404b8dad4c0694977e1b954f08127/short-drama-director/scripts/audit_contract.py#L414-L418)。详细格式由其他检查承担。 |
| CT5-P45 | [预演依据](https://github.com/lixiaoxiao9888-create/manju-laoli-skill/blob/cbc8e437bf3404b8dad4c0694977e1b954f08127/sd-storyboard-engine/references/p45-previs-storyboard.md#L1-L15)和独立附件 | [统计站位行的不同具名对象与不同场景](https://github.com/lixiaoxiao9888-create/manju-laoli-skill/blob/cbc8e437bf3404b8dad4c0694977e1b954f08127/short-drama-director/scripts/audit_contract.py#L420-L463)。命中三人或两场景才进入判定。重复画幅标题的分支只有 pass，未独立核跨段长镜。 |
| CT6-P5Q | [素材形态](https://github.com/lixiaoxiao9888-create/manju-laoli-skill/blob/cbc8e437bf3404b8dad4c0694977e1b954f08127/short-drama-director/references/asset-delivery-modes.md#L1-L12)、接线单、报告、连续性 | [拆为 WIR 与 LED](https://github.com/lixiaoxiao9888-create/manju-laoli-skill/blob/cbc8e437bf3404b8dad4c0694977e1b954f08127/short-drama-director/scripts/audit_contract.py#L465-L477)。前者查接线单、控制什么、不控制什么，前 400 字含 M0 可免缺单错误。后者 full 查台账名称及 SET_STATE。未核报告文件和逐段出口。 |

真正读取权威正文的例子是 [compile_episode_brief.py](https://github.com/lixiaoxiao9888-create/manju-laoli-skill/blob/cbc8e437bf3404b8dad4c0694977e1b954f08127/short-drama-director/scripts/compile_episode_brief.py#L140-L177)。它从总控提取九条红线，从风格文件按 01–24 提取卡题及正文，也允许显式自定义。隔离调用成功取得红线与 07 卡。相比只搜成稿关键词，这个动作能证明指定文本已被提取，具体镜头是否符合仍要回看。脚本头部沿革里的旧卡数和初始模板描述不能当作当前能力清单。

### 范围会改变结果

| 初始化选择 | 实测行数 | 运行时差异 |
| --- | ---: | --- |
| full，未缩小交付 | 15 | 并非 15 个独立断言。显式核全项目应同时给 --mode full 和 --delivery full-project。 |
| board-lite | 12 | 初始化减去 P0B、P1B、BLK。运行还跳过 full 专属的 P1A、P1C、SBD、LED 等，缺锁可降警告。 |
| full 加 agent-bundle | 8 | [保留](https://github.com/lixiaoxiao9888-create/manju-laoli-skill/blob/cbc8e437bf3404b8dad4c0694977e1b954f08127/short-drama-director/scripts/audit_contract.py#L479-L491) CT2、CT3、CT5、CT6-WIR，P2L 仍无独立分支。 |
| full 加 feed-only | 2 | 表仅 P4F 和 WIR，运行仍可能报 P45。没有另册信号还保留 CT2 缺项。 |

[模式自动判断](https://github.com/lixiaoxiao9888-create/manju-laoli-skill/blob/cbc8e437bf3404b8dad4c0694977e1b954f08127/short-drama-director/scripts/audit_contract.py#L233-L254)与[交付范围推断](https://github.com/lixiaoxiao9888-create/manju-laoli-skill/blob/cbc8e437bf3404b8dad4c0694977e1b954f08127/short-drama-director/scripts/audit_contract.py#L569-L587)是两步。后者遇到画幅风格标题且未指定 delivery，会剔除另册声明行再判断。无资产模板标记按投喂单元处理，有资产而无内部档案标记按交付主档处理。不能让缺失的内容反过来决定承诺范围。

[validate_prompt.py 的 C31](https://github.com/lixiaoxiao9888-create/manju-laoli-skill/blob/cbc8e437bf3404b8dad4c0694977e1b954f08127/short-drama-director/scripts/validate_prompt.py#L6222-L6243)也调用契约函数。显式契约或有效 delivery 下缺项为错误，仅因项目文档触发时缺项为警告。此处没传 base_dir，和直接跑契约 CLI 有差别。根 P4 另跑契约 CLI，两次命中可能重叠，不能计成两份独立证明。

## 5. 文件核销要看究竟打开了什么

[对外交付约束](https://github.com/lixiaoxiao9888-create/manju-laoli-skill/blob/cbc8e437bf3404b8dad4c0694977e1b954f08127/short-drama-director/SKILL.md#L224-L235)压缩到主文档和预演附件，主文档集中资产与分镜提示词，合并后改为文内定位。立项依据、情绪锚点、角色档案和台账有内部用途，不能为了满足全文搜索就全部塞入投喂词。[交付表](https://github.com/lixiaoxiao9888-create/manju-laoli-skill/blob/cbc8e437bf3404b8dad4c0694977e1b954f08127/short-drama-director/SKILL.md#L608-L610)将预演写作默认交付，代码只拦截部分触发情况。

| 文件或关系 | 读取深度 | 不能据此宣布的结果 |
| --- | --- | --- |
| 当前主稿及另存的锁台账 | 契约 CLI 打开主稿，有条件解析并打开锁台账 | 其余所有分册已找到、适用且齐备 |
| “资产另册” | [正则](https://github.com/lixiaoxiao9888-create/manju-laoli-skill/blob/cbc8e437bf3404b8dad4c0694977e1b954f08127/short-drama-director/scripts/audit_contract.py#L137-L142)甚至接受若干泛称，影响 feed-only 过滤，不解析目标。[根入口打包前](https://github.com/lixiaoxiao9888-create/manju-laoli-skill/blob/cbc8e437bf3404b8dad4c0694977e1b954f08127/run_stage.py#L97-L114)另做解析预检 | 另册存在，图号齐全，内容符合模板 |
| 预演故事板 | 主稿查词或豁免。专检直接读附件，按段、格数、每格六问、占位及图片声明等检查。[显式参数](https://github.com/lixiaoxiao9888-create/manju-laoli-skill/blob/cbc8e437bf3404b8dad4c0694977e1b954f08127/sd-storyboard-engine/scripts/check_p45.py#L296-L317)可另给投喂稿、期望段数及 M2 | 根 P45 仅转发文件，不能自动知道缺少的尾段。拒绝故事板的选择在两个契约项都有影响，不能默认不同产物永远共享同一豁免 |
| 项目 JSON | [project_bundle.py](https://github.com/lixiaoxiao9888-create/manju-laoli-skill/blob/cbc8e437bf3404b8dad4c0694977e1b954f08127/short-drama-director/scripts/project_bundle.py#L65-L162)核 ID、引用、时间覆盖、跨段状态等，[导出](https://github.com/lixiaoxiao9888-create/manju-laoli-skill/blob/cbc8e437bf3404b8dad4c0694977e1b954f08127/short-drama-director/scripts/project_bundle.py#L199-L228)资产和分镜两份 Markdown，语义仍需复核 | 不能反向证明项目中原有全部文件已按正文签收 |
| 生成段映射 | [专用校验器](https://github.com/lixiaoxiao9888-create/manju-laoli-skill/blob/cbc8e437bf3404b8dad4c0694977e1b954f08127/sd-qc-engine/scripts/validate_seedance_segment_map.py#L12-L40)针对结构化段、镜、对白切片、边界与交接状态 | 没有出现在根五阶段分派中，不能假定用户走 P4 就验了此表 |

因此要分别回答四个问题。开工范围中有哪几项？实际打开了哪些文件？每个对象的字段和引用是否齐？专业方法是否真的落实到镜头？任何一项未知，都要标清未核范围。

## 6. 隔离复验

在固定上游快照的临时目录，按 Git blob 校对取用文件，仅用模拟 Markdown、内置样本与内存状态。检查命令相对于上游仓库根，以下 S 为 short-drama-director/scripts。数字是进程退出码，0 允许警告。调用函数的结果另列。

- L 取 check_locks.TEMPLATE，只把时间占位改成 2026-11-25T14:20。它含示例原话，专用于测试。F 取[核销器自测样本](https://github.com/lixiaoxiao9888-create/manju-laoli-skill/blob/cbc8e437bf3404b8dad4c0694977e1b954f08127/short-drama-director/scripts/audit_contract.py#L512-L523)，即八个字符串拼接后附 L。它有一行情绪关键词，没有真实六列表、逐人资产和完整七栏。
- U 为以下五行。测试目录没有 missing.md。三人版只在站位标题后追加“@甲 @乙 @丙”。P 为[预演自测 good](https://github.com/lixiaoxiao9888-create/manju-laoli-skill/blob/cbc8e437bf3404b8dad4c0694977e1b954f08127/sd-storyboard-engine/scripts/check_p45.py#L229-L249)，保存为“示例-预演故事板.md”。
- 入口 A 表示 python3 "$S/audit_contract.py" 文件，R 表示 python3 run_stage.py --stage 阶段 文件。核对清单行数使用 A 的 --init 替换文件参数，加第 4 节相应模式。除注明外不传交付参数。

```text
【画幅风格】
【站位声明】
【时间轴分镜】
素材接线单 控制什么 不控制什么
资产另册：missing.md
```

| 操作 | 观测结果 |
| --- | --- |
| R P0 输入 L，再去 D，最后对去 D 版加 --multi-segment | 0、0、1。条件未传与明确多段结果不同 |
| L 分别把第一项来源改 default、清空第一项 ev、B 同写两种画幅、重复 B 原行 | R P0 均 1 |
| L 分别追加别名“画幅”的反向值、只改 B 值保留矛盾原话、把日期全改为 2026-99-99 | R P0 均 0。可见名称、原话和值未严格互证 |
| A F --mode full，再分别删除情绪行、只把 E04 改 EX01 | 0、1、1。完整样本仅打印 12 个 PASS，不能把退出 0 解释为清单 15 行逐项完成 |
| F 去台账，--mode board-lite | A 返回 0，缺台账降为 WARN |
| F 改为引用同目录 L 文件、缺失文件、越界路径，A --mode full | 0、1、1。同目录版本直接调 audit_markdown 且不给 base_dir，返回 CT1-P0A 缺块 |
| F 的同目录引用版给 validate_prompt.py --delivery full-project | 3，稿件形态不匹配，在 C31 前退出。C31 参数差异来自源码，不能把这次退出算作 C31 拒绝 |
| A F --mode full 分别加 --director 07、--director 99 | 1、0。前者 CT3-STY，后者没有对应卡检查通过的证据 |
| R P1、R P2 分别读 F | 均 1。前者含 E1 体量不足，后者 A0 零资产块 |
| A U，删除末行后再跑，原 U 加 --mode full --delivery full-project | 0、1、1。第一次只报 P4F、WIR 通过，第二次报缺三类资产，第三次还查上游 |
| 三人版 U，再追加一行“预演故事板：⛔未附”且无理由 | A 返回 1、0。无理由仍被当成已说明。将追加版作为附件给 R P45 返回 1，P451 未识别到段 |
| R P4 U --no-board --no-bundle | 1。投喂闸门找不到投喂单元，子进程退出 2，契约子进程 0，组合判失败 |
| R P45 P，再以 python3 sd-storyboard-engine/scripts/check_p45.py 文件 --segments 2 复核 | 0、1。P457 精确报缺第 2 段 |
| sd_core.verify_feed_against_state，段1 的 camera_combo_80 为“侧角·中近景”，先只给“段1”，再换行加“段2 侧角 中近景” | 前者 STATE-8 警告，后者无警告。错误段落可以满足全文搜词 |

另跑 check_locks、audit_contract、check_asset_blocks、sd_core、project_bundle 的 --self-test，五项均退出 0。未运行受保护工作台、打包分发、全套回归、真实作品或媒体生成。以上只说明固定版本这些入口的行为，不能推断外部 Agent 会自行遵守文字步骤。

## 7. 对本仓的取舍

本仓已有可直接利用的四处依据。以下是研究建议，未新增规则、表单、脚本或实施批次。

| 已有位置 | 能复用的事实 | 应追问的缺口 |
| --- | --- | --- |
| [制作总控 task](https://github.com/dehuadong/novel-to-drama/blob/03c05d6421d0718f29a68de1a7d8d422cdd5a596/.agents/skills/storyboard-director/scripts/production_resources.py#L553-L646) | 返回必需、条件资源和阅读顺序等上下文 | 装配出文件路径后，能否从该任务的实际作品指出用到哪条方法，哪些对象还没写？ |
| [阶段必交检查](https://github.com/dehuadong/novel-to-drama/blob/03c05d6421d0718f29a68de1a7d8d422cdd5a596/.agents/skills/storyboard-director/scripts/production_records.py#L862-L903) | P10 清单、风格、分类与条件白模，P11 逐场，P12 逐单元视频、接线、预演，P13 声线及音频，P14 交付与审查 | 清单自身少列一个应有角色或末段时，谁从获准剧本、场次映射和任务范围独立发现？ |
| [制作校验入口](https://github.com/dehuadong/novel-to-drama/blob/03c05d6421d0718f29a68de1a7d8d422cdd5a596/.agents/skills/storyboard-director/scripts/production_validation.py#L450-L509)与[成对登记检查](https://github.com/dehuadong/novel-to-drama/blob/03c05d6421d0718f29a68de1a7d8d422cdd5a596/.agents/skills/storyboard-director/scripts/production_validation.py#L4-L44) | 已有实际记录、文件和阶段检查路径 | 总控调用和直接进入专业技能时，是否带入同一工作线、应交集合、条件决定和必要上游文件？逐入口实测后方可判定 |
| [P14 范围反查](https://github.com/dehuadong/novel-to-drama/blob/03c05d6421d0718f29a68de1a7d8d422cdd5a596/.agents/skills/ai-production-prompt-development/references/prompt-assembly-and-review.md#L35-L51)与[交付和审查结构](https://github.com/dehuadong/novel-to-drama/blob/03c05d6421d0718f29a68de1a7d8d422cdd5a596/.agents/skills/ai-production-prompt-development/references/prompt-assembly-and-review.md#L155-L174) | 已要求先列应交对象，反查实际正文与独立执行稿，逐条审查 | 应在开工时就使用这份范围依据，不能最后只从当前已有文件推断完整性 |

**建议优先验证一个贯穿案例。** 假定获准范围明确有两个生成单元，第二单元新增一人、一句对白和一次交物。开工先从剧本与分场依据列出这三项。制作时对照已有方法，核 P10 图号与状态、P11 为什么此时切镜及交物前后手位、P12 每段时码及视频/接线/预演、P13 对应说话人和声音时段。P14 沿同一范围逐项打开真实正文反查。分别拿掉第二单元、保留文件却删掉交物、把对白放到另一段，观察哪一层能定位。此为待验证案例，未声称本仓存在上述漏洞。

- 可机械判断的缺件、错指、缺字段由对应检查定位。专业简写、情绪选择与镜头效果由 Agent 对照方法和正文复核。回到负责阶段修正，重查原失败项并返回原任务。仅用户保留决定缺失时再问用户。
- 共用的范围和汇总责任归制作总控。阶段专有判断归各自技能，直接进入也明确何时读哪份依据、运行哪项现有专检。专业判据只维护一处。已有结果不重复发明第二张台账。
- 不照搬上游锁项、市场和模型询问、情境编号、权重比例、文件件数、关键词豁免或阶段编号。保留本仓剧本开发和制作分离、外部剧本接入、人读正文与机器记录分工。P0B 可借鉴的是将剧情动作、选镜依据、对应镜头连起来，先查现有导演叙事与分镜方法能否承担。
- 上游结构指纹的用途是发现疑似缺项。它既不能证明读过完整模板，也不提供制作文件修改历史的解决依据。本次不恢复已撤销的版本保护方案。
