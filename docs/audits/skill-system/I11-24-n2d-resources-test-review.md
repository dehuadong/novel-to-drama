# I11-24：P0—P14资源装配与回退测试逐方法审查（D7）

- 子Issue：[#500](https://github.com/dehuadong/novel-to-drama/issues/500)
- 父工单：[#244](https://github.com/dehuadong/novel-to-drama/issues/244)
- 前序批次：I11-23 / PR #499
- 审查基线：`1adfe3649e12e381c2345c70936c49d319935ee5`
- 目标文件：`tests/test_n2d_resources.py`
- 文件Blob：`cbbafc177ee1ca6653d463c7d60621b1efaf4922`
- 审查分支：`audit/i11-24-n2d-resources-test-review`
- 目标集成分支：`implementation/p11-specialist-integration`
- 审查维度：D7（测试有效性）
- 报告状态：`reviewed_static_partial`
- 本批只交付静态审查报告及问题/索引登记；未修改资源解析器、任务/资源注册表、技能、资源文档、测试、fixture、CLI、CI或作品。

## 1. 总体结论

基线文件包含86项测试方法，本批完成全部86项逐方法静态语义审查。承接既有I11-12/I11-13/I11-14/I11-16/I11-17对ACT/CAM/BLOCK、EDIT、REAL、FANTASY及P12部分方法的定向审查，本批对全文件方法重新核对输入、资源ID、上下文条件、依赖闭包、实际资源内容及负向断言，不将历史定向审查冒充此前的全文件逐方法证据。

覆盖主题：
- Markdown锚点提取、代码围栏、纵向/横向任务与模块边界、嵌套资源。
- P0—P14任务注册、条件装配、跨阶段引用和专业资源复用。
- P11七个横向专业包的独立入口、资源依赖、条件触发、专业任务隔离和上游恢复资源。
- P12模型能力、生成段、预演、声音同步和七段式模板；P13声音/音乐/剪辑；P14复用P12质量事实源与独立入口。
- 专业资源源文件的完整性、锚点唯一性、依赖顺序及错误条件失败关闭。

本批新增三项D7问题：
1. **AUD-D7-087（confirmed / S2）**：资源注册索引的schema_version类型校验允许布尔值true通过版本1比较，且测试没有覆盖该非法类型。
2. **AUD-D7-088（confirmed / S2）**：P11注册模板消费者通用测试的条件资源负向断言是逻辑恒真式，不能证明条件关闭时资源未装配。
3. **AUD-D7-089（confirmed / S2）**：ACT/CAM/BLOCK/EDIT专业模块提取只检查锚点和长度大于500，缺少与源文件按注册锚点提取结果的完整内容等值核验；REAL/MARTIAL/FANTASY已有更强的全文/片段重组保护，形成覆盖不均。

未发现资源注册表中当前185个资源存在缺失path/kind/version字段；未发现当前任务注册引用不存在资源的证据。上述问题是代码校验与测试保护缺口，不代表当前资源已经发生错误装配。

## 2. 必读依据与核对对象

本批读取并交叉核对：
- `AGENTS.md`、七维审查框架、问题总登记、审查目录README。
- I11-20全局D7覆盖报告、I11-21共享基础设施、I11-22路由/模块/风格装配、I11-23模板/引用/风格库审查报告。
- `tests/test_n2d_resources.py`全部86项方法。
- `scripts/n2d_resources.py`、`scripts/n2d_core.py`。
- `task-definitions.json`全部任务定义及`resource-registry.json`全部185项资源。
- `ancient-text-to-drama/SKILL.md`、`workflow-anchors.md`、P11横向专业入口技能、P12/P13/P14技能及共享专业审查/世界状态契约。
- 直接相关的P11模块、模板、AU字典、情绪配方及其注册信息。

### 实现层关键路径

- `index()`读取JSON注册表，检查schema_version、列表及ID唯一性。
- `extract()`识别围栏外锚点，按标题级别和下一个纵向/横向锚点截取正文；嵌套锚点是否纳入由注册项决定。
- `dependency_order()`递归展开依赖，检测缺失、循环和非字符串依赖。
- `resource()`读取单项资源、提取锚点并返回依赖内容。
- `condition()`支持eq/exists/in/all；缺少非optional条件键时返回NEEDS_DECISION。
- `task()`验证上下文类型/选项，计算required与conditional资源，再展开资源依赖；P12/P14模型能力单独解析。
- `inside()`负责路径解析与项目根目录逃逸防护。

## 3. 86项测试方法逐方法审查矩阵

### 锚点抽取与章节边界（14项）

| 测试方法 | 实际保护的契约 |
|---|---|
| `test_heading_before_anchor` | 锚点位于标题之后时，截取从所属标题到下一同级标题。 |
| `test_anchor_before_heading` | 锚点位于标题之前时，截取锚点、标题及正文，不泄漏下一节。 |
| `test_anchor_before_child_heading_stops_at_next_anchor` | 任务锚点在子标题之前时，保留本任务并在下一任务锚点停止。 |
| `test_fenced_anchor` | 代码围栏中的同名锚点不计入有效锚点。 |
| `test_missing_and_duplicate` | 缺失锚点和重复锚点均失败关闭。 |
| `test_skill_task_and_module_anchors_precede_headings` | 扫描技能Markdown中的正式任务/模块/入口锚点，要求紧邻后续标题。 |
| `test_nested_module_anchors_are_included_only_when_declared` | 仅在注册声明include_nested_anchors时纳入嵌套子锚点。 |
| `test_horizontal_package_module_boundaries` | 七个P11专业包模块锚点之间不互相吞并。 |
| `test_horizontal_package_task_boundaries` | 七个P11专业包任务锚点及其局部模板边界正确。 |
| `test_adjacent_horizontal_packages_stop_at_next_package` | 相邻专业包边界不发生跨包泄漏。 |
| `test_horizontal_and_vertical_anchors_bound_each_other` | 横向专业包锚点与纵向P11模块锚点互为边界。 |
| `test_fenced_horizontal_anchor_is_not_a_boundary` | 围栏内的横向锚点不截断真实资源。 |
| `test_non_nested_horizontal_extraction_stops_at_nested_anchor` | 不包含嵌套资源时在子锚点前停止。 |
| `test_legacy_phase_task_and_module_boundaries_remain_supported` | P0—P14旧式任务/模块锚点边界仍能被正确提取。 |

### P11/P12模板与P0—P14基础装配（27项）

| 测试方法 | 实际保护的契约 |
|---|---|
| `test_registered_p11_p12_modules_include_their_internal_templates` | P11/P12模块资源中包含其声明的内部模板片段。 |
| `test_registered_p11_templates_are_extracted_and_reachable_from_consumers` | P11模板注册路径、锚点提取及任务消费者可达性；条件消费者负向断言存在逻辑缺口（见AUD-D7-088）。 |
| `test_p11_p12_nested_templates_are_loaded_with_their_parent_modules` | P11/P12嵌套模板与父模块的装配关系。 |
| `test_conditions` | eq/exists/in条件判断、缺少必需上下文时报NEEDS_DECISION。 |
| `test_registered_p0` | P0五个任务均能装载对应任务资源。 |
| `test_recursive_dependencies` | 依赖拓扑顺序、共享依赖去重、缺失依赖、循环及畸形依赖拒绝。 |
| `test_p0_exact_task_section` | P0任务精确截取、前序依赖顺序及必需资源清单。 |
| `test_p10_actual_resource_selection` | P10人物/群像/场景/道具/白模/VFX/连续性/变体条件资源选择。 |
| `test_p10_missing_decisions_block_assembly` | P10关键对象选择缺失时阻断装配。 |
| `test_p12_p13_p14_task_and_module_registration` | P12/P13/P14任务数量、任务资源、模块注册和锚点可加载。 |
| `test_c_resource_assembly` | P10/P11/P12/P13/P14跨阶段资源选择及模块边界。 |
| `test_scene_prop_resource_condition_combinations` | P10场景/道具/白模/VFX等8个条件的256种组合。 |
| `test_design_objects_without_fixed_templates` | 没有固定模板的场景/道具设计仍能按对象装配专业方法。 |
| `test_state_variant_and_identity_master_assembly` | P10状态变体与CHAR-8四格身份母版依赖的planned/existing分支。 |
| `test_model_capability_resolution` | P12/P14模型适配器registered/unregistered/unspecified状态及非法类型。 |
| `test_registered_models_share_methods_and_differ_in_capacity` | 模型共用专业方法但容量不同，并核对时长/引用数量边界。 |
| `test_p12_previsualization_requires_explicit_decision` | P12预演资源必须由明确决定触发。 |
| `test_p12_diagnostic_routes_require_explicit_object_decisions` | P12七类诊改对象分别触发对应专业模块。 |
| `test_p12_delivery_always_reads_unique_seven_section_template` | P12交付任务同时读取视频正文与唯一七段式/质量模块。 |
| `test_p13_music_subtasks_require_explicit_decisions` | P13音乐子任务要求显式选择，M03作为共同方法资源常驻。 |
| `test_p13_editing_cross_stage_resources_fail_closed` | P13剪辑声桥任务按segment_audio/music_cue条件装配P12/P13资源。 |
| `test_p14_quality_review_reuses_p12_single_source` | P14质量审查复用P12唯一质量事实源及任务依赖。 |
| `test_all_registered_task_resource_references_resolve` | 任务required/conditional资源ID均能在资源注册表找到。 |
| `test_p12_p13_p14_task_routes_match_module_responsibilities` | P12—P14任务与专业模块职责映射的正向包含检查。 |
| `test_p14_delivery_module_contains_source_and_execution_contract` | P14交付模块包含源稿、执行稿和覆盖写入约束。 |
| `test_workflow_navigation_lists_complete_task_ranges` | workflow导航列出P12/P13/P14完整任务范围。 |
| `test_p14_entry_does_not_require_p9_phase_acceptance` | P14入口允许直接处理已获准剧本，不强制P9 accepted。 |

### ACT/CAM专业资源（14项）

| 测试方法 | 实际保护的契约 |
|---|---|
| `test_act_tasks_are_registered_independently_with_complete_module_anchors` | ACT三任务独立注册，必需模块与六个专业模块锚点可提取。 |
| `test_act_conditional_resources_have_trigger_and_nontrigger_paths` | ACT三任务条件资源触发/不触发及非法上下文类型。 |
| `test_act_facs_trigger_keeps_reference_navigation_distinct_from_complete_sources` | FACS方法触发与完整AU字典的职责分离。 |
| `test_act_au_dictionary_is_registered_and_conditionally_assembled` | AU字典注册、完整来源、条件装配及FACS/AU独立性。 |
| `test_act_crowd_resource_loads_its_declared_shared_dependencies` | ACT群像条件装配BLOCK/CAM/状态共享依赖。 |
| `test_act_tasks_do_not_change_vertical_p11_task_chain` | ACT横向任务不替代/改变P11纵向五任务链。 |
| `test_act_resource_fail_closed_for_missing_or_invalid_dependencies_and_anchors` | ACT资源缺失/重复锚点、缺失依赖及循环依赖失败关闭。 |
| `test_cam_tasks_are_registered_independently_with_complete_module_anchors` | CAM三任务独立注册、必需模块、镜头模板和七个模块锚点。 |
| `test_cam_conditional_resources_have_trigger_and_nontrigger_paths` | CAM几何/光学/运镜/构图/灯光及跨专业条件正反路径。 |
| `test_cam_crowd_resource_loads_its_declared_shared_dependencies` | CAM群像条件装配BLOCK/CAM/状态共享依赖。 |
| `test_cam_tasks_do_not_change_vertical_p11_task_chain` | CAM横向任务与P11纵向任务链隔离。 |
| `test_cam_resource_fail_closed_for_missing_or_invalid_dependencies_and_anchors` | CAM资源缺失/重复锚点、缺失依赖及循环依赖失败关闭。 |
| `test_cam_compound_conditions_and_previsualization` | CAM多条件叠加、预演与世界状态空间资源组合及去重。 |
| `test_cam_collaboration_does_not_execute_other_professional_tasks` | CAM协作读取其他专业共享方法但不启动其他专业任务。 |

### BLOCK/EDIT专业资源（9项）

| 测试方法 | 实际保护的契约 |
|---|---|
| `test_block_independent_tasks_and_complete_modules` | BLOCK三任务独立装配、模块锚点及任务正文边界。 |
| `test_block_conditional_assembly_and_inherited_dependencies` | BLOCK空间/关系/群像/道具/白模/摄影/表演/预演等条件和继承依赖。 |
| `test_block_compound_assembly_and_professional_boundary` | BLOCK多条件复合装配、依赖去重及专业任务边界。 |
| `test_block_vertical_and_existing_professional_regression` | BLOCK横向任务不改变纵向链并与ACT/CAM保持独立。 |
| `test_edit_independent_tasks_and_full_module_extraction` | EDIT三任务、六个模块、共享动作/状态/节拍/镜头资源装配。 |
| `test_edit_conditional_assembly_and_inherited_dependencies` | EDIT剪辑/转场/连续性/声画/空间/跨阶段条件及继承资源。 |
| `test_edit_hard_cut_does_not_require_audio_or_generation` | 硬切场景不误加载声音、生成段或时间轴资源。 |
| `test_edit_compound_boundary_and_audio_are_not_other_task_execution` | EDIT复合边界/音频/预演/回退资源接线且不执行其他专业任务。 |
| `test_edit_preserves_existing_p11_task_chains` | EDIT横向任务不改变P11纵向任务链。 |

### REAL/MARTIAL专业资源（8项）

| 测试方法 | 实际保护的契约 |
|---|---|
| `test_real_independent_tasks_and_exact_module_extraction` | REAL三任务独立；六个模块按源文件全文装载，T02/T03审查模块条件。 |
| `test_real_conditions_and_absent_branches` | REAL动作、状态、摄影、表演、空间、剪辑及跨专业条件触发/未触发。 |
| `test_real_composite_does_not_execute_other_tasks` | REAL全条件复合装配无重复资源且不启动其他专业任务。 |
| `test_real_invalid_context_anchors_and_dependencies` | REAL非法条件类型、缺失/重复锚点及依赖错误失败关闭。 |
| `test_martial_tasks_and_complete_sources` | MARTIAL三任务及六个模块/预设源文件完整提取。 |
| `test_martial_preset_selection_is_independent_and_ordered` | MARTIAL人物/场景预设独立选择、依赖顺序和路径映射。 |
| `test_martial_conditional_methods_and_shared_contracts` | MARTIAL动作/状态/摄影/群战/VFX/预演/预设/回退条件及复合装配。 |
| `test_martial_rejects_invalid_context_and_broken_resources` | MARTIAL非法上下文、资源不可读、锚点和依赖损坏失败关闭。 |

### FANTASY与横向路由/切换（14项）

| 测试方法 | 实际保护的契约 |
|---|---|
| `test_independent_tasks_and_source_coverage` | FANTASY三任务基础/全条件装配，并重组11个资源源文件检查片段无缺漏/重叠。 |
| `test_camera_section_boundaries` | FANTASY不同近身/防护/动作摄影条件提取CAM章节边界。 |
| `test_presets_and_artifact_are_independent` | 角色/场景/视觉预设与法宝设计四个开关独立组合。 |
| `test_scale_and_battlefield_branches` | 领域/阵法/水墨/群战/连续运动/形态变化的资源分支。 |
| `test_state_review_and_recovery` | 动态状态、持续效果、导演审查、预演及上游恢复资源装配。 |
| `test_invalid_decisions_and_broken_section_links` | 非法条件、锚点缺失/重复、依赖缺失/循环失败关闭。 |
| `test_act_au_dictionary_covers_source_inventory_and_separates_non_au_signals` | AU字典章节、AU清单、易混对照、非AU信号和许可来源。 |
| `test_emotion_recipe_resource_preserves_source_inventory_and_license` | 情绪配方资源注册、锚点提取、固定来源blob指纹、配方清单与许可。 |
| `test_emotion_recipe_lookup_is_independent_across_all_act_tasks` | 情绪配方查阅在ACT三任务中独立于FACS/AU字典触发。 |
| `test_act_skill_explains_independent_recipe_lookup` | ACT技能正文解释配方候选与独立AU字典查阅条件。 |
| `test_controller_examples_resolve_without_vertical_task_execution` | 总控表格中的21个P11横向示例可直接装配且不触发纵向任务。 |
| `test_extracted_director_tasks_preserve_specialist_handoffs` | P11纵向T02—T05提取内容保留横向专业交接、诊断/审查及原任务恢复规则。 |
| `test_legacy_p11_modules_are_retired_and_templates_have_unique_sources` | 旧P11模块退役、动作/VFX模板唯一来源及父模块/模板分离装配。 |
| `test_p11_t02_and_t03_assemble_only_new_specialist_routes` | P11 T02/T03只装配新版BLOCK/ACT/CAM及实际动作专业包，不加载旧模块。 |

## 4. 重要测试语义与边界结论

### 4.1 锚点抽取

前14项方法覆盖标题前/后锚点、围栏内伪锚点、缺失/重复锚点、纵向/横向边界、嵌套模板纳入策略及旧式P0—P14锚点兼容。它们证明若干代表性截取规则，但并非对185项注册资源的每个锚点都逐一验证全文完整性。

### 4.2 任务条件与依赖

P10场景/道具条件组合测试穷举8个布尔键的256种组合；ACT/CAM/BLOCK/EDIT/REAL/MARTIAL/FANTASY各自测试了主要专业条件、复合组合和禁止启动其他专业任务的边界。P12—P14对模型能力、预演、生成段、音乐/声音跨阶段资源和质量模块有代表性装配断言。

当前`task()`对required与conditional资源ID通过依赖闭包加载；缺失/循环依赖有正反例。条件测试覆盖eq/exists/in及实际注册表中的all条件路径（P10 CHAR-8计划母版），但`test_conditions`本身没有直接测试all操作符的非法结构/空rules/子条件错误；当前注册表的两个all规则均为两个optional eq条件，实际计划/已有母版分支另由P10测试保护。

### 4.3 P11专业包与共享资源

ACT/CAM/BLOCK/EDIT/REAL/MARTIAL/FANTASY任务独立于纵向P11任务链。测试覆盖必需核心模块、审查模块、共享世界状态、模板、摄影/调度/表演/剪辑依赖及部分跨专业复合条件。读取共享资源不应被误判为启动另一专业任务；多项测试显式禁止将其他专业任务ID装入当前任务资源集合。

专业方法的完整判断质量不由资源装配测试证明。当前测试能证明资源选择和部分内容接线，不证明模型在真实剧本中一定能按专业方法执行。

### 4.4 上游回退

P11共享专业审查契约和workflow导航可被条件装配，FANTASY状态审查、REAL/MARTIAL/EDIT条件也能加载状态与专业审查资源；但大多数断言检查的是`workflow-anchors`、`professional-review-contract`等资源是否进入集合，以及资源正文含“恢复原任务”等文本。它们不是对真实项目状态变更、project affected影响集合、原任务位置恢复和按原验收判据复验的运行时行为测试。该边界与既有AUD-D7-079的P12-T04行为级回退闭环问题区分，不重复登记。

## 5. 新增问题

### AUD-D7-087：资源注册索引接受布尔schema_version

- **状态：confirmed / S2**
- **证据：** `scripts/n2d_resources.py::index()`使用`data.get("schema_version") != 1`判定版本。Python中`True == 1`，因此JSON中的`schema_version: true`不会触发INVALID_REGISTRY；同一仓库`n2d_core.validate_config()`对schema_version明确排除了bool，显示版本字段需要严格类型边界。86项资源测试未构造布尔schema_version负例。
- **影响：** 非法类型的注册表可越过版本检查继续解析，削弱注册表fail-closed契约。
- **范围：** 所有通过`index()`读取的task/resource注册表。
- **建议：** 版本比较前显式排除bool并要求整数1；增加true/false/浮点/字符串及合法整数正反例。本批未修改实现或测试。

### AUD-D7-088：模板消费者通用测试的条件关闭断言恒真

- **状态：confirmed / S2**
- **证据：** `test_registered_p11_templates_are_extracted_and_reachable_from_consumers`在条件资源分支中先判断`resource_id not in off_ids`，再执行`assertNotIn(resource_id, off_ids)`。断言与前置条件相同，逻辑上恒为真；该方法仅在on_context断言资源存在，无法保护off状态不装配该条件资源。
- **影响：** 若某条件模板被错误改成required或条件装配失效，通用消费者测试可能仍通过。ACT/CAM/BLOCK/EDIT等专属测试覆盖了部分模板条件，但没有替代对所有消费者/条件组合的通用负向保护。
- **建议：** 对每个conditional consumer逐条件构造on/off context，明确断言on存在、off不存在；若资源可由其他required/transitive dependency继承，则单独判定并说明原因。本批未修改测试。

### AUD-D7-089：ACT/CAM/BLOCK/EDIT模块提取缺少源内容等值保护

- **状态：confirmed / S2**
- **证据：** ACT/CAM/BLOCK/EDIT注册模块测试读取实际`resource()`结果后主要断言锚点存在及正文长度大于500；没有把加载结果与对应源文件按注册anchor及include_nested_anchors规则调用`extract()`的结果做等值比较。相较之下，REAL/MARTIAL模块测试对源文件做全文等值比较，FANTASY测试将多个注册片段按源位置重组并与源文件全文比较。
- **影响：** ACT/CAM/BLOCK/EDIT模块即使丢失部分正文、截取边界错误或混入相邻内容，只要保留锚点且长度仍大于500，现有模块完整性断言可能无法发现。
- **范围：** ACT、CAM、BLOCK、EDIT已注册模块资源；不表示当前已发现实际模块截断。
- **建议：** 对这些共享文件多锚点模块逐项比较`resource().content`与源文件按注册配置的`extract()`结果；必要时按源位置重组同文件模块片段并与原文比较。本批未修改测试。

## 6. 既有问题状态

| 问题 | 本批结论 |
|---|---|
| AUD-D7-002 | 继续`needs_research / S1`；仅剩1个测试文件/1项方法尚无全文件逐方法审查证据。 |
| AUD-D7-079 | 继续`confirmed / S2`；本批不重复其P12-T04行为级诊改/回退闭环缺口。 |
| AUD-D7-085 | 继续`probable / S2`；CI动态/运行时目录隔离问题不属于本批。 |
| AUD-D7-086 | 继续`confirmed / S2`；风格卡语义与证据状态测试缺口不属于本批。 |
| AUD-D7-087 | 新增`confirmed / S2`；布尔schema_version可通过注册表版本校验。 |
| AUD-D7-088 | 新增`confirmed / S2`；P11模板条件关闭断言恒真。 |
| AUD-D7-089 | 新增`confirmed / S2`；ACT/CAM/BLOCK/EDIT模块提取缺少源内容等值测试。 |

未因本批静态审查关闭既有问题；未将其他批次的历史问题重新登记。

## 7. D7全局覆盖进度

承接I11-23的33个文件/392个方法全文件逐方法审查证据，本批新增1个文件/86个方法：

| 审查状态 | 文件数 | 方法数 | 说明 |
|---|---:|---:|---|
| 有明确全文件逐方法静态审查证据 | **34** | **478** | I11-24新增`test_n2d_resources.py`全部86项 |
| 部分审查、定向审查或证据不足 | **1** | **1** | `test_p10_p12_artifact_routing_acceptance.py`剩余1项 |
| 总计 | **35** | **479** | 沿用I11-20当前测试树基线 |

I11-24前该文件已有历史G01/I11对若干方法的定向审查；本批才补齐全文件86项逐方法证据。剩余文件为`tests/test_p10_p12_artifact_routing_acceptance.py`，待I11-25。AUD-D7-002继续`needs_research / S1`，不能仅因覆盖矩阵接近完成就关闭。

## 8. 验证边界

**已完成：**
- 读取当前基线的86项测试方法及其直接调用实现。
- 核对全部任务定义、185项资源注册、66项显式资源依赖、P0—P14入口和P11七专业包资源职责。
- 对照AGENTS、七维审查框架、workflow-anchors、专业技能入口和共享状态/审查契约。
- 对每项测试方法记录实际保护的契约、边界及不足。
- 新增AUD-D7-087—089并更新覆盖矩阵。

**未执行：**
- 未运行Python/unittest、CLI、CI或动态资源装配验证。
- 未运行真实项目初始化、生产目录读写、素材挂载或跨阶段回退演练。
- 未调用真实模型、生成或验收图像/视频/音频。
- 未修改`n2d_resources.py`、`n2d_core.py`、任务/资源注册表、技能、资源正文、测试、fixture、CLI、CI或作品。

因此报告状态为`reviewed_static_partial`。本报告说明的是测试断言静态语义覆盖，不等于实现运行通过或P0—P14端到端专业验收。

## 9. 最终结论

`tests/test_n2d_resources.py`全部86项测试方法已完成逐方法静态语义审查。现有测试对锚点边界、条件装配、依赖闭包、P0—P14任务资源映射和P11专业包资源隔离提供了较广覆盖；对P11条件模板关闭、部分专业模块正文完整性及资源注册表版本类型边界仍有明确测试/实现缺口。

新增AUD-D7-087、088、089，均confirmed/S2。D7全局覆盖更新为34/35个文件、478/479个方法有全文件逐方法审查证据；AUD-D7-002继续needs_research/S1，剩余I11-25最后1项测试方法。

**本批仅完成静态审查、问题登记和审查索引更新；未修改执行行为或测试。**
