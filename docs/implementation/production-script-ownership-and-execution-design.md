# 制作阶段脚本归属与调用参考

[阶段执行研究](../research/manju-laoli-stage-execution-and-state-checks.md) · [逐函数审查与反例](../audits/skill-system/production-script-ownership-and-execution-review.md) · [门禁与决定权](production-gates-and-decision-rights-design.md) · [双总控](parallel-orchestrators-and-skill-layout-design.md) · [四层规范](../standards/skill-gate-method-collaboration.md)

本文仅保留阶段分工、命令和专业检查的参考资料。表中职责不代表当前实现已覆盖，也不规定实施批次或先后顺序。

## 1　阶段执行与共享检查

|[参考研究](../research/manju-laoli-stage-execution-and-state-checks.md) 中的事实|本仓落点与取舍|
|---|---|
|§2 子技能主动查资产、核上游稿，质检回到专业责任方|各阶段的 SKILL.md 逐任务声明何时读哪份登记、调用哪个检查、失败交给谁、回到哪里。先落实这些触发点。|
|§3 直接调用和统一分发可能传入不同材料|两条路径调用相同专业函数，比较实际读取的记录、版本和检查项。未传入上游时不能宣称做过对照。|
|§4 用户决定、内容台账、文件防覆盖各有不同用途|决定沿用 decisions，当前登记沿用 production-state.json，交付时核对实际产物。导出保护只约束该次写入。|
|§5 部分阶段依赖总控，独立进入也需要共享脚本|按技能 ID 定位。项目定位和版本核验由总控维护，专业脚本随各阶段安装。只装子技能时报告缺少的能力。|

## 2　脚本归属和执行接口

### 2.1 单一实现

共享脚本放在 `<SKILLS_DIR>/storyboard-director/scripts/`。production.py 负责命令与输出，production_runtime.py 和 production_resources.py 定位技能与资源。production_project.py、production_provenance.py 解析来源和依赖，production_decisions.py 核决定。production_gate_contract.py 保留诊断结构。禁止在每个阶段复制读写和签收逻辑。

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
5. 候选在项目外编译与专业复核。发布前核对产物、授权和适用门禁，逐阶段验收，预演通过才可按授权应用。发布后从正式目录重读。签收是独立决定。补齐后恢复原任务，重新核验受影响者，不能只看补件成功。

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

保留原命令、旧字段和退出码。使用现有 scope、input_versions、coverage、diagnostics 说明实际范围、版本、执行项与未核项。逐项返回 gate_id、code、field、actual、limit、reason、requirement_source、responsible_owner、required_method，附对象与复验位置。诊断不授予消费资格。

- 0 只表示该命令在所报范围成功。必须单独区分方法、局部候选、可发布、已签收和可消费。只读诊断或离线结果不得授予后两者。
- 1 表示参数、依赖、输入冲突或明确拒绝。2 表示合法请求尚缺决定或证据。写口维持既有失败码，诊断内仍须区分未验证和不合格。无响应、非 JSON、进程中断、未识别版本都视为未完成。
- 必需检查必须逐项有证据。未触发的条件分支须给出依据并排除在适用分母之外。上游阻断时下游未跑项独列，禁止把上游错误重复计作下游独立拒绝。

## 3　专业检查与测试定位

表中总控模块对应 storyboard-director/scripts/production_名称.py，入口为 production.py，阶段文件见 §2.1，测试对应 tests/test_名称.py。

|检查对象|职责与接口|对应测试与检查内容|
|---|---|---|
|阶段主动检查|先在五阶段 SKILL.md 标明 §2.2 的触发、实物、命令、失败与返回位置，共享命令保留一份。仅修复实证缺失的装载路径，保留原入口。|n2d_cli、n2d_resources、production_runtime_reference、production_natural_routing_contract。逐任务核现有 53 项，直接请求与总控分发同输入对照。覆盖异根安装、缺无关库、缺核心、漏参数、截断重取、空台账。|
|P10 生图引用与同号错名|templates、compile、validation、records。按图号、目标、身份、用途和版次核投喂实际引用，登记消费边。|prompt_references、p10_p12_artifact_routing_acceptance。两种 99 和同号错名均拒。引语、铭文、管理文字不机械误判为素材，歧义标待核。计划图与纯文均保留。|
|P10 历史、白模及资产判据归位|templates、style_library、records、compile、validation、入口。抽出图号历史、资产分型、母版、风格、派生与白模判据，共享侧守身份与追加。|n2d_assets、n2d_templates、p10_white_layout、p10_p12_artifact_routing_acceptance。区分未消费活动图、已退役历史与仍被引用的旧号。禁止复用或静默删除，原图、原段复验。|
|P11 事件与画格|storyboard、preview、project、records、validation、compile、入口。画格和分镜专业回包。空持有者须有明确“无人持有”及落点证据，未知空值不得推定为桌面。|n2d_storyboard、p11_panel_delivery_files、p11_storyboard_delivery_decision、p12_deliverable_contract。拿起、放下、双人交接、未知前态、错误顺序和段首过期分别验证，失败不部分应用。|
|P12 视频|video、compile、records、validation、入口。移段与接线判据，保持模型解析和授权共享。|n2d_video、n2d_p12_integration、p12_deliverable_contract。核同版配音前置、图号、纯文、容量、时码、风格、预演和回源。上游有效时注入仅 P12 错误，必须在本阶段拒绝。|
|P13 声音|audio、compile、records、validation、入口。分离前置声音与正式交付，保留项目根只读传入。|n2d_audio、n2d_sound_records、production_acceptance_gates_728。构造可签 P13，错台词、错线、声桥断端和过期正文各自拒绝。修复同句并复验原视频。|
|P14 交付|package、compile、records、validation、入口。清单、连续性和交付审查归位。|n2d_package、p11_p14_continuity_b、production_acceptance_gates_728。有效上游下完成正式签收，缺单元、旧引用、缺审查、撤回交付决定各自拒绝。|
|契约和全链复验|mechanical-gate-contract.json、[开发登记](production-gate-registry-728.json)、gate_contract、production-phase-validation.md、production-cli.md。核对逐项来源、方法、责任与真实判定强度。|production_gate_registry_728、production_runtime、p11_specialist_integration、全量。跨入口和全链反例一致才更新能力声明。仍无正例不得将 partial 改 hard。|
