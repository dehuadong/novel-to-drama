# I11-10：P10视觉资产任务与资源装配测试断言语义审查（D7）

- 审查批次：I11-10 / Issue #471
- 审查维度：D7（并追踪D4/D5既有整改契约）
- 审查基线：`73eb68b6de514d85308839ce3362336a024ae2e9`（I11-09 / PR #470）
- 审查分支：`audit/i11-10-p10-visual-asset-tests`
- 集成目标：`implementation/p11-specialist-integration`
- 报告状态：`reviewed_static_partial`
- 方法：测试函数/关键断言、当前P10技能与模块、任务定义、资源注册、模板、提示词fixture及历史审查结论静态交叉核对。
- 本批不修改技能、任务定义、资源注册、模板、脚本、测试、fixture或作品。

## 1. 结论摘要

P10关键契约已有多层测试保护，尤其是四格身份母版/八格细节板关系、CHAR-8身份引用、planned素材状态、母版引用的项目记录解析、风格转译证据及差异提示词完整性。历史AUD-D4-013、AUD-D7-004、AUD-D7-003、AUD-D7-009、AUD-D7-013、AUD-D7-023均已按当前测试/装配证据复核，保持既有resolved结论；没有将旧问题重复登记。

本批发现两项新的测试覆盖缺口：

1. **AUD-D7-038（confirmed / S2）**：P10-T03的`group_board=true`正向资源装配分支没有对应断言。当前测试验证了T03普通人物板并排除群像模板，却没有验证T03在需要群像板时同时装配群像模板与M06。
2. **AUD-D7-039（confirmed / S2）**：P10-T05提示词验收任务的部分条件资源分支缺少正反向覆盖，包括`complex_space`、`continuity_review`、`appearance_variant`、`derivative_variants`，以及T05独立的`scene_design`/`prop_design`触发。T03/T04对其中若干相同模块有测试，不等于T05自身声明的验收任务条件已被验证。

两项均为验收盲区，不表示当前装配实现已被证明错误。建议后续在独立整改批次补充任务级条件正反例，不在本审查批次修改执行行为。

## 2. 审查依据与范围

已完整读取：
- `AGENTS.md`：技能开发/作品创作分流、独立Issue/PR、用户确认、审查与整改分离规则。
- `docs/standards/skill-system-comprehensive-audit-framework.md`：D7测试有效性要求及问题证据标准。
- `docs/implementation/p11-combat-specialist-skills-design.md`：已确认的P11八包实施设计及七维验收矩阵。
- I11-09报告及问题总登记表。
- P10正式入口 `.agents/skills/visual-asset-prompt-design/SKILL.md`，重点N2D-P10-T03/T04/T05及任务前资源完整读取、风格转译、机械装配纪律。
- P10专业资源：N2D-P10-M02/M03/M04/M05/M06/M07/M08/M09/M10、N2D-STYLE-TRANSLATE及模板正文。
- P10任务定义、资源注册、测试源码及合成提示词fixture。
- G01 D7 01/02历史审查结论及AUD-D4/AUD-D7相关登记。

### 2.1 纳入测试函数清单

| 文件 | 纳入函数 | 数量 | 本批处理 |
|---|---|---:|---|
| `tests/test_n2d_resources.py` | `test_p10_actual_resource_selection`、`test_p10_missing_decisions_block_assembly`、`test_scene_prop_resource_condition_combinations`、`test_design_objects_without_fixed_templates`、`test_state_variant_and_identity_master_assembly` | 5 | 逐项审查P10任务资源选择与条件分支 |
| `tests/test_p10_resources.py` | `test_registered_resources`、`test_review_resource_routes`、`test_board_selection`、`test_detail_board_requires_identity_master`、`test_scene_selection`、`test_style_cli`、`test_style_cli_status_contract`、`test_group_module_and_task_boundaries`、`test_style_public_query_operations` | 9 | 全部审查；区分资源完整性、P10路由、风格CLI与非P10断言 |
| `tests/test_p10_prompt_examples.py` | `test_all_nine_templates_have_independent_examples`、`test_static_vfx_and_same_category_character_examples`、`test_scene_shared_facts`、`test_shared_geometry_and_prop_dimensions`、`test_template_specific_details` | 5 | 全部审查提示词fixture及模板样例 |
| `tests/test_n2d_templates.py` | `test_style_translation_evidence_and_media_decisions`、`test_style_reference_roles_and_conditional_exclusions`、`test_static_vfx_independent_style_translation`、`test_reject_orphan_style_evidence_and_conflicting_vfx_modes`、`test_scene_planned_reference_and_geometry`、`test_white_model_rejects_final_style_candidates`、`test_prop_derivative_professional_fields`、`test_scene_derivative_professional_fields`、`test_independent_professional_style_execution`、`test_continuous_scene_asset_identity_boundaries`、`test_character_derivative_professional_fields`、`test_character_medium_and_identity`、`test_master_and_prop_professional_examples`、`test_shared_style_to_independent_prompt` | 14 | 审查P10模板编译、风格转译、资产身份与差异提示词断言 |
| `tests/test_prompt_references.py` | `test_planned_reference`、`test_no_reference`、`test_unified_image_cli_reuses_all_locked_templates`、`test_unified_image_planned_reference_contract`、`test_detail_board_identity_master_contract`、`test_detail_board_resolves_project_master`、`test_derivative_prop_back_view_control`、`test_derivative_master_record_contract` | 8 | 全部审查图外引用、CHAR-8身份母版和项目记录依赖 |
| `tests/test_style_library.py` | `test_full_card_specific_reference_roles` | 1 | 审查风格卡reference_roles、案例与P10/P11/P12阶段提取边界 |
| `tests/test_module_reference_policy.py` | `test_research_and_skill_docs_use_full_phase_qualified_anchors`、`test_registered_module_anchor_definitions_are_unique` | 2 | 仅审查P10锚点/注册唯一性；其他任务ID格式及P11横向包断言不纳入 |
| **合计** |  | **44** | 其中部分测试已在G01 D7-02审查；本批按当前集成分支复核，不重复扩大历史范围 |

### 2.2 明确排除

- `tests/test_n2d_resources.py`其余P0—P9、P11—P14测试函数：与本批P10契约无直接关系。
- `tests/test_n2d_storyboard.py`及P11七个专业包测试：后续P11批次审查。
- `tests/test_module_reference_policy.py`中通用任务ID格式、工作流任务范围等不直接验证P10资源/锚点的函数。
- 其他通用项目状态、P12视频、P13声音、P14交付测试：除非其断言直接依赖本批P10接口，否则不纳入。
- 风格库74张卡的逐卡专业语义评估、真实模型盲测、生图结果/画质验收：不属于这些自动化测试能够证明的范围。

## 3. 关键规则追踪与测试判断

### 3.1 四格身份母版与八格补充细节板

| 当前契约 | 规则来源 | 测试证据 | 判断 |
|---|---|---|---|
| 四格CHAR-4是人物身份母版基础；八格CHAR-8只在细节需求下追加，不是互斥替代选项 | P10 SKILL、M02、M03、N2D-STYLE-TRANSLATE | `test_board_selection`、`test_p10_actual_resource_selection`、`test_character_medium_and_identity` | 一次图像目标选择一个版式，不等于项目层四格/八格互斥；历史误判已纠正 |
| CHAR-8须声明identity_master_state=existing/planned；planned需同时装配CHAR-4 | P10-T03/T05、task-definitions.json | `test_detail_board_requires_identity_master`、`test_state_variant_and_identity_master_assembly`、`test_p10_actual_resource_selection` | 正反向资源装配有覆盖 |
| CHAR-8编译必须恰有一条同identity_id的CHAR-4母版引用；身份或模板错误拒绝 | M07及统一图像编译契约 | `test_detail_board_identity_master_contract` | 覆盖无引用、错身份、错模板、重复母版，以及planned/available |
| 项目上下文须解析母版记录及来源；跨工作线共享需双方授权 | M07项目Ref契约 | `test_detail_board_resolves_project_master` | 覆盖正确记录、记录身份/模板错配、工作线错配及共享授权正反例 |
| 计划素材不等于实际挂载或媒体已生成 | M07 | `test_unified_image_cli_reuses_all_locked_templates`、`test_unified_image_planned_reference_contract`、`test_all_nine_templates_have_independent_examples` | 保留planned、NOT_APPLICABLE、NEEDS_REVIEW等状态，不将编译通过解释为媒体就绪 |

**历史问题复核：** AUD-D4-013原先指出CHAR-8缺少四格母版前置保障；当前任务装配与图像编译层已有existing/planned、引用匹配和项目记录检查。AUD-D7-004原先将单次模板编译只选择一种版式误读为四格/八格互斥，历史报告已更正该判断。当前未发现上述问题回归，两个问题保持既有resolved状态。

### 3.2 人物、场景、道具、群像、静态特效及状态资源

| 条件/对象 | 当前任务契约 | 测试证据 | 判断 |
|---|---|---|---|
| T03普通人物板 | CHAR-4/CHAR-8按选择装配；非群像时不装配GROUP-3 | `test_p10_actual_resource_selection`、`test_board_selection` | 普通人物板正向路径及群像模板排除有覆盖 |
| T03群像板 | group_board=true应装配GROUP-3及M06 | 当前T03测试只以group_board=false运行人物板用例；T05的group_board=true测试不能替代T03自身任务定义的正向路径 | **覆盖缺口，见AUD-D7-038** |
| T04场景/道具/静态特效 | M04、M05、M06按对象与条件装配；复杂空间调用M08 | `test_scene_prop_resource_condition_combinations`（8个条件全组合）、`test_design_objects_without_fixed_templates`、`test_p10_actual_resource_selection` | 核心对象正反路径覆盖；场景/道具不相关模块的排除与M08复杂空间条件有直接断言 |
| T04状态与衍生变化 | state_variant/continuity_review触发M06；derivative_variants触发M10 | `test_state_variant_and_identity_master_assembly`、`test_p10_actual_resource_selection` | 覆盖T04状态及衍生资源条件 |
| T05提示词验收对象 | 按character/group/scene/prop/static_vfx/white/complex_space/variant条件读取对应方法 | `test_p10_actual_resource_selection`、`test_review_resource_routes`、`test_state_variant_and_identity_master_assembly` | 基础人物/场景/道具/白模/静态特效、state_variant已覆盖；部分可选条件缺少T05任务级正反例 |
| T05复杂空间、连续性、变体专业资源 | complex_space→M04+M08；continuity_review→M06；appearance_variant/derivative_variants→M10；scene_design/prop_design分别触发M04/M05 | 当前测试没有以T05作为被测任务，对这些条件逐一断言触发和未触发结果 | **覆盖缺口，见AUD-D7-039** |

### 3.3 风格转译、模板与实际投喂正文

| 契约 | 测试证据 | 判断 |
|---|---|---|
| 风格卡候选必须对应真实卡槽/版本；转译正文须出现在prompt，reason留在图外 | `test_style_translation_evidence_and_media_decisions`、`test_style_reference_roles_and_conditional_exclusions`、`test_independent_professional_style_execution` | 编译证据链有正向及负向覆盖 |
| 不同资产类型按专业方法转译；静态特效只表达单一静态可见状态 | `test_static_vfx_independent_style_translation`、`test_reject_orphan_style_evidence_and_conflicting_vfx_modes`、`test_independent_professional_style_execution` | 有人物/场景/道具/静态VFX合成案例及错误模式拒绝 |
| 白模不继承最终风格材质/光效 | `test_white_model_rejects_final_style_candidates` | 对imaging/materials/tone/color/vfx候选设置负例 |
| 母版衍生提示词只写具体差异与必要保持项，不把管理ID、模板变量和引用ID放入prompt | 人物/场景/道具derivative测试、`test_unified_image_planned_reference_contract` | 结构与正文边界有覆盖 |
| 场景空间事实、道具尺寸、白模几何、视角与道具背面替换 | `test_scene_shared_facts`、`test_shared_geometry_and_prop_dimensions`、`test_scene_planned_reference_and_geometry`、`test_derivative_prop_back_view_control` | 有固定事实及模板变量正向/负向断言 |
| 风格卡reference_roles具体语义 | `test_full_card_specific_reference_roles` | 对14张指定卡及P10/P11/P12提取一致性有检查；不代表74张卡逐卡专业转译已审查 |

**重要边界：** `test_shared_style_to_independent_prompt`曾以风格卡01为例并由测试代码手工填写CHAR-4变量；历史AUD-D7-023已指出其单独覆盖不足。当前另有`p10_style_translation_execution.json`与`test_independent_professional_style_execution`，以四类合成资产及正反断言补充了该缺口。AUD-D7-023保持resolved，但本结论只覆盖现有合成案例，不扩张为真实项目生图验证或74张风格卡逐卡验收。

## 4. 新增问题

### AUD-D7-038 — P10-T03群像板正向资源装配缺少测试

- 维度：D7
- 状态：confirmed
- 严重度：S2
- 证据：
  - `task-definitions.json` 中 `N2D-P10-T03` 声明 `group_board=true` 时同时装配 `n2d-p10-tpl-group-3` 与 `n2d-p10-m06`。
  - P10-T03正文规定三人及以上、需要统一站位/身份关系表达时调用GROUP-3及M06。
  - `tests/test_n2d_resources.py::test_p10_actual_resource_selection` 的T03人物板样例明确使用 `group_board=False`，只断言普通人物板不装载群像模板。
  - `tests/test_p10_resources.py::test_board_selection` 同样只以 `group_board=False` 验证T03。
  - T05的group_board=true样例虽验证了相同资源条件，但T05与T03是独立任务定义，不能代替T03路由正向回归。
- 差异：T03群像分支缺少正向断言，无法防止未来条件键、资源ID或任务定义修改导致T03群像任务漏装GROUP-3/M06。
- 影响：P10人物资产提取阶段可能进入群像板设计却没有装配群像专业方法和模板；现有T05后续验收可能发现，但不能替代设计入口的正确装配。
- 建议整改边界：在独立整改批次为T03增加group_board=true正向用例，断言GROUP-3与M06均装载；同时验证group_board=false不装载两者。无需改变专业规则或T05任务。
- 置信度：高（任务定义、技能正文与测试调用上下文直接对应）。

### AUD-D7-039 — P10-T05若干条件资源分支缺少任务级正反向测试

- 维度：D7
- 状态：confirmed
- 严重度：S2
- 证据：
  - `N2D-P10-T05` 在`task-definitions.json`独立声明`complex_space`、`continuity_review`、`appearance_variant`、`derivative_variants`、`scene_design`、`prop_design`等条件资源。
  - 对应预期分别涉及M04/M08、M06、M10、M10、M04、M05。
  - 当前`test_p10_actual_resource_selection`主要以T05验证人物板、场景/道具模板、静态VFX和GROUP-3等基础条件；`test_state_variant_and_identity_master_assembly`覆盖T05的state_variant，但没有逐项覆盖上述条件。
  - T03/T04对相同资源ID的测试只能证明那些任务自身的装配，不能证明T05独立条件分支没有遗漏或反向加载。
- 差异：T05存在独立声明的可选条件，但缺少每个条件true/false成对断言；尤其M10的两种衍生变体触发、复杂空间M04+M08组合、连续性M06，以及场景/道具设计方法分流均未在T05上直接保护。
- 影响：提示词验收可能漏读所需专业方法，或条件变化后装载了不适用模块；当前T04/T03已有资源不能自动证明T05验收时已按本批对象重新读取。
- 建议整改边界：在独立整改批次为T05补充各条件的true/false资源矩阵，至少逐项断言必需模块出现、条件关闭时模块不出现，并覆盖complex_space的M04+M08组合。避免复制T04整套测试；只验证T05自身任务定义。
- 置信度：高（T05条件声明与现有测试用例清单可直接核对）。

## 5. 历史问题复核

| 问题ID | 历史结论 | 本批复核 |
|---|---|---|
| AUD-D4-013 | resolved | CHAR-8任务前置与编译器项目母版解析已有覆盖；未发现回归 |
| AUD-D7-004 | resolved | 原“互斥断言”判断已更正；当前单次模板选择不构成四格/八格互斥 |
| AUD-D7-003 | resolved | 通用锚点注册扫描已包含P10-M10；当前注册表有M10条目 |
| AUD-D7-009 | resolved | 本批不重复跨阶段路由检查；当前任务/资源注册链可追踪 |
| AUD-D7-013 | resolved | T04场景/道具条件组合测试已覆盖M04/M05/M08及无关模块不装载 |
| AUD-D7-023 | resolved | 独立专业风格转译合成fixture和四类资产编译测试已补充；未扩大为逐卡/真实生图验证 |
| AUD-D7-035/036/037 | confirmed / S2 | 属于I11-09 P5—P9范围，本批未复核、不改变状态 |
| AUD-D7-002 | needs_research / S1 | 本批完成P10限定测试集合审查，不代表全部测试函数/断言完成 |

## 6. 覆盖边界与未执行项

- 完成：P10技能、任务定义、资源注册、M02—M10专业方法、模板库、风格转译协议、44个纳入测试函数及相关合成fixture的静态语义对照。
- 完成：对CHAR-8母版前置、planned素材、风格证据、差异提示词、场景几何、道具尺寸及条件装配的正反例覆盖核对。
- 未执行：Python测试运行、CLI任务装配实跑、项目辅助核验、CI。
- 未执行：真实模型盲测、真实图像生成、真实参考图挂载、人物一致性/空间一致性/材质效果验收。
- 未执行：74张风格卡逐卡专业语义审查。
- 本批只做静态审查；不能宣称测试通过、CI通过、模型正确路由或真实图像质量通过。
- 报告状态保持`reviewed_static_partial`。
- `AUD-D7-002`继续`needs_research/S1`，后续尚有P11、P12—P14及其他剩余活动测试/断言需要按批次审查。

**本批结论：** P10四格/八格身份母版与引用契约、核心风格转译和差异提示词边界已有测试保护；新增AUD-D7-038和AUD-D7-039两项S2覆盖缺口。仅记录证据和建议整改边界，不修改执行行为。
