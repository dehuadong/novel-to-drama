# I11-17：P12视频生成提示词专业方法测试断言语义审查（D7）

> **当前有效决定（2026-12-14，Issue #513）：** 用户明确确认 Seedance 2.5 文本字符上限为15000；不得关联无关平台参数。下文是历史审查时的记录/判断，关于撤销该上限或认定该值未确认的建议已被此决定取代；当前能力配置与回归以 #513 的验收为准。


- 审查状态：`reviewed_static_partial`
- 审查基线：`c3d11d640508b487cda80fa4a873d3636fc3a4af`（I11-16 / PR #484合并提交）
- 审查分支：`audit/i11-17-p12-test-review`
- 对应工单：[#485](https://github.com/dehuadong/novel-to-drama/issues/485)
- 目标集成分支：`implementation/p11-specialist-integration`
- 审查性质：静态语义审查；未运行测试/CLI/CI或真实模型/媒体验证。

## 1. 结论摘要

本批沿P12正式入口、T01—T05、M01—M08、七段式唯一模板、模型能力配置、生成段规划、参考素材接线、预演、跨段连续性/剪辑、对白/声音同步、质量审查与P13/P14交接，追踪到任务/资源注册、机械编译与项目索引实现、活动测试断言。

主要结论：

1. P12任务与八模块资源注册完整可追踪；T02预演按显式决策装配，T04按七类对象决策装配对应诊断模块，T05固定装配唯一七段式模板与M08。
2. 31项P12集成测试、4项预演测试、11项提示词契约测试、9项build关系测试及1项P10—P14端到端测试均完成函数级盘点；`test_n2d_resources.py`全部86项完成盘点，P12直接相关断言定向逐项审查。
3. 生成段/镜头/相位/本地时间域、P10/P11来源版本、planned素材状态、工作线授权、P12七段式编译、P12→P13声音引用及P14只读交付索引已有相当数量的结构/来源正反例。没有证据支持重复登记已解决的AUD-D7-025、AUD-D7-027。
4. 新增两项D7测试覆盖缺口：AUD-D7-078（M08质量等级/状态语义正反例不足）及AUD-D7-079（T04诊断只读、授权局部修订、责任源回退与原任务复验闭环缺少行为级测试），均为`confirmed / S2`。这两项不是对P12专业方法本身错误的认定。
5. 历史问题AUD-D5-005/AUD-D7-029（模型文本容量证据）、AUD-D7-031（planned素材排除专属分支）继续按原状态追踪，不重复创建问题ID；AUD-D7-002继续`needs_research / S1`。

## 2. 审查依据与P12专业规则

### 2.1 强制框架与历史证据

- `AGENTS.md`：技能开发工作流、独立Issue/PR、验收及用户确认规则。
- `docs/standards/skill-system-comprehensive-audit-framework.md`：D1能力、D2纵向流程、D3横向路由、D4资源装配、D5专业一致性、D6职责/事实源、D7测试有效性。
- `.agents/skills/shot-prompt-design/SKILL.md`：P12唯一正式入口、T01—T05职责、阶段边界、模块调用和交付约束。
- 既有专项报告：G01-D7报告03（模型容量证据）、04（P12/P13/P14声画及交付接口）、10（`test_n2d_video.py`全部48项方法）、11（资源装配与P11故事板测试）、12（P13声音与P14交付包测试）。本批沿用已完成的逐方法结论，不重新盘点`test_n2d_video.py`。
- 起始基线为I11-16合并提交`c3d11d640508b487cda80fa4a873d3636fc3a4af`。

### 2.2 P12入口及T01—T05

P12消费P10已验收视觉资产/风格、P11已验收文字分镜/状态事件/面板设计，输出按生成段组织的视频提示词、参考素材计划及必要预演提示词；不重做P10资产事实、P11导演/分镜决策或正式剧本，不要求生成真实媒体，不虚构素材挂载状态。

| 任务 | 正式职责 | 任务资源/条件核对 |
|---|---|---|
| T01 输入/模型契约与生成段规划 | 模型注册/能力证据、生成段及时间域 | 必需T01、M01、M02；依赖P11-T05 |
| T02 参考素材接线与预演 | 参考职责、逻辑槽与引用；只有明确预演时调用M04 | 必需T02、M03、M01、style-translation；`storyboard_previsualization=true`才装配M04 |
| T03 七段式编译、连续性与声画 | 唯一七段式正文、三账分离、对白/声音 | 必需T03、M05、M06、M07、M01、style-translation |
| T04 专业审查与局部诊改 | M08六步检查、Q0/Q1/Q2、十二类反馈、三步复验 | 必需T04、M08、style-translation；七个对象决策分别触发M01—M07 |
| T05 定稿交付 | 七段式正文、来源/接线、可复制交付与审查状态 | 必需T05、M08、M05、M01、style-translation |

### 2.3 八个专业模块的规则对照

| 模块 | 规则要点 | 审查重点 |
|---|---|---|
| M01 模型能力与全能素材参考 | 统一能力记录；模型/版本/入口/模式；参考类型/数量、时长、文本容量；未知能力留空待核验 | 能力证据、未知值、计划需求与硬上限边界 |
| M02 生成段规划 | 单镜/多镜/镜内多相位均可；生成段边界不自动成为剪辑点；多个时间domain分离 | span映射、顺序、间隙/重叠、未知时长与段长预算 |
| M03 参考素材接线 | P10静态事实单源；素材逻辑ID/Ref/职责/状态/实际槽位分离 | planned、provided_unverified、verified、mounted区分；跨工作线授权 |
| M04 故事板预演 | 仅显式触发；面板不等于镜头/剪辑点；预演不自动变首尾帧 | P11获准面板映射、预演用途及M04条件调用 |
| M05 唯一七段式模板 | 唯一正文来源；管理头与正文分离；七段完整；结构节点只编译确定文本 | 七段顺序、变量/未决条件、素材计划与正文引用 |
| M06 连续性与剪辑 | 世界状态/镜头投影/生成剪辑时间三账分离；P11维护状态事件生效区间 | 入口/段内/出口状态引用、镜头投影、剪辑意图及跨段继承 |
| M07 对白与声音同步 | 原对白逐字继承；说话者/画内外/源位置；段内声音与P13独立声音制作分离 | 对白来源、时间并行、重复录制、声桥计划与实际状态 |
| M08 质量审查 | 六步检查、Q0/Q1/Q2、状态区分、十二类诊改、三步复验；问题回正确事实源 | 质量等级和状态判定、只读诊断/授权修订、责任回退与复验 |

## 3. 任务定义、资源注册与机械实现

### 3.1 任务和资源装配

从`task-definitions.json`提取P12五项任务，逐项对照`resource-registry.json`的资源路径、锚点和嵌套资源。八个模块均已注册，M01/M02/M03/M05/M06/M07/M08按任务必需装配，M04只由T02的显式预演决策触发；T04七项对象决策分别映射M01—M07；T05必需读取M05/M08。资源路径和锚点可对应P12正式技能/参考文件，七段式正文锚点唯一位于M05，M06/M07各自拥有段缝/声音模板。

### 3.2 机械实现核对

静态读取：
- `scripts/n2d_video.py`：`validate_model_capacity`、`validate_segment`、`render_section`、`compile_video`、`validate_video`、`validate_segment_sources`。
- `scripts/n2d_project.py`：`records`、`reference_targets`、`build_refs`、`build_graph`、`selector_overlap`、`affected`及项目上下文/来源解析。
- `scripts/n2d_compile.py`：共享提示词编译入口及video分派。

核对结果：
- 正式视频编译调用生成段结构校验，校验P11镜头引用、source_domain与local_interval、显式span映射、入口/出口状态Ref、参考计划与绑定token，再编译完整七段式正文。
- 时间域按source shot、segment、edit分别校验；同一source domain重叠和顺序错位会诊断；segment本地时间范围、span覆盖及引用一致性由结构校验保护。
- 模型能力未知时保留警告/PARTIAL；能力记录存在时按登记字段检查时长、参考类型/数量和文本字符数。容量登记数值的外部真实性不由本批重新核定。
- 参考计划可为planned，不要求媒体文件存在；mounted才允许实际槽位和挂载证据；编译器不推断实际媒体完成。
- 七段式节点条件必须是已确认include/exclude；未决条件、未解析槽、未知来源Ref拒绝编译；排除planned素材引用有专门实现分支，但测试专属负例缺口已由AUD-D7-031追踪。
- 项目来源解析按scope、artifact、revision、record_id、selector、sha256和工作线授权检查；旧消费基线不会因查询自动刷新。build_dependency传播、review_baseline/fact_reference不传播已由build关系测试覆盖。
- 结构编译结果仍标记`NEEDS_REVIEW`及`NOT_APPLICABLE`媒体状态，不冒充专业验收或媒体就绪。

## 4. 测试文件函数级盘点

### 4.1 本批指定文件

| 测试文件 | 函数数 | 审查结论 |
|---|---:|---|
| `tests/test_n2d_p12_integration.py` | 31 | 全部函数逐项盘点；P10/P11/P12来源版本、段/镜/相位映射、资产引用、selector、工作线、planned状态、未知时长及affected传播均有多项正反例 |
| `tests/test_n2d_preview.py` | 4 | 全部逐项审查；多面板同镜、映射/布局/引用负例、显式阅读顺序、项目CLI与来源保护 |
| `tests/test_production_prompt_contract.py` | 11 | 全部逐项审查；P12入口八模块、参考职责、模型能力字段、状态单一事实源、质量规则、planned媒体及P13/P14交接 |
| `tests/test_n2d_build_relations.py` | 9 | 全部逐项盘点；build依赖传播、环/缺失目标、selector保守匹配、剧本消费版本与affected只读 |
| `tests/test_n2d_integration.py` | 1 | 全部审查；合成P10—P14共享索引端到端管线，P12编译接入P10资产/P11故事板/P13声音，P14只读交付并核对八类来源目标 |
| `tests/test_n2d_resources.py` | 86 | 全部函数盘点；P12相关6项断言逐项审查，其他P0—P11/P13/P14及横向专业包函数不重复纳入本批专业审查 |

### 4.2 P12集成测试31项

逐项审查以下函数：
1. `test_p14_package_consumes_all_production_source_families`
2. `test_image_cli_project_reference_and_output_protection`
3. `test_project_style_source_resolution`
4. `test_compiled_style_baseline_inheritance`
5. `test_p10_p11_p12_records_validate_and_compile_end_to_end`
6. `test_revision_change_only_invalidates_segments_using_changed_artifact`
7. `test_affected_traces_segment_to_delivery_batch`
8. `test_affected_package_rejects_invalid_mapping_and_requires_shared_access`
9. `test_unknown_p11_shot_is_rejected`
10. `test_phase_must_map_to_the_referenced_shot`
11. `test_stale_storyboard_revision_is_rejected`
12. `test_stale_p10_asset_revision_is_rejected`
13. `test_p10_reference_must_not_cross_workline_without_explicit_shared_resolution`
14. `test_explicitly_shared_p10_asset_can_be_resolved_across_worklines`
15. `test_asset_reference_without_record_id_is_rejected_when_ambiguous`
16. `test_plan_placeholder_is_valid_without_media_file`
17. `test_unknown_generation_duration_remains_partial_across_integration`
18. `test_reference_plan_ref_must_resolve_to_registered_plan`
19. `test_entry_and_exit_state_refs_must_resolve_to_same_p11_record`
20. `test_malformed_source_version_map_is_diagnostic_not_exception`
21. `test_malformed_upstream_shot_collection_is_diagnostic_not_exception`
22. `test_p10_reference_from_another_project_is_rejected`
23. `test_p11_payload_scope_must_match_indexed_scope`
24. `test_shot_source_domain_must_match_exact_p11_shot`
25. `test_p10_asset_content_digest_must_match_resolved_source`
26. `test_video_check_cli_resolves_p10_p11_sources_when_project_is_supplied`
27. `test_video_check_cli_rejects_unresolved_p11_shot`
28. `test_video_check_cli_requires_config_and_workline_together`
29. `test_stale_dependency_inside_p11_source_is_not_discarded`
30. `test_unverified_selector_dependency_remains_partial`
31. `test_project_query_does_not_leak_other_workline_records`

### 4.3 预演、契约、build关系与端到端测试

**预演4项：**
- `test_three_panels_one_shot`：三面板可映射同一镜头，不把面板ID写入生成提示词，保留计划参考且不宣称媒体就绪。
- `test_reject_invalid_layout_mapping_and_reference`：布局容量、格位、来源、引用、非法切点和版本负例。
- `test_explicit_reading_order`：显式阅读顺序和反向格位映射。
- `test_project_preview_cli`：项目模式来源解析、输出不覆盖来源、过期版本拒绝。

**提示词契约11项：**
- `test_p10_visual_asset_references_are_wired`
- `test_p11_horizontal_specialists_and_shared_templates_are_wired`
- `test_p12_shared_reference_method_and_asset_roles`
- `test_p12_professional_modules_cover_research_complements`
- `test_p12_uses_shared_capacity_without_fixed_duration_advice`
- `test_p12_segment_state_continuity_has_one_rule_owner`
- `test_p12_quality_gate_preserves_research_severity`
- `test_p12_skill_entry_routes_all_eight_full_module_anchors`
- `test_p12_reference_method_supports_planned_media`
- `test_p13_audio_reference_is_wired`
- `test_p14_assembly_review_reference_is_wired`

其中质量审查、能力和模块契约测试主要以文件内容/规则片段断言存在为主，不能单独证明执行行为正确；相关行为覆盖不足按AUD-D7-078/079登记，不将所有文本契约测试一概判为无效。

**build关系9项：**
- `test_only_build_edges_propagate`
- `test_build_cycle_rejected`
- `test_missing_build_target_reported`
- `test_selector_overlap_conservative`
- `test_build_edge_selector_collection`
- `test_cli_selector_propagation`
- `test_script_consumed_versions_propagate`
- `test_script_impact_unverified_and_same_revision_changed_content`
- `test_script_affected_cli_read_only`

与P12直接相关的是build依赖边的选择性传播、selector保守匹配、消费版本追踪和受影响范围核验；环/缺失目标等为共享build图通用负例，保留为相关基础设施契约。

**端到端1项：**
- `test_script_to_p14_package_through_shared_index`：分别测试项目内/外部只读剧本，创建合成P10资产、P11故事板、P12参考计划/生成段、P13声音记录，经P12视频编译、P13声音编译及P14 package组装；检查P12七段式顺序、对白/动作声不重复、P12声音引用、P14八类目标覆盖、来源版本及源文件只读。该测试是共享索引/跨阶段交接的合成集成证据，不证明真实模型/媒体生成或P12专业审查质量。

### 4.4 资源测试86项及P12直接相关项

`tests/test_n2d_resources.py`全86项完成盘点；P12直接相关六项：
- `test_model_capability_resolution`
- `test_registered_models_share_methods_and_differ_in_capacity`
- `test_p12_previsualization_requires_explicit_decision`
- `test_p12_diagnostic_routes_require_explicit_object_decisions`
- `test_p12_delivery_always_reads_unique_seven_section_template`
- `test_p12_p13_p14_task_routes_match_module_responsibilities`

判断：这些测试能验证模型能力注册解析、模型共享专业方法而能力数据区分、M04显式预演触发、T04七对象的模块装配、T05唯一七段式模块装配及P12/P13/P14任务模块职责路由。它们主要验证注册/条件装配，不验证M08质量等级实际判定、T04授权诊改闭环。

## 5. 关键规则—断言矩阵

| 规则 | 现有测试证据 | 判断/剩余边界 |
|---|---|---|
| 模型能力统一记录、未知能力PARTIAL | 模型能力资源测试、P12集成未知时长PARTIAL、历史容量专题 | 能力解析/未知状态有覆盖；Seedance文本容量错误仍由AUD-D5-005/AUD-D7-029跟踪，不重复登记 |
| 生成段与镜/相位/时间domain分离 | P12集成镜头/相位/时间域/来源映射负例；视频测试历史报告10 | 结构正反例覆盖较好；本批不重复逐项审查48个video测试 |
| 参考职责与素材状态 | P12集成planned引用、P10/P11版本/哈希/selector、工作线正反例；资源测试planned能力契约 | planned可不要求媒体文件；planned排除专属分支负例仍由AUD-D7-031跟踪 |
| 预演触发及面板映射 | 预演4项、资源测试显式M04触发 | 面板不等于镜头，三面板同镜有明确正例；未发现预演模块无条件装配 |
| 七段式唯一模板 | T05资源装配、契约模板锚点检查、端到端视频编译顺序 | 结构/顺序/唯一模板调用有覆盖；语义质量仍由M08负责，不等同字符串存在 |
| 三账分离与跨段连续性 | M06单一规则所有者契约、入口/出口Ref、版本变化及affected传播 | 有结构和事实源边界覆盖；本批不重新登记已解决的结构性来源问题 |
| 原对白/声音与P13分离 | P12集成和端到端声音引用、P13音频历史报告12 | P12段内声音与P13独立声音记录有交接覆盖；跨段实际音频同步未执行媒体验证 |
| M08六步/Q0-Q2/状态分离 | 当前主要是`test_p12_quality_gate_preserves_research_severity`的文本片段断言及M08入口资源装配 | 缺少等级/状态语义正反例，新增AUD-D7-078 |
| T04授权诊改/回退 | 七对象决策的条件资源装配；M08正文写明路由和未经授权不改上游 | 缺少只读/授权修订/拒绝越界/回退/复验行为级闭环，新增AUD-D7-079 |

## 6. 新增问题

| 编号 | 维度 | 状态/严重度 | 问题 |
|---|---|---|---|
| AUD-D7-078 | D7 | confirmed / S2 | P12-M08质量审查测试缺少Q0/Q1/Q2等级、通过/需修正/待确认/不适用状态、未知能力不得报通过、planned素材不得误判阻断及无媒体不得声称已验收的合成正反例；现有`test_p12_quality_gate_preserves_research_severity`主要断言规则片段存在 |
| AUD-D7-079 | D7 | confirmed / S2 | P12-T04诊改测试只验证七类对象决策与M01—M07条件资源装配，缺少只读诊断/审查、明确授权后最小局部修订、越界写回拒绝、问题按P10/P11/P12/剧本事实源回退、原任务按原判据恢复及三步复验的行为级正反例闭环 |

两项问题均属于测试覆盖缺口；没有据此判定M08分级规则或T04职责设计错误。后续整改应先设计合成任务和明确授权状态，分别验证允许/拒绝路径，不能以检查文本中存在“Q0”“授权”等词替代行为测试。

## 7. 历史问题继承与去重

- `AUD-D5-005`与`AUD-D7-029`继续`confirmed / S1`：Seedance 2.5的15,000字符上限来自无关平台预算，却仍作为Seedance硬限制。不得在本批擅自替换数值；需取得Seedance专属证据后处理。
- `AUD-D7-031`继续`confirmed / S2`：planned素材排除专属负例缺失。虽然本批已确认编译器实现有planned排除分支，既有测试仍未构造完整的segment.reference_plan/planned/source_refs组合，故不关闭、不重复创建。
- `AUD-D7-027`已resolved：当前`test_n2d_integration.py`端到端测试覆盖剧本、P10资产、P11故事板、P12生成段/参考、P13声音及P14 package，不重新打开。
- `AUD-D7-025`已resolved：正式视频编译结构校验已覆盖，本批不重复登记。
- `AUD-D7-005`、`AUD-D7-017`、`AUD-D7-020`已resolved，按当前资源注册/任务装配与历史证据继承。
- `AUD-D7-032`仍为P14 Cue来源身份测试问题；本批只核对P12→P13接口，不重复审查P14 Cue来源身份。
- `AUD-D7-002`继续`needs_research / S1`：本批完成指定文件/范围审查，不代表全部31个测试文件的每条断言都已审查。

## 8. 未执行验证与交付边界

本批只进行源码/文档/注册/测试断言静态读取。**未执行**：
- Python unittest/pytest；
- `scripts/n2d.py` CLI；
- GitHub Actions/CI；
- 真实项目P12 T01—T05完整演练；
- 真实模型调用、图像/视频/音频生成；
- 实际素材挂载、模型容量在线核验、媒体播放/剪辑或成片审查。

因此本报告状态为`reviewed_static_partial`。读取测试源码不代表测试已运行通过；编译器的结构检查也不等于专业语义审查、用户验收或真实媒体验收。

本批未修改P12技能正文、M01—M08、任务定义、资源注册、模板、脚本、测试、fixture、Schema或作品内容。仅新增审查报告、问题登记及目录索引。

## 9. 最终结论

I11-17完成Issue #485范围内的P12 D7静态测试断言语义审查。P12来源版本、生成段映射、时间域、素材计划/挂载状态、预演触发、七段式编译、P12/P13声音交接及P14共享索引已有明确结构/来源正反例；历史问题按原ID和状态继承。

新增AUD-D7-078、AUD-D7-079，均confirmed/S2，分别补充M08质量等级/状态行为测试与T04授权诊改/责任回退/复验闭环测试缺口。AUD-D5-005/AUD-D7-029、AUD-D7-031继续开放；AUD-D7-002继续needs_research/S1。P12本批审查不构成D7全量完成或真实媒体生产验收。
