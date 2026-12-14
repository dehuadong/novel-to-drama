# I11-09：P5—P9阶段及共享开发工具测试断言语义审查（D7）

- 子Issue：[#469](https://github.com/dehuadong/novel-to-drama/issues/469)
- 审查基线：I11-08合并提交 `d60be83ef680f9cee49cbd8425f339835589b443`
- 审查分支：`audit/i11-09-p5-p9-shared-tool-tests`
- 目标集成分支：`implementation/p11-specialist-integration`
- 审查依据：七维审查框架§D7、P11八包实施设计§2/§7、P5—P9现行技能/总控/工作流规范及既有G01 D7报告
- 方法：静态逐函数/关键断言与规则来源交叉核对
- 状态：`reviewed_static_partial`

## 1. 总体结论

本批核对P5—P9自然语言路由、P9编辑生产/定稿交付、独立production入口、共享技能校验工具及CI边界。现有测试已覆盖P5—P9阶段入口和主要任务对象，P9八项专业任务的执行锚点、诊断与独立审稿边界、局部修订、定稿交付路径均有较细的静态契约断言。

发现三处测试覆盖缺口：
1. 缺少“用户直接提供已有剧本并授权进入P10”的自然语言路由fixture及专门断言；当前独立production测试只验证结构化配置和P10可运行，不验证这类用户请求的入口识别。
2. P6用户选择与“明确授权后建立P7交接”虽在技能规范及RT-21 fixture中出现，但没有分别覆盖“仅记录选择、尚未授权”与“明确授权、允许建立交接”的正反例。
3. P5-T00要求正式改编输入为accepted故事档案；当前唯一P5阶段门槛测试调用旧Validator和旧项目布局，不验证当前P5技能的有效输入契约。

以上均为测试验收盲区，不代表已证明当前技能执行行为错误。本批不修改实现、技能、测试或fixture。

## 2. 纳入范围与测试函数清单

### 2.1 P5—P9路由与任务契约

| 测试文件 | 纳入测试函数 | 实际保护的契约 |
|---|---|---|
| `tests/test_cross_stage_skill_routing.py` | `test_fixture_covers_natural_language_routing_for_every_phase_p0_to_p14` | 每个阶段至少有自然语言路由场景，且包含前置、保留、下游复核及禁止行为字段 |
| 同上 | `test_route_tasks_belong_to_their_declared_phase` | fixture任务ID必须属于所声明阶段 |
| 同上 | `test_local_revision_does_not_escalate_to_full_phase_rerun` | RT-20、RT-22—RT-24等局部任务路由不升级为整阶段重做 |
| 同上 | `test_p0_p9_local_index_resolves_real_task_and_editorial_resources` | P0—P9总控局部任务索引、P9执行锚点及写作专业模块可定位 |
| 同上 | `test_p9_professional_references_have_distinct_rule_ownership` | pipeline拥有诊断/修订/连续性/审稿/验收；screenplay-writing拥有写作方法 |
| 同上 | `test_all_p9_professional_tasks_have_explicit_execution_routes` | P9-T01—T08均映射唯一执行锚点、专业方法及完成条件 |
| 同上 | `test_p9_t02_diagnosis_is_distinct_from_t06_independent_review` | T02单人编辑诊断不得替代T06五岗位独立审稿 |
| 同上 | `test_p9_main_skill_maps_each_task_to_unique_execution_and_completion` | P9主技能任务表与执行位置/完成条件对应 |
| 同上 | `test_p9_natural_language_fixtures_cover_each_task_and_handoff_recovery` | RT-24、RT-26—RT-33覆盖P9任务及跨阶段回源恢复 |
| 同上 | `test_new_natural_language_cases_route_back_to_the_source_phase` | RT-20、RT-22—RT-24按源阶段路由 |
| 同上 | `test_task_state_protocol_distinguishes_execution_validation_inheritance_and_revision` | 执行、验证、继承、修订状态语义区分 |
| 同上 | `test_full_rerun_and_local_revision_are_distinguished` | 完整重做与局部修订意图区分 |
| 同上 | `test_source_repairs_precede_affected_downstream_work`、`test_source_recovery_does_not_guess_from_filename_or_create_ledgers` | 上游事实源先修、按真实引用恢复，不凭文件名猜测 |
| 同上 | `test_routes_follow_declared_stage_skill_mapping`、`test_current_phase_does_not_override_professional_source`、`test_controller_and_agents_enforce_professional_source_routing` | 当前阶段不得覆盖专业事实源，路由与控制器职责一致 |
| 同上 | `test_skill_descriptions_expose_revision_capabilities` | P5/P7—P9 description包含对应修订/编辑能力语义 |
| `tests/test_skill_routing_consistency.py` | `test_workflow_and_controller_match_independent_routes`、`test_every_declared_task_anchor_exists_once_in_its_skill` | P5—P9阶段映射与正式任务锚点唯一性 |
| 同上 | `test_all_skill_descriptions_are_single_line_and_nonempty` | 所有技能description存在且格式可解析；不等于语义充分 |
| `tests/test_p9_artifact_delivery_routing.py` | 全部4项：`test_standalone_p9_entry_preserves_editorial_methods_without_prior_phases`、`test_p9_contract_places_two_directories_inside_each_workline`、`test_production_context_reads_exact_configured_final_script_not_draft_or_other_workline`、`test_missing_final_script_fails_without_falling_back_to_existing_draft` | P9独立入口、底稿/定稿分离、准确script_ref、跨工作线隔离及缺失定稿失败 |
| `tests/test_n2d_configured_validation.py` | `test_production_without_frontend`、`test_complete_production_upstream_without_p9` | production可独立初始化/核验，不要求P9 accepted或screenplay部分 |
| `tests/test_n2d_cli.py` | `test_production_lifecycle`、`test_retired_legacy_layout_entrypoints_are_not_available`、`test_retired_project_argument_aliases_are_rejected` | production独立配置、P10任务查询、旧CLI入口/参数拒绝 |
| `tests/test_ci_scope_policy.py` | `test_github_actions_only_targets_skill_and_developer_tool_changes`、`test_phase_acceptance_depends_on_content_review_not_automated_checks`、`test_other_phase_skills_do_not_make_ci_or_automatic_checks_a_gate` | CI仅验证技能与开发工具；项目内容验收不以CI/自动核验作为门禁 |

### 2.2 共享开发工具活动测试与退役路径

| 测试文件 | 纳入/排除范围 | 结论 |
|---|---|---|
| `tests/test_n2d_validation.py` | 保留5项`validate_skills()`测试：技能名称/入口、七个P11横向入口完整性、逐个缺失入口负例、全局重复入口负例、frontmatter/链接及任务锚点引用不误判 | 这些测试保护当前技能仓库校验能力，应保留；不等于覆盖全部语义正确性 |
| 同上 | `test_p5_requires_accepted_p4_artifact`及其余直接实例化旧`Validator`的旧项目测试 | 识别为旧Validator路径，不作为新版P5—P9有效契约测试；继续由AUD-D4-016/AUD-D7-011/AUD-D7-012追踪，不在本批重复登记 |
| `tests/test_n2d_cli.py` | 保留新版CLI拒绝legacy子命令、旧包装器/参数别名的负例 | 这些负例是当前“无旧体系兼容”契约，不得随旧Validator测试一起删除 |
| `scripts/validate_skills.py`及`scripts/n2d_validation.py` | 通过当前导入/调用关系静态核对 | validate_skills/skills_cli及其Report/save_report依赖仍是活动技能开发工具；不得因旧Validator同文件而整文件删除 |
| `.github/workflows/validate.yml` | 核对push/PR路径过滤与实际命令 | CI执行`python -m unittest discover -s tests -v`、技能包结构校验和style index只读校验；不运行作品阶段验收 |

### 2.3 明确排除

- I11-08已审查的P0—P4四个基础测试文件，本批不重复。
- P10资产、P11故事板、P12视频、P13音频、P14交付的专项测试不因P9下游交付引用而整体纳入；仅使用其与P9正式剧本入口直接相关的调用证据。
- `tests/test_n2d_validation.py`中的旧Validator项目测试不按当前技能契约评分；仅记录其仍在CI发现范围的退役边界。
- 未发现本批需要新增审查的fixture文件；直接引用的唯一跨阶段自然语言fixture为`tests/fixtures/cross_stage_skill_routing_cases.json`。

## 3. P5—P9语义追踪结论

| 阶段 | 当前契约 | 现有测试保护 | 结论/缺口 |
|---|---|---|---|
| P5 | 以accepted故事档案为正式改编输入；分析与改编判断不替代用户决策，不擅自写剧本 | RT-20覆盖改编边界调整及不直接重写；阶段入口/任务锚点映射检查；旧Validator另有P5 accepted门槛测试 | 路由已有覆盖；当前技能T00 accepted输入规则缺少活动新体系测试，见AUD-D7-037 |
| P6 | T03记录用户选择/暂缓/否决；仅明确授权时T04建立P7交接，不自动创作 | RT-21覆盖用户选择与交接意图，fixture包含前置条件和禁止行为；通用测试检查任务归属 | 缺少“仅记录选择、未授权”负例及“明确授权后建立交接”独立正例，见AUD-D7-036 |
| P7 | 继承P5改编边界与P6已确认交接；人物弧线修订不自动重做P8/P9 | RT-22覆盖人物弧线局部修订；阶段映射/锚点及局部修订断言 | 现有范围基本覆盖；没有发现与当前契约相反的断言 |
| P8 | 继承P7大纲；分集/分场结构按指定范围修订，必要时复核P9，不重做未受影响内容 | RT-23覆盖指定集结构调整及保留其他集；局部修订断言 | 现有范围基本覆盖；没有发现与当前契约相反的断言 |
| P9 | T01—T08任务分离；诊断不写回，授权后修订；T02不替代T06；正式定稿唯一入口为每工作线定稿/完整剧本.md | RT-24、RT-26—RT-33覆盖润色/初稿/诊断/实质修订/连续性/独立审稿/复审/定稿/回源；另有4项定稿及script_ref测试 | 专业任务与交付测试较完整；P9→P10路径有RT-32及script_ref测试 |

### 3.1 两种P10入口

**已覆盖：P9→P10。**
- RT-32自然语言请求明确要求P9定稿验收、形成唯一完整剧本/摘要/交接说明并准备交P10。
- P9交付测试核对production-config精确引用定稿完整剧本，拒绝底稿、其他工作线文件及缺失定稿回退。
- P10生产配置测试确认production可独立运行且不要求P9 accepted。

**未充分覆盖：用户直接提供已有剧本→P10。**
- 当前fixture没有表达“这是我已有/外部提供的剧本，请直接按剧本开始P10视觉资产设计”的独立自然语言请求。
- `test_production_without_frontend`与CLI的`test_production_lifecycle`通过预先构造的结构化配置证明production可以独立初始化、P10核验可以运行；它们不测试模型从用户自然语言识别该入口、继承指定剧本版本/范围和授权。
- 不能把“production不要求P9 accepted”的结构化配置测试，等同于“用户直接提供剧本进入P10”的端到端路由测试。

此项登记为AUD-D7-035（confirmed/S2）。

### 3.2 P6用户决定与授权

现行总控明确区分：
- P6-T03记录用户选择、暂缓或否决；
- 只有明确授权时才执行P6-T04建立剧本开发交接；
- P6不得自动代替P7创作大纲。

RT-21覆盖一个正向用户决定/交接场景，但其检查仅以“仅在授权明确后形成P7交接”描述边界；测试没有分别构造“方向已选定但尚未授权剧本创作”与“明确授权剧本创作”两种输入，也没有断言未授权时不得建立交接产物。因此当前测试无法防止把选择方向误读为创作授权。

此项登记为AUD-D7-036（confirmed/S2）。不判断现有技能正文存在错误。

### 3.3 P5正式输入门槛

P5技能T00明确要求故事档案状态为`accepted`，`ready_for_review`不得作为正式改编输入。旧`test_p5_requires_accepted_p4_artifact`确实测试了accepted门槛，但该用例实例化旧`Validator`，使用旧项目manifest/artifact结构，属于已登记退役路径，不证明当前P5技能入口/实际项目输入契约受到测试保护。

当前路由fixture RT-20只要求读取已确认原著事实与P4故事档案，没有构造accepted与ready_for_review的正反状态对照。此项登记为AUD-D7-037（confirmed/S2）。

## 4. 自然语言Fixture审查

当前fixture共33项RT-01—RT-33。与P5—P9直接相关：
- RT-20：P5改编边界/策略调整；
- RT-21：P6用户选择与交接；
- RT-22：P7人物弧线局部修订；
- RT-23：P8指定集场景结构调整；
- RT-24：P9对白与场景润色；
- RT-26—RT-32：P9-T01—T08任务意图；
- RT-33：从P11问题返回P9修正事实源，再恢复原P11任务。

测试已验证fixture条目包含用户原话、前置条件、保留项、下游复核和禁止行为；路由入口及任务锚点存在且归属正确。P5/P7/P8/P9局部路由、P9各任务路由和P9跨阶段回源已有专门断言。

边界：
- RT场景是人工编写的确定性fixture，不是盲测数据；预设路由与测试代码共同来源于同一规则集，不能证明真实模型在未见请求上的识别准确率。
- 33项fixture覆盖P5—P9多个任务对象，但不覆盖P6授权状态正反组合，也不覆盖用户直接提供剧本进入P10的独立请求。
- 不把fixture字段存在、静态路由匹配或CI通过表述为真实模型盲测通过。

## 5. 既有问题复核

| 问题 | 本批复核 |
|---|---|
| AUD-D7-001 | 保持resolved：当前RT-20—RT-24等已补P5—P9路由案例 |
| AUD-D7-002 | 继续needs_research/S1：本批只完成P5—P9相关测试及共享工具边界审查，未完成全仓所有测试函数/断言 |
| AUD-D7-006 | 保持resolved：已有静态description修订能力语义断言；真实模型盲测仍未完成，不扩大该ID含义 |
| AUD-D7-008/010/014/015 | 保持resolved：阶段任务锚点和P6 T01—T04正式锚点已可定位 |
| AUD-D7-016 | 保持resolved：当前自然语言fixture已包含P5—P9任务对象案例；本批发现的是更窄的P6授权状态组合和独立P10入口缺口 |
| AUD-D7-011/012 | 保持confirmed：旧Validator及旧项目门槛测试仍在活动测试文件/CI发现范围；本批不恢复兼容、不删除旧测试 |
| AUD-D7-033/034 | 保持原状态；属于I11-08 P0—P4范围，本批不重复审查 |

## 6. 问题登记

新增：
- **AUD-D7-035（confirmed/S2）**：自然语言fixture缺少用户直接提供已有剧本、绕过P1—P9管理链直接进入P10的请求；现有独立production测试只验证结构化配置/P10可运行，未验证自然语言入口路由。
- **AUD-D7-036（confirmed/S2）**：P6选择记录与明确创作授权缺少正反向状态组合测试；RT-21只有单一交接场景，不能证明未授权时T04不会建立P7交接。
- **AUD-D7-037（confirmed/S2）**：P5-T00 accepted故事档案输入门槛仅由旧Validator测试覆盖；当前活动测试未验证新版P5技能输入契约及ready_for_review负例。

问题均为测试有效性/覆盖盲区；建议后续整改分别补充自然语言路由fixture与确定性断言，不在本批改动。

## 7. 验证范围与限制

**完成：**
- 完整读取AGENTS.md、七维审查框架、P11实施设计、P5—P9相关技能/总控/参考资源、I11-08报告及G01 D7历史报告01—08中的相关记录。
- 静态核对P5—P9技能入口、任务锚点、P6授权分界、P9执行pipeline/写作方法、production独立启用规则。
- 逐项检查本批纳入测试函数及RT-20—RT-24、RT-26—RT-33自然语言fixture。
- 核对共享技能校验工具的活动测试与旧Validator退役边界，以及CI实际测试发现命令。

**未执行：**
- 未运行Python测试、unittest、CLI或项目辅助核验。
- 未触发或运行GitHub Actions CI。
- 未进行真实模型盲测、真实项目P5—P10端到端演练或作品内容验收。
- 未修改实现、技能、测试、fixture、Schema、CLI或作品文件。

因此本报告状态为`reviewed_static_partial`。静态审查不能替代自动化运行、真实模型路由验证或项目内容验收。

## 8. 最终结论

P5—P9主要任务路由与P9编辑交付契约已有较完整的静态测试保护；P9→P10入口也有自然语言fixture和结构化交付引用测试。共享开发工具的现行`validate_skills`测试应保留，旧Validator测试继续按AUD-D4-016/AUD-D7-011/AUD-D7-012退役，不可将新版共享功能一并删除。

新增AUD-D7-035、036、037三项S2测试覆盖问题。AUD-D7-002继续needs_research/S1。

**本批只完成审查报告、问题登记和索引，不改变任何技能执行行为。**
