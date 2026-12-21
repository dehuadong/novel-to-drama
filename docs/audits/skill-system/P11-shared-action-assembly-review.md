# P11 共享动作方法装配与精简边界专项审查

[工单 #796](https://github.com/dehuadong/novel-to-drama/issues/796) · [父工单 #742](https://github.com/dehuadong/novel-to-drama/issues/742) · [治理设计](../../implementation/skill-trim-742.md) · [协作规则](../../../AGENTS.md) · [四层规范](../../standards/skill-gate-method-collaboration.md) · [七维框架](../../standards/skill-system-comprehensive-audit-framework.md)

审查基线为 `51a2e1b859c16885694664ebae8e04acecffb1b3`。前序 #813 已关闭，#814 合并结果与基线相同，实际变更为制作总控的 production_resources.py、production_gate_contract.py 和 tests/test_p10_resources.py，与 #742 收口记录一致。沿用其受控验收边界。下文只审查 P11 共享动作消费者，不复开视觉资产工作。

**结论。** 九个动作任务在复杂动作条件下都取得同一组不完整的正文。共享方法与模板合计覆盖第 1–105 行。第 106–172 行中有独立的专业约束，也有其他入口已经承担的规则和开发记录。正文装配缺口已证实，不能据此断言每次创作都会误切镜或丢失状态。建议在同一文件的模板锚点之前整合必要方法，保持模板片段、依赖、顺序和开关不变。此报告不授权实施。

## 1. 从请求到责任源（D1–D3）

下文技能路径相对 `.agents/skills/`。README 的 P11 行、storyboard-director/SKILL.md 第 71–100 行、其 references/p11-horizontal-routing.md 第 24–26、68 行与三包 SKILL.md 的 description、任务段一致。REAL、MARTIAL、FANTASY 分别指 realistic-combat-design、martial-combat-design、fantasy-combat-design。下表是按自然语言作的人工分流，机械验证见第 2、4 节。

|请求|首查和进入方式|交付、例外与恢复|
|---|---|---|
|“设计落地后失衡、扶稳的动作，别加伤”|N2D-P11-REAL-T01，核对重心、支撑、接触和已有后态|写可见反馈。不给受力追加伤损。路径归 BLOCK，状态归 N2D-P11-M07|
|“只看轻功转身为什么衔接不上”|N2D-P11-MARTIAL-T02，先区分身法、观察方向和切点|只读给证据。投影转 CAM，切点转 EDIT，获准后才修责任源|
|“审一下远处护罩消散后是否还有余效”|N2D-P11-FANTASY-T03，核对超常规则、持续效果、跨镜事件|登记审查证据，不加近身接触，不自行清除效果|
|“同一长镜里先失衡、借身法腾起、再触发法阵”|整场由 N2D-P11-T03 按相位分别调用三包设计，局部诊断分别走表 2 的三个诊改入口|共享同版剧本、空间和状态。三相位可属一镜，面板不能授权切镜，生成段由视频任务另判|
|“只调焦点”“普通递物”“只改静态阵纹”|分别归 CAM、ACT（交接状态另核）、静态资产责任方|均无充分理由启用复杂动作。纯提示词接线留在原消费任务|

storyboard-development/SKILL.md 第 30–55、72–75、91、122 行规定，整场动作决定进入逐镜稿与状态事件，经 N2D-P11-T04 核实附件决定、N2D-P11-T05 综合复核，视频任务消费已批准的镜与相位。独立专业调用先按 production-workflow-anchors.md 的 N2D-P11-HORIZONTAL-CALL-CONTRACT 登记实例，不要求重跑整场。设计形成责任范围内的源稿，诊断和审查交独立 professional_review，授权修订不冒充诊断证据。完成横向实例不能批准整阶段。保留分镜模板的白模复查。

## 2. 实际装配与反向引用（D4）

正本为 `storyboard-development/references/combat-construction-and-load.md`。制作总控 references/resource-registry.json 第 410、1199 行分别注册 A（n2d-p11-tpl-action）和 C（n2d-p11-combat-construction-and-load）。C 依赖 A。scripts/production_resources.py 的 extract、dependency_order、task 依次解释截取、依赖先行去重及条件选择。按 LF、Unicode 码点计算 content，包含尾换行，不计封装。Git 跟踪的技能 Markdown 共 121 份 688562 字符，分镜包 7 份 90123，入口 16754。

- 全文 6996。C 从一级标题至第 90 行，含第 8 节使用指导，遇第 91 行三级模板锚点停止，3998。A 从 91 至 105 行，遇同级 8.1 停止，614。逐段与原文切片相等，遗漏 2384。第 87 行为带序号的介绍标题，实际模板锚点在 91 行。
- 三包 SKILL.md 第 40 行要求完整读 C 和 A。REAL 的 core.md:35、motion-and-feedback.md:35，MARTIAL 的 core.md:161、templates-and-review.md:22，FANTASY 的 core.md:25、templates-and-review.md:14 均有条件补读。REAL 的 multi-person-scene-design.md:47 还裸引文件，professional-review-contract.md:204 列出责任资源。全文直读能看到尾段，裸文件名、目录提示和指向同一截断锚点的指令均不能保证九条路径补读 8.1–14。
- 纵向 N2D-P11-T03 的 real_action、martial_action、fantasy_action 同假与同真，固定 style_fit=false，分别返回 12830、13092。后者只多三条专业设计任务片段，均未递归执行或取得 C、A。必须实际调用横向包。

### 表 2　九条任务的资源正文基线

下表基础列为 {}、仅 complex_action=false、全部可选键显式 false 三种输入的共同结果。开启列仅 complex_action=true。数字是整次资源正文总量，序号从 1 开始。每行的条件来自 task-definitions.json，括号内为 C 条件行。

|完整任务|基础|开启|基础 A / C 序号|开启 A / C 序号|除 complex_action 外使 C 到达的路径|
|---|---:|---:|---|---|---|
|N2D-P11-REAL-T01 (5090)|40192|44190|6 / 无|6 / 10|无|
|N2D-P11-REAL-T02 (5545)|53486|57484|6 / 无|6 / 12|无|
|N2D-P11-REAL-T03 (6000)|53493|57491|6 / 无|6 / 12|无|
|N2D-P11-MARTIAL-T01 (6526)|40020|40020|6 / 9|6 / 9|required_resources 第 6395 行|
|N2D-P11-MARTIAL-T02 (7164)|49308|53306|6 / 无|6 / 12|multi_person|
|N2D-P11-MARTIAL-T03 (7806)|68383|72381|6 / 无|6 / 16|multi_person|
|N2D-P11-FANTASY-T01 (8433)|28239|32851|无 / 无|7 / 8|long_take_battle|
|N2D-P11-FANTASY-T02 (9353)|28957|33569|无 / 无|8 / 9|long_take_battle|
|N2D-P11-FANTASY-T03 (10273)|28951|33563|无 / 无|8 / 9|long_take_battle|

**顺序复核。** 以下资源短名省去 n2d-p11- 前缀，仅用于解释返回值。每行先取 production-delivery-contract 7245、本行任务正文（按表序 82/89/96/93/92/87/87/95/89）、m01 7430。再按下列顺序拼接，最后加 p11-horizontal-call-contract 3890。开启时按表插入 A、C，不重复已有项。

- REAL 和 MARTIAL 依次为 tpl-beat 408、对应包核心 5163/8097、A、tpl-shot 2194、对应包审查模块 13166/6051。武侠设计接 C。其余诊改和审查接 m09 12577，再接 professional-review-evidence 710。武侠审查还在证据之前依次有 tpl-space 599、tpl-state 763、m07 10700、world-state-contract 7018。
- FANTASY 依次为 fantasy-m01 3631、fantasy-m07 5956，诊改与审查再接 professional-review-evidence 710。证据资源出现不等于所有模式都登记诊断。
- 注册第 1307、1416 行两包审查模块依赖 A。第 1395 行武侠群战模块依赖 C。ACT 的 action_template 也单用 A（任务定义 1563、1821、2079），实测 ACT 三任务单开此键均取得 A 614 且无 C，故不能把通用尾段并入模板。玄幻 dynamic_cast 单开增加 fantasy-m02、A、tpl-vfx 共 7135，未带 C。long_take_battle 直接选两者。武侠 mixed_mechanism 单开在诊改只增 martial-m04 5196。写实 multi_person 单开只增 real-m05 9334。远程 protective_feedback 单开增加摄影反馈及特效模板等 11437，无近身专项与 C。是否另开复杂动作须按因果、焦点、节奏与负载判断。
- 混合诊改对照统一开 complex_action、cross_professional_review、upstream_recovery。写实再开 body_motion、dynamic_state，基础后依次加世界契约、m07、状态模板、real-m02、C、协作契约，共 100327。武侠再开 mixed_mechanism、body_motion，增协作契约、martial-m02、C、martial-m04，共 77478。玄幻再开 dynamic_cast、protective_feedback，增 fantasy-m02、A、特效模板、C、摄影入口和核心、逐镜模板、摄影状态与例子、fantasy-m03、反馈、协作契约，共 64487。协作契约 13078 只出现一次。这是依赖组合探针，真实事件另按事实补齐所有适用键。

## 3. 同义覆盖与精简裁决（D5、D6）

逐项比较触发、动作、例外、输出、责任方。下表“必达”限选中 C 的任务，“条件”指事实出现时补读专业正本。每包 references/templates-and-review.md 分别称写实、武侠、玄幻审查。已覆盖只认相同语义范围，不能据局部重合整节删除。

|原文与字符|逐项核对及处置|
|---|---|
|8.1，106–115，325|**必达，可概括**。第 79 行已覆盖一镜多相位及跨镜相位，不能换算数目。写实审查 133–136、武侠 56、73、玄幻 29、74 覆盖面板不授权切镜，玄幻例子限阵法。保留通用判法，动作内部变化、连续观察、面板时刻、EDIT 组接点、视频生成区间分别映射。只有实际组接才交 EDIT 定切点。|
|9，116–134，629|**必达摘要，条件补读**。第 3–6、14、48、61–65 行覆盖资产、机制、表演、路径与可见性、声音、模型及终审分工。剧本结果与导演任务冲突分开交裁定和协调。横向契约 26–55 及写实审查 289 起、武侠 89–90、玄幻 65 已覆盖只读、修订授权、定位、影响与原任务复验。压缩责任表，保留问题实体、原版和恢复位置。跨专业或授权修订开 cross_professional_review，跨任务恢复开 upstream_recovery，不能把条件协作正文算作基础必读。|
|10，135–143，303|**必达分流，条件深化**。第 14、39 行及三包核心承接动作事实。保留写实支撑与反馈、武侠关系与身法兵器、术法作用与持续状态三个分流依据，不提供招式库，不强推近身。玄幻 core.md:10、64 有混合例，但单包入口不保证读到。保留逐段标机制边界、共享同一空间和状态、不另建账。|
|11，146–148|**已有等价覆盖**。第 10、77–79、56 行分别处理日常不触发、单次不扩写和高密度不自动失败。将“焦点清楚、因果可追踪”并入第 56 行的导演意图例外，不能仅凭导演偏好豁免关键因果。|
|11，149–150（全节 197）|**必达**。写实审查 129 和状态正本覆盖画外不离场、切镜不重置、摄影运动不改路径，状态资源并非九路恒在。保留三项及生成段不决定剪辑。第 48 行只要求后态未决回源，不能覆盖所有影响剧情的缺失。须停止相关推断、标未决、交裁定，独立工作继续。|
|12，152–157，297|**删除来源署名与开发追溯，保留专业边界**。去掉 37/5/32、迁移分配、Blob SHA 叙述。删除来源项目名，不迁移至其他运行时段落。机制、摄影、模型和渲染语法归属合并到职责句。原段不在 A 或 C 中，净删量须扣回保留的专业规则，任务收益为零。|
|13，158–169，387|**七项必达，可压缩措辞**。①按触发核剧本、资产、导演、机制与状态版本。②分剧本事实、确认事实、提议、未决。③验目标、参与者、限制、空间、因果、反馈与结果。④最小减负不删剧情。⑤节奏相位无配额。⑥问题回责任源。⑦诊断只读、授权、影响、复验及恢复。第 2–7 节教方法，三包各验专属机制，均不能替代共享退出检查。按适用性验，不贴入交付。|
|14，170–172，246|**已有分工，可概括**。与第 3–6、65 行及第 9 节合并，明确共享层只作构思、因果、焦点、影视负载与协作判断。不得替代状态登记、专业决定、提示词编译、声音制作或交付验收。|

## 4. 四层判定与受控恢复（D2、D5–D7）

以下均为临时合成输入。方法阅读、获准执行、获准交付分别判断。测试文件路径相对 tests/，脚本相对 storyboard-director/scripts/。沿用既有判据名，专业判断不增设机械门。

|判据和事实源|实际机械结果|专业核查、权限和恢复|
|---|---|---|
|输入适用性，横向契约第 30 行、三包入口约第 47 行、任务 optional_context_choices|每包各三任务，独立单开 21/24/34 个键，共 237 组。缺省返回 OK，complex_action 为 unknown 并报 OPTIONAL_CONTEXT_UNKNOWN。显式假为 provided，少一条警告。CLI 每任务依次传空对象、假、真、数字 1、null、字符串 "true"、真，共 63 次。27 次非法值均退出 1，RUNTIME-DIAG-INVALID_CONTEXT，消息指向 complex_action，field 为 not_structured，actual、limit 未结构化，方法仅指总控。补正后资源与首次真相同。|总控首查类型，专业包查事实。已知关键因果被误填假也能装配成功，人工须按原事件改真重装。尚不知则查当前版本，不能用省略关掉条件或要求用户选择专业键。真实未命中才记不适用。|
|因果、负载和切镜，C 第 3–7 节及第 8.1、11 节|机械可比正文、映射和事件前态，不能判表演可信或因果可读。|人工对照：同镜三相位、反馈清楚即保留。删唯一交接原因只留震动，即使引用有效仍退回。先去无信息重复、分主次，再查观察范围和遮挡，仍读不清才拆。不得改剧情减负。|
|自修与回源，N2D-P11-M07、production_storyboard.validate、validate_segment_sources|用 test_n2d_storyboard.StoryboardStructureTests.build_payload 清首镜 state_event_refs，报 EVENT_VIEW_BACKREF_MISSING，恢复原引用后无诊断。test_n2d_p12_integration 的同一分镜首相位清 shot_refs 报 UPSTREAM_STORYBOARD_MISSING_PHASE_SHOT_MAPPING，恢复后仍传 story-old 报 STORYBOARD_SOURCE_VERSION_MISMATCH，使用 story-r2 后 OK。|有有效目标只修消费引用。源映射缺失回分镜核原事件，获准才修。复看持有者、画外延续、下一镜入口与原段，禁止删除事件迁就错误。test_atomic_state_event_preconditions 中 A 已交 B，后续仍从 A 转出报 STATE_PRECONDITION_CONFLICT，整事件不生效。|
|授权与阻塞，横向契约 48–55 及专业审查契约|按下述三组生命周期验证。拒绝无权、未更新、未复验和冒用证据。|保留原实例、镜位和问题。剧情胜负、冻结能力或重开权限无依据时只停相关内容。查遍有效输入仍缺唯一依据，或锚点损坏无合规替代，列缺项、已试路径、影响及解除条件。内存副本移除 C 标题标识后 extract 抛错，未以 A 顶替或原样重试，恢复原输入后重新取得 3998 字符，尾段缺口仍在。相同版本、字段、证据、条件和动作不空转。新增证据或合法授权后再核原门。|
|用户保留决定及阶段重算，production_validation.py:193、295、403|合成项目 line-a，缺决定时 STORYBOARD_DELIVERY_DECISION 为 UNVERIFIED，补有效仅文字决定后 PASS，但 INPUT_P10 仍报 UPSTREAM_NOT_ACCEPTED。对同一候选上游验收重算无阻塞后重跑 P11，8 项 PASS，phase_acceptance_failures 为空。|使用 test_production_acceptance_gates_728 的 user_decision，核 decision_id、key、value、scope、source=user、evidence、decided_at、revision。范围变更、撤回和伪造布尔值按该文件 53–95、189 行反例拒绝或重新裁定。未答不能以“继续”代选。此处仅测决定边界，不改附件流程。|

**恢复演练复现。** 以 test_production_runtime.py:537 的 test_horizontal_diagnosis_repair_and_review_readonly 为蓝本，在临时目录分别以表 2 三包诊改替代摄影诊改、同包审查替代剪辑审查，定位统一为 scene-1/shot-1。诊断与修订开 complex_action、cross_professional_review、upstream_recovery，审查只开 complex_action。三组均实际执行以下断言。

1. 从 N2D-P11-T05 发起 case-1，暂停于 shot-1。repair-1 未授权报 TASK_REVISION_AUTHORIZATION_REQUIRED，保留原状态。授权后仍用 r1 完成报 TASK_REVISION_NOT_VERIFIED。
2. 登记 board 新版 r2 后 recover 仍为 unverified。更新引用完成返修，父实例仍需复验。缺影响确认报 TASK_RECHECK_REQUIRED，补齐后恢复，登记独立诊断证据。另起同包审查，拿源稿充证据报 TASK_READONLY_EVIDENCE_REQUIRED，换独立证据后完成。阶段、原任务及无关未决项与起点相同。
3. 阶段复验另用 test_n2d_p12_integration.P10P11P12IntegrationTests 的 line-a，按 test_production_acceptance_gates_728.py:124–146 配置范围、授权与规格决定。依次缺失、补入 storyboard_artifact=false 的项目/阶段/工作线决定、验证上游候选，再逐次运行 validate_configured 和 phase_acceptance_failures。八项为 STATE_SCOPE、SCRIPT_INPUT、SCOPE、PRODUCTION_REQUIREMENTS、AUTHORIZATION、INPUT_P10、STORYBOARD_DELIVERY_DECISION、ARTIFACT_PROVENANCE_HEADER。

这些是分层受控实验。生命周期夹具显式传 impact_reviewed，不能证明实际影响已自动审阅。引用、状态、阶段重算分别验证，不声称同一项目端到端自动恢复。真实返修须先保留原位置，再按有效版本重跑原门，执行 project affected，核引用和前后态，重跑变更阶段全套门与受影响阶段检查，专业复验后重装原任务并续接。未知、未评估、部分完成或仅有警告均不能替代必要通过证据。未验证独立 Agent 自主回退、真实成片或项目发布。

## 5. 问题登记与测试有效性（D4–D7）

以下编号限 #796。置信度均高，状态均为 confirmed，除另注外影响表 2 九个任务。没有确认实际成片错误。

|编号、等级、维度|实证与契约差距|责任源及优先级|
|---|---|---|
|796-A，S1，D4/D5|第 2 节 C、A 均不含第 106 行后正文。尤其四类事实区分、局部停推与继续、完整退出检查没有统一装配保证。逐条覆盖见第 3 节。|优先修共享正本排布及回归断言。所有选 C 的路径受影响，模板单用者应隔离。|
|796-B，S2，D2/D3/D6|入口称省略表示或视为未触发，横向契约只准已判不适用才省略，实际脚本仍报 unknown。武侠入口“仅在”跨专业开关时装协作契约又列回退键，实测单开回退同样装入。|暂缓。三包入口各按职责澄清，先查事实再传布尔值，不能用缺省代表排除。协作两键独立。无需把专业判断改成用户决定。|
|796-C，S2，D4/D7|第 4 节 27 次拒绝正确，结构化诊断缺字段值、允许值与专业方法。属于定位不足，未观察到非法值放行。|制作总控 task 可选键校验与 production_gate_contract.py。暂缓，超出 #742 文档精简权限。|
|796-D，S2，D7|tests/test_n2d_resources.py:1849–1898、1931–1976、2109、2418 检查条件、模板字段、依赖和旧注释式标记。tests/test_p11_specialist_integration.py:179、218、266、289、482、508 检查组合、负例、唯一性和不派发。均未保证 C 取得尾段有效规则。|随 A 增九路正文、模板隔离及专业正反例。保留旧断言，增加对实际 Markdown 标题的检查。|
|796-E，S3，D6|第 152–157 行开发来源计数与迁移审计残留。只影响全文读者。|随 A 清理。按用户纠正，撤销治理设计第 2 项中的署名保留要求。tests/test_n2d_storyboard.py:99–106 强制来源名和旧标题，须同步删除该特例，让原禁止项检查覆盖全文。|

## 6. 后续独立实施设计与退出条件

**推荐第一批只修共享正本和测试。** 另立工单，经确认后改第 2 节正本、tests/test_n2d_resources.py、tests/test_p11_specialist_integration.py 和 tests/test_n2d_storyboard.py（仅撤销来源特例）。先用表 2 证明新断言能在旧基线失败。把第 3 节保留的单位边界并入相位，停止反例并入适用性、因果及负载，责任与混合处理并入入口，七项检查放在实际模板锚点之前。将模板独立正文置末，逐字保留 A 的 614 字符及原有指导。按同义裁决缩短枚举与重复解释。禁止改模板字段、注册、任务路由、脚本、用户选择、作品或另建文件转移正文。

|方案|可量化影响|裁决|
|---|---|---|
|只删迁移叙述|全文减少实际删除量，九路均节省 0|无法修 A|
|打开 C 嵌套提取|用 extract 对原字符串传 True 实测 C=6996，加依赖 A=7610，较 4612 增 2998，其中 614 重复|拒绝。也不得扩大 A，避免 ACT 及普通任务误读|
|整段前移，未做精简|理论多 2384，含开发叙述。仅排除整个第 12 节仍多 2087 |只能作为成本对照|
|同文件整合，模板置末|以保留方法新增量 R、原 C 中同义压缩量 S 单列，含 C 路径净变化 R−S，无 C 路径 0|推荐。要求 R≤S，C≤3998，A 不变，分镜包净减，入口不增。若损失规则才能达标，撤回该删项并提交具体差额裁定，不自行放宽 #742|

**已确认的范围。** 后续仅治理 `storyboard-development` 的共享动作方法和直接相关测试（796-A、796-D、796-E）。`fantasy-combat-design`、`realistic-combat-design`、`martial-combat-design` 仅用于消费者兼容性验证，不修改其入口、资源或任务定义。796-B、796-C 暂缓，不拆单、不实施，不作为本批验收条件。

### 可复验命令与判退

在仓库根使用 Python 3.12，以下为本基线读数复现。实施后按新位置比较内容，禁止把旧缺口固化为成功断言。

```bash
export PYTHONPATH=.agents/skills/storyboard-director/scripts
python - <<'PY'
from production_resources import task
from pathlib import Path
f = Path(".agents/skills/storyboard-development/references/combat-construction-and-load.md").read_text()
lines = f.splitlines(True)
for package in ("REAL", "MARTIAL", "FANTASY"):
    for i in (1, 2, 3):
        t = f"N2D-P11-{package}-T{i:02}"
        keys = task(t)["optional_context_choices"]
        for ctx in [{}, dict.fromkeys(keys, False), {"complex_action": False},
                    *({k: True} for k in keys)]:
            result = task(t, context=ctx)
            rows = result["resources"]
            bodies = {r["id"]: r["content"] for r in rows}
            assert len(rows) == len(bodies)
            print(t, ctx, sum(map(len, bodies.values())), list(bodies))
            for key, expected in [("combat-construction-and-load", lines[:90]),
                                  ("tpl-action", lines[90:105])]:
                if "n2d-p11-" + key in bodies:
                    assert bodies["n2d-p11-" + key] == "".join(expected)
PY
python -m unittest discover -s tests -p 'test_p11*.py'
python scripts/validate_skill_references.py --repo .
python scripts/audit_parallel_orchestrators.py
python scripts/validate_skills.py --repo . --report-dir "$(mktemp -d)"
python -m unittest discover -s tests
git diff --check origin/main
```

用临时 JSON 文件逐例写入第 4 节的输入，执行 `python .agents/skills/storyboard-director/scripts/production.py task N2D-P11-REAL-T01 --context "$file"`，逐一换成表 2 的任务号。比较退出码、diagnostics、result.context_evaluations、warnings 和每个资源的 id 与 content。补测第 2 节组合、ACT 单用模板和纵向四键。恢复实验依第 4 节同一夹具重跑。

**逐项判退。** 任一原触发路径丢失，未触发路径误加方法，A 改字或重复，旧版证据放行，省略当否，面板自动切镜、画外重置、静态术法强加近战、停掉无关工作，均退回责任源修正。逐路对照原始版本、专业判据和 LF 数量，确认运行时无来源署名及迁移审计叙述，七项专业检查仍在。测试、专业复核与用户批准分别留证，未满足前不交付运行时变更。
