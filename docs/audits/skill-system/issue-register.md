# 技能体系全量审查问题总登记

- 文档类型：专项审查结果与问题追踪记录
- 审查框架：[`docs/standards/skill-system-comprehensive-audit-framework.md`](../../standards/skill-system-comprehensive-audit-framework.md)
- 审查分支：`research/comprehensive-skill-system-audit`
- 记录原则：本文件只维护问题登记、证据索引和跨批次状态；每批具体审查过程与结论分别保存在独立批次报告中
- 当前状态：审查进行中；不得将已完成的批次静态核对等同于七维全量审查完成

## 1. 当前问题登记

| ID | 维度 | 初步发现 | 状态 | 严重度 |
|---|---|---|---|---|
| AUD-D5-001 | D5/D7 | 人物四格/八格规则存在明确文本冲突及前置条件缺口：`visual-asset-prompt-design/SKILL.md`、`asset-image-layout-and-purity.md` 规定四格为身份母版、八格为额外细节板且不能替代四格；`style-library/translation.md` 却写“四格/八格用户选型互斥”。任务定义将char-4、char-8、none设为单值选项，模板编译器也按单个模板ID编译；这本身可以支持先有四格、再单独生成八格，但当前任务契约没有要求选择char-8时必须核实对应四格母版已存在或已规划，测试也没有验证这一前置条件 | resolved | S1 |
| AUD-D4-001 | D4 | P10技能正文要求人物、场景、道具衍生提示词编译及验收调用N2D-P10-M10（`master-reference-derivative-prompt-examples.md`），但当前资源注册表只有P10-M01—M09，任务定义也未装配M10 | resolved | S1 |
| AUD-D7-001 | D7 | 当前跨阶段路由fixture覆盖P10—P14常见请求，但未覆盖P7—P9同等粒度的任务对象路由 | resolved | S2 |
| AUD-D6-001 | D6 | 总控SKILL、workflow-anchors和phase-validation-spec的职责边界未完整写清：总控维护阶段调用路由及摘要表，workflow-anchors维护阶段/技能/入口/任务范围映射、生命周期与阶段输入输出/退出条件，phase-validation-spec只维护状态/验收纪律及内容审查清单；三处重复阶段映射和摘要尚未声明唯一事实源，且总控与workflow-anchors均把详细阶段契约指向phase-validation-spec，而phase-validation-spec又明确把具体工作内容指回workflow-anchors，形成职责指引循环和错误定位 | resolved | S2 |
| AUD-D6-002 | D4/D5/D6/D7 | 历史问题：P9 screenplay-writing.md与p9-editorial-pipeline.md曾重复维护改编授权、编辑/修订顺序、连续性审读清单及剧本验收。I11-07复核当前集成分支：screenplay-writing已收敛为创作/润色方法并明确委托编辑流程；p9-editorial-pipeline维护T01—T08流程，主技能仅保留入口摘要和防错提示；改编决定由P6用户决策承载。历史重复已消除，主事实源及引用边界明确 | resolved | S2 |
| AUD-D6-003 | D6 | `scripts/validate_witness_fidelity.py` 是未被当前技能、脚本README或项目核验入口引用的WUGUO/40回专用转录一致性工具，默认路径仍使用`digital-witnesses/wuguo`及`authoritative-text/san-sui-ping-yao-40-wuguo-v0.1`；与当前通用P1边界及既有用户决定存在潜在冲突，需确定其归档/删除/隔离策略 | resolved | S2 |
| AUD-D6-004 | D6 | `docs/audits/skill-system/README.md`的批次报告索引只列到第九批，但仓库已存在第十至第十四批专项审查报告；审查成果已落盘却未进入目录索引，容易导致续接会话误判审查进度。需补齐第十至第十五批报告索引并建立后续批次同步规则 | resolved | S2 |
| AUD-D4-002 | D4 | P9-T01—T08详细锚点存在，但主技能任务链到详细执行章节的定位闭环仍需逐项核验；不能把已有锚点误报为不存在 | resolved | S2 |
| AUD-D4-003 | D4 | P12-T01要求执行模型适配，且当前项目已确认使用Seedance 2.5全能参考；任务定义只装配P12-T01、M01、M02，没有装配已登记的`n2d-p12-adapter-seedance25`。`test_p12_seedance_adapter_registered_separately`只验证可单独读取，任务资源测试也未把适配器纳入T01实际装配，故默认P12任务上下文缺少专用适配契约 | resolved | S2 |
| AUD-D4-004 | D4 | P11-T02负责空间/人物初态及道具交接；M02明确要求道具实例、持有者、手位及前后状态事件按M07模板记录，M03也要求交接后持有状态明确，但T02 required_resources未装配M07，已确认T02状态事件设计缺少其引用的专业事实源。T03-M04对M01镜头取舍职责的引用属于前置任务产物继承问题，结合AUD-D4-010判断，不据此要求无条件重复装配M01 | resolved | S2 |
| AUD-D4-005 | D4/D7 | `n2d_resources.task()` 返回依赖任务ID顺序，但只装配当前任务的required/conditional resources，不自动合并依赖任务的资源。需确认执行协议是否要求调用者显式执行/读取依赖任务，及局部任务路由是否能安全处理该约定 | resolved | S1 |
| AUD-D4-006 | D4 | P13-M04将P12-M07作为P12段内声音事实源，并在需要统筹音乐时引用P13-M03的Cue；但P13-T04只装配T04/M04。P14-M01/M04也引用P11-M07、P12-M07及P13-M01—M04。需明确专业模块条件加载与项目源记录按需查询的边界，避免将全部跨阶段模块无条件塞入任务 | resolved | S2 |
| AUD-D4-007 | D4 | workflow-anchors.md正式列出P6-T01—T04，并规定任务锚点必须标记实际执行小节；但总控SKILL.md仅在N2D-ENTRY-P6之后以普通项目符号列出四个任务，没有对应任务锚点注释或独立可定位小节 | resolved | S2 |
| AUD-D4-009 | D4 | 旧项目核验器将部分P1检查定位到历史N2D-P1-T07；该核验器及旧任务契约已退役，不属于新版项目入口或验收流程，无需修复 | not_an_issue | S2 |
| AUD-D4-010 | D4/D3 | P10—P14任务定义采用线性前置依赖链；`task()`会返回当前任务所有前置任务的dependency_order，但不读取项目任务/产物状态判断哪些已完成，也不区分“验证既有前置成果”与“重新执行前置任务”。实现只按当前任务的required/conditional资源装配，不自动合并前置任务资源；调用者必须理解dependency_order并另行判断前置成果/资源是否已满足。与局部修订只执行必要任务的要求之间仍缺少状态解析与资源继承契约 | resolved | S1 |
| AUD-D4-011 | D4/D7 | 旧布局核验器的`TASKS`常量未跟随当前阶段任务扩展；旧核验器已退役，不作为当前任务覆盖或交付验收依据，无需修复 | not_an_issue | S2 |
| AUD-D4-012 | D4/D5 | P10-T04在横向路由中按对象选择模块：场景母版RT-03不列M05道具模块，单独道具RT-04不列M04场景模块；但task-definitions将M04/M05/M06/M09全部设为T04必需资源，无法按对象缩小装配，存在过度加载与路由清单不一致 | resolved | S2 |
| AUD-D4-013 | D4 | P10-T03允许character_board=char-8并只装配八格模板，但八格模板明文要求图像输入侧引用对应四格身份母版；任务定义没有要求验证该四格母版已存在或已规划。`tests/fixtures/p10_prompt_examples.json`的CHAR-8示例也标记planned但references为空、正文未说明四格母版引用，可能把补充细节板示范成独立身份板 | resolved | S1 |
| AUD-D1-001 | D1 | 十个技能description逐项核对后，description本身的阶段范围/主要能力/边界总体准确；但总控SKILL第47行称“P10—P14由ai-production-prompt-development统筹”，与同一文件阶段路由表及P14技能正文不一致：P10—P13由各自专项技能执行，P14仅负责全量审查/交付，真正的全局统筹由ancient-text-to-drama承担。该措辞可能导致模型将P10—P13任务误路由至P14 | resolved | S1 |
| AUD-D3-001 | D3 | P0—P14人工路由矩阵及当前34项RT-01—RT-34确定性自然语言fixture覆盖主要阶段/对象（RT-34为用户直接提供现成剧本、独立进入production），测试断言阶段覆盖、入口/任务/模块解析、局部修订边界及部分回退恢复；仍未进行独立真实模型盲测，尤其局部修订、混合请求、跨阶段回源及新会话恢复的模型实际选择行为 | confirmed | S1 |
| AUD-D5-002 | D5 | P11—P14全部正式模块（P11-M01—M09、P12-M01—M08、P13-M01—M04、P14-M01—M05）、对应模板、任务定义、资源注册和相关测试已完成静态交叉核对；未发现新的专业规则正文互相冲突。发现的调用漏载和测试覆盖缺口分别由AUD-D4-003、AUD-D4-015、AUD-D7-005、AUD-D7-017、AUD-D7-020追踪，不属于专业规则语义冲突 | not_an_issue | S1 |
| AUD-D5-003 | D5/D6 | 旧布局`n2d_validation.py`仍保留来源登记及附属文档要求；该旧核验器已退役，不用于当前P1或任何新版项目验收，无需修复其历史规则，也不得将其要求带入新版技能 | not_an_issue | S1 |
| AUD-D2-001 | D2 | 旧布局核验器的`UPSTREAM`图仍将P10依赖P9 accepted；该旧门禁属于已退役体系，不再用于新项目、既有项目续作或当前验收。无需修复或与新版规则兼容 | not_an_issue | S2 |
| AUD-D7-002 | D7 | 按I11-20基线树重新盘点为35个Python测试文件、479个test_*方法及5份fixture（4份JSON、1份Markdown）；历史31文件数字已过期。22个文件/280个方法有明确全文件逐方法静态审查证据，另13个文件/199个方法仅部分审查、定向审查或证据不足（部分方法已被定向审查，不能将199简单等同完全未读）。I11-08—I11-19与G01第四批01—12覆盖范围已去重核对；I11-20明确AUD-D7-002仍不满足关闭条件；I11-21完成CI scope、CLI、registration sharing、assets四个文件22项方法逐项审查，将全文件逐方法静态审查证据更新为26个文件/302个方法，部分审查或证据不足更新为9个文件/177个方法；AUD-D7-034依据跨文件正反例证据更正为resolved，新增AUD-D7-085（CI AST字面量路径护栏无法证明动态/运行时隔离，probable/S2）。I11-22完成cross-stage routing、module-reference policy、skill-routing consistency、style-task assembly四个文件48项方法全文件逐方法静态审查，覆盖矩阵更新为30个文件/350个方法有全文件逐方法审查证据，5个文件/129个方法仍部分审查或证据不足；AUD-D7-035—037继续confirmed/S2，其中AUD-D7-035缺少直接提供剧本进入P10的自然语言fixture。AUD-D7-002继续needs_research/S1。I11-23完成P10模板、提示词引用、风格库三个文件42项方法全文件逐方法审查，并逐卡盘点74张风格卡；覆盖矩阵更新为33个文件/392个方法有全文件逐方法审查证据，2个文件/87个方法仍部分审查或证据不足。新增AUD-D7-086（confirmed/S2）：风格卡专业语义及verification_status证据门槛缺少测试保护；当前74张卡均为research_text_only。I11-24完成`test_n2d_resources.py`全部86项方法逐方法静态审查；覆盖矩阵更新为34个文件/478个方法有全文件逐方法审查证据，1个文件/1个方法仍部分审查或证据不足。新增AUD-D7-087—089（confirmed/S2）：资源注册索引schema_version布尔类型校验缺口、P11模板条件关闭断言恒真、ACT/CAM/BLOCK/EDIT模块提取缺少源内容等值测试。AUD-D7-002继续needs_research/S1。I11-08已逐项静态审查P0—P4共享基础4个测试文件、23个测试函数；I11-09完成P5—P9相关测试、P9交付路由及共享开发工具边界静态审查；I11-10完成P10视觉资产任务、资源装配及提示词测试的限定集合静态审查；I11-11完成P11纵向故事板结构、状态事件、摄影投影及CLI/项目查询测试文件17个函数的静态语义审查；I11-12完成P11横向ACT/CAM/BLOCK三个专业包相关测试的静态语义审查（test_n2d_resources.py全86个函数盘点、其中相关函数定向审查；test_p11_specialist_integration.py全部8个函数）；新增AUD-D7-045—049（confirmed/S2）；EDIT专业方法测试已由I11-13完成限定静态审查并新增AUD-D7-050—055（confirmed/S2）；I11-14已完成REAL写实动作专业包限定范围静态审查并新增AUD-D7-056—061（confirmed/S2）；MARTIAL/FANTASY两个动作专业包、I11-17、I11-18、I11-19已分别完成P12、P13、P14限定范围静态语义审查；其余测试函数/断言及全局D7闭环仍待后续批次推进。旧体系测试按AUD-D4-016退役，不纳入新版契约 | resolved | S1 |
| AUD-D7-033 | D7 | `scripts/n2d_validation.py::validate_configured()`对`scope`、`production_requirements`、`authorization`采用一般truthiness判定；非空字符串`false`会得到PASS。现有P0—P4基础测试只使用正常真值，未覆盖false-like字符串及类型边界；正式JSON Schema/字段类型契约尚待确认，因此暂为probable | probable | S2 |
| AUD-D7-034 | D7 | 原问题误判为`test_n2d_scope.py`单项测试未覆盖双方授权；I11-21跨文件复核发现`test_n2d_registration_sharing.py::test_stage_dependencies_require_both_sides`已验证来源方未授权失败、引用方未声明失败、双方授权成功三条路径，另有`test_visibility_does_not_grant_build_permission`与`test_viewer_cannot_authorize_another_lines_edge`覆盖可见性和第三方viewer边界。当前测试整体已守住双方授权核心契约，原缺口不成立 | resolved | S2 |
| AUD-D7-035 | D7 | `tests/fixtures/cross_stage_skill_routing_cases.json`缺少“用户直接提供已有剧本并授权进入P10”的自然语言请求及对应路由断言；`test_production_without_frontend`、`test_production_lifecycle`只以结构化配置验证production独立初始化/P10可运行，未验证自然语言入口识别和用户剧本版本/范围承接 | confirmed | S2 |
| AUD-D7-036 | D7 | P6规范区分T03记录用户选择与仅在明确授权后由T04建立P7交接；RT-21只有一个选择/交接场景，未分别测试“已选方向但未授权”时禁止建立交接与“明确授权”时允许建立交接的正反路径，无法防止将方向选择误读为剧本创作授权 | confirmed | S2 |
| AUD-D7-037 | D7 | P5-T00要求仅以状态为`accepted`的P4故事档案作为正式改编输入，`ready_for_review`不得作为正式输入；当前唯一P5门槛测试`test_p5_requires_accepted_p4_artifact`实例化旧`Validator`并使用旧项目布局，当前活动测试没有验证新版P5技能入口的accepted/ready_for_review正反契约 | confirmed | S2 |
| AUD-D7-038 | D7 | P10-T03在`group_board=true`时声明装配`n2d-p10-tpl-group-3`与`n2d-p10-m06`；当前T03测试只以`group_board=false`验证普通人物板并排除群像模板，T05的群像正向用例不能替代T03独立任务契约，缺少T03群像分支正反向资源装配断言 | confirmed | S2 |
| AUD-D7-039 | D7 | P10-T05独立声明`complex_space`、`continuity_review`、`appearance_variant`、`derivative_variants`、`scene_design`、`prop_design`等条件资源；当前活动测试没有在T05任务上下文中逐项覆盖这些条件的true/false路径（部分相同资源在T03/T04的测试不能替代T05自身条件），可能遗漏验收阶段必读专业模块或错误装配 | confirmed | S2 |
| AUD-D7-040 | D7 | P11 M07允许一个动作phase映射一个或多个shot；`test_synthetic_97_shots_18_scenes_and_many_to_many_phase_mapping`现已同时断言PH-1→SH001/SH002合法，并保留PH-1/PH-2→SH001多对一及重叠区间合法；Push CI全量447项通过 | resolved | S2 |
| AUD-D7-041 | D7 | `scripts/n2d_storyboard.py::validate`现逐项比较shot.scene_ref与被引用beat.scene_ref；跨scene引用产生精确`SHOT_BEAT_SCENE_MISMATCH`诊断，`test_shot_rejects_beat_from_another_scene`断言诊断及双方场次ID；同scene一个或多个beat保持合法；Push CI全量447项通过 | resolved | S2 |
| AUD-D7-042 | D7 | `scripts/n2d_storyboard.py::validate`现同时检查shot/phase.state_event_refs中的每个事件是否以shot_or_phase_ref指回当前owner；错误归属产生精确`EVENT_OWNER_MISMATCH`，`test_shot_cannot_reference_event_owned_by_another_shot`及`test_phase_cannot_reference_event_owned_by_a_shot`分别覆盖两种owner；原event→owner反向引用检查保留；Push CI全量447项通过 | resolved | S2 |
| AUD-D7-043 | D7 | `scripts/n2d_storyboard.py::apply_events`现要求每个已知状态字段transition显式提供`from`；缺少前态返回`STATE_PRECONDITION_MISSING`且不应用该事件，未知当前值仍返回`STATE_PRECONDITION_UNVERIFIED`，前态不匹配仍返回`STATE_PRECONDITION_CONFLICT`；`test_known_state_requires_explicit_from_and_keeps_event_atomic`验证多字段事件不部分写入；Push CI全量447项通过 | resolved | S2 |
| AUD-D7-044 | D7 | N2D-P11-T04按`storyboard_artifact`条件装配M08。P11-CLOSE-06（Issue #526）新增独立任务级回归测试，直接调用`task()`分别验证true装配M08且内容包含注册anchor、false不装配、缺失决策返回`NEEDS_DECISION`；现有通用装配断言仍保留。该P11-T04条件资源证据缺口已解决；不代表其他阶段或其他D7问题已解决 | resolved | S2 |

| AUD-D7-045 | D7 | ACT测试主要验证任务/资源装配、AU字典与情绪配方来源清单；缺少表演目标/行为因果、对白原文与听者信息时序、情绪阶段合法变化、FACS触发/可见性/AU时序兼容等方法级合成正反例断言。P11-CLOSE-07仅为ACT-M01目标/障碍/战术/节拍/潜台词到可见行为的文本契约回归补充了源文件等值、方法约束及原创案例边界测试；仓库当前无可执行表演语义模型/判定器，故未验证模型生成行为质量。ACT-M03/M04/M05缺口仍在 | confirmed | S2 |
| AUD-D7-046 | D7 | CAM测试主要验证任务/资源装配与条件依赖；缺少机位可达、遮挡/过肩/轴线、三种左右、推拉/变焦/Dolly Zoom、焦点可见性、光源/材质继承等摄影方法级合成正反例断言 | confirmed | S2 |
| AUD-D7-047 | D7 | BLOCK测试主要验证任务/资源装配与条件依赖；缺少路径可达/唯一位置、权力关系依据、A/B/C与R/P/S信息触发、道具承托交接、跨镜/段连续性等调度方法级合成正反例断言 | confirmed | S2 |
| AUD-D7-048 | D7 | ACT/CAM/BLOCK横向T02诊改与T03审查任务虽已注册和装配，但缺少入口级只读诊断、只读审查、明确授权局部修订、越界写回拒绝及原任务复验的任务级正反例测试 | confirmed | S2 |
| AUD-D7-049 | D7 | ACT/CAM/BLOCK协作测试主要断言共享资源ID/依赖和不派发兄弟任务，未验证跨包合成情境中的世界状态/摄影投影/个体表演/群像行为事实源及专业责任边界 | confirmed | S2 |
| AUD-D7-050 | D7 | EDIT测试未验证P11导演批准切点、许可窗口/禁切区及连续性策略变更的授权正反路径；现有面板隐式切点负例仅保护故事板边界 | confirmed | S2 |
| AUD-D7-051 | D7 | EDIT-M02镜头组接/节奏/动作与反应切/叙事省略测试缺少镜对级合成正反例，无法验证信息时序、动作因果、重复与必要留白 | confirmed | S2 |
| AUD-D7-052 | D7 | EDIT-M03转场测试只验证资源触发，缺少转场动机、物理来源/方向、匹配关系、失败反例及移除技巧后的简化判断 | confirmed | S2 |
| AUD-D7-053 | D7 | EDIT-M04缺少同镜跨生成段、段内多镜、隐藏缝许可及世界状态继承的组合语义测试；面板隐式切点和P12结构测试不能替代EDIT剪辑边界判断 | confirmed | S2 |
| AUD-D7-054 | D7 | EDIT-M05缺少J/L切、声桥、对白/反应时序、人物实际可闻范围及P12/P13声音事实源边界的专业语义正反例；现有edit_link测试只验证P13记录结构/编译 | confirmed | S2 |
| AUD-D7-055 | D7 | EDIT-T02/T03缺少只读诊断/审查、明确授权局部修订、越界写回拒绝、责任源回退和原任务复验的任务级行为测试 | confirmed | S2 |
| AUD-D7-056 | D7 | REAL-M01/M02测试只验证资源装配；缺少已确认前态→可见动作/事件→结果→后态的语义正反例，以及无依据复位、伤损/环境反馈、失衡恢复和静态表演边界测试 | confirmed | S2 |
| AUD-D7-057 | D7 | REAL-M03测试只验证动作摄影资源条件装配；缺少机位可达、运动幅度与景别、真实遮挡、空间轴线、焦点转换及画面可读性的镜头情境级正反例 | confirmed | S2 |
| AUD-D7-058 | D7 | REAL-M04测试只验证风格索引资源装配及章节存在；缺少角色身份/P10资产绑定、角色间可辨性、无依据风格漂移、有依据变化及风格标签不得替代动作/资产事实的语义测试 | confirmed | S2 |
| AUD-D7-059 | D7 | REAL-M05测试只验证多人条件资源装配；缺少多人主/次行动线、动态注意力锚点、信息可达与反应时序、多轴关系、戏剧状态轮转及跨段连续性的合成正反例 | confirmed | S2 |
| AUD-D7-060 | D7 | REAL-T02/T03测试只验证任务/资源装配；缺少纯诊断/审查只读、明确授权局部修订、越界写回拒绝、project affected、原任务恢复及按原判据复验的任务级行为测试 | confirmed | S2 |
| AUD-D7-061 | D7 | REAL集成测试只验证共享资源装配和兄弟任务隔离；缺少REAL与ACT/CAM/BLOCK/EDIT/M07/P10之间的事实源、判据责任方、问题责任源、授权写回和专业复验边界的合成场景正反例 | confirmed | S2 |

| AUD-D7-062 | D7 | MARTIAL的R1/R2/R3机制分流测试只验证给定real_action/martial_action/fantasy_action布尔上下文后的任务资源装配；未验证根据正式剧本、人物能力及具体动作机制进行分类的语义正反例，不能防止题材/服饰/视觉媒介标签替代实际机制判断 | confirmed | S2 |
| AUD-D7-063 | D7 | MARTIAL-M01/M02测试主要验证任务/资源装配和共享动作模板加载；缺少动机/能力/赌注/环境事实、可选节奏、无接触/无伤结果、已确认前态→可见事件→后态、兵器实例/持有/收纳连续性及禁止补造胜负/伤损/破坏的合成正反例 | confirmed | S2 |
| AUD-D7-064 | D7 | MARTIAL-M03测试主要验证动作摄影资源条件装配；缺少镜头任务、摄影行为锁、机位可达/可见性、动作结果不被遮蔽、视觉高潮/终结技按需使用，以及摄影不得改写人物位置/动作事实的镜头情境级正反例 | confirmed | S2 |
| AUD-D7-065 | D7 | MARTIAL-M04测试只验证character_style/scene_preset资源独立装配及顺序；缺少角色风格候选不得成为人物履历/能力事实、招式索引不得成为固定动作方案、P10兵器资产绑定、场景候选不得成为真实可交互空间事实的语义适配测试 | confirmed | S2 |
| AUD-D7-066 | D7 | MARTIAL-M05测试只验证multi_person条件下M05/BLOCK/CAM/状态资源装配；缺少主行动线/焦点转换依据、画外人物仍在场、群体主次/背景层次、重要人物状态轮转、多区域关系及拆组前后状态连续性的合成正反例 | confirmed | S2 |
| AUD-D7-067 | D7 | MARTIAL-T02/T03测试只验证任务注册、资源装配、交接文字和兄弟任务隔离；缺少纯诊断/审查不写回、明确授权后局部修订、越界写回拒绝、project affected、原任务恢复及按原专业判据复验的任务级行为测试 | confirmed | S2 |
| AUD-D7-068 | D7 | MARTIAL跨专业测试主要验证资源依赖/装配及不自动派发兄弟任务；缺少MARTIAL与P10/M07/ACT/BLOCK/CAM/EDIT/FANTASY/P12协作时的静态/动态事实源、判据责任方、问题责任源、授权写回及责任回退的合成场景正反例 | confirmed | S2 |
| AUD-D7-069 | D7 | FANTASY机制分流测试只验证给定real_action/martial_action/fantasy_action布尔上下文后的资源路由；未验证根据正式剧本、已确认人物能力/世界规则和具体事件机制区分超自然、普通身体动作与武侠物理动作的语义正反例，无法防止题材/服饰/视觉标签替代机制事实 | confirmed | S2 |
| AUD-D7-070 | D7 | FANTASY-M01测试只验证核心模块存在及条件资源装配；缺少从已确认世界规则、施术目的/触发/对象到可见因果、结果及状态的合成正反例，尤其未测试未知能力/消耗/冷却/伤害不得由角色名称、视觉或题材补造，也未覆盖非战斗术法及无攻防结果的合法场景 | confirmed | S2 |
| AUD-D7-071 | D7 | FANTASY-M02与TPL-VFX测试只验证资源触发、模板锚点/文本及依赖加载；缺少术法来源/媒介/触发、能量形态、附着/脱体、传播/作用、持续/结束及前后状态的语义正反例，未验证视觉签名/材质候选不得被当成能力、元素效果或环境破坏事实 | confirmed | S2 |
| AUD-D7-072 | D7 | FANTASY-M03测试只验证摄影章节边界和CAM资源装配；缺少玄幻镜头意图、摄影机与人物/术法实体路径分离、机位可达/轴线/遮挡、术法作用因果可见性及近身法武/防守反馈适用边界的镜头情境级正反例 | confirmed | S2 |
| AUD-D7-073 | D7 | FANTASY-M04及阵法/群剑/水墨/终极阵法测试只验证条件资源组合和依赖闭包；缺少尺度参照、空间几何、领域边界/规则、召唤实体与人物巨化身份区分、阵法层次/阵眼及水墨风格不构成世界规则的合成语义正反例 | confirmed | S2 |
| AUD-D7-074 | D7 | FANTASY-M05测试只验证群战、连续位移、形态变化及长镜头资源装配；缺少群体身份/规模/画内外状态、超自然位移轨迹与瞬移区别、武器变形前后身份/持有连续、蓄力背景和长镜头空间状态承接的合成正反例 | confirmed | S2 |
| AUD-D7-075 | D7 | FANTASY-M06法宝/招式索引与角色/场景/视觉预设测试只验证条件资源独立装配；缺少候选名称/原型不得自动赋予角色能力、固定招式、人物履历或场景拓扑/材质/天气/破坏事实的语义适配正反例，也未验证P10母版与当前资产事实继承 | confirmed | S2 |
| AUD-D7-076 | D7 | FANTASY-T02/T03测试只验证任务注册、M07/审查契约及条件资源装配；缺少纯诊断/审查只读、明确授权后局部修订、越界写回拒绝、M07状态正式确认、project affected、上游责任源回退和原任务按原判据复验的任务级正反例闭环 | confirmed | S2 |
| AUD-D7-077 | D7 | FANTASY集成测试主要验证跨机制任务组合、共享模板加载和兄弟任务隔离；缺少FANTASY与P10/M07/ACT/CAM/BLOCK/EDIT/REAL/MARTIAL/P12/P13协作时，世界规则/资产/状态/摄影/空间/剪辑/生成/声音事实源、专业判据所有权、问题责任源及写回权限的合成场景正反例 | confirmed | S2 |
| AUD-D7-078 | D7 | P12-M08质量审查测试缺少Q0/Q1/Q2等级、通过/需修正/待确认/不适用状态、未知能力不得报通过、planned素材不得误判阻断及无媒体不得声称已验收的合成正反例；现有test_p12_quality_gate_preserves_research_severity主要断言规则片段存在 | confirmed | S2 |

| AUD-D7-080 | D7 | P13 Cue证据状态负例测试的基线同时含有多个无效前置条件；audio_reviewed、rights_status=verified、time_basis=actual及relation_to_p12=replace各分支的ERROR断言可能由其他缺失字段触发，不能证明对应证据门槛分别生效，缺少其余字段有效时的隔离正反例 | confirmed | S2 |
| AUD-D7-081 | D7 | P13逐句配音测试只验证script_locator为dict及original_text存在/可编译；未验证定位是否解析到正式剧本Ref/版本/原句，也无原对白不一致、过期定位或错误来源负例，无法防止错误对白仍通过结构编译 | confirmed | S2 |

| AUD-D7-082 | D7 | P14-T01/M01剧本事实与目标内容覆盖、T02/M02跨阶段视觉/声音连续性缺少专业行为级正反例；现有package测试主要验证目标ID映射、来源引用和机械覆盖计数，端到端测试只验证多阶段来源进入package及文本存在，未证明人物在场、事件因果、对白/动作/道具/声音覆盖及人物/空间/道具/光线/声音连续性 | confirmed | S2 |
| AUD-D7-083 | D7 | P14-T03/M03提示词引用展开、独立可复制性及T05/M05源稿派生执行稿缺少行为级正反例；package仅检查execution_text非空并原样拼接，现有测试未验证未展开资产ID、同上/见前文、未解析占位符、互斥要求、源稿版本漂移及局部修订后的派生稿一致性 | confirmed | S2 |
| AUD-D7-084 | D7 | P14-T04/M04跨专业冲突诊断、模型能力证据和P11/P12/P13声音事实归属缺少P14层合成行为正反例；现有测试主要验证M08资源装配、契约文字存在及来源族可消费，未验证跨阶段重复/替代、责任源回退、未知能力/证据不足不得报通过；AUD-D7-032的P13 Cue错误挂载P12来源问题仍未解决 | confirmed | S2 |
| AUD-D7-085 | D7 | `test_ci_scope_policy.py::project_path_literals()`仅遍历Python AST中的字符串常量并检测`projects`路径段；当前正例只覆盖四种字面量写法，未覆盖字符串动态拼接、环境变量、路径别名、封装helper或运行时文件访问。该护栏不能证明测试运行具有真实作品目录沙箱隔离；本批未发现实际访问证据，因此状态为probable而非confirmed | probable | S2 |
| AUD-D7-086 | D7 | 风格库测试验证74张卡的ID/媒介/11槽位结构、baseline非空、汇总数量及catalog派生一致性；14张researched_full_card专项测试只检查reference_roles短语、visual/performance示例类型/非空和P10/P11/P12提取一致性。没有测试逐卡验证11槽位专业语义、媒介/阶段条件正确性、候选来源证据或verification_status提升门槛。当前74张卡均为research_text_only，未发现实际卡片被错误标为media_verified；但测试无法防止错误候选/条件或无证据状态提升进入库 | confirmed | S2 |
| AUD-D7-087 | D7 | `scripts/n2d_resources.py::index()`以`data.get("schema_version") != 1`检查资源/任务注册表版本；Python中`True == 1`，因此JSON布尔值`true`可通过版本1检查。`n2d_core.validate_config()`已显式排除bool，但资源索引没有相同类型保护；`test_n2d_resources.py`未覆盖布尔schema_version负例 | confirmed | S2 |
| AUD-D7-088 | D7 | `test_registered_p11_templates_are_extracted_and_reachable_from_consumers`的条件资源分支先判断`resource_id not in off_ids`，再断言`assertNotIn(resource_id, off_ids)`，逻辑恒真，不能保护条件关闭时资源未装配。P11-CLOSE-04（Issue #522）修正P11模板消费者：按必需资源依赖闭包识别合法继承，对非继承模板执行无条件关闭负向断言，并用受控失败例证明断言有效；注册表中全部P11模板及其消费者进入循环验证。此证据仅覆盖P11模板消费者，不代表其他阶段/非模板消费者范围已审查，故全局问题保持confirmed | confirmed | S2 |
| AUD-D7-089 | D7 | ACT/CAM/BLOCK/EDIT注册模块测试原仅检查锚点存在及长度阈值，缺少按源文件、注册anchor及include_nested_anchors配置的完整内容等值核验。P11-CLOSE-05（Issue #524 / PR #525）为26个模块逐项补充源文件等值断言（ACT 6、CAM 7、BLOCK 7、EDIT 6），expected独立读取注册源路径，并增加截断/边界泄漏受控负例；Run 49228321773成功，451/451 Python测试、82项技能结构检查及74卡/814槽风格库只读校验通过。P11四包测试缺口已由本批证据覆盖；该记录仍维持D7 confirmed/S2，不作为其他D7问题或全局整改的关闭依据 | confirmed | S2 |
| AUD-D7-090 | D7 | `test_archive_lookup_missing_asset_and_original_task_recovery`原先未真实切换P12/P11任务或调用恢复入口；已由Issue #520 / PR #521实现正式handoff/resume、P11 revision与affected校验、原P12生成段恢复及负向保护。Push CI与最终PR CI均448/448通过；合并后转resolved，详见[P11-CLOSE-03验收报告](P11-CLOSE-03-p12-p11-p12-recovery-acceptance.md) | resolved | S1 |
| AUD-D7-091 | D7 | P10补充路径只调用`task(N2D-P10-T04)`检查资源ID，随后测试直接写props.md并手动更新artifact revision；P11摄影机位返修也直接改写故事板文件/登记，没有执行N2D-P11-T03。任务资源可装配不等于专业任务实际执行并按固定路径产出/登记 | confirmed | S2 |
| AUD-D7-092 | D7 | `test_archive_lookup_missing_asset_and_original_task_recovery`对初始project query接受returncode 0或2但不检查诊断码；缺失查询只断言包含NO_INDEXED_MATCH；affected仅检查退出码2和预期ID子集。未验证查询错误（路径不可读、JSON/记录损坏）与有效索引下NO_INDEXED_MATCH的差异，意外PARTIAL诊断可被容忍 | confirmed | S2 |

| AUD-D7-079 | D7 | P12-T04诊改测试只验证七类对象决策与M01—M07条件资源装配，缺少只读诊断/审查、明确授权后最小局部修订、越界写回拒绝、问题按P10/P11/P12/剧本事实源回退、原任务按原判据恢复及三步复验的行为级正反例闭环 | confirmed | S2 |
| AUD-D7-003 | D7 | `test_module_reference_policy.py` 的P10模块唯一性检查只枚举M01—M09；没有覆盖已被P10技能正文要求调用的M10，因此无法发现M10未登记/未装配 | resolved | S1 |
| AUD-D7-004 | D7 | `test_skill_routing_consistency.py::test_confirmed_p10_motherboard_rules_are_preserved`检查了四格基础/八格追加规则的正文措辞；`test_p10_resources.py::test_board_selection`与`test_n2d_resources.py::test_p10_actual_resource_selection`仅断言单次编译各自只装配一个图像模板，不能据此认定测试禁止先建四格、再以其为参考追加八格。`test_p10_prompt_examples.py`也未检查CHAR-8示例的四格母版引用。真正未覆盖的是选择char-8时必须存在或规划对应四格身份母版的前置检查，详见AUD-D4-013；测试缺口状态保留，但撤销“测试本身固化互斥”的过度结论 | resolved | S1 |
| AUD-D7-005 | D7 | `test_p12_seedance_adapter_registered_separately` 只验证Seedance适配器可单独读取；`test_p12_p13_p14_task_and_module_registration` 与任务路由断言未验证P12-T01在当前项目模式下是否装配该适配器 | resolved | S2 |
| AUD-D7-006 | D7 | 技能description测试仅检查十个description存在且非空；跨阶段测试虽检查部分description包含修订能力，但未检查自然语言任务识别的语义充分性、歧义及错误路由 | resolved | S2 |
| AUD-D7-007 | D7 | `tests/test_witness_fidelity.py` 持续测试WUGUO专用的40回逐章转录一致性工具；该工具未被当前P1技能或脚本README引用，自动测试通过不能证明它仍是通用技能体系的有效工具契约 | resolved | S2 |
| AUD-D7-008 | D7 | 当前阶段路由测试只验证P0—P14专项入口存在，没有逐项验证workflow-anchors中声明的全部任务锚点都能在对应技能中唯一定位，因此未发现P6-T01—T04缺少实际锚点 | resolved | S2 |
| AUD-D7-009 | D7 | `test_cross_stage_skill_routing.py` 只验证fixture列出的技能入口、任务标记及模块锚点存在，不验证这些模块能否通过task-definitions/resource-registry实际装配；因此fixture列出P10-M10仍可通过，尽管机械层无法按资源ID加载M10 | resolved | S1 |
| AUD-D7-010 | D7 | `validate_skills()` 的任务唯一性检查通过匹配`### N2D-Px-Tnn`标题文本完成，而不是扫描正式HTML任务锚点；`test_n2d_resources.py`只验证“已存在的锚点”位置正确，不对照workflow-anchors声明的任务范围检查缺失锚点，导致P6任务缺失未被发现 | resolved | S2 |
| AUD-D7-011 | D7 | `tests/test_n2d_validation.py`仍通过旧Validator测试P1来源登记、base_source_refs、冻结编辑版及附属文件门槛；该测试文件被当前CI的unittest discover自动执行，与新版P1工作边界冲突。D7-A-01（#508）退役42项旧契约测试并迁移6项现行检查；完整发现集合438项且回归通过，详见独立验收报告 | resolved | S1 |
| AUD-D7-012 | D7 | `tests/test_n2d_validation.py`仍通过旧Validator测试历史TASKS范围、00-project清单及P0—P14阶段门禁；该测试文件被当前CI自动执行，不能视为已退出活动测试范围。D7-A-01（#508）退役42项旧契约测试并迁移6项现行检查；完整发现集合438项且回归通过，详见独立验收报告 | resolved | S2 |
| AUD-D7-013 | D7 | P10场景/道具任务测试只验证选中了对应图像模板及复杂空间M08，没有断言场景任务排除不相关道具模块、道具任务排除不相关场景模块；因此T04必需资源过度加载未被发现 | resolved | S2 |
| AUD-D7-014 | D7 | P0资源测试覆盖T01—T05的实际资源读取，但P1—P4没有对应的任务锚点覆盖/唯一性回归；`validate_skills()`只检查任务标题唯一性，不核对HTML锚点与workflow-anchors任务范围，无法防止P1—P4入口/任务锚点漂移 | resolved | S2 |
| AUD-D7-015 | D7 | P6在workflow-anchors中正式声明T01—T04，并明确要求任务锚点标记实际执行小节；总控SKILL仅以反引号任务清单列出四项，没有对应HTML任务锚点，现有测试只检查P6入口而未发现任务锚点缺失 | resolved | S2 |
| AUD-D4-014 | D4/D7 | 旧布局核验器`TASKS`常量只登记P9 T01—T03；该旧核验器已退役，不作为当前P9任务状态依据，无需修复 | not_an_issue | S2 |
| AUD-D7-016 | D7 | 当前14个跨阶段路由fixture没有P5—P9任务对象场景；技能路由一致性测试验证P5/P7/P8/P9阶段入口存在，但没有验证用户提出局部改写对白、调整人物弧线、重构场景结构、重做独立审稿/连续性审查时能否准确路由到对应任务及专业细则 | resolved | S2 |
| AUD-D7-017 | D7 | P13已建立可选BGM Cue Sheet，含Cue版本、来源范围、P12引用、计划/实际时间、检索筛选、原创音乐提示词、素材/听审/版权等独立状态；但项目索引与音频编译器仅支持voice_profile/utterance/sound_event/edit_link四类记录，没有Cue专属记录kind、按Cue ID查询/版本引用或字段校验。现有`test_n2d_audio.py`与`test_n2d_sound_records.py`只覆盖通用声音记录编译/索引，未验证Cue字段契约、可选性、状态独立性及P12补充/替代关系；P14也缺少Cue证据边界回归断言 | resolved | S2 |
| AUD-D7-018 | D7 | `tests/test_skill_routing_consistency.py::test_agents_remains_short_and_contains_only_the_generic_source_guard`断言AGENTS.md字符数小于1600；当前AGENTS.md实际为1696字符，静态对照即可确认该断言不成立，若执行该测试将失败。测试的固定长度门槛与当前已批准的仓库规范内容不一致 | resolved | S2 |
| AUD-D7-019 | D7 | `test_skill_routing_consistency.py`验证总控路由表与实际专项技能入口/模块锚点，但不对照`workflow-anchors.md`中的阶段—技能—入口—任务范围映射；`test_n2d_resources.py`仅检查部分P12—P14任务范围，未对全部P0—P14映射建立跨文件一致性断言，阶段路由表与状态协议可能漂移而测试仍通过 | resolved | S2 |
| AUD-D4-015 | D4 | P14-T04在P14专项技能中明确要求视频提示词按N2D-P12-M05唯一七段式模板及N2D-P12-ADAPTER-SEEDANCE25适配契约审查，但task-definitions实际只装配P14-T04、P14-M04、P12-M08，漏载P12-M05及Seedance adapter；P14-M04的部分模式审查规则不能替代七段式正文模板和完整适配契约 | resolved | S1 |
| AUD-D7-020 | D7 | `test_n2d_resources.py::test_p14_quality_review_reuses_p12_single_source`只断言P14-M04与P12-M08已装配，没有断言P14-T04同时装配专项技能明确要求的P12-M05和Seedance adapter，导致P14视频终审资源漏载未被测试发现 | resolved | S1 |
| AUD-D5-004 | D2/D5/D6 | PR #188删除project与video-check的--project别名；phase-validation-spec、根README及scripts/README统一描述当前--config入口 | resolved | PR #188：删除project与video-check的--project别名；phase-validation-spec、根README及scripts/README统一描述当前--config入口 |
| AUD-D5-005 | D5/D4 | 历史问题：Seedance 2.5文本容量来源说明曾错误关联无关平台，#510一度将15000置空。用户2026-12-14明确纠正该值已确认；#513恢复15000，来源标注为用户确认，不声称厂商独立核验文字上限；HappyWan 25000及用户来源属性保持。历史证据见Git与对应独立报告 | resolved | S1 |
| AUD-D7-022 | D7 | `test_n2d_resources.py::test_p0_exact_task_section`只断言P0-T01—T05的`dependency_order`长度分别为0—4，没有断言具体前置任务ID顺序；若P0任务依赖对象错误但数量不变，该测试仍可能通过。`test_registered_p0`也只检查资源正文包含任务ID，未验证每个P0任务的实际资源ID集合与任务定义一致 | resolved | S2 |
| AUD-D7-023 | D7 | `test_shared_style_to_independent_prompt`只以风格卡01为例，先提取P10参数，再由测试代码人工填写CHAR-4模板变量；它没有覆盖多媒介、多资产类型，也未验证不同风格卡的reference_roles、materials、vfx、negative_constraints及conditions如何被专业选择并转译到人物/场景/道具/静态特效提示词。风格卡Schema/索引/阶段提取测试不能替代风格到资产提示词的跨层回归 | resolved | S2 |
| AUD-D7-024 | D7 | `scripts/n2d_storyboard.py`只检查每个镜头的`camera`字段是否为dict；空对象`{}`也能通过MISSING_CAMERA_PROJECTION检查。`tests/test_n2d_storyboard.py`只使用含world_direction等字段的摄影机对象，没有空对象负例。当前规则允许未知距离等未知值，但不应把完全空的投影容器视为已提供摄影机投影 | resolved | S2 |
| AUD-D7-025 | D7 | `scripts/n2d_video.py::compile_video`仅在payload包含`segment`字段时调用`validate_segment`；缺少segment时仍可仅凭完整七段式`sections`编译成功，绕过P11镜头/相位映射、时间域、入口/出口状态、素材接线及声音引用结构校验。`tests/test_n2d_video.py`所有编译用例均提供segment，缺少segment负例；当前未定义可与正式生成段编译区分的standalone草拟模式 | resolved | S2 |
| AUD-D7-026 | D7 | `scripts/n2d_audio.py::validate_audio`对缺失的`schema_version`使用默认值1，测试没有缺失版本负例；记录的`scope`若显式为null或非对象，去重键读取`row.get("scope", {}).get("workline")`会抛出未处理异常，而非返回结构诊断。缺少严格输入信封校验及对应负例 | resolved | S2 |
| AUD-D4-017 | D4/D6 | PR #188根README不再推荐已删除包装器；scripts/README重写当前check实际范围；phase-validation-spec清除旧包装器名称 | resolved | PR #188：根README不再推荐已删除包装器；scripts/README重写当前check实际范围；phase-validation-spec清除旧包装器名称 |
| AUD-D7-027 | D7 | `tests/test_n2d_package.py::test_cli_resolves_script_and_asset_refs_from_project_index`只集成验证正式剧本输入与P10资产记录；没有在同一P14 package中组合消费P11 storyboard、P12 generation_segment/参考映射及P13声音记录，也未验证P12→P13声音引用与多阶段来源版本闭合。各阶段单测不能替代P10—P13来源族的P14端到端集成回归 | resolved | S2 |
| AUD-D7-029 | D7 | 历史问题：模型文本容量测试曾使用错误来源说明，#510一度撤销Seedance字符硬上限。用户已明确确认Seedance 2.5为15000；#513恢复其15000/15001正反边界、HappyWan 25000/25001用户配置边界，并独立验证真正未知容量仍可编译且完整审查PARTIAL。不将Seedance的确认值再视为未知 | resolved | S1 |
| AUD-D7-030 | D7 | `scan_suspect_glyphs.scan_project()`对章节目录缺失、空目录或无TXT的目录原报`no_hits`，混淆未扫描与扫描无命中。D7-A-03（Issue #512）已实现`not_scanned`状态及原因`chapters_directory_missing`/`no_txt_chapters`；完成扫描且无命中仍为`no_hits`，命中为`review_required`。CLI未扫描返回2，已扫描无命中返回0，有命中保持原有默认0及`--strict` 1。合成输入、报告JSON、退出码与不改写源文件已补充回归测试，GitHub Actions Run 49235094804通过：467/467 Python测试、82项技能结构检查0错误、74卡/814槽风格索引只读校验通过；AUD-D7-030证据闭环 | resolved | S2 |
| AUD-D7-031 | D7 | `test_planned_reference_not_excluded`原未构造segment.reference_plan、planned状态及对应source_refs，测试仅由TOKEN分支触发。D7-A-03（Issue #512）现已构造匹配Ref与planned记录，精确断言`EXCLUDED_PLANNED_REFERENCE`；另覆盖token独立保护、verified对照、planned include及无效Ref的`UNRESOLVED_SECTION_SOURCE`。专项回归已补充，GitHub Actions Run 49235094804通过：planned专属分支精确异常码、token独立负例、verified对照、planned include及无效Ref来源错误均在完整测试中执行通过；AUD-D7-031证据闭环 | resolved | S2 |
| AUD-D7-032 | D7 | `test_n2d_package.py::test_cue_evidence_boundary_in_package`将P13 `bgm_cue`载荷写入artifact_id仍为`p12-segments`的source_catalog记录，且package ref仍指向该P12来源；测试未验证Cue必须来自P13声音计划来源，也没有错误来源负例 | confirmed | S2 |
| AUD-D4-018 | D4 | I06-02C的P14 package机械契约、CLI和测试已存在，但P14-T05技能任务未明确package编译的适用条件、输入JSON由何种源稿/交付清单派生，以及PARTIAL/ERROR结果如何回写任务/验收边界。需研究显式流程衔接，避免强制所有简单任务调用CLI | resolved | S2 |
| AUD-D7-021 | D7 | `test_ci_scope_policy.py::test_developer_tests_do_not_read_real_project_directories`只拦截`ROOT / "projects/"`和`ROOT / Path("projects/")`两种字面写法；`test_n2d_configured_validation.py::test_legacy_actual_records`使用`Path(__file__).resolve().parents[1] / "projects/san-sui-ping-yao"`访问真实作品目录，因此现有策略测试漏检，不能证明测试集与真实项目数据隔离 | resolved | S2 |
| AUD-D4-016 | D4/D7 | 旧包装器、legacy子命令和--project别名已删除，但scripts/n2d_validation.py仍保留旧Validator类及旧cli(mode, argv)；tests/test_n2d_validation.py仍调用旧实现并被CI执行，旧体系未彻底退役 | confirmed | G01第四批：确认旧Validator与旧项目测试仍在活动源码/CI范围；新版validate_configured/check_prompt_references/validate_skills须保留 |
| AUD-D4-008 | D4/D5 | 经重新读取当前`tests/fixtures/cross_stage_skill_routing_cases.json`，RT-13完整重做P11只列M01—M04、M07—M09，并未把M05/M06列为必需模块；task-definitions将M05/M06按动作复杂度/术法VFX条件加载，fixture与任务条件一致。原登记依据与当前文件不符，撤销该问题 | not_an_issue | S2 |


| AUD-D1-003 | D1 | P11 的 `N2D-P11-M01` 已覆盖基础场次目标、人物目标/障碍/策略、观众/人物知识差、节拍和情绪锚点；但缺少系统的导演剧本解读、叙事视角/聚焦、观众信息控制、跨场观众情绪架构、叙事时空和视觉母题方法，且没有独立设计/诊改/审查任务入口 | confirmed | S2 |
| AUD-D3-003 | D3 | 最新 main 的 P11 横向路由只有 ACT/CAM/BLOCK/EDIT/REAL/MARTIAL/FANTASY 七个专业入口；34 项自然语言 fixture 未覆盖导演读本、叙事视角/聚焦、观众信息揭示、跨场情绪张力、视觉母题或 VO/OS 叙事功能的独立请求，当前无法验证这些请求的稳定任务/资源路由 | confirmed | S2 |
| AUD-D7-093 | D7 | 当前 P11 测试覆盖任务注册、资源装配、状态结构和七个横向包的部分专业方法，但没有导演叙事视角/聚焦、观众信息控制、悬念揭示、跨场情绪张力、叙事时空和视觉母题的语义正反例及跨包合成测试，无法证明导演叙事方法被正确执行 | confirmed | S2 |


## 2. 首轮证据位置与跨阶段核查记录

### 2.1 已取得的关键证据位置

- P10人物板选择：`.agents/skills/ancient-text-to-drama/references/task-definitions.json` 的 `N2D-P10-T03`；`tests/test_p10_resources.py` 的 `test_board_selection`。
- P10人物板专业规则：`.agents/skills/visual-asset-prompt-design/references/style-library/translation.md` 中人物资产模板规则，以及P10人物资产相关专业资源。
- P10-M10调用要求：`.agents/skills/visual-asset-prompt-design/SKILL.md`；资源登记位置为 `.agents/skills/ancient-text-to-drama/references/resource-registry.json`。
- 跨阶段路由覆盖：`tests/fixtures/cross_stage_skill_routing_cases.json`；`tests/test_cross_stage_skill_routing.py`。
- 总控与阶段协议：`.agents/skills/ancient-text-to-drama/SKILL.md`、`references/workflow-anchors.md`、`references/phase-validation-spec.md`。
- P9流程与专业方法：`.agents/skills/ai-screenplay-development/references/p9-editorial-pipeline.md`、`references/screenplay-writing.md`。



- P10模板编译器`scripts/n2d_templates.py`分别编译CHAR-4与CHAR-8是合理的独立出稿方式；真正需要审查的是CHAR-8调用前置条件。CHAR-8模板本身写明“必须在图像输入侧引用对应的四格人物身份母版”，但任务上下文没有`base_master_status`/`base_master_ref`等前置字段，也没有机械状态检查。若已有四格母版，单独编译八格是正确的；若尚无母版，任务链必须先建立或规划四格，而不能把八格当替代方案。

### 2.2 后续抽样审查进展

- 十个技能的frontmatter description已完成首轮逐项读取。当前抽样未发现明显的阶段范围错配：总控与P1—P14专项技能的描述总体能区分职责、任务对象及不负责事项。此结果仅为description首轮抽样，不等于D1全量通过；还需核对描述是否覆盖横向修订、混合任务和新会话续接等路由场景。
- P11主技能已建立T01—T05入口，并将M01—M09、P10专业模块和模板分配到不同任务。初步发现部分模块之间存在跨模块引用，是否需要在当前任务资源装配时一并加载仍需按具体任务验证。
- P12主技能已建立T01—T05任务链，P12-M01—M08及Seedance 2.5适配器均已登记。当前问题不是适配器不存在，而是P12-T01任务定义未把该适配器列入本任务装配资源。
- 风格库目录当前有74个卡片JSON，catalog.json登记74项。结构校验脚本会检查卡片Schema、ID/文件名/锚点、媒介分支及catalog派生一致性；本轮尚未在仓库运行环境执行该脚本，因此不记录为校验通过。后续还需审查卡片语义、适用条件、示例是否被误当成硬规则，以及P10/P11/P12转译边界。
- P1—P9采用专项技能Markdown锚点与流程，不在当前task-definitions.json中注册任务；P0及P10—P14采用结构化任务/资源装配。这是当前可观察到的架构分层，不能仅因两部分形式不同就判定为缺陷；需检查其路由、续接和验收是否达到等价的可追踪性。



- 测试体系已经包含P10四格/八格规则的两个相反断言：主技能正文测试认可“四格基础、八格按需追加”，但任务资源测试仍要求四格与八格互斥。这是测试自身相互矛盾的直接证据，而不是仅仅缺少测试。
- P10-M10漏载问题的根因也反映在测试范围：模块锚点策略测试把P10范围固定为M01—M09，未随专业模块扩展更新；主技能文本测试虽检查M10存在，却没有检查注册表、任务装配和可加载性。
- P12 Seedance适配器已有独立注册测试，但测试将“可单独读取”当作充分条件，没有验证当前项目的P12-T01是否实际取得适配契约内容。
- 十个技能description均非空且单行；这只能证明格式，不证明description能够正确路由自然语言请求。横向路由测试的description断言也只是部分字符串检查，尚未形成完整的能力语义验收。


- `scripts/validate_witness_fidelity.py` 与 `tests/test_witness_fidelity.py` 仍保留WUGUO固定来源、四十回文件名及特定项目目录假设；脚本声明它只做转录一致性检查，不做校勘或版本认证，但当前P1专项技能已明确不把WUGUO、来源目录或逐章一致性作为通用前置/验收条件。
- 该WUGUO专用脚本未被当前专项技能、`scripts/README.md`、`validate_project.py` 或 `validate_artifacts.py` 引用；当前CI仍运行其单元测试。初步判断为未接入当前工作流的历史项目工具，而非P1正式执行规则。是否保留为历史工具、迁出通用仓库或删除，需在全量审查后按用户决定处理。
- `scan_suspect_glyphs.py` 只生成待人工复核的可疑字符清单，不自动改字；当前P1技能不将其列为常规步骤或验收门槛。暂未发现它被强制调用，故不登记为实质冲突。

- P6在`workflow-anchors.md`中被正式定义为包含T01—T04四项任务，并且同一文件明确规定“任务锚点必须标记实际执行内容所在的小节，不得只在独立清单中罗列”。但当前总控SKILL.md只在P6入口后列出四个普通项目符号，没有对应HTML任务锚点或可单独定位的执行小节。这是已确认的锚点契约不一致。
- 当前纵向路由测试逐阶段验证入口锚点存在，但没有校验阶段任务范围内每个正式任务ID是否对应唯一实际任务锚点，故P6缺口未被CI捕获。


- `test_cross_stage_skill_routing.py` 的“route resolves”测试只确认fixture中写出的ID能在技能正文/参考文件找到锚点，不会调用 `n2d_resources.task()`，也不检查资源注册和实际装配。因而P10-M10虽然存在于参考文件、能通过锚点检查，却不能被当前机械资源ID解析；测试仍会通过。
- 横向路由fixture应与任务资源装配形成双向契约：路由选择的任务必须能装配其必需模块；条件模块必须有明确上下文；装配结果不得缺少任务执行必读模块，也不得把可选模块无条件强制化。
- RT-13全量P11重做场景当前只列基础必需模块；M05/M06仍按动作复杂度/术法VFX条件加载。重新读取fixture后确认原先关于RT-13无条件列出M05/M06的证据不成立，AUD-D4-008已改为not_an_issue。


- `tests/test_n2d_resources.py::test_skill_task_and_module_anchors_precede_headings` 只遍历已存在的HTML任务/模块锚点，验证其后有标题；没有对照阶段任务清单检查缺失项。`scripts/n2d_validation.py::validate_skills()` 的任务唯一性检查则用标题文本正则`### N2D-Px-Tnn`，不等价于检查HTML锚点唯一性/覆盖率，且不能覆盖不同标题层级或任务锚点与标题分离的写法。

- P1旧布局核验器仍有当前技能已取消的交付要求：`validate_edited_text_bundle()`要求`base_source_refs`非空，并在ready_for_review时强制六份附属文档（版本说明、校勘凡例、校勘总表、未决疑点清单、逐回校读状态表、定稿记录）。这与当前P1技能“唯一核心交付为完整、忠实、可读正文；不建立来源登记、版本档案或逐字校勘数据库”不一致。
- 同一核验器的部分检查把P1索引、顺序、全本一致性和READY状态定位到`N2D-P1-T07`，而当前P1任务链及阶段协议明确只有T01—T06。旧测试fixture也出现T07引用。该问题属于遗留旧接口契约，不应未经研究直接扩展当前P1任务范围。
- 旧布局检查属于已退役工具；不修复、不提供兼容、不作为新版项目验收。scripts/README已标注历史留档且明确不得执行。


- 结构化任务依赖链对局部修订尤其重要：例如请求仅修改P10场景母版时，横向路由fixture指定P10-T04；但T04的任务依赖链包含P10-T03、T02、T01及P0-T05。当前`task()`只返回这些前置任务ID，不检查项目中已有的完成状态，也不说明应跳过已验收任务还是重做。P11—P14也存在同样的线性前置链。
- 这不证明每次局部修订都会实际重跑前置任务；但工具输出没有提供“前置任务已满足/待补做/已失效”的判定，必须进一步研究依赖语义和项目状态查询如何衔接。否则模型可能把依赖顺序误读为必须重做，或反过来忽略未满足的前置条件。


- 旧布局验证器的`UPSTREAM`仍将P10置于P9之后；该旧门禁已退役，不修复、不与新版独立启用规则同步，也不作为当前项目依赖依据。
- 旧布局验证器的`TASKS`常量未跟随当前阶段任务扩展；该工具已退役，其历史任务范围不需要修复或作为当前正式任务覆盖依据。


- P10-T04存在可复现的对象级装配差异：横向路由RT-03“调整场景母版”列M03/M04/M07/M09/M10，不列M05；RT-04“修改道具造型或状态图”列M03/M05/M06/M07/M10，不列M04/M09。但task-definitions将M04、M05、M06、M03、M09、M07全部设为required_resources，场景任务会额外装配道具方法，道具任务会额外装配场景方法/风格资源。需确认哪些是通用必读、哪些应按对象条件装配。

- `tests/test_p10_resources.py::test_scene_selection` 对场景任务只断言场景五格模板和M08已加载、道具四格模板未加载；没有断言M05道具模块是否应排除。它验证的是模板选择，不是模块装配精度。
### 2.3 P1—P9与风格库的初步核对

- P1/P2、P3/P4、P5专项技能均直接维护在各自SKILL.md中，使用完整阶段入口和任务锚点；P7/P8/P9也由专项技能Markdown维护。当前结构化task-definitions仅登记P0及P10—P14。该分层与阶段职责并不自动构成缺陷；需要继续验证P1—P9的路由和任务定位是否具备足够的可追踪性，而不是为了形式一致强制注册。
- P1专项技能已明确禁止把来源登记、版本谱系、OCR、影像逐页检查作为常规工作或验收门槛；强调故事内容完整、人物行动与因果、正文可读性，并继承用户裁定。首轮抽样与此前用户决定一致，未发现旧式来源登记要求残留。
- P3/P4要求记录故事边界、原文位置、必要证据和版本差异，属于故事档案的事实可追溯要求；与P1“不建立独立来源登记/版本数据库”的边界不同，暂不判定为冲突。
- 风格库目录当前有74个卡片文件，catalog登记74项，编号67和70停用，数量与研究记录一致。研究文件明确区分14组完整研究卡与60组原创候选卡，因此不能把74项说成74组均已完成同等深度的来源研究；该区分已经通过 `source_type` 表达，不是当前发现的缺陷。
- 当前74张卡的 `verification_status` 均为 `research_text_only`，表示结构化资源没有宣称完成媒体/模型实测。当前文本提示词工作线可以使用研究文字参数，但不得把它宣传为74组都经过图像/视频模型验证。
- 风格卡作者分组抽样核对：38/44共用 `group-38-44`，28/68共用 `group-28-68`；51、75、76以可见技法命名并保持作者身份未知，与研究记录及转译规则一致。未发现这几组抽样元数据冲突。
- 风格库脚本具备卡片Schema、唯一ID/锚点、媒介分支和派生catalog一致性检查；其结构验证不负责判断风格技法是否适合具体剧情，也不验证实际模型效果。脚本尚未在本轮执行，完整语义审查仍未完成。



## 3. 问题登记维护规则

- 每条问题使用唯一ID；跨批次发现同一根因时优先更新既有问题，不重复创建近似问题。
- 问题状态、严重度或证据发生变化时，更新本登记并保留可追溯说明。
- 批次报告引用问题ID；不在批次报告中另造一套独立编号。
- 未完成核实的事项明确标记 `needs_research` 或 `probable`，不得改写为已确认事实。
- 本登记不替代七维框架，也不作为整改实施授权。


### 2.4 P10—P14专项审查补充

- P10已有问题继续沿用既有登记：`AUD-D5-001`（四格基础/八格附加规则与任务单选字段冲突）、`AUD-D4-001`（M10未注册/未装配）、`AUD-D4-012`（T04按对象路由与必需资源过度装配）、`AUD-D7-004`及`AUD-D7-009`（测试没有贯通专业模块与实际机械装配）。本批复核未重复创建同根因问题。
- P11的模块交叉引用与条件资源装配继续沿用`AUD-D4-004`、`AUD-D4-008`等既有待研究项；本批确认M01/M04等职责交叉是有意的专业引用，仍需结合局部任务装配和依赖状态判定是否必须同步加载，不直接认定为重复事实源。
- P12确认`N2D-P12-M05`是唯一七段式正文模板，Seedance适配器独立维护官方能力/模式契约；但`N2D-P12-T01`未将已登记的专用适配器纳入实际资源装配，已将`AUD-D4-003`从probable更新为confirmed。对应测试缺口已由`AUD-D7-005`记录。
- P13的BGM Cue Sheet已按研究设计进入`N2D-P13-M03`，并明确为按需使用；不新增模块是正确的。新增`AUD-D7-017`只针对Cue字段/状态/补充替代语义缺少直接回归测试，不表示Cue Sheet本身缺失。
- P14已在`N2D-P14-M04`中采用引用式声音终审，并在`N2D-P14-M05`中规定源稿/执行稿派生关系。现有路由fixture的P14冲突样例偏重人物视觉身份，没有独立覆盖P12生成内声音与P13后期Cue冲突、来源重复或版权状态证据不足的自然语言请求；此项作为`AUD-D3-001`横向路由矩阵未完成的一部分继续追踪，不另造重复问题ID。


### 2.5 跨阶段集成与总控契约审查补充

- 总控`ancient-text-to-drama/SKILL.md`承担技能选择、阶段调用、横向任务对象路由和续接协调；`workflow-anchors.md`承担阶段/技能/入口/任务范围映射、阶段生命周期、依赖和阶段退出条件；`phase-validation-spec.md`承担通用状态、内容审查/用户验收纪律、CI边界、P1正文验收及P10—P14内容审查清单。三者并非完全重复，但当前链接说明存在循环指向和职责误述，详见`AUD-D6-001`。
- `n2d_resources.task()`的实际契约已通过源码确认：返回当前任务的`dependency_order`，但只装配当前任务定义的required/conditional资源；不会自动装配前置任务资源，也不读取项目状态判断前置任务已完成、已失效或需重做。继续沿用`AUD-D4-010`，后续整改设计必须明确“执行前置任务”“验证既有前置产物”“继承前置资源上下文”三者区别。
- 当前阶段体系采用两种执行组织形式：P0及P10—P14使用结构化任务/资源注册；P1—P9使用专项Markdown任务锚点。两种形式可以并存，不应为统一格式强行迁移；但任务范围、锚点覆盖、续接和验收可追踪性必须达到等价水平，相关测试缺口沿用`AUD-D7-014`、`AUD-D7-015`、`AUD-D7-016`及新增`AUD-D7-019`。
- 旧布局核验器仍将P10置于P9 accepted之后，与production独立启用规则不一致；该差异仅属于旧布局兼容接口，继续沿用`AUD-D2-001`，不能误判为当前新配置入口也要求P9。
- `AGENTS.md`的当前内容长度为1696字符，而测试硬编码小于1600字符；本批确认这是测试断言与当前规范内容的直接冲突，见`AUD-D7-018`。这不是要求删减用户批准的仓库规范，而是需要在整改设计中重新确定该测试究竟验证什么。


### 2.6 D1/D3/D5/D7 全量收口矩阵补充

- D1：十个专项技能description已逐项核对，description本身总体准确。发现总控第47行将P14技能误称为P10—P14统筹者，已把`AUD-D1-001`从needs_research更新为confirmed；修复事实源是总控SKILL该处措辞，不需要改写十个专项description。
- D3：新增`P0-P14-routing-and-rule-matrix.md`，包含32项不带技能编号的自然语言请求、预期技能/阶段/任务锚点及边界。将`AUD-D3-001`更新为confirmed：人工矩阵已建立，但当前自动化fixture只有14项，缺少P0—P9场景、P14声音证据冲突和若干混合任务回归；没有进行模型盲测。
- D5：第五批完成16项高影响用户确认规则追踪；第六批完成P11—P14全部正式模块、模板、任务定义、资源注册及相关测试的静态交叉核对，未发现新的专业规则语义冲突。原`AUD-D5-002`审查缺口已收口为not_an_issue；具体资源漏载和测试缺口仍由各自D4/D7问题追踪。
- D7：完成主要用户规则到现有测试断言的反向抽查，发现测试反向固化和跨层覆盖盲区；尚未逐条反查全部历史fixture、全部测试和所有研究结论，`AUD-D7-002`保持needs_research。
- 本批没有运行测试或CI，不把静态断言核对描述为测试实测结果。


### 2.7 问题证据精度复核

- 复核`AUD-D4-008`时重新读取当前RT-13 fixture，确认它没有把P11-M05/M06列为必需模块；task-definitions也将两者按动作复杂度/术法VFX条件加载。原问题基于错误的fixture解读，已改为`not_an_issue`，不得继续在整改方案中把它当作真实缺陷。
- 复核`AUD-D7-004`时发现此前表述过度：测试断言的是一次单图像提示词编译只装配一个版式模板，并未禁止在项目中先建立四格身份母版、再单独编译八格补充细节板。真实缺口是char-8任务没有检查对应四格母版是否已存在或已规划，沿用`AUD-D4-013`；D7-004改为测试未覆盖此前置条件，而非测试直接固化互斥。


### 2.8 P11—P14任务资源装配深度复核

- 新增独立报告`P11-P14-resource-deep-review.md`，逐任务对照P11—P14专项SKILL、模块正文、task-definitions、resource-registry和相关测试。
- P11-T01—T05资源装配在本批检查范围内与技能正文一致；动作M05、术法/VFX M06及复杂空间P10-M08均按条件加载。重新核对RT-13后确认原`AUD-D4-008`依据不成立，已标记not_an_issue。
- P12-T01未装配Seedance adapter，沿用`AUD-D4-003`；P13-T04引用M03 Cue事实源的条件性资源需求仍沿用`AUD-D4-006`待研究。
- P14-T04专项技能明确要求按P12-M05和Seedance adapter审查视频提示词，但实际任务只装配P14-M04/P12-M08；新增`AUD-D4-015`。对应测试只验证P12-M08复用，未检查P12-M05/adapter，新增`AUD-D7-020`。
- 本批未运行测试/CI；所有结论均为任务定义、资源注册及测试源码静态对照。


- `AUD-D5-002`收口说明：P11—P14全部正式模块及任务/资源/测试映射已逐项复核。当前发现是资源装配与测试覆盖问题，不是P11—P14专业规则彼此矛盾；因此将原“审查尚未完成”事项关闭为not_an_issue，具体缺陷不随之关闭。


### 2.9 D7测试与fixture反向审查补充

- 新增`D7-test-fixture-reverse-review.md`，盘点当前31个Python测试文件和4份JSON fixture，并对已确认P1、P10—P14规则、CI边界及测试断言进行反向抽查。
- 确认P1旧布局测试仍固化来源登记/附属档案要求；沿用`AUD-D5-003`、`AUD-D7-011`，不把它带入当前P1技能。
- 确认P10 CHAR-8测试示例缺少四格母版引用；补充到`AUD-D4-013`和`AUD-D7-004`。
- 确认CI触发范围与创作阶段不接入CI的用户决定一致；本批没有运行CI。
- 全部测试函数/历史fixture的逐行语义审查仍未完成，`AUD-D7-002`继续needs_research。


- `AUD-D7-002` fixture盘点更正：当前`tests/fixtures/`共5份（4份JSON、1份Markdown），已逐份读取并与已确认用户规则反向核对；具体缺陷继续由各自问题ID追踪。本项不再作为未盘点fixture的待办，但完整测试断言审查仍未完成。


## 用户确认：新版项目体系唯一执行，不保留旧体系兼容

用户明确决定：新项目全部从新版P0初始化，使用新版配置、目录、阶段入口、任务与验收机制；不修复旧核验器，不保留新旧两套兼容流程。既有作品中已完成的剧本、原著整理、人物/场景/道具资产、分镜、提示词及其他成果继续保留，后续直接作为新版工作可引用的输入资源，不要求重建、批量迁移旧台账或重新通过旧核验器。

因此，以下历史核验器差异统一退出当前整改范围，并标记为`not_an_issue`，不是因为旧代码规则正确，而是因为旧工具已不再属于当前产品/工作流：
- AUD-D2-001：旧UPSTREAM把P10强制置于P9之后；
- AUD-D4-009：旧P1-T07任务编号；
- AUD-D4-011/AUD-D4-014：旧TASKS任务范围；
- AUD-D5-003：旧P1来源登记及附属文档要求；
- AUD-D7-011/AUD-D7-012：旧核验器测试断言。

历史脚本、测试和项目文件可留在Git中作为回溯资料，但不应被当作新项目入口、既有项目续作入口、当前验收依据或兼容性承诺。当前文档应明确标注退役；不以修复旧核验器来满足新版规则。


- `AUD-D4-016`补充：本轮核实当前CI的`unittest discover -s tests -v`会发现旧布局核验器测试文件；旧测试虽然不属于项目内容验收，却仍被技能仓库CI持续执行。因此“旧体系退出当前工作流”还需要在后续退役实施中将旧CLI/旧核验测试从当前受支持入口与CI测试集合中退出。该工作是停用旧体系，不是修复旧核验器。


## 第八批：旧体系退役边界与CI测试隔离复核

- 核实`scripts/n2d.py`仍注册`legacy`子命令并在执行时导入`legacy_view`；`tests/test_n2d_cli.py`明确断言该入口和旧项目验证脚本必须可用。
- `tests/test_n2d_configured_validation.py::test_legacy_actual_records`读取仓库内真实作品`projects/san-sui-ping-yao/00-project/artifact-manifest.json`，验证legacy投影结果；这不是合成临时项目测试。
- `tests/test_n2d_validation.py`仍覆盖旧`Validator`项目清单模型及历史P1/P2/P10等门禁。当前CI通过`unittest discover -s tests -v`会执行整个测试目录，因此这些旧测试仍在持续运行。
- `scripts/n2d_validation.py`并非整体可删除：`validate_configured`、`check_prompt_references`等仍被新版CLI调用；需在未来退役实施中区分旧`Validator/legacy_view/legacy CLI`与新版配置校验和提示词检查，不可粗暴删除整个模块。
- `README.md`第38行仍将`validate_project.py`和`validate_artifacts.py`称为可按需手动运行的项目辅助工具，与新项目唯一新版体系决策冲突。
- `test_ci_scope_policy.py`对真实项目目录的检测只匹配两种固定字符串写法，漏掉了上面通过`Path(__file__).resolve().parents[1]`构造的真实项目路径；因此该测试目前提供了不完整的隔离保证。
- 本批只做静态审查和问题登记，没有修改旧CLI、旧核验器、旧测试或README执行入口，也没有运行测试/CI。


## 第九批：P0初始化、阶段路由与任务契约测试复核

- 核对P0五项结构化任务定义与`test_n2d_resources.py`。确认P0任务定义当前为T01→T02→T03→T04→T05的线性前置链；测试`test_p0_exact_task_section`只验证依赖数量，没有验证每项任务实际依赖的前置任务ID，新增`AUD-D7-022`。
- `test_registered_p0`只检查返回的第一个资源正文含有任务ID，不核对实际资源ID、完整必需资源集合及依赖资源是否正确装配；与同一测试文件的其他阶段相比，P0实际装配断言粒度偏弱，纳入AUD-D7-022。
- 核对`workflow-anchors.md`与`phase-validation-spec.md`的P0新项目入口规则，发现前者仍称`--project`可用于旧接口兼容，后者明确新项目只使用`--config FILE`且不提供旧布局兼容回退；新版CLI的若干子命令也保留`--project`参数别名。新增`AUD-D5-004`，并将旧CLI/旧参数入口退役纳入`AUD-D4-016`。
- 复核14项横向路由fixture：它们覆盖P10—P14的若干专业对象、局部修订、完整重做、来源恢复和跨阶段诊断，但没有P0—P9任务对象案例；该缺口已由`AUD-D7-001`、`AUD-D7-016`、`AUD-D3-001`登记，本批不重复建ID。
- fixture的`description`明确声明其验证确定性路由契约和锚点，不单独证明模型行为；测试也仅静态验证预设技能/任务/模块。故本批不把“未执行真实模型路由”重复登记为新问题，继续沿用`AUD-D3-001`与`AUD-D7-006`追踪自动化场景扩展及模型盲测。
- P0初始化测试覆盖dry-run、screenplay-only、production-only、双部分、增量扩展、禁止覆盖、回滚、并发锁及缺失旧状态；本批静态抽查未发现测试将旧`00-project`结构强制作为新版初始化输出。
- 本批未修改技能/脚本/测试，没有运行测试或CI；结论来自源文件、任务定义和测试断言的静态对照。


## 第十批：P10资产模板、风格库与条件装配反向核验

- 新增独立报告：[`D10-p10-asset-template-style-library-assembly-review.md`](D10-p10-asset-template-style-library-assembly-review.md)。
- 核对P10九类模板、模板编译器、三个P10相关测试文件、提示词引用检查、74张风格卡的Schema/索引/适配规则及P10任务定义/资源注册。
- 复核人物四格身份母版/八格补充板规则：T03仍将char-4、char-8、none作为互斥单值；CHAR-8 fixture的references为空，测试没有验证对应四格母版已存在或已规划。沿用AUD-D5-001、AUD-D4-013、AUD-D7-004。
- 复核场景/道具/静态特效条件装配：T04仍将M04、M05、M06无条件列为required；测试只检查场景模板/M08加载，没有检查不相关专业模块是否被排除。沿用AUD-D4-012、AUD-D7-013。
- 风格库结构测试覆盖74卡、媒介分类、参数槽、Schema、索引、查询推荐及阶段提取；但风格卡到P10提示词的集成样例仅用卡01，并由测试代码人工填写CHAR-4变量，未覆盖多媒介、多资产类型及卡片条件/负向约束转译。新增AUD-D7-023（S2）。
- 明确模板编译器将语义状态标记为NEEDS_REVIEW是正确边界；机械插值成功不等于专业语义验收，不应通过自动化替代专业审稿。
- 本批未运行测试/CLI/CI，未修改任何技能、任务、资源注册、模板、脚本、测试或fixture；不进入整改实施。


## 第十一批：P11分镜设计、镜头语言与故事板预演反向核验

- 新增独立报告：[`D11-p11-storyboard-and-previsualization-review.md`](D11-p11-storyboard-and-previsualization-review.md)。
- 核对P11专项技能、M01—M09、七类模板锚点、T01—T05任务定义与资源注册、`n2d_storyboard.py`、`test_n2d_storyboard.py`、`test_production_prompt_contract.py`及跨阶段路由fixture。
- AUD-D4-004更新为confirmed：T02处理人物/道具交接状态，但M02/M03要求按M07记录状态事件，T02未装配M07；T03对M01的引用继续结合前置产物继承问题AUD-D4-010判断，不要求无条件重复加载M01。
- 新增AUD-D7-024（S2）：摄影机投影字段只检查dict类型，空对象也可能通过；现有测试缺少空camera负例。未知距离仍应允许保留，不应强制编造。
- P11专业规则测试仍以资源锚点、结构引用、状态事件和面板映射为主；空间轴线、无依据换位、动作接触因果及信息可达性尚无可重复的受控专业审查样例。本批将其作为最终整改设计方向记录，不另造重复问题ID。
- P11自然语言路由矩阵已有R17—R19等案例，但自动化fixture中P11独立自然语言请求仍有限；沿用AUD-D3-001。
- 本批未运行测试/CLI/CI，未修改技能、任务定义、资源注册、校验器或测试代码。


## 第十二批：P12视频提示词、Seedance适配与时间轴反向核验

- 新增独立报告：[`D12-p12-video-prompt-and-seedance-review.md`](D12-p12-video-prompt-and-seedance-review.md)。
- 核对P12专项技能、M01—M08、Seedance 2.5专用适配、七段式唯一模板、生成段规划、跨段连续性、对白/声音同步、质量审查、`n2d_video.py`、`n2d_compile.py`、`test_n2d_video.py`、`test_production_prompt_contract.py`及P12自然语言路由fixture。
- 未发现正式P12技能仍强制“一镜一提示词”；“一镜一个主要动作目标”属于单镜内部动作组织原则，不等同于一镜一生成段。
- AUD-D4-003/AUD-D7-005继续confirmed：P12-T01未装配Seedance 2.5适配器，现有测试只验证适配器可单独读取，未验证实际任务装配。
- 新增AUD-D7-025（S2）：`compile_video`在缺少`segment`字段时跳过生成段结构验证，仍可仅凭七段式正文编译；测试没有缺失segment负例，且当前没有明确区分正式生成段编译与standalone草拟模式。
- P12七段式、多镜头生成段、镜内相位拆分、时间域分离、P11状态引用、计划素材与实际挂载分离、P12/P13声画职责边界已有明确正文及结构测试；真实模型输出的语义遵循、完整对白来源链及跨段声画效果仍不能由当前编译器证明。
- P12自然语言fixture对多镜头合段、镜内相位拆段、跨段状态局部修订等意图覆盖不足，沿用AUD-D3-001。
- 本批未运行测试/CLI/CI，未生成媒体，未修改技能、任务定义、资源注册、编译器、测试或路由fixture。


## 第十三批：P13声音设计、配音与后期剪辑反向核验

- 新增独立报告：[`D13-p13-audio-design-and-post-production-review.md`](D13-p13-audio-design-and-post-production-review.md)。
- 核对P13专项技能、M01—M04、BGM Cue Sheet可选模板、`n2d_audio.py`、`n2d_project.py`项目索引/查询、`test_n2d_audio.py`、`test_n2d_sound_records.py`、P12→P13声音引用及P13→P14终审契约。
- P13专业正文覆盖角色声音基准、逐句配音、环境声/动作音效、音乐、剪辑/声桥及P12/P13事实边界；四类声音记录已进入项目索引，编译器保留来源并明确NEEDS_REVIEW，不冒充真实音频生成/听审。
- AUD-D7-017继续confirmed并补充：BGM Cue Sheet虽为可选模板，但当前索引/编译器只支持voice_profile、utterance、sound_event、edit_link，没有Cue专属记录类型、按Cue ID查询/版本引用和字段校验。
- AUD-D4-006继续needs_research并细化：P13-T04只装配M04，但M04引用P13-M03 Cue及P12-M07声音事实源；需区分专业模块条件加载与项目源记录按需查询，不应无条件装配所有跨阶段模块。
- 新增AUD-D7-026（S2）：P13音频记录校验器对缺失schema_version默认按1处理；record.scope显式为null/非对象时可能抛出未处理异常，缺少输入信封负例。
- P13→P14的Cue字段/状态、补充替代、素材状态、听审状态及版权证据回归仍由AUD-D7-017追踪；P13自然语言路由仍由AUD-D3-001追踪。
- 本批未运行测试/CLI/CI，未生成或听审音频，未修改技能、任务定义、资源注册、索引、编译器、测试或路由fixture。


## 第十四批：P14提示词组装与最终验收反向核验

- 新增独立报告：[`D14-p14-package-assembly-and-final-acceptance-review.md`](D14-p14-package-assembly-and-final-acceptance-review.md)。
- 本批补充核实了I06-02C：P14并非只有Markdown流程，已有`scripts/n2d_package.py`、统一CLI的`compile package`入口和`tests/test_n2d_package.py`。其结构覆盖目标/批次、来源解析、revision/sha256、selector、工作线共享、目标—来源映射、未提供正文、计划媒体、临时输出及失败不覆盖。
- P14技能职责、M01—M05、五项任务及五个模块注册总体一致；P14源稿/执行稿单一来源原则与package派生视图契约相符。结构编译成功仍固定为NEEDS_REVIEW/NOT_ACCEPTED，不等同专业审查或用户验收。
- AUD-D4-015/AUD-D7-020继续confirmed：P14-T04漏载P12-M05和Seedance adapter，测试未断言该装配。
- 新增AUD-D4-018（S2 needs_research）：P14-T05没有明确package CLI的适用条件、输入JSON派生来源及编译结果回写边界；不要求简单任务无条件调用CLI。
- 新增AUD-D7-027（S2 confirmed）：package项目索引集成测试只覆盖正式剧本和P10资产，缺少P11故事板、P12生成段/参考映射、P13声音记录的同包组合消费回归。
- P14声音证据回退场景继续由AUD-D3-001追踪；P13 Cue Sheet结构化追踪继续由AUD-D7-017追踪。
- 本批发现`scripts/n2d_validation.py`旧TASKS常量与新版任务数量不一致，但该旧布局验证器已按AUD-D4-011/AUD-D7-012退役，本批明确排除，不恢复双体系兼容。
- 本批未运行测试/CLI/CI，未执行真实项目package编译，未生成媒体，未修改技能、任务定义、资源注册、编译器、测试或路由fixture。

## 第十五批：P0—P14全体系集成增量复核

- 新增独立报告：[`D15-p0-p14-integrated-seven-dimension-review.md`](D15-p0-p14-integrated-seven-dimension-review.md)。
- 本批以第四批跨阶段集成审查、第五批路由与规则矩阵为基线，不重新设计P0—P14架构；增量复核D1—D7问题及第六至第十四批新证据。
- 确认当前结构化任务29项（P0五项、P10—P14二十四项），资源注册90条；P1—P9继续采用Markdown任务锚点，不强制迁移到结构化任务JSON。
- 确认资源装配缺口和局部修订依赖状态语义问题仍由既有AUD-D4-003/004/005/006/010/012/015等追踪；自然语言路由和测试闭环缺口仍由AUD-D3-001、AUD-D7-016/019/020/027等追踪。
- 新增AUD-D6-004（S2 confirmed）：README批次报告索引停留在第九批，未登记已存在的D10—D14报告。本批同步补齐索引至第十五批。
- 本批复核前问题登记55项；新增后56项：confirmed 42、probable 2、needs_research 3、not_an_issue 9；S1 18、S2 38。数量仅用于盘点，不代表独立整改工单数。
- 建议按六组整改依赖推进：总控/阶段事实源与任务覆盖；横向路由与局部修订；专业模块资源装配；P10资产/风格跨层闭环；P11—P14机械契约与完整交付集成；测试可靠性与测试边界。
- 本批仅静态审查和审查记录维护；未运行测试/CLI/CI，未修改技能、任务定义、资源注册、机械脚本或测试行为。
## D包验收证据（2026-12-09）

PR #183，核验提交 `b43c6141d961a6a1f4826dbef59596af4c6cef9c`；CI 48197087118 实际日志：368项测试、53项结构检查、0错误。以下为整改验证通过、待用户确认合并的关闭依据，不提前标记已合并。

| 问题 | 实际证据 | 结论 |
|---|---|---|
| AUD-D5-001 | P10 SKILL、M03、风格转译统一四格基础与八格按需追加；任务装配核验计划/已有母版 | 整改验证通过 |
| AUD-D4-013 | test_detail_board_identity_master_contract、test_detail_board_resolves_project_master、test_integrated_professional_input；八格fixture修正提交5213200 | 整改验证通过 |
| AUD-D7-004 | 缺失、错误身份、错误模板、过期版本及跨工作线授权正负例 | 整改验证通过 |
| AUD-D7-023 | p10_style_translation_execution.json 独立专业输入；test_independent_professional_style_execution 实际编译四类资产及负例；风格继承与资源装配回归 | 合成案例整改验证通过 |

九类衍生契约、静态特效独立编译、白模边界、跨阶段风格继承及连续场景记录回归均通过。专业审查依据实际卡片及合成输入；未逐卡验证全部74卡的模型表现，未生成媒体，未将机械匹配视为用户验收。D包未修改真实作品。全局旧入口退役仍归F包；E包须待D合并后启动。

2026-12-09 用户确认合并 PR #183，GitHub 返回 merged=true，main 合并提交 `725228988fecf671e82f6149a9b7fcaefea378b0`。上述四项按已登记证据关闭；合成案例及真实媒体验证边界不变。

## E包实施证据（PR #185，机械回归通过）

- AUD-D7-024：空camera拒绝、最小投影允许，c46148d、d56d791。
- AUD-D7-025：正式生成段统一结构校验，99a0968、adc0801。
- AUD-D7-026：显式版本及范围诊断，e4c43fe、45f32c1、4293803。
- AUD-D7-017：可选bgm_cue索引、编译、状态、引用及证据测试；93e7783至6c9d10e相关提交。证据声明不等于实际听审或授权核实。
- AUD-D7-027：完整制作链七类来源联合测试，996198a、06d2d6e；正式P12嵌套声音引用统一5f7146f、194bb1a。
- AUD-D4-018：N2D-P14-M05按需package CLI衔接，e0f25f8。
- CI 48203764700 success：376测试、53技能结构检查、0错误，head 6ee3619。机械整改证据通过，不代表真实媒体验收；PR待用户确认合并。


## F包测试可靠性与旧专项工具退役证据（PR #186，实施中）

- 依据综合整改设计§8.1—8.5执行；不扩展P1—P8专项深化审查。
- F-01：P0依赖测试断言具体前置任务ID、拓扑顺序及声明/装配资源集合；畸形依赖、缺失依赖、循环依赖有负例。提交 e54df36、e5fe496。
- F-02：活动测试使用临时合成项目；移除读取真实《三遂平妖传》项目简报的生产提示词测试；CI路径隔离使用AST扫描字面量，边界及局限见F04报告。
- F-03：删除WUGUO专用校验器及测试、旧布局CLI入口与包装器；不保留兼容层。现行 validate_configured、check_prompt_references、scoped_artifacts、dependency_checks 已恢复并保留。
- F-04：新增 F04-test-quality-review.md；CLI资源断言检查确切资源ID、依赖ID及顺序；跨阶段路由、模块资源加载、package错误路径及输出保护已复核。
- CI 48211998003 success：369项测试、53项技能结构检查、0错误，head 54345c9。文档索引/交接更新提交1bf55a3及其后续CI仍需核验。
- F-05已完成首轮全局集成回归，见 F05-global-integration-review.md。F-06最终验收见 F06-final-acceptance.md；最终PR head CI 48212723042 success（369测试、53结构检查、0错误）。PR #186尚未合并，等待用户确认。CI通过只证明机械回归，不代表真实模型创作或媒体效果验收。

- F-05：全局旧入口代码搜索、新版开发入口与跨阶段回归核验记录见 `F05-global-integration-review.md`；CI 48212332759 success（369测试、53结构检查、0错误）。
- F-06：最终差异、工具退役范围、保留的现行函数、项目资料保护、登记/索引/交接一致性及最终head CI核验见 `F06-final-acceptance.md`。


## G01：A—F合并成果与问题登记第一轮核销（2026-12-09）

本轮核对基线为GitHub默认分支 `main`，并检查A—F实施PR的合并状态、关键文件、任务资源定义、测试断言及最终验收报告。只对有可定位实现和回归证据的问题更新为resolved；不以PR合并或CI成功本身替代逐项核对。

### 已核销问题

| 问题 | 核销依据 | 实施证据 |
|---|---|---|
| AUD-D1-001 | 总控P10—P14职责描述已纠正，P14限定为制作域全量审查；总控、workflow-anchors与phase-validation-spec职责关系有一致性测试 | PR #180；`test_controller_workflow_and_validation_have_one_way_responsibilities` |
| AUD-D4-001 | P10-M10已登记，且装配到P10-T03、P10-T04 | PR #183；main的resource-registry.json、task-definitions.json |
| AUD-D4-003 | P12-T01启用模型适配器解析，不再缺少模型适配契约 | PR #182；main的task-definitions.json及P12资源测试 |
| AUD-D4-004 | P11-T02已装配P11-M07状态事件模板 | PR #182；main的task-definitions.json |
| AUD-D4-006 | P13-T04按segment_audio条件装配P12-M07，按music_cue条件装配P13-M03；不再要求无条件加载全部跨阶段模块 | PR #182；main的task-definitions.json |
| AUD-D4-007 | P6任务锚点在总控专项技能中可定位，且声明任务锚点有逐项唯一性测试 | PR #180；PR #186 F-04 |
| AUD-D4-002 | P9-T01—T08在专项技能中均链接到对应N2D-EXEC-P9-T01—T08执行锚点；总控局部任务索引也逐项定位任务与执行锚点 | PR #181；main的总控SKILL.md与P9专项SKILL.md |
| AUD-D4-012 | P10-T04将场景、道具、静态特效及复杂空间模块改为按对象/条件装配 | PR #182；P10资源正反例 |
| AUD-D4-015 | P14-T04已装配P12-M05并启用模型适配器解析 | PR #182；main的task-definitions.json |
| AUD-D6-001 | 总控、阶段映射与验收规范的职责指引已形成单向关系并有回归断言 | PR #180 |
| AUD-D4-005、AUD-D4-010 | 总控明确“执行前置任务、验证既有成果、继承必要上下文、局部修订与影响回归”四种状态，并要求读取实际配置、产物路径/版本/验收状态和上下游引用；依赖顺序不再被解释为每次重跑 | PR #181；main的总控SKILL.md“任务意图与前置成果状态判定” |
| AUD-D6-003 | WUGUO专用校验器及测试已从当前活动工具/测试集删除 | PR #186；F-06 |
| AUD-D6-004 | 审查索引已列出第1—15批及F包记录 | PR #186；README |
| AUD-D7-001 | P0—P9任务对象自然语言路由案例已补入自动化fixture | PR #181；PR #186 F-04 |
| AUD-D7-003 | 模块锚点检查按注册表和实际锚点通用扫描，不再遗漏P10-M10 | main的test_module_reference_policy.py及resource-registry.json |
| AUD-D7-005 | P12任务模型适配解析及资源装配已有回归验证 | PR #182 |
| AUD-D7-006 | 十个专项技能description已加入修订能力语义断言；该项仅关闭静态description覆盖缺口，不代表真实模型盲测完成 | PR #181；PR #186 F-04 |
| AUD-D7-007 | WUGUO专用活动测试及工具已删除 | PR #186；F-06 |
| AUD-D7-008 | workflow-anchors声明的阶段任务锚点已有逐项唯一性检查 | PR #186；F-04 |
| AUD-D7-009 | 跨阶段fixture不仅检查技能/锚点，还验证实际注册资源解析与装配 | PR #182；PR #186 F-04 |
| AUD-D7-010 | 测试直接核对声明任务范围与技能中的正式HTML任务锚点 | PR #186；F-04 |
| AUD-D7-013 | P10场景/道具对象的专业模块按条件装配，测试覆盖实际选择 | PR #182 |
| AUD-D7-014 | P1—P9声明任务锚点与专项技能正文已有映射/唯一性回归 | PR #180；PR #186 |
| AUD-D7-015 | P6-T01—T04均可按正式任务锚点定位 | PR #180；PR #186 |
| AUD-D7-016 | P5—P9局部改写、审稿、连续性等自然语言任务对象已加入路由案例 | PR #181 |
| AUD-D7-018 | AGENTS测试改为检查职责边界，不再使用固定字符长度门槛 | PR #186；F-04 |
| AUD-D7-019 | 总控路由表、workflow-anchors映射及实际专项技能入口已有独立预期一致性检查 | PR #180；PR #186 |
| AUD-D7-020 | P14-T04的P12-M05和模型适配解析已有任务定义及回归断言 | PR #182 |
| AUD-D7-021 | 活动测试改用临时合成项目，路径隔离检查升级为AST字面量扫描；其无法识别所有动态路径拼接的边界保留在F-04 | PR #186；F-04 |
| AUD-D7-022 | P0依赖测试已核对具体前置任务ID、拓扑顺序及资源集合，并增加畸形依赖负例 | PR #186；F-04 |

### 保持开放或待研究的问题

- `AUD-D3-001`：自动化路由案例已扩展，但真实模型盲测尚未完成。
- `AUD-D6-002`：P9编辑/审稿职责交叉仍需逐段事实源归属核查，不因PR #181修改了相关内容就预先关闭。
- `AUD-D4-016`、`AUD-D5-004`：旧legacy入口和包装器已删除，但CLI仍保留`--project`参数别名，尚未完全符合新版唯一参数入口。
- `AUD-D4-017`：根README仍推荐已删除的旧核验器包装器，用户入口文档尚未同步。
- `AUD-D7-002`：F-04完成关键活动测试的行为审查，但不等同于原登记范围内全部测试函数/断言的逐项语义审查。
- `AUD-D6-002`继续保留probable，待逐段事实源归属核查。

### 本轮状态边界

- PR #180、#181、#182、#183、#185、#186均已合并；F-06最终CI为369项测试、53项技能结构检查、0错误。
- 上述CI与测试只证明相应机械契约和合成案例，不证明真实模型任意自然语言行为、真实创作质量或实际媒体生成效果。
- 本轮没有修改技能正文、项目作品或机械脚本；只核销问题登记中已有实现证据充分的条目。


## G01第二批：旧参数别名与核验器文档退役（PR #188）

- `AUD-D4-016`、`AUD-D5-004`：`scripts/n2d.py` 的 `project` 与 `video-check` 子命令已删除 `--project` 别名，只接受 `--config`。新增CLI负例，旧参数均返回 `INVALID_ARGUMENTS`。
- `AUD-D4-017`：根README已改为说明当前统一 `n2d.py check` 按需入口；`phase-validation-spec.md`删除旧核验器包装器名称；`scripts/README.md`重写当前check实际范围，明确其检查配置/状态/已登记依赖，不冒充旧式全项目内容验收器。
- PR #188 CI run `48216437921` success：开发工具与技能契约测试、技能结构、风格索引检查全部通过。
- 旧参数残留扫描：活动CLI源码、根README、scripts/README、phase-validation-spec均无`--project`、`validate_project.py`、`validate_artifacts.py`残留；测试中保留旧参数字符串仅用于拒绝负例。
- 本批不删除仍在使用的新版 `validate_configured`、`check_prompt_references`、项目索引与编译逻辑；不建立兼容层；未修改真实项目作品。


### AUD-D6-002 证据更新（G01第三批）

- 证据报告：[`G01-P9-editorial-fact-source-review.md`](G01-P9-editorial-fact-source-review.md)。
- 逐段核实：`screenplay-writing.md` 的“文风与改编原则”“编辑与修订顺序”“连续性与影视可执行性”“验收”，分别与 `p9-editorial-pipeline.md` 第1、4、6、9—10节存在重复规范性内容；主技能亦有部分重复摘要。
- 区分：T04的M01—M03专业写作方法归 `screenplay-writing.md`；T02诊断、T03编辑流程、T05连续性审读、T06独立审稿、T07复审、T08定稿交付归 `p9-editorial-pipeline.md`。摘要/引用不等于重复事实源。
- 测试现状：已有测试检查T01—T08锚点和T04资源引用，但未检查同一专业规则是否在多个文件重复定义。
- 状态从 `probable` 更新为 `confirmed`；严重度维持S2。只更新审查记录，尚未授权修改P9执行文件。


### G01第四批（01）：旧核验器实现及活动测试残留

- 证据报告：[`G01-D7-test-assertion-semantic-review-01.md`](G01-D7-test-assertion-semantic-review-01.md)。
- `scripts/n2d.py`当前仅调用新版`validate_configured`与`check_prompt_references`；`scripts/validate_skills.py`仍调用`skills_cli`。不得因旧核验器与现行技能检查同处`n2d_validation.py`而删除整个模块。
- 旧`Validator`类和`cli(mode, argv)`仍存在；`tests/test_n2d_validation.py`导入旧类并验证`00-project`、P1来源登记/冻结版/附属文件及旧P10/P11门禁。
- 当前CI使用`python -m unittest discover -s tests -v`，故上述旧测试仍在执行。PR #186删除旧包装器不等于旧内部实现和测试已全部退役。
- `AUD-D4-016`重新确认为confirmed；`AUD-D7-011`、`AUD-D7-012`从not_an_issue更正为confirmed。此为修正此前过早关闭，不是恢复旧核验器兼容。
- `AUD-D7-002`仍为needs_research；本批仅深入审查旧Validator测试和共享工具部分文件入口，未完成全测试集断言审查。


### G01第四批（02）：P10/P11测试语义抽查

- 证据报告：[`G01-D7-test-assertion-semantic-review-02.md`](G01-D7-test-assertion-semantic-review-02.md)。
- P10：核对四格/八格任务装配、CHAR-8四格身份母版依赖、planned/available引用、项目索引解析、风格转译证据及衍生提示词测试。确认模板正文不出现“四格母版”管理字样，不等于禁止四格引用；引用契约另有独立正反例覆盖。
- P11：核对五任务条件资源、P10白模复用、未知距离/画外存在、面板边界与剪辑点分离、状态事件顺序及实例级诊断。结构校验OK不等于专业镜头质量验收。
- 本批为静态抽查，未运行测试/CI；未新增问题ID。`AUD-D7-002`继续needs_research，尚未完成P12—P14及共享工具全部断言语义审查。


### G01第四批（03）：P12模型文本容量证据错配

- 证据报告：[`G01-D7-test-assertion-semantic-review-03.md`](G01-D7-test-assertion-semantic-review-03.md)。
- `model-adapters.md`规定未确认能力留空；资源登记却把无关平台设计预算15000写入Seedance 2.5的max_text_characters，并把未独立核验的HappyWan 25000写入同一字段。
- `n2d_video.compile_video`对非空max_text_characters实施强制拒绝；`test_model_text_character_boundary`将两项未经模型专属证据支持的数值固化为编译边界。
- 新增`AUD-D5-005`、`AUD-D7-029`，均confirmed/S1。未修改模型登记、编译器或测试；后续整改必须先处理证据归属，不得猜测替代数字。
- `AUD-D7-002`继续needs_research。


### G01第四批（04）：P12/P13/P14声画与交付接口测试语义抽查

- 证据报告：[`G01-D7-test-assertion-semantic-review-04.md`](G01-D7-test-assertion-semantic-review-04.md)。
- P12：抽查生成段/多镜映射、时间域、计划参考、七段式正文、结构状态与语义验收分离、P10/P11/P13来源版本解析。
- P13：抽查四类声音记录、可选Cue、P12固定版本引用、text_reviewed/audio_reviewed/rights_verified等独立证据状态。
- P14：抽查目标覆盖、not_provided/not_applicable/missing/unindexed区分、跨工作线授权、哈希/版本及最终NOT_ACCEPTED边界。
- 本批未发现新的反向固化断言；模型文本容量问题继续由AUD-D5-005/AUD-D7-029跟踪。静态审查，未运行测试/CI。
- `AUD-D7-002`继续needs_research；剩余共享工具测试、全部fixture及历史规则反向核对尚未完成。


### G01第四批（05）：共享工具及项目作用域测试抽查

- 证据报告：[`G01-D7-test-assertion-semantic-review-05.md`](G01-D7-test-assertion-semantic-review-05.md)。
- 抽查配置/初始化、CLI、production独立入口、工作线作用域、依赖图、资产索引和跨工作线共享引用测试；未发现新的反向固化问题。
- 退役旧Validator时须保留新版共享符号：`PROMPT_OUTPUTS`、`scoped_artifacts`、`dependency_checks`、`validate_configured`、`check_prompt_references`以及技能校验所需`validate_skills/skills_cli/Report/save_report`。不得整文件删除`n2d_validation.py`。
- 补充`AUD-D7-029`证据：`test_n2d_resources.py::test_registered_models_share_methods_and_differ_in_capacity`也固化HappyWan 45秒及各类型/总参考数量限制；相应资源登记未独立核验。
- 本批静态审查，未运行测试/CI；`AUD-D7-002`继续needs_research。


### 提示词容量上限问题范围确认（G01第四批后续修正）

用户已明确：本项仅是P12提示词容量上限设置问题，不扩大为其他模型参数或模型能力体系审查。此前报告03/05中涉及HappyWan时长、参考数量等内容不属于本问题，已从报告与登记中移除。整改只处理提示词容量上限登记、对应编译限制和错误边界测试。


### G01第四批（06）：跨阶段路由、模块索引与风格库测试抽查

- 证据报告：[`G01-D7-test-assertion-semantic-review-06.md`](G01-D7-test-assertion-semantic-review-06.md)。
- 核对25个合成自然语言路由案例的入口/任务/模块解析、资源装配、局部修订与完整重做区分、跨阶段事实源路由；CI静态fixture不能代替真实模型盲测，`AUD-D3-001`保持开放。
- 核对P0—P14阶段映射、任务锚点唯一性、完整模块编号、resource-registry与实际专业资源一一对应，以及CI不检查真实项目的边界。
- 抽查74组风格库Schema/索引/检索/推荐/阶段提取和P10合成提示词样例。结构与索引通过不等于74卡逐卡专业审查或真实模型生成效果验收。
- 已纠正AUD-D5-005/AUD-D7-029及报告03/05的范围：只保留提示词容量上限问题，移除时长、参考数量等无关扩展。该项只需纠正对应上限与测试。
- `AUD-D7-002`继续needs_research；尚未完成所有31个测试文件的每条断言逐项审查。


### G01第四批（07）：旧Validator测试契约完整范围

- 证据报告：[`G01-D7-test-assertion-semantic-review-07.md`](G01-D7-test-assertion-semantic-review-07.md)。
- 逐段核对`tests/test_n2d_validation.py`：旧Validator活动测试覆盖P0、P1/P2、P4/P5、P10/P11及旧通用阶段/工件门禁，不限于此前举例的P1/P10。
- 同文件中三项`validate_skills`测试仍属当前技能开发检查，应迁移保留；其余调用旧Validator的项目布局测试应随旧实现一起退役。
- 保留新版CLI拒绝legacy/旧参数的负例，以及新版`validate_configured`、`check_prompt_references`、作用域/依赖图和技能校验共享功能；不保留旧项目兼容。
- `AUD-D4-016`、`AUD-D7-011`、`AUD-D7-012`继续confirmed；`AUD-D7-002`继续needs_research。


### G01第四批（08）：全部Fixture语义核对

- 证据报告：[`G01-D7-test-assertion-semantic-review-08.md`](G01-D7-test-assertion-semantic-review-08.md)。
- 已逐份核对`cross_stage_skill_routing_cases.json`、`p10_asset_matching_examples.json`、`p10_prompt_examples.json`、`p10_style_translation_execution.json`及`p10_t01_execution.md`。
- Fixture总数更正为5份（4 JSON + 1 Markdown），全部明确为合成/测试输入；未发现把测试内容伪装成真实项目事实、把planned媒体说成已生成或把四格/八格写成互斥选择。
- `AUD-D7-002`的fixture盘点部分已完成；全部31个测试文件的每条断言语义审查仍未完成，状态保持needs_research。


### G01第四批（09）：预演、P12节点、版本锁、端到端与扫描测试

- 证据报告：[`G01-D7-test-assertion-semantic-review-09.md`](G01-D7-test-assertion-semantic-review-09.md)。
- 五个测试文件完成逐方法静态审查：`test_n2d_c02_nodes.py`、`test_n2d_preview.py`、`test_n2d_resource_versions.py`、`test_n2d_integration.py`、`test_suspect_glyph_scan.py`。
- 新增`AUD-D7-030`：疑似字符扫描器对缺失/空目录误报no_hits，测试缺少负例。
- 新增`AUD-D7-031`：P12计划引用排除测试未构造planned引用记录，未覆盖状态专属判断分支。
- P10—P14共享索引端到端集成测试覆盖剧本、资产、故事板、生成段、声音及P14八类交付目标，支持`AUD-D7-027`关闭。
- 本批静态审查，未运行测试/CI；`AUD-D7-002`继续needs_research。


### G01第四批（10）：P12视频测试全部方法逐项核对

- 证据报告：[`G01-D7-test-assertion-semantic-review-10.md`](G01-D7-test-assertion-semantic-review-10.md)。
- `tests/test_n2d_video.py`全部48项测试方法已逐项静态审查，覆盖生成段结构、时间轴、计划/挂载引用、引用职责、七段式正文、条件节点、项目索引、CLI与文件保护。
- 未发现新增反向固化问题；提示词容量上限继续由`AUD-D5-005/AUD-D7-029`追踪。
- planned引用条件排除的状态专属负向测试不足，继续由`AUD-D7-031`追踪。
- 本批未运行测试/CI；`AUD-D7-002`继续needs_research。


### G01第四批（11）：资源装配与P11故事板测试逐项核对

- 证据报告：[`G01-D7-test-assertion-semantic-review-11.md`](G01-D7-test-assertion-semantic-review-11.md)。
- `tests/test_n2d_resources.py`全部25项与`tests/test_n2d_storyboard.py`全部19项测试方法完成静态语义核对。
- P10条件资源、四格身份母版/八格细节板、P11状态事件/摄影投影/面板映射及P12—P14模块装配断言与现行规则一致；未新增问题ID。
- 历史D12的Seedance专用adapter要求已由PR #182 C03“统一全能素材参考专业方法及模型能力配置、移除厂商专属资源”替代；当前模型能力解析与不加载厂商专属adapter资源的测试符合现行设计，不重新打开已被后续方案替代的旧结论。
- 本批未运行测试/CI；`AUD-D7-002`继续needs_research。


### G01第四批（12）：P13声音与P14交付包测试逐项核对

- 证据报告：[`G01-D7-test-assertion-semantic-review-12.md`](G01-D7-test-assertion-semantic-review-12.md)。
- `tests/test_n2d_audio.py`全部20项、`tests/test_n2d_package.py`全部25项测试方法完成静态语义核对。
- 新增`AUD-D7-032`：P14 Cue证据边界测试将P13 bgm_cue载荷挂入P12 segments来源，缺少Cue正确P13来源身份的正负例。
- P13 Cue字段、独立证据状态、P12声音引用及P14交付覆盖/来源/风格基线测试整体符合现行规则；不重新打开已由现有实现与测试覆盖的AUD-D7-017。
- 本批未运行测试/CI；`AUD-D7-002`继续needs_research。

| AUD-D1-002 | D1 | `storyboard-development` frontmatter description现明确声明整场与分镜诊断、导演层专业审查、获授权局部修订及修订后复验；独立表演/摄影/调度/剪辑/动作请求仍直接分流对应横向专业技能，静态一致性测试保护入口声明与正文T05审查契约。此证据验证技能入口描述和静态路由边界，不代表真实模型盲测或运行时识别率 | resolved | S2 |

| AUD-D2-002 | D2 | #563 专项研究确认：旧布局 task-log 非新版制作状态入口，缺横向预置项本身不是缺陷；21 项定义无纵向依赖，现行 production-state 可保存单一横向 current_task（隔离 CLI 实测），但缺一般横向实例身份、精确未完成位置/模式与返回关系的统一持久化、复验及关闭契约。既有 p11_task_recovery 仅覆盖 P12-T03→P11-T03/CAM-T02→P12-T03；未证明真实生产状态丢失。证据与待确认复用方案见 [#563专项研究](../../research/p11-horizontal-task-state-lifecycle-research.md) | confirmed | S2 |
| AUD-D3-002 | D3 | 历史`P0-P14-routing-and-rule-matrix.md`仍记载自动化fixture只有14项；当前`cross_stage_skill_routing_cases.json`有34项RT-01—RT-34，历史审查说明仍记载33项且测试方法名仍为`test_thirty_three_scenarios_are_present_and_unique`（断言已检查34项），可能误导覆盖范围判断 | confirmed | S2 |


### I11-06（D5）复核记录

- 报告：[I11-06 P0—P14专业规则跨层一致性审查](I11-06-professional-rule-consistency-review.md)。
- 审查基线：I11-05合并提交 `a9c080e6e1e140bd741c9dd22ae1a7820dafaeba`；审查方式为当前源码、任务/资源注册、模板、适配器、测试和既有审查证据静态交叉核对。
- P0—P14主要专业职责与事实源边界总体一致；未发现需要推翻阶段/专业包设计的新冲突。
- AUD-D5-001复核当前P10 T03/T05、`n2d_resources.task()`、P10测试和CHAR-8 fixture，四格母版依赖已落实，维持resolved；AUD-D5-002维持not_an_issue；AUD-D5-003维持not_an_issue；AUD-D5-004维持resolved。
- AUD-D5-005/AUD-D7-029继续confirmed/S1：Seedance 2.5的15,000字符值仍来源于无关平台预算，却被registry和`n2d_video.compile_video`作为硬上限；`test_model_text_character_boundary`仍将其固化。后续整改须取得Seedance专属证据，未确认前不得猜测替代数值。
- HappyWan 25,000字符值在registry中注明来自用户提供的2026-12-09参数速览，`evidence_url`与`verified_on`为空、尚未独立核验。该项目输入来源与Seedance第三方参数移植不同；本批不否定用户提供值，也不扩展到时长/参考数量。
- 本批未修改执行规则、代码、测试或作品；未运行测试、CLI、CI及真实模型/媒体验证。结论状态为`reviewed_static_partial`。


### I11-07（D6）复核记录

- 报告：[I11-07 P0—P14事实源归属与职责边界审查](I11-07-fact-source-and-responsibility-review.md)。
- 审查基线：I11-06合并提交 `83f43c70037f0be92b509e9db465189fd96f7f0b`；审查分支从该提交创建。
- P0—P14事实源分层总体清楚：用户决定/授权、项目阶段产物、专项技能方法、总控调度、workflow-anchors阶段契约、phase-validation-spec状态与验收、结构化任务/资源定位装配、GitHub/Git开发记录各自职责可区分。
- AUD-D6-001/003/004复核保持resolved；AUD-D6-002由confirmed/S2更新为resolved/S2。当前screenplay-writing只维护写作/润色方法并显式委托pipeline；pipeline维护T01—T08编辑生产流程；P6保存改编决定，P9继承；主技能保留入口摘要和必要防错强化，不构成第二套详细流程。
- 未发现新的D6问题，不新增问题ID。
- 本批仅静态审查，未运行测试、CLI、项目辅助核验或CI；未进行真实项目状态恢复、真实模型或媒体验证。报告状态为`reviewed_static_partial`。


### I11-08（D7）复核记录

- 报告：[I11-08 P0—P4与共享项目基础测试断言语义审查](I11-08-p0-p4-test-assertion-semantic-review.md)。
- 审查基线：PR #466合并提交 `775c6d9ea9c7ede829be5a3912446f330a0291da`。
- 范围：`test_n2d_core.py`、`test_n2d_initialization.py`、`test_n2d_configured_validation.py`、`test_n2d_scope.py`，共23个测试函数；静态读取直接实现及P0—P4契约。
- AUD-D7-002继续needs_research/S1；本批完成四个目标文件的函数级审查，不代表全测试集完成。
- 新增AUD-D7-030（probable/S2）：授权/范围字段truthiness判定缺少类型边界测试，正式schema类型待核实。
- 新增AUD-D7-031（confirmed/S2）：跨工作线共享授权缺少正反向测试覆盖。
- AUD-D7-011/012及AUD-D7-029保持原状态，不在本批范围内重复审查或整改。
- 本批仅文档审查与问题登记；未修改实现、测试、fixture、schema或技能。未运行测试、CLI、项目辅助核验或CI；未进行真实项目验证。报告状态为`reviewed_static_partial`。


### I11-09（D7）复核记录

- 报告：[I11-09 P5—P9阶段及共享开发工具测试断言语义审查](I11-09-p5-p9-and-shared-tool-test-semantic-review.md)。
- 审查基线：I11-08 squash合并提交 `d60be83ef680f9cee49cbd8425f339835589b443`。
- 覆盖：P5—P9自然语言路由、P9 T01—T08执行/编辑/定稿契约、P9正式剧本交付与script_ref、production独立启用、共享`validate_skills`活动测试、旧Validator测试退役边界及CI发现范围。
- 新增AUD-D7-035（用户直接提供剧本进入P10缺少自然语言路由fixture，confirmed/S2）、AUD-D7-036（P6用户选择与明确创作授权缺少正反向测试，confirmed/S2）、AUD-D7-037（P5 accepted故事档案输入门槛缺少新版活动测试，confirmed/S2）。
- AUD-D7-001/006/008/010/014/015/016保持resolved；AUD-D7-011/012保持confirmed；AUD-D7-002继续needs_research/S1。
- 本批仅静态审查及文档变更；未运行测试、CLI、项目辅助核验、CI或真实模型/项目演练，报告状态为`reviewed_static_partial`。


### I11-10（D7）复核记录

- 报告：[I11-10 P10视觉资产任务与资源装配测试断言语义审查](I11-10-p10-visual-asset-test-semantic-review.md)。
- 审查基线：I11-09 squash合并提交 `73eb68b6de514d85308839ce3362336a024ae2e9`。
- 覆盖：P10-T03/T04/T05任务资源条件、四格/八格与CHAR-8身份母版引用、人物/场景/道具/群像/静态特效模板、M02—M10专业资源、风格转译、差异提示词、项目母版记录解析及相关测试函数。
- 新增AUD-D7-038（T03群像板正向装配缺少测试，confirmed/S2）、AUD-D7-039（T05部分条件资源分支缺少任务级正反向测试，confirmed/S2）。
- AUD-D4-013、AUD-D7-003/004/009/013/023继续保持resolved；AUD-D7-002继续needs_research/S1。
- 本批仅静态审查及文档变更；未运行Python测试、CLI、项目辅助核验、CI、真实模型盲测或真实生图/素材挂载，报告状态为`reviewed_static_partial`。


### I11-11（D7）复核记录

- 报告：[I11-11 P11故事板结构、状态事件与摄影投影测试断言语义审查](I11-11-p11-storyboard-state-projection-test-semantic-review.md)。
- 审查基线：I11-10 squash合并提交 `1b0f978f24b940b5c1ebba62c01b021e994cd5db`。
- 覆盖：`tests/test_n2d_storyboard.py`全部17个测试函数，及P11纵向入口、M07/M08、TPL-SHOT/TPL-STATE/TPL-PANEL、世界状态接口、CAM摄影核心/几何、任务定义与机械实现。
- 新增AUD-D7-040（phase→多shot正向覆盖缺失）、AUD-D7-041（shot/beat跨scene错配未校验）、AUD-D7-042（shot/phase到state_event反向引用owner不一致未校验）、AUD-D7-043（已知当前状态但事件省略from仍可应用）、AUD-D7-044（T04 storyboard_artifact=true条件装配缺少测试）；均confirmed/S2。
- AUD-D7-024空camera问题经当前代码与正反例测试复核继续保持resolved；AUD-D7-002继续needs_research/S1。
- 本批仅静态审查和审查文档更新；未运行Python测试、CLI、项目辅助核验或CI，未执行真实项目/摄影/媒体验证；报告状态为`reviewed_static_partial`。


### I11-13（D7）复核记录

- 报告：[I11-13 P11剪辑转场专业方法测试断言语义审查](I11-13-p11-edit-test-semantic-review.md)。
- 审查基线：I11-12合并提交 `e90405f96d3a7f0a36c41e269f22d8109f2d4aee`；审查分支：`audit/i11-13-edit-test-review`。
- 覆盖：EDIT正式入口、T01—T03、M01—M06、任务/资源注册、剪辑转场资源映射、相关机械实现及直接相关测试。
- tests/test_n2d_resources.py全86个函数完成盘点，其中5个EDIT专属函数逐项审查；并核对test_p11_specialist_integration.py全部8个、test_n2d_storyboard.py全部17个、test_n2d_audio.py全部20个、test_n2d_sound_records.py全部10个及test_n2d_integration.py唯一端到端函数的接口边界。
- 新增AUD-D7-050—055，均confirmed/S2，分别涉及导演切点授权、镜序/节奏/省略、转场语义、剪辑点与生成边界、声画剪辑语义及T02/T03只读/授权修订闭环。
- AUD-D7-002继续needs_research/S1；REAL/MARTIAL/FANTASY及P12—P14后续测试审查尚未完成。
- 本批仅静态审查与文档登记；未运行Python测试、CLI、项目辅助核验、CI、真实剪辑时间线、真实模型或媒体验证。报告状态为`reviewed_static_partial`。


### I11-14（D7）复核记录

- 报告：[I11-14 P11 REAL写实动作专业方法测试断言语义审查](I11-14-p11-real-test-semantic-review.md)。
- 审查基线：I11-13合并提交 `b3f9dfa911a8cd86509ca69ef1d7f5751caa62ea`；审查分支：`audit/i11-14-real-test-review`。
- 覆盖：REAL入口、T01—T03、M01—M06、任务/资源注册、共享世界状态/动作构思/专业审查契约；盘点`test_n2d_resources.py`全部86个函数、`test_p11_specialist_integration.py`全部8个、`test_n2d_storyboard.py`全部17个、`test_n2d_validation.py`全部48个函数，并逐项审查REAL专属与直接相关接口测试。
- 新增AUD-D7-056—061，均confirmed/S2，分别涉及动作因果/反馈/前后态、动作摄影可见性、角色动作视觉签名、多人行动线与注意力、T02/T03只读/授权修订闭环及跨专业事实源/写回责任边界。
- 未发现新的已确认REAL资源注册/装配漏载问题；现有测试主要保护机械装配，不足以证明专业方法判断。
- AUD-D7-002继续needs_research/S1；MARTIAL/FANTASY、P12—P14及其他未审查断言仍待后续批次。
- 本批仅静态审查与文档登记；未运行Python测试、CLI、项目辅助核验、CI、真实项目演练、真实模型或媒体验证。报告状态为`reviewed_static_partial`。


### I11-16（D7）复核记录

- 报告：[I11-16 P11 FANTASY玄幻与超自然专业方法测试断言语义审查](I11-16-p11-fantasy-test-semantic-review.md)。
- 审查基线：I11-15合并提交 `1c41c3aeaba064b2600d4acd06c8924e7bbc983c`；独立审查分支：`audit/i11-16-fantasy-test-review`。
- 覆盖：FANTASY正式入口、M01—M07、T01—T03、术法/能量/VFX、摄影/近身法武、尺度/领域/阵法/群剑/水墨/终极阵法、群战/连续位移/形态变化、法宝/招式/角色与场景预设、TPL-VFX、任务/资源注册及世界状态/动作构思/摄影/场面调度/跨专业审查契约。
- 测试盘点：`tests/test_n2d_resources.py`全部86个函数完成文件级盘点，其中FantasyResourceTests的6个函数逐项审查；`tests/test_p11_specialist_integration.py`全部8个函数、`tests/test_n2d_storyboard.py`全部17个函数及`tests/test_n2d_validation.py`全部48个函数完成范围盘点，并定向审查FANTASY路由、资源装配、VFX模板、技能入口和纵向任务边界断言。
- 新增AUD-D7-069—077，均confirmed/S2，涉及机制语义分流、M01核心因果、M02术法生命周期/VFX、M03玄幻摄影、M04尺度领域阵法、M05群战连续性、M06法宝/预设事实边界、T02/T03授权与状态闭环、跨专业事实源/责任边界。
- 未发现新的已确认FANTASY资源注册/装配漏载；现有测试在任务/资源机械契约范围内有实际价值，但不能据此证明专业方法判断已被验证。
- AUD-D7-002继续needs_research/S1；P12—P14及其余未覆盖测试断言仍待后续D7批次。
- 本批仅静态审查与文档登记；未运行Python测试、CLI、项目辅助核验、CI、真实项目演练、真实模型调用或媒体验证。报告状态为`reviewed_static_partial`。


### I11-17（D7）复核记录

- 报告：[I11-17 P12视频生成提示词专业方法测试断言语义审查](I11-17-p12-video-prompt-test-semantic-review.md)。
- 审查基线：I11-16合并提交 `c3d11d640508b487cda80fa4a873d3636fc3a4af`；独立审查分支：`audit/i11-17-p12-test-review`。
- 覆盖：P12入口、T01—T05、M01—M08、模型能力、生成段/时间域、参考素材接线、预演、唯一七段式模板、跨段连续性/剪辑、对白/声音同步、M08质量审查、P13/P14交接、任务/资源注册及视频/项目编译实现。
- 测试盘点：`test_n2d_p12_integration.py`全部31项、`test_n2d_preview.py`全部4项、`test_production_prompt_contract.py`全部11项、`test_n2d_build_relations.py`全部9项、`test_n2d_integration.py`全部1项完成函数级审查；`test_n2d_resources.py`全部86项完成盘点，P12直接相关6项逐项审查。历史`test_n2d_video.py`48项沿用G01-10，不重复审查。
- 新增AUD-D7-078—079，均confirmed/S2：M08质量等级/状态语义正反例不足；T04授权诊改、事实源回退和原任务复验闭环缺少行为级正反例。
- AUD-D5-005/AUD-D7-029继续confirmed/S1；AUD-D7-031继续confirmed/S2；AUD-D7-027、025及历史AUD-D7-005/017/020按resolved状态继承；AUD-D7-002继续needs_research/S1。
- 本批仅静态审查与文档登记；未运行Python测试、CLI、CI、真实项目演练、模型调用或媒体验证。报告状态为`reviewed_static_partial`。


### I11-20（D7）全局覆盖收敛记录

- 报告：[I11-20 D7全局测试断言覆盖收敛与AUD-D7-002闭环审查](I11-20-d7-global-test-coverage-review.md)。
- 审查基线：I11-19 / PR #490合并提交 `81fb11e53b0cfe1906e2a9e9f703a02c279f0926`。
- 当前仓库树：35个`tests/test_*.py`文件、479个`test_*`方法、5份fixture（4 JSON + 1 Markdown）；修正AUD-D7-002历史登记中31个测试文件的过期盘点。
- 覆盖矩阵：22个测试文件/280个方法有明确全文件逐方法静态审查证据；13个文件/199个方法仅部分审查、定向审查或历史证据不足。resources 86项属于全量函数盘点加各阶段定向审查，不是86项全部语义审查。
- 历史I11-08—I11-19、G01第四批01—12、F04/F05/F06已逐份去重核对；旧版本G01-11 resources 25/storyboard 19、G01-12 package 25等计数已由后续当前版本审查纠正。
- 当前CI仍以`python -m unittest discover -s tests -v`发现测试；`test_n2d_validation.py`的约41项旧Validator测试仍在活动模块并会被发现。AUD-D7-011/S1、012/S2保持confirmed；5项现行validate_skills测试及1项锚点测试必须与旧测试区分保留。
- AUD-D7-029、030、031、032、034—084等遗留问题按当前证据继续保持登记状态；AUD-D7-033保持probable/S2，不在缺少Schema证据时升级。
- **AUD-D7-002继续needs_research/S1，不满足关闭条件。** 仍有13个文件缺少全文件逐方法审查证据；后续建议拆分为I11-21至I11-25五批。
- 本批仅静态审查和登记更新；未运行Python测试、CLI、CI、动态隔离追踪、真实项目、模型或媒体验证；未修改技能、实现、测试、fixture或CI行为。报告状态`reviewed_static_partial`。


### I11-21（D7）共享基础设施测试语义补审记录

- 报告：[I11-21共享基础设施测试断言语义审查](I11-21-shared-infrastructure-test-review.md)。
- 基线：I11-20 / PR #492合并提交`b782c8aa7eb44beb386f33dc3538dee9b0bc0213`。
- 全量逐方法审查4个文件22项：`test_ci_scope_policy.py` 6项、`test_n2d_cli.py` 6项、`test_n2d_registration_sharing.py` 6项、`test_n2d_assets.py` 4项。
- AUD-D7-002覆盖矩阵更新：有全文件逐方法静态审查证据的文件/方法由22/280更新为26/302；部分审查、定向审查或证据不足由13/199更新为9/177。AUD-D7-002继续`needs_research/S1`。
- AUD-D7-034因跨文件证据更正为`resolved/S2`：registration sharing中的`test_stage_dependencies_require_both_sides`已经验证双方授权正反路径，另外两项覆盖可见性/第三方viewer边界。
- AUD-D7-033保持`probable/S2`；AUD-D7-011/S1、012/S2继续confirmed。
- 新增AUD-D7-085（probable/S2）：CI AST路径扫描只覆盖源码字符串字面量，不能证明动态/运行时隔离；没有实际访问证据。
- 当前CI仍通过unittest discover发现活动测试；旧Validator测试与现行`validate_skills`检查混合在`test_n2d_validation.py`，不得整文件删除。
- 本批仅静态审查；未运行Python测试、CLI、CI、动态文件访问追踪或真实项目/媒体验证；未修改技能、实现、测试、fixture、Schema、CLI或CI行为。
- 报告状态：`reviewed_static_partial`。


### I11-22（D7）P0—P14路由、模块引用与风格任务装配测试审查记录

- 报告：[I11-22 P0—P14路由、模块引用、风格任务装配及相关Fixture测试补审](I11-22-p0-p14-routing-module-style-test-review.md)。
- 审查基线：I11-21 / PR #494合并提交 `819ce1f7cbccb373437710b63a28dba4c51a644c`。
- 全文件逐方法静态审查4个文件48项：`test_cross_stage_skill_routing.py` 22项、`test_module_reference_policy.py` 6项、`test_skill_routing_consistency.py` 17项、`test_n2d_style_task_assembly.py` 3项。
- 逐项核对33个跨阶段自然语言fixture（RT-01—RT-33），共42条route，P0—P14的15个阶段入口均有覆盖；静态fixture不代表真实模型盲测。
- D7覆盖矩阵由I11-21的26文件/302方法更新为30文件/350方法有全文件逐方法审查证据；5文件/129方法仍部分审查、定向审查或证据不足。AUD-D7-002继续`needs_research/S1`。
- AUD-D7-035继续confirmed/S2：fixture缺少用户直接提供已有剧本并授权直接进入P10的自然语言请求；RT-32只覆盖P9-T08定稿验收和准备交接，不等同P10执行。AUD-D7-036/037继续confirmed/S2。
- 本批未新增AUD问题ID；未修改技能、实现、测试、fixture、Schema、注册表、CLI、CI或用户作品。
- 未运行Python测试、CLI、CI、真实模型盲测或production项目演练；报告状态为`reviewed_static_partial`。


### I11-23（D7）P10模板、提示词引用与风格库测试审查记录

- 报告：[I11-23 P10模板、提示词引用与74张风格卡测试语义补审](I11-23-p10-template-prompt-reference-style-library-review.md)。
- 基线：I11-22 / PR #497合并提交 `fd30f3bb1ee0a47e5fed7efc8469559f71481649`。
- 全文件逐方法静态审查3个文件42项：`test_n2d_templates.py` 21项、`test_prompt_references.py` 12项、`test_style_library.py` 9项。
- 逐卡盘点74张风格卡：01—76排除67/70；真人56、二维10、三维5、混合2、分支1；每卡11槽位，共814个槽位对象；14张researched_full_card、60张original_candidate；74张全部research_text_only，media_verified为0。
- 新增AUD-D7-086（confirmed/S2）：测试保护结构、索引和部分reference_roles，但未逐卡验证11槽位专业语义、媒介/阶段条件、来源证据及verification_status提升门槛。当前未发现已标记media_verified的卡片。
- D7全局覆盖矩阵由I11-22的30文件/350方法更新为33文件/392方法有全文件逐方法审查证据；2文件/87方法仍部分审查、定向审查或证据不足。AUD-D7-002继续`needs_research/S1`。
- 本批报告状态`reviewed_static_partial`；未运行Python测试、CLI、CI、真实模型或媒体验证；未修改技能、模板实现、编译器、卡片、catalog、Schema、测试、fixture或作品。


### I11-24（D7）P0—P14资源装配与回退测试审查记录

- 报告：[I11-24 P0—P14资源装配与回退测试逐方法审查](I11-24-n2d-resources-test-review.md)。
- 基线：I11-23 / PR #499合并提交 `1adfe3649e12e381c2345c70936c49d319935ee5`；目标文件blob `cbbafc177ee1ca6653d463c7d60621b1efaf4922`。
- 全文件逐方法静态审查1个文件86项：`tests/test_n2d_resources.py`全部86项方法。
- 覆盖：锚点抽取、纵向/横向资源边界、P0—P14任务注册与条件装配、依赖闭包、P11七个专业包资源/模板/共享契约、P12模型能力/预演/声音接线、P13声音/音乐/剪辑、P14质量事实源与交付资源。
- 新增AUD-D7-087（confirmed/S2）：资源索引schema_version布尔true可通过版本1比较；新增AUD-D7-088（confirmed/S2）：P11模板消费者通用测试条件关闭断言恒真；新增AUD-D7-089（confirmed/S2）：ACT/CAM/BLOCK/EDIT模块提取缺少与源文件按注册配置的完整内容等值核验。
- AUD-D7-002覆盖矩阵更新为34个文件/478个方法有全文件逐方法审查证据，1个文件/1个方法仍部分审查或证据不足；剩余文件为`tests/test_p10_p12_artifact_routing_acceptance.py`。AUD-D7-002继续`needs_research/S1`。
- 本批报告状态`reviewed_static_partial`；未运行Python测试、CLI、CI、真实项目读写/回退演练、真实模型或媒体验证；未修改资源解析器、注册表、技能、资源、测试、fixture、CLI、CI或作品。


### I11-25（D7）P10—P12工件路由与原任务恢复验收测试审查记录

- 报告：[I11-25 P10—P12工件路由与原任务恢复验收测试逐方法审查](I11-25-p10-p12-artifact-routing-acceptance-review.md)。
- 基线：I11-24 / PR #501 squash合并提交 `68bdac46beca1ee1f74417d6078b2dbf53ffb9e2`；目标文件blob `5ddf36a1b83a9c98096e56e50ab676c3a38c765f`。
- 全文件逐方法静态审查1个文件/1项方法：`tests/test_p10_p12_artifact_routing_acceptance.py::test_archive_lookup_missing_asset_and_original_task_recovery`。
- 审查覆盖：临时production隔离、P10五类人物/场景/道具/风格归档、P11故事板与P12生成段N2D-RECORD查询、缺失资产查询、revision/SHA更新、project affected依赖传播、P12上游回退恢复样例、P13及P10—P13任务资源预检。
- 新增AUD-D7-090（confirmed/S1）：原P12任务恢复没有真实状态转换或恢复执行；AUD-D7-091（confirmed/S2）：P10补充/P11回退仅验证资源并手工改写产物，没有执行专业任务；AUD-D7-092（confirmed/S2）：project query/affected断言未限定PARTIAL诊断，未区分查询失败与有效索引无匹配。
- D7覆盖矩阵达到35个文件/479个方法均有全文件逐方法静态审查证据；部分审查/证据不足为0/0。AUD-D7-002仅就覆盖证据缺口更正为`resolved/S1`，不代表其他D7问题关闭。
- 报告状态`reviewed_static_partial`；未运行Python测试、CLI、CI、真实项目回退/恢复演练、真实专业技能执行或媒体验证；未修改实现、技能、测试、fixture或作品。


## D7-PRE-01 定性研究引用

- 关联 [Issue #506](https://github.com/dehuadong/novel-to-drama/issues/506)；报告：[S1事实复核与probable定性预研](D7-PRE-01-s1-and-probable-issue-triage.md)；基线PR #505合并提交 `1a4daed7b591a774fa7cdd0c48d6a22e54b1c5f6`。
- AUD-D7-011、029、090：建议保持confirmed/S1；AUD-D7-033、085：建议保持probable/S2；证据、限制及后续实施边界见独立报告。全部原始条目/状态/严重度保持不变。
- 固定树静态计数35文件480项，比历史35/479多1（test_n2d_validation.py实际48项，历史47项）；先记录差异，后续A包核对方法级审查证据及退役后的清单，不在本批改变历史覆盖结论或AUD-D7-002状态。


## D7-A-01旧Validator活动测试退役（Issue #508）

- [独立验收报告](D7-A-01-legacy-validator-test-retirement.md)：实际发现480→438，退役42、迁移6、其他432个ID不变；完整开发测试438/438通过、技能结构82项0错误、74卡814槽风格库校验通过。AUD-D7-011/012在本批PR提出resolved，合并前不宣称集成分支已修复。
- AUD-D4-016仍confirmed：本批旧测试退出活动发现范围，原旧Validator/cli源码物理留存，现行调用核对未见活动入口调用；物理清理不属于#508。
- 历史35文件479项保留历史口径；本批实际基线35文件480定义/发现，退役后35文件438定义/发现。AUD-D7-002保持原状态，其余AUD保持原证据与状态。


## D7-A-02模型文本容量来源纠偏（Issue #510）

- [独立验收报告](D7-A-02-model-text-capacity-remediation.md)：Seedance 2.5 max_text_characters由15000置null，来源待核实，不限制合法文字编译；完整video-check对未知文本能力标PARTIAL，原compile.video可输出。HappyWan用户配置25000字符及其他容量完整保持（未独立核验）。
- AUD-D7-029及关联AUD-D5-005候选resolved/S1；本地专项52/52、资源86/86、P12集成31/31、P14 package24/24、完整442/442、结构82项0错误、风格74卡814槽均通过。合并前不宣称集成分支已修复。
- D7-A-01基线438项，本批新增4项针对性方法，静态/发现均442项；历史D7覆盖证据口径不重算，AUD-D7-002及其余AUD原条目/状态不变。


## D7-A-02-C01用户纠偏（Issue #513）

- 当前有效配置：Seedance 2.5文本上限15000，用户明确确认（2026-12-14）；HappyWan 25000保持。原#510置null的结论被此次明确决定取代，旧报告保留当时事实并明确标记已被取代；不再关联无关平台，不把用户确认值冒称独立厂商核验。
- AUD-D5-005/AUD-D7-029保持resolved，基于最新纠偏验收；其余AUD状态不变。真正未确认的模型字段仍留空，不阻断合法文字编译。
- 详见[D7-A-02-C01验收报告](D7-A-02-C01-confirmed-seedance-capacity.md)。
