# P10 机械门禁与专业方法协同审查

[专项工单 #773](https://github.com/dehuadong/novel-to-drama/issues/773) · 父 #742 · 基线 `17aa8e2467b69527a160099d38cb8ed9afdcb4f4` · 前序 #768 已关闭，#772 仅合入验收报告，#769–#771 仍待处理。

**结论：部分闭环，暂不能认定自动恢复通过。** 可以复现拒绝、按事实修正和原对象重跑。实际诊断出现错误责任人、状态冲突和笼统方法指引。现有上位规则足够明确，先修运行时接线与测试；不需要重写 AGENTS.md，也不应靠添加视觉关键词门禁补救。

## 1. 依据与验证边界

[AGENTS.md 第39–54行](../../../AGENTS.md#L39-L54) 要求实际装配、可定位诊断、四类处理和原门复验。[既有门禁设计 §2.2](../../implementation/production-gates-and-decision-rights-design.md#22-不能把门禁失败直接当不能修) 明确失败不能直接转为追问或停止。该设计第72行要求变更后还要复核受影响引用、连续性和阶段全套门禁。

以下 V 指 `.agents/skills/visual-asset-prompt-design`，D 指 `.agents/skills/storyboard-director`。按 [七维框架](../../standards/skill-system-comprehensive-audit-framework.md) 只追 P10 及直接接口。未审计全部 P11–P14 门禁。所有注入在合成数据或临时目录中执行，未修改项目、状态、测试或技能。分开记录四种证据：

1. 规则和登记存在。
2. 实际 task 返回方法，或入口明确要求另读。
3. 人工指定修正后，相同 CLI、对象和作用域可重跑。
4. Agent 独立找到责任源、完成授权修订、复验和恢复。第 4 层未运行独立 Harness；第 3 层成功不可外推为第 4 层通过。

## 2. 规则与执行追踪

|维度|对照及实测|判断|
|---|---|---|
|D1 能力|V/SKILL.md:1–15、137–165，静态资产归 P10，入口导演事实归 P11，视频引用归 P12。|职责明确，兜底分派偏离，见 #774。|
|D2 纵向|D/SKILL.md:84–102，V/references/asset-sheets-and-isometric-blocking.md:63、69，规定缺事实回导演、缺目标回 T04、复验后恢复。|存在恢复规则，未证明自动执行。|
|D3 路由|“门口人偶位置变了”先比对 P11 当前状态和已登记白模；“本段挂错图”先核对段引用。对相同视频段分别注入这两类差异。|两种错误被交给同一技能，见 #774。自然语言仅作人工推演。|
|D4 装配|V/SKILL.md:78–85；T04/T05 缺 standing_white、显式关、显式开实测。结合 tests/test_p10_resources.py 的资源完整性、变体和前置筛查回归。|缺键拒绝有效，缺键时还需指向前置判据，见 #776。|
|D5 专业规则|M03 和白模模板控制版式，M08 控制几何，M07 负责接线，M10 指导适用衍生，M09 及共享转译区分基准、证据和正文。|专业判断仍须进行。模板双来源遗留问题见 #769，排序诊断见 #775。|
|D6 责任与事实源|D/scripts/production_gate_contract.py:41–112，先查登记，兜底先按 code 前缀，再按操作提示；D/scripts/production_records.py:750–761 比较入口与目标。|差异码证明不一致，单凭前缀不能推断错误在哪一侧。|
|D7 有效性|tests/test_production_gate_registry_728.py 验证登记和输出键；test_production_acceptance_gates_728.py 验证真实门禁重算；test_style_confirmation_guard_710.py 防止把 Agent 推荐记为用户确认。|字段齐全、编译成功、阶段接受和专业合格是四种不同结果。还缺下列跨步骤断言。|

基线执行 `python -m unittest discover -s tests -v`，851 项通过。此结果不覆盖新增的临时故障注入，后者见第 3 节。

开发侧 `docs/implementation/production-gate-registry-728.json` 和运行侧 D/references/mechanical-gate-contract.json 各 29 条，gate_id 集合一致。开发侧有审查、实现和测试定位，运行侧仅六类契约字段，不能直接搬入开发记录。仅 STYLE-RECOMMEND-UNRANKED 明确登记在 V 名下；通用门也会处理 P10。旧码兜底为 RUNTIME-DIAG-*，按 D/references/production-cli.md:102 允许存在。问题是关键分支中具体方法或责任失真，不能把所有兜底一概判错。

## 3. 故障注入与同门重跑

下列命令以 D/scripts/production.py 为入口。compile image 以 schema_version=1 的 JSON 输入。成功只表示本次操作返回 OK。未以模拟文本、虚构用户选择或单次编译结果登记 accepted。

|入口与注入|实际诊断|修正与复验结果|
|---|---|---|
|task N2D-P10-T04、T05，取 tests/test_n2d_resources.py 的 task_context 默认值，删 standing_white|CONTEXT_REQUIRED，具名 TASK-CONTEXT-REQUIRED，message 给出键名，field 为 not_structured|分别显式传 false、true 均能装配，对应不含、包含站位模板。真实取值须来自 WHITE-CHECK，不能用 false 消错。|
|WHITE-BLOCK 基础模式，values 为空；另用完整值加 64 个 0 作为过期 template_sha256|INVALID_OR_MISSING_SLOT 指出首个空间槽；STALE_TEMPLATE_VERSION 触发拒绝|按 compile_template 枚举必填槽并以合成值试跑，重新读取当前模板摘要并显式提交，得到 OK、NOT_ACCEPTED。未模拟正式版本迁移，不删除摘要绕过。|
|衍生 WHITE-BLOCK，仅删 blocking，原样连续提交两次|两次 INVALID_DERIVATIVE_VALUES，列出全部六个字段，不区分缺项|补回合成入口站位，同门 OK，依赖 DECLARED_ONLY，专业状态 NEEDS_REVIEW。重复提交未改变结果。|
|同一衍生目标去掉母版 references|DERIVATIVE_REFERENCE_REQUIRED|恢复同 ROOM-A 的 planned 场景母版后可编译；未解析项目引用，不能声称已绑定或已验收。|
|WHITE-BLOCK 引用卡 09，提交 color 候选|WHITE_MODEL_STYLE_TRANSLATION，责任错误指向 P11|改用该卡允许的 negative_constraints 和正文实际片段“不增加其他人偶”，返回 EVIDENCE_MATCHED、NEEDS_REVIEW。测试只验证类型及匹配，不评价艺术语义。|
|tests/fixtures/p10_style_translation_execution.json 首例，把 translated_text 换成正文没有的表达|STYLE_TRANSLATION_NOT_IN_PROMPT|还原原始证据为 MATCHED；删除整个证据列表字段得到 MISSING。两者均 NOT_ACCEPTED，不得把后者当修复。|
|style recommend --media live_action --task 无打斗仙侠文戏|主 CLI 与 V/scripts/style_library.py 两入口均为 PARTIAL、UNRANKED、decision_required=false，内层 FAIL|元数据不能排序时，按选型文档第38行查看卡片并继续专业比较，不假造得分或自动确认。未实际代选。|
|style recommend --media animation_2d --selected-id 09|NEEDS_DECISION，SELECTED_MEDIA_CONFLICT，decision_required=true。内层 FAIL 且 reason 为空|先核实输入及既有授权；确属用户已选卡和媒介冲突才请求取舍。没有代填决定，不记通过。|

衍生最小复现取 tests/test_n2d_templates.py 的 test_white_derivative_professional_fields 同类输入。template_id=WHITE-BLOCK，creation_mode=derivative，asset_id=ROOM-A，参考 asset=ROOM-MASTER、role=继承空间几何、status=planned、template_id=SCENE-MASTER、asset_id=ROOM-A。values 依次取 changes=移动门口人偶、composition=正交轴测、people_count=一人、blocking=青色人偶在门内，桌以南面北、prop_positions=桌上杯子、cutaway=保留边界。仅作结构探针，不能交付。

### 同一 P12 对象的两条回退路径

使用 tests/test_p12_deliverable_contract.py 的 WhiteBlockContractTests.setUp 创建临时工作线，先运行 compile video，固定 artifact=p12-video、record=SEG000001、配置和工作线。用夹具 rewrite 维护成对文件与摘要，每次仅改一个来源。两次均在恢复该源后再次调用原命令，并对比完整 prompt。

|改动|返回|实际应处理者|恢复结果|
|---|---|---|---|
|只把生成段 white_block_checks[0].entry_white_ref 换成 p10-white / SCENE-1-EMPTY|WHITE_BLOCK_ENTRY_TYPE_MISMATCH，owner 为 storyboard-development|已存在正确站位目标，P12 修正当前段接线，无须改导演事实|恢复原段引用后 OK，正文逐字一致|
|只把 p11-board 首位人物的 location_anchors 改为中央木桌、北侧门|WHITE_BLOCK_ENTRY_STATE_MISMATCH，同一 owner|本例注入点是 P11；若变更有正式依据，应保留新事实并检查是否缺匹配目标，不能为通过而撤销合法变更|恢复夹具原事实后 OK，正文逐字一致|

上述是受控还原，不是授权历史版本回滚的示范。未演练真实上游重开、生成新图号和全阶段再接受。若已确认入口找不到有效白模，按原有 M08 增补段返回 T04 建立或修订目标，登记后再校验消费段。

## 4. 去重问题及处理顺序

### #774 · S1 confirmed · D1/D3/D6 · 优先纠正责任分派

D/scripts/production_compile.py:64–65 校验 P10 白模证据；production_gate_contract.py 的 WHITE_ 前缀先于 compile.image 的 owner 提示，导致转向 storyboard-development/SKILL.md。P12 引用错误也可能误派。优先用具体判据和消费对象定位，区分本地接线、目标缺失与导演事实变化；证据不足时给出核对顺序，不自动修改上游。禁止将全部 WHITE_ 改指 P10。补入两条同段复验及白模证据正反例，断言责任和方法。

### #775 · S2 confirmed · D5/D7 · 统一推荐状态的行动含义

V/scripts/style_library.py:327–338 追加 code，D/scripts/production_gate_contract.py:90–112 缺状态时默认 FAIL。UNRANKED 的具名判据为 PARTIAL，诊断却要求继续专业评估并同时报告 FAIL。两类推荐异常 reason 为空，但 result.reason 仍有原因码。现有 tests/test_n2d_style_task_assembly.py 主要检查外层、决定标记及 code。补查两入口内外层一致性、实际原因、保留决定和下一动作。避免把未排序当作通过、硬停或必须追问。未证实真实 Agent 已因此中止。

### #776 · S2 confirmed · D2/D4/D7 · 提供可执行的返修入口

通用任务提示提到 storyboard_artifact，不能指导白模筛查。图像错误常仅指向 V/SKILL.md 和错误码，实际可确定的缺项未结构化。按 operation、template_id、创建模式和失败字段给出真实定位，保留无法取得的值为未知。以现有 required_method 定位 WHITE-CHECK、M08、模板锚点、M07、对应对象方法或共享转译；按证据选择，不要求所有错误重读全部模块。补测仅缺一项、错误引用、过期版本、重复失败和修后恢复。模板自身损坏不得归咎于使用者缺少专业事实。

## 5. 给 #769 的设计输入及复验条件

- **本地自修**。已确认事实完整、仅变量或接线错误时，保留对象、版本和未改范围，按需补齐，再用原参数范围重跑。不能将已有证据删成 MISSING、把 true 改为 false 或更换目标消错。
- **回责任源**。先核对版本和实际差异。缺导演事实回 P11，缺资产目标回 P10。已接受产物变更服从重开授权，不能改状态冒充接受。源修复后按依赖检查引用、连续性和阶段门，再返回原消费对象。
- **请求用户决定**。仅对真实保留事项或授权变更提问。专业字段可由已有事实确定时自行处理。已有推荐不等同于用户决定。
- **确认阻塞**。同一对象、版本和错误在输入无变化时，不盲重试。报告证据、已尝试路径、缺失条件和恢复位置，暂停受影响对象。没有依据证明已有通用防循环机制，也未观测到 Agent 无限循环。
- **模板边界**。#769 负责 Markdown 固定片段唯一来源及结构装配，脚本检查缺失、重复、版本、引用与渲染一致性。缺共享片段时指向模板维护，不让创作 Agent 在变量里补抄固定项。画面是否恰当需按专业方法审阅。以修改共享片段后两种输出同步、专用片段不串入为回归，不用“纯白”关键词作生产语义判据。

建议先处理 #774，#775 与 #776 分批验证，#769 设计引用这些接口边界。沿用现有状态和门禁登记，无新增台账。每批都要核实错误的定位、方法实际可达、修正前后结果和恢复目标。独立 Agent 场景还须观察是否正确分类、是否跳步、是否回到原对象；缺轨迹时保留未验证结论。
