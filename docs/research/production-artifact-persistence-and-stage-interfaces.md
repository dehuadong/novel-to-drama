# 制作成果落盘、全剧资产与分集上下游协作专项研究

[研究工单 #1185](https://github.com/dehuadong/novel-to-drama/issues/1185) · 2026-12-30 · 第二批研究结论，待审阅

## 1. 结论与判断边界

《狐女永儿》已经可以从主线恢复到第 11 阶段的源镜复核任务。**能恢复、能再发布、源镜可签收、生成段可执行是四个不同的判断。** 当前只证明了第一项。优先解决发布路径、批次范围、导演段版本、入口回放和资产使用范围。只换目录、补 HTML 或给每份资产加编号，仍会把旧状态送到下游。

建议保留既有制作工作线、正式配对记录与专业分工。通过同一来源回答三类问题：制作人员按集和镜找素材，Agent 按范围和版本取证，生成模型只收到允许的正文与实际可用引用。全剧索引、分集接线、接缝素材单各有不同的查询对象，共享底层记录。

研究没有修改作品、脚本、授权、验收或阶段状态。P12、P13 后期及 P14 仅核对静态方法、现有实现和既有验收设计，未运行制作、模拟回签或生成媒体。文中的修订方向均为建议，后续须单独确认。

### 固定基线

- 本仓库 [0d7c9c55](https://github.com/dehuadong/novel-to-drama/commit/0d7c9c55285651439e3bd4281da8d1a885cb51a8) 包含第一批作品。只读剧本仍锁定 [de0dba78](https://github.com/dehuadong/novel-to-drama/commit/de0dba782ebd3750f80ab501e66a7a18c2b7c9bd)。两次提交之间仅增加 221 个作品与输入文件，原根目录条目未改。制作工作线 main 与 Git 分支分开解释。
- 参考范围仅限 dehuadong/manju-laoli-skill，冻结于 [9dcdc528](https://github.com/dehuadong/manju-laoli-skill/tree/9dcdc52816e68e28134e738a6d3b4ea5d801e731)。逐次核对四次提交的变更路径，去重共 63 条，其中 60 条仍在当前树，根级 run_stage.py 和两个迷你工作台启动文件不在当前树。按当前入口、实际被调用的脚本及文件契约判定，历史名称不作现行要求。
- 本库规范见 [AGENTS](../../AGENTS.md)、[四层协作](../standards/skill-gate-method-collaboration.md)、[阶段门与决定权](../implementation/production-gates-and-decision-rights-design.md)。既有 [分集布局](../implementation/multi-episode-production-layout-design.md)、[场景与白模](../implementation/p10-p12-scene-blocking-reference-design.md)、[生产板与预演](../implementation/p11-p12-production-storyboard-and-previs-design.md)、[导演段与模型适配](../implementation/p11-director-segments-and-p12-model-adaptation-design.md)、[终审与交付分离](../implementation/p14-quality-control-and-delivery-separation-design.md) 是复用依据。
- 已合并 [#1173](https://github.com/dehuadong/novel-to-drama/pull/1173)、[#1174](https://github.com/dehuadong/novel-to-drama/pull/1174)、[#1175](https://github.com/dehuadong/novel-to-drama/pull/1175)、[#1176](https://github.com/dehuadong/novel-to-drama/pull/1176) 分别覆盖源镜复核与导演段、执行区间、生产板与终稿反查、下游和历史兼容。既有 [交付研究](manju-laoli-delivery-contract-and-stage-audit.md) 与 [阶段研究](manju-laoli-stage-execution-and-state-checks.md) 只说明当时分析过的目标，不以文档存在推断作品已执行。

## 2. 第一批保全结果与残留风险

从 [作品入口](../../制作/狐女永儿/README.md) 读取 [项目配置](../../制作/狐女永儿/production-project.json)、[状态](../../制作/狐女永儿/production-state.json) 和冻结汇编。合并采用快进，主线提交与作品提交相同。合并后回读主线 SHA、文件树和状态。用此前从该提交取回且经 Git 对象摘要逐一核对的内容，在独立目录重建项目，执行前后均验 221 个文件。生产运行依赖按主线树逐项验证 186 个文件。未依赖聊天记忆、临时汇编副本或重新生成的分镜。

|核对项|实测结果|能证明的范围|
|---|---|---|
|恢复|recover 返回 OK / READY，P11、N2D-P11-T05|可以定位下一项，不能据此推进阶段|
|项目上下文|project context 返回 PARTIAL，索引 509 条，8 条 SPEECH_UNCERTAIN 分布在第4、6、13、22、38、46、56、58集|未决语音均在前三集外，仍须保留|
|正式文件|71 组 Markdown 与 JSON 的文档路径、两端 SHA-256、版本及身份一致|P10 共10组、P11 共60组、P13前置1组。立项、导航和查阅副本不算额外正式记录|
|P10|图1—68连续，68项图像提示词检查通过，25个人物站位入口，8份声线属于P13|计划图未挂载。未验真实画面、音色或接触受力|
|P11|12场、105镜、73次发言、33个已写入的导演段、48份附件、347格；12场专项选择通过|专项选择通过不等于分镜回签。正式登记回放仍有版本问题|
|原门复现|P10 的280条与 P11 的236条检查按检查项、状态、诊断码、记录号分组与原包一致，均为 ERROR|两阶段各有204个场缺失及来源头失败。P11另有上游未签收和12场正文联合检查失败|
|范围|P10、P11、P13在制，P12和P14待启动，均未签收|作品已入库，未把在制成果改成通过|

原始证据见 [P10检查](../../制作/狐女永儿/复验/P10-全剧检查.json)、[P11检查](../../制作/狐女永儿/复验/P11-全剧检查.json)、[镜头入口表](../../制作/狐女永儿/复验/单镜白模.json)。登记中的旧绝对路径属于原始证据。下面的独立探针在联合检查阻塞后拆开读同版数据，不改变原报告判态。

## 3. 参考库四次变化及本库采纳程度

### 3.1 变化顺序

|参考版本|本次核到的变化|判断时须避免的误读|
|---|---|---|
|[b5830ade](https://github.com/dehuadong/manju-laoli-skill/commit/b5830ade15ae276aed939323a071be5cc81245e9) · 50条变更|项目导航、全剧编号、分类原卡、分集接线、契约核销与独立视频正文。早期六类标识含 BRG|“单一资产来源”值得保留。旧的六类写法不能直接作为最新协议|
|[8773d497](https://github.com/dehuadong/manju-laoli-skill/commit/8773d497960642154f60401faa463dc1dc6225b0) · 33条|引用展开到编码、图号、名称与用途，关联镜中造型，补空间路线与文戏异象事件|只做字符串替换会漏掉版本、持物、发声人和实际画面|
|[2c4c62fb](https://github.com/dehuadong/manju-laoli-skill/commit/2c4c62fbc81a738066501137a28a1ce6d78da702) · 38条|机位与地标投影、可见文案分离、真实尾帧或硬切或非连续，退役 BRG 和跨段动作衔接板|历史材料仍有跨段板、图SEAM等表述。现行分集校验用五类编码和切点条件|
|[9dcdc528](https://github.com/dehuadong/manju-laoli-skill/commit/9dcdc52816e68e28134e738a6d3b4ea5d801e731) · 25条|按场写全集时钟、镜头三态、入场衔接与双遍审片。分镜回签后按模型编排整镜单元|参考库的 P3/P4 与本库 P11/P12 的职责有对应关系，段层次和批准机制不同|

### 3.2 对标矩阵

“已吸收”只指对应能力在方法及实现有依据。“部分”包括通用能力已有、实例接线不足的情况。“缺口”按本次可见运行路径判定。“保留本库”指本库能表达更细的需求。“不照搬”指机制冲突或已退役。参考脚本位于下列 R1—R7，本库 S1—S8 见文末。

|能力|判断|依据、缺口及处置|
|---|---|---|
|正式输入与立项|已吸收|S1 有冻结剧本、规格、授权、锁、七节立项、分集登记。沿用外部剧本入口，不要求走剧本开发流程|
|项目总导航|部分|R1 按全剧资产与分集文件进入。本库有总索引、作品 README，但后者为本次保全附加，分集登记侧重管理，缺少稳定的制作人员入口|
|全剧母版与逐集复用|部分|R1 按首用、母版、处理和使用记录查卡。S2 有共享分类、派生来源、稳定图号和版本，实例缺少可复算的跨集使用视图|
|五类编码|部分|参考库五类分别是 CHR 角色、SCN 场景、PRP 道具、POS 站位、STB 逐镜生产板。S2 有对象与目标 ID，未提供该五类人读索引和别名映射|
|旧 BRG 和投喂语法|不照搬|R1、R4 当前五类正则不接受 BRG。保留现有机器 Ref、中文名与 @图片N 等平台别名的分工，不把旧 @//类型/NNN 或新组合串直接塞入正文|
|分类粒度与变体|部分|角色按五类合稿，场景、道具、特效、白模按类合稿。已有每目标标题与纯文本块，适合先生成只读独立卡。图29、30、31为同一文书三态，不能只按中文名合并|
|分集提前接线|缺口|R1 在导演设计前已有分集清单，定镜后补入口。本库 P10 有资产盘点、P11 有 uses、P12 有逐段接线，中间缺少面向人的可追溯分集候选与差异检查|
|分场与时钟|已吸收|R2 与 S3 均有场、镜、顺序、对白、剪辑依据。本库按场稳定镜号、集内累计时码即可生成全局镜序视图，无须改源镜ID|
|三态与双遍审片|部分|R2 逐镜起始、关键帧、结束，按场取默片、带声证据。本库有相位、镜内时窗、入出场、事件、人工预演。未证明本批每镜三态可回放，专项选项不能替代审片证据|
|冻结与回签|部分|R2 核用户原话及分场稿摘要。S3 区分T05来源复核、T06版本和接受决定。保留分层摘要，不能把选择三种专项、进入制作或入库授权当成签收|
|场景与站位|保留本库|S2、S3 支持单景、分离、融合，检查人物朝向、持物和几何。R3 的地标校验可补证。不能把空场当人物入口或让每一镜无条件新制白模|
|空间投影|部分|R3 对机位、地标、地平线与可见投影交叉复核。本库有摄影与调度方法、轴线和镜头参数，未见本批形成可供跨板复用的逐机位投影证据。定性轴线不能声称已做标定|
|非战斗异象|部分|R5 事件和节拍关联镜头。本库视觉特效专业已覆盖显形边界、环境和转场。图37是静态风缘，跨空间去向、遮断时点、包袱承托仍须回到相位和场景证据|
|导演段和模型单元|保留本库|R4 按时长和场界偏好规划整镜，过长单镜退回。S3、S4 允许导演先定不依赖模型的段，再按许可区间细分，保护对白和动作，保留父段映射。不要再加一套并行分段器|
|预演与生产板|已吸收|本库源镜人工预演和三种专项、实际执行段生产板、终稿预演反查分工明确。347格均为P11源附件，不能把它们登记成已获准投喂的STB|
|素材引用与容量|保留本库|S4 能分辨计划、实际挂载、范围、来源、容量和控制排除项。参考库完整名称绑定可用于可读索引，不替代挂载回执|
|实际切点与跨段承接|部分|R4 有三类切点和理由核对。S4 有首帧、普通参考、延长、区间和来源；S6 有连续性相邻对。缺少制作前后共用的查阅视图及候选缝到实际边界的核对|
|配音与声桥|保留本库|S5 有前置声线、逐句时间窗、后期事件、声桥与实际来源版本。将视觉缝关联到声画证据，不把每个跨段对白都变成声桥|
|终审和交付|已吸收|S6 按单元展开实物，核六节、九项与连续性。跨集沿用总控后集入口及全片复验，不能用本次保全或HTML代签|
|HTML 与模型侧取用|部分|R6 存在看板、时间线导出和分集简报。本库有按版本读取、切片、反查及导出职责。作品有手工HTML，缺少从同版记录稳定重建、失效标识和复制边界验证|
|批次、恢复与发布|部分|S1、S7 可恢复及追踪影响。实测全剧清单与首批库存、发布暂存路径存在独立冲突。Git保全不等于注册事务可复演|
|工作台启动器、平台导出及全量数字档案|不照搬|本次只需要可靠查阅与可重建证据。根级启动器、SRT/CSV、平台适配和每镜强制测量均无本批新增需求，不能由参考库存在推出必须引入|

## 4. 从真实项目复现的断点

### F1　恢复成功后，原样试发布仍找不到输入

在独立复制的主线目录，使用现有状态作为输入、项目外空目录作为 staging-dir，执行 update-state 干跑，不加 --apply。返回 INPUT_INVALID，指向 制作/剧本材料-制作只读汇编.md。根配置的 ../../剧本材料-制作只读汇编.md 在真实作品根解析正确。S2 的 publish_pairs 在 root.parent 下再建临时层并复制作品，随后在新层级读取同一相对路径。相对锚点改变。

对照实验仅在另一隔离副本增加同摘要的临时输入，再以原状态干跑得到 applied=false、changed_artifacts=[]。正式主线仍只保留一份汇编。建议后续按正式配置解析原只读输入，暂存核验保持身份、摘要和授权范围，禁止把影子文件作为落盘要求。此问题与整剧检查分开复现。

### F2　全剧目录、授权批次与已登记范围混用

S1 的 catalog 读取60集，P10 inventory.unit_ids 只有前三集。select 在 EP0004 触发 UNIT_NOT_IN_INVENTORY。全剧来源检查缺204场；12场正文联合检查均返回相同集号，不能把它们理解成12场各自已发现内容错误，也不能认定消除集号错误后即通过。S1 的 storyboard_returns 还会遍历相关单元。现有按集投影与范围参数不自动构成独立批次验收。

建议区分全剧计划、当前获准集合、实际登记以及已签收的版本。批次检查只读授权单元和所需依赖，不能用空记录填远期集。当前若只核第2集，仍要取得第1集出口、共享资产和已声明的去向；未制作的后续集列未评估。全剧检查保留完整覆盖义务。不要将全剧缩成3集或把资产盘点当授权。

### F3　分集可见、登记用途和实际引用不同

从标准 project context 按 S1 的 select 取本集，在各场顶层 uses 去重 IMG 引用，与 P10 目标记录逐一核对。

|集|选择器返回图像目标|usage_units 声明含本集|场稿直接引用|直接引用中未列本集|标准白模入口 / 单独记录|
|---|---:|---:|---:|---|---|
|EP0001|68|30|27|无|8 / 2|
|EP0002|68|28|25|无|4 / 5|
|EP0003|68|31|24|图32|4 / 2|

23 条资产和 68 条图像目标均有 usage_units，均未提供 S1 的 belongs 和 S2 的 match_entries 识别的可选 unit_ids。于是共享可见范围没有收窄。**可见 68 并不表示每集要用 68 张**。图源依赖、场内直接引用、实际投喂和挂载是四种关系。首两集的额外三张均为空场来源。第三集另有旧造型、景别和几何来源，不能按集合差就删除。

[图32后房留灯](../../制作/狐女永儿/P10-assets/main/props.md) 的 usage_units 仅 EP0002，[第三集第一场](../../制作/狐女永儿/P11-storyboards/main/EP0003/SC003001.md) 资产栏和对应 JSON 明确使用图32。直接把 usage_units 改名为 unit_ids 会遮掉第三集的真实需要。应先按真实引用、变体母版、空场来源和声线身份核清，再决定适用域。共享未限集不等于当集使用。现有[跨集共用表](../../制作/狐女永儿/交付/main/跨集共用/资产与承接.md)只有表头与章节，不能当本批复用已经核销的证据。

### F4　图号存在，但入口状态回放不完整

取每集注册场稿，调用 director_sources、match_entries，按 shot_ref 对比 ordered_shots 中已写的 entry_white_ref。自动选中16处，另9处有独立镜号与白模却未成为标准回放入口。它们是图47、52、54、55、57、60、61、63、67。标准回放未经过这九处，不能报告25处均已自动接通。

|源镜|镜头证据|按场首状态回放的差异|
|---|---|---|
|SC001004-SH0006|图52，园内草地，来源图6|仍是图1山道，同一人不代表同一空间|
|SC002004-SH0004|图60，书房图8，仅张鸾|仍为后房图12，保留媚儿与张鸾|
|SC003004-SH0009|图67，留袖，媚儿与张鸾|同一书房仍列雷允恭和随从组|

S2 的 white_state_at 以场入口的人物和物件集合投影已发生事件，S3 的 entry_points 按状态变化决定重取。作品另写的 blocking_resets / blocking_entry 并没有在这条投影路径切换几何与实例集合。第二集有5个独立入口，但四场 state_events 合计为零。对白、分镜描述和独立白模能供人理解，不能自动等价成机器事件。

后续优先在既有入口与镜内事件体系选一个实际生效的表达。空间切换、人物入退、持有者变化需有明确时点，切前不得提前换，切后不得回用上一场集合。P10 持有图号，P11 持有场面事实，P12 应重放同一结果。先排除状态投影遗漏，再决定是否需要补图。

### F5　已写段表的版本不等于正式登记可复核版本

以 S7 的 records 和 S2 的 plan_boards 加载三集，单独调用 S3 的 registered_director_plan(..., verify=True)。三集分别在 SC001001、SC002001、SC003001 报 BOARD_PLAN_INVALID，字段为 director_revision。每集检查在首次失败处停止，不能扩写成33段各自出错。

S7 将 id、kind、uses 与记录 data 一起装入 payload。S3 的 director_plan 排除导演段衍生字段和模型信息后计算源摘要。这三个外层字段参与正式读取的摘要。只在内存对三项做每集 8 种组合的诊断对照，只有同时去掉三项才与原段稿吻合。原段稿与登记读取的摘要输入形状不同，**并非合并改变了文件**。不能据此从生产核验中删除依赖，也不能只重写版本字符串。建议生产与复验共用同一登记投影，保留对实质引用变化的失效能力，原稿按授权重新走同版复核。

另查 S1 的 director_review_key 和 has_director_review，三集均无对应的 T05 复核凭证。105 镜的 professional_refs 列表均为空，71 组中没有 professional_review。空列表不能证明未做艺术判断，也无法证明所有已触发专业任务已回传。须按实际任务和使用条件核查，不能批量补造签名。专项选择、专业审读、冻结段、用户验收分别核实。

### F6　用户查阅与机器可追溯范围

主线已有 [HTML](../../制作/狐女永儿/查阅/狐女永儿-前三集导演查阅.html)、[合读稿](../../制作/狐女永儿/查阅/狐女永儿-前三集导演分镜.md)和历史版。正式状态只登记配对文件，手工查阅页没有形成与这些记录的自动同版约束。此前另做的资产索引及接缝样表并未并入正式生产记录。本研究没有将提案编号或样表提升为原件。

## 5. 产物、读取职责与交接时点

以下为本库现行相对路径和必要的消费关系。WL 是工作线，UNIT 是集，SC 是完整场号。常规正文的机器记录位于 records/WL/P阶段/ 下同相对位置的 JSON。登记历史、配置、决定与派生页面不强行套用正文配对。路径种类以 S2 的 KINDS、RECORD_KINDS 为准。

|生产者及现行文件|人读内容|机器事实或定位|下游及失效影响|
|---|---|---|---|
|P0 · production-project.json、production-state.json、交付/00_立项包.md、总索引、分集登记、跨集共用|规格、输入、锁、范围和进度|只读修订、决定、阶段、工作线、artifact 列表、摘要|所有阶段先读取有效范围。剧本换版须评估命中场、依赖与接受状态|
|P10 · P10-assets/WL/inventory.md、style.md、characters/分类.md、scenes.md、props.md、static-vfx.md、white-blocks.md|图号、状态、提示词和来源角色|对象、图像目标、依赖、几何、占位者、图号历史|P11引用并按真实入口要求补图；P12取获准变体；P13核角色身份。区分文件修订与实际影响|
|P13 前置 · P13-audio-prompts/WL/voice-profiles.md|固定声线、完整音色和声景|voice_profile、soundscape、角色和剧本来源|P11演法及P12内联发声复用。音色变化复核引用说话人，不擅改台词|
|P11 · P11-storyboards/WL/UNIT/SC.md，panels/SC/类型.md，条件 reviews/SC.md|导演任务、视线、机位、动作、对白、切点、源格及复核|场镜 ID、局部相位、事件、受保护窗、源格范围、段版本及邻缝|T05按源稿和源格审读，T06定导演段。P12消费有效版本，P13读取表演与声窗。不能由P12替上游改动导演事实|
|P12 · P12-video-prompts/WL/UNIT-video.md、UNIT-wiring.md、UNIT-previs.md|唯一投喂正文、逐段接线、生产板、适用终稿预演|父导演段、实际执行区间、镜行映射、参考来源、板格、媒体时点|模型只取可用文本和已具备的素材。边界重排后重核接线、声画归属、预演和两侧接缝|
|P13 后期 · P13-audio-prompts/WL/UNIT-audio.md|后期台词、环境、拟音、音乐、声桥、混音与静默|utterance、sound_event、edit_link、bgm_cue 和关联区间|P14按实际版本与声源检查。台词窗冲突回P11，执行边界冲突回P12，后期演法归P13|
|P14 · P14-delivery/WL/UNIT/delivery.md、review.md|实物导航、六节交付、九项终审及未核事项|manifest、review、顺序节点与相邻关系、证据和版本|终审只读引用上下游。缺件回责任阶段，变更后重查受影响的单元及跨集边，不把打包作为验收|

### 同一目标的四种读法

- 制作人员从集名进入，按角色、场景、道具、白模与生产板找目标。全剧索引展示编号、名称、首用、母版、分类、使用记录，补充链接到具体图号、来源和当前版本。母版、变体、场景状态与单镜临时状态分别说明。
- Agent 按项目、工作线、集场、源镜、版本解析 canonical Ref，用 locator 取 Markdown 正文，补入共用资产、入口、前后约束和声音。缺依赖明确返回对象及原位置，不把全量共享库直接当一次请求。
- 平台只取允许复制的提示词块。P10 的内部对象 ID、具体图片目标、稳定图N、P12 的 @图片N 和平台回执槽位分别核查。未挂载不能声称已核实实图。P11 人工预演格不替代生产素材。
- 查阅页从同版记录与正文生成。建议全剧检索、分集过滤、前后镜对照、从接线跳原卡、从接缝跳两端、只复制正文，并显示来源版本与失效状态。旧版只读保留。HTML 不作为额外编辑源；无浏览器也应能从 Markdown 导航恢复。

## 6. 三张表与一个变更例

**全剧资产索引**回答“是什么、从哪里复用”。建议由 inventory、目标记录、依赖和真实消费反查生成。角色按身份再看造型，场景及道具直接按目标检索，站位和生产板按集归集。先保留现有每类正文，从唯一目标导出只读卡。若选择迁移为一目标一正本，应另核读写路径、图号历史、旧引用与迁移，不能双写两套正文。

**分集素材接线单**回答“本集哪一处为什么需要它”。P10先给可用目标和来源，P11补实际场镜与指定入口，P12以正式 wiring 确定执行段、用途、控制与排除、所需媒体、实际状态。分别标明候选、间接依赖、镜头指定、执行选用、已挂载。图41是书房几何底图，图65、66、67依次对应进见、抢步、留袖。图68是随从服制，无须把服制母版当实际视频参考。

**接缝素材单**回答“上一个出口如何交给下一个入口”。参考库现有明确分集接线单、切点字段和跨段方法，所核现行入口未要求同名独立《接缝素材单》。本项目需要的是能查询的两端关系。建议从导演邻缝、P12 实际映射与媒体来源、P13 声桥、P14 相邻核验生成一份双端可查的视图。不要再造一个独立 BRG 图片库。

|边界|保留的判断|避免的错误|
|---|---|---|
|第一集 SC001004-SH0005 → SH0006|黑风遮幅后重建草地，锁图52与包袱承托|将山道树干或上一帧位置硬套在草地|
|第一集末 → 第二集首|同一坠落换到听者视角，闷响和脚步核事件顺序|用闭眼尾帧起下一集，或误写第二次坠落|
|第二集 SC002004-SH0003 → SH0004|后房留灯与书房案灯分开，图60恢复张鸾单人|继承后房榻或把媚儿带入书房|
|第二集末 → 第三集首|夜转晨，纸在袖内，包在女怀，图32仍在后房|视觉跳时自动等同于声桥或删除跨集道具|
|第三集 SC003004-SH0010 → SH0011|抽袖结束后再换厅堂，厅茶用图36|提前切走、延用园中凉茶或凭空移动人物|

三集分别 12、10、11 个导演段。仅按批准前的稿件顺序可列 11+9+10=30 条集内与2条跨集候选。每集段号从 SEG000001 重起，至少使用工作线、集号、父段及版本定位。33段和32条候选都不是正式执行结果。实际执行以确认的父段及允许区间为界；若一段被合法细分，新增执行边并核保护窗，若上游重新规划，旧边按来源作废。严禁绕过冻结父段自行跨段合并。

每条边建议可追溯双端版本、末镜与首镜及相位、时间、持物、人物与光向、接续策略和理由、实际媒体时点与可用性、声桥或无桥依据、核验状态。真实尾帧要有前段媒体；换视点要独立写起势；跳时或换地说明省略。两集四执行段应核三个相邻对，跨集边只计一次。

**变更演练（推演，未改稿）**：若图67所示抓袖手改变，先区分白模绘制错误与获准调度变化。前者回图源，后者回源镜。随后核 SH0008 起手、SH0009 受力、SH0010 抽离及 SH0011 厅堂入口，检查板格、T05摘要、T06版本、实际引用、布响与剪辑边。已存在的 affected、handoff、resume 和图号历史优先复用。用实际影响范围验证，不用整个文件换版推断所有集都必须重制，也不能忽略同文件修订导致的旧引用失效。

## 7. 优先级及后续验收建议

以下按依赖排序，均未实施。**先确保真实工程能够无损重放，再决定目录和可视化的调整规模。** F1、F2 是运行时问题，F3—F5 包含作品实例和读写契约的分界，需要先区分数据修订与代码修改；不能用统一重编掩盖原因。

|顺序|建议研究转设计时的最小范围|机械验证|专业判断与保留决定|
|---|---|---|---|
|A|发布路径与授权范围分别定位，复用配置和单元投影|干净检出只需一份输入，原状态干跑零变更；改错摘要仍拒绝。第4集不阻断前三集独立复核，全剧仍缺204场|核清跨集依赖。改变交付范围、允许分批签收须用户决定|
|B|按现有正式读取恢复同版导演证据|登记后读回，T05源摘要和T06段版本稳定。改变实质引用或正文须失效，单独追加允许的段附录不污染源稿复核|审读默片因果与带声节奏，复核实际专业任务，未经授权不补签|
|C|先查资产实际使用与入口事件，再处理分集视图|图1—68不变；图32跨集可查；复核25处目标尤其9处独立入口；错空间、重复人物、持物冲突均定位原镜|核前后受力、遮挡和主客轴，分清图源错与表演事实变化|
|D|单源派生索引、独立卡、分集入口、HTML和模型输入|从同一目标正反查版本；过期页可识别；复制内容与授权块一致；纯文本仍可恢复|是否引入人读五类编码、是否迁移一目标一正本，由用户确定。当前优先保留原路径|
|E|接缝视图与已有执行、声桥、终审关联|按实际双端去重；硬切不要求假尾帧；前段媒体失效能追到后段；跨集漏边、非法声桥、旧版挂载能定位|剪辑动机、可读性与声音节奏交专业判断。无真实媒体不签成片，P12 制作另待授权|

建议复用现有 [多集布局用例](../../tests/test_multi_episode_layout_717.py)、[白模](../../tests/test_p10_white_layout.py)、[入口恢复](../../tests/test_entry_recovery.py)、[面板交付](../../tests/test_p11_panel_delivery_files.py) 和 [交付契约](../../tests/test_i03_delivery_contract.py) 的责任边界。上述为未来判据，不是本次已运行的代码测试。发现问题按当前任务自修、上游补证、用户保留或明确阻塞分流，修后回到相同输入和原检查点。无需重复开展摄影、表演、动作等专业包的全面重写。

## 8. 复查路径和证据索引

### 原样复查

在主线本次提交的独立检出目录从根运行。前两条读状态和上下文，后两条重放已知全剧检查。命令返回非零时应阅读 JSON 的具体诊断，不用退出码代替结论。

```bash
export N2D_REPOSITORY_ROOT="$PWD"
tool=.agents/skills/storyboard-director/scripts/production.py
config=制作/狐女永儿/production-project.json
python "$tool" recover --config "$config" --workline main
python "$tool" project context --config "$config" --workline main
python "$tool" check --config "$config" --workline main --phase P10
python "$tool" check --config "$config" --workline main --phase P11
```

- F1 在隔离副本使用项目外空目录，以原 production-state.json 作 --input 调用 update-state --staging-dir，仅做干跑。检查原路径与错误路径相差的目录层数。不要在正式项目放临时副本。
- F2、F3 对 context.result.records 依次调用 select(rows, uid, "main", False)，uid 为 EP0001 至 EP0004。分别计 image_target、payload.usage_units 包含当集的目标、所属 storyboard 顶层 uses 中去重的 IMG 引用。为避免概念混淆，不将 source_refs 递归计入直接引用。
- F4 以每集四场顺序调用 director_sources，再将输出和整套记录交 match_entries。比较单镜表、机器投影、真实调度栏。对照白模时取镜内零毫秒及本镜各 phase_refs。原有独立表只提供目标，不证明消费路径已选择它。
- F5 从 production_project.records 读取配置而非由制作时内存拼装，plan_boards 取每集正式场序。逐集核 registered_director_plan 的 verify 分支和对应集档的 has_director_review。诊断对照只作用于内存深拷贝，不得用作签收或更改有效版本。

### 本库运行路径

以下均对应本报告基线。入口先读 [制作总控](../../.agents/skills/storyboard-director/SKILL.md)、[视觉资产](../../.agents/skills/visual-asset-prompt-design/SKILL.md)、[导演分镜](../../.agents/skills/storyboard-development/SKILL.md)、[投喂编译](../../.agents/skills/shot-prompt-design/SKILL.md)、[声音](../../.agents/skills/audio-editing-design/SKILL.md) 与 [终审](../../.agents/skills/ai-production-prompt-development/SKILL.md)。

|位置|证据|
|---|---|
|S1|[立项与分集契约](../../.agents/skills/storyboard-director/references/p0-production-contract.md#L90)、[catalog](../../.agents/skills/storyboard-director/scripts/audit_contract.py#L39)、[belongs / select](../../.agents/skills/storyboard-director/scripts/production_contract.py#L155)、[源镜复核摘要](../../.agents/skills/storyboard-director/scripts/production_contract.py#L424)|
|S2|[配对类型](../../.agents/skills/storyboard-director/scripts/production_records.py#L29)、[入口匹配及状态](../../.agents/skills/storyboard-director/scripts/production_records.py#L1231)、[图号与发布](../../.agents/skills/storyboard-director/scripts/production_records.py#L1645)、[提示词登记](../../.agents/skills/visual-asset-prompt-design/references/image-prompt-delivery.md#L159)|
|S3|[导演段方法](../../.agents/skills/storyboard-development/references/director-segment-planning.md)、[导演源摘要](../../.agents/skills/storyboard-development/scripts/production_storyboard.py#L644)、[正式版本复核](../../.agents/skills/storyboard-development/scripts/production_storyboard.py#L843)、[入口](../../.agents/skills/storyboard-development/scripts/production_storyboard.py#L1114)、[特效](../../.agents/skills/visual-effects-design/SKILL.md)|
|S4|[素材接线](../../.agents/skills/shot-prompt-design/references/reference-asset-mapping.md)、[连续性](../../.agents/skills/shot-prompt-design/references/segment-continuity-and-editing.md)、[生产板](../../.agents/skills/shot-prompt-design/scripts/production_video.py#L2356)、[执行区间](../../.agents/skills/shot-prompt-design/scripts/production_video.py#L3442)|
|S5|[声桥](../../.agents/skills/audio-editing-design/scripts/production_audio.py#L321)、[来源](../../.agents/skills/audio-editing-design/scripts/production_audio.py#L460)|
|S6|[成对边界](../../.agents/skills/ai-production-prompt-development/references/prompt-assembly-and-review.md#L26)、[终审和导航](../../.agents/skills/ai-production-prompt-development/scripts/production_package.py#L687)|
|S7|[实际装载](../../.agents/skills/storyboard-director/scripts/production_project.py#L88)、[影响分析](../../.agents/skills/storyboard-director/scripts/production_project.py#L631)、[上游回补](../../.agents/skills/storyboard-director/scripts/production_recovery.py#L353)|
|S8|[正文与版本检查](../../.agents/skills/storyboard-director/scripts/production_validation.py#L433)、[专项决定检查](../../.agents/skills/storyboard-director/scripts/production_validation.py#L492)、[源附件逐格核对](../../.agents/skills/storyboard-development/scripts/production_preview.py#L390)|

### 参考库运行路径

|位置|方法与实际消费|
|---|---|
|R1|[资产与接线](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/short-drama-director/references/asset-delivery-modes.md#L97) → [episode_assets.py](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/short-drama-director/scripts/episode_assets.py#L15) 核索引六列、链接、五类编号、首用图号、复用及变体|
|R2|[分场导演](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/sd-storyboard-engine/references/scene-direction.md) → [read_scenes](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/short-drama-director/scripts/compile_feed.py#L452)、[回签与摘要](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/short-drama-director/scripts/compile_feed.py#L585)、[分场核销](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/short-drama-director/scripts/audit_contract.py#L838)|
|R3|[机位档案](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/short-drama-director/references/camera-projection.md) → [投影、机位与空间](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/short-drama-director/scripts/audit_contract.py#L380)|
|R4|[整镜编排](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/short-drama-director/scripts/compile_feed.py#L528)、[切法与镜行绑定](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/short-drama-director/scripts/compile_feed.py#L606)、[故事板检查](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/sd-feed-engine/scripts/gate_check.py#L683)|
|R5|[非战斗异象](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/sd-xuanhuan-engine/references/noncombat-vfx.md) → [事件和镜号核对](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/short-drama-director/scripts/audit_contract.py#L639)|
|R6|[离线看板](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/short-drama-director/scripts/build_board_lite.py#L655)、[时间线导出](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/short-drama-director/scripts/export_timeline.py#L623)、[分集简报](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/short-drama-director/scripts/compile_episode_brief.py#L179)|
|R7|[项目契约](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/short-drama-director/references/project-bundle-contract.md)、[分集阶段入口](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/short-drama-director/scripts/run_stage.py#L55)、[验证器样例](https://github.com/dehuadong/manju-laoli-skill/blob/9dcdc52816e68e28134e738a6d3b4ea5d801e731/short-drama-director/scripts/test_validator_stability.py#L244)|
