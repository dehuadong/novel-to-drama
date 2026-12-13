# I11-15：P11 MARTIAL武侠动作专业方法测试断言语义审查（D7）

- 审查基线：`039acd10e7a64861653822f6218f56100e4a35a9`（I11-14合并提交）
- 审查分支：`audit/i11-15-martial-test-review`
- 目标分支：`implementation/p11-specialist-integration`
- 对应Issue：[#481](https://github.com/dehuadong/novel-to-drama/issues/481)
- 报告状态：`reviewed_static_partial`

## 1. 结论摘要

本批完成P11横向MARTIAL（武侠动作）专业包的静态测试断言语义审查。审查覆盖正式技能入口、M01—M06、招式/角色风格/场景预设资源、T01—T03任务定义、资源注册、共享世界状态/动作构思与负载/摄影/场面调度/专业审查契约，以及直接相关活动测试和资源装配实现。

**总体结论：** 当前测试能够证明MARTIAL三个独立任务及专业资源可注册、可提取、条件装配可组合、招式/角色风格/场景预设可独立选择、资源依赖可解析、无效上下文/损坏资源会失败关闭，并且MARTIAL可从纵向P11机制路由独立进入、不自动执行兄弟专业任务。这些是有效的机械与路由边界证据。

但现有测试没有用具体合成影视情境验证武侠专业方法本身：R1/R2/R3机制分流仍由外部布尔上下文提供，测试未验证依据剧本/人物能力/可见效果作出正确机制判断；M01—M05缺少方法级正反例；T02/T03主要验证装配和交接文字，未验证只读、授权写回、责任源回退及复验行为。MARTIAL专业方法仍不能仅凭当前测试集宣称已获得语义行为覆盖。

本批新增七项问题，均为`confirmed / S2`：

- AUD-D7-062：R1/R2/R3机制分流缺少内容语义级正反例。
- AUD-D7-063：M01/M02戏剧构思、动作因果与连续性缺少方法级正反例。
- AUD-D7-064：M03动作摄影与冲击表现缺少镜头情境级正反例。
- AUD-D7-065：M04角色武学风格、招式与场景预设缺少语义适配测试。
- AUD-D7-066：M05多人交锋、主行动线与群体状态缺少合成场景测试。
- AUD-D7-067：MARTIAL-T02/T03缺少只读、授权修订、恢复与复验行为测试。
- AUD-D7-068：MARTIAL跨专业事实源、判据责任方及写回边界缺少合成场景测试。

以上均为测试覆盖缺口，不表示静态审查已经证明MARTIAL专业方法本身存在错误，也不表示资源装配存在缺陷。

## 2. 审查依据与范围

### 2.1 规范、设计及历史批次

完整核对：
- `AGENTS.md`，技能开发/作品创作分流、独立Issue/PR、授权及连续执行规则。
- `docs/standards/skill-system-comprehensive-audit-framework.md`，重点D7及七维之间的证据边界。
- `docs/implementation/p11-combat-specialist-skills-design.md`，MARTIAL专业包设计、任务和共享接口。
- `docs/audits/skill-system/README.md`、`issue-register.md`。
- I11-12 ACT/CAM/BLOCK、I11-13 EDIT、I11-14 REAL报告；既有AUD-D7-045—061按原范围承接，不重复登记同一问题。

### 2.2 MARTIAL专业方法与预设资源

完整读取：
- `.agents/skills/martial-combat-design/SKILL.md`：正式入口、T01—T03、强制阅读、条件键和机制分流。
- `references/core.md`（M01）：戏剧任务、动机/能力/赌注/环境、可选节奏、镜头主任务、事实输入和诊断/授权边界。
- `references/movement-and-weapon-choreography.md`（M02）：非操作性运动表达、兵器身份/动态状态、动作结果与连续性。
- `references/camera-and-impact.md`（M03）：R1/R2/R3分档、视觉高潮、摄影意图索引、19种摄影行为锁、冲击视觉和摄影/动作/剪辑职责边界。
- `references/moves-and-presets/index.md`（M04）、`character-martial-styles.md`、`scene-and-visual-style-presets.md)：候选资源选择、角色动作签名、场景交互候选、视觉风格和资产事实边界。
- `references/group-action.md`（M05）：复杂度、主行动线、注意力焦点、多轴/空间连续、重要人物状态、群像层级和拆组。
- `references/templates-and-review.md`（M06）：T01/T02/T03输入、必读资源、模板、专业审查、只读诊断、授权修订、责任回退和原任务复验。

### 2.3 任务、资源及共享契约

完整读取：
- `.agents/skills/ancient-text-to-drama/references/task-definitions.json` 中MARTIAL-T01/T02/T03完整定义及全部条件资源。
- `resource-registry.json` 中MARTIAL-T01/T02/T03、M01—M06、角色风格和场景预设资源及依赖。
- `world-state-contract.md`、`combat-construction-and-load.md`、`professional-review-contract.md)。
- `scripts/n2d_resources.py` 的条件判断、上下文校验、任务依赖和资源装配实现。

### 2.4 测试文件盘点

| 测试文件 | 全文件函数数 | 纳入/排除判断 |
|---|---:|---|
| `tests/test_n2d_resources.py` | 86 | 全部函数盘点；4个MARTIAL专属函数逐项审查；另纳入总控示例、导演交接、旧模块切换和T02/T03新路由测试；其他专业包/阶段函数盘点后排除 |
| `tests/test_p11_specialist_integration.py` | 8 | 全部8个函数盘点；涉及T03机制组合、MARTIAL实际资源、静态VFX/普通动作边界、依赖闭包和兄弟任务隔离的断言纳入 |
| `tests/test_n2d_storyboard.py` | 17 | 全部函数盘点；仅`test_five_phase_tasks_and_conditional_specialist_routes`涉及纵向T03对MARTIAL机制选择；其余故事板结构/状态事件测试由I11-11审查，不重复计算为MARTIAL方法覆盖 |
| `tests/test_n2d_validation.py` | 48 | 全部函数盘点；技能入口注册/缺失/重复及横向任务不进入纵向任务日志的测试作为D4/D2边界参考；没有MARTIAL方法行为断言 |

直接相关测试函数如下：

**`test_n2d_resources.py`**
- `test_martial_tasks_and_complete_sources`（1356）
- `test_martial_preset_selection_is_independent_and_ordered`（1376）
- `test_martial_conditional_methods_and_shared_contracts`（1394）
- `test_martial_rejects_invalid_context_and_broken_resources`（1431）
- `test_controller_examples_resolve_without_vertical_task_execution`（1684）
- `test_extracted_director_tasks_preserve_specialist_handoffs`（1710）
- `test_legacy_p11_modules_are_retired_and_templates_have_unique_sources`（1724）
- `test_p11_t02_and_t03_assemble_only_new_specialist_routes`（1781）

**`test_p11_specialist_integration.py`（8个全部盘点）**
- `test_vertical_t02_coordinates_block_and_act_and_complex_space_is_conditional`
- `test_vertical_t03_all_mechanisms_compose_without_mutual_exclusion`
- `test_specialist_tasks_load_their_actual_core_and_conditional_methods`
- `test_static_vfx_asset_and_ordinary_action_do_not_trigger_fantasy_or_combat`
- `test_action_and_vfx_templates_have_single_extractable_sources_and_real_consumers`
- `test_retired_legacy_modules_are_not_registered_or_loadable`
- `test_assembled_resources_are_unique_and_dependency_closure_is_resolved`
- `test_specialist_task_outputs_do_not_dispatch_sibling_task_execution`

**`test_n2d_storyboard.py`**
- `test_five_phase_tasks_and_conditional_specialist_routes`（15）：包含MARTIAL单机制与REAL/MARTIAL/FANTASY混合任务的纵向路由资源断言。

**`test_n2d_validation.py`**
- `test_skills_validator_checks_all_horizontal_specialist_entries_without_changing_vertical_p11`（244）
- `test_skills_validator_rejects_each_missing_horizontal_specialist_entry_independently`（264）
- `test_skills_validator_rejects_duplicate_horizontal_specialist_entry_globally`（278）
- `test_horizontal_specialist_tasks_are_not_vertical_requirements`（682）

测试函数数量是文件盘点数量，不是专业方法覆盖数量；上述测试未逐项纳入的部分按P0—P14其他阶段、其他专业包或I11-11已审查的纵向结构/状态职责排除。

## 3. 规则—断言追踪判断

### 3.1 任务与资源装配基线

任务定义和注册总体完整：
- T01默认必需MARTIAL-T01、M01、M06及共享动作构思/负载资源；M02、M03、M05、M04风格/场景预设等按任务条件加载。
- T02默认必需MARTIAL-T02、M01、M06、M09及共享专业审查契约；动作、摄影、空间、多人、风格和上游恢复按条件加载。
- T03默认必需MARTIAL-T03、M01、M06、M09、共享专业审查契约及空间/状态/M07资源；具体专业扩展按条件加载。
- resource-registry为T01—T03、M01—M06、角色风格及场景预设登记了独立路径、锚点或依赖。
- `scripts/n2d_resources.py::task()`校验上下文类型/枚举、按条件组合资源、解析依赖并提取资源；它没有把自然语言动作内容分类为R1/R2/R3的语义判别器。

**装配测试覆盖：**
- `test_martial_tasks_and_complete_sources`验证T01—T03独立注册、默认M01/M06、完整模块源文件与注册路径一致、模板资源及T03空间/状态资源。
- `test_martial_preset_selection_is_independent_and_ordered`验证character_style与scene_preset独立触发M04及对应资源，并验证加载顺序。
- `test_martial_conditional_methods_and_shared_contracts`逐项检查T02条件键对应的专业资源、M01—M06在组合上下文中的装配、资源去重及无任务依赖环。
- `test_martial_rejects_invalid_context_and_broken_resources`验证错误类型上下文、缺失/重复锚点、缺失依赖及循环依赖失败关闭。
- P11集成测试验证MARTIAL作为实际专业任务被纵向T03组合调用，且不自动派发兄弟专业任务。

未发现新的已确认MARTIAL资源注册缺失、锚点缺失或任务资源装配漏载问题。上述结论只针对静态任务/资源契约和现有断言，不代表真实模型路由或专业方法运行正确。

### 3.2 R1/R2/R3机制分流

专业规则要求依据项目已确认世界机制、人物能力和具体动作事实分流：写实身体机制归REAL，非超自然武侠身法/兵器机制归MARTIAL，明确超自然能量/法术/法阵等归FANTASY；混合场面按动作段/镜头任务拆分，不按作品题材标签一刀切。

现有`test_vertical_t03_all_mechanisms_compose_without_mutual_exclusion`、`test_five_phase_tasks_and_conditional_specialist_routes`及集成测试验证了real_action/martial_action/fantasy_action布尔值的单选、全选及未选资源组合。它们验证的是**给定分类结果后的装配行为**，不是从真实请求、剧本动作描述、角色能力与可见效果中作出分类的语义行为。静态VFX与普通动作测试也只验证P10静态特效资产不自动触发FANTASY，以及上下文全false时不装配动作专业包。

缺少的关键正反例包括：外观/媒介为古装但动作机制是写实身体动作；传统兵器但动作明确依赖超自然能力；普通物理武侠动作没有能量/法阵；同一场景前段物理武侠、后段明确进入超自然机制；题材标签与动作机制不一致。故新增AUD-D7-062。

### 3.3 M01核心构思与M02动作/兵器编排

M01要求核对正式剧本、人物能力、P10资产、P11状态和授权；四件套不得为了填表补造动机/能力/赌注/环境；五段式和节奏零件可省略、合并或反向组织；镜头主任务应服务叙事；不得擅自增加胜负、伤损、牺牲、能力或环境破坏。

M02要求把已确认戏剧意图转为非操作性可见运动；动作节拍可合并/省略、不要求接触或伤害；兵器实例、持有者、收纳/交接及镜间状态必须可追溯；动作结果应由前态和事件推导；摄影冲击不得被当作动作事实。

现有测试验证M01/M02模块被正确注册/装配、源文件内容完整、M02在body_motion/motion_continuity/prop_interaction等条件下加载，以及共享动作模板资源的消费者关系。没有具体剧情事实与合成动作情境来验证：
- 无伤、无接触、单向压制、撤离、对峙或有意静止是否被正确保留，而非强行补齐五段式/反击/胜负；
- 已确认前态→可见事件→结果→后态是否可推导；
- 兵器是否出现无因复制、换手、消失/复位或资产身份漂移；
- 动作建议是否擅自添加伤损、命中、破坏或角色能力；
- 动作事实、摄影冲击和特效表现是否被错误互相当作证据。

因此新增AUD-D7-063。该项是M01/M02语义覆盖缺口，不重复I11-14 REAL的身体运动方法问题；范围仅针对MARTIAL武侠设定、兵器与动作设计契约。

### 3.4 M03动作摄影与冲击表现

M03定义R1/R2/R3摄影分档、五项视觉高潮候选、终结技三幕的条件使用、11类摄影意图、19种摄影行为锁、冲击视觉等级及摄影/动作/空间/剪辑/VFX/P12责任分流。明确不迁移固定焦段、角度、距离、秒数、帧数、镜头配额或强制特效。

现有测试只验证action_camera/camera_geometry/camera_optics/camera_movement/camera_framing条件对应M03和通用CAM资源；未用镜头情境验证行为锁是否服务镜头任务、摄影机路径是否可达、动作信息是否可读、视觉高潮/终结技是否被不当强制、摄影是否擅改人物位置/动作结果、摄影瑕疵与剪辑瑕疵是否正确分流。

新增AUD-D7-064。这里不要求自动评价艺术风格或生成画面质量；测试应以明确的空间/镜头任务事实建立可判定正反例。

### 3.5 M04招式、角色武学风格与场景预设

M04及其资源明确规定：九类角色动作签名只是候选，不是角色卡或既有履历；风格选择服从剧本、人物能力和P10资产；招式索引是检索入口，不是固定动作清单；场景交互/视觉风格预设不是场景资产或已确认空间事实；R1/R2/R3依据机制而非视觉媒介/题材名称判断；超自然能力不能从兵器颜色或视觉候选推导。

现有测试`test_martial_preset_selection_is_independent_and_ordered`只检查character_style/scene_preset两个资源分支的装配独立性和加载顺序；完整资源测试检查注册源与本地文件一致；没有测试角色能力/兵器身份与风格候选不兼容时如何拒绝或标记未知，也没有测试场景预设中不存在的物件不能变成可交互事实、候选招式不能写成角色已掌握能力、视觉风格不能自动产生超自然属性。

新增AUD-D7-065。

### 3.6 M05多人交锋与群战组织

M05要求按重要人物、独立戏剧事件、空间区域、焦点转换、遮挡及信息负载判断复杂度；主行动线可由多人共同承担，主角不是每镜唯一主体；焦点转换应有事件/视线/声音/反应依据；画外人物仍在场，不得因特写或切镜自动离场；人物状态变化有剧情依据；群体静止/同步反应均可成立；空间、摄影、表演、个体动作和动态状态分别由BLOCK/CAM/ACT/M02/M07负责。

现有测试只验证multi_person条件加载M05、BLOCK/CAM/状态模板及共享依赖，验证资源去重和不执行其他专业任务。没有多人合成场景断言验证主/次/背景行动层次、焦点转移依据、画外人物在场状态、多人身份唯一、群体状态变化、多个空间区域之间的关系、拆组前后状态和事件不重复。

新增AUD-D7-066。P11纵向故事板状态结构测试由I11-11审查，不能替代M05的群像戏剧组织与注意力方法。

### 3.7 T02/T03诊改、审查及授权闭环

M06明确T02纯诊断只输出问题/证据/建议，只有明确授权才局部修订；T03审查只输出覆盖范围/判据/证据/结论/未验证项，不修改源稿。共享专业审查契约要求明确授权、责任源写回、project affected、恢复原任务ID/对象版本并按原判据复验。

现有MARTIAL测试检查T02/T03任务注册、必需/条件资源、共享审查契约加载、总控任务文本保留“纯诊断不写回/恢复原任务”提示，以及纵向T02/T03装配新的横向专业路由。没有执行任务级情境来证明：无授权时源稿/状态保持不变；授权后只修改MARTIAL责任范围；越界改写P10、BLOCK、M07、CAM、EDIT或剧本事实会被拒绝/转交；修订后能恢复原任务、源版本和原判据并复验。

新增AUD-D7-067。此问题聚焦MARTIAL-T02/T03，不重复EDIT/REAL或ACT/CAM/BLOCK各自批次已登记的问题。

### 3.8 跨专业事实源与责任边界

MARTIAL明确将戏剧构思归M01、动作/兵器表现归M02、摄影专项归M03、风格/招式/预设归M04、多人组织归M05、动态状态归M07、静态资产归P10；空间/路径归BLOCK，表演归ACT，通用摄影归CAM，切点归EDIT，超自然机制归FANTASY，模型表达归P12。

现有测试证明条件资源会被加载、依赖能闭合、兄弟专业任务不会自动执行；但未验证跨专业冲突情境中的事实源判定与写回责任。例如：摄影建议不能移动世界人物位置；风格候选不能创建角色能力/兵器资产；MARTIAL不能自行登记M07持有/伤损状态；物理动作转超自然时需按机制交FANTASY；剪辑建议不能改变已确认动作结果；模型负载问题不能被误当成动作事实错误。

新增AUD-D7-068。该项为MARTIAL专项责任边界覆盖，不意味着共享契约或相邻专业方法本身有错。

## 4. 新增问题清单

| 编号 | 维度 | 状态/严重度 | 问题 |
|---|---|---|---|
| AUD-D7-062 | D7 | confirmed / S2 | R1/R2/R3机制分流缺少内容语义级正反例 |
| AUD-D7-063 | D7 | confirmed / S2 | M01/M02戏剧构思、动作因果与连续性缺少方法级正反例 |
| AUD-D7-064 | D7 | confirmed / S2 | M03动作摄影与冲击表现缺少镜头情境级正反例 |
| AUD-D7-065 | D7 | confirmed / S2 | M04角色武学风格、招式与场景预设缺少语义适配测试 |
| AUD-D7-066 | D7 | confirmed / S2 | M05多人交锋、主行动线与群体状态缺少合成场景测试 |
| AUD-D7-067 | D7 | confirmed / S2 | MARTIAL-T02/T03缺少只读、授权修订、恢复与复验行为测试 |
| AUD-D7-068 | D7 | confirmed / S2 | MARTIAL跨专业事实源、判据责任方及写回边界缺少合成场景测试 |

## 5. 历史问题与范围边界

- AUD-D7-045—049（ACT/CAM/BLOCK）、AUD-D7-050—055（EDIT）、AUD-D7-056—061（REAL）维持原状态；本批不修改其登记。
- AUD-D7-002继续`needs_research / S1`。本批仅完成MARTIAL限定范围，FANTASY及P12—P14和其他未覆盖测试断言仍未完成。
- 未发现新的已确认MARTIAL资源注册/装配漏载；现有机械测试在其声明范围内有实际价值。
- 七项新增发现都是测试语义覆盖不足，不是技能方法错误、模型效果失败或媒体验证结论。

## 6. 验证边界与未执行项

本批仅静态读取技能/参考资源、任务定义、资源注册、共享契约、机械资源装配实现和测试源码/断言。**未运行**：
- Python测试或unittest/pytest；
- CLI或项目辅助核验；
- CI或GitHub Actions；
- 真实项目动作设计/诊改/审查演练；
- 真实模型调用、图像/视频生成或媒体检查；
- 演员、摄影、兵器、空间或群像实际制作验证。

报告状态保持`reviewed_static_partial`。资源装配测试在源码静态审查中被逐项阅读，不代表已在运行环境执行通过。没有真实媒体，不对运动、摄影、冲击或模型输出质量作通过声明。

## 7. 最终结论

I11-15已完成Issue #481范围内的MARTIAL D7静态语义审查。任务/资源机械接线总体完整，已有测试能够保护资源装配、条件组合、入口路由及兄弟任务隔离；但R1/R2/R3内容分流、M01—M05专业判断、T02/T03授权闭环和跨专业事实源责任边界缺少足够的合成正反例断言。

新增AUD-D7-062—068，全部confirmed/S2。后续整改应按独立任务建立小型合成情境与可判定断言，不以字符串/关键词、模块长度或资源ID替代专业方法测试；不对艺术质量伪造自动评分，也不把来源中的固定比例/秒数/镜头配额升级为项目硬规则。

本报告不授权修改技能正文、任务定义、资源注册、实现代码、测试、fixture、Schema或作品内容。后续如需整改，另按审查/整改设计及用户授权流程实施。
