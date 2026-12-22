# 制作阶段执行、脚本归属与已签收版本保护设计

[工单 #937](https://github.com/dehuadong/novel-to-drama/issues/937) · [现状、逐函数台账与反例](../audits/skill-system/production-script-ownership-and-execution-review.md) · [双总控](parallel-orchestrators-and-skill-layout-design.md) · [门禁与决定权](production-gates-and-decision-rights-design.md) · [四层规范](../standards/skill-gate-method-collaboration.md)

**待实施方案。** 第一优先级是阻止用旧签收发布或消费新内容。阶段技能可直接接任务，按技能 ID 调同一套共享机制。五阶段均复用制作 CLI，不增五套命令解释器。每个阶段的专业判据随技能安装。只装一个阶段包不保证能启动项目功能。

## 1　签收到底覆盖什么

### 1.1 独立凭据

由 storyboard-director 持有一个共享签收服务。选择项目目录外、由受控发布身份写入的只追加存储。项目只保存签收 ID 和代次，不能提交一份新清单来替换权威记录。发布服务根据项目注册身份查权威位置，禁止从候选配置、请求参数、临时路径或事后发现的同名文件选择信任来源。生产部署必须把普通编辑者与批准记录写者分开。单机同权限副本可供诊断，不满足独立验证要求。

|凭据字段组|必须保存及比较的事实|
|---|---|
|身份与历史|模式版本、唯一 acceptance_id、前驱 ID、单调代次、签收时间、项目 ID、工作线、阶段、阶段修订和获准范围。范围保留单元、场、镜、段、记录及适用的选择器，区分明确全量、空集和未知。|
|签收对象|产物 ID、类型、归属、相对路径、revision、正文原始字节 SHA-256、配对 JSON 原始字节 SHA-256、记录 ID、类型、定位标题与块号、定位正文摘要、记录内容摘要。保存可恢复的原版文件和清单。|
|来源与依赖|获准剧本范围、修订和摘要，实际命中的风格、模板、模型规则版本，资产、图号状态与目标、入口状态、声画来源、引用边类型、选择范围、上游凭据及版本。记入生成结果真正使用的条件分支和明确排除依据。|
|决定|实际决定 ID、来源、主体、键、作用域、修订、规范值摘要、顺序、撤回或替代关系，签收授权及可核实来源。工作区自填 source=user 不能自行获得受控写权。|
|结论|阶段双状态、必检表版本、检查覆盖、未适用理由、同版专业判断证据、用户签收决定、原任务定位及事务 ID。缺失项不能写成通过。|

字节摘要用于保护文件。记录比较用严格 JSON，拒绝重复键和非有限数，规范化键序，保留数组顺序、空值差异与原文。清单按完整身份稳定排序，排除自身指针和运行时间等非内容字段。校验路径限定在授权根内，拒绝越界、链接替换及多义身份。存储同时维护最新有效代次、吊销和前驱，不能靠回填旧状态复活过期凭据。

**影响范围。** 用旧签收图与候选图的并集计算反向依赖，合并显式产物依赖、记录引用、范围交集、共享许可、决定和实际投喂引用。删边也要命中旧使用者。判断记录是否变化须同时看位置、正文、配对及来源。一个文件内仅追加获准的审查章节时，仍要求新文件代次和受控追加证据，证明旧前缀、旧记录、定位及依赖未变才能保留原记录资格。不能证明分离时冻结该文件受影响范围。缺边或未知范围标未验证，不按无依赖处理。无共享边且已证明不相交的其他工作线或单元不得改状态、重签或改字节。阶段汇总显示有待复核项，不能伪造全阶段通过。

### 1.2 转换和决定

|操作|必要条件|持久结果|
|---|---|---|
|首次签收|从锁内实际登记重新取证。所有适用硬检查通过，上游同版有效，专业判断齐备，用户授权精确匹配。|生成不可变凭据和已签收快照后，激活同一代次的项目状态。|
|同版重读、重复请求|项目、范围、代次、正文、记录、依赖、决定均一致。相同事务 ID 与相同内容才可重放。|只读或返回原结果，不重复签收。|
|已签收内容变化|即便阶段对象相等、只改 JSON、只升版本、移动定位、删引用或同步全部摘要，也须比较独立凭据。|未经重开拒绝发布，已发生的外部修改标失配，阻止作为有效输入。允许另存隔离候选。|
|重开|沿用新 ID 的 reopen_阶段、source=user、完整 phase/from/to。另绑定旧 acceptance_id、代次、明确工作线、签收修订、对象范围和变更意图，查最新决定及撤回。|原凭据保留历史。目标转在制，关联消费者暂停有效资格并记录原因和恢复点。系统可以判旧证据失效，无权替用户重开其他冻结内容。|
|合法升版|重开已生效，再对候选升版，逐项核改动范围、受影响者和同版实际输入。变内容不得沿用旧修订，空升版也不得沿用原授权。|写入在制新版本，原版可追溯。修复、重新验收和新决定齐全才签新代次。禁止同一请求跳过重开直接 accepted → accepted。|
|撤权与恢复|按作用域、修订和时间取最新有效决定。撤回、冲突、过期、重用旧决定阻断相关写入及使用。|允许按访问权限只读诊断。恢复授权后按原定位重查，签收失效者需新签。不得因撤回失效又回退到较早的同意。|
|旧项目、缺凭据、凭据库不可读|保留旧文件和标志，派生状态 UNVERIFIED。可找回受信任的旧快照逐项核对。|无证明时只能重新复核并请用户确认具体版本后补签。禁止首次打开时以现稿自动补基线。|

前置音色是 P12 的具体输入，可在 P13 整体签收前依现有授权消费同版记录。记录身份及实际使用边仍须冻结。避免把 P13 整体签收强加为 P12 的前置条件而制造循环。正式阶段放行继续复核所有启用的必需上游。局部分析只报告实际检查范围。

### 1.3 两条写入路径和故障恢复

**受控发布。** 统一服务提供以下内部接口，其名称是设计约定。所有状态写口、暂存发布、布局迁移、交接、恢复、横向任务及旧 state 入口都必须经过相同守卫。纯读函数不得偷偷修复登记。

1. `capture(scope, snapshot)` 从可信配置和实际配对文件构造清单。`verify(scope, expected_generation, purpose)` 核对独立凭据、实物、来源、决定和影响。已失配先隔离，不能用候选覆盖证据。
2. `plan_change(before, candidate, decisions)` 返回新增、删除、修订、改源及受影响对象，保留原任务、定位、工作线和未完成边界。预演只返回差异与拒绝依据。不得写权威记录、正式文件或消费授权。
3. `commit_change(plan, expected_generation, transaction_id)` 在同一项目锁内重读原代次、决定和源摘要，检查旧代次未被其他请求替换。将候选复制到独立同卷目录，按真实最终路径语义校验，拒绝暂存覆盖源和越界路径。先将不可变新快照与待提交凭据持久化，再复验候选和已签收依赖。
4. 以受控存储中当前代次的条件更新为唯一提交点。切换期间读者必须校验工作区与当前代次一致，否则等待或返回未验证。保留原目录备份，先完成工作区交换和重读，再激活新代次。激活前失败恢复旧目录，废弃待提交项。激活后若客户端丢失响应，按事务 ID 查提交结果，禁止再次写入。进程中断时用持久事务日志与权威指针恢复对应快照，再开放读取。无法确定时两个版本均隔离，禁止猜测。
5. `verify(..., purpose=consume)` 重新打开生效代次，核对原图、原场、原句、原段和实际受影响者。读取与导出使用同一已验证快照，提交输出前复核代次及来源守卫。已激活后发现损坏，冻结消费，用原快照走有证据的恢复事务，保留失败代次。未经新授权不得将历史签收当作新批准。

**外部改写。** 没有运行的脚本无法拦截编辑器。授权文件系统权限和受控发布身份限制直接写入。总控与直接阶段在打开正式对象、取上游、修订前、编译导出、发布前后、签收和恢复时都重新验证。只有当前项目内的摘要时，完整同步改写无法可靠识别。独立存储也被同一身份任意修改、历史被回滚或读取方完全绕过验证时仍有风险。不得宣称能阻止任意外部写入。离线只做许可范围内的分析和候选，联网后从原定位重新取证。

## 2　脚本归属和执行接口

### 2.1 单一实现

共享模块均位于 `<SKILLS_DIR>/storyboard-director/scripts/`。production.py 保持命令兼容、参数解析和输出。production_runtime.py 按技能名验证安装根、声明和依赖。production_resources.py 只处理注册、装配、共享能力证据和模型解析。production_project.py、production_provenance.py 解析项目、来源和依赖。production_decisions.py 认定有效决定。production_state.py、production_records.py、production_migration.py、production_recovery.py 共用新 production_acceptance.py 的签收服务。production_gate_contract.py 负责诊断结构。production_compile.py、production_validation.py 只留共享流程、适配及汇总。

阶段脚本路径为下表技能自己的 scripts/。仅在存在清晰职责时拆文件，首轮复用现有文件。阶段接受 `context、snapshot、selection`，提供按需的 `validate_record、validate_delivery、compile_registered_payload`。返回领域结果、输入版本、实际引用、诊断和未跑项。不自行选工作线、扫描项目、改状态或判用户授权。共享层只传只读快照、已解析引用和必要的受限读取接口。

|责任技能及目标文件|独占判据与调用时点|专业判断及回传|
|---|---|---|
|visual-asset-prompt-design / production_templates.py、style_library.py|登记时核资产类型、模板、图号、身份、白模与派生。编译时检查实际投喂块及正文引用。验收时覆盖全部应交目标和历史号。|按图号、机器 ID、用途、来源和版本回传。人工辨别身份、风格、空间一致性。风格索引维护保留本地 CLI。|
|storyboard-development / production_storyboard.py、production_preview.py|登记时查画格、场次、事件和持有状态，候选时查时序与预演，签收时查覆盖及附件决定的适用性。|返回场镜、事件和前后态。导演整合横向意见。是否交附件按用户决定。|
|shot-prompt-design / production_video.py|装配同版段、声音和参考，校七主栏与扩展栏、8/4 风格表演、逐镜时码、对白、灯光、入口白模、预演、接线和容量。|返回段、镜、秒区间和实际消费边。Agent 判叙事和可执行性。模型沿用有效配置，不额外要求用户选模型。|
|audio-editing-design / production_audio.py|前置角色声音、逐句、环境音乐、剪辑声桥核同版正文与生成或后期归属。|返回角色、句 ID、段及两端。校听感与演法，不代替视频生成。|
|ai-production-prompt-development / production_package.py|核单元交付清单、有效排除、覆盖、连续性、冲突与复核文件。|列缺项和未核项，交付用户裁定。不可用打包成功代替签收。|

专业判断留在各自方法资源。脚本只判可机械验证的事实。阶段 SKILL.md 负责说明触发条件、必读资源、参数、判断、失败回源和返回定位。总控 references/production-cli.md 是共享命令正本。项目根 scripts/ 只做开发验证。两个总控保持隔离，不读取另一总控的状态、配置和任务注册。

### 2.2 直接进入和总控分发共用的步骤

1. 从用户请求定位技能名与完整任务锚点，绑定项目、工作线、范围、原任务和当前版本。只请求方法可离线。项目操作必须读真实配置、状态和有效决定。无权限只做获准的只读诊断。无法核验访问权时不得继续读受限内容。
2. 在装载前解析命令。维护命令到模块、模块到依赖的显式表，按闭包装入，识别循环、身份不符和缺模块。P10 单取不得因 P13 缺失失败。正式操作按实际所需的全部阶段和适用门禁计算依赖，不能捕获导入异常后把缺项跳成 PASS。缺总控本身由阶段入口直接报告未执行。
3. task 返回必读资源、有条件选中项和原因。按 ID、锚点、修订、长度及正文摘要核完整性。截断时按同 ID 同版 resource 重取并比对，版本已变则废弃旧装配重新开始。区分已取回与已完成专业阅读。
4. 查询上游、读取同版实物、改前计算影响。缺源先暂停，保存原任务、范围、记录、定位和版本。只缺消费引用而源有效时本地修，源确有问题才回责任技能，改变已定内容或受保护范围须用户决定。
5. 候选在项目外编译与专业复核。发布前重算签收差异和授权，逐阶段验收，预演通过才可按授权应用。发布后从正式目录重读。签收是独立决定。补齐后恢复原任务，重新核验受影响者，不能只看补件成功。

横向任务用完整任务 ID 经同一 task 装配。需要保存进度时用 update-state --horizontal-action 的 start、checkpoint、pause、repair、resume、complete，回传原实例及父定位。横向无独立签收入口。只读咨询不强建任务状态。三个动作包不在本次专业治理范围。

### 2.3 兼容命令示例

以下为既有语法，表示未来应覆盖的调用面。示例不授予写权。B 指向 `<SKILLS_DIR>/storyboard-director/scripts/production.py`。C 为项目配置，W 为工作线。CTX 是按相应任务定义分别准备的 JSON 文件目录。A、R 必须替换为本次类型的真实登记产物与记录。安装在 Git 工作树之外时按当前约定显式设置 N2D_REPOSITORY_ROOT。

```sh
python "$B" state --config "$C"
python "$B" project context --config "$C" --workline "$W"
python "$B" task "$TASK" --config "$C" --workline "$W" --context "$CTX/$TASK.json"
python "$B" resource "$RESOURCE_ID"
python "$B" project query --config "$C" --workline "$W" --kind "$RECORD_KIND" --id "$R"
python "$B" project affected --config "$C" --workline "$W" --input "$CHANGE"
python "$B" compile "$KIND" --config "$C" --workline "$W" --artifact "$A" --record "$R"
python "$B" check --config "$C" --workline "$W" --phase "$PHASE"
```

|直接任务示例 TASK|PHASE / KIND / RECORD_KIND|适用补查及失败返回|
|---|---|---|
|visual-asset-prompt-design 的 N2D-P10-T03|P10 / image / image_target|template 按模板 ID，style 按已选风格，回图号和目标。|
|storyboard-development 的 N2D-P11-T04|P11 / storyboard / storyboard|storyboard validate --input 读结构候选，选择附件时另以 preview 查 panel，回场、镜或画格。|
|shot-prompt-design 的 N2D-P12-T03|P12 / video / generation_segment|video-check 使用同一配置、工作线、产物和记录，回原 SEG。|
|audio-editing-design 的 N2D-P13-T02|P13 / audio / utterance|前置声音选 voice_profile，声桥回两个端点。|
|ai-production-prompt-development 的 N2D-P14-T05|P14 / package / delivery_manifest|对照 review 与交付决定，回原单元及清单。|

CHANGE 至少含 artifact_id、revision、sha256，针对记录还要给 record_id 和包含 project、workline 的 scope。项目输入不混用离线 --decisions。N 为候选状态文件，D 为项目外暂存目录。以下第二条、第三条分别要求独立的发布和签收条件。不得按示例顺序无条件连跑。

```sh
python "$B" update-state --config "$C" --input "$N" --staging-dir "$D"
python "$B" update-state --config "$C" --input "$N" --staging-dir "$D" --apply
python "$B" update-state --config "$C" --input "$ACCEPTANCE_STATE" --apply
```

保留普通 update-state 不得直接换产物的限制。状态入口与统一入口必须复用相同守卫，不能由 --complete-spec、recover、迁移或横向请求绕过。project handoff、resume 是现有特定回源写口，需验证授权和真实上游完成证据，不能把布尔参数当证明。其他阶段未有同等恢复命令时保存只读返回定位，不虚构已切换状态。

### 2.4 返回协议

保留现有操作名、旧字段和退出码含义，新增字段向后兼容，旧客户端不能提供必要凭据时只开放诊断。CLI、库和直接阶段都交回 operation、scope、input_versions、status、result、coverage、diagnostics。新增用途 purpose、实际执行项、未跑项及原因、影响列表、代次和签收资格。未跑不填零通过。每项诊断沿用 gate_id、code、field、actual、limit、reason、requirement_source、responsible_owner、required_method，带上工作线、版本、对象、复验位置。不得捏造未知值。

- 0 只表示该命令在所报范围成功。必须单独区分方法、局部候选、可发布、已签收和可消费。只读或离线结果不得授予后两者。
- 1 表示参数、依赖、输入冲突或明确拒绝。2 表示合法请求尚缺决定或证据。写口维持既有失败码，诊断内仍须区分未验证和不合格。无响应、非 JSON、进程中断、未识别版本都视为未完成。
- 必需检查必须逐项有证据。未触发的条件分支须给出依据并排除在适用分母之外。上游阻断时下游未跑项独列，禁止把上游错误重复计作下游独立拒绝。

[参考研究](../research/manju-laoli-stage-execution-and-state-checks.md) 中采用阶段明确触发检查、共享复用及回到原任务的做法。拒绝复制目录布局和固定相对路径，以已登记技能 ID 解析。拒绝把当前台账、成功退出或防覆盖导出当成签收历史，改用独立凭据和每次消费复验。

## 3　实施顺序与退出条件

以下均未授权实施。每行独立工单、白名单、测试和 PR。开始前按最新主线核对调用方，补齐 #888 的十项工单信息。先完成 01–03，才允许用受保护的正式写入路径。其间不得声称只改一处就覆盖外部写入。后续每次抽取先以原样例比较诊断、顺序、引用、输出字节与副作用，再移除旧判据。改变既有判定须列独立差异样本。

下表总控模块名对应 storyboard-director/scripts/production_名称.py，入口为 production.py，领域文件依 `2.1，模式和运行登记在总控 references/。测试名对应 tests/test_名称.py。每批均保留旧命令，受保护操作缺证据时拒绝，不能降级为旧通路。

|批次与前置|文件与接口边界|专项测试及本批退出条件|
|---|---|---|
|01 已签收升版止损，先行|state、records、validation、project、新 acceptance。普通与暂存写入口共用 plan_change，先比锁内旧实物和候选、重开决定与影响。|production_acceptance_gates_728、n2d_configured_validation、p10_p12_artifact_routing_acceptance。五种 r2 未重开全拒，原目录不变。无决定、错线、撤回、复用均拒。合法重开再升版成功。仅能证明受控路径。|
|02 独立凭据，依赖 01|acceptance、state、records、decisions、production-state.schema.json、p0-production-contract.md。实现 capture、权威代次、事务提交和旧版补签。|新增 production_acceptance_snapshot，配合 production_acceptance_gates_728。验证无库、旧项目、伪造指针、冻结后改决定、并发、交换前后断点、重复提交。原版可取，未授权无法补签。|
|03 消费与旁路，依赖 02|入口、acceptance、compile、project、validation、state、migration、recovery。统一 verify，覆盖读、导出、所有附加写口、恢复。|production_runtime、production_layout_v2、n2d_registration_sharing、新增 production_acceptance_consumption。正文、部分同步、全同步、回填旧代次均不能正式消费。两线共享与不共享、同文件追加、原段重取通过。|
|04 装载和直接任务，依赖 03|入口、runtime、resources、gate_contract、production-cli.md、总控及五阶段 SKILL.md。按命令加载，声明直接进入与缺依赖返回。|n2d_cli、n2d_resources、production_runtime_reference、production_natural_routing_contract。53 任务逐项比对。异根安装、缺无关库、缺核心、漏参数、正文截断重取、空台账有明确结果，旧状态入口无旁路。|
|05 P10 生图引用与同号错名，依赖 04|templates、compile、validation、records。按图号、目标、身份、用途和版次核投喂实际引用，登记消费边。|prompt_references、p10_p12_artifact_routing_acceptance。两种 99 和同号错名均拒。引语、铭文、管理文字不机械误判为素材，歧义标待核。计划图与纯文均保留。|
|06 P10 历史、白模及资产判据归位，依赖 05|templates、style_library、records、compile、validation、入口。抽出图号历史、资产分型、母版、风格、派生与白模判据，共享侧守身份与追加。|n2d_assets、n2d_templates、p10_white_layout、p10_p12_artifact_routing_acceptance。区分未消费活动图、已退役历史与仍被引用的旧号。禁止复用或静默删除，原图、原段复验。|
|07 P11 事件与画格，依赖 06|storyboard、preview、project、records、validation、compile、入口。画格和分镜专业回包。空持有者须有明确“无人持有”及落点证据，未知空值不得推定为桌面。|n2d_storyboard、p11_panel_delivery_files、p11_storyboard_delivery_decision、p12_deliverable_contract。拿起、放下、双人交接、未知前态、错误顺序和段首过期分别验证，失败不部分应用。|
|08 P12 视频，依赖 07|video、compile、records、validation、入口。移段与接线判据，保持模型解析和授权共享。|n2d_video、n2d_p12_integration、p12_deliverable_contract。核同版配音前置、图号、纯文、容量、时码、风格、预演和回源。上游有效时注入仅 P12 错误，必须在本阶段拒绝。|
|09 P13 声音，依赖 08|audio、compile、records、validation、入口。分离前置声音与正式交付，保留项目根只读传入。|n2d_audio、n2d_sound_records、production_acceptance_gates_728。构造可签 P13，错台词、错线、声桥断端和过期正文各自拒绝。修复同句并复验原视频。|
|10 P14 交付，依赖 09|package、compile、records、validation、入口。清单、连续性和交付审查归位。|n2d_package、p11_p14_continuity_b、production_acceptance_gates_728。有效上游下完成正式签收，缺单元、旧引用、缺审查、撤回交付决定各自拒绝。|
|11 契约和全链复验，依赖 10|mechanical-gate-contract.json、[开发登记](production-gate-registry-728.json)、gate_contract、production-phase-validation.md、production-cli.md。核对逐项来源、方法、责任与真实判定强度。|production_gate_registry_728、production_runtime、p11_specialist_integration、全量。跨入口和全链反例一致才更新能力声明。仍无正例不得将 partial 改 hard。|

### 放行和回退

每批都记录实际命令、输入修订、成功覆盖、第一拒绝点、未触达项、前后文件摘要和恢复输出。必须验证同版正常、仅改正文、只改配对、全部摘要同步、撤权、重开、合法重签、无关项隔离。上游失败的样本不能算下游通过，须另用签收有效的上游触达本阶段。按改动范围跑专项、全量、结构、引用、隔离、风格和真实 CI。执行者只作机械判定与专业建议，范围变更、冻结重开和最终接受由用户裁定。

代码回退只撤对应 PR，恢复同一接口的上一实现，保留所有历史凭据和用户决定。旧实现不识别新凭据时停用正式发布与消费，保留只读诊断，禁止静默丢弃新字段或解除保护。项目恢复依据最后一个可证代次，逐个复核受影响对象再恢复原任务。本设计与审查自身回退只撤两份新增文档。P10 第九批、#887、#822 仍暂缓，前八批不抵整包复验。
