# I11-20：D7全局测试断言覆盖收敛、历史问题状态复核与AUD-D7-002闭环审查

> **当前有效决定（2026-12-14，Issue #513）：** 用户明确确认 Seedance 2.5 文本字符上限为15000；不得关联无关平台参数。下文是历史审查时的记录/判断，关于撤销该上限或认定该值未确认的建议已被此决定取代；当前能力配置与回归以 #513 的验收为准。


- 子Issue：[#491](https://github.com/dehuadong/novel-to-drama/issues/491)
- 父工单：[#244](https://github.com/dehuadong/novel-to-drama/issues/244)
- 审查基线：`81fb11e53b0cfe1906e2a9e9f703a02c279f0926`（I11-19 / PR #490合并提交）
- 审查分支：`audit/i11-20-d7-global-coverage-review`
- 目标集成分支：`implementation/p11-specialist-integration`
- 审查维度：D7（测试有效性）
- 报告状态：`reviewed_static_partial`
- 执行方式：基线树盘点、测试源码/断言、CI发现规则、fixture及历史报告静态交叉核对
- 本批没有运行Python测试、CLI、CI或真实项目/媒体验证；没有修改测试、fixture、实现、技能或CI行为。

## 1. 总体结论

**AUD-D7-002不能关闭，继续保持`needs_research / S1`。**

本批按I11-19合并后的真实仓库树重新盘点，当前存在：

- **35个**`tests/test_*.py`测试文件；
- **479个**静态定义的`test_*`测试方法；
- **5份**测试fixture（4份JSON、1份Markdown）；
- 现行CI工作流通过`python -m unittest discover -s tests -v`发现测试目录下的测试模块；因此这些活动测试文件中的旧Validator测试也会被发现执行；
- 22个测试文件、合计280个测试方法，存在明确的历史逐方法静态审查报告；其余13个文件共199个方法，历史材料仅证明部分函数被审查、盘点或抽样，不能证明整个文件已完成逐方法语义审查。部分文件虽有定向审查，但不得把定向审查计作全文件完成。

以上280/199是按“有无整文件逐方法审查证据”分类的文件级统计，不是断言总量覆盖率；13个部分审查文件中有若干函数已被定向审查，故199不能简单解释为199个完全未读函数。反过来，历史报告中“全文件函数盘点”也不等于每条断言和每个专业规则都已充分覆盖。

### 1.1 重要盘点纠正

AUD-D7-002历史描述中的“31个Python测试文件”已过期。当前基线实际为35个测试文件、479个测试方法。G01-08的5份fixture数量（4 JSON + 1 Markdown）仍与当前树一致。

历史报告G01-11曾记录`test_n2d_resources.py` 25项、`test_n2d_storyboard.py` 19项；后续源码演进后当前分别为86项、17项。I11-11已按当前版本完整审查storyboard 17项；I11-12/I11-17/I11-18/I11-19对resources 86项做全量函数盘点及各自范围的定向审查，不能继续引用G01-11旧计数作为当前状态。G01-12曾记录package 25项，当前为24项，I11-19已逐项审查当前24项。

## 2. 当前测试文件完整清单与审查状态

“全文件逐方法静态审查”仅表示历史报告明确覆盖该文件当前版本的全部方法；不表示本批运行过测试，也不代表测试断言已覆盖所有真实专业行为。

| 测试文件 | 当前方法数 | 历史审查证据与当前状态 |
|---|---:|---|
| `test_ci_scope_policy.py` | 6 | **部分**：I11-09明确列出3项CI边界方法；F04另有隔离/AST检查审查，但没有可证明当前6项均逐方法核对的统一清单。 |
| `test_cross_stage_skill_routing.py` | 22 | **部分**：I11-09列出18项；未在该批明确逐项列出的4项为`test_thirty_three_scenarios_are_present_and_unique`、`test_each_route_resolves_to_a_real_skill_entry_task_and_module`、`test_selected_routes_load_actual_professional_resources`、`test_p14_returns_upstream_design_errors_to_source_skills`。G01-06另有抽样，不能据此认定余项已全量审查。 |
| `test_module_reference_policy.py` | 6 | **部分**：I11-10明确审查2项P10锚点/注册断言；其余任务ID格式、P11横向包断言未纳入该批。 |
| `test_n2d_assets.py` | 4 | **部分/证据不足**：G01-05对资产索引相关测试有范围抽查，未找到当前4项全量逐方法清单。 |
| `test_n2d_audio.py` | 20 | **全量**：G01-12逐项审查20项；I11-18再次审查P13专业范围和Cue证据相关函数。 |
| `test_n2d_build_relations.py` | 9 | **全量**：I11-17逐项审查9项build关系、版本传播和只读affected契约。 |
| `test_n2d_c02_nodes.py` | 5 | **全量**：G01-09逐项核对；AUD-D7-031仍确认planned专属负例没有构造实际计划引用。 |
| `test_n2d_cli.py` | 6 | **部分**：I11-09明确列出3项production/legacy入口断言；G01-05有CLI抽查，未证明其余3项全部完成语义审查。 |
| `test_n2d_configured_validation.py` | 2 | **全量**：I11-08逐项审查2项production独立初始化/核验方法；I11-09再次核对入口边界。 |
| `test_n2d_core.py` | 12 | **全量**：I11-08逐项审查12项配置、路径、剧本revision及源文件保护方法。 |
| `test_n2d_initialization.py` | 8 | **全量**：I11-08逐项审查8项初始化、增量启用、回滚和锁行为。 |
| `test_n2d_integration.py` | 1 | **全量**：I11-17逐项审查合成P10—P14共享索引端到端方法；I11-18/I11-19定向复核P13/P14消费边界。 |
| `test_n2d_p12_integration.py` | 31 | **全量方法盘点/范围审查**：I11-17逐项盘点31项；I11-18只复核P12/P13声音交接，不重复P12内部方法审查。 |
| `test_n2d_package.py` | 24 | **全量**：I11-19对当前24项逐函数静态审查；G01-12的25项属于旧版本计数。AUD-D7-032仍确认。 |
| `test_n2d_preview.py` | 4 | **全量**：G01-09及I11-17逐项审查4项预演方法。 |
| `test_n2d_registration_sharing.py` | 6 | **部分/证据不足**：历史共享/作用域审查覆盖了部分配对、权限及跨线依赖语义，但没有找到当前6项全量逐方法的单一审查清单。 |
| `test_n2d_resource_versions.py` | 1 | **全量**：G01-09核对版本锁/资源pin单项测试。 |
| `test_n2d_resources.py` | 86 | **全量盘点、局部语义审查**：I11-10审查P10相关5项；I11-12盘点全部86项并定向核对P11专业包；I11-17审查P12相关6项；I11-18审查P13相关3项；其他批次按P14消费范围定向核对。不能表述为86项全部完成语义审查。 |
| `test_n2d_scope.py` | 1 | **全量**：I11-08逐项审查唯一方法；其断言仍未覆盖显式跨线共享的完整双方授权组合（AUD-D7-034）。 |
| `test_n2d_sound_records.py` | 10 | **全量**：I11-18逐项审查10项P13记录索引/来源版本测试。 |
| `test_n2d_storyboard.py` | 17 | **全量**：I11-11逐项审查当前17项；G01-11的19项为旧版本计数。AUD-D7-040—044仍确认。 |
| `test_n2d_style_task_assembly.py` | 3 | **部分/证据不足**：G01-06审查了风格库和P10风格任务相关契约，但未找到当前3项全量逐方法清单。 |
| `test_n2d_templates.py` | 21 | **部分**：I11-10明确审查14项P10模板/风格/资产衍生方法；其余7项未由该批全量覆盖。 |
| `test_n2d_validation.py` | 47 | **全量静态审查，但含旧体系活动测试**：G01-07逐段核对测试类/方法；其中约41项仍直接依赖旧`Validator`/旧项目布局，5项`validate_skills`测试及1项锚点引用测试保护现行技能校验能力。旧测试仍由CI发现，见AUD-D7-011/012。 |
| `test_n2d_video.py` | 48 | **全量**：G01-10逐项审查全部48项；AUD-D7-029的错误模型字符边界仍固化在`test_model_text_character_boundary`。 |
| `test_p10_p12_artifact_routing_acceptance.py` | 1 | **未找到独立全量审查证据**：当前只有1项测试，历史报告没有明确逐项审查记录；不得因相邻P10—P12集成测试被审查就自动计入。 |
| `test_p10_prompt_examples.py` | 5 | **全量**：I11-10逐项审查5项样例/fixture测试。 |
| `test_p10_resources.py` | 9 | **全量**：I11-10逐项审查9项资源/路由/风格CLI测试。 |
| `test_p11_specialist_integration.py` | 8 | **全量**：I11-12逐项审查8项P11纵横向集成/兄弟任务隔离测试。 |
| `test_p9_artifact_delivery_routing.py` | 4 | **全量**：I11-09逐项审查4项P9独立入口、底稿/定稿路径和准确script_ref测试。 |
| `test_production_prompt_contract.py` | 11 | **全量方法盘点/范围审查**：I11-17盘点11项并逐项检查P12/P13/P14相关引用契约；I11-18/I11-19复核P13/P14条目。其多数断言是资源引用/文件存在性，不是专业方法行为测试。 |
| `test_prompt_references.py` | 12 | **部分**：I11-10明确审查8项P10引用、CHAR-8母版与项目Ref契约；其余4项未由该批逐项覆盖。 |
| `test_skill_routing_consistency.py` | 17 | **部分**：I11-09明确列出3项路由/锚点/description断言；G01-06有路由与模块索引抽查，未证明其余14项全量审查。 |
| `test_style_library.py` | 9 | **部分**：I11-10审查1项reference_roles与阶段提取；G01-06审查机械索引/检索/推荐接口，未完成全部9项逐方法语义清单，也不等于74张风格卡逐卡专业审查。 |
| `test_suspect_glyph_scan.py` | 3 | **全量**：G01-09对扫描器测试文件逐项核对；AUD-D7-030仍确认缺失/空目录会返回no_hits的风险。 |

### 2.1 文件级审查统计

| 状态 | 文件数 | 方法数 | 解释 |
|---|---:|---:|---|
| 有明确全文件逐方法审查证据 | 22 | 280 | 静态审查，不代表运行 |
| 仅部分审查、盘点或历史证据不足 | 13 | 199 | 其中部分方法有定向审查；不能据此关闭全量审查 |
| 当前总计 | 35 | 479 | 按基线源码的`def test_*`定义计数 |

## 3. Fixture完整核对

G01-08已逐份读取全部fixture；本批重新确认当前树仍为5份：

| Fixture | 当前内容规模 | 主要消费者/用途 | 当前审查判断 |
|---|---:|---|---|
| `cross_stage_skill_routing_cases.json` | 33个路由案例 | `test_cross_stage_skill_routing.py`及路由一致性检查 | fixture案例和预期字段已审查；不证明模型对未见自然语言输入的真实理解。 |
| `p10_asset_matching_examples.json` | 7个合成案例 | P10资产匹配/模板相关测试 | 合成身份、变体、道具和静态VFX案例；不是真实作品事实。 |
| `p10_prompt_examples.json` | 9个模板案例 | `test_p10_prompt_examples.py` | I11-10逐项审查；不代表真实生图效果验收。 |
| `p10_style_translation_execution.json` | 4个合成转译案例 | `test_n2d_templates.py::test_independent_professional_style_execution`等 | I11-10已审查该合成执行路径；不代表74张风格卡逐卡审查。 |
| `p10_t01_execution.md` | 1份合成专业执行记录 | P10-T01执行样例/人工专业演示 | 明确是合成案例，不是CI自动语义判定或真实作品内容。 |

## 4. 历史审查报告与覆盖去重

### 4.1 I11-08—I11-19

- **I11-08**：P0—P4共享基础测试4个文件、23个方法全量静态审查；AUD-D7-033/034新增。
- **I11-09**：P5—P9路由/编辑交付及共享工具的限定函数审查；明确将旧Validator测试与现行技能校验测试分开；AUD-D7-035—037新增。此批未全量审查35文件，也未逐项审查跨阶段路由文件全部22项。
- **I11-10**：P10限定测试集合44项，覆盖resources 5项、P10 resources 9项、prompt examples 5项、templates 14项、prompt references 8项、style library 1项、module reference policy 2项；AUD-D7-038/039新增。
- **I11-11**：当前P11 storyboard 17项全量审查；AUD-D7-040—044新增。
- **I11-12**：ACT/CAM/BLOCK静态审查；resources 86项全量盘点、P11 integration 8项全量审查，其他相关文件41项范围盘点/排除；AUD-D7-045—049新增。
- **I11-13**：EDIT专业方法及授权诊改边界审查；AUD-D7-050—055新增。
- **I11-14**：REAL专业方法及跨包边界审查；AUD-D7-056—061新增。
- **I11-15**：MARTIAL专业方法及机制分流审查；AUD-D7-062—068新增。
- **I11-16**：FANTASY专业方法及世界规则/术法/跨包边界审查；AUD-D7-069—077新增。
- **I11-17**：P12集成31项、preview 4项、prompt contract 11项、build relations 9项、integration 1项完成函数级盘点/范围审查；resources 86项盘点、P12直接相关6项逐项审查；AUD-D7-078/079新增。
- **I11-18**：P13 audio 20项、sound records 10项全量审查；resources 86项盘点、P13专属3项定向审查；AUD-D7-080/081新增。
- **I11-19**：P14 package当前24项逐函数审查；七个指定测试文件221项盘点，其他P14消费/资源/接口测试定向审查；AUD-D7-082—084新增，并确认AUD-D7-032仍未解决。

这些批次之间存在有意的接口复核，不应将同一方法在多个报告中重复累计为多个独立方法。报告所说“函数盘点”“定向审查”“逐方法语义审查”是不同证据等级。

### 4.2 G01第四批01—12

- **01/07**：旧Validator实现、旧CLI及活动测试范围逐段核对；当前`test_n2d_validation.py`仍保留旧Validator活动测试，现行`validate_skills`检查不可随旧测试一并删除。
- **02**：P10模板/风格/母版引用和P11结构测试抽样；不能替代I11-10/I11-11的后续完整范围。
- **03**：Seedance/HappyWan文本容量证据错配，形成AUD-D5-005/AUD-D7-029；容量测试仍存在。
- **04**：P12/P13/P14声画接口抽样；不能视为全量方法审查。
- **05**：新版配置/初始化/CLI/作用域/依赖图抽样；旧Validator退役问题仍保留。
- **06**：路由、模块索引、风格库抽样；真实模型盲测和风格卡逐卡审查不在CI证明范围。
- **07**：旧Validator测试契约完整范围；旧测试与现行技能校验测试应拆分，不得整文件误删。
- **08**：全部5份fixture逐份核对；本批重新确认数量仍为5。
- **09**：C02节点、预演、资源版本、端到端、glyph扫描等5个文件逐项静态核对；AUD-D7-030/031新增。
- **10**：`test_n2d_video.py`全部48项逐方法审查；AUD-D7-029仍未解决。
- **11**：历史版本的resources 25项、storyboard 19项逐方法审查；当前版本计数已由后续批次纠正，不能沿用旧数字。
- **12**：历史版本audio 20项、package 25项逐方法审查；当前package为24项，已由I11-19重新审查。

### 4.3 F04/F05/F06证据边界

F04/F05/F06记录PR #186历史基线的测试质量审查、369项Python测试、53项技能结构检查及最终CI成功。它们是当时对应提交的机械验证证据，不是当前I11-20基线提交的CI结果，也不能替代本轮尚未完成的测试语义审查。当前CI工作流仍以unittest discover发现活动测试，具体行为以当前workflow为准。

## 5. CI发现范围与旧测试活动状态

当前`.github/workflows/validate.yml`在技能、scripts、tests、workflow和README变更时运行：

```bash
python -m unittest discover -s tests -v
python scripts/validate_skills.py --repo . --report-dir "$RUNNER_TEMP/n2d-skill-report"
python .agents/skills/visual-asset-prompt-design/scripts/style_library.py validate
```

因此35个测试文件中的测试方法均属于unittest发现范围；本批没有执行该命令，不能报告本轮测试通过或实际运行数量。

### 5.1 AUD-D7-011 / AUD-D7-012：仍为confirmed

当前`tests/test_n2d_validation.py`共47个测试方法，直接导入`Validator`、`TASKS`和`validate_skills`。按测试类与方法用途静态分类：
- 约41项仍测试旧项目Validator、旧`00-project`布局、旧P0/P1/P2/P4/P5/P10/P11任务/阶段/交付门槛；
- 5项`validate_skills()`方法检查现行技能名称/入口、P11横向技能入口、缺失/重复入口及frontmatter/链接；
- 另1项检查技能锚点引用与重复定义边界。

这41项旧Validator测试仍在活动测试模块，且CI使用全目录unittest discover；AUD-D7-011（S1）和AUD-D7-012（S2）继续confirmed。不能通过删除整个`test_n2d_validation.py`解决；应在后续独立整改中退役旧Validator专属测试和旧实现，同时保留/迁移现行技能校验测试。该问题与D7全量审查完成与否是两个独立状态。

### 5.2 真实项目目录隔离

当前`test_ci_scope_policy.py`使用AST扫描测试源码中的字符串路径字面量，阻止测试硬编码仓库`projects/`目录，并为扫描器自身设置正负例。其局限是无法证明所有动态拼接路径、外部环境路径或运行时导入都不可访问。F04也明确披露AST扫描不是完备沙箱。

本批静态检查未发现有证据表明活动测试读取真实作品目录；但没有运行CI，也没有做系统级文件访问追踪。结论只能是“已有静态隔离政策和字面量检测”，不能宣称实现了完整沙箱隔离。

## 6. D7遗留问题当前状态复核

本批对当前登记及相应测试/实现做静态复核。未看到后续修复提交或新正反例证据的，不擅自关闭问题。

| 问题 | 当前状态 | 本批复核结论 |
|---|---|---|
| AUD-D7-002 | needs_research / S1 | **保持开放**。35文件/479方法中仍有13个文件没有全文件逐方法审查证据；多个文件仅有盘点或定向审查。 |
| AUD-D7-011 | confirmed / S1 | 保持。旧Validator专属测试仍在活动`test_n2d_validation.py`并被CI发现。 |
| AUD-D7-012 | confirmed / S2 | 保持。旧P0/P4/P5/P10/P11阶段/任务/工件门槛仍由旧Validator测试固化。 |
| AUD-D7-029 | confirmed / S1 | 保持。`test_n2d_video.py::test_model_text_character_boundary`仍以15000/25000字符构造强制边界，来源证据不支持把这些值作为Seedance/HappyWan硬限制。 |
| AUD-D7-030 | confirmed / S2 | 保持。`scan_project()`在缺失/空章节目录时得到0文件/0命中并返回`no_hits`；现有测试没有相应缺失目录/空目录负例。 |
| AUD-D7-031 | confirmed / S2 | 保持。`test_planned_reference_not_excluded`的负例只提供conditional node与文字token，没有构造`segment.reference_plan`，不能证明planned状态专属分支被执行。 |
| AUD-D7-032 | confirmed / S2 | 保持。P14 package Cue测试仍把P13 `bgm_cue`载荷放在artifact_id为`p12-segments`的来源记录上，没有独立P13来源正例/错误P12来源拒绝例。 |
| AUD-D7-033 | probable / S2 | 保持probable。当前`validate_configured()`对scope、production_requirements、authorization采用truthiness；非空字符串`"false"`可被视作真值。正式字段类型Schema依据仍需核实，不能在本批提升为confirmed。 |
| AUD-D7-034 | confirmed / S2 | 保持。当前`test_n2d_scope.py`唯一方法只验证shared owner/other/current及未解析依赖；其他注册共享测试覆盖相邻授权契约，但没有替代该函数对双方共享声明组合的完整正反例。 |
| AUD-D7-035—037 | confirmed / S2 | 保持。I11-09指出自然语言直接剧本进入P10、P6选择与授权分离、P5 accepted输入门槛的测试缺口；当前报告没有后续独立修复证据。 |
| AUD-D7-038—039 | confirmed / S2 | 保持。P10-T03群像板正向装配及T05条件资源任务级正反例缺口未见后续整改证据。 |
| AUD-D7-040—044 | confirmed / S2 | 保持。P11相位一对多、shot/beat场次一致、事件反向引用、已知前态缺失from、T04 M08条件装配缺口仍由I11-11追踪。 |
| AUD-D7-045—049 | confirmed / S2 | 保持。ACT/CAM/BLOCK方法级正反例、诊改授权及跨包事实源责任边界缺口。 |
| AUD-D7-050—055 | confirmed / S2 | 保持。EDIT导演切点、镜序节奏、转场、跨段连续性、声桥与T02/T03授权行为测试缺口。 |
| AUD-D7-056—061 | confirmed / S2 | 保持。REAL动作因果、摄影、风格、多人与授权/跨包责任测试缺口。 |
| AUD-D7-062—068 | confirmed / S2 | 保持。MARTIAL机制分流、动作/兵器/摄影/群战、授权诊改和跨包事实源测试缺口。 |
| AUD-D7-069—077 | confirmed / S2 | 保持。FANTASY机制、术法因果、能量、空间/领域/阵法、群战/形态、候选预设、授权闭环及跨包责任测试缺口。 |
| AUD-D7-078—079 | confirmed / S2 | 保持。P12 M08质量等级/状态正反例及T04授权诊改/责任回退/复验闭环缺口。 |
| AUD-D7-080—081 | confirmed / S2 | 保持。P13 Cue证据门槛隔离负例、逐句配音正式剧本定位/原文一致性缺口。 |
| AUD-D7-082—084 | confirmed / S2 | 保持。P14剧本覆盖/连续性、独立执行稿展开/源稿派生、跨专业冲突/事实归属正反例缺口。 |

此外，AUD-D5-005仍是模型容量证据的上游问题；AUD-D4-016与AUD-D7-011/012共同追踪旧Validator/旧CLI退役边界。AUD-D7-017/023/024/025/026/027等历史已解决问题按原登记状态继承；本批没有足够新证据重新打开。

## 7. AUD-D7-002关闭条件判断

**不满足关闭条件。** 当前仍有以下工作未完成：

1. 对13个部分审查/证据不足文件补齐逐方法语义审查：`test_ci_scope_policy.py`、`test_cross_stage_skill_routing.py`、`test_module_reference_policy.py`、`test_n2d_assets.py`、`test_n2d_cli.py`、`test_n2d_registration_sharing.py`、`test_n2d_resources.py`、`test_n2d_style_task_assembly.py`、`test_n2d_templates.py`、`test_p10_p12_artifact_routing_acceptance.py`、`test_prompt_references.py`、`test_skill_routing_consistency.py`、`test_style_library.py`。
2. 对上述部分审查文件中明确未覆盖的方法补齐证据，尤其cross-stage余下4项、module-reference余下4项、templates余下7项、prompt-references余下4项、skill-routing-consistency余下14项、style-library余下8项；其余文件先按源码逐项核实，不能把“历史提及”作为完成依据。
3. 对`test_n2d_resources.py`当前86项逐方法审查或建立足够精确的分域审查矩阵；此前全量函数盘点和跨批次定向审查不能替代剩余函数审查。
4. 核对测试断言与规则事实源之间的反向冲突，特别是仍在CI活动的旧Validator测试、错误模型容量边界、Cue来源身份及状态事件/授权边界。
5. 对所有登记为resolved的历史问题，保留修复提交和当前有效正反例的可追踪证据；不需要重新审查已经有充分证据的专业方法内容。
6. 如后续整改需要确认修复后的运行状态，另行授权运行测试和CI；静态审查本身不伪称运行通过。

建议将剩余工作拆为独立小批：
- I11-21：共享工具/CI/作用域/CLI/注册共享/资产索引测试（D7-002剩余基础设施域）。
- I11-22：P0—P14路由、模块引用、风格任务装配及相关fixture测试补审。
- I11-23：P10模板/引用/风格库剩余方法与74张卡的范围边界核对（仅测试审查，不做逐卡艺术验收）。
- I11-24：`test_n2d_resources.py`剩余86项中未被前序批次逐项审查的函数收敛。
- I11-25：跨文件断言冲突反向审查、历史问题关闭证据核验及D7最终覆盖验收。

上述只是后续拆批建议，不在本批创建或实施其他Issue。AUD-D7-002继续`needs_research / S1`。

## 7.1 部分审查文件的待补方法清单

以下列出历史报告没有提供全文件逐方法审查证据的方法。对于有历史抽样/定向审查的文件，此清单表示“尚不能证明已完成逐方法语义审查”，不是断言这些方法从未被阅读。

- `test_ci_scope_policy.py`：`test_developer_tests_do_not_read_real_project_directories`、`test_project_path_guard_detects_literal_path_variants`、`test_project_phase_policy_explicitly_excludes_ci`（F04对隔离/AST策略有总体审查，但没有当前6项逐方法清单）。
- `test_cross_stage_skill_routing.py`：`test_thirty_three_scenarios_are_present_and_unique`、`test_each_route_resolves_to_a_real_skill_entry_task_and_module`、`test_selected_routes_load_actual_professional_resources`、`test_p14_returns_upstream_design_errors_to_source_skills`。
- `test_module_reference_policy.py`：`test_workflow_anchor_task_ranges_are_fully_qualified`、`test_task_id_formats_distinguish_vertical_and_p11_horizontal_tasks`、`test_registered_task_ids_match_vertical_or_full_p11_horizontal_format`、`test_module_anchor_formats_reject_abbreviated_and_misclassified_ids`。
- `test_n2d_assets.py`：`test_scoped_queries`、`test_unified_reference_identity`、`test_invalid_reference_without_scope`、`test_integrated_professional_input`。
- `test_n2d_cli.py`：`test_task_and_missing_resource`、`test_json_argument_errors`、`test_resource_metadata`。
- `test_n2d_registration_sharing.py`：`test_explicit_pair_and_recovery_without_synchronization`、`test_pair_requires_explicit_identity_and_project_boundary`、`test_visibility_does_not_grant_build_permission`、`test_viewer_cannot_authorize_another_lines_edge`、`test_stage_dependencies_require_both_sides`、`test_hidden_path_not_opened_and_invalid_grants_rejected`。相邻的scope/registration测试有接口覆盖，但当前6项未找到完整逐方法审查清单。
- `test_n2d_style_task_assembly.py`：`test_complete_shared_resource`、`test_independent_task_entry_without_style_reselection`、`test_unrelated_coverage_does_not_force_style`。
- `test_n2d_templates.py`（I11-10已审查14/21项）：`test_all_templates`、`test_back_view_replaces_existing_view`、`test_white_model_base_geometry`、`test_white_derivative_professional_fields`、`test_back_view_preserves_interpolated_facts`、`test_shared_style_cross_phase_and_media_decisions`、`test_unknown_template`。
- `test_p10_p12_artifact_routing_acceptance.py`：`test_archive_lookup_missing_asset_and_original_task_recovery`。
- `test_prompt_references.py`（I11-10已审查8/12项）：`test_public_cli_all_nine_examples`、`test_derivative_contract_fingerprint`、`test_derivative_specific_inputs`、`test_white_block_derivative_project_cli`。
- `test_skill_routing_consistency.py`（I11-09明确列出3/17项）：`test_controller_workflow_and_validation_have_one_way_responsibilities`、`test_p11_horizontal_professional_entries_are_distinct_and_complete`、`test_p11_horizontal_task_ids_are_full_unique_and_match_their_skill`、`test_p11_horizontal_module_anchors_are_unique_and_owned_by_their_package`、`test_every_module_anchor_in_horizontal_index_resolves`、`test_agents_keeps_generic_source_guard_without_fixed_length_limit`、`test_p12_resource_triggers_and_delivery_template_are_explicit`、`test_p11_controller_routes_all_intents_to_registered_sources`、`test_p11_director_dispatch_and_recovery_boundaries`、`test_p11_resource_triggers_are_explicit_and_fail_closed`、`test_p11_vertical_coordinator_and_horizontal_entries_remain_independently_routable`、`test_p10_p11_p12_archive_paths_match_confirmed_design`、`test_p13_optional_professional_subtasks_require_explicit_decisions`、`test_confirmed_p10_motherboard_rules_are_preserved`。
- `test_style_library.py`（I11-10明确审查1/9项）：`test_baseline`、`test_complete_eleven_slot_contract_and_media_index`、`test_extension_and_invalid_cards`、`test_catalog_drift_and_rebuild`、`test_query_interfaces`、`test_recommend`、`test_shared_cards_have_no_phase_research_shorthand`、`test_phase_extract`。G01-06有机械索引/检索/推荐抽样，但没有当前9项逐方法审查清单。

### `test_n2d_resources.py` 86项盘点中的未逐项审查范围

I11-12附录A逐一列出了86项，并把各阶段/专业包方法明确分为“纳入本批”与“盘点后排除”。后续I11-13—I11-19对EDIT、REAL、MARTIAL、FANTASY、P12、P13、P14分别开展定向审查。以下按阶段标识此前被列为排除/非本批目标的函数；它们不能计作对应阶段已经完成的逐项审查：

- 通用锚点/依赖/资源提取：`test_heading_before_anchor`、`test_anchor_before_heading`、`test_anchor_before_child_heading_stops_at_next_anchor`、`test_fenced_anchor`、`test_missing_and_duplicate`、`test_skill_task_and_module_anchors_precede_headings`、`test_nested_module_anchors_are_included_only_when_declared`、`test_horizontal_package_module_boundaries`、`test_horizontal_package_task_boundaries`、`test_adjacent_horizontal_packages_stop_at_next_package`、`test_horizontal_and_vertical_anchors_bound_each_other`、`test_fenced_horizontal_anchor_is_not_a_boundary`、`test_non_nested_horizontal_extraction_stops_at_nested_anchor`、`test_legacy_phase_task_and_module_boundaries_remain_supported`、`test_registered_p11_p12_modules_include_their_internal_templates`、`test_registered_p11_templates_are_extracted_and_reachable_from_consumers`、`test_p11_p12_nested_templates_are_loaded_with_their_parent_modules`、`test_conditions`、`test_registered_p0`、`test_recursive_dependencies`、`test_p0_exact_task_section`、`test_c_resource_assembly`、`test_all_registered_task_resource_references_resolve`、`test_workflow_navigation_lists_complete_task_ranges`。
- P12—P14注册/职责共用断言：`test_p12_p13_p14_task_and_module_registration`（历史批次按P12/P13/P14各自目标复核过相关片段，但未见该方法整体作为独立函数逐项审查的记录）。
- EDIT/REAL/MARTIAL/FANTASY的专属条件装配方法已在各自I11批次定向审查；这些函数的“资源装配断言”已核对，不等于方法正文的专业行为被自动化验证。P11横向专业包的其他入口、资源完整性、旧模块切换、导演交接和T02/T03路由方法也有跨批次定向核对，剩余未核对的通用资源方法应在I11-24按当前源码逐项完成，而不能沿用历史文件盘点作为关闭证据。

> 注：I11-12报告附录A是当前`test_n2d_resources.py` 86项的完整纳入/排除清单；I11-10、I11-12、I11-17—I11-19的定向审查边界以各报告的逐项列表为准。上面列出的排除方法是下一轮核对起点，不把它们伪装成从未被任何审查者读过，也不将其算作完整语义审查已完成。

## 8. 验证边界

已完成：
- 当前集成分支基线树35个测试文件、479个测试方法、5份fixture的静态盘点；
- 22个有全文件逐方法历史审查证据的测试文件与13个部分审查/证据不足文件的去重矩阵；
- I11-08—I11-19、G01第四批01—12及F04/F05/F06历史报告逐份核对；
- CI workflow发现命令、旧Validator活动测试、fixture状态及AUD-D7遗留问题当前证据复核。

未执行：
- Python测试/unittest、CLI、GitHub Actions CI；
- 动态文件访问追踪或隔离沙箱验证；
- 真实项目P0—P14工作流、模型路由盲测；
- 真实图像/视频/音频生成、听审、剪辑或版权核验；
- 任何技能、实现、Schema、测试、fixture、CI行为或作品内容修改。

本报告状态保持`reviewed_static_partial`。静态源码阅读不等于测试运行通过；历史CI通过只对其对应旧提交有效；测试/CI通过也不等于真实模型、专业内容或媒体质量验收。

## 9. 最终结论

I11-20完成D7全局覆盖基线收敛与历史审查去重，纠正了当前测试文件/方法数量，并明确了完整审查与部分审查的证据边界。**AUD-D7-002仍未满足关闭条件**：当前35个测试文件中，13个文件仍缺少全文件逐方法语义审查证据；部分已盘点文件仍存在大量未覆盖断言。旧Validator测试和若干已确认测试覆盖缺口仍在活动测试/CI范围。

本批只交付静态审查报告、问题登记更新和README索引；不实施问题修复，不改变任何技能执行行为。

**本批状态：** `reviewed_static_partial`。
