# P10—P14 制作提示词阶段与验收索引

本文件仅属于 storyboard-director。

| 阶段 | 责任技能 | 入口 | 任务范围 | 核心退出条件 |
|---|---|---|---|---|
| P10 | visual-asset-prompt-design | N2D-ENTRY-P10 | N2D-P10-T01—T05 | 资产覆盖剧本，身份/造型/空间一致，内容审查及用户验收 |
| P11 | storyboard-development | N2D-ENTRY-P11 | N2D-P11-T01—N2D-P11-T05 | 逐镜覆盖、导演节拍、空间/表演/摄影/动作连续性及专业审查 |
| P12 | shot-prompt-design | N2D-ENTRY-P12 | N2D-P12-T01—T05 | 生成段/时间轴/素材接线可解析、动态可执行 |
| P13 | audio-editing-design | N2D-ENTRY-P13 | N2D-P13-T01—T04 | 配音、音效、音乐、剪辑声桥与声画预算覆盖 |
| P14 | ai-production-prompt-development | N2D-ENTRY-P14 | N2D-P14-T01—T05 | 覆盖、连续性、引用展开、冲突审查和最终交付验收 |

## P11 八个横向专业技能
- acting-performance-design：人物可见表演及动作反应。
- cinematography-design：机位、构图、光学和运镜。
- scene-blocking-design：空间拓扑、站位、路径、轴线及群像。
- editing-and-transition-design：镜间关系、切点、转场及节奏。
- realistic-combat-design：写实动作因果、接触与反馈。
- martial-combat-design：武侠动作、武器招式与节奏。
- fantasy-combat-design：术法机制、特效反馈和规则连续性。
- director-narrative-design：导演剧本解读、叙事视角、观众信息与悬念、戏剧行动/节拍、观众情绪/张力、叙事时空、视觉修辞、类型媒介策略及 VO/OS 叙事功能。

八个专业包均属于 横向专业能力，不构成额外阶段。`visual-asset-prompt-design`输入为用户明确授权的可读剧本文件、修订/版本及范围。`ai-production-prompt-development`负责制作域总审，不覆盖上游专业事实源；发现源设计错误时回到对应阶段技能修正，再复核实际受影响的下游。


## N2D-P11-HORIZONTAL-CALL-CONTRACT｜P11横向调用契约

八个专业入口归属同一阶段 N2D-P11。完整技能名、入口和任务对照见 `references/p11-horizontal-routing.md#N2D-P11-HORIZONTAL-ROUTING`。直接请求从选定专业入口执行；纵向五任务的前置关系只约束整场任务，不追加到专业任务。DIR 是导演叙事专业责任方，不取代 `storyboard-development` 的整场协调与最终取舍；局部请求直接进入 DIR 对应任务，不重跑五项纵向任务。不得把专业调用登记为新的阶段或冒充整场验收。

1. 核对工作线、正式剧本与授权、场镜范围、当前产物版本和相关资产。记录发起任务、未完成位置、原验收判据及引用关系。新设计无既有镜号时以剧本定位，禁止虚构版本。
2. 读取目标技能入口、完整任务及装配说明。按 `task-definitions.json` 的完整任务ID核对实际条件键和取值，依据正文逐项判定。仅对确认不适用的可选条件省略或传假；未知不得当作假。条件同时成立时合并，出现新事实立即补读。通过 `resource-registry.json` 和既有提取器解析依赖、完整章节及模板。不得把一个包的条件名原样套给另一个包。
3. 例如“听者反应”在表演任务核对 `dialogue_or_listening`；“只看焦点”在摄影任务核对 `optics_and_focus`；“远程护罩反馈”在玄幻任务核对 `protective_feedback`，不因反馈自动开启 `close_action`。共享资源只提供依据。确需另一专业作出决定时，另选该包任务及本次权限，禁止借读取依赖扩大授权。
4. 纯诊断与审查（T02 `diagnosis` 模式、T03 `review` 模式）只交证据、影响及建议，并登记独立 `professional_review` artifact；T02以 `revision` 模式执行授权修订时不登记为独立诊断证据。涉及动态状态同时读取`storyboard-development/references/world-state-contract.md#N2D-P11-WORLD-STATE-CONTRACT`、`storyboard-development/references/storyboard-and-state-templates.md#N2D-P11-TPL-STATE`及实际状态源。只改获准的责任源，状态由其责任方确认。剧情或冻结设定冲突先交用户裁定。
5. 例如`shot-prompt-design`发现人物跨镜无因换位，先区分原站位、镜头投影或编译引用错误。原站位问题调用 `N2D-P11-BLOCK-T02`，投影问题调用 `N2D-P11-CAM-T02`，仅编译错误留在`shot-prompt-design`。获准修复后按版本与 `project affected` 核对影响，只更新受影响引用，按原判据复验后恢复原任务及原位置。未修复时保留阻塞原因，不宣称已恢复。

### 横向条件资源的统一触发

八个专业包的 T01/T02/T03 均必读本文件的 ``storyboard-director/references/production-workflow-anchors.md#N2D-P11-HORIZONTAL-CALL-CONTRACT`` 锚点，使用同一实例、授权、暂停/恢复及完成契约。以下条件分别表达不同的资源需求，不得互相代替：

- `cross_professional_review=true`：实际发生跨专业转交，或任何授权修订、影响分析、复验需要共享协作契约时，设为true并装配完整 `storyboard-development/references/professional-review-contract.md#N2D-P11-PROFESSIONAL-REVIEW-CONTRACT`（资源ID `n2d-p11-professional-review-contract`）；单专业只读诊断/审查本身不自动触发。
- `upstream_recovery=true`：跨阶段/跨任务回退并恢复原任务时，装配完整 `storyboard-development/references/professional-review-contract.md#N2D-P11-PROFESSIONAL-REVIEW-CONTRACT`；本文件的横向调用契约已是所有八包任务的基础必读资源，不再重复装配整份 `workflow-anchors`。
- T02 `diagnosis` / T03 `review`：装配 `n2d-p11-professional-review-evidence` 并登记独立证据；T02 `revision` 模式不登记为只读诊断证据。

### DIR 跨阶段回退与原任务恢复

`shot-prompt-design`/`audio-editing-design`/`ai-production-prompt-development` 或其他阶段发现导演叙事事实问题时，按实际问题对象直接调用 `director-narrative-design` 的 `N2D-P11-DIR-T02`（只读诊断/经明确授权修订）或 `N2D-P11-DIR-T03`（独立审查）；不得为了调用 DIR 重跑 `storyboard-development` 五项纵向任务。沿用本节现有实例与恢复契约，保留实际发起任务、工作线、原文件及场/节拍/镜精确定位、已完成边界、剧本消费版本、未决问题和恢复条件。纯诊断/审查不写回；只有用户明确授权才修订叙事责任源。修订后核对实际受影响依赖及原验收判据，复验通过后恢复原任务与原位置。不得新增状态字段、第二套台账或改变 `shot-prompt-design` 摄影专项 handoff/resume。

### 当前横向执行实例与恢复

直接横向任务和整场协调调用使用同一制作状态契约。装配资源前确认任务与工作线；开始专业执行前用现有 update-state 的横向动作登记本次实例（命令与字段见 [制作 CLI](production-cli.md)）。不追加旧 task-log，不为未启动的任务预置状态。记录实例ID、实际任务ID、授权模式、对象位置、正式剧本及消费版本、任务定义版本、条件、已完成边界和返回条件。调用目标专业技能执行，不能把机械登记当成专业执行。

#### P11-FIRST-ENTRY-EXECUTION｜单场受限设计

仅 first_entry 允许在同一父恢复位置串行执行专业设计。required_tasks 按完整任务 ID 给 context 与 reason。按原剧本、双地标、实际动作和对白决定每项触发，写明采用与排除的依据。至少场面调度与入口摄影，具名行为加表演，跨段加剪辑，揭示顺序影响叙事时加导演叙事，写实、武打、术法按各自动作事实并列。不得关闭客观触发。下列动作均用 update-state --horizontal-action 和 --input，先预检再 --apply。每次带 recovery_id、workline、unit、scene_id、instance_id。

1. start 在执行前登记。沿用设计实例身份、权限、源版本和上下文，locator 取预检给出的本场原文范围，source_refs 只列已核静态登记。依本专业实际装配逐栏作判断，不以调用者条件替代。checkpoint、pause 保留 completed_boundary，暂停另给 question。recover 对照 first_entry、horizontal_context、entry_check。已解决原问题才 resume 并给 resolved=true。
2. checkpoint 加 submit_for_review=true，给 decision 写取舍和输入影响，field 指向拟落入镜行的具体文字，dependencies 列已提交的前置任务 ID。释放活动位置，结论仍待核。未暂存前可按原实例 resume 重做并重交受影响项。全部集齐才由导演写唯一受限稿，按场稿模板映射到实物。切换实例与暂存分开执行。
3. 暂存后按实例 resume，给当前 record_sha256。独立从镜前状态重演接触、视线、机位、揭示顺序、段界与后继。证据成立才 complete，附同版 record_sha256、场稿 evidence、judgment、reviewed=true 与 impact_reviewed=true。逐条核位置和理由，不要求专业语言逐字重复。个人复验不能替代独立复读。
4. 不成立即 pause。repair 的 repair 对象给同专业修订任务、同场定位、授权 revision_authorized=true 与修前场稿引用。仅此子实例可升版本场稿。按 project affected 查修前版本，complete 附修后同一身份的版本证据、affected 影响说明和 affected_records 实际记录 ID。回父项仍暂停。复验影响后给 resolved、reviewed 和 impact_reviewed 恢复。所有旧核验失效，逐项按新摘要再读；不得再嵌套或由修订者自行签收。
5. 仅已发布稿的原落栏失效时，受权修订子实例在 checkpoint 同给修前 record_sha256 与 mapping_revision。后者只给 mapping_sha256（修前本专业完整 entry_methods 项按 json.dumps 排序键、ensure_ascii=False、默认分隔符、UTF-8 的 SHA-256）、shot、phase、event、event_id、column、field、reason 和 impact。照场稿模板逐一回读，说明为何移位、哪些接触、镜段与后继须复演。重提以当前原稿为准，覆盖该实例前提议。沿用原定位则省略。禁止换结论、源版、授权、定义或其他专业项。
6. 多项失效按依赖先后，各自 checkpoint 同给 defer_publication=true 暂挂，交回总控，再按第 3、4 步启动下一专业。最后一项不暂挂。重提时用子实例号和修前 record_sha256 单独 resume，前项改后仍按原序暂挂，后项复核后由末项发布。以当前受管状态作 update-state 输入，仅换同场配对登记，镜行 professional_refs 已引用改句时同步其摘引，--staging-dir 同次暂存所有获准定位与新稿。不编辑 open_questions。失败复看原稿，摘要失配整批重核，触发或版本变化回原交接重新核定。发布即废弃全场旧核验。先核当前子项及暂停父项，再依次处理自动恢复的暂挂子项与各自父项。查 revision_history 的旧定位、差异及影响，逐项复演视线、手物、接触、受力、出口。改述同证可采信，旧句被否定、主体错置或看不见须退修。不得把可定位当作签收。

- 当前只有一个活动实例；从纵向或下游任务进入时保留发起任务及精确位置。普通暂停保留未决问题和完成边界；等待决定保持 blocked，跨会话 recover 读取本实例，不重跑整场。
- 只读诊断、独立审查不得改责任源；授权返修才允许修改明确的 `storyboard-development` 责任源。被阻塞的专业任务可启动一次独立返修，保留原实例位置；返修完成后恢复原实例为 blocked，确认影响、原判据与更新版本后才 resume。禁止嵌套返修或静默覆盖活动实例。
- 完成必须有真实已登记的产物/审查证据与专业复验确认；只读任务以独立既有审查交付留证，不改被审对象。源修订必须更新实际版本并审阅 affected，不能把版本变化或机械成功当内容验收。完成后清理该在途上下文并返回发起任务位置，不推动 `storyboard-development` 阶段 accepted。
- 既有 `shot-prompt-design` 摄影 handoff/resume 使用其原专项上下文，不另建一般横向实例；两个恢复上下文不能同时存在。不得通过普通整状态替换绕过两类恢复保护。


横向专业任务中，T02 `diagnosis` 模式的独立只读诊断与 T03 `review` 模式的专业审查须在既有 `storyboard-development` 输出路径登记独立 `professional_review` artifact（phase_anchor=`N2D-P11`），每工作线每场使用 reviews/SC000001.md 及独立 JSON 对，同一文件按 instance_id 保存各次正式审查记录。T02 `revision` 模式执行获授权修订时，不登记为独立诊断证据。记录包含 id、kind、instance_id、task_id、definition_version、mode、range、locator、script_revision、script_sha256、source_refs（artifact_id/revision/sha256）、findings（每项 locator/criterion/evidence/finding/responsibility，可空列表）、conclusion。项目及工作线由登记提供。使用 `project query --kind professional_review` 查询；完成时提交该证据 artifact 的版本及哈希，必须匹配当前任务及源稿。不得写回被审对象、建立生产构建依赖或将专业结论等同阶段验收。历史证据保留，不阻塞生产索引。
