# I11-05：P0—P14正式锚点、模块与资源装配链审查（D4）

- 审查批次：I11-05
- 对应工单：[#461](https://github.com/dehuadong/novel-to-drama/issues/461)
- 父工单：[#244](https://github.com/dehuadong/novel-to-drama/issues/244)
- 审查分支：`audit/i11-05-anchor-resource-d4`
- 集成基线：`2741f2c4d46d2393b3c070f64862be17197287c2`（PR #460）
- 审查维度：D4 锚点与资源装配
- 依据：`docs/standards/skill-system-comprehensive-audit-framework.md` §D4；`docs/implementation/p11-combat-specialist-skills-design.md` §7
- 本报告只记录审查证据、结论和未验证边界，不修改技能执行行为。

## 1. 结论摘要

**D4当前资源注册、锚点定位和静态装配关系总体闭合；本批未发现新的已确认D4问题。** 历史登记的D4问题中，除AUD-D4-016仍为confirmed外，其余为resolved或not_an_issue。本批不修改问题登记表，AUD-D4-016继续保留原状态，等待其所属旧体系退役工作处理。

主要核验结果：

| 核验对象 | 当前结果 |
|---|---:|
| 正式技能入口文件 | 17 |
| workflow阶段映射 | P0—P14共15阶段 |
| 纵向任务锚点 | 75 |
| P11横向专业任务 | 21 |
| 机械任务定义 | 50（P0、P10—P14及21项P11横向任务） |
| 注册资源 | 185 |
| 唯一资源文件路径 | 91 |
| 带锚点的注册资源 | 176 |
| 带锚点资源中的重复定义 | 0 |
| 注册资源路径缺失 | 0 |
| 任务引用缺失资源 | 0 |
| 任务依赖缺失/循环 | 0 / 0 |
| 资源依赖缺失/循环 | 0 / 0 |

P1—P9的46项任务以专项技能中的正式任务锚点及其专业正文执行；当前机械任务注册表并未把它们统一登记为资源装配任务。该分工与现有阶段设计相符，不以“未进入同一机械注册表”直接认定为调用断链。框架明确禁止为了形式统一而强制所有阶段进入同一种注册表。

## 2. 审查方法与基线

本批以集成分支当前文件为准，未使用历史会话摘要替代仓库事实。

1. 读取根级 `AGENTS.md`、七维审查框架、八包实施设计及Issue #461。
2. 读取总控技能、workflow-anchors、task-definitions、resource-registry、phase-validation-spec及资源解析实现。
3. 从仓库递归文件树核对17个正式技能入口、全部注册资源路径、脚本和相关测试文件。
4. 逐个检查资源注册涉及的91个不同文件；对带锚点资源检查锚点存在且在所属文件中唯一。无锚点资源按整文件资源处理。
5. 对任务和资源注册数据分别建立依赖图，检查引用存在性及环路。
6. 阅读资源提取器及资源测试中的边界、嵌套、模板、条件装配和负向测试。
7. 复核AUD-D4-001—AUD-D4-018在当前集成分支的状态和对应证据。

注意：上述为当前源码、注册数据和测试断言的静态审查；没有把未执行的测试或模型行为写成通过。

## 3. P0—P14入口、任务和锚点定位

### 3.1 纵向阶段入口

`workflow-anchors.md` 的阶段映射覆盖P0—P14共15个阶段；总控技能的阶段路由表与之对应。当前17个技能入口文件包括：

- 原著与故事开发：`original-work-research`、`story-mining`、`drama-adaptation-development`；
- 剧本开发：`ai-screenplay-development`；
- 制作阶段：`visual-asset-prompt-design`、`storyboard-development`、`shot-prompt-design`、`audio-editing-design`、`ai-production-prompt-development`；
- P11横向专业包：`acting-performance-design`、`cinematography-design`、`scene-blocking-design`、`editing-and-transition-design`、`realistic-combat-design`、`martial-combat-design`、`fantasy-combat-design`；
- 总控：`ancient-text-to-drama`。

P0—P14纵向任务范围与入口由workflow表维护；测试 `test_workflow_and_controller_match_independent_routes` 对15个阶段、总控路由和专项入口进行交叉断言；`test_every_declared_task_anchor_exists_once_in_its_skill` 对workflow声明的纵向任务锚点逐项检查唯一性和所属技能。

P1—P9任务锚点在对应技能文件内；P0及P10—P14生产任务另由机械任务注册表维护。P11的21项横向任务拥有独立完整ID，不混入P11纵向T01—T05任务链。

### 3.2 P11横向入口和模块

七个专业入口分别是ACT、CAM、BLOCK、EDIT、REAL、MARTIAL、FANTASY，每包均有T01设计、T02诊改、T03审查任务。

当前注册的P11横向模块锚点共45个：

| 专业包 | 模块数 | 锚点范围 |
|---|---:|---|
| ACT | 6 | N2D-P11-ACT-M01—M06 |
| CAM | 7 | N2D-P11-CAM-M01—M07 |
| BLOCK | 7 | N2D-P11-BLOCK-M01—M07 |
| EDIT | 6 | N2D-P11-EDIT-M01—M06 |
| REAL | 6 | N2D-P11-REAL-M01—M06 |
| MARTIAL | 6 | N2D-P11-MARTIAL-M01—M06 |
| FANTASY | 7 | N2D-P11-FANTASY-M01—M07 |

P11纵向保留M01、M07、M08、M09；旧M02—M06已退役，不作为当前有效模块重新注册。P10、P12、P13、P14分别有10、8、4、5个当前模块锚点。上述纵向模块31个，连同P11横向45个，共76个当前有效专业模块锚点；均可在注册资源中定位，注册锚点唯一。

证据：
- `tests/test_skill_routing_consistency.py`：`test_p11_horizontal_professional_entries_are_distinct_and_complete`、`test_p11_horizontal_task_ids_are_full_unique_and_match_their_skill`、`test_p11_horizontal_module_anchors_are_unique_and_owned_by_their_package`、`test_every_module_anchor_in_horizontal_index_resolves`。
- `tests/test_module_reference_policy.py`：任务/模块完整ID格式及注册模块锚点唯一性检查。
- `tests/test_n2d_resources.py`：七包任务独立性、模块完整提取和无效锚点/依赖拒绝测试。

## 4. 资源注册、路径和依赖

### 4.1 注册覆盖

当前 `resource-registry.json` 有185项资源记录，涉及91个唯一文件路径。逐路径检查结果：

- 91个路径均存在于当前仓库树；
- 176项带锚点资源的锚点均存在且唯一；
- 其余9项为整文件资源，不要求额外锚点；
- 未发现重复资源ID或重复注册锚点；
- 多个资源ID共用同一Markdown文件时，分别使用独立锚点或整文件资源身份；路径复用本身不视为重复定义。

任务注册表共50项。逐项收集required_resources和conditional_resources后，没有引用未注册资源。任务依赖图28条依赖边，未发现缺失依赖或循环。资源注册表141条资源依赖边，未发现缺失依赖或循环。

按全部任务资源入口递归展开资源依赖后，180项资源可从任务资源根到达。另有5项阶段入口资源（P0、P10、P12、P13、P14入口锚点）不作为任务资源根；它们是独立入口定位资源，可通过资源解析接口直接读取，不据此判定为孤立专业模块。

### 4.2 任务和资源装配的实际代码路径

`scripts/n2d_resources.py` 的主要职责：

- `index()`：读取注册表，检查schema版本、条目结构及ID唯一性；
- `extract()`：忽略代码围栏内的伪锚点，检查正式锚点唯一性，按标题层级及下一有效锚点截取内容；
- `_read_resource()`：按注册路径读取文件，并按资源定义执行锚点截取；
- `dependency_order()`：递归展开依赖，拒绝缺失资源和循环依赖；
- `resource()`：读取指定资源及其递归依赖；
- `task()`：检查任务上下文选择，解析条件资源，展开所选资源依赖并返回装配内容。

`task()` 返回的 `dependency_order` 是任务前置顺序；它不会自动把前置任务的required/conditional资源合并进当前任务。这与AUD-D4-005、AUD-D4-010的历史问题边界一致。当前workflow-anchors明确要求调用者核对前置成果状态、读取目标技能完整任务及装配说明，并通过任务定义和资源注册解析本次实际需要的资源。不能把依赖顺序解释为每次重跑所有前置任务，也不能把前置任务资源自动视为已加载。

## 5. 锚点提取、嵌套资源与模板

### 5.1 提取边界

当前提取器支持：

- 锚点位于标题之前或标题之后的两种布局；
- 代码围栏中的锚点不参与定位；
- 缺失或重复锚点直接拒绝；
- 纵向任务/模块、P11横向任务/模块之间互相形成边界；
- `include_nested_anchors=true` 时保留模块内声明的模板和子章节；
- `include_nested_anchors=false` 时在下一个有效锚点处停止，避免把相邻资源并入当前资源。

`tests/test_n2d_resources.py` 中相关测试包括：

- `test_heading_before_anchor`
- `test_anchor_before_heading`
- `test_anchor_before_child_heading_stops_at_next_anchor`
- `test_fenced_anchor`
- `test_missing_and_duplicate`
- `test_nested_module_anchors_are_included_only_when_declared`
- `test_horizontal_package_module_boundaries`
- `test_horizontal_package_task_boundaries`
- `test_adjacent_horizontal_packages_stop_at_next_package`
- `test_horizontal_and_vertical_anchors_bound_each_other`
- `test_fenced_horizontal_anchor_is_not_a_boundary`
- `test_non_nested_horizontal_extraction_stops_at_nested_anchor`

### 5.2 模板及嵌套资源

| 阶段 | 当前模板/资源入口 | 交叉证据 |
|---|---|---|
| P10 | CHAR-4、CHAR-8、GROUP-3、SCENE-MASTER、SCENE-5、PROP-1、PROP-4、WHITE-EMPTY、WHITE-BLOCK | `test_p10_prompt_examples.py`、`test_p10_resources.py`、`test_n2d_templates.py` |
| P11 | BEAT、SPACE、SHOT、STATE、PANEL、ACTION、VFX及各专业模板 | `test_registered_p11_templates_are_extracted_and_reachable_from_consumers`、`test_p11_p12_nested_templates_are_loaded_with_their_parent_modules` |
| P12 | MODEL、SEGMENT、WIRING、VIDEO-7、BOUNDARY、SOUND及M08审查子锚点 | `test_registered_p11_p12_modules_include_their_internal_templates`、`test_p12_delivery_always_reads_unique_seven_section_template` |
| P13 | 声音基准、配音、音效/音乐、剪辑与声桥的专业资源及模板 | `test_n2d_audio.py`、`test_n2d_sound_records.py` |
| P14 | 五项P14专业模块、package输入/输出契约及引用展开 | `test_n2d_package.py`、`test_p14_delivery_module_contains_source_and_execution_contract` |

P11 ACTION模板由共享动作构思/负载资源维护；VFX模板由FANTASY模板/审查资源维护。两个模板均有唯一正本。FANTASY-M07与VFX模板按独立锚点提取，模板不会泄漏进M07正文；测试覆盖模板依赖和条件触发。

P12-M05是唯一七段式视频正文模板；P12-M08维护质量审查规则。P14-T04实际装配P14-M04、P12-M08、P12-M05和P12-M01，符合P14终审复用P12事实源的现行契约。P14-T05装配P14-M05；package CLI的输入来源、适用条件和PARTIAL/ERROR边界由既有技能与package测试维护。

### 5.3 风格库

当前P10风格库包含74个卡片JSON文件，`catalog.json`登记74个卡片ID；卡片ID与文件名对应，ID缺号不代表索引丢失。另有Schema、fit-rules、选型说明及专业转译说明。

`.agents/skills/visual-asset-prompt-design/scripts/style_library.py`负责卡片schema校验、卡片身份与锚点唯一性、媒介/分支合法性、目录派生、catalog漂移检查、list/search/filter/get/recommend/extract。任务装配通过style-fit和style-translation资源接入专业说明；卡片库由风格库工具按实际任务读取，不要求把74张卡片逐一塞进所有任务上下文。

相关测试包括 `test_baseline`、`test_complete_eleven_slot_contract_and_media_index`、`test_extension_and_invalid_cards`、`test_catalog_drift_and_rebuild`、`test_query_interfaces`、`test_recommend`、`test_full_card_specific_reference_roles`、`test_phase_extract` 及 `tests/test_n2d_style_task_assembly.py` 的共享资源装配测试。

## 6. 条件装配复核

当前任务定义与技能正文的关键条件关系如下：

| 任务 | 装配契约 | 当前证据 |
|---|---|---|
| P10-T03/T05 | CHAR-8必须给出identity_master_state=existing或planned；planned同时装配CHAR-4身份母版；人物衍生变化按条件装配M10 | `test_detail_board_requires_identity_master`、`test_state_variant_and_identity_master_assembly`、`test_c_resource_assembly` |
| P10-T04 | 场景、道具、静态VFX、复杂空间和连续性模块按对象/条件装配，不将M04/M05/M06/M08全部无条件加载 | `test_scene_prop_resource_condition_combinations`、`test_group_module_and_task_boundaries` |
| P11-T02 | 纵向协调任务装配BLOCK-T01、ACT-T01及M07；复杂空间另装配P10-M08和白模模板 | `test_p11_t02_and_t03_assemble_only_new_specialist_routes` |
| P11-T03 | CAM-T01必需；REAL、MARTIAL、FANTASY分别由独立布尔条件触发，允许混合机制同时成立 | 同上及 `test_p11_controller_routes_all_intents_to_registered_sources` |
| P11横向任务 | 七包任务独立注册，按本包上下文条件装配专业模块及共享资源，不增加纵向P11前置依赖 | `test_act_conditional_resources_have_trigger_and_nontrigger_paths`、`test_cam_conditional_resources_have_trigger_and_nontrigger_paths`及BLOCK/EDIT/REAL/MARTIAL/FANTASY对应测试 |
| P12-T01—T05 | 使用resolve_model_adapter解析模型能力；按任务装配M01—M08及预演、七段式、连续性、声音资源 | `test_model_capability_resolution`、`test_p12_p13_p14_task_and_module_registration`、P12资源测试 |
| P13-T03/T04 | 音乐任务必须明确选择；T04的segment_audio/music_cue分别决定是否装配P12-M07/P13-M03 | `test_p13_music_subtasks_require_explicit_decisions`、`test_p13_editing_cross_stage_resources_fail_closed` |
| P14-T04/T05 | T04装配P14终审模块及P12唯一质量/正文/适配依据；T05装配交付package专业模块 | `test_p14_quality_review_reuses_p12_single_source`、`test_n2d_package.py` |

上述为源码和测试断言核对，不代表本批实际执行了这些测试。Seedance/HappyWan能力数值的专业依据属于D5及既有AUD-D5-005/AUD-D7-029范围，本批不复核、不修改，也不把它们纳入D4通过结论。

## 7. 历史D4问题复核

依据当前问题登记及当前源文件，状态如下：

| 问题ID | 当前登记状态 | 本批复核结论 |
|---|---|---|
| AUD-D4-001 | resolved | P10-M10已注册，人物衍生任务有条件装配入口 |
| AUD-D4-002 | resolved | P9-T01—T08在专项技能中可定位；纵向任务锚点由workflow映射测试核对 |
| AUD-D4-003 | resolved | P12任务通过resolve_model_adapter解析模型能力；不再按旧厂商专属资源ID要求无条件加载 |
| AUD-D4-004 | resolved | P11-T02 required_resources包含M07状态模板 |
| AUD-D4-005 | resolved | 任务前置顺序与当前任务资源装配分开；workflow明确调用者需验证前置成果及读取实际资源 |
| AUD-D4-006 | resolved | P13-T04按segment_audio/music_cue条件加载P12-M07/P13-M03；不无条件加载所有跨阶段模块 |
| AUD-D4-007 | resolved | P6-T01—T04在总控技能中有正式任务锚点 |
| AUD-D4-008 | not_an_issue | 现有RT-13与条件模块规则一致，历史误读已纠正 |
| AUD-D4-009 | not_an_issue | 旧P1-T07核验器不属于新版项目执行入口 |
| AUD-D4-010 | resolved | 任务dependency_order不等同于每次重跑；调用者依据项目状态验证前置成果并加载本次所需资源 |
| AUD-D4-011 | not_an_issue | 旧布局核验器任务常量不属于当前验收依据 |
| AUD-D4-012 | resolved | P10-T04按场景/道具/VFX/空间对象条件装配资源 |
| AUD-D4-013 | resolved | CHAR-8有身份母版状态门禁；planned路径装配CHAR-4 |
| AUD-D4-014 | not_an_issue | 旧布局核验器P9任务范围不属于新版执行入口 |
| AUD-D4-015 | resolved | P14-T04装配P12-M05、M08及M01适配依据 |
| AUD-D4-016 | confirmed | 当前仍存在：`scripts/n2d_validation.py`保留旧Validator；`tests/test_n2d_validation.py`仍导入并测试该实现，GitHub Actions使用unittest discover执行整个tests目录。本批不退役旧实现、不改测试，沿用既有问题ID追踪 |
| AUD-D4-017 | resolved | 根README、scripts/README及phase-validation-spec已清理旧包装器入口说明 |
| AUD-D4-018 | resolved | P14-T05与package CLI、源稿/交付清单和编译状态已有衔接说明及package测试 |

AUD-D4-016是本批确认仍未关闭的既有问题，不是本批新发现。它属于旧Validator/旧项目测试从当前活动源码及CI测试集合退役的独立整改范围，不能通过本批D4报告或文档变更宣称已解决。

## 8. 未验证边界与后续关注

1. **测试未执行。** 本批使用GitHub文件/提交接口进行源码和测试断言审查，没有可用的本地仓库执行环境，因此未运行 `python -m unittest discover -s tests -v`、`validate_skills.py` 或style-library validate。报告列出的测试均为当前源码中存在的测试，不是本批运行结果。
2. **CI不会由本批文档路径触发。** `.github/workflows/validate.yml` 的push/PR路径仅包括技能、脚本、测试、工作流和根README；`docs/audits/**`不在触发路径内。本批不修改无关测试文件或工作流来人为触发CI。
3. **P11纵向到横向专业任务的二级装配。** P11-T02/T03的任务资源包含专业任务锚点；`task()`只装配当前任务的直接required/conditional资源，不自动递归执行被引用专业任务的任务装配。workflow-anchors已要求调用者读取目标技能完整任务及装配说明并解析其资源。现有集成测试验证了专业任务交接锚点，但未执行真实模型多轮调用来验证二级任务装配是否总能按协议发生。本批将其记录为模型执行/测试有效性边界，不据此认定当前资源注册断链；可在D7真实调用契约审查中复核。
4. **模型和媒体未验证。** 没有执行真实模型盲测、作品项目端到端运行、图片/视频/音频生成或艺术质量验收。资源能定位、加载不等于模型一定正确执行专业判断。
5. **D5/D6/D7不在本批范围。** 未复核模型容量数值的专业正确性、全部专业规则语义冲突或全部测试断言有效性；对应问题继续由既有D5/D7批次处理。

## 9. 最终结论

本批D4静态审查交付完成：

- P0—P14纵向入口和任务锚点有正式映射；
- 七个P11横向专业包的21项任务及45个模块锚点有独立注册；
- 185项资源的路径、锚点、任务引用和资源依赖完成静态核对；
- 模板、嵌套锚点、条件装配、风格库、P12适配能力解析和P14交付入口有对应源码及测试断言；
- 历史D4问题逐项复核，AUD-D4-016继续confirmed；
- 未发现新的已确认D4问题，未修改技能行为、注册表、模板、脚本、测试或作品。

**验收状态：D4审查报告完成；静态证据闭合；测试/CI及真实模型行为未执行，不宣称运行时验收通过。**
