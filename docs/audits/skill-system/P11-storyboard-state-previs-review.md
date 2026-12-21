# P11 分镜状态与预演模板专项审查

[工单 #818](https://github.com/dehuadong/novel-to-drama/issues/818) · [治理 #742](https://github.com/dehuadong/novel-to-drama/issues/742) · [总体设计](../../implementation/skill-trim-742.md) · [协作规则](../../../AGENTS.md) · [四层规范](../../standards/skill-gate-method-collaboration.md) · [七维框架](../../standards/skill-system-comprehensive-audit-framework.md)

基线 `7d57ef47f3caa1b43ac8fdb59de475cbe06a1b0d`。#817 已合并，#816 已关闭，沿用其四文件验收结论。只审查分镜包的状态、面板、预演和直接接缝。未重做共享动作、三个动作包或其他阶段治理。用户已撤销治理设计中保留署名的旧要求。运行时不得出现第三方来源信息，作品所需的剧本版本、资产身份和专业依据仍须保留。

**结论。** 开发说明确实进入任务及独立模板。正常登记的干净文字没有自动带入这些说明。更重要的是，正式项目直接取已登记文字，未执行纯数据预演的全部校验。合成项目中，禁止的切镜、失效投影、错误镜相位组合、无效状态事件和缺失源稿依赖均可写成 accepted。建议先纠正文档对两条路径的描述，单独审议正式验收缺口。仅删夹具说明无法解决后者。

## 1. 入口、权限和事实源（D1–D3）

下文入口为 storyboard-development/SKILL.md，S、P、W、R 分别指其 references 下的 storyboard-and-state-templates.md、storyboard-and-previs.md、world-state-contract.md、professional-review-contract.md。脚本默认位于 storyboard-director/scripts，production_preview.py 和 production_storyboard.py 位于 storyboard-development/scripts。行号固定在基线。

|自然语言请求|首查入口和事实依据|决定、交付及停止边界|
|---|---|---|
|“只给文字分镜，门口两人交错后杯子在谁手里？”|入口 16–18、23–34、125–128。先核是查询、诊断还是新建。整场核声线和场节拍，路径交 BLOCK，摄影投影交 CAM，持物由 N2D-P11-M07 认定|已有有效仅文字决定直接复用。复杂走位仍复查白模。画外不等于离场，未接稳不推定转手，纯诊断不写回|
|“看一下这个长镜的三个关键时刻”|入口 35–52，P:27–50、65–73。先查已有类型、用途和确切目标，区分生产故事板与动作专项预演|同一镜可映射多格。若选择未定，只停依赖选择的制作，沿用 open_questions，不以风险、默认值、‘继续’或启动命令代选|
|“只改第二格，人还在门内”|入口 59–75，P:140–155，W:92–117，R:113–155。核同版逐镜、门洞、机位、事件与格位|文字写反且已授权则局部修。源站位、资产或投影错误回相应责任方。禁止用改面板掩盖源稿错误|
|“检查交付是否覆盖我选的镜头”|入口 53–57，S:205–259。N2D-P11-M09 组织九域、核专业证据和版本，按实际对象补读方法|只审核当前决定与实际文件，旧结论不能批准新版本。跨专业复核走 R，不自动修订|
|“仅文字之后为什么仍需视频段预演？”|入口 50–52、128 以及 P:105–119。分镜交主体、景别、机位、空间、相位、光影和声音|可选人工附件由用户选择。下游默认人工预演依赖已批准逐镜事实，不反向强制生成 P11 附件|

读方法、执行、验收分别判定。入口第 9 行要求直接消费剧本时取得实际 revision 和 SHA-256，间接消费沿依赖追踪。按入口 61–65 和制作总控 references/p0-production-contract.md:41–67，逐场主稿与五类附件按工作线登记独立 MD/JSON 对。多集按 scene_unit_map 加 UNIT。人读正文、机器记录、可复制文字块分开，禁止扫描目录猜版本或恢复旧单文件路径。

## 2. 实际资源正文（D4）

Python 3.12，UTF-8 统一 LF，逐项累加 resources[].content 的 Unicode 长度，包含尾换行，不计封装、警告或额外直接阅读。包 7 份 Markdown 共 87419。入口 16754，S 23295，P 15552，W 7018，R 13078。另有导演接口 7430、已收口动作 4292。以下短名仅表示资源 ID 的公共前缀 n2d-p11- 已省略，D 为 production-delivery-contract，V 为 style-translation，白检为 n2d-p10-white-check。

|完整任务|按返回顺序及条件增量|字符数|
|---|---|---:|
|N2D-P11-T01|白检、D、t01、m01、n2d-p10-m01、n2d-p10-m09、dir-t01|21627|
|N2D-P11-T02|白检、D、t02、block-t01、act-t01、n2d-p10-m04、n2d-p10-m06、m07。complex_space 真再加 n2d-p10-m08、n2d-p10-white-fixed、n2d-p10-tpl-white-block|22384 / 26500|
|N2D-P11-T03|D、t03、cam-t01、V。四键顺序 real_action、martial_action、fantasy_action、style_fit。前三键分别增任务片段 82、93、87，末键增 n2d-p10-m09 与 style-fit 共 8263|16 组，12830–21355|
|N2D-P11-T04|D、t04、m07、V。storyboard_artifact 真时追加 m08。未另加面板模板|25871 / 41406|
|N2D-P11-T05|D、t05、m09、V。director_narrative_review 缺省有未知警告，假不加载，真追加 dir-t03|26002 / 26002 / 26180|

共 24 组函数级装配。任务片段依次为 741、1041、931、3371、1625。入口 102–133 的人读格式、声线和白模接口标题均未随五个片段整体返回。S:134–135 补充固定逐镜格式，不能据此删除入口前置声线要求。入口和横向契约仍须独立读。任务定义见制作总控 references/task-definitions.json:923、1034–1064，提取与依赖顺序见 production_resources.py:51–169、537 起。

|独立资源|正文及反向核对|判断|
|---|---|---|
|N2D-P11-M07|10700，S:4–204。逐镜、状态、空间模板分别 2194、763、599，逐字各嵌入一次|三个独立模板都未包含 S:124。不能按整篇字数计算模板收益|
|N2D-P11-M08|15535，P:4–265。N2D-P11-TPL-PANEL 取 P:157–180 共 1733，含模板 531 和 10.1 节 1202|夹具说明直接进入独立模板。P:87 和案例 F 仅在完整方法内|
|N2D-P11-M09|12577，S:205 至末。S:211–215 要求完整读 R，按对象读 W、状态或预演|三个整场审查分支均未自动带 R。正文给出补读路径，直接 resource 可取，不能声称已读或必然漏审|
|N2D-P11-WORLD-STATE-CONTRACT、N2D-P11-PROFESSIONAL-REVIEW-CONTRACT|7018、13078。后者完整含独立证据段 710 一次|分别承担写回权限和复验职责。不能用片段摘要替代全文，也不强制给所有任务附加两份资源|

**横向消费对照。** 仅切换 storyboard_previsualization，分别取三个专业入口的设计、诊改、审查。下表每格为假 → 真及真时 m08 / tpl-panel 序号。共 18 组。未改变任何包。

|消费者|设计|诊改|审查|
|---|---|---|---|
|CAM|21808 → 39076（7/8）|22628 → 39896（8/9）|22562 → 39830（8/9）|
|BLOCK|67747 → 85015（16/17）|75492 → 92760（17/18）|81019 → 98287（18/19）|
|EDIT|53155 → 70423（12/13）|66450 → 83718（14/15）|66441 → 83709（14/15）|

每组真值增加 17268，其中 1733 已经嵌在完整方法中。资源 ID 去重不消除正文重合。BLOCK 设计还同时取得 m07 和三模板，EDIT 设计同时取得 m07、逐镜和状态模板。独立调用有价值，不能直接删锚点或依赖。预演开关只表明专业阅读需求，不授权制作附件。

## 3. 两种编译路径的真实边界（D4–D6）

|检查点|正式项目|无配置纯数据对照|
|---|---|---|
|入口|production.py:190–218，compile preview 加 --config、--workline、--artifact、--record。缺组合或再带 --input 拒绝 INVALID_PROJECT_COMPILE|production.py:219 起用 --input，production_compile.py:139–142 转 production_preview.compile_preview|
|事实和版本|production_compile.py:342–405 查唯一记录、类型、依赖闭包、源版本及 locator，返回登记 MD 的对应文字。P11 选择 panel，预演编译入口也识别另一阶段的 previs_prompt，不能混用|schema_version=1，显式 storyboard 和非空 source_versions.storyboard。非空不证明项目版本有效|
|布局和映射|类型文件和覆盖声明由 production_records.py:200–246、532–603 核查。没有从提示词重建格位，未执行独立预演组装器|正整数行列、画幅、阅读顺序、容量、cell_order、唯一面板与有效格位、已知来源和投影。组装逐格文字并查引用|
|实际输出|无可选风格的五个正常样本 result 均只有 prompt、scope、sources、record_id、kind。input_versions.resolved 含已解析来源。--output 覆盖登记 MD 或 JSON 均报 OUTPUT_OVERWRITES_PROJECT_SOURCE|返回 prompt、panel_mapping、reference_checks、coverage 和 NEEDS_REVIEW、NOT_APPLICABLE、NOT_ACCEPTED 三项状态|
|边界|登记文字干净时无开发说明注入。主动在登记块放管理头、内部编号、未解析标记和开发字样后，原样返回。不能把编译结果当文字清洗或用户确认|夹具正常样本含 [REF:room]，该结果不定义正式用户投喂格式。逆序有对应格序可通过，不自动批准新切点|

P:87 的登记命令可用，但混列两种返回语义。P:177 将 scope 和 storyboard_ref 写成项目模式额外输入。production.py:301–328 存在相似旧分支，但有项目参数时更早的分支已返回或拒绝，不可据后段源码要求调用者再造输入。总控 references/production-cli.md:160 的登记入口与实测一致。P:241–246 案例 F 又按夹具字段讲解。**夹具字段应退出专业模板，正式项目仍须核对真实工作线、源稿绑定、版式、覆盖和素材，不得删掉这些职责。**

无配置实测使用 tests/test_n2d_preview.py 的 payload()。原三格同镜、逆序并显式给 [3,2,1]、恢复原序均通过。列数改 2 报 PAGE_CAPACITY，单独逆序报 PANEL_ORDER_MISMATCH，重复面板 ID 报 INVALID_PANEL_ID，末格与顺序同改 4 报 INVALID_PANEL_CELL。未知源、creates_cut=true、投影引用 DEAD 均报 INVALID_STORYBOARD，后两者内层分别为 PANEL_IMPLICIT_CUT 和 UNRESOLVED_PROJECTION_REF。移除素材、清空版本分别报 PREVIEW_REFERENCE_INVALID、MISSING_SOURCE_VERSION。

## 4. 正式验收与反例（D2、D5–D7）

### 4.1 可复现基准

所有写入均在临时合成项目，未碰作品。以下步骤使用仓库已有测试构造器，便于分别复测函数、CLI 与写入后的状态。

1. 按 tests/test_production_acceptance_gates_728.py:124–146 初始化 test_n2d_p12_integration.P10P11P12IntegrationTests，取 demo / line-a，配置 authorization_note、format=short 和范围、需求、授权三项 user_decision。上游候选 lifecycle 与 review_status 同为 accepted，先验证 phase_acceptance_failures 返回空。P11 初始 pending，revision=r2。
2. 用 test_p11_panel_delivery_files.board_record() 替换同场分镜，记录 id 改 BOARD-001。用 test_production_layout_v2.pair 写 p11-storyboard、SC000001.md、story-r2。镜 1、2 为 SC000001-SH0001、SC000001-SH0002。镜 1 仅含 PHASE-1，镜 2 含 PHASE-2、PHASE-3。保留固定入口、出口和白模结构。其余已登记合成输入沿用，测试不证明专业正文已合格。
3. 决定 D 的 key 为 storyboard_artifact，scope 为项目、工作线、P11、revision=r2，source=user，保留 evidence、带时区 decided_at 和记录 revision。值为含 storyboard_artifact=true、basis=user_confirmed、selections 的对象。每项给 selection_kind 与精确 scope_refs。用上述测试的 panel 和 coverage 生成同类型记录，basis 与 decision_ref 匹配，panel 的 uses 指向 BOARD-001 与 asset-r1 的 CHAR-001。按类型写 panels/SC000001/类型名.md，登记 panels / PANEL-1，定位文字“甲持杯，木桌在左。”。每个反例从该基准单独构造，写入临时项目后重新计算登记摘要。
4. 先跑 validate_state_pairs、validate_configured、phase_acceptance_failures，再以相同工作线和登记 ID 执行 compile preview。验证落盘时只把候选 P11 的 lifecycle 和 review_status 设为 accepted，用 update-state --config FILE --input CANDIDATE --apply，回读 production-state.json。禁止在作品上复制此故障注入步骤。八项基准为 STATE_SCOPE、SCRIPT_INPUT、SCOPE、PRODUCTION_REQUIREMENTS、AUTHORIZATION、INPUT_P10、STORYBOARD_DELIVERY_DECISION、ARTIFACT_PROVENANCE_HEADER。未启用真实媒体，未跑实际作品发布。

### 4.2 用户决定和范围

- 项目 CLI 的 N2D-P11-T04 共 13 组。缺键、无决定、撤回、其他工作线、与决定相反均退出 2 NEEDS_DECISION。null、字符串 true 退出 1 INVALID_CONTEXT，冒用 agent 来源退出 1 DECISION_SOURCE_NOT_USER。有效仅文字退出 0 且无 m08，有效选择、明确授权代选、恢复有效决定均返回 m08。另两组仅有历史布尔 true 或决定 scope.revision=r1 也能读到 m08。production_resources.py 的 task 此处只匹配选择。交付端 production_validation.py:193–294 分别要求结构化范围及当前版本，不可拿装配成功替代用户凭证。
- N2D-P11-T02 的 complex_space 缺失与数字 1 分别报 CONTEXT_REQUIRED、INVALID_CONTEXT，真假均成功。这是据实判定的专业条件，不能代替附件决定。
- 五种单文件均实测编译与 accepted 写入成功。production、line_art、manual_previs 选镜 1，story_deduction 选 BEAT-1，action_previs 选 PHASE-1。组合试验把五种目标写在同一 user_delegated 决定下，逐文件区分 artifact、记录及面板 ID。缺最后一个附件报 PANEL_COVERAGE_FILE_MISSING，退出 1 保持 pending。补回后退出 0 并写入 accepted。仅文字且无面板也通过。未发现这六种合法附件选择被错误阻断。
- 附件仍在而改仅文字，报 STORYBOARD_ARTIFACT_UNCONFIRMED。无决定或较晚记录撤回报 STORYBOARD_DECISION_REQUIRED，过期报 STORYBOARD_DECISION_REVISION_STALE。无决定和过期均实测写入退出 1，保持 pending。确认镜 1 却把声明和面板一起改成镜 2，报 PANEL_COVERAGE_SCOPE_MISMATCH 与 PANEL_COVERAGE_FILE_MISSING。只改面板不改声明报 PANEL_COVERAGE_UNMET。上述前几类即便仍可取登记文字，也不得交付。

### 4.3 已复现的错误放行与证明边界

以下“写入”均为实际临时项目 update-state 退出 0 且回读 accepted。独立结构校验、项目验收、人工专业复核分开列证。不能从一次结构通过推导已获用户授权。

|变更输入|实测结果|应有判定及责任|
|---|---|---|
|在 production 面板增加 creates_cut=true，另一例增加 projection_ref 指向不存在的镜 DEAD|两例各自八项通过并写入。独立预演均拒绝|P:72、187、190。不得由面板批准切镜。显式投影目标须存在。项目结构检查应直接拒绝，两者不需用户判断|
|action_previs 选 PHASE-2，source_refs、phase_refs 都指向 PHASE-2，但 shot_ref 固定镜 1|八项通过并写入。改回 PHASE-1 后同样通过|P:68、136。镜与相位分别存在仍可能不相属。单镜单相位须验证实际归属，多镜相位与多源概括须保留合法映射|
|仅文字分镜中 state_events 添加 EV1，实例 X、持有 A 到 B、story_order=0、定位 BOARD-001、归属不存在的镜 DEAD。另一例镜 1 的 state_event_refs 仅含不存在的 DEAD|两例均写入。负数与零 duration_budget_ms 对照均报 INVALID_SHOT 并保留 pending|S:54–77、155–170。无效事件归属不能形成出口。后例还暴露两种结构的字段支持边界，不能凭镜上额外字段推定已校验反向引用|
|删除 PANEL-1 的 uses，保留本地 source_refs 与覆盖|仍写入。project affected 漏掉 PANEL-1，恢复 uses 后重现该记录，详见第 5 节|P:38–50、140–155。局部镜号不能替代源稿版本依赖。必须查得到受用分镜，有合法间接依赖时按真实闭包核对|
|仅确认镜 1，另加独立 PANEL-2 只指向镜 2|声明与决定仍相同，写入成功|只核对覆盖下限。P:29、35、69、184 要求核实是否擅增范围。独立越界格与合法多源解释必须分辨，不能简单要求所有 source_refs 等于 scope_refs|
|用一个记录装入三格提示词，另例在文字块放管理头、PANEL-1、[REF:missing] 和夹具字样|均写入，预演编译原样返回|P:35、160–163、185。前者违反逐格登记，后者不宜直接投喂。没有结构化格数时由 Agent 对照登记和正文判断，禁止以关键词或格数猜测替代专业验收|

**原因。** production_records.py:217–245 核对单文件类型、唯一面板与声明覆盖下限，562–603 分别查询本场已知镜、节拍和相位集合。production_validation.py:193–294 比较决定与覆盖记录，336–391 重算上游和已登记引用。它们未把上述全部关系纳入同一道项目验收。production_storyboard.py:95–203 针对独立 scenes / shots / phases / panels 结构；项目逐镜记录实际由 production_records.py:383–393 读取 ordered_shots。前者 planned_duration 非负，后者 duration_budget_ms 是正整数，字段和单位不得混写。后续白模消费可能在 production_records.py:703–715 拒绝无主事件，不能视作 P11 已经查过。

## 5. 四层返修与恢复证据

**方法与检查。** 核对源稿身份、版本、实际决定、事件和格位，再看机械事实。错误按对象定位，不能仅按错误前缀分派。以下演练分别运行，未把它们拼作一次自主执行。

|场景|证据、修复与复验|
|---|---|
|本任务可修|三格顺序颠倒但未改阅读顺序时报 PANEL_ORDER_MISMATCH。已有从右向左依据时同时明确 cell_order=[3,2,1] 和阅读方向，同一输入目标重编通过。没有改序依据则恢复原序。缺素材证据不能删除引用求通过。|
|状态回源|tests/test_n2d_storyboard.StoryboardStructureTests.build_payload 清空首镜 state_event_refs，独立 validate 报 EVENT_VIEW_BACKREF_MISSING。恢复原事件引用后无诊断。test_atomic_state_event_preconditions 验证已交 B 后仍从 A 转出，冲突事件整条不生效。状态由分镜责任方核实，邻镜复核持有、承托、落点、遮挡与下一入口。|
|版本与依赖|引用 old 版分镜时报 STALE_REFERENCE，正式编译报 UNVERIFIED_PROJECT_REFERENCES。先查已登记版本与真实差异，再恢复 story-r2 引用，原面板可重编。以当前分镜摘要和旧 revision=story-r1 对 p11-storyboard 调 project affected，显式依赖时返回 BOARD-001、SEG000001、PREVIS-SEG000001、PANEL-1。清空面板 uses 少最后一项，恢复后重新命中。三次均退出 2 并报 DEPENDENCY_COVERAGE_UNVERIFIED，须人工核实际消费关系，不能据此直接宣称无遗漏。|
|用户决定|第 4 节五类组合缺件，先查有效决定，确认已有授权才补登记。范围变化或撤回只暂停依赖部分，复用原问题，取得新用户记录后重算。缺件不等于用户取消，未答不能改成仅文字。|
|确认阻塞|原稿和机器记录分别作为 --output 均报 OUTPUT_OVERWRITES_PROJECT_SOURCE。保护有效时更换合法输出位置或读标准输出。若唯一源稿缺失且无可恢复版本，保留对象、已查版本、错误、未完成边界和解除条件，停该面板，不修改状态冒充通过。后者为人工推演。|

**回到原任务。** 依 W:92–117、R:113–155、P:155 保留原工作线、场、任务实例、源稿 revision、附件类型、面板 ID、locator、source_refs 与完成边界。已验收源只按授权重开。重跑原门、实际影响、相邻连续性及变更阶段全套检查，受影响下游按其接缝复验。回原面板重新读取和比对正文，再由 N2D-P11-T05 审查。test_production_runtime.py:537 的独立演练验证无授权、旧版本、缺影响确认及冒用证据均拒绝，补证后返回原任务。输入、版本、授权和判据未变不原样重试。阶段八项通过只覆盖已实现检查；第 4 节已知错误必须保留失败结论。

## 6. 问题登记与测试有效性（D7）

以下编号限 #818，均属 P11。confirmed 表示已核对差异，未表示已修复。高置信机械发现仅限所测路径。严重度按 [审查框架](../../standards/skill-system-comprehensive-audit-framework.md) 第 4 节。

|编号、维度、等级、判定|证据和影响|应修事实源及回归|
|---|---|---|
|818-A，D4/D6，S2，confirmed 高|S:109、124 将内部文件、函数、注册参数带入空间和逐镜任务。S:107–122 的独立结构表易被误作项目验收字段|S 的支持边界。保留可操作的结构与专业复核分工。用 test_p11_storyboard_delivery_decision.py 的实际提取验证|
|818-B，D1/D4/D5，S1，confirmed 高|P:87、166–179、241–246 混用两个入口。按旧说法附加输入会报错，登记结果也没有夹具承诺的三种状态|P 的编译指导及案例 F。test_n2d_preview.py:69 已有登记正例，但预先用夹具生成文字，不能证明登记路径自行校验版式或生成状态|
|818-C，D2/D5/D7，S1，confirmed 高|第 4 节非法切镜、投影失效、镜相位不属同镜可获 accepted。独立校验的拒绝未保护登记文件|production_records.py 面板关系校验，test_p11_panel_delivery_files.py 和 test_production_acceptance_gates_728.py 加分层与真实状态拒绝/恢复|
|818-D，D2/D5/D7，S1，confirmed 高|仅文字也能写入不存在镜头的状态事件。独立结构和正式数据采用不同字段|production_records.py 分镜登记与状态归属，先核正式字段支持范围。test_n2d_storyboard.py 独立检查保留，另测项目对|
|818-E，D3/D6/D7，S1，confirmed 高|无源稿依赖仍可通过，真实影响查询漏掉附件。单验已有引用无法证明引用集合完整|正式记录依赖与 production_project.py 的显式引用闭包。复测直接、间接、缺失、过期、跨线与原位置恢复|
|818-F，D2/D5，S2，confirmed 高|额外单独面板、整页仅一条记录和夹杂管理文字未被机器拒绝。现有验收未证明逐格语义符合用户选择|P:35、184–193 与整场复核。区分可核关系和人工判断，不把所有解释性附加来源一律视为越界|
|818-G，D4/D6，S2，confirmed 高|三类消费者同时取得完整方法及内含模板。M09 要求的协作契约须另读|正文重合已验证。独立入口需要模板，未证实必须改路由。保留接口，按实际字符报告成本|

**排除误判。** 入口后置段落、M09 显式补读与任务装配并不等价。没有证据证明独立 Agent 必然漏读。裸布尔和过期决定可读资源，不构成正式交付授权。没有证据表明正式编译自动追加开发说明。M08 所说的其他人物反应属于剧情判断，不是外部来源署名。未在本批两份目标正本识别到第三方仓库署名。

现有 test_p11_storyboard_delivery_decision.py:50–108 保护选择权、模块边界、判例和默认人工预演；test_n2d_resources.py:1421 起保护专业开关与两个 ID；test_p11_panel_delivery_files.py 覆盖缺格、异类、旧路径与未知 ID。其动作相位用例验证声明覆盖，不能证明源镜归属。test_n2d_preview.py:69 用三格文字配单条记录、占位决定验证读取和防覆盖，禁止把这个夹具提升为正式交付正例。test_production_acceptance_gates_728.py:47–95 的直接函数用例只有覆盖行，不能替代登记对及状态写入复测。

## 7. 后续最小整改设计（待独立批准）

### 7.1 先改专业指导与对应断言

仅处理 S、P 及直接测试 test_p11_storyboard_delivery_decision.py、test_n2d_preview.py，后者只补真实登记输入输出对照。沿用入口、命令、路径、类型值、模板字段与机械行为。以下每项以触发和责任为单位核对，不能整章删除。

|位置、条件与动作|保留位置、输出、例外与责任|读量边界|
|---|---|---|
|S:107–125，空间或逐镜状态。删除第 124 行内部提取说明，改写 109 行，明确独立结构校验的适用对象|同节保留八类对象的字段与能力边界，列明登记分镜使用 ordered_shots、duration_budget_ms、phase_ids，状态前提与因果由分镜核。不能把两份数据拼成新格式|整节 1744，其中 124 行 422、109 行 114。替换内容扣回，独立三模板不变|
|P:87，已确认附件需读取登记文字|留正式四参数命令、登记版本、定位、保护源稿及能力边界。无用户决定时返回入口，不由模板选型|原行 371，仅影响完整方法|
|P:157–180，面板单读或整包读取|保留 157–165 的管理头与可复制结构。10.1 改为核选定范围、逐格来源、顺序与容量、真实引用、独立文字块、编译后人工复核。保留非规则版式人工处理、不得冒充已生成或已验收。不要求重填夹具|10.1 共 1202，其中 166–177 为 1031。替换量同时反映在完整方法与独立模板|
|P:241–246，案例 F 的夹具字段枚举|换成同一登记记录的取文成功与缺映射仍需退回对照。保留禁止自造字段及真实媒体验证边界。其余案例各有不同反例，不因总长删除|原段 506，仅影响完整方法|
|S:254、R:86、145、W:181 的 Issue、PR、CI 等开发措辞|S 的退出条件沿用既有任务、版本及审查证据。R、W 仅记录关联观察，不随本批改。禁止新增作品工单流程|不提前记收益|

**不可削弱的独立检查。** 入口 121–128 按说话者核固定声线及声景版本，缺失回声音责任源；逐句保留原文、对象、演法、发声窗与相位。S:126–154 的十栏固定顺序、空值表达、对白预算、光影和声音定位供单模板消费者使用，整段保留。普通主要中文对白 4.5 字/秒初估，仅普通短促无指定演法的次要对白可用 6，另算气口与停顿。入口和 S:134–135 分别承担白模筛查与交付复查。命中 WB01—WB07 时按实际入口核原图号及目标，缺目标回资产责任源，未上传时不声称已看图。S:155–204 的原子交接、画外、跨场继承和七态无配额保留。相关回归见 test_production_layout_v2.test_white_state_rejects_previous_holder、test_i03_delivery_contract 中的声线前置用例、test_p12_inline_dialogue 的分镜台词字段用例。

**分支验收。** 按新值减旧值计算有符号增量，分别记 M07、M08、面板模板和 M09 的变化为 s、p、t、r。空间两路及仅文字变化 s，含附件 s+p，审查 r。横向按实际资源列表逐项累加，预演开启的增量须额外包含 p+t；仅模板变化 t。不要再把 t 算进纵向附件一次。对照第 2 节 24+18 组并补独立锚点。总包净减、入口与每路不增、触发与顺序不变。所有表内字符均为基线，未宣称已节省。任何分支丢失依据、误触发、职责漂移或必须削弱断言才能达标，撤回对应删项。

### 7.2 机械缺口须另议，不并入文档精简

按 C、D、E 各自独立审议，不在 #742 的文档授权内修改运行时。优先阻断可以确定的错误。F 保留人工逐格复核，G 不动注册。每项先用第 4 节例子在原版复现，再按同一候选和工作线验收。

1. **面板关系。** 项目记录读取时复用已有禁止隐式切镜与投影存在性规则。按本场 ordered_shots 的 phase_ids 建归属关系。单源镜与其明确相位矛盾须拒绝。多源面板按显式来源集合核对，合法跨镜相位、一镜多格、按节拍推演、仅选部分镜必须通过。不得为消错删除真实相位或按标题猜镜。确认范围之外的新增目标需核用户决定，不能把辅助引用自动升级为新增交付。
2. **状态事件。** 在登记分镜校验已声明的 shot_or_phase_ref 是否有真实归属。独立结构继续核双向引用，正式记录只按其支持字段核对，不能强制补整份独立 storyboard。拒绝悬空归属、已知前态冲突及部分生效。合法无变化、未知、相位跨镜和已确认画外延续不得因省略无关字段误阻断。
3. **依赖证据。** 复用现有 uses、有效关系和版本查询。按同项目、工作线、场与登记记录检查能否追到对应源稿，不接受只同名或只含资产引用。验证已有合法间接链，不要求重复登记。错误修复后重算 affected 并实际复核引用，保留覆盖不足提示。

每条确定性错误沿用已有判据或在获准设计中唯一登记，注明 gate_id、field、actual、limit、requirement_source、evidence、status、reason、responsible_owner、required_method。区分来源不足与已证实冲突。按记录 ID 和字段定位，返回具体方法和同门复验位置。由项目写入入口重算，失败不写 accepted。不得用新增状态自述、关键词打分或删除证据放行。

## 8. 复查入口与限制

在仓库根使用 Python 3.12。复查装配时按第 2 节条件调用 production_resources.task，分别输出每个资源的 id 和 len(content)，并用完整正文对独立模板做逐字包含检查。正式 CLI 使用临时工程按第 4 节构造，不在真实作品运行负例。

```bash
PYTHONPATH=tests python -m unittest test_n2d_storyboard test_n2d_preview test_p11_panel_delivery_files test_p11_storyboard_delivery_decision test_production_acceptance_gates_728 test_production_runtime.ProductionRuntimeTests.test_horizontal_diagnosis_repair_and_review_readonly test_production_layout_v2
python scripts/validate_skill_references.py --repo .
python scripts/audit_parallel_orchestrators.py
python scripts/validate_skills.py --repo . --report-dir "$(mktemp -d)"
python -m unittest discover -s tests -v
```

现有专项 66 项、全量 886 项均通过。第 4 节反例是独立受控探针，未纳入仓库测试。未实测独立 Agent 自主选型与恢复、多集作品全量发布、生成媒体或视觉质量。本文是审查及待审批方案，不是运行时验收通过证明。
