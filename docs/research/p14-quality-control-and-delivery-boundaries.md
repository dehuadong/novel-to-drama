# P14 全流程质检、连续性与交付边界专项研究

2026-12-23 · #988 · [整改设计](../implementation/p14-quality-control-and-delivery-separation-design.md) · [前期 E01—E13](production-stage-method-equivalence.md)

## 1. 先纠正两个判断

本仓基线 592c65cc。P10—P13 已有正式产物契约，是否达到可直接生产的质量仍要逐件实读。P14 的六节索引本来就只引用源稿。登记签收路径调用校验器，未见它强制输出另一套模型正文。真正的重复风险来自把“必须展开”解释为再次创作，以及独立编译接口、项目登记、对外导出三种用途没有讲清。删除整个 package 路径会误删覆盖核对和用户签收前置。

参考版本 cbc8e437。质检、交付整理均存在。建议吸收专业复核、证据分层、定向返修与内部资料隔离。保留本仓分集正本、总索引和用户指定的独立总审。研究中的外部链接只用于开发取证，生产技能须内置方法。

## 2. 参考库从专业判断追到实际核销

|工作和时点|必读与操作|实物、检查及局限|
|---|---|---|
|开工到交稿|[总控](https://github.com/lixiaoxiao9888-create/manju-laoli-skill/blob/cbc8e437bf3404b8dad4c0694977e1b954f08127/short-drama-director/SKILL.md#L322)定范围和导演意图，P5 反查意图在实稿中的兑现|[契约脚本](https://github.com/lixiaoxiao9888-create/manju-laoli-skill/blob/cbc8e437bf3404b8dad4c0694977e1b954f08127/short-drama-director/scripts/audit_contract.py#L91-L112)按模式列应交。全流程与精简交付条目不同，不能用精简档证明全流程|
|P3 设计、P4 落位、P5 复查|[剪辑转场模板](https://github.com/lixiaoxiao9888-create/manju-laoli-skill/blob/cbc8e437bf3404b8dad4c0694977e1b954f08127/sd-qc-engine/references/editing-transition-gate.md#L101)按叙事动作排切点，核段界、动作相位、对白换气与接续。[声音模板](https://github.com/lixiaoxiao9888-create/manju-laoli-skill/blob/cbc8e437bf3404b8dad4c0694977e1b954f08127/sd-qc-engine/references/sound-design-template.md#L47)分清人声、环境、动作声与音乐|用实际镜行、段时窗和声画关系回查计划。沿用本仓模型登记上限，不移植参考模板固定秒数|
|逐场、跨段、跨集|[连续性模板](https://github.com/lixiaoxiao9888-create/manju-laoli-skill/blob/cbc8e437bf3404b8dad4c0694977e1b954f08127/sd-qc-engine/references/continuity-ledger.md#L60)先记人物、场景、时间入口，再记变化与出口，逐对追查人物消失、持物和方向漂移|[质检入口](https://github.com/lixiaoxiao9888-create/manju-laoli-skill/blob/cbc8e437bf3404b8dad4c0694977e1b954f08127/sd-qc-engine/SKILL.md#L62-L87)按素材形态比文字或实际图像。无图可核文字，不能报告看图通过|
|素材接线|从投喂稿逐编号回查图号、使用段、控制和排除内容，再正查计划被哪一镜消费|[CT6-WIR 与 CT6-LED](https://github.com/lixiaoxiao9888-create/manju-laoli-skill/blob/cbc8e437bf3404b8dad4c0694977e1b954f08127/short-drama-director/scripts/audit_contract.py#L466-L482)查结构信号，完整档核连续性，按交付档筛选。不能据此断言人偶对应正确或实际跑过机检|
|出稿和恢复|[操作卡](https://github.com/lixiaoxiao9888-create/manju-laoli-skill/blob/cbc8e437bf3404b8dad4c0694977e1b954f08127/sd-qc-engine/references/machine-check-manual.md#L293)配合[投喂检查器](https://github.com/lixiaoxiao9888-create/manju-laoli-skill/blob/cbc8e437bf3404b8dad4c0694977e1b954f08127/short-drama-director/scripts/validate_prompt.py)与契约核销，两者分别查投喂内容和应交对象|[验收表](https://github.com/lixiaoxiao9888-create/manju-laoli-skill/blob/cbc8e437bf3404b8dad4c0694977e1b954f08127/sd-qc-engine/references/stage-acceptance-table.md#L34-L42)要求实跑结果、未决与人工项。失败回责任源，警告修复或留判定依据，局部、联动、全量复查|
|发布|[交付复盘](https://github.com/lixiaoxiao9888-create/manju-laoli-skill/blob/cbc8e437bf3404b8dad4c0694977e1b954f08127/short-drama-director/references/delivery-pitfalls.md#L11-L27)记录一次 15 文件、10 目录的负例，限制散装正文，区分工作台伴生件|[同源导出](https://github.com/lixiaoxiao9888-create/manju-laoli-skill/blob/cbc8e437bf3404b8dad4c0694977e1b954f08127/short-drama-director/scripts/project_bundle.py)是可选工具。参考库件数、旧锁名与合册方式不充当本仓硬约束|

不能把质检技能名称中的成片二字视为已看过成片。参考库也将机器、语义和人工媒体分开。其[技能边界](https://github.com/lixiaoxiao9888-create/manju-laoli-skill/blob/cbc8e437bf3404b8dad4c0694977e1b954f08127/sd-qc-engine/SKILL.md#L14-L21)明确旧生产包校验脚本未随包迁移，手册清单不能算已经运行的检查。本次读到的是脚本、模板和复盘，未取得同一参考项目全部 P5 原始输出，未宣称完成参考库实片复验。

## 3. 本仓从生产者到消费者

|入口|交到 P14 前应已具备|遮住其他文件后的抽查及失败去向|
|---|---|---|
|[视觉资产](https://github.com/dehuadong/novel-to-drama/blob/592c65cc8a363b93941b191c3337d95331c19cbf/.agents/skills/visual-asset-prompt-design/SKILL.md#L79)|清单、风格、人物场景道具图号及逐图正文|单独取一图出图块，查主体、视图、继承、背景与排除项。缺实际描述回 P10|
|[分镜](https://github.com/dehuadong/novel-to-drama/blob/592c65cc8a363b93941b191c3337d95331c19cbf/.agents/skills/storyboard-development/SKILL.md#L122)|逐场镜序、时窗、状态与适用附件|核每个段界的进出动作、空间和听者反应。#970 全段生产板是待实施目标，不能提前计入覆盖|
|[视频](https://github.com/dehuadong/novel-to-drama/blob/592c65cc8a363b93941b191c3337d95331c19cbf/.agents/skills/shot-prompt-design/SKILL.md#L68)|逐段正文、接线、预演|只给实际正文和获准素材，能否辨认谁在何处做什么、谁发声、末态如何。缺格、错槽或依赖流程代号回 P12|
|[声音](https://github.com/dehuadong/novel-to-drama/blob/592c65cc8a363b93941b191c3337d95331c19cbf/.agents/skills/audio-editing-design/SKILL.md#L21)|声音身份、朗读块、声音事件与剪辑计划|原句、说话人、时窗与 P12 对读，查重复发声、声桥和替代依据。计划不证明已听审|

[登记路径](https://github.com/dehuadong/novel-to-drama/blob/592c65cc8a363b93941b191c3337d95331c19cbf/.agents/skills/storyboard-director/references/p0-production-contract.md#L55-L63)与[终审模板](https://github.com/dehuadong/novel-to-drama/blob/592c65cc8a363b93941b191c3337d95331c19cbf/.agents/skills/ai-production-prompt-development/references/prompt-assembly-and-review.md#L155-L176)规定六节索引、九项审查和分离的机器记录。上游能独立用不等于邻段能接上。P14 应专查跨对象关系。

## 4. 调用链与可复现问题

- [五任务](https://github.com/dehuadong/novel-to-drama/blob/592c65cc8a363b93941b191c3337d95331c19cbf/.agents/skills/storyboard-director/references/task-definitions.json#L1384-L1458)串行，对照[注册表](https://github.com/dehuadong/novel-to-drama/blob/592c65cc8a363b93941b191c3337d95331c19cbf/.agents/skills/storyboard-director/references/resource-registry.json#L610-L655)和[入口](https://github.com/dehuadong/novel-to-drama/blob/592c65cc8a363b93941b191c3337d95331c19cbf/.agents/skills/ai-production-prompt-development/SKILL.md#L20-L44)。第三项只声明自身任务与方法，第四项再装配视频资源及模型适配。新接线职责必须同步调整第三项的实际装配。
- [独立输入路径](https://github.com/dehuadong/novel-to-drama/blob/592c65cc8a363b93941b191c3337d95331c19cbf/.agents/skills/storyboard-director/scripts/production.py#L505-L510)调用 [compile_package](https://github.com/dehuadong/novel-to-drama/blob/592c65cc8a363b93941b191c3337d95331c19cbf/.agents/skills/ai-production-prompt-development/scripts/production_package.py#L522-L540) 拼批次，成功仍为 NOT_ACCEPTED。项目[登记路径](https://github.com/dehuadong/novel-to-drama/blob/592c65cc8a363b93941b191c3337d95331c19cbf/.agents/skills/storyboard-director/scripts/production_compile.py#L461-L543)从实物取块、重建目录与目标映射，直接调 validate_package。[签收前复算](https://github.com/dehuadong/novel-to-drama/blob/592c65cc8a363b93941b191c3337d95331c19cbf/.agents/skills/storyboard-director/scripts/production_validation.py#L198-L233)复用登记路径，[用户决定](https://github.com/dehuadong/novel-to-drama/blob/592c65cc8a363b93941b191c3337d95331c19cbf/.agents/skills/storyboard-director/scripts/production_validation.py#L377-L410)另核冻结对象。不能把编译成功等同于签收。
- **高 · 已复现 · 多段证据未传递**。[判据](https://github.com/dehuadong/novel-to-drama/blob/592c65cc8a363b93941b191c3337d95331c19cbf/.agents/skills/ai-production-prompt-development/scripts/production_package.py#L496-L511)要求多个 generation_segment 有 continuity_review。登记路径重建 package_input 时没有传入此字段。存在证据也可能无法抵达判据。不能通过删掉第二段或自动构造“通过”消除错误。
- **高 · 已复现 · 责任误指**。下述登记命令返回 PACKAGE_STRUCTURE_INVALID，消息 CONTINUITY_REVIEW_REQUIRED，gate_id 却为 P13-AUDIO-SCHEMA，引用声音方法。可能把返修送错阶段。错误归属仅就此命令实测，不外推所有入口。
- **中 · 契约歧义**。[独立执行稿方法](https://github.com/dehuadong/novel-to-drama/blob/592c65cc8a363b93941b191c3337d95331c19cbf/.agents/skills/ai-production-prompt-development/references/prompt-assembly-and-review.md#L125-L137)允许派生，终审又要求只引用。明确“独立可用”由上游落实，提取只读，导出另触发。
- **高 · 待联验**。跨集末首边、全量生产板、融合图与实际离线导出尚缺同一两集项目贯通证明。不能从单段结构测试推定通过。

## 5. 实验记录

在对应 main 的技能、测试、项目模板和脚本逐文件 Git blob 比对后执行。仅使用临时合成项目。

1. [相邻段夹具](https://github.com/dehuadong/novel-to-drama/blob/592c65cc8a363b93941b191c3337d95331c19cbf/tests/test_p11_p14_continuity_b.py)的 boundary_setup() 直接校验为 OK，编译结果 NOT_ACCEPTED。仅去除 continuity_review 后为 ERROR，诊断 CONTINUITY_REVIEW_REQUIRED。
2. 用[登记集成用例](https://github.com/dehuadong/novel-to-drama/blob/592c65cc8a363b93941b191c3337d95331c19cbf/tests/test_n2d_p12_integration.py#L269-L317)保留原缺预演负例并补齐预演。在内存扩展同一视频稿，复制正文块并登记独立 SEG000002，加入引用、目标与映射。运行原 compile package 登记命令，退出 1，出现上节两项诊断。再给清单 payload 加入空 ordered_nodes 和 pairs 的 continuity_review，仍报缺整个字段。空内容故意无效，传递成功应进入内部结构检查。该夹具只验证传参和诊断，未证明两个段的专业质量。
3. 基线 unittest 两组通过 105 + 76 项。第一组 test_n2d_package、test_p11_p14_continuity_a、test_p11_p14_continuity_b、test_production_acceptance_gates_728、test_i03_delivery_contract、test_delivery_init、test_task_contract。第二组 test_n2d_p12_integration、test_multi_episode_layout_717、test_artifact_header_gate_740、test_i03_end_to_end。均从 tests 加载。单段登记和直接多段测试分开通过，不覆盖上述交叉路径。未改仓库测试，非全量 CI 或真人审片。
