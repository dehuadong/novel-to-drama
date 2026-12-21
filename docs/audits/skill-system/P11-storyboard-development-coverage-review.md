# P11 分镜入口、内部资源覆盖复核与剩余治理设计

[工单 #833](https://github.com/dehuadong/novel-to-drama/issues/833) · [父工单 #742](https://github.com/dehuadong/novel-to-drama/issues/742) · [仓库规范](../../../AGENTS.md) · [精简设计](../../implementation/skill-trim-742.md) · [七维框架](../../standards/skill-system-comprehensive-audit-framework.md) · [四层规范](../../standards/skill-gate-method-collaboration.md)

**结论。** 在 `dce63fe4b0e8216b44f1e7dde2381772c3784ddc` 上，`storyboard-development` 七份文档都有实际消费者。最先要修的是两处登记指导，独立审查的被审位置字段和附件逐格构建依赖。其次处理未知状态、声线前置检查与生成段责任，再统一命名、清理开发语句。保留整场导演协调、专业独立判据、条件附件和白模复查。七份文档已纳入审查，整包仍有待改项。本报告不授权执行任何后续批次。

## 1. 边界和证据继承

按当前用户决定及根规范执行。总体设计第 2 项中与当前信息边界冲突的历史例外已失效，不恢复。三个动作专业包暂缓，只核分镜侧共享资源及现有接线。其余五个专业包仅作调用边界对照。没有操作作品、修改运行时或恢复 #822。

|前置证据|当前效力和本次核对|
|---|---|
|[共享动作审查](P11-shared-action-assembly-review.md) #796 / #815，#816 / #817|方法正文和记录模板分开装配，已覆盖。自 7d57ef4 至基线，共享文件、两张注册表和提取器无差异。沿用受控返修证据，旧版只取得部分正文的结果失效。暂缓项不扩大到三个专业包。|
|[状态与预演审查](P11-storyboard-state-previs-review.md) #818 / #819，#820 / #821|正式登记和独立结构、预览取文边界已覆盖。自 a7a1055 至基线，分镜包、任务定义、资源注册和提取器无差异。早期审查关于错误放行的结论只描述当时版本。|
|#823 / #828、#829 / #830、#831 / #832|三张工单均已关闭，合并点 11517c3、1f6e20a、dce63fe。面板关系、状态事件归属、源稿依赖的旧放行样例已被回归覆盖。上一批计划核对三脚本，实际只需改制作总控的 production_project.py、production_validation.py 和 tests/test_n2d_registration_sharing.py、tests/test_production_acceptance_gates_728.py。配对发布保护复用，合并树与受验树一致，合并后 113 项通过。机械缺口已修，分镜方法对新检查的指导仍只部分覆盖。|
|818-F / 818-G|逐格语义、越出确认范围与管理文字混入仍靠专业复核。保留现有嵌套正文和独立模板入口。不把部分检查升级为全量证明。|

## 2. 七份正本及四层分工

以下行号固定在上述基线。入口指 [SKILL.md](../../../.agents/skills/storyboard-development/SKILL.md)，其余文件均在该包 references。制作总控指 `storyboard-director`，注册和脚本分别在其 references 和 scripts。表中名称用于阅读，数字为文件行号。使用方法前核对项目、工作线、范围、授权、实际剧本版本与摘要、上游有效登记和已验收状态。取到方法、获准执行、允许交付分别判断。

|正本与触发（D1、D2）|实际取文与机械证据（D4、D7）|专业判断、用户决定与返回（D3、D5、D6）|
|---|---|---|
|[入口](../../../.agents/skills/storyboard-development/SKILL.md) 3–20、23–57、59–133。整场新建、综合诊改、审查或续接先读全入口，按对象分流。|五任务只切出 23–58 的相应段。9、16–20、62–75、102–133 依赖入口阅读。交付契约随任务装配。配置验收重算上游、选择与登记。|整场负责取舍。独立请求直达责任专业。附件类型、逐类范围、代选授权和重开归用户。修后回原场镜或下游段。部分覆盖，见 833-03 至 06。|
|[director-decision-and-beats.md](../../../.agents/skills/storyboard-development/references/director-decision-and-beats.md) 7–48、50–99、101–117。整场节拍、跨专业冲突、已批准意图变化时读。|场次任务实取全文，含节拍模板。导演叙事任务入口随包返回，完整专业方法须另调。版本、引用可查，方案优劣不能机判。|接收导演叙事结论，比较方案的证据可读性与代价，区分事实、可行性、表达和权限冲突。冻结事实及未授权切点交用户。获准结果回逐镜主稿，局部摄影问题不重跑整场。职责已覆盖，名称及范围列举待改。|
|[professional-review-contract.md](../../../.agents/skills/storyboard-development/references/professional-review-contract.md) 10–23、55–82、84–154、198–228。跨专业转交、整场汇总、授权、影响或恢复必读。|综合审查正文 211 指令补读。横向诊断和审查有独立证据段，跨专业或恢复再取全文。登记与任务完成分别校验，见 833-01。|先定判据所有者，再定写回源。不得平均评分。独立证据与被审源分离。改变对白、结果、冻结决定须用户裁定。复验后恢复原实例和未完成边界。导演叙事分工仅部分覆盖。|
|[world-state-contract.md](../../../.agents/skills/storyboard-development/references/world-state-contract.md) 28–46、48–104、106–147、149–183。位置、持有、离场、伤损、持续效果或跨镜继承触发。|取接口、状态正本和事件模板，核真实实例和版本。综合审查正文 214 明示补读。仅改变焦段且不涉及状态可排除。|静态身份回资产，动态事件由分镜核实后写回。专业提议不能生效。情节不明交用户。按入口、有效事件、出口复核后回原镜和消费段。规则已覆盖，直接分镜路径提示不足。|
|[combat-construction-and-load.md](../../../.agents/skills/storyboard-development/references/combat-construction-and-load.md) 5–17、19–62、64–105。复杂因果、多事件抢焦点、混合机制或负载诊断触发。|方法 1–90 与动作记录 91–105 独立取文。只读共享接口，沿用 #816 的条件回归。无固定相位数、动作数或剪辑配额。|从结果倒查关键原因，再顺查前态、作用、反馈、继承。普通递物不升级。未授权胜负变化交用户。回动作原相位，重查连续性、原门及阶段门。已覆盖，仍有责任简称。|
|[storyboard-and-state-templates.md](../../../.agents/skills/storyboard-development/references/storyboard-and-state-templates.md) 4–204 逐镜及世界状态，205–271 九域整场审查。|空间与交付任务取前段，综合审查取后段。正式 ordered_shots 按正整数毫秒，独立结构 planned_duration 可缺、给出时非负。配对、事件与投影分别核验。|逐镜正文保留固定栏和可见可听事实，事件按生效顺序推导。整场只协调，实际审查交责任包。无授权不改变已批准切点，复验回主稿及受影响镜。未知表达与入口冲突。|
|[storyboard-and-previs.md](../../../.agents/skills/storyboard-development/references/storyboard-and-previs.md) 27–50、52–142、144–191、193–263。仅执行已选类型及范围，诊断按对象读。|交付选择为真取全文方法及内含模板。登记一类一对、一格一记录、每文件一项覆盖声明。编译按定位取文。结构检查不能鉴定构图语义。|生产板看关键画面，推演格看节拍，人工预演看风险，线稿看镜头，动作预演看相位。选项和范围由用户确认或明确委托。源稿变化回原格复核前后格。依赖操作未覆盖，见 833-02。|

## 3. 实际装配与反向核对

依据制作总控的 [任务定义](../../../.agents/skills/storyboard-director/references/task-definitions.json)、[资源注册](../../../.agents/skills/storyboard-director/references/resource-registry.json) 和 [资源解析](../../../.agents/skills/storyboard-director/scripts/production_resources.py) 51–179、537 起。对七份 Git 跟踪 Markdown 统一 LF，按 Unicode 字符计数，共 85,853，入口 16,754。未改正文，净收益为零。

**复现方式。** 在仓库根将制作总控 scripts 加入 Python 搜索路径。从 production_resources 用 index 读两表，筛选 path 以 `storyboard-development/` 开头的资源。逐个取 resource 的 content，在原文件中比对连续正文与首尾行。反查 required_resources、conditional_resources 的 resource_id，再查资源 dependencies。以下括号依次为字符数、直接任务数、直接依赖它的资源数，计数不代表调用频率。

|源文件|19 个资源的实际边界与消费者|
|---|---|
|入口|场次 23–24（741）、空间 25–29（1,041）、摄影 30–34（931）、交付 35–52（3,371）、审查 53–58（1,625）。各为一项任务直接使用，无资源反向依赖。入口标题供发现，另计，不是第六项任务。|
|导演决策|整合 1–117（7,430，1，4），节拍 109–114（408，9，3）。单取模板不带 115–117 风格约束。|
|专业审查|协作 1–228（13,078，24，1），证据 226–228（710，16，0）。后者不含前 11 节。|
|世界状态|接口 1–183（7,018，12，6）。|
|共享动作|方法 1–90（3,678，9，1），模板 91–105（614，12，3）。|
|分镜状态|主稿 4–204（10,191，14，6），整场审查 205–271（12,530，14，0），逐镜 126–154（2,194，6，9），事件 155–170（763，12，6），空间 171–183（599，12，5）。|
|故事板|预演 4–263（14,525，16，0），面板 161–178（1,157，15，0）。单取面板不含第 11 节专业验收。|

用 task 的 context 按定义顺序枚举布尔积，另测审查省略，共 24 组。每组返回的资源 ID 唯一，各正文与单取资源逐字一致，按返回顺序累加长度，不扣嵌套内容。纯函数测试不传决定，用于研究装配。另以正式 CLI 检查分流。

|纵向入口|输入与返回字符数|实际分支及边界|
|---|---|---|
|[场次与节拍](https://github.com/dehuadong/novel-to-drama/blob/dce63fe4b0e8216b44f1e7dde2381772c3784ddc/.agents/skills/storyboard-development/SKILL.md#L23) `storyboard-development/SKILL.md#N2D-P11-T01`|空对象 21,627|白模筛查、交付契约、节拍整合、资产与导演叙事设计入口。调用 `director-narrative-design` 时再判八项条件。|
|[空间站位与表演](https://github.com/dehuadong/novel-to-drama/blob/dce63fe4b0e8216b44f1e7dde2381772c3784ddc/.agents/skills/storyboard-development/SKILL.md#L25) `storyboard-development/SKILL.md#N2D-P11-T02`|complex_space 假 21,875，真 25,991|两支均取筛查、调度和表演入口及状态主稿。真分支加白模方法、固定约束与模板。普通同轴反打不独立触发，入口改变须重新比对。|
|[摄影与动作](https://github.com/dehuadong/novel-to-drama/blob/dce63fe4b0e8216b44f1e7dde2381772c3784ddc/.agents/skills/storyboard-development/SKILL.md#L30) `storyboard-development/SKILL.md#N2D-P11-T03`|real_action、martial_action、fantasy_action、style_fit 共 16 组，12,830–21,355|全假保留摄影入口和风格转译。前三项真分别增加 82、93、87 字符的任务入口，可叠加。末项真增加 8,263。不得把入口当专业方法或把风格适配当机制。|
|[分镜与预演](https://github.com/dehuadong/novel-to-drama/blob/dce63fe4b0e8216b44f1e7dde2381772c3784ddc/.agents/skills/storyboard-development/SKILL.md#L35) `storyboard-development/SKILL.md#N2D-P11-T04`|storyboard_artifact 假 25,362，真 39,887|仅文字仍有状态和风格。真分支多 14,525，含面板模板一次。未决不默认传假。|
|[审查交接](https://github.com/dehuadong/novel-to-drama/blob/dce63fe4b0e8216b44f1e7dde2381772c3784ddc/.agents/skills/storyboard-development/SKILL.md#L53) `storyboard-development/SKILL.md#N2D-P11-T05`|director_narrative_review 缺省及假 25,955，真 26,133|缺省有 OPTIONAL_CONTEXT_UNKNOWN，显式假无该警告，真增加 178 字符专业审查入口。三支均须按整场审查 211 补读协作契约。|

**横向对照。** 分别对导演叙事、表演、调度、摄影、剪辑的诊改任务取默认、跨专业审查、上游恢复三组，导演叙事八个必填条件在该对照中显式置假。默认均有独立证据段，后两组均增加协作全文。摄影与表演另测 world_state 为真均增加世界接口、状态正文和事件模板。调度及剪辑默认已有这三项。将摄影、调度、剪辑各自的设计、诊改、审查分别以 storyboard_previsualization 假/真对照，九对均增加 15,682，包含 1,157 字符的面板模板第二份。相同资源 ID 无重复，父正文内嵌与独立消费有重合。保留 818-G 注册边界，不能宣称已节省这部分成本。

**CLI 对照。** 使用制作 CLI 的 task 和上下文文件。空间条件缺失、摄影四条件全缺分别退出 1，CONTEXT_REQUIRED。空间与审查布尔改整数 1 均 INVALID_CONTEXT。交付条件缺失或裸真且无决定均退出 2，NEEDS_DECISION。审查省略返回 0 仍须读 warnings。给纵向审查误传横向 cross_professional_review 返回 1，INVALID_TASK_CONTEXT。不得以错误开关代替指向正文的补读。上述错误的 field 可能仅为 not_structured，不能以有错误码认定诊断已完整。

## 4. 规则、调用与返修验证

### 4.1 按事实源路由

README 12、40 与制作总控入口 14、60、87–100 确认双总控隔离。剧本开发侧的初始化及 P1–P9 不进入本链。制作初始化只接用户指定剧本。P10 供静态资产，P11 维护分镜，P12 消费镜头并划段，P13 提供前置声线及后期声音，P14 验交付。这里只查分镜接缝。下表为按入口 16–20、68–75、[横向路由](../../../.agents/skills/storyboard-director/references/p11-horizontal-routing.md) 和[调用契约](https://github.com/dehuadong/novel-to-drama/blob/dce63fe4b0e8216b44f1e7dde2381772c3784ddc/.agents/skills/storyboard-director/references/production-workflow-anchors.md#L26) `storyboard-director/references/production-workflow-anchors.md#N2D-P11-HORIZONTAL-CALL-CONTRACT` 的受控语义演练，不是独立会话轨迹。

|无编号请求|应执行的最小路径和验收|
|---|---|
|“把这场从认出信封拍到藏信，别让观众先看到内容。”|新建整场先调 `director-narrative-design` 确定知情界线。分镜把标记可读、内文不可见转成观察任务。调度确认遮挡，表演落实反应，摄影确认视点，剪辑仅在需要组接时提出方案。终审按域核证，不能把专业入口已加载算作已执行。|
|“观众知道得太早，只查原因。”|调用 `director-narrative-design`，定位 [叙事诊改](https://github.com/dehuadong/novel-to-drama/blob/dce63fe4b0e8216b44f1e7dde2381772c3784ddc/.agents/skills/director-narrative-design/SKILL.md#L19) `director-narrative-design/SKILL.md#N2D-P11-DIR-T02`。先比获准信息边界与镜头，若仅是构图泄露再转摄影。交证据与建议，不写回。|
|“反打后人像换了边，接杯反应也太迟。”|查同版入口、接稳相位和投影。位置路径交 `scene-blocking-design`，投影交 `cinematography-design`，听戏及反应交 `acting-performance-design`，切点交 `editing-and-transition-design`。先空间、再表演与投影、最后接续。不用画框方向改世界位置。|
|“杯子只被挡住，下一格却变成空手。”|对同一实例回查最后确认持有人。无松手或落点证据，不能写转移。若只是面板画错，在授权范围修原格并查前后格。若静态杯型错误，回 `visual-asset-prompt-design` 查固定图号和版本。|
|“只要文字。视频段里的预演怎么还没写？”|分镜无附件，不豁免逐镜事实。视频段预演由 `shot-prompt-design` 负责。只在源镜事实有误时回分镜，修后回原段。|
|“九个发音字的一句主对白只留一秒，能切短吗？”|按入口 121 及逐镜模板 135，普通中文主对白先估 9 ÷ 4.5 = 2 秒。6 字/秒只给普通短促且无指定演法的次要对白，换气另计，重叠动作不重复加。保留原文。镜内不足回分镜预算，段内不足回生成段规划。|
|“再加一张动作预演，其他继续。”|查当前 source=user 的 decision_id、key、value、scope、evidence、decided_at、revision 和适用场镜。只重开新增类型和相位范围。决定缺失或撤回保留待决，不替用户勾选。无关工作继续。|

### 4.2 正反证据与测试有效性

下列脚本位于制作总控 scripts，独立结构与预览脚本位于分镜包 scripts，测试位于 tests。沿用已有代码和诊断，不新增门禁。

|判据及事实源|实测或既有可复查证据|覆盖边界|
|---|---|---|
|独立审查的定位、权限及恢复。专业审查契约 117–154、226–228，制作交付契约 56、60、71|用 test_production_runtime.py 的 horizontal_setup、horizontal_request、horizontal_action 建临时 demo / line-a，摄影诊断 case-1，world_state 与 cross_professional_review 为真。按下文 833-01 分别提交四份候选。合法候选完成后仅增加 reviews 登记，剔除该项后状态与原始相等，被审稿逐字节相等。|同文件 263–317 验错版本、目标、摘要与查询隔离，451–473 拒用源稿代替证据并恢复，537 起测受阻返修。原辅助构造器 227 起主动补齐正确字段，无法发现文档漏项。|
|选择与面板映射。入口 39–48、55，预演 35、170–191|production_resources.py 584 段附近仅核装配选择，production_validation.py 193–294 再核版本和范围。test_p11_storyboard_delivery_decision.py 19–139、test_production_acceptance_gates_728.py 和 test_p11_panel_delivery_files.py 分别测选择、提交、部分镜合法与错误关系拒绝。|旧决定可能可读方法，但不得发布。production_preview.py 的独立页面校验与 production_compile.py 正式取文分开。按 818-F 对照每格和实际文字块，单记录代表整页、管理头混入或新增目标不得凭编译成功放行。辅助来源不自动扩大交付。|
|构建链、变更影响及原位恢复。预演 144–159，世界接口 92–104|production_project.py 的 records、_panel_dependencies、affected 与 production_validation.py 的 validate_configured。test_n2d_registration_sharing.py 及 test_production_acceptance_gates_728.py 的逐格、跨线、暂存拒绝及重试断言保护 #831。|缺链定位 PANEL_STORYBOARD_DEPENDENCY_MISSING，错版保留 STALE_REFERENCE 和无效链诊断。恢复后重算仍有 DEPENDENCY_COVERAGE_UNVERIFIED。不可据空结果宣布无影响。|
|动态事实与白模。状态正本 54–77、95–124、155–196，入口 127|production_records.py 正式事件核对与 production_storyboard.py 的 validate 分路。test_production_layout_v2.py 380、402、415 覆盖未知、画外延续和过期持有人。test_n2d_resources.py 80、517 验筛查入口与恢复。|未知前态不能生效。无变化不造空事件。触发后依实际入口复用或增补图号，缺实际图片不能谎称挂载。下游图像内容及视线关系仍需人工判断。|
|方法、模板及边界。入口 24–57、状态正本 126–154、共享动作 55–105|test_n2d_resources.py 309、402、467、485、2369 起及 test_p11_storyboard_delivery_decision.py 95–125 验父子正文、禁用和模板边界。test_p12_inline_dialogue.py 165 验分镜台词栏保留。|没有证明未知与无事件的人读语义、对白不足的归责、声线补读或独立执行能力。复杂动作沿用 #816，未重审三个专业包。|
|文件定位与归属。入口 62–65、133|test_multi_episode_layout_717.py 42–111 验多集映射与旧单集，test_p11_cross_skill_reference_policy.py 检查书写成路径的跨包引用。test_artifact_header_gate_740.py 69 起覆盖缺省和未知权威源。|不会自动捕获所有简称、错误归属组合或真实调用。完整反例见 833-06、08。|

**四类恢复。** 自修用下节的证据字段纠正案例。回源用接杯对照，先核接稳、后核松手，再查摄影可见性。若前态本身错误，由分镜责任人核准事件，更新原登记与版本，重算影响和相邻状态。需用户决定时只暂停新增附件、改变剧情或重开冻结对象。若同名实例无法消歧且没有源版本或合法读取权限，保留原场镜、已试查询、缺失证据和恢复条件；输入未变不重试。解除后同工作线同对象重装，重跑原判据、引用与连续性检查以及变更阶段全套检查，专业复验后回原消费位置。未执行独立自主恢复、真实作品发布和媒体验收。

## 5. 命名、归属和精简核对

用 test_p11_cross_skill_reference_policy.py 的 LOGICAL_REFERENCE 匹配七份文件。对照目标 frontmatter 的 name、实际文件、production_resources.extract 的唯一命中和非空正文。共 181 处路径，去重 66 组，其中特定跨包目标 53 组。已写成逻辑路径的这一集合未发现失效锚点。再脱离路径检查正文、表格、标题与示例，单独引用问题仍在。

|文件|字符数|路径次数|需核对的裸跨包定位次数|语境举例|
|---|---:|---:|---:|---|
|入口|16,754|37|26|26–34、46–55 专业调用与风格定位重复，84 模板名截短，126–128 声线、白模、分镜任务简写|
|导演决策|7,430|8|1|11–13、24–28、54–59、84–87、103–113 以简称代责任方及诊改任务|
|专业审查|13,078|28|8|6、69、79、152、182、207 独立写下游模块，228 裸任务号|
|世界状态|7,018|4|0|12、21、52、77、125–131 表头和模板简称|
|共享动作|4,292|2|0|15–17、60、66、97–105 责任简称|
|分镜状态|22,739|93|7|153 声音交接，234 专业模块。209–250 本包长路径密集复写|
|故事板|14,542|9|0|15–20、35、138、159、253 职责和任务简称，199 动作实例名不得按专业简称机械替换|

裸定位计数仅用于定位特定形式，按正则 `(?<![#a-zA-Z0-9_-])N2D-(?:P11-(?:DIR|BLOCK|ACT|EDIT|CAM|MARTIAL|FANTASY|REAL)-[TM]\d\d|P1[0234]-[TM]\d\d|STYLE-TRANSLATE)` 计 42 次。未将专业简称、范围缩写或重复路径折算成这个数字。七份正文和示例未发现需恢复或保留的外部项目资料。预演 138 说的是场内其他人物反应。入口 68 与预演 90 是可移植正式命令。白模触发值为数据枚举，机器键和已注册标识保持原样。

|实际调用|按归属定位|
|---|---|
|导演叙事 `director-narrative-design`|纵向场次 `storyboard-development/SKILL.md#N2D-P11-T01`，专业入口 `director-narrative-design/SKILL.md#N2D-ENTRY-P11-DIR`|
|人物表演 `acting-performance-design`|`acting-performance-design/SKILL.md#N2D-ENTRY-P11-ACT`|
|摄影与镜头语言 `cinematography-design`|纵向摄影 `storyboard-development/SKILL.md#N2D-P11-T03`，专业入口 `cinematography-design/SKILL.md#N2D-ENTRY-P11-CAM`|
|场面调度与空间站位 `scene-blocking-design`|纵向空间 `storyboard-development/SKILL.md#N2D-P11-T02`，专业入口 `scene-blocking-design/SKILL.md#N2D-ENTRY-P11-BLOCK`|
|剪辑与连续性 `editing-and-transition-design`|`editing-and-transition-design/SKILL.md#N2D-ENTRY-P11-EDIT`|

三个纵向锚点故意换到同名专业方向的技能入口，提取均报 ANCHOR_MISSING。后续调用用完整技能名，具体任务定位到所属文件及完整标题。一般职责直接用中文。包内必要定位保留完整标识，同行已有路径不再括注同一标识。管理区、可复制正文和机器引用分开，固定图号、素材别名和中文对象均不代替可见动作。

## 6. 去重后的问题与最小整改设计

下列均限分镜侧，位置沿用上表。级别表示潜在影响，置信度针对已观察到的差异。相邻系统的检查能力只登记边界。

|编号、维度、级别与状态|证据与影响|修复事实源及验收|
|---|---|---|
|833-01 · D2/D4/D5/D7 · S1 confirmed 高|专业审查 228 将外层定位和被审位置混列，未列 data.target_locator，正文带字面换行转义。制作交付契约 71 已正确说明。production_records.py 54、360–363、402–421 要求内层目标，production_state.py 595 对照实例定位。保留外层 locator，内层缺目标或仅给 locator 均报 INVALID_RECORD_STRUCTURE，两者同时放内层报 DUPLICATED_RECORD_PAYLOAD。|修专业审查 226–228，区分外层章节、内层原任务位置及 findings 内问题位置。按映射定位审查文件，不把单场例子定成常量。仅给内层 target_locator 对应 scene-1/shot-2，暂存和完成成功。失败不改状态和被审稿，修后恢复 scene-1/shot-1。单取与整篇均须读到正确字段。|
|833-02 · D2/D4/D5/D7 · S1 confirmed 高|预演 35、54、172–175、183 强调逐格来源，交付真分支五份实取资源均未给出 build_dependency，uses 仅出现在通用交付契约。缺少逐格追到当前分镜的操作要求。#831 已证明来源映射正确仍能缺链。197–211 的局部结构示例也不能直接登记。|在预演 172 的独立模板内写清语义映射与版本依赖两项核对。每格通过现有 uses 或构建关系沿有效授权链到同项目同线同场目标记录，查版本和已声明摘要；有效间接链不重复登记。案例标清局部示意。用已确认子集、同镜两格、缺链和旧版重放原门。|
|833-03 · D2/D5/D6 · S1 confirmed 高|入口 106 把未知和无事件都要求写成“无”。与状态 58–74、95、164、194、世界接口 46、88 及预演 253 冲突。遮挡后去向不明会被表达成确定无变化。|改入口 106。固定栏保留，确认没有才填无，未知标明末次确认事实、未知区间与待查来源，必要事实未核实不交付。测确无台词、确认静止、画外去向未明和前态冲突四例。|
|833-04 · D1/D3/D5/D6 · S2 confirmed 高|入口 121 将镜预算不足和生成段划分一并指回分镜，与 47、73、导演决策 64 和状态 32 分工不一。专业审查 5 列导演叙事，59–70、126、206 缺其判据归属和回源路径，易把观众知情问题直接交给整场协调。|改入口预算句和专业审查责任表及回退句。按第 4 节九字对白和提前揭示两例分别回原任务。导演叙事判据与整场取舍分开，调用后回原审查域。|
|833-05 · D2/D4/D6 · S2 probable 中|入口 126 要求检查说话者声线和声景，场次切片 23–24 及其返回资源只有相关登记等信息，缺对应前置操作。世界接口 138–147 规定必读，空间与交付纵向任务取主稿，主稿 36 只泛指接口。完整入口、横向契约 33 和整场审查 214 可补救。未证实所有执行都会漏读。|将前置操作移入可达的场次段，明确缺声线时调用 `audio-editing-design`，定位 `audio-editing-design/SKILL.md#N2D-P13-T01`。主稿 36 给出状态触发补读位置。测含对白、纯空镜、持物转移、纯构图。保留综合审查 211 的显式补读，不加横向开关。|
|833-06 · D1/D3/D4/D7 · S2 confirmed 高|第 5 节各文件均有命名残留。test_p11_m01_dir_boundary.py 35–67 甚至要求特定专业简称与动词连写；test_production_natural_routing_contract.py 56 只验若干片段。完全按根规范改写可能误报失败。|按实际任务归属重写调用与返回，一般说明改中文，保留注册串。同步将旧字面断言换为正确调用、唯一定位、同对象回传和越权负例。测试必须拒绝错挂、仅写简称及只给路径不调用。|
|833-07 · D4/D5/D6 · S3 confirmed 高|入口 100、状态 269、世界接口 181、专业审查 145 残留开发流程措辞。导演决策 1–3 同名标题，7–18、32–47、81–91 重述不重做分析；93 的附件列举未明列动作专项。专业审查 117–154 与 212–223 有同条件复述。|删除开发措辞，保留文本与媒体验证分界。合并同名标题和重复声明，93 回引已确认类型。保留冲突四分、身份核对、交接字段、白模复查、逐格复核、授权及恢复条件，入口与独立模板都要能执行。|
|833-08 · D4/D7 · S2 confirmed 高|production_provenance.py 70–122 对文档头的任务、锚点和路径分别检查。用入口场次任务加正确导演决策方法路径，输入来源为获准剧本版本 r1，类型信息为导演节拍与剧本版本 r1。只把任务路径的包名换成导演叙事专业包，artifact_provenance_issues 对两个 storyboard 文档头均返回空列表；精确提取拒绝后者。|限定为文档头检查盲区，未证明整项交付错误放行。分镜验收先逐个核归属。总控若要加严，应独立评估历史格式与跨类影响，另立项授权，不在本包修改通用门禁。|

### 依赖、验收与回退

1. **先修登记指导（833-01、02）。** 仅专业审查契约、预演方法及对应 test_production_runtime.py、test_p11_storyboard_delivery_decision.py 的必要断言。先让旧文案在字段与依赖对照中显出缺口，再重跑独立证据、暂存、错误输入、同目标恢复和影响查询。两份模板可独立取文，不能把修正只写在入口。
2. **再修入口和事实边界（833-03、04、05）。** 入口、专业审查契约、分镜状态正本及对应入口和资源测试。复测第 4 节路由，保持授权、模板字段、声明顺序和开关不变。若前置提示移入任务会增加净装配，先压缩同分支等义复述；仍无法满足则报告代价另议，不删除必读条件。
3. **按最终语义统一七份文档（833-06、07）。** 逐条核对语境及保护断言。先入口和导演协调，再两份契约，最后状态、预演与共享动作。按文件及各消费者复核，避免单纯展开简称。每个子批独立工单、确认、PR 和验收。只改共享动作文件在分镜包内的表述，不改三个动作专业包。833-08 不并入。
4. **整包复核后再转专业包。** 按导演叙事、人物表演、摄影与镜头语言、场面调度与空间站位、剪辑与连续性顺序推进。未核项保留，P12 继续暂缓。

各批先固定同一主线基线与输入，记录删改前后位置、职责、例外和消费者。对照第 3 节字符数，包净减、入口和每个实际受影响装配不增，另测单取和触发补读。不移动正文制造收益。相同条件下如丢方法、误放行、误阻断、改登记接口、改变用户决定或不能返回原对象，撤回该项；合并后用独立反向提交恢复对应批次，复跑同一检查，不改作品状态。

## 7. 复查入口和限制

在仓库根执行以下检查。专项包含入口边界、引用、条件装配、独立证据、登记与恢复。全量另覆盖多集布局及文档头。本文不新增脚本或测试。

```bash
PYTHONPATH=tests python -m unittest test_p11_m01_dir_boundary test_p11_cross_skill_reference_policy test_p11_storyboard_delivery_decision test_n2d_resources test_production_runtime test_production_natural_routing_contract test_n2d_storyboard test_n2d_preview test_p11_panel_delivery_files test_production_acceptance_gates_728 test_n2d_registration_sharing test_production_layout_v2 test_p12_inline_dialogue.InlineDialogueContractTests.test_i1_p11_dialogue_field_survives_the_p12_change
python -m unittest discover -s tests -v
python scripts/validate_skill_references.py --repo .
python scripts/audit_parallel_orchestrators.py
python scripts/validate_skills.py --repo . --report-dir "$(mktemp -d)/skill-report"
python .agents/skills/visual-asset-prompt-design/scripts/style_library.py validate
git diff --check
```

实测专项 233 项、全量 901 项通过。测试绿灯不消除上述文案冲突与验收盲区。未验证独立执行环境中的自主路由、真实媒体、未登记依赖和其余技能包全量质量。批次验收及持续集成结果见工单与 PR。
