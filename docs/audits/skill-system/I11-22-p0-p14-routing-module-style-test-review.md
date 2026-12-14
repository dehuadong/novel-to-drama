# I11-22：P0—P14路由、模块引用、风格任务装配及相关Fixture测试补审（D7）

- 子Issue：[#495](https://github.com/dehuadong/novel-to-drama/issues/495)
- 父工单：[#244](https://github.com/dehuadong/novel-to-drama/issues/244)
- 前序批次：I11-21 / PR #494
- 审查基线：`819ce1f7cbccb373437710b63a28dba4c51a644c`
- 审查分支：`audit/i11-22-p0-p14-routing-test-review`
- 目标集成分支：`implementation/p11-specialist-integration`
- 审查维度：D7（测试有效性）
- 报告状态：`reviewed_static_partial`
- 执行方式：测试方法/断言静态审查、33项路由fixture逐项盘点、技能入口/任务定义/资源注册/模块锚点/权威规则源交叉核对
- 本批未运行Python测试、CLI、CI或真实模型盲测；未修改技能、实现、测试、fixture、Schema、注册表或作品内容。

## 1. 总体结论

本批对四个目标测试文件当前版本全部48个测试方法完成逐方法静态语义审查，并对33个自然语言路由fixture案例逐项核对。

- `test_cross_stage_skill_routing.py`：22项全部审查。
- `test_module_reference_policy.py`：6项全部审查。
- `test_skill_routing_consistency.py`：17项全部审查。
- `test_n2d_style_task_assembly.py`：3项全部审查。
- Fixture：33个案例、33个唯一ID（RT-01—RT-33），共42条route记录；P0—P14的15个阶段入口均有覆盖。
- 静态路由/注册/资源检查能够证明既定fixture与仓库静态契约的一致性；不能证明真实模型面对未见自然语言请求时的路由准确率。

**AUD-D7-002继续保持`needs_research / S1`，不能关闭。** 全文件逐方法静态审查证据更新为30个文件/350个方法；仍有5个文件/129个方法只有部分审查、定向审查或证据不足。

本批确认历史问题AUD-D7-035仍未解决：fixture没有“用户直接提供已有剧本并授权进入P10”的自然语言请求。RT-32覆盖的是P9-T08定稿验收及准备交接，不等于直接提供剧本进入P10。AUD-D7-035继续`confirmed / S2`。本批没有修改fixture或执行行为，不将测试缺口误报为已修复。

## 2. 目标测试文件逐方法审查矩阵

### 2.1 `tests/test_cross_stage_skill_routing.py`（22项）

| 方法 | 静态语义审查结论 |
|---|---|
| `test_thirty_three_scenarios_are_present_and_unique` | 精确检查33项、33个唯一ID及RT-01—RT-33连续编号；不检查场景语义。 |
| `test_each_route_resolves_to_a_real_skill_entry_task_and_module` | 逐route检查技能路径、入口标记、任务锚点及模块引用/参考锚点；没有逐route证明任务的全部资源均可由资源注册表装配。 |
| `test_selected_routes_load_actual_professional_resources` | 对RT-02、RT-05、RT-25的六组任务上下文实际调用`n2d_resources.task()`并检查关键资源内容、P11共享资源和模型适配器字段；属于精选路径实装配，不是42条route全量装配。 |
| `test_fixture_covers_natural_language_routing_for_every_phase_p0_to_p14` | 逐案例检查用户原话、前置/保留/下游复核/禁止行为字段，并证明P0—P14入口阶段覆盖；不检查直接剧本P10独立入口。 |
| `test_route_tasks_belong_to_their_declared_phase` | 检查入口阶段与任务ID前缀/横向包后缀一致，并限制intent枚举；不证明任务实际执行。 |
| `test_task_state_protocol_distinguishes_execution_validation_inheritance_and_revision` | 对照总控规则中的执行、验证、继承、局部修订与不自动全量重跑语义；属于关键文字契约断言。 |
| `test_local_revision_does_not_escalate_to_full_phase_rerun` | 对RT-02—RT-09及RT-14、RT-16—RT-24、RT-28、RT-31检查任务列表；保护局部修订范围，但只覆盖显式列出的案例。 |
| `test_p0_p9_local_index_resolves_real_task_and_editorial_resources` | 检查P0—P9总控局部任务索引中的任务锚点唯一性及P9写作/编辑资源锚点；正则提取限定在P0—P9。 |
| `test_p9_professional_references_have_distinct_rule_ownership` | 检查screenplay-writing与editorial-pipeline职责分离及关键章节；属于结构/职责边界检查，不评估专业内容质量。 |
| `test_all_p9_professional_tasks_have_explicit_execution_routes` | 对P9-T01—T08逐项检查任务表、执行锚点、pipeline唯一执行记录及方法内容；额外检查诊断、局部审查和重跑边界措辞。 |
| `test_p9_t02_diagnosis_is_distinct_from_t06_independent_review` | 明确区分T02单人编辑诊断与T06五岗位独立审稿，且检查不能以模拟预审替代独立审稿门槛。 |
| `test_p9_main_skill_maps_each_task_to_unique_execution_and_completion` | 检查P9八任务与执行锚点/完成条件对应，并核对T02/T06任务锚点唯一。 |
| `test_p9_natural_language_fixtures_cover_each_task_and_handoff_recovery` | 对RT-24、RT-26—RT-33检查P9-T01—T08自然语言请求、任务路由及RT-33回源恢复约束；不覆盖直接剧本进入P10。 |
| `test_routes_follow_declared_stage_skill_mapping` | 从workflow-anchors表解析入口—技能映射，逐route比对fixture；检查静态映射，不检查模型选择过程。 |
| `test_current_phase_does_not_override_professional_source` | 对RT-02—RT-05、RT-08、RT-09、RT-14检查当前阶段为P12时仍回到资产/分镜/声音专业源。 |
| `test_new_natural_language_cases_route_back_to_the_source_phase` | 对RT-16—RT-20、RT-22—RT-24检查上游事实源技能选择；不检查执行授权。 |
| `test_source_repairs_precede_affected_downstream_work` | 对RT-10、RT-11检查多技能回源顺序；只检查顺序，不验证各源任务真实执行。 |
| `test_full_rerun_and_local_revision_are_distinguished` | 检查RT-01、RT-13完整任务列表与RT-14局部修订不包含P10-T01；覆盖完整重做/局部修订区分。 |
| `test_source_recovery_does_not_guess_from_filename_or_create_ledgers` | 检查RT-12资产ID、来源核对和禁止凭文件名猜测/重复建账语义。 |
| `test_controller_and_agents_enforce_professional_source_routing` | 检查总控与AGENTS中的专业来源路由、完整正文读取和恢复规则；属于文本契约检查。 |
| `test_p14_returns_upstream_design_errors_to_source_skills` | 检查P14声明可回退的P10/P11/P12/P13来源技能及不另建路由表；没有按具体错误类别验证回退选择。 |
| `test_skill_descriptions_expose_revision_capabilities` | 对10个指定技能的description检查修订/诊断/连续性等能力短语；属于定向语义词组检查，不是自然语言盲测。 |

### 2.2 `tests/test_module_reference_policy.py`（6项）

| 方法 | 静态语义审查结论 |
|---|---|
| `test_research_and_skill_docs_use_full_phase_qualified_anchors` | 扫描docs/research、.agents/skills及AGENTS.md中的裸Mnn引用；范围不包含审查报告和所有docs目录。 |
| `test_workflow_anchor_task_ranges_are_fully_qualified` | 检查workflow中的缩写任务范围，并明确要求P9范围两端完整限定；对其他错误范围依赖缩写正则检测。 |
| `test_task_id_formats_distinguish_vertical_and_p11_horizontal_tasks` | 以正反样本验证纵向与P11横向任务ID格式，拒绝缩写、错阶段和未知包；样本中的P14-T99仅证明格式，不代表任务存在。 |
| `test_registered_task_ids_match_vertical_or_full_p11_horizontal_format` | 遍历任务注册表，检查ID唯一、阶段匹配、合法格式及依赖ID存在；不验证依赖的语义正确性。 |
| `test_module_anchor_formats_reject_abbreviated_and_misclassified_ids` | 以正反样本检查纵向/横向模块锚点格式和阶段/专业包分类。 |
| `test_registered_module_anchor_definitions_are_unique` | 对照资源注册表与技能树模块定义，检查注册路径、唯一性及P10—P14纵向模块注册；P11横向模块检查唯一和包目录归属，不在该方法中验证模块正文专业质量。 |

### 2.3 `tests/test_skill_routing_consistency.py`（17项）

| 方法 | 静态语义审查结论 |
|---|---|
| `test_workflow_and_controller_match_independent_routes` | 检查workflow与总控15阶段路由表一致，并确认各阶段技能入口唯一存在。 |
| `test_every_declared_task_anchor_exists_once_in_its_skill` | 按workflow声明范围逐项检查阶段任务锚点在所属技能中唯一存在；不证明任务正文完整。 |
| `test_controller_workflow_and_validation_have_one_way_responsibilities` | 检查总控、workflow和validation职责分离及P14回源边界；以关键文本为证。 |
| `test_all_skill_descriptions_are_single_line_and_nonempty` | 检查技能文件description非空、单行及P11横向技能文件存在；不证明描述足以识别用户意图。 |
| `test_p11_horizontal_professional_entries_are_distinct_and_complete` | 检查七个P11横向技能入口、名称、唯一性、独立入口声明和description存在。 |
| `test_p11_horizontal_task_ids_are_full_unique_and_match_their_skill` | 检查七包各自T01—T03任务ID完整、数量固定并归属对应技能；不检查每项任务行为。 |
| `test_p11_horizontal_module_anchors_are_unique_and_owned_by_their_package` | 扫描技能树横向模块锚点，检查唯一性及所属专业包目录；每包至少有一个锚点。 |
| `test_every_module_anchor_in_horizontal_index_resolves` | 抽取总控P10—P14模块索引，检查每个模块锚点在对应阶段references中恰有一个定义。 |
| `test_agents_keeps_generic_source_guard_without_fixed_length_limit` | 检查AGENTS保留通用技能来源/仓库现状规则，不复制P10—P14模块索引。 |
| `test_p12_resource_triggers_and_delivery_template_are_explicit` | 检查P12任务入口包含模型容量、生成段、素材映射、七段式正文、连续性、声画同步和明确M05等触发语义；属于关键词/范围保护。 |
| `test_p11_controller_routes_all_intents_to_registered_sources` | 逐行解析P11七个横向入口，与task-definitions/resource-registry核对任务、入口、资源ID及路径归属；是本文件较强的注册链交叉断言。 |
| `test_p11_director_dispatch_and_recovery_boundaries` | 检查导演技能、总控、workflow的横向调用和恢复边界，以及混合动作场景对REAL/MARTIAL/FANTASY的并行分流。 |
| `test_p11_resource_triggers_are_explicit_and_fail_closed` | 检查P11条件键明确、未知/旧条件名不再使用及无“按需”弱化；不运行条件装配。 |
| `test_p11_vertical_coordinator_and_horizontal_entries_remain_independently_routable` | 检查P11纵向T02/T03与七个横向入口、任务定义的独立注册和无依赖关系。 |
| `test_p10_p11_p12_archive_paths_match_confirmed_design` | 检查P10人物分类、P11/P12产物路径及project query/affected/恢复文字与已确认设计一致；不执行真实查询。 |
| `test_p13_optional_professional_subtasks_require_explicit_decisions` | 检查P13可选子任务触发字段及任务定义context_choices一致，防止可选事项无授权自动启用。 |
| `test_confirmed_p10_motherboard_rules_are_preserved` | 检查四格身份母版、八格补充细节板及差异正文规则；仅核对正文关键语句。 |

### 2.4 `tests/test_n2d_style_task_assembly.py`（3项）

| 方法 | 静态语义审查结论 |
|---|---|
| `test_complete_shared_resource` | 读取style-translation资源并检查专业转译、跨阶段编译、候选取舍及style_group_reason关键段；不评估74张风格卡内容。 |
| `test_independent_task_entry_without_style_reselection` | 对P10/P11/P12/P13/P14多个任务构造上下文并调用task()，检查适用任务装配共享style-translation且不要求重新选择风格；P13-T03/T04按当前契约排除该共享资源。 |
| `test_unrelated_coverage_does_not_force_style` | 检查P10-T01与P14-T01不因无关continuity上下文强制装配style-translation；只覆盖两个负例。 |

## 3. 33项路由Fixture审查

### 3.1 结构与覆盖统计

- 案例数：33；唯一ID：33；编号RT-01—RT-33连续。
- Route记录：42条；所有案例均包含非空用户请求、前置条件、保留项、下游复核及禁止行为。
- 阶段入口覆盖：P0—P14全部15个阶段。
- Route按入口阶段统计：P0=1、P1=1、P2=1、P3=1、P4=1、P5=1、P6=1、P7=1、P8=1、P9=9、P10=8、P11=6、P12=5、P13=3、P14=2。
- 33项均为合成静态案例；其请求文字、预期路由及断言由同一既定契约共同构造，不能作为真实模型盲测结果。

### 3.2 案例逐项映射

| 案例 | 意图/路由主题 | 主要测试保护 |
|---|---|---|
| RT-01 | P10完整阶段重做 | 完整重做任务范围；不证明直接提供剧本入口 |
| RT-02 | P12期间修订人物资产 | 当前阶段不覆盖P10专业来源；精选资源装配 |
| RT-03 | P12期间修订场景母版 | P10任务/模块引用存在 |
| RT-04 | P12期间修订道具资产 | P10任务/模块引用存在 |
| RT-05 | P12期间修订分镜、站位和摄影 | P11纵向+BLOCK/CAM横向并行路由；精选资源装配 |
| RT-06 | P12生成段/时间轴修订 | P12局部任务与模块引用 |
| RT-07 | P12参考素材职责/接线修订 | P12素材映射任务 |
| RT-08 | P13配音/声线修订 | P13声音基准/逐句配音任务 |
| RT-09 | P13环境音/音效/音乐/声桥修订 | P13声音/剪辑任务 |
| RT-10 | P14发现人物身份与视频表现冲突 | P10→P11→P12→P14回源顺序 |
| RT-11 | 混合换装、动作与视频提示词修订 | P10→P11→P12多技能顺序 |
| RT-12 | 历史资产来源登记恢复 | P10资产身份/来源恢复，不凭文件名猜测 |
| RT-13 | P11完整阶段重做 | P11纵向五任务及复用P10资产 |
| RT-14 | P12期间局部修订已验收人物资产 | 局部修订不升级完整P10重做 |
| RT-15 | 新项目初始化 | P0初始化任务与范围 |
| RT-16 | 原著正文实质情节缺漏 | P1回到原文事实源 |
| RT-17 | 原著人物关系研究 | P2研究入口 |
| RT-18 | 故事单元边界重划 | P3边界/关联任务 |
| RT-19 | 故事档案事件链补全 | P4档案任务 |
| RT-20 | 改编边界重新评估 | P5源头策略修订 |
| RT-21 | 用户确认方向并准备交接 | P6选择/交接场景；未覆盖未授权/已授权正反状态组合（AUD-D7-036） |
| RT-22 | 人物弧线调整 | P7局部修订 |
| RT-23 | 指定集/场景结构调整 | P8局部修订 |
| RT-24 | P9对白/场景润色 | P9-T04及当前阶段不覆盖专业来源 |
| RT-25 | P14发现P12/P13声音冲突 | P12→P13→P14事实源/职责路由；精选P14资源装配 |
| RT-26 | P9指定范围初稿 | P9-T01 |
| RT-27 | P9只诊断、不改写 | P9-T02 |
| RT-28 | P9实质剧情因果修订 | P9-T03 |
| RT-29 | P9人物/道具/时空连续性审读 | P9-T05 |
| RT-30 | P9五岗位独立审稿 | P9-T06及独立审稿边界 |
| RT-31 | P9处理审稿意见并复审 | P9-T07及授权/复审 |
| RT-32 | P9定稿验收、准备交付P10 | P9-T08、READY_FOR_HANDOFF/script_ref契约；不直接执行P10 |
| RT-33 | P11发现剧本事实错误，回P9修正后恢复原P11任务 | P9-T03源头修订、原P11任务/场次恢复 |

### 3.3 两种P10启用入口的证据边界

**P9→P10交接：有阶段交付证据，但不是直接P10执行route。**
- RT-32请求P9全剧定稿验收、准备交付P10，路由仍准确指向P9-T08。
- I11-09已核对P9正式定稿script_ref、production独立初始化及P10可运行的结构化测试。
- 因此RT-32保护的是“先完成P9定稿验收并形成正式交接”，不能将它解释为P10自然语言任务已执行。
- P9诊断/润色和P10制作是可分离工作部分；本批未发现RT-32把二者错误合并，但没有对用户明确提出“完成P9诊断/润色后再进入P10”的完整多轮自然语言续接做模型盲测。

**用户直接提供剧本→P10：未覆盖。**
- 33个user_request中，没有“我提供/已有/外部剧本，请直接按该剧本进入P10”的独立请求。
- RT-01是重做既有P10资产；RT-12是历史资产来源恢复；二者都不是用户直接提供剧本的production入口。
- 总控SKILL与production配置规则允许第二部分直接接手用户提供的可用剧本，不要求原著或P9 accepted；I11-09已明确指出结构化配置测试不能替代自然语言路由测试。
- 因缺少自然语言fixture和专门断言，AUD-D7-035继续`confirmed/S2`。不得因总控正文已有规则或P0—P14入口覆盖而关闭该问题。

## 4. 资源装配与注册链边界

1. 总控P0—P14阶段映射与workflow-anchors映射一致；技能入口、任务锚点及横向技能入口均有静态存在性/唯一性检查。
2. task-definitions中当前50项任务ID均有格式/阶段/依赖引用静态检查；resource-registry中185项资源与模块锚点有唯一性和路径对照测试。
3. `test_selected_routes_load_actual_professional_resources`通过`n2d_resources.task()`实际装配六组精选任务上下文，验证了不止字符串存在的资源读取路径。
4. 但六组精选装配不等于42条fixture route逐条完整装配；`test_each_route_resolves_to_a_real_skill_entry_task_and_module`检查技能入口、任务锚点及参考模块锚点存在，不独立验证每个route的所有模块都由任务注册/资源注册闭包加载。
5. `test_n2d_style_task_assembly.py`验证共享style-translation的适用任务、独立入口和两个不应强制装配的负例；没有穷尽所有P10条件键或74张风格卡的专业内容。
6. 资源注册和条件装配剩余方法属于I11-23/I11-24后续范围；本批不把定向交叉核对冒充86项resources全量审查。

## 5. 历史问题状态复核

| 问题 | 当前状态 | 本批结论 |
|---|---|---|
| AUD-D7-002 | needs_research / S1 | 保持开放；本批新增4个全文件逐方法审查文件，仍有5个文件/129方法未获得全文件逐方法审查证据。 |
| AUD-D7-035 | confirmed / S2 | 保持；缺少用户直接提供已有剧本并授权进入P10的自然语言fixture及路由断言。 |
| AUD-D7-036 | confirmed / S2 | 保持；RT-21未分别构造“只选择未授权”负例与“明确授权”正例。 |
| AUD-D7-037 | confirmed / S2 | 保持；P5 accepted输入门槛仍由旧Validator测试承担，当前技能入口缺少有效/无效状态正反例。 |
| AUD-D7-006 | resolved / S2 | 沿用既有结论；本批核实description方法有定向语义短语断言，但不能据此宣称真实模型路由已验证。真实模型盲测边界仍由AUD-D3-001追踪。 |
| AUD-D7-008/009/010/014/015 | resolved | 本批确认当前任务/模块锚点及精选资源装配测试存在；不重新打开已有修复项。 |
| AUD-D7-011/012 | confirmed | 旧Validator测试仍属独立退役问题；本批不重复审查或整改。 |
| AUD-D7-033/034/085 | 沿用I11-21状态 | 本批不重复登记；AUD-D7-034已resolved，AUD-D7-085仍probable。 |

本批未发现足以新建AUD问题ID的独立实现错误证据；不重复登记已存在的D7-035—037。

## 6. D7全局覆盖进度更新

按I11-20当前35个测试文件/479个test方法基线，承接I11-21更新后的26个文件/302个方法：

| 审查状态 | 文件数 | 方法数 | 说明 |
|---|---:|---:|---|
| 有明确全文件逐方法静态审查证据 | **30** | **350** | 本批新增4个文件/48项方法 |
| 部分审查、定向审查或证据不足 | **5** | **129** | 不代表129项完全未读；包含前序已定向审查方法 |
| 总计 | **35** | **479** | 当前仓库测试文件/方法总量 |

剩余5个文件为：
- `tests/test_n2d_resources.py`：86项（全量函数盘点及分阶段定向审查，不是86项全部逐方法语义审查）。
- `tests/test_n2d_templates.py`：21项。
- `tests/test_prompt_references.py`：12项。
- `tests/test_style_library.py`：9项。
- `tests/test_p10_p12_artifact_routing_acceptance.py`：1项。

AUD-D7-002仍不满足关闭条件。后续I11-23/I11-24/I11-25应按既定独立小批次范围继续收敛，不能把本批的全文件方法审查等同于专业行为全覆盖。

## 7. 验证范围与限制

**完成：**
- 读取AGENTS.md、七维审查框架、I11-20/I11-21报告、I11-09报告、G01第四批06报告、问题总登记及审查索引。
- 读取四个目标测试文件全部48项方法及33项fixture案例。
- 交叉核对总控SKILL、workflow-anchors、任务定义、资源注册、P10/P9/P11/P12/P13/P14技能入口、style-translation资源、n2d_resources.task()实现及已确认P10—P12归档设计。
- 更新D7覆盖矩阵及AUD-D7-035—037状态判断。

**未执行：**
- 未运行Python/unittest、CLI、项目辅助核验或CI。
- 未做真实模型自然语言盲测。
- 未进行真实作品production初始化或P9→P10端到端演练。
- 未修改技能、实现、测试、fixture、Schema、注册表、CLI、CI或用户作品。

因此本报告状态为`reviewed_static_partial`。静态证据不能替代动态测试、真实模型盲测或作品内容验收。

## 8. 最终结论

四个目标文件48项方法和33个fixture案例均已完成静态语义审查。阶段入口、P11横向技能入口、任务/模块ID格式、模块锚点唯一性及精选专业资源装配均有相应静态保护；风格共享资源的装配边界有三项定向测试。

仍需明确保留的核心缺口是：用户直接提供已有剧本并授权进入P10的自然语言入口没有fixture覆盖（AUD-D7-035）；P6选择与授权、P5 accepted输入门槛问题（AUD-D7-036/037）也仍开放。真实模型对未见请求的理解准确率未验证。

**本批只完成静态审查、报告与问题/索引更新；未修改技能执行行为或测试。**
