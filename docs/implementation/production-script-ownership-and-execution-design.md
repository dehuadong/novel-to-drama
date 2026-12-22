# 制作阶段执行、脚本归属与已签收版本保护设计

[方案修订 #946](https://github.com/dehuadong/novel-to-drama/issues/946) · [原审查 #937](https://github.com/dehuadong/novel-to-drama/issues/937) · [逐函数审查与反例](../audits/skill-system/production-script-ownership-and-execution-review.md) · [参考研究](../research/manju-laoli-stage-execution-and-state-checks.md) · [门禁与决定权](production-gates-and-decision-rights-design.md) · [双总控](parallel-orchestrators-and-skill-layout-design.md) · [四层规范](../standards/skill-gate-method-collaboration.md)

**设计提案，待审阅。** 用户直接说“修改这个人物的发饰”或“重取这一段视频提示词”，对应技能就能找到输入、执行检查、说明失败原因并返回原任务。共享检查由制作总控提供，直接进入阶段不必先启动总控 Agent。下文描述目标行为，现有命令与待实现能力分开验收。

## 1　签收到底覆盖什么

### 1.1 从研究中采用什么

|[参考研究](../research/manju-laoli-stage-execution-and-state-checks.md) 中的事实|本仓落点与取舍|
|---|---|
|§2 子技能主动查资产、核上游稿，质检回到专业责任方|各阶段的 SKILL.md 逐任务声明何时读哪份登记、调用哪个检查、失败交给谁、回到哪里。先落实这些触发点。|
|§3 直接调用和统一分发可能传入不同材料|两条路径调用相同专业函数，比较实际读取的记录、版本和检查项。未传入上游时不能宣称做过对照。|
|§4 用户决定、内容台账、文件防覆盖各有不同用途|决定沿用 decisions，当前登记沿用 production-state.json，签收时单独留原版。导出保护只约束该次写入。|
|§5 部分阶段依赖总控，独立进入也需要共享脚本|按技能 ID 定位。项目定位和版本核验由总控维护，专业脚本随各阶段安装。只装子技能时报告缺少的能力。|

参考仓库的静态证据不能证明存在独立发布账户或系统凭据库。本仓新增的本地签收历史解决误覆盖、误用旧版、同步修改当前摘要和原版找回。默认在 Windows、macOS、Linux 普通本地账户运行，不要求管理员注册、专用账户、系统目录、外部批准文件、常驻服务或第二套审批流程。

**保护边界。** 项目编辑者有权改写全部历史时，本地记录无法证明历史从未被替换。整个项目连同历史一起回拨也无法仅凭项目自身识别。普通文件写入不会主动触发脚本；下一次受控读取或写入必须复验。需要对抗同权限蓄意篡改的项目应另行评估独立存储，不把这项部署要求施加给日常制作。

### 1.2 项目内保留原版

只在首次获准签收时建立历史。使用现有制作根，随项目复制和备份。用户无需编辑历史文件。

|位置|唯一职责|
|---|---|
|`production-project.json`、`production-state.json`|沿用配置、当前产物、阶段双状态、工作线、决定和原任务定位。open_questions 不存历史，现有用户确认只记录一次。|
|`.acceptance/index.json`|按项目、工作线、阶段和明确范围定位最近一次签收及清单摘要。重开时保留历史，当前可用性由状态、决定与实物共同判定。禁止候选指定历史位置。|
|`.acceptance/snapshots/<签收ID>/manifest.json`|一次签收一个新目录，清单含前一份清单的 ID 与摘要、范围、修订、时间、所用决定 ID 与当时证据、同版审查和适用门禁结果、原任务定位。只存已签部分和实际依赖。|
|`.acceptance/objects/<sha256>`|按字节摘要保存已签 MD、配对 JSON 原件。相同内容核实后复用，恢复时校验摘要并复制，不与工作文件共享可写链接。外部剧本只保留获准引用、范围、修订和摘要。|

历史索引只记录版本位置，不复制阶段状态或决定。索引缺失、断链、指向的原件读不出或摘要不符一律标记未验证，不以当前文件补建。核验只读取请求范围和实际依赖，不因无关线的单项失配冻结整个项目。

清单从实际登记与配对生成，记录工作线、单元、场、镜、段、产物与记录 ID、文件路径和版本、正文与配对摘要、定位标题及块号、定位正文与记录摘要。保存实际采用的模型规则、风格、图号目标、入口状态、声音来源、共享授权、选择范围、依赖版本与明确排除项。字段来自原配置、决定、专业记录及检查结果，不让用户重新填写。JSON 拒重键、非有限数，保留数组顺序、空值、文本差异。禁止越界路径、链接替换、伪造身份和无差别扫描项目。

### 1.3 一次修改怎样完成

1. **首次制作与签收。** 未签项目照常初始化、写候选和做专业检查。展示具体作品、工作线、范围、版本和差异。用户确认后，脚本在项目锁内重查原决定、专业复核、上游和实物，签收清单绑定这次确认。输入改变须重新展示。同一决定与同一版本重复提交直接返回原结果。
2. **重开与升版。** 沿用第 01 批 `plan_change` 和 `reopen_阶段` 决定。先单独重开冻结对象，核原签收 ID、作用域、修订及完整 phase/from/to。下一次暂存发布写入新修订，在制稿不得继承签收。未重开时禁止换文件、只升版号、只改定位、删引用或夹带改稿。确认新版后追加签收，原件保留。
3. **影响判断。** 对旧图和候选图取并集，追踪实际引用与共享许可。删边仍追旧使用者。同文件追加审查须证明旧前缀、定位、记录和依赖未变。受影响对象暂停正式使用，不能替用户重开。已证明无关的工作线与单元不重签、不改字节。范围未知则标未验证。
4. **读取与导出。** 先核可见权限，再按实际使用范围读取快照和当前配对，比较决定、版本、原件与依赖。撤回、冲突、过期、缺历史或实物不符时拒绝正式用途。只读诊断仍可定位原因。编译用同一批已验证字节，返回正式正文和替换导出文件前重验来源。失败不得泄漏可投喂正文、改写既有目标或留下新目标。
5. **恢复。** 已知原版可在用户同意后从已核快照取回。先备份损坏现场，只恢复当前签收指向的原版，不覆盖后续已签版本。恢复历史内容到当前工作须走新修订和新签收。旧 accepted 没有快照时保留原标记，只供诊断，核清版本、完成原门禁并获明确确认后才能补签。检测到旧式 `acceptance_ref` 时保留项目与外部凭据，停止自动转换，另行核实来源。打开、迁移或预演均不得自动背书当前稿。

### 1.4 写入和失败处理

沿用普通更新、暂存发布、项目锁和同卷暂存。普通更新不得直接换产物。仅改变任务进度时沿用现有状态原子写入，不复制快照、不重复请求签收。涉及历史与状态同时变更时，复用同卷候选目录，一并写入原件、清单、索引与状态，读回通过再切换。历史只由共享脚本从正式项目继承，禁止从用户暂存目录导入覆盖。预演不落盘。

并发提交在锁内重读原版本，有冲突就拒绝。交换前失败保留原项目，交换失败恢复原目录，读回成功后再清理备份。异常中断后如原目录缺失、存在未决备份或文件不一致，暂停正式操作，列出可核版本，由用户决定恢复。禁止按时间戳择新、盲删锁或猜测成功。不承诺跨设备原子交换、断电自动恢复或系统级防篡改。

## 2　脚本归属和执行接口

### 2.1 单一实现

共享脚本放在 `<SKILLS_DIR>/storyboard-director/scripts/`。production.py 负责命令与输出，production_runtime.py 和 production_resources.py 定位技能与资源。production_project.py、production_provenance.py 解析来源和依赖，production_decisions.py 核决定。production_acceptance.py 维护签收比较和历史核验，供状态、登记、迁移、回源、编译与检查复用。production_gate_contract.py 保留诊断结构。禁止在每个阶段复制读写和签收逻辑。

专业脚本放在对应技能 scripts/。优先复用现有函数，按任务传入已获准的同版记录和范围，返回检查项、引用、诊断及未跑原因。没有独立专业职责就不增脚本。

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
2. 阶段入口直接指定本次必须检查的对象和共享命令。任务需要什么才装载什么，缺少无关阶段不影响独取。缺必需脚本、资源、参数或同版输入要报告未跑项与补齐位置，禁止将未执行记为通过。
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

保留原命令、旧字段和退出码。使用现有 scope、input_versions、coverage、diagnostics 说明实际范围、版本、执行项与未核项。逐项返回 gate_id、code、field、actual、limit、reason、requirement_source、responsible_owner、required_method，附对象与复验位置。签收 ID 仅在已有依据时提供。诊断不授予消费资格。

- 0 只表示该命令在所报范围成功。必须单独区分方法、局部候选、可发布、已签收和可消费。只读诊断或离线结果不得授予后两者。
- 1 表示参数、依赖、输入冲突或明确拒绝。2 表示合法请求尚缺决定或证据。写口维持既有失败码，诊断内仍须区分未验证和不合格。无响应、非 JSON、进程中断、未识别版本都视为未完成。
- 必需检查必须逐项有证据。未触发的条件分支须给出依据并排除在适用分母之外。上游阻断时下游未跑项独列，禁止把上游错误重复计作下游独立拒绝。

### 2.5 直接进入阶段的验收实例

用户只要求重取 line-a 的 SEG000001。shot-prompt-design / N2D-P12-T03 先从登记定位原段、分镜、人物图和实际使用的声音，核对图号、目标、版次及引用许可。仅使用前置音色时核同版声音记录，不要求 P13 整阶段先签。再调用本阶段检查和共享编译。

若 CHAR-1-T 从“窄颌”改成“圆颌”，即便正文、配对、登记和清单摘要全部同步，仍应发现与签收快照不一致。停止正式输出，保留原导出。若只有投喂引用错误，由本阶段修正；若人物原件有误，回 visual-asset-prompt-design / N2D-P10-T03 核图号与人物版本。恢复原件或完成用户批准的新版签收后，回同线同段复核引用及受影响项，重新生成原段。直接请求与总控分发必须得到相同诊断和恢复位置。

## 3　实施顺序与退出条件

保留原编号以便追溯，按实际依赖安排。**先保留 01，再做 04 的阶段主动检查，随后以本地历史重做 02，最后接通 03 的正式消费。** 04 只使用已有检查并如实标识缺口，不能提前宣称具备签收历史保护。02 完成后须经 03 实测才能宣称覆盖旁路。05–10 按专业缺口取证，现有能力通过正反例即保留，禁止为调整目录重复重写。11 聚合全链证据。

每批单独列出实际修改白名单、测试与未验范围，按批准范围实施。表中总控模块名对应 storyboard-director/scripts/production_名称.py，入口为 production.py；阶段文件见 §2.1，测试对应 tests/test_名称.py。命令与结果保持兼容。

|批次与前置|文件与接口边界|专项测试及本批退出条件|
|---|---|---|
|01 已签收升版止损，先行|state、records、validation、project、新 acceptance。普通与暂存写入口共用 plan_change，先比锁内旧实物和候选、重开决定与影响。|production_acceptance_gates_728、n2d_configured_validation、p10_p12_artifact_routing_acceptance。五种 r2 未重开全拒，原目录不变。无决定、错线、撤回、复用均拒。合法重开再升版成功。仅能证明受控路径。|
|04 阶段主动检查，依赖 01|先在五阶段 SKILL.md 标明 §2.2 的触发、实物、命令、失败与返回位置，共享命令保留一份。仅修复实证缺失的装载路径，保留原入口。|n2d_cli、n2d_resources、production_runtime_reference、production_natural_routing_contract。逐任务核现有 53 项，直接请求与总控分发同输入对照。覆盖异根安装、缺无关库、缺核心、漏参数、截断重取、空台账。|
|02 本地签收历史，依赖 01、04|复用 acceptance、state、records、decisions 和项目契约。按 §1 保存原件和确认依据，保留重开和两条写口。不部署系统服务。|production_acceptance_gates_728、production_acceptance_snapshot。首签、同版重试、未授权改稿、历史取回、补签、并发冲突、失败回滚和旧引用隔离。三类操作系统逐项记录实测或未验。|
|03 消费与旁路，依赖 02|入口、acceptance、compile、project、validation、state、migration、recovery 共用同版核验。覆盖查询、check、六类编译、video-check、导出、交接、恢复、迁移和旧状态入口。|production_runtime、production_layout_v2、n2d_registration_sharing、production_acceptance_consumption。正文、配对、全部同步、仅回填旧状态、输出前换源均不得正式放行。两线隔离、合法共享、同文件追加、恢复同段及已有目标不被覆盖逐项核实。|
|05 P10 生图引用与同号错名，依赖 03|templates、compile、validation、records。按图号、目标、身份、用途和版次核投喂实际引用，登记消费边。|prompt_references、p10_p12_artifact_routing_acceptance。两种 99 和同号错名均拒。引语、铭文、管理文字不机械误判为素材，歧义标待核。计划图与纯文均保留。|
|06 P10 历史、白模及资产判据归位，依赖 05|templates、style_library、records、compile、validation、入口。抽出图号历史、资产分型、母版、风格、派生与白模判据，共享侧守身份与追加。|n2d_assets、n2d_templates、p10_white_layout、p10_p12_artifact_routing_acceptance。区分未消费活动图、已退役历史与仍被引用的旧号。禁止复用或静默删除，原图、原段复验。|
|07 P11 事件与画格，依赖 06|storyboard、preview、project、records、validation、compile、入口。画格和分镜专业回包。空持有者须有明确“无人持有”及落点证据，未知空值不得推定为桌面。|n2d_storyboard、p11_panel_delivery_files、p11_storyboard_delivery_decision、p12_deliverable_contract。拿起、放下、双人交接、未知前态、错误顺序和段首过期分别验证，失败不部分应用。|
|08 P12 视频，依赖 07|video、compile、records、validation、入口。移段与接线判据，保持模型解析和授权共享。|n2d_video、n2d_p12_integration、p12_deliverable_contract。核同版配音前置、图号、纯文、容量、时码、风格、预演和回源。上游有效时注入仅 P12 错误，必须在本阶段拒绝。|
|09 P13 声音，依赖 08|audio、compile、records、validation、入口。分离前置声音与正式交付，保留项目根只读传入。|n2d_audio、n2d_sound_records、production_acceptance_gates_728。构造可签 P13，错台词、错线、声桥断端和过期正文各自拒绝。修复同句并复验原视频。|
|10 P14 交付，依赖 09|package、compile、records、validation、入口。清单、连续性和交付审查归位。|n2d_package、p11_p14_continuity_b、production_acceptance_gates_728。有效上游下完成正式签收，缺单元、旧引用、缺审查、撤回交付决定各自拒绝。|
|11 契约和全链复验，依赖 10|mechanical-gate-contract.json、[开发登记](production-gate-registry-728.json)、gate_contract、production-phase-validation.md、production-cli.md。核对逐项来源、方法、责任与真实判定强度。|production_gate_registry_728、production_runtime、p11_specialist_integration、全量。跨入口和全链反例一致才更新能力声明。仍无正例不得将 partial 改 hard。|

### 放行和回退

每批都记录实际命令、输入修订、成功覆盖、第一拒绝点、未触达项、前后文件摘要和恢复输出。必须验证同版正常、仅改正文、只改配对、全部摘要同步、撤权、重开、合法重签、无关项隔离。上游失败的样本不能算下游通过，须另用签收有效的上游触达本阶段。按改动范围跑专项、全量、结构、引用、隔离、风格和真实 CI。执行者只作机械判定与专业建议，范围变更、冻结重开和最终接受由用户裁定。

代码回退只撤对应 PR，保留作品、原版、历史与用户决定。旧实现无法识别已有历史时冻结正式操作，允许授权内诊断，不得静默降级或删字段。依据可核版本恢复，逐个复验受影响对象再返回原任务。P10 第九批、#887、#822 的安排由各自工单管理。
