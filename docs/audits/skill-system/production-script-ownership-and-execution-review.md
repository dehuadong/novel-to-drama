# 制作脚本归属与执行路径审查

[工单 #937](https://github.com/dehuadong/novel-to-drama/issues/937) · [后续设计](../../implementation/production-script-ownership-and-execution-design.md) · [前次依赖实证](P10-image-dependency-and-delivery-gates-review.md) · [阶段执行研究](../../research/manju-laoli-stage-execution-and-state-checks.md)

审查对象为 #936、#934 合并后的 main `481121ba49162b84969bb3213a0b56012d2da56d`。两次合并各增一文，未改变运行依赖。核对 Git 树与本地 562 份非作品文件，使用隔离样例，不读写真实作品。按 [AGENTS.md](../../../AGENTS.md)、[四层规范](../../standards/skill-gate-method-collaboration.md)、[双总控](../../implementation/parallel-orchestrators-and-skill-layout-design.md)、[门禁与决定权](../../implementation/production-gates-and-decision-rights-design.md) 及 [#888](https://github.com/dehuadong/novel-to-drama/issues/888) `3–8 审查。以下先报告现状。所有“移、拆、应”均为建议。

## 1　生产风险与优先级

1. **先保护已签收版本。** 正式发布能拒绝同版改稿，却能在不重开、不复验首次签收条件的情况下把坏稿换成 r2，继续显示三个 accepted。全同步手改也能让重查通过。两条路径须分别堵住。
2. **阶段可以接任务，生产操作共用总控脚本。** 五阶段都有专业库。技能入口不是操作系统执行钩子。直接从阶段对话开始，若实际没有调用项目检查或发布程序，文件系统不会因 SKILL.md 阻止写入。下次读取要有独立于现稿的证据。
3. **共享入口仍含专业规则，且加载相互牵连。** 移去音频库连生图方法也读不了。先分清调用所需依赖和正式放行所需依赖，保留同一授权、登记和恢复路径。
4. **三种证据不可替换。** 返回了方法、编译出文本、按同版项目通过签收各有分母。下游曾成功编译一段，不能据此推断上游签收仍有效。P13、P14 尚无本样例的正向正式签收。

## 2　入口到落盘（D1–D4）

源码定位见附表三，简称仅作文件索引。总控 SKILL.md 第30行指向 scripts/production.py、references/production-cli.md。配置和状态分别受 production-project.schema.json、production-state.schema.json 约束。p0-production-contract.md 管交付契约，production-workflow-anchors.md 和 production-phase-validation.md 定位阶段。任务条件取 task-definitions.json，资源位置、锚点取 resource-registry.json。所有这些共享文件均位于 storyboard-director/references。项目脚本只读输入按配置定位，不能据文件名扫描其他工作线或读剧本开发总控状态。

|入口与触发|实际调用、结果和限制|
|---|---|
|从总控选任务，或直接点名阶段|技能入口定位完整任务 ID → production.main 720 起读上下文、配置、决定 → resources.task 553 校验条件、判决定、依赖排序、提取正文。P11 附件选择和 P10 八格身份依赖有额外条件。没有证据证明每次对话都调用该命令。|
|进程内调用|测试先装载模块，再传 project_config、state、decisions、decision_scope 给同一 task。可省参数的库函数不能证明输入来自当前磁盘。resource 单取只取指定正文，不完成整项。|
|独立命令|production 9–11 在解析前按 runtime 12–30 的 15 项顺序装入 sys.modules，含七个阶段文件（风格库别名 n2d_style_library）。其余总控模块通过普通导入或局部导入。runtime 34–156 从自身文件和 Skill name 找同级包，resources 7–8 顶层即求仓库根和登记目录。|
|结构与预检|production 635 起 storyboard validate/apply-events 对输入求结果，template/style/prompt-check 提供局部结果。validation 608–636 认 [REF:…]、计划与绑定元数据及残槽，未解析生图自然语句中的两种图号。离线 --input 和配置下按 artifact/record 编译的证据不同。|
|登记编译|production 190 起 → compile_registered 371 → project.records、build_graph、工作线与记录类型、闭包中阻塞诊断、剧本版本 → 同版正文或领域编译 → 输出与源守卫。--output 可写导出文件，不能代替发布。project query/context/affected 定位当前记录及影响。|
|复核与首次签收|check → validation.validate_configured 450 → 配置、来源、就绪、配对、交付和领域检查。505 起对启用的前序要求双 accepted 和同线登记，递归重算。未签收返回 UPSTREAM_NOT_ACCEPTED，复算失败经 INPUT_Pxx 传播。phase_acceptance_failures 按线收集失败。|
|状态与发布|production 21–24 转给 state.main 746。update-state 普通路径 798 起拒绝直接换 artifacts，带 --staging-dir 转 records.publish_pairs 1125。两路均比对阶段并检查新进入 accepted 者。分支不覆盖所有已有签收内容变更，见第4节。|
|其他写口|state.initialize、complete_spec、horizontal_transition 及状态命令，migration.migrate_layout，recovery.handoff/resume 分别处理初始化、补规格、受管任务、布局和回源。recovery 39、198、283 附近核旧字节和状态后写回。专用恢复只证实 shot-prompt-design#N2D-P12-T03 → storyboard-development#N2D-P11-T03 及显式摄影协作再回原任务，不能推广为所有阶段。|

### 安装和故障注入

把整个技能集合复制到非 Git 临时目录，从另一目录起进程。未指定根时 resource 退出 1，REPOSITORY_ROOT_NOT_FOUND。设置 N2D_REPOSITORY_ROOT 指回有效仓库，仍用临时安装包，读取 n2d-p10-m01 退出 0。每次只移走一项再恢复，恢复后五次同命令均为 0。

|临时移走|实际结果|边界|
|---|---|---|
|audio-editing-design/scripts/production_audio.py 或总控 production_records.py|各 1，RUNTIME_MODULE_NOT_FOUND|无关阶段缺失与共享核心缺失均在解析前中断|
|总控 production_gate_contract.py|1，ModuleNotFoundError|未形成统一诊断|
|visual-asset-prompt-design/SKILL.md|1，SKILL_ID_MISMATCH|同名目录不证明技能身份|
|总控 resource-registry.json|1，结构化 EXECUTION_ERROR|已到资源读取|

逐文件运行 `python 文件 --help`。production.py、production_state.py、style_library.py 三个显示帮助。production_package、production_audio、production_video、production_preview、production_templates 五个找不到 production_state，production_compile 找不到 production_video。其余 11 个静默退出 0，含 production_storyboard。该实验只测进程入口。state 的独立参数入口和 style_library 的索引操作均不能据帮助认定项目签收成功。

- 漏参实测。task N2D-P10-T02 只传 --workline 退出 1 MISSING_FIELD，check 只传 --phase P10 退出 1 INVALID_ARGUMENTS，无决定调用 task N2D-P11-T04 退出 2 NEEDS_DECISION。删除临时状态后带配置与工作线的 P10 同任务仍为 0，check 为 1 INVALID_JSON，复原后 0。错误线 line-b 编译图像报 PROJECT_SCOPE_MISMATCH。
- 读取完整性。visual-asset-prompt-design 和 shot-prompt-design 的 SKILL.md 第93行均要求按资源读取。将单取成功响应重新序列化，截半后 JSON 解析失败，按原 ID 重取与原对象相等。没有发现消费端已读完的强制回执。完整 JSON 内人为缩短正文还需核对原资源，不能只试解析。test_p11_module_source_equality_rejects_truncation_and_boundary_leak 覆盖源正文边界，未证明人读或模型读完。
- 同项目对照。使用第4节样例，按 context_choices 取 false 或首项，叠加 test_n2d_resources.task_context，P11 附件为 false 并有同范围模拟决定。迁移安装后的 task CLI 与正常安装进程内调用逐项比较顺序和全文，再比单取。53/53 一致，触达 117 个不同资源。P0-B 5，纵向 5/5/5/4/5，横向 24。两条路径共用库，未模拟独立 Agent。
- 另在无项目库调用中逐一改变必选和可选枚举，八格配 planned，existing/planned 配 char-8。含默认组 1020/1020 返回且组内 ID 不重复，触达 202/213。其余 storyboard-director-entry、p0b-entry、p10-entry、p12-entry、p13-entry、p14-entry、production-workflow-anchors、workflow-anchors、production-phase-validation、phase-validation、p11-horizontal-routing 均已单取。全体单取 213/213。未穷举条件笛卡尔积、版本组合或实稿质量。

## 3　阶段职责与横向接缝（D2–D6）

每行按入场 → 候选 → 放行 → 恢复读。共同动作是核项目、授权、工作线和来源，按附表一装配，改前查影响，发布前核配对和历史，发布后重读并按阶段 check。当前这些动作分散在不同调用口，尤其发布后检查需要另行执行。阶段文件清单的实际依据是 records.require_phase_delivery 862–905。

|直接请求与唯一专业入口|机械证据与目前位置|Agent 判断、用户决定及失败回到哪里|
|---|---|---|
|做人物图，visual-asset-prompt-design#N2D-P10-T03|先读剧本、清单和风格。templates 校槽与派生，style_library 查卡。inventory、style、非零分类及触发的 white-blocks 经 validation 49、compile 91–251/340–369 和 records 核对。|核身份、光色、白模与实际用途。风格和冻结变更由用户决定。回原图号、目标和段，不把计划当实图。|
|拍这一场，storyboard-development#N2D-P11-T02|查 P10 身份与空间，storyboard.validate/apply_events 查事件，preview 编译选定画格。逐场分镜和选项由 records、validation 254 校证据。|导演整合空间和前后镜。附件取 storyboard-development#N2D-P11-T04 有效决定。缺交接回原事件，复看下一镜。|
|改这一段，shot-prompt-design#N2D-P12-T03|读签收分镜、清单和实际声音来源。video 的 SECTIONS、8/4 槽位、WIRING_HEADER、时码、锚点、对白与预演核同单元 video/wiring/previs。validation 111 复算。|判断节奏、表演与可执行性，冲突先回源，改变获准范围才请用户。复验同段和被影响的下一段。|
|补声音，audio-editing-design#N2D-P13-T01|人物声音可前置。voice-profiles 及逐单元 audio 在正式交付检查。audio._record_text、validate_audio_sources 和声桥检查读同版正文，validation 162 调用。|核音色、原话、生成或后期落位，改定案请用户。回原句、声桥两端及消费视频。前置音色可用不推出全阶段通过。|
|提交交付包，ai-production-prompt-development#N2D-P14-T05|查各启用阶段和范围。package 核清单、排除、边界和连续性，validation 198、377 查 delivery/review 及 delivery_acceptance。|判断可复制性和未核项，用户裁定交付。缺证据回责任阶段再回同一清单，禁止代签。|

横向入口以附表一每包三个完整任务 ID 为准。直接任务经 p11-horizontal-call-contract 及所选方法返回建议或审查证据。共享 state 469–741 管 start、checkpoint、pause、repair、resume、complete 和父任务定位，project.read_review_evidence 读证据，records.publish_pairs 保护既有 professional_review 文本与记录前缀。横向任务无独自改写签收分镜或批准项目的权力。下表的回传是核对接口，未逐包演练真实创作或签收。

|技能|输入焦点 → 回传给 storyboard-development|抽验边界|
|---|---|---|
|director-narrative-design|剧本与节拍 → 视点、信息揭示依据|不改正式剧本|
|acting-performance-design|人物目标、镜段 → 可见反应与动作证据|不代写镜表|
|cinematography-design|镜头、轴线 → 机位与衔接建议|缺源回原镜|
|scene-blocking-design|站位和物件 → 调度、持有变化|与事件复核分开|
|editing-and-transition-design|出入镜状态 → 切点、连续性依据|不越权改上游|
|realistic-combat-design|指定动作镜段 → 专项结果交回原任务|只测装配|
|martial-combat-design|指定动作镜段 → 专项结果交回原任务|只测装配|
|fantasy-combat-design|指定动作镜段 → 专项结果交回原任务|只测装配|

test_production_runtime 的 test_horizontal_registered_tasks_and_dry_run、test_p11_specialist_integration、test_skill_routing_consistency 分别补充受管任务、方法装配、入口唯一性证据。暂停恢复不得把方法调用记录当作分镜签收。

## 4　签收与升版复演（D7）

### 4.1 样例与复现办法

取 tests/test_p10_p12_artifact_routing_acceptance.py 的 figure_project()，i02-demo、line-a、script-r1、SC000001、SEG000001，十对 Markdown 与 JSON，四张计划图，无媒体。用 test_production_acceptance_gates_728.user_decision 构造模拟决定。配置 scope.authorization_note 为 fixture P10，production_spec.video_model 用 seedance25、default_execution_path、seedance25-v1、authorization_id A。项目级 A 授权值 fixture P10、S 范围 all，P11 同线 T 的 storyboard_artifact 为 false。保留原 production_requirements。没有真实用户签收。

每组从独立副本开始。顺序组每次只把前 1、2、3 段 phases 的 lifecycle 和 review_status 置 accepted，先 check 再应用。升版组一次应用前三段，固定阶段对象和决定。候选状态文件在项目外，暂存目录与目标分离。以下 B 为 `<SKILLS_DIR>/storyboard-director/scripts/production.py`，变量分别指配置、候选、暂存、阶段。

```sh
python "$B" update-state --config "$C" --input "$N" --apply
python "$B" update-state --config "$C" --input "$N" --staging-dir "$D" --apply
python "$B" compile image --config "$C" --workline line-a --artifact p10-protagonists --record CHAR-1-T
python "$B" compile video --config "$C" --workline line-a --artifact p12-video --record SEG000001
python "$B" check --config "$C" --workline line-a --phase "$P"
```

读取前后对项目相对路径和字节取快照。被拒的应用不得改文件，成功则重读状态逐对象等于候选。用样例 rewrite 重算配对和登记，修改人物正文时同步 inventory 的同产物图号引用。从 p10-protagonists 开始迭代加入含其或已加入项的带 scope、artifact_id 和 revision 引用的产物，直至稳定。按原登记顺序升版并同步引用版本和已有摘要。实得 p10-protagonists、p10-inventory、p12-previs、p12-video、p12-wiring、p13-voice。余四对未纳入递推。该集合是样例的引用闭包，不能替代全项目影响分析。

### 4.2 首签、升版和恢复

原样顺序组 12/12、9/9、11/11，三次应用均 0。首签前放入残槽，P10 检查 1，应用 1 ACCEPTANCE_GATE_FAILED，后两步未执行。下表均从已签收 r1 另起，SHA-256 前12位按人物 Markdown / 配对 JSON 排列。r1 原值 `28b10bc44b81 / 5f40e4ed5e33`。

|变体|同版发布及首拒产物|r2 摘要|r2 发布|图 / 段编译|P10 / P11 / P12 重查|
|---|---|---|---:|---|---|
|只升版|不适用|28b10bc44b81 / bbecd4b82c4a|0|0 / 0|0 / 0 / 0|
|窄颌改为〔脸型〕|1，p10-inventory|32539e4158d5 / 4b988eef9e56|0|1 UNRESOLVED_TEMPLATE_SLOT / 0|1 / 1 / 1|
|目标 locator.block 改 0|1，p10-protagonists|28b10bc44b81 / 7ddd4d8ce14b|0|1 PROMPT_BLOCK_REQUIRED / 0|1 / 1 / 1|
|窄颌后加“，按@图99的场景母版绘制”|1，p10-inventory|f6df4a828aae / b0dde898f2a7|0|0 / 0|0 / 0 / 0|
|同句改 @图片99|1，p10-inventory|cfde44d993c8 / 83ac61eb1402|0|0 / 0|0 / 0 / 0|

四个同版应用均在 ARTIFACT_REVISION_REQUIRED 被拒，原目录不变。五个 r2 全部实际写入，均无 reopen_P10，前三段仍双 accepted。残槽和块0首个专业失败均为 P10_IMAGE_PROMPT，P11 的 INPUT_P10、P12 的 INPUT_P10 和 INPUT_P11 报 UPSTREAM_GATE_FAIL。视频能编译，不能证明视频检查已针对这两种上游错误独立拒绝。

五组分别用原内容重建 r3，仍走暂存应用，退出均 0。人物摘要回到 `28b10bc44b81 / fa8935678fc4`，记录因版本变化而变。各组重查三阶段均 0，按 inventory 的 figure_number 逐条比较四份图提示词及 SEG000001 的 prompt，均逐字恢复。恢复成功也暴露同一旧签收可再次沿用。

**成因**。state.authorize_accepted_changes 351–377 遇到 `if after == before: continue`。records.publish_pairs 1133 起先核旧状态与候选，1151 附近只拒变摘要而未升版，1178 起仅对 newly_accepted 重跑阶段门禁。随后查图号历史、引用并交换目录，重命名异常有回滚。普通 update-state 同样按阶段迁入筛选。compile.registered_prompt 353–369 对投喂块、标题前导数字和残槽有检查，未证明图名、正文内所指图号和语义一致。没有发现独立冻结的签收内容清单。

### 4.3 绕过脚本的同版改写（本次独立实验）

同一已签收临时项目，先后执行下列外部文件操作，始终 r1。外部操作没有 CLI 退出码。每步只调用只读 check，断言检查前后文件完全一致。

|累计操作|P10 / P11 / P12 退出|第一处可见差异|
|---|---|---|
|人物正文首次“窄颌”改“圆颌”，摘要 28b10bc44b81 → d421a3533efe|1 / 1 / 1|读配对即 ARTIFACT_DIGEST_MISMATCH，未到各自专业核验|
|同步该对和状态内摘要，仍留旧清单|1 / 1 / 1|两条 STALE_REFERENCE，下游另有 UPSTREAM_GATE_FAIL|
|再同步清单两条同产物引用及其配对登记|0 / 0 / 0|三个签收标志未变，compile_registered 实际返回“圆颌”|

这仅证明在能写整套当前资料时可让现状自洽。没有运行的程序不能拦截编辑器。独立基线也若能被同一写者替换，仍不能作防篡改承诺。

### 4.4 重开、撤权和范围

- 每组重新签收。仅改 P10 为 in_progress / not_started。无决定、决定仅给 line-b、正确决定后追加同范围更新的空值撤回，三次都退出 1 ACCEPTED_STATE_CHANGED，逐文件未变。
- 新 ID、source=user、key=reopen_P10、项目 i02-demo、phase P10、line-a，值含 phase、from 原阶段完整对象、to 目标完整对象。应用 0，P10 确实重开，P11、P12 仍 accepted，P13、P14 仍 pending。此时 P10 检查 0，P11、P12 均 1 UPSTREAM_NOT_ACCEPTED，P12 另有上游复核失败。原内容重新签收 0，三项重查均 0。未证明带新内容且含多线依赖的合法重签。
- 另在首次签收前撤回 authorization。state、同线 task、登记 image 编译各 0，check P10 为 2 PARTIAL，AUTHORIZATION / USER_DECISION_RECORD_REQUIRED，以上均不写文件。申请前三段签收 1 ACCEPTANCE_GATE_FAILED。恢复原决定重建样例后顺序签收通过。读取或编译成功不能作为授权凭证。未在生产环境测试操作系统写权限。
- 错线拒绝、未改四对、失败快照与原段恢复是局部隔离证据。没有第二条完整签收线或独立无关单元的阳性样本。不能宣称已证明跨线无误伤。

### 4.5 例外与待追踪问题

|样本|实测与边界|后续归属|
|---|---|---|
|计划图 / 纯文|四图 SEG-PLAN 反查四目标。删除接线图行和 plan，去视频用图措辞并明确纯文，反查为空。两组逐阶段检查及应用均 0。纯文没有删 P10 产物，未证明有权免去已触发白模。|P10 负责图目，P12 负责真实引用，用户决定影响范围。|
|同号错名|第二图林晚改周砚并同步 locator 标题、摘要，图号不动，三次签收仍为 0。|P10 核身份、标题和目标。不得只按编号放行。|
|退役|去掉图4消费后仅余三条边，三阶段可签。保留目标却退役图号，P10 为 1 IMAGE_FIGURE_MISSING，应用 1，后续未到。前次报告另证移除目标保留历史号的样本，不能据此允许正式发布任意删产物。|P10 明确历史与活动资格，总控守身份证据，P12 禁旧号复用。|
|空持有者|[#927](https://github.com/dehuadong/novel-to-drama/issues/927) 的桌面拿起 holder_ref=null 不由已知持有者换手覆盖。records 394–407 将已有字段的空前态列入 STATE_PRECONDITION_UNVERIFIED。静态追踪，未新证通过。|分镜核事件前后，制作总控核登记，视频复核段首。|
|后续阶段|原样、纯文及同号错名组签到 P12 后，validate_configured 对 P13、P14 分别尚有 2、4 项非 PASS。本组没有构造两阶段完整签收包。|P13、P14 分别补正反例，禁止把上游拒绝当下游能力。|

独立对照来自全量中的 test_i03_end_to_end.test_real_p14_check_and_commit_require_current_text_acceptance（I03WenxiChainTests）。该样例预置前四阶段 accepted。缺审查、补审查但缺有效决定时 P14_SIGNOFF 拒绝应用且状态不变。绑定 delivery 和 review 两份 record_sha256 的 text_only 决定使 P14 签收成功。这证明特定文本交付有实际签收检查，不能外推为本组 r2 改写后的跨阶段保护。test_n2d_registration_sharing 还区分可见与可用于构建，test_task_and_acceptance_ignore_newer_unrelated_board_decisions 覆盖无关决定不干扰附件判断。

## 5　判据落点和验证范围

- compile。6–88 保留共同输入与输出版本封装，静态特效、母版、八格派生与图号转 templates。139–258 保留选择编译器。260–339 的段计划、声音与分镜拼装转 video。371 起保留登记、图闭包、来源守卫，图像核名、画格、段、声音和清单内容分别交回专业包。P13 只读已解析项目根与同版正文，禁止重新找文件。
- validation。4、239、358、450、566–637 和依赖选择保留共享机制。49、111、162、198、254、377 把专业判断拆给对应包，共享侧只调度、传证据、汇总、判范围与有效决定。P13 声音可在 P12 消费，但 162 和 198 的整阶段放行各有启用和阶段条件。
- records。顶层 OUTPUT_PATHS、ROOTS、SCENE、UNIT、记录身份与路径留共享。CATEGORIES、PANEL_SELECTION_KINDS、REQUIRED 的分型内容随专业判据。411–646 中 427–438 画格、439–452 资产和风格、453–472 审查、473–539 清单与白模、540–556 分镜、557–563 段、564–593 声音、594–613 清单映射、614 起接线分别按领域分派。专业审查的共同身份、引用和追加保护留共享。749 的全线范围留，画格所有者和各类内容分拆。862 只汇总必交件，984 的 resolve 和跨线身份留，图号和白模目标匹配交 P10、时点状态还原与事件交 P11、接线与段入口交 P12。历史图号由 P10 给出差异，共享事务执行冻结。
- 顶层副作用。runtime 写入进程模块缓存，resources 导入时找根，gate_contract 缓存运行登记。阶段库定义枚举、模板、正则和诊断包装，若干 contract_result 在缺共享导入时提供回退，不能据此保证完整诊断。style_library 的维护操作与只读验证分开。根 scripts 下开发验证器不承担线上写权。
- [开发登记](../../implementation/production-gate-registry-728.json)与运行契约逐项见附表二。37 个 ID、代码与责任字段对齐，31 项来源文本、5 项方法文本不同，来源可分别指向开发依据和运行资源。PHASE-ACCEPTANCE-GUARD 开发 hard、运行 partial。当前实验支持保留能力限制。P13-M03-MUSIC-COVERAGE 当前 owner 为 shot-prompt-design，来源指向音频包，需区别资源维护与消费整改。不能凭名称自动改表。
- 验证命令在仓库根执行，专项设置 PYTHONPATH=tests。`python -m unittest test_p12_deliverable_contract test_p10_p12_artifact_routing_acceptance test_n2d_p12_integration test_prompt_references -v` 116/116，`python -m unittest discover -s tests -v` 1057/1057，再带进程内调用采样跑全量 1057/1057。覆盖的是现有行为。新方案的验收尚未实施。结构、引用、双总控隔离、风格、链接、差异和远端检查实况随本单 PR 记录。.github/workflows/validate.yml 的 push 与 pull_request 路径均不包含 docs。
- 分母仅限六包 13+2+2+1+1+1 个脚本，205+25+12+66+16+15 个定义。横向仅查入口和回传。未重做动作专业治理、P10 整包复验、真实外部程序并发写、断电注入或真实媒体检查。

## 附表一　任务与实际装配

每行均已比较项目 CLI 与同项目库返回的完整资源数组。以下为项目组实际顺序，含首项。任务定位用完整技能名与任务锚点，资源 ID 按总控 resource-registry.json 解析。条件组命中不能推定所有组合已测。

|技能与任务|项目数|项目组资源 ID|
|---|---:|---|
|storyboard-director#N2D-P0B-T01|2|production-delivery-contract → n2d-p0b-t01|
|storyboard-director#N2D-P0B-T02|3|production-delivery-contract → video-model-reference → n2d-p0b-t02|
|storyboard-director#N2D-P0B-T03|2|production-delivery-contract → n2d-p0b-t03|
|storyboard-director#N2D-P0B-T04|2|production-delivery-contract → n2d-p0b-t04|
|storyboard-director#N2D-P0B-T05|2|production-delivery-contract → n2d-p0b-t05|
|visual-asset-prompt-design#N2D-P10-T01|3|production-delivery-contract → n2d-p10-t01 → n2d-p10-m01|
|visual-asset-prompt-design#N2D-P10-T02|6|production-delivery-contract → n2d-p10-t02 → n2d-p10-m09 → n2d-p10-m03 → style-fit → style-translation|
|visual-asset-prompt-design#N2D-P10-T03|9|production-delivery-contract → n2d-p10-t03 → n2d-p10-m02 → n2d-p10-m09 → n2d-p10-m03 → n2d-p10-figure-register → n2d-p10-m07 → style-fit → style-translation|
|visual-asset-prompt-design#N2D-P10-T04|9|n2d-p10-white-check → production-delivery-contract → n2d-p10-t04 → n2d-p10-m03 → n2d-p10-m09 → n2d-p10-figure-register → n2d-p10-m07 → style-fit → style-translation|
|visual-asset-prompt-design#N2D-P10-T05|7|n2d-p10-white-check → production-delivery-contract → n2d-p10-t05 → n2d-p10-figure-register → n2d-p10-m07 → n2d-p10-m03 → style-translation|
|storyboard-development#N2D-P11-T01|7|n2d-p10-white-check → production-delivery-contract → n2d-p11-t01 → n2d-p11-m01 → n2d-p10-m01 → n2d-p10-m09 → n2d-p11-dir-t01|
|storyboard-development#N2D-P11-T02|8|n2d-p10-white-check → production-delivery-contract → n2d-p11-t02 → n2d-p11-block-t01 → n2d-p11-act-t01 → n2d-p10-m04 → n2d-p10-m06 → n2d-p11-m07|
|storyboard-development#N2D-P11-T03|4|production-delivery-contract → n2d-p11-t03 → n2d-p11-cam-t01 → style-translation|
|storyboard-development#N2D-P11-T04|4|production-delivery-contract → n2d-p11-t04 → n2d-p11-m07 → style-translation|
|storyboard-development#N2D-P11-T05|4|production-delivery-contract → n2d-p11-t05 → n2d-p11-m09 → style-translation|
|shot-prompt-design#N2D-P12-T01|6|production-delivery-contract → n2d-p12-t01 → video-model-reference → video-model-cli → n2d-p12-m01 → n2d-p12-m02|
|shot-prompt-design#N2D-P12-T02|8|production-delivery-contract → n2d-p12-t02 → n2d-p12-m04 → n2d-p12-m03 → video-model-reference → video-model-cli → n2d-p12-m01 → style-translation|
|shot-prompt-design#N2D-P12-T03|9|production-delivery-contract → n2d-p12-t03 → n2d-p12-m05 → n2d-p12-m06 → n2d-p12-m07 → video-model-reference → video-model-cli → n2d-p12-m01 → style-translation|
|shot-prompt-design#N2D-P12-T04|5|production-delivery-contract → n2d-p12-t04 → n2d-p12-m08 → style-translation → n2d-p12-m04|
|shot-prompt-design#N2D-P12-T05|9|production-delivery-contract → n2d-p12-t05 → n2d-p12-m08 → n2d-p12-m05 → video-model-reference → video-model-cli → n2d-p12-m01 → style-translation → n2d-p12-m04|
|audio-editing-design#N2D-P13-T01|4|production-delivery-contract → n2d-p13-t01 → n2d-p13-m01 → n2d-p13-audiovisual-presets|
|audio-editing-design#N2D-P13-T02|3|production-delivery-contract → n2d-p13-t02 → n2d-p13-m02|
|audio-editing-design#N2D-P13-T03|4|production-delivery-contract → n2d-p13-t03 → n2d-p13-m03 → n2d-p13-audiovisual-presets|
|audio-editing-design#N2D-P13-T04|3|production-delivery-contract → n2d-p13-t04 → n2d-p13-m04|
|ai-production-prompt-development#N2D-P14-T01|3|production-delivery-contract → n2d-p14-t01 → n2d-p14-m01|
|ai-production-prompt-development#N2D-P14-T02|4|production-delivery-contract → n2d-p14-t02 → n2d-p14-m02 → style-translation|
|ai-production-prompt-development#N2D-P14-T03|3|production-delivery-contract → n2d-p14-t03 → n2d-p14-m03|
|ai-production-prompt-development#N2D-P14-T04|9|production-delivery-contract → n2d-p14-t04 → n2d-p14-m04 → n2d-p12-m08 → n2d-p12-m05 → video-model-reference → video-model-cli → n2d-p12-m01 → style-translation|
|ai-production-prompt-development#N2D-P14-T05|4|production-delivery-contract → n2d-p14-t05 → n2d-p14-m05 → style-translation|
|acting-performance-design#N2D-P11-ACT-T01|5|production-delivery-contract → n2d-p11-act-t01 → n2d-p11-act-m01 → n2d-p11-act-m06 → p11-horizontal-call-contract|
|acting-performance-design#N2D-P11-ACT-T02|6|production-delivery-contract → n2d-p11-act-t02 → n2d-p11-act-m01 → n2d-p11-act-m06 → n2d-p11-professional-review-evidence → p11-horizontal-call-contract|
|acting-performance-design#N2D-P11-ACT-T03|6|production-delivery-contract → n2d-p11-act-t03 → n2d-p11-act-m01 → n2d-p11-act-m06 → n2d-p11-professional-review-evidence → p11-horizontal-call-contract|
|cinematography-design#N2D-P11-CAM-T01|6|production-delivery-contract → n2d-p11-cam-t01 → n2d-p11-cam-m01 → n2d-p11-tpl-shot → n2d-p11-cam-m07 → p11-horizontal-call-contract|
|cinematography-design#N2D-P11-CAM-T02|7|production-delivery-contract → n2d-p11-cam-t02 → n2d-p11-cam-m01 → n2d-p11-tpl-shot → n2d-p11-cam-m07 → n2d-p11-professional-review-evidence → p11-horizontal-call-contract|
|cinematography-design#N2D-P11-CAM-T03|7|production-delivery-contract → n2d-p11-cam-t03 → n2d-p11-cam-m01 → n2d-p11-tpl-shot → n2d-p11-cam-m07 → n2d-p11-professional-review-evidence → p11-horizontal-call-contract|
|scene-blocking-design#N2D-P11-BLOCK-T01|15|n2d-p10-white-check → production-delivery-contract → n2d-p11-block-t01 → n2d-p11-world-state-contract → n2d-p11-m07 → n2d-p11-tpl-state → n2d-p11-tpl-space → n2d-p11-block-m01 → n2d-p11-tpl-shot → n2d-p11-cam-m01 → n2d-p11-cam-m02 → n2d-p11-block-m02 → n2d-p11-block-m07 → n2d-p11-block-m06 → p11-horizontal-call-contract|
|scene-blocking-design#N2D-P11-BLOCK-T02|16|n2d-p10-white-check → production-delivery-contract → n2d-p11-block-t02 → n2d-p11-world-state-contract → n2d-p11-m07 → n2d-p11-tpl-state → n2d-p11-tpl-space → n2d-p11-block-m01 → n2d-p11-tpl-shot → n2d-p11-cam-m01 → n2d-p11-cam-m02 → n2d-p11-block-m02 → n2d-p11-block-m07 → n2d-p11-m09 → n2d-p11-professional-review-evidence → p11-horizontal-call-contract|
|scene-blocking-design#N2D-P11-BLOCK-T03|17|n2d-p10-white-check → production-delivery-contract → n2d-p11-block-t03 → n2d-p11-world-state-contract → n2d-p11-m07 → n2d-p11-tpl-state → n2d-p11-tpl-space → n2d-p11-block-m01 → n2d-p11-tpl-shot → n2d-p11-cam-m01 → n2d-p11-cam-m02 → n2d-p11-block-m02 → n2d-p11-block-m07 → n2d-p11-block-m06 → n2d-p11-m09 → n2d-p11-professional-review-evidence → p11-horizontal-call-contract|
|editing-and-transition-design#N2D-P11-EDIT-T01|11|production-delivery-contract → n2d-p11-edit-t01 → n2d-p11-m01 → n2d-p11-tpl-beat → n2d-p11-tpl-shot → n2d-p11-m07 → n2d-p11-tpl-state → n2d-p11-world-state-contract → n2d-p11-edit-m01 → n2d-p11-edit-m06 → p11-horizontal-call-contract|
|editing-and-transition-design#N2D-P11-EDIT-T02|13|production-delivery-contract → n2d-p11-edit-t02 → n2d-p11-m01 → n2d-p11-tpl-beat → n2d-p11-tpl-shot → n2d-p11-m07 → n2d-p11-tpl-state → n2d-p11-world-state-contract → n2d-p11-edit-m01 → n2d-p11-edit-m06 → n2d-p11-m09 → n2d-p11-professional-review-evidence → p11-horizontal-call-contract|
|editing-and-transition-design#N2D-P11-EDIT-T03|13|production-delivery-contract → n2d-p11-edit-t03 → n2d-p11-m01 → n2d-p11-tpl-beat → n2d-p11-tpl-shot → n2d-p11-m07 → n2d-p11-tpl-state → n2d-p11-world-state-contract → n2d-p11-edit-m01 → n2d-p11-edit-m06 → n2d-p11-m09 → n2d-p11-professional-review-evidence → p11-horizontal-call-contract|
|realistic-combat-design#N2D-P11-REAL-T01|9|production-delivery-contract → n2d-p11-real-t01 → n2d-p11-m01 → n2d-p11-tpl-beat → n2d-p11-real-m01 → n2d-p11-tpl-action → n2d-p11-tpl-shot → n2d-p11-real-m06 → p11-horizontal-call-contract|
|realistic-combat-design#N2D-P11-REAL-T02|11|production-delivery-contract → n2d-p11-real-t02 → n2d-p11-m01 → n2d-p11-tpl-beat → n2d-p11-real-m01 → n2d-p11-tpl-action → n2d-p11-tpl-shot → n2d-p11-real-m06 → n2d-p11-m09 → n2d-p11-professional-review-evidence → p11-horizontal-call-contract|
|realistic-combat-design#N2D-P11-REAL-T03|11|production-delivery-contract → n2d-p11-real-t03 → n2d-p11-m01 → n2d-p11-tpl-beat → n2d-p11-real-m01 → n2d-p11-tpl-action → n2d-p11-tpl-shot → n2d-p11-real-m06 → n2d-p11-m09 → n2d-p11-professional-review-evidence → p11-horizontal-call-contract|
|martial-combat-design#N2D-P11-MARTIAL-T01|10|production-delivery-contract → n2d-p11-martial-t01 → n2d-p11-m01 → n2d-p11-tpl-beat → n2d-p11-martial-m01 → n2d-p11-tpl-action → n2d-p11-tpl-shot → n2d-p11-martial-m06 → n2d-p11-combat-construction-and-load → p11-horizontal-call-contract|
|martial-combat-design#N2D-P11-MARTIAL-T02|11|production-delivery-contract → n2d-p11-martial-t02 → n2d-p11-m01 → n2d-p11-tpl-beat → n2d-p11-martial-m01 → n2d-p11-tpl-action → n2d-p11-tpl-shot → n2d-p11-martial-m06 → n2d-p11-m09 → n2d-p11-professional-review-evidence → p11-horizontal-call-contract|
|martial-combat-design#N2D-P11-MARTIAL-T03|15|production-delivery-contract → n2d-p11-martial-t03 → n2d-p11-m01 → n2d-p11-tpl-beat → n2d-p11-martial-m01 → n2d-p11-tpl-action → n2d-p11-tpl-shot → n2d-p11-martial-m06 → n2d-p11-m09 → n2d-p11-tpl-space → n2d-p11-tpl-state → n2d-p11-m07 → n2d-p11-world-state-contract → n2d-p11-professional-review-evidence → p11-horizontal-call-contract|
|fantasy-combat-design#N2D-P11-FANTASY-T01|6|production-delivery-contract → n2d-p11-fantasy-t01 → n2d-p11-m01 → n2d-p11-fantasy-m01 → n2d-p11-fantasy-m07 → p11-horizontal-call-contract|
|fantasy-combat-design#N2D-P11-FANTASY-T02|7|production-delivery-contract → n2d-p11-fantasy-t02 → n2d-p11-m01 → n2d-p11-fantasy-m01 → n2d-p11-fantasy-m07 → n2d-p11-professional-review-evidence → p11-horizontal-call-contract|
|fantasy-combat-design#N2D-P11-FANTASY-T03|7|production-delivery-contract → n2d-p11-fantasy-t03 → n2d-p11-m01 → n2d-p11-fantasy-m01 → n2d-p11-fantasy-m07 → n2d-p11-professional-review-evidence → p11-horizontal-call-contract|
|director-narrative-design#N2D-P11-DIR-T01|6|production-delivery-contract → n2d-p11-dir-t01 → n2d-p11-dir-m01 → n2d-p11-dir-output-templates → n2d-p11-dir-m10 → p11-horizontal-call-contract|
|director-narrative-design#N2D-P11-DIR-T02|7|production-delivery-contract → n2d-p11-dir-t02 → n2d-p11-dir-m01 → n2d-p11-dir-output-templates → n2d-p11-dir-m10 → p11-horizontal-call-contract → n2d-p11-professional-review-evidence|
|director-narrative-design#N2D-P11-DIR-T03|7|production-delivery-contract → n2d-p11-dir-t03 → n2d-p11-dir-m01 → n2d-p11-dir-output-templates → n2d-p11-dir-m10 → p11-horizontal-call-contract → n2d-p11-professional-review-evidence|

## 附表二　门禁登记对照

按 gate_id 连接开发登记和运行契约。两侧 codes 和 responsible_owner 均相等。差异列逐字段按原值比较，源表示 requirement_source，法表示 required_method，判表示 judgement。归属为当前运行诊断字段，不据此决定专业方法应放何处。

|开发项|gate_id|当前责任|开发判定 → 运行判定|差异|
|---|---|---|---|---|
|G-01|P13-M03-MUSIC-COVERAGE|shot-prompt-design|hard → hard|源|
|G-02|TASK-CONTEXT-REQUIRED|storyboard-director|hard → hard|源|
|G-03|TASK-CONTEXT-KEY|storyboard-director|hard → hard|源|
|G-04|P12-PROJECT-MODEL|storyboard-director|hard → hard|源|
|G-07|P12-SCRIPT-DIGEST|storyboard-director|hard → hard|源|
|V-01|P12-REGISTERED-SOURCES|shot-prompt-design|hard → hard|源|
|V-02|P12-VOICE-COVERAGE|shot-prompt-design|hard → hard|源|
|V-03/V-08|P12-SPAN-SHOTMAP|shot-prompt-design|hard → hard|源|
|V-06/V-07|P12-SPEECH-UNITS|shot-prompt-design|hard → hard|源法|
|V-09|P12-CAMERA-EQUALITY|shot-prompt-design|hard → hard|源|
|R-01|P13-AUDIO-SCHEMA|audio-editing-design|hard → hard|源法|
|R-02/R-09|SOUND-BRIDGE-ENDPOINTS|audio-editing-design / ai-production-prompt-development|hard → hard|源|
|R-03|P14-CONTINUITY-REVIEW|ai-production-prompt-development|hard → hard|源|
|R-05|P14-NOT-PROVIDED|ai-production-prompt-development|warning->PARTIAL → warning->PARTIAL|源|
|R-06|P13-AUDIO-WORKLINE|audio-editing-design|hard → hard|源|
|R-07|STYLE-RECOMMEND-UNRANKED|visual-asset-prompt-design|PARTIAL → PARTIAL|源|
|R-07|STYLE-RECOMMEND-CONFLICT|visual-asset-prompt-design|NEEDS_DECISION → NEEDS_DECISION|源|
|R-07|STYLE-RECOMMEND-NO-MEDIA|visual-asset-prompt-design|PARTIAL → PARTIAL|源|
|R-08|P11-REFERENCE-SHAPES|storyboard-development|hard → hard|源|
|R-10|P11-SCRIPT-REFS-PREVIEW-PROJECTION|storyboard-development|hard → hard|源|
|G-05/G-08/R-04|PHASE-ACCEPTANCE-GUARD|storyboard-director/drama-director|hard → partial|源法判|
|G-09(partial)|HISTORICAL-DEPENDENCY|storyboard-director|UNVERIFIED → UNVERIFIED|源|
|G-06|P11-STORYBOARD-DECISION|storyboard-director|hard → hard|源法|
|G-10|USER-DECISIONS-SCOPE-AUTH|user|UNVERIFIED → UNVERIFIED|源|
|V-05|P12-CAPACITY-OUTCOME|shot-prompt-design|hard → hard|源|
|G-05|P14-DELIVERY-PACKAGE-RELEASE|ai-production-prompt-development|hard → hard|源|
|G-10/G-04/G-06|DECISION-RECORD-SCHEMA|storyboard-director|hard → hard|源法|
|V-10|P12-DIALOGUE-SOURCE|shot-prompt-design|hard → hard|源|
|V-04|DIAGNOSTIC-FIELD-CONTRACT|storyboard-director|hard → hard|源|
|#740|ARTIFACT-PROVENANCE-HEADER|storyboard-director|hard → hard|源|
|#738|P12-FEED-TRANSLATION|shot-prompt-design|hard → hard|源|
|P10-774|P10-WHITE-STYLE|visual-asset-prompt-design|hard → hard|同|
|P10-774|P10-WHITE-DELIVERY|visual-asset-prompt-design|hard → hard|同|
|P10-774|P12-WHITE-ENTRY-TYPE|shot-prompt-design|hard → hard|同|
|P10-774|P11-WHITE-ENTRY-STATE|storyboard-development|hard → hard|同|
|P10-774|P12-WHITE-TRIGGERS|shot-prompt-design|hard → hard|同|
|P10-774|P12-WHITE-WIRING|shot-prompt-design|hard → hard|同|

## 附表三　逐定义归属和输入输出（339 项）

按各节链接的基线文件和 AST 起止行定位。含方法、嵌套函数和异步定义，不计 lambda。参数省略类型、默认值和关键字限定。每行结合所在节的完整技能名与第 2、3、5 节的数据路径阅读。留表示目标仍为本文件，移表示该判据随来源技能迁去所列文件，拆表示共享调用与证据保留在原文件、专业部分归目标。拆五域按第 5 节映射到 templates、storyboard（画格预览用 preview）、video、audio、package。理由按共享身份和写权、领域语义、输入适配三类判断。函数留置不代表当前能力充分。

调用点列用本附表文件短名或测试模块名加行号。优先列进程内全量测试中函数进入时的直接调用帧，再列静态候选，各行最多两个样本。前缀“静”表示按导入、名称、回调或装饰器引用定位，未据此断言运行过。多次调用只取样，不含子进程内部追踪。测试直接调到不代表生产接入。两个 error 为 argparse 覆写。project 的 strict_object、reject_constant 无可靠调用证据，保留待查，不判死代码。


### production · [production.py](https://github.com/dehuadong/novel-to-drama/blob/481121ba49162b84969bb3213a0b56012d2da56d/.agents/skills/storyboard-director/scripts/production.py) · storyboard-director（11）

|行|定义与入参|调用点样本|消费结果或副作用|处置|
|---|---|---|---|---|
|17–18|`JsonArgumentParser.error(self,message)`|argparse 回调|参数错误转配置异常|留|
|21–789|`main(argv)`|静production:793|解析分派与退出码|分派留，拆五域|
|97–116|`main.load_input(path)`|静production:554、静production:603|读输入JSON|留|
|99–105|`main.load_input.unique(pairs)`|静production:109|拒重键|留|
|106–107|`main.load_input.reject_constant(value)`|静production:109|拒非常数|留|
|117–126|`main.project_model_context(config_data,workline)`|静production:140、静production:733|项目模型上下文|留|
|128–130|`main.config_guard(path)`|静production:137、静production:204|配置守卫|留|
|132–146|`main.video_project_context(data)`|静production:370、静production:557|视频范围对齐|留|
|148–179|`main.atomic_write(target,content,input_path,input_digest,source_guards)`|静production:216、静production:550|写指定输出文件|留|
|228–234|`main.unique_compile(pairs)`|静production:238|编译拒重键|留|
|235–236|`main.reject_compile_constant(value)`|静production:238|编译拒非常数|留|

### compile · [production_compile.py](https://github.com/dehuadong/novel-to-drama/blob/481121ba49162b84969bb3213a0b56012d2da56d/.agents/skills/storyboard-director/scripts/production_compile.py) · storyboard-director（8）

|行|定义与入参|调用点样本|消费结果或副作用|处置|
|---|---|---|---|---|
|6–88|`compile_prompt(kind,payload,resolved_records)`|静production:505、test_n2d_assets:79|风格与模板版本、编译分派|拆 templates|
|91–104|`master_contract(template_id)`|compile:108、compile:208|母版约束|移 templates|
|107–136|`master_error(code,payload,references)`|compile:198、compile:213|母版错误|移 templates|
|139–257|`_compile_prompt(kind,payload,resolved_records)`|compile:13、静compile:13|按类编译和派生校验|拆 templates|
|260–337|`registered_video_payload(row,rows,data,prompt,index_diagnostics,decisions,state)`|compile:445、静compile:445|接线与段输入|移 video|
|340–350|`image_figures(rows,workline)`|compile:412、compile:491|清单图号索引|移 templates|
|353–368|`registered_prompt(source,row,figure)`|compile:413、package:178|已登记正文抽取|拆 templates|
|371–548|`compile_registered(kind,config,workline,artifact,record,state_override)`|validation:145、静production:194|登记图谱解析与各类输出|分派留，拆五域|

### decisions · [production_decisions.py](https://github.com/dehuadong/novel-to-drama/blob/481121ba49162b84969bb3213a0b56012d2da56d/.agents/skills/storyboard-director/scripts/production_decisions.py) · storyboard-director（14）

|行|定义与入参|调用点样本|消费结果或副作用|处置|
|---|---|---|---|---|
|7–15|`_decided_at(value)`|decisions:43、静decisions:43|时间排序|留|
|18–47|`validate_decisions(decisions,project_id)`|decisions:78、state:308|决定结构校验|留|
|50–56|`phase_scope(config,state,phase,workline)`|decisions:139、decisions:181|阶段范围|留|
|59–64|`_required_axes(key)`|decisions:70、静decisions:70|必含轴|留|
|67–72|`_covers(key,recorded,target)`|decisions:79、decisions:128|覆盖判断|留|
|75–98|`decision_for(decisions,key,scope)`|decisions:122、decisions:168|有效决定|留|
|101–107|`standalone_storyboard_scope(decisions)`|resources:606、静resources:606|分镜离线范围|留|
|114–131|`_default_path_problem(config,reference,decisions,target)`|decisions:143、静decisions:143|默认路径问题|留|
|134–171|`video_model_decision_problem(project_config,decisions,workline,state)`|decisions:176、静decisions:176|模型决定问题|留|
|174–183|`require_video_model_decision(project_config,decisions,workline,state)`|resources:510、静resources:510|要求模型决定|留|
|197–206|`_canonical(field,value)`|decisions:210、decisions:225|规范化比较|留|
|209–210|`creative_spec(spec)`|decisions:243、video:1833|创作规格|留|
|213–229|`confirmed_spec(decisions,target,fields)`|decisions:245、state:174|确认规格|留|
|232–251|`project_readiness(data,state,phase,workline)`|state:159、validation:473|就绪问题|留|

### gate_contract · [production_gate_contract.py](https://github.com/dehuadong/novel-to-drama/blob/481121ba49162b84969bb3213a0b56012d2da56d/.agents/skills/storyboard-director/scripts/production_gate_contract.py) · storyboard-director（12）

|行|定义与入参|调用点样本|消费结果或副作用|处置|
|---|---|---|---|---|
|14–15|`registry()`|gate_contract:18、静gate_contract:18|读运行门禁表|留|
|17–18|`_matches_for_code(code)`|gate_contract:21、gate_contract:28|代码候选|留|
|20–22|`metadata_for_code(code)`|test_production_gate_registry_728:162|代码元数据|留|
|24–40|`metadata_for_diag(diag)`|gate_contract:196、静gate_contract:196|诊断元数据|留|
|66–72|`owner_for_diag(diag,hint)`|gate_contract:82、静gate_contract:82|整改归属|留|
|75–87|`_fallback_gate(diag,hint)`|gate_contract:198、静gate_contract:198|回退门禁|留|
|111–189|`error_diagnostic(operation,exc,data)`|静production:768、test_production_gate_registry_728:92|错误结构|留|
|192–214|`_decorate(diag,hint)`|gate_contract:219、静gate_contract:219|补诊断字段|留|
|216–227|`_walk(value,hint)`|gate_contract:224、gate_contract:227|递归装饰|留|
|229–243|`enrich_envelope(envelope,owner_hint)`|gate_contract:252、style_library:90|补响应|留|
|246–253|`contract_result(function)`|audio:140、audio:320|包装结果|留|
|250–252|`contract_result.wrapped(*args,**kwargs)`|audio:260、audio:453|运行包装|留|

### migration · [production_migration.py](https://github.com/dehuadong/novel-to-drama/blob/481121ba49162b84969bb3213a0b56012d2da56d/.agents/skills/storyboard-director/scripts/production_migration.py) · storyboard-director（4）

|行|定义与入参|调用点样本|消费结果或副作用|处置|
|---|---|---|---|---|
|11–27|`parse_record_matches(source)`|静migration:92|旧标记解析|留|
|30–66|`destination(artifact,payloads)`|静migration:104|新布局路径|留|
|69–203|`migrate_layout(config_path,apply)`|静production:182|迁移预演或写入|留|
|143–155|`migrate_layout.rebind(value)`|静migration:146、静migration:155|重绑引用|留|

### project · [production_project.py](https://github.com/dehuadong/novel-to-drama/blob/481121ba49162b84969bb3213a0b56012d2da56d/.agents/skills/storyboard-director/scripts/production_project.py) · storyboard-director（20）

|行|定义与入参|调用点样本|消费结果或副作用|处置|
|---|---|---|---|---|
|8–14|`strict_object(pairs)`|未知|严格对象|留|
|17–18|`reject_constant(value)`|未知|拒非常数|留|
|21–24|`is_script_ref(ref,project)`|compile:407、compile:469|剧本引用判别|留|
|27–48|`reference_targets(ref,project,rows)`|compile:269、compile:436|目标枚举|留|
|51–55|`shared_with(artifact)`|compile:420、project:100|共享对象|留|
|58–71|`_edge_allowed(row,target,declared,grants)`|project:135、project:302|跨线边许可|留|
|74–80|`read_review_evidence(root,artifact)`|静state:670|读审查证据|留|
|83–85|`review_records(config,workline)`|静project:159|审查记录|留|
|88–155|`records(config,workline,grants,include_reviews,state_override,check_panels)`|compile:377、project:159|读登记对和建索引|留|
|158–179|`query(config,workline,kind,key,at)`|静production:597、test_n2d_registration_sharing:233|查询行|留|
|182–186|`context(config,workline)`|静production:599、test_p10_p12_artifact_routing_acceptance:401|上下文|留|
|189–223|`build_refs(row)`|project:228、project:370|正反边|留|
|226–243|`_declared_refs(row)`|compile:406、project:127|显式引用|留|
|246–286|`_panel_dependencies(rows,workline,current,invalid,diagnostics)`|project:152、静project:152|画格依赖|拆 storyboard|
|289–311|`build_graph(rows,project,diagnostics,edge_selectors,grants)`|compile:389、project:385|构图|留|
|291–292|`build_graph.key(row)`|project:293、project:307|节点键|留|
|314–327|`_check_cycles(graph)`|project:286、project:310|查环|留|
|330–346|`selector_overlap(change,selectors)`|project:398、静project:398|选择范围相交|留|
|332–338|`selector_overlap.field(value)`|project:339、project:343|抽范围字段|留|
|349–445|`affected(config,workline,artifact_id,revision,sha256,record_id,source_workline,package,selector)`|静production:609、静recovery:265|影响集合|留|

### provenance · [production_provenance.py](https://github.com/dehuadong/novel-to-drama/blob/481121ba49162b84969bb3213a0b56012d2da56d/.agents/skills/storyboard-director/scripts/production_provenance.py) · storyboard-director（4）

|行|定义与入参|调用点样本|消费结果或副作用|处置|
|---|---|---|---|---|
|16–21|`_preamble(text)`|provenance:72、静provenance:72|前言|留|
|41–68|`artifact_type_category(artifact_kind,path_hint)`|provenance:110、静provenance:110|产物归类|留|
|70–122|`artifact_provenance_issues(text,artifact_kind,path_hint)`|provenance:140、video:1913|来源问题|留|
|125–150|`artifact_header_checks(root,state,workline,phase)`|validation:562、静validation:562|头部检查|留|

### records · [production_records.py](https://github.com/dehuadong/novel-to-drama/blob/481121ba49162b84969bb3213a0b56012d2da56d/.agents/skills/storyboard-director/scripts/production_records.py) · storyboard-director（38）

|行|定义与入参|调用点样本|消费结果或副作用|处置|
|---|---|---|---|---|
|17–21|`panel_selection_kind(path)`|records:696、records:768|分镜图选择|移 storyboard|
|69–70|`fail(code,detail)`|records:93、records:107|抛领域错误|留|
|73–76|`workline(value)`|project:90、records:85|工作线|留|
|79–80|`digest(raw)`|compile:427、compile:429|摘要|留|
|83–97|`layout(artifact)`|records:648、records:758|布局|留|
|100–102|`exact(obj,fields,label)`|records:111、records:470|键集|留|
|105–107|`require(obj,fields,label)`|records:148、records:161|断言|留|
|110–144|`locator_text(source,locator)`|compile:365、project:112|定位正文|留|
|147–157|`ref(value)`|records:170、records:448|引用形状|留|
|160–172|`white_check(value,segment,scene)`|records:505、records:541|白模检查项|移 templates|
|175–180|`interval(value)`|records:577、records:591|时间区间|留|
|186–198|`validate_style_confirmation(data)`|records:209、records:452|风格确认|留|
|200–248|`confirmed_style_medium(data)`|validation:65、video:1854|确认媒介|留|
|251–265|`_panel_ref_list(value,label)`|records:288、records:431|画格引用表|移 storyboard|
|268–297|`_validate_typed_panel_records(records,selection_kind)`|records:698、静records:698|类型化画格|移 storyboard|
|300–354|`_validate_storyboard_events(board,record_id,shots)`|records:556、静records:556|分镜事件|移 storyboard|
|307–316|`_validate_storyboard_events.reject(code,field,actual,limit,reason,event_id,status)`|records:328、records:332|事件拒绝|移 storyboard|
|357–408|`_check_event_transitions(entry,events,reject)`|records:354、静records:354|状态迁移校验|移 storyboard|
|411–644|`validate_data(kind,data,record_id)`|records:694、静migration:116|记录分型验证|拆五域|
|604–606|`validate_data.identity(r)`|records:607、records:608|交付引用键|移 package|
|647–699|`read_pair(root,artifact)`|project:106、records:762|读正文与配对JSON|留|
|661–666|`read_pair.finite(value)`|静records:667|拒非有限值|留|
|702–746|`_validate_panel_relations(artifact,item,known,phase_owners)`|records:816、静records:816|画格关系|移 storyboard|
|706–717|`_validate_panel_relations.reject(code,field,actual,limit,reason,status)`|records:720、records:727|关系拒绝|移 storyboard|
|749–859|`validate_state_pairs(root,artifacts,state,requested_workline)`|state:346、静state:346|全状态配对和范围|拆五域|
|862–903|`require_phase_delivery(phase,wl,owned,inventory)`|records:859、validation:366|分阶段必备交付|拆五域|
|869–871|`require_phase_delivery.require_file(name,code)`|records:874、records:875|文件存在性|留|
|906–967|`white_state_at(board,span)`|静records:1098、test_p12_deliverable_contract:1138|白模时点状态|移 storyboard|
|949–957|`white_state_at.entities(items,key)`|records:958、records:959|实体集合|移 storyboard|
|970–981|`require_matching_white(state,target)`|静records:1099、test_p12_deliverable_contract:1124|白模匹配|移 templates|
|977–978|`require_matching_white.keyed(items,key,ignored)`|records:979、records:980|实体键|移 templates|
|984–1101|`validate_links(rows,wl,grants,diagnostics)`|project:150、静project:150|引用与领域交叉核验|拆五域|
|996–1010|`validate_links.resolve(r,owner,kinds)`|records:1024、records:1034|引用解析|留|
|1012–1013|`validate_links.identity(r)`|records:1032、静records:607|引用键|留|
|1104–1122|`verify_figure_history(old_root,old_artifacts,new_root,new_artifacts)`|records:1190、静records:1190|图号历史|移 templates|
|1111–1113|`verify_figure_history.entries(root,a)`|records:1114、静records:1114|历史条目|移 templates|
|1116–1118|`verify_figure_history.identity(x)`|records:1119、静records:607|图号身份|移 templates|
|1125–1218|`publish_pairs(config_path,new,staging,apply)`|静state:797、test_production_acceptance_gates_728:459|锁内预演或发布目录|留，调图号与冻结检查|

### recovery · [production_recovery.py](https://github.com/dehuadong/novel-to-drama/blob/481121ba49162b84969bb3213a0b56012d2da56d/.agents/skills/storyboard-director/scripts/production_recovery.py) · storyboard-director（8）

|行|定义与入参|调用点样本|消费结果或副作用|处置|
|---|---|---|---|---|
|21–36|`_state(config,workline)`|静recovery:131、静recovery:227|读状态与守卫|留|
|39–56|`_write_state(path,expected_raw,state)`|静recovery:200、静recovery:285|比较后写状态|留|
|59–64|`_artifact(state,artifact_id,workline)`|静recovery:148、静recovery:149|产物定位|留|
|67–72|`_row(rows,record_id,kind,artifact_id)`|静recovery:146、静recovery:253|记录定位|留|
|75–81|`_storyboard_for_shot(rows,shot_id)`|静recovery:147、静recovery:250|按镜查分镜|留|
|84–95|`_recovery_entries(open_questions)`|静recovery:138、静recovery:230|恢复项|留|
|98–215|`handoff(config,workline,request)`|静production:616|写回源交接|留|
|218–300|`resume(config,workline,recovery_id,upstream_complete,impact_reviewed)`|静production:621|校验后写恢复|留|

### resources · [production_resources.py](https://github.com/dehuadong/novel-to-drama/blob/481121ba49162b84969bb3213a0b56012d2da56d/.agents/skills/storyboard-director/scripts/production_resources.py) · storyboard-director（21）

|行|定义与入参|调用点样本|消费结果或副作用|处置|
|---|---|---|---|---|
|11–19|`_collection_for(root)`|resources:23、resources:133|资源集合|留|
|22–34|`_registry_path(root,filename)`|resources:38、resources:270|登记表路径|留|
|37–48|`index(root,filename,key)`|provenance:92、provenance:93|读索引|留|
|51–123|`extract(text,anchor,include_nested_anchors)`|resources:144、静resources:144|锚点正文|留|
|125–145|`_read_resource(resource_id,root,entries)`|resources:174、resources:175|读资源|留|
|148–168|`dependency_order(ids,entries,missing,cycle)`|resources:173、resources:625|依赖排序|留|
|150–165|`dependency_order.visit(key)`|resources:162、resources:167|遍历依赖|留|
|171–176|`resource(resource_id,root)`|templates:65、静production:758|单项正文|留|
|179–201|`condition(rule,context)`|resources:184、resources:623|条件判断|留|
|214–265|`_validate_capability_evidence(item)`|resources:278、静resources:278|能力证据|留|
|268–299|`model_capability(key,root)`|resources:328、video:423|模型能力|留|
|301–330|`resolve_video_model(explicit_key,explicit_source,project_config,root)`|resources:505、静resources:505|模型解析|留|
|336–498|`match_video_requirements(requirements,capabilities,source,model_key)`|resources:635、video:152|需求匹配|留|
|380–383|`match_video_requirements.diag(code,detail,severity)`|resources:411、resources:414|容量问题|留|
|385–400|`match_video_requirements.row(field,requirement,limit,status,reason,origin,media_type,requirement_unit,limit_unit)`|resources:417、resources:462|容量行|留|
|402–418|`match_video_requirements.bound(field,required,limit,unknown_code,unknown_detail,exceeded_code,exceeded_detail,scale,origin,media_type,requirement_unit,limit_unit)`|resources:422、resources:435|上限比对|留|
|501–516|`resolve_execution_model(project_config,decisions,state,workline,explicit_key,explicit_source,root)`|compile:276、resources:629|执行模型|留|
|519–531|`resolve_video_payload(payload,project_config,decisions,state,workline)`|静production:372、静production:558|视频输入|留|
|534–550|`_capacity_review_resources(match)`|resources:640、静resources:640|复核资源|留|
|553–646|`task(task_id,root,context,project_config,decisions,decision_scope,state)`|静production:745、静recovery:123|装配资源和诊断|留|
|565–568|`task.rule_keys(rule)`|resources:567、resources:572|条件键|留|

### runtime · [production_runtime.py](https://github.com/dehuadong/novel-to-drama/blob/481121ba49162b84969bb3213a0b56012d2da56d/.agents/skills/storyboard-director/scripts/production_runtime.py) · storyboard-director（9）

|行|定义与入参|调用点样本|消费结果或副作用|处置|
|---|---|---|---|---|
|34–39|`_declared_skill_id(skill_root)`|runtime:45、runtime:70|声明ID|留|
|42–50|`skill_root()`|resources:8、runtime:55|本包根|留|
|53–55|`skills_dir()`|resources:15、runtime:62|安装根|留|
|58–73|`resolve_skill_root(skill_id,collection)`|runtime:83、runtime:119|按ID解析|留|
|76–91|`resolve_skill_resource(reference,collection)`|resources:133、静resources:133|资源定位|留|
|94–109|`repository_root()`|resources:7、静resources:7|仓库根|留|
|112–128|`_registered_path(module_name)`|runtime:133、静runtime:133|模块路径|留|
|131–150|`load_registered_module(module_name)`|compile:23、records:220|装载模块写缓存|留|
|153–156|`load_registered_modules()`|production:11、静production:11|按序装载|留|

### state · [production_state.py](https://github.com/dehuadong/novel-to-drama/blob/481121ba49162b84969bb3213a0b56012d2da56d/.agents/skills/storyboard-director/scripts/production_state.py) · storyboard-director（38）

|行|定义与入参|调用点样本|消费结果或副作用|处置|
|---|---|---|---|---|
|13–16|`Error.__init__(self,code,detail,diagnostic)`|audio:262、compile:9|异常字段|留|
|19–30|`read(path)`|resources:38、resources:270|读JSON|留|
|20–26|`read.unique(items)`|静state:30|拒重键|留|
|27–28|`read.invalid(value)`|静state:30|拒非法值|留|
|33–73|`validate(value,schema,path)`|state:38、state:61|模式校验|留|
|76–78|`schema(value,kind)`|state:93、state:306|读模式|留|
|81–88|`inside(root,value)`|compile:410、compile:411|目录边界|留|
|91–120|`config(path,data)`|state:207、state:225|核配置|留|
|124–136|`lock(path)`|静migration:72、静records:1134|文件锁|留|
|139–154|`atomic(path,data,replace)`|records:1177、state:252|原子写文件|留|
|157–165|`_refresh_questions(data,state)`|state:226、state:284|刷新待答|留|
|168–180|`_fill_confirmed(data,state)`|state:224、state:282|填确认|留|
|183–185|`_snapshot(value)`|state:189、state:286|快照|留|
|188–195|`_preview(plan,expected,required)`|state:236、state:285|预演|留|
|198–267|`initialize(path,data,apply,decisions,preview_id)`|静state:780、test_n2d_configured_validation:24|初始化或写配置状态|留|
|227–236|`initialize.plan()`|state:238、state:240|初始化计划|留|
|270–302|`complete_spec(path,additions,apply,preview_id)`|静state:785、test_production_runtime:136|补规格或写状态|留|
|305–347|`checked_state(data,state,root,requested_workline)`|project:94、records:1138|读验状态|留|
|351–379|`authorize_accepted_changes(old,new)`|records:1141、静records:1141|重开比对|留，接冻结检查|
|386–395|`read_json(path)`|compile:418、project:95|读JSON|留|
|398–401|`load_config(path)`|project:91、records:1135|加载配置|留|
|404–414|`script_path(root,data)`|compile:426、state:418|剧本路径|留|
|417–427|`read_script(root,data)`|compile:404、compile:465|只读剧本|留|
|430–439|`verify_source_guards(source_guards)`|静production:139、静production:163|源保护|留|
|448–449|`_nonempty(value)`|静state:470、静state:493|非空判别|留|
|452–466|`_managed(state)`|state:707、静recovery:136|受管上下文|留|
|469–481|`_horizontal_definition(task_id,context)`|静state:521|横向定义|留|
|484–504|`_refs(root,state,refs,require)`|静state:542、静state:623|横向引用|留|
|507–508|`_same_sources(before,after)`|静state:632、静state:647|同源判断|留|
|511–523|`_context_identity(data,root,state,item)`|静state:535、静state:592|上下文身份|留|
|526–549|`_new_horizontal(data,root,state,request)`|静state:580、静state:608|新横向任务|留|
|552–559|`_replace_context(state,previous,item)`|静state:701|替换上下文|留|
|562–702|`horizontal_transition(data,root,state,action,request)`|静state:809|横向候选状态|留|
|658–661|`horizontal_transition.paths(refs)`|静state:662|引用路径|留|
|705–738|`protect_managed_context(old,new)`|records:1140、静records:1140|保护受管上下文|留|
|717–721|`protect_managed_context.artifact_map(state)`|静state:722|产物映射|留|
|742–743|`JsonParser.error(self,message)`|argparse 回调|命令错误|留|
|746–862|`main(argv)`|静production:24、静state:868|状态分派与应用写入|留，接冻结检查|

### validation · [production_validation.py](https://github.com/dehuadong/novel-to-drama/blob/481121ba49162b84969bb3213a0b56012d2da56d/.agents/skills/storyboard-director/scripts/production_validation.py) · storyboard-director（18）

|行|定义与入参|调用点样本|消费结果或副作用|处置|
|---|---|---|---|---|
|4–45|`paired_registration_checks(root,project,state,phase,workline,manifest_path,ids)`|静validation:491|配对登记检查|留|
|49–108|`visual_release_checks(root,workline,rows,readiness)`|validation:551、静validation:551|生图放行|拆 templates|
|111–159|`video_release_checks(config_path,data,workline,phase,state)`|validation:555、静validation:555|视频放行|拆 video|
|162–195|`audio_release_checks(config_path,data,workline,phase,state)`|validation:557、静validation:557|声音放行|拆 audio|
|198–232|`package_release_checks(config_path,data,workline,phase,state)`|validation:559、静validation:559|交付包放行|拆 package|
|239–251|`_scope_ref_key(refs)`|validation:302、validation:324|范围键|留|
|254–357|`storyboard_acceptance_checks(data,state,workline,rows)`|validation:553、静validation:553|分镜签收|拆 storyboard|
|358–374|`delivery_check(phase,workline,state,rows)`|validation:501、静validation:501|交付项|留|
|377–447|`delivery_review_checks(data,state,workline,rows)`|validation:503、静validation:503|交付审查|拆 package|
|396–403|`delivery_review_checks.unresolved(code,row,field,actual,expected)`|validation:406、validation:423|未决项|拆 package|
|450–563|`validate_configured(config_path,part,phase,workline,project_manifest,paired_artifacts,state_override)`|validation:520、validation:583|按项目重算含上游|留|
|566–572|`acceptance_worklines(data,state,phase)`|validation:460、validation:577|验收工作线|留|
|575–588|`phase_acceptance_failures(config_path,data,state,phase)`|records:1187、静records:1187|阶段失败表|留|
|591–605|`acceptance_failure_detail(failures)`|records:1189、静records:1189|失败摘要|留|
|608–636|`check_prompt_references(prompt,references)`|compile:158、compile:199|提示引用|留|
|614–615|`check_prompt_references.check(key,ok)`|validation:624、validation:629|检查响应|留|
|637–661|`scoped_artifacts(records,workline,ownership)`|test_n2d_scope:23|范围产物|留|
|664–710|`dependency_checks(records,workline,ownership)`|validation:542、静validation:542|依赖检查|留|

### templates · [production_templates.py](https://github.com/dehuadong/novel-to-drama/blob/481121ba49162b84969bb3213a0b56012d2da56d/.agents/skills/visual-asset-prompt-design/scripts/production_templates.py) · visual-asset-prompt-design（15）

|行|定义与入参|调用点样本|消费结果或副作用|处置|
|---|---|---|---|---|
|22–49|`validate_slots(values,slots,optional,derivative)`|templates:216、templates:245|槽位|留|
|52–56|`_body(entry)`|templates:68、templates:79|正文|留|
|59–150|`_layout(template_id)`|templates:208、templates:237|版式|留|
|61–62|`_layout.reject(detail)`|templates:71、templates:78|版式拒绝|留|
|153–155|`_digest(contract)`|templates:184、静templates:184|摘要|留|
|158–165|`_render(parts,target)`|templates:189、templates:220|渲染|留|
|168–170|`invalid_back_view(field,value,allowed)`|compile:150、templates:176|背面异常|留|
|173–177|`_select(template_id,target,field)`|templates:219、templates:236|选择模板|留|
|180–185|`_layout_digest(template_id,mode,parts,slots)`|templates:195、templates:249|布局摘要|留|
|188–196|`_base(template_id,layout)`|templates:209、templates:242|基础字段|留|
|199–202|`_checked_prompt(template_id,prompt)`|templates:227、templates:252|提示校验|留|
|205–229|`compile_template(template_id,values)`|compile:189、静compile:189|编译模板|留|
|222–226|`compile_template.replace(match)`|templates:227、静templates:227|替换槽|留|
|232–237|`derivative_constraints(template_id,back_view_slot)`|test_n2d_assets:47、test_n2d_assets:48|派生约束|留|
|240–252|`compile_derivative(template_id,required,values,back_view_slot)`|compile:187、静compile:187|编译派生|留|

### style_library · [style_library.py](https://github.com/dehuadong/novel-to-drama/blob/481121ba49162b84969bb3213a0b56012d2da56d/.agents/skills/visual-asset-prompt-design/scripts/style_library.py) · visual-asset-prompt-design（10）

|行|定义与入参|调用点样本|消费结果或副作用|处置|
|---|---|---|---|---|
|15–16|`read(path)`|records:222、style_library:51|读风格|留|
|19–47|`validate_value(value,schema,path)`|style_library:37、style_library:47|值校验|留|
|50–75|`load_cards(lib)`|style_library:96、静style_library:96|载入卡片|留|
|78–81|`derive(cards)`|style_library:97、style_library:113|派生索引|留|
|84–91|`encode(value)`|静style_library:351、静style_library:358|编码|留|
|94–144|`query(lib,operation,key,term,media,tag)`|compile:25、records:224|查询|留|
|147–259|`recommend(lib,media,tags,tasks,selected_id,limit)`|静style_library:355、test_style_library:22|推荐|留|
|261–290|`recommendation_outcome(result,media)`|静style_library:357、test_style_library:23|推荐状态|留|
|293–325|`extract(lib,key,phase,branch,hybrid_roles,version)`|compile:34、静style_library:347|提取规则|留|
|328–383|`main()`|静style_library:387|风格命令及索引处理|留|

### preview · [production_preview.py](https://github.com/dehuadong/novel-to-drama/blob/481121ba49162b84969bb3213a0b56012d2da56d/.agents/skills/storyboard-development/scripts/production_preview.py) · storyboard-development（3）

|行|定义与入参|调用点样本|消费结果或副作用|处置|
|---|---|---|---|---|
|7–67|`compile_preview(data)`|compile:142、静compile:142|编译预览|留|
|8–10|`compile_preview.require(ok,code,detail)`|preview:13、preview:16|预览断言|留|
|12–14|`compile_preview.body(value,field)`|preview:29、preview:49|预览正文|留|

### storyboard · [production_storyboard.py](https://github.com/dehuadong/novel-to-drama/blob/481121ba49162b84969bb3213a0b56012d2da56d/.agents/skills/storyboard-development/scripts/production_storyboard.py) · storyboard-development（9）

|行|定义与入参|调用点样本|消费结果或副作用|处置|
|---|---|---|---|---|
|13–14|`contract_result(function)`|静storyboard:101|契约包装|留|
|19–23|`_diag(code,detail,ref)`|storyboard:29、storyboard:45|分镜诊断|留|
|26–39|`_index(rows,kind,diagnostics)`|storyboard:111、storyboard:112|索引|留|
|42–49|`_refs(row,field,known,kind,diagnostics)`|storyboard:144、storyboard:149|引用|留|
|52–53|`_valid_seconds(value)`|storyboard:95、storyboard:166|秒数判定|留|
|56–60|`_timing_error(code,detail,ref,field,actual,limit)`|storyboard:75、storyboard:87|时序诊断|留|
|63–98|`_check_phase_window(phase,shots,diagnostics)`|storyboard:203、静storyboard:203|阶段时间窗|留|
|102–259|`validate(payload)`|gate_contract:252、静preview:19|分镜结构报告|留|
|262–318|`apply_events(initial_states,events)`|records:962、静production:647|应用事件得到状态|留|

### audio · [production_audio.py](https://github.com/dehuadong/novel-to-drama/blob/481121ba49162b84969bb3213a0b56012d2da56d/.agents/skills/audio-editing-design/scripts/production_audio.py) · audio-editing-design（16）

|行|定义与入参|调用点样本|消费结果或副作用|处置|
|---|---|---|---|---|
|10–11|`contract_result(function)`|静audio:140、静audio:320|契约包装|留|
|31–34|`_bridge_ref_shape(value)`|audio:72、静audio:72|桥引用形状|留|
|37–81|`bridge_structure_errors(payload)`|audio:193、package:167|声桥问题|留|
|84–85|`_diag(code,location,detail)`|audio:144、audio:148|声音诊断|留|
|88–137|`validate_cue(p)`|audio:191、package:405|音乐点校验|留|
|141–217|`validate_audio(data)`|gate_contract:252、静audio:260|音频校验|留|
|220–256|`_record_text(row)`|audio:269、静audio:269|读同版正文|留|
|259–299|`compile_audio(data)`|compile:256、静compile:256|编译声音|留|
|267–271|`compile_audio.block(title,selected,empty)`|audio:274、audio:282|声音块|留|
|302–317|`_bridge_ref_match(ref,kind,indexed_records)`|audio:338、audio:366|桥引用匹配|留|
|321–371|`validate_audio_bridges(payload,indexed_records)`|gate_contract:252、静audio:592|声桥核验|留|
|374–377|`_segment_data(row)`|audio:350、audio:472|段数据|留|
|380–392|`_audio_target(ref,kind,rows,scope)`|audio:408、audio:418|声音目标|留|
|395–401|`_handoff_error(code,location,field,actual,expected)`|audio:427、audio:435|交接错误|留|
|404–444|`_check_speech(event,rows,scope,diagnostics)`|audio:534、静audio:534|对白检查|留|
|448–600|`validate_audio_sources(payload,indexed_records,index_diagnostics)`|gate_contract:252、静compile:455|来源核验|留|

### package · [production_package.py](https://github.com/dehuadong/novel-to-drama/blob/481121ba49162b84969bb3213a0b56012d2da56d/.agents/skills/ai-production-prompt-development/scripts/production_package.py) · ai-production-prompt-development（15）

|行|定义与入参|调用点样本|消费结果或副作用|处置|
|---|---|---|---|---|
|13–14|`contract_result(function)`|静package:85、静package:287|契约包装|留|
|22–23|`_diagnostic(code,location,detail,severity)`|package:90、package:110|包诊断|留|
|26–38|`_valid_style_baseline(value)`|package:441、静package:441|风格基准|留|
|41–54|`_selector_exists(payload,selector)`|audio:576、package:457|选择器存在|留|
|61–62|`_ref_piece(ref)`|package:71、package:73|引用片段|留|
|65–67|`_boundary_ref_ok(ref)`|package:102、package:115|边界引用|留|
|70–78|`_catalog_entry_for(ref,catalog,exact)`|package:107、package:109|目录项|留|
|81–82|`_entry_kind(entry)`|package:111、package:117|类型|留|
|86–174|`validate_continuity_review(review,catalog,scope)`|gate_contract:252、静package:501|连续性审查|留|
|176–185|`registered_text(source,row,figure,extract,locate)`|compile:511、静compile:511|登记正文|留|
|188–203|`_unit_exclusion(row,unit,mapping,enabled)`|package:252、静package:252|单元排除|留|
|206–284|`registered_coverage(manifest,rows,enabled,closure)`|compile:489、静compile:489|覆盖集合|留|
|288–519|`validate_package(data)`|gate_contract:252、静compile:537|交付包验证|留|
|522–539|`compile_package(data)`|静production:501、test_n2d_package:61|编译交付包|留|
|542–567|`apply_project_index_diagnostics(validation,index_diagnostics)`|静production:448、test_n2d_package:170|项目诊断合入|留|

### video · [production_video.py](https://github.com/dehuadong/novel-to-drama/blob/481121ba49162b84969bb3213a0b56012d2da56d/.agents/skills/shot-prompt-design/scripts/production_video.py) · shot-prompt-design（66）

|行|定义与入参|调用点样本|消费结果或副作用|处置|
|---|---|---|---|---|
|67–71|`_diag(code,detail,severity,ref)`|video:95、video:110|视频诊断|留|
|74–80|`_contract_video_result(result)`|video:211、video:618|契约包装|留|
|84–87|`_integer(value,name,minimum)`|video:97、video:98|整数判断|留|
|90–105|`_interval(value,domain,name,diagnostics)`|video:265、video:274|时间区间|留|
|108–127|`_ref(value,name,diagnostics,expected_scope,allow_shared_workline)`|video:225、video:345|引用|留|
|132–134|`VideoCapacityError.__init__(self,code,detail,capacity_match)`|compile:299、video:537|异常字段|留|
|137–147|`segment_model_requirements(segment,prompt_characters)`|video:152、静video:152|段需求|留|
|150–153|`segment_capacity_match(segment,capabilities,prompt_characters)`|compile:289、video:158|段容量|留|
|156–158|`validate_model_capacity(segment,capabilities)`|test_n2d_resources:955、test_n2d_resources:1063|模型校验|留|
|161–204|`_validate_span_shot_map(segment,spans,diagnostics)`|video:407、静video:407|跨度映射|留|
|207–470|`validate_segment(payload)`|compile:288、video:534|段校验|留|
|473–527|`render_section(value,name,segment,diagnostics)`|video:550、静video:550|渲染章节|留|
|530–597|`compile_video(payload)`|compile:253、video:626|编译视频|留|
|600–603|`capacity_failure_code(status)`|video:564、静compile:304|容量失败码|留|
|606–612|`capacity_gate(capacity_match)`|compile:337、video:462|容量门禁|留|
|615–645|`validate_video(payload)`|静production:562、test_n2d_video:224|视频报告|留|
|647–875|`validate_segment_sources(payload,records,index_diagnostics)`|compile:311、静compile:311|段来源|留|
|678–732|`validate_segment_sources.resolve(ref,label,kinds,allow_shared)`|video:750、video:823|解析记录|留|
|734–746|`validate_segment_sources.propagate_index_diagnostics(row,label)`|video:760、video:825|传播索引诊断|留|
|888–889|`_p12(code,detail)`|video:1232、video:1235|段问题|留|
|892–893|`_compact(text)`|video:924、video:967|压缩空白|留|
|896–928|`_parse_slots(body,slots,aliases,code)`|video:571、video:572|解析栏位|留|
|931–953|`parse_prompt_sections(prompt)`|video:569、video:1917|提示章节|留|
|956–972|`parse_lighting_baselines(scene_body)`|video:573、video:1922|灯光基线|留|
|975–980|`_time_ms(minute,second,fraction)`|video:1121、video:1122|毫秒|留|
|983–1011|`_parse_shot_header(header)`|video:1153、静video:1153|镜头头部|留|
|1014–1034|`_protected_spans(text,protected_texts)`|video:1131、video:1281|保护区间|留|
|1037–1042|`_mask_spans(text,spans)`|video:1137、video:1281|遮罩|留|
|1045–1053|`_unprotected_positions(text,token,spans)`|video:1132、video:1133|可用位置|留|
|1056–1082|`_phase_time_windows(subject_text)`|video:1230、静video:1230|阶段时间窗|留|
|1085–1103|`_scan_time_windows(text)`|video:1069、video:2151|扫描时间窗|留|
|1106–1108|`_governing_window(windows,position)`|video:2201、静video:2201|控制窗|留|
|1111–1158|`parse_timeline_section(body,protected_texts)`|video:574、video:1923|解析时间线|留|
|1163–1178|`_speech_char_count(text)`|video:2222、静video:2222|对白计数|留|
|1181–1182|`_normalise_compare(text)`|video:1188、静video:1188|归一比较|留|
|1185–1189|`_compare_either(actual,expected)`|video:1249、video:1251|双向比较|留|
|1192–1257|`validate_timeline_mapping(timeline,shot_map,duration_ms,cameras)`|video:578、video:1931|时间线映射|留|
|1260–1265|`_continuity_anchor_names(segment)`|video:589、video:1946|连续性锚名|留|
|1268–1273|`_anchor_context(text,start,end)`|video:1289、静video:1289|锚点上下文|留|
|1276–1294|`collect_prompt_anchors(sections,protected_texts)`|video:583、video:1937|提示锚|留|
|1297–1314|`validate_feed_translation(sections,protected_texts)`|video:570、video:1919|投喂转译|留|
|1317–1352|`check_anchors_and_figures(anchors,expected_figures,name_by_figure,continuity_names)`|video:589、video:1946|图号与锚核验|留|
|1354–1360|`_split_table_row(line)`|video:1368、video:1375|表行拆分|留|
|1363–1391|`parse_wiring_table(text)`|video:1941、静video:1941|接线表|留|
|1394–1401|`_kind_cell_ok(media_type,cell)`|video:1458、静video:1446|类型格|留|
|1404–1412|`_status_cell_ok(status,cell)`|video:1463、静video:1463|状态格|留|
|1415–1483|`validate_wiring_rows(table_rows,plan_items,anchor_figures)`|video:1943、静video:1943|接线核验|留|
|1486–1501|`_code_blocks(text)`|video:1572、静video:1572|代码块|留|
|1504–1526|`_layout_ok(n,block)`|video:1588、静video:1588|版式判断|留|
|1529–1590|`validate_previs_document(text,previs_payload,segment_id,timeline,shot_map)`|video:2066、静video:2066|预演文档|留|
|1594–1602|`_ref_points_to(ref,row)`|video:1619、video:1650|目标判定|留|
|1605–1608|`_same_ref_target(left,right)`|video:1952、静video:1952|引用同指|留|
|1611–1630|`_dialogue_original_texts(segment,rows)`|video:1918、静video:1918|原台词|留|
|1633–1660|`_speaker_names_for_profile(voice_row,rows)`|video:1668、静video:1668|音色说话者|留|
|1663–1671|`_speaker_identities(rows)`|video:2116、静video:2116|说话者身份|留|
|1674–1689|`_allows_six_rate(beat)`|静video:2231、静video:2239|语速例外|留|
|1692–1717|`_speaker_at(prefix,identities)`|video:1756、video:1761|说话者定位|留|
|1720–1737|`_script_quote_spans(text)`|video:1750、静video:1750|剧本引语区间|留|
|1740–1764|`_script_dialogue_sources(script_text,identities)`|video:2117、静video:2117|对白来源|留|
|1767–1781|`_validate_dialogue_source(dialogue_sources,original,speaker_id,event_label)`|video:2126、静video:2126|对白核验|留|
|1768–1769|`_validate_dialogue_source.compact(text)`|video:1770、video:1771|文本紧凑化|留|
|1783–1796|`_expected_voice_row(payload,rows)`|video:2125、video:2177|预期音色行|留|
|1804–1859|`_validate_frame(header,config,state,workline,video,rows)`|video:1955、静video:1955|画幅|留|
|1812–1818|`_validate_frame.reject(code,field,actual,expected)`|video:1835、静video:1825|画幅拒绝|留|
|1862–2072|`validate_registered_delivery(root,config_data,state,workline,video_row,prompt,rows,script_text)`|compile:448、静compile:448|已登记交付验证|留|
|2075–2311|`_validate_sound_events(segment,rows,timeline,shot_map,script_text,prompt,segment_id)`|video:1933、静video:1933|声音事件|留|
