# I11-12：P11表演、摄影与场面调度专业方法测试断言语义审查（D7）

- 审查基线：`ea829b09dc33a7913d3aa1bcf63c2495937eda1e`（I11-11合并提交）
- 当前分支：`implementation/p11-specialist-integration`
- 本批审查分支：`audit/i11-12-act-cam-block-test-review`
- 对应Issue：[#475](https://github.com/dehuadong/novel-to-drama/issues/475)
- 报告状态：`reviewed_static_partial`

## 1. 结论摘要

本批完成ACT人物表演、CAM摄影、BLOCK场面调度三个横向专业包的静态测试断言语义审查，并交叉核对各包SKILL入口、M01—M07专业方法、任务/资源装配定义、资源注册、P11纵向协作入口及直接相关测试。

**结论：** 当前测试较充分地保护了三个包的独立任务注册、专业资源锚点、条件资源装配、部分复合条件、共享资源依赖、任务边界和资源提取完整性；ACT还具有AU字典/情绪配方来源清单、许可及独立查阅触发测试。但这些主要是资源装配与来源完整性证据，不等于测试了专业方法本身。ACT/CAM/BLOCK目前均缺少足够的合成正反例断言来验证其关键专业判断；三个包的T02诊改/T03审查任务也缺少横向入口级的行为边界测试。

本批新增五项问题，均为`confirmed / S2`：
- AUD-D7-045：ACT专业表演判断缺少方法级正反例断言。
- AUD-D7-046：CAM摄影几何与光学判断缺少方法级正反例断言。
- AUD-D7-047：BLOCK空间调度、群像与道具连续性缺少方法级正反例断言。
- AUD-D7-048：ACT/CAM/BLOCK横向T02诊改、T03审查的只读/授权写回边界缺少任务级测试。
- AUD-D7-049：ACT/CAM/BLOCK跨包协作测试只验证资源装配，未验证专业事实源与责任边界。

这五项是测试覆盖缺口，不代表本次静态审查已经证明技能方法本身错误。不得把它们解释为可由字符串断言或关键词扫描直接解决的艺术质量问题。

## 2. 审查依据与范围

### 2.1 规范和设计

完整核对：
- `AGENTS.md`。
- `docs/standards/skill-system-comprehensive-audit-framework.md`，重点D7。
- `docs/implementation/p11-combat-specialist-skills-design.md`，重点ACT/CAM/BLOCK模块、三类任务与七维验收矩阵。
- I11-11报告及AUD-D7历史登记。
- 当前ACT/CAM/BLOCK技能入口和其任务/资源登记。

### 2.2 专业方法文件

| 专业包 | 完整核对的入口/方法资源 |
|---|---|
| ACT | `.agents/skills/acting-performance-design/SKILL.md`；references/core.md（M01）、character-performance.md（M02）、dialogue-and-reaction.md（M03）、emotion-and-choreography.md（M04）、facs-and-micro-expression.md（M05）、facs-au-dictionary.md、facs-emotion-recipes.md、templates-and-review.md（M06） |
| CAM | `.agents/skills/cinematography-design/SKILL.md`；references/camera-core.md（M01）、camera-geometry-and-axis.md（M02）、optics-and-focus.md（M03）、camera-movement.md（M04）、composition-and-framing.md（M05）、lighting-color-and-texture.md（M06）、templates-and-review.md（M07） |
| BLOCK | `.agents/skills/scene-blocking-design/SKILL.md`；references/core.md（M01）、spatial-layout-and-paths.md（M02）、power-geometry-and-relationships.md（M03）、crowd/crowd-behavior-direction.md（M04）、prop-interaction-and-state.md（M05）、spatial-continuity-and-review.md（M06）、blocking-templates-and-review.md（M07） |

同时核对任务/资源注册和被测实现：
- `.agents/skills/ancient-text-to-drama/references/task-definitions.json`
- `.agents/skills/ancient-text-to-drama/references/resource-registry.json`
- `scripts/n2d_resources.py`及其任务/资源提取接口（由测试导入/调用）
- P11纵向入口及共享世界状态、专业审查契约和现有模板的引用关系。

### 2.3 测试文件盘点

| 文件 | 全文件函数盘点 | 本批纳入范围 | 排除/边界 |
|---|---:|---|---|
| `tests/test_n2d_resources.py` | 82个测试函数 | ACT/CAM/BLOCK任务装配、专业资源提取、AU/配方来源、跨包路由与handoff相关函数 | 其他P0—P14阶段、EDIT/REAL/MARTIAL/FANTASY方法测试及通用资源提取测试均盘点后排除 |
| `tests/test_p11_specialist_integration.py` | 8个测试函数 | 全部纳入：纵向T02/T03与专业包协作、专业任务资源装配、交接、边界、去重及依赖闭包 | 无；八项均直接涉及横向专业包或其协作 |
| `tests/test_n2d_storyboard.py` | 17个测试函数 | 不重复审查；仅将BLOCK白模入口测试作为I11-11已审查的接口边界参考 | 故事板/状态/摄影投影主体已由I11-11审查，不在本批重审 |
| `tests/test_n2d_style_task_assembly.py` | 3个测试函数 | 全部盘点 | 测试的是通用风格任务装配，不检验ACT/CAM/BLOCK专业方法 |
| `tests/test_n2d_templates.py` | 21个测试函数 | 全部盘点 | 当前目标测试主要覆盖P10模板编译/资产/风格转译，不属于本批三个P11专业包的方法测试 |

`test_n2d_resources.py`的82个测试函数完整清单见附录A。直接纳入的ACT/CAM/BLOCK测试逐项列于第3节；其余函数按上表阶段/专业包/通用提取类别排除，避免将无关测试计入本批专业覆盖。

## 3. 规则—断言追踪判断

### 3.1 ACT：人物表演

关键方法要求：
- M01：人物目标、障碍、行动策略、节拍和身体可见行为之间的因果关系。
- M02：角色稳定表演档案、身体事务及场景变体；不能将稳定倾向机械复制为每镜固定动作。
- M03：正式台词原文/说话人保护、语义重音、听者信息获得时点、听戏反应链和长台词承载；不强制每句切反应镜。
- M04：情绪六阶段只是分析模型，允许跳级、延迟、往复、克制到底或无明显外显反应；程式动作需核对支撑、方向、重心及出口姿态。
- M05：FACS/AU仅在适用条件触发；核对正式AU来源、配方、强度/左右/兼容/时序、景别与可见性，内部AU cue不得进入投喂正文。
- M06：交付、诊断、授权修订、复验及验证状态边界。

**现有直接测试及证据：**
- `test_act_tasks_are_registered_independently_with_complete_module_anchors`（test_n2d_resources.py:733）：检查T01—T03注册、独立入口、M01/M06和模块锚点；对模块内容主要以长度大于500字符作存在性保护。
- `test_act_conditional_resources_have_trigger_and_nontrigger_paths`（:761）：检查角色档案、对白、情绪/程式、FACS、世界状态、跨专业审查、群像、模板、摄影焦点/运镜等资源触发正反路径。
- `test_act_facs_trigger_keeps_reference_navigation_distinct_from_complete_sources`（:789）：检查FACS触发装配与若干导航边界文本；没有验证AU被正确选用或镜头可见性。
- `test_act_au_dictionary_is_registered_and_conditionally_assembled`（:808）：检查AU字典唯一注册、锚点提取、许可/来源和AU查阅与FACS细节触发独立。
- `test_act_crowd_resource_loads_its_declared_shared_dependencies`（:869）：检查ACT群像触发后BLOCK/CAM/状态资源依赖。
- `test_act_tasks_do_not_change_vertical_p11_task_chain`（:879）：检查横向任务不改变纵向T01—T05。
- `test_act_resource_fail_closed_for_missing_or_invalid_dependencies_and_anchors`（:886）：检查缺锚点、重复锚点、缺失依赖和依赖循环失败关闭。
- `test_act_au_dictionary_covers_source_inventory_and_separates_non_au_signals`（:1561）：检查AU清单、非AU信号区分、来源和许可；属于字典内容/来源完整性测试。
- `test_emotion_recipe_resource_preserves_source_inventory_and_license`（:1595）：检查情绪配方原始来源哈希、章节和配方清单；属于来源完整性测试。
- `test_emotion_recipe_lookup_is_independent_across_all_act_tasks`（:1640）：检查FACS、AU字典、情绪配方三种资源触发组合。
- `test_act_skill_explains_independent_recipe_lookup`（:1676）：检查技能入口说明独立查阅方式。
- `test_controller_examples_resolve_without_vertical_task_execution`（:1684）：检查总控示例的ACT专项任务可独立装配。
- `test_extracted_director_tasks_preserve_specialist_handoffs`（:1710）：检查纵向导演任务文本引用ACT等专业任务并保留纯诊断/恢复提示。

**覆盖判断：**
资源选择和AU/配方来源清单有一定保护；但测试未构造具体表演情境验证“何时听清—何时反应”、台词原文不被改变、角色目标/障碍与动作是否相符、情绪阶段是否可跳过、FACS是否因不可见而拒用、AU组合是否违反来源或时序。字典存在与配方存在不等于演员表演逻辑被验证。

### 3.2 CAM：摄影

关键方法要求：
- M01：四轴八档摄影任务选择，不将角度/运动变成固定配额。
- M02：机位实际可达、观察方向/高度/俯仰/滚转分离、世界左右/人物自身左右/画面左右分离、轴线与过肩可见性。
- M03：焦距/视角/画幅/观察距离与透视的区分；推拉、变焦、滑动变焦和焦点转换不得混淆；景深需保留必要信息。
- M04：真实摄影机路径、连续运动、复合运镜机制、动静选择和焦点连续性。
- M05：构图、主体层级、负空间、画幅和视觉落点；不得以构图便利改变世界位置。
- M06：真实光源、照明/色调/固有材质三分、光比口径、媒介风格继承及空气介质连续性。
- M07：摄影交付、诊断、授权修订和复验；不以文字逻辑冒充真实视频验证。

**现有直接测试及证据：**
- `test_cam_tasks_are_registered_independently_with_complete_module_anchors`（test_n2d_resources.py:932）：检查T01—T03注册、M01/M07、TPL-SHOT和M01—M07锚点；方法内容主要用长度大于500字符作存在性保护。
- `test_cam_conditional_resources_have_trigger_and_nontrigger_paths`（:960）：检查摄影几何、光学、运镜、构图、光影、状态、调度/群像、跨专业审查和模板资源的触发路径。
- `test_cam_crowd_resource_loads_its_declared_shared_dependencies`（:985）：检查CAM群像任务的BLOCK/状态共享依赖。
- `test_cam_tasks_do_not_change_vertical_p11_task_chain`（:995）：检查纵向任务链保持。
- `test_cam_resource_fail_closed_for_missing_or_invalid_dependencies_and_anchors`（:1002）：检查资源锚点及依赖异常失败关闭。
- `test_cam_compound_conditions_and_previsualization`（:1048）：检查复合条件、预演M08/TPL-PANEL和状态/空间条件的资源组合。
- `test_cam_collaboration_does_not_execute_other_professional_tasks`（:1075）：检查摄影任务加载调度/审查资源但不装配其他专业任务。
- `test_controller_examples_resolve_without_vertical_task_execution`（:1684）：检查CAM专项入口独立装配。

**覆盖判断：**
资源条件和组合装配有保护，但没有摄影合成场景测试验证：摄影机穿墙/不可达路径、过肩前景遮挡、轴线换侧但未重建、人物左右/画面左右混淆、把变焦当推镜、Dolly Zoom方向错误、焦点转向不可见对象、景深遮掉必要听者、反打移动世界光源或无源添加轮廓光。I11-11的camera projection结构测试不能代替CAM专业方法判断。

### 3.3 BLOCK：场面调度

关键方法要求：
- M01：先读取获准剧情目标与空间事实，再设计初态、路径、关系、交接和逐镜增量。
- M02：固定空间基准、人物真实位置/朝向、S0—S4复杂度提示、路径可达性、障碍与承托。
- M03：权力几何由真实剧情关系、世界空间关系和摄影表达共同构成，不把高低/中心/距离机械等同权力或亲疏。
- M04：A/B/C群像闸门及R/P/S行为细化；依据实际信息可达、可见性、群体密度和事务选择，允许有依据的静止/同步。
- M05：同一道具实例的持有、承托、交接、落点、信息面、穿戴和动态状态连续性。
- M06：从最后可信状态向前推演，核对镜/相位/跨段边界、有效事件、投影及原任务恢复。
- M07：设计、诊改、审查的交付模板与责任回退；纯诊断不写回。

**现有直接测试及证据：**
- `test_block_independent_tasks_and_complete_modules`（test_n2d_resources.py:1089）：检查T01—T03独立任务、M01/M07、状态契约、模板、M06条件及M01—M07锚点；方法内容主要用长度大于500字符作存在性保护。
- `test_block_conditional_assembly_and_inherited_dependencies`（:1109）：检查空间布局、关系几何、群像、道具、连续性、白模、摄影、表演、导演审查、模板、预演和段界等条件资源。
- `test_block_compound_assembly_and_professional_boundary`（:1142）：检查多条件同时成立、资源去重、跨专业依赖及不自动执行ACT/CAM/其他专业任务。
- `test_block_vertical_and_existing_professional_regression`（:1162）：检查纵向T01—T05链与ACT/CAM/BLOCK独立任务依赖。
- `test_blocking_uses_p10_white_block_without_copying_template`（test_n2d_storyboard.py:78）：此前I11-11已审查，保护P10白模资源引用/模板唯一来源，不验证BLOCK空间推演本身。
- `test_controller_examples_resolve_without_vertical_task_execution`（test_n2d_resources.py:1684）：检查BLOCK专项入口独立装配。

**覆盖判断：**
资源装配条件较丰富，但没有BLOCK专业合成正反例验证：人物穿越墙桌/窄通道、同一人物重复占位、画外人物被错误注销、无依据的权力反转、群像A/B/C误判、R型人物未获得信息却同步反应、S型远景被要求微表情、道具未接稳即松手、同一物件同时留在手中和桌面、段界重复执行交接。P11纵向状态测试覆盖部分通用结构，但不覆盖这些BLOCK专业规则。

### 3.4 跨包与纵向协作

`tests/test_p11_specialist_integration.py`八个函数全部纳入：
- `test_vertical_t02_coordinates_block_and_act_and_complex_space_is_conditional`（:18）
- `test_vertical_t03_all_mechanisms_compose_without_mutual_exclusion`（:53）
- `test_specialist_tasks_load_their_actual_core_and_conditional_methods`（:92）
- `test_static_vfx_asset_and_ordinary_action_do_not_trigger_fantasy_or_combat`（:140）
- `test_action_and_vfx_templates_have_single_extractable_sources_and_real_consumers`（:163）
- `test_retired_legacy_modules_are_not_registered_or_loadable`（:195）
- `test_assembled_resources_are_unique_and_dependency_closure_is_resolved`（:204）
- `test_specialist_task_outputs_do_not_dispatch_sibling_task_execution`（:230）

这些断言保护专业包资源协作、条件触发、唯一来源、资源去重、依赖闭包和不自动派发兄弟任务。它们并未验证专业责任边界在实际诊改/审查中的行为结果，例如CAM不能为构图移动世界人物、BLOCK不能代替CAM判定画面可见性、ACT不能把个体表演反应扩写为群体状态事实。

纵向T02/T03和专业包协作测试不等于三个横向专业包自身T02/T03的只读诊断/审查边界测试。现有`test_extracted_director_tasks_preserve_specialist_handoffs`检查的是纵向导演任务文本，不能替代ACT/CAM/BLOCK横向入口任务的授权写回测试。

## 4. 新增问题

### AUD-D7-045 — ACT专业表演判断缺少方法级正反例断言

- 维度：D7；状态：confirmed；严重度：S2。
- 规则依据：ACT-M01—M06要求验证人物目标/行动因果、身体事务与角色档案、对白/听戏信息时序、情绪阶段适用性、FACS触发/可见性/来源与诊改边界。
- 证据：`tests/test_n2d_resources.py`中ACT直接测试（733—931行）主要断言任务注册、资源ID/锚点、条件布尔开关、依赖闭包和模块长度；AU字典/配方测试（1561—1679行）验证清单、来源哈希、许可及查阅装配。没有构造表演场景断言验证台词原文保护、听者在信息到达前不得反应、情绪允许跳级/克制、不可见AU拒用或AU时序/兼容性。
- 影响：专业资源即使成功加载、来源完整，专业方法在任务中的实际应用仍无测试证据；资源装配回归可能通过而表演语义错误不被发现。
- 建议整改：为ACT设计、诊改、审查各建立小型合成情境/人工评审用例；覆盖对白保护、信息获得时点、行为因果、合法静止/克制、FACS适用与不可见反例。机器断言只保护可明确判定的契约，不对艺术质量做伪自动评分。
- 置信度：高。

### AUD-D7-046 — CAM摄影几何与光学判断缺少方法级正反例断言

- 维度：D7；状态：confirmed；严重度：S2。
- 规则依据：CAM-M01—M07要求摄影任务、真实机位/路径、轴线与可见性、光学机制、景深焦点、构图、光源/材质和交付审查相互一致。
- 证据：CAM测试（test_n2d_resources.py:932—1088）验证任务/模块锚点、条件资源开关、复合资源装配、群像依赖和不派发兄弟任务；模块正文主要以长度大于500字符作为存在性检查。没有机位/遮挡/轴线/过肩、推拉与变焦、Dolly Zoom、焦点转换、光源连续等合成正反例断言。
- 影响：资源装配正确不能证明摄影专业判断正确；典型的几何不可达、投影错误或光学机制混淆没有D7测试保护。
- 建议整改：增加小型空间平面/镜头任务合成案例，覆盖可达与不可达机位、合法/非法越轴、前景遮挡、三种左右、推拉/变焦/Dolly Zoom区分、焦点可见性及真实光源继承。以明确几何事实为断言基础，不强制镜头配额或固定器材参数。
- 置信度：高。

### AUD-D7-047 — BLOCK空间调度、群像与道具连续性缺少方法级正反例断言

- 维度：D7；状态：confirmed；严重度：S2。
- 规则依据：BLOCK-M01—M07要求空间可达、真实初态与路径、关系几何、A/B/C和R/P/S群像行为、道具承托/交接及跨镜/跨段状态连续。
- 证据：BLOCK测试（test_n2d_resources.py:1089—1171）主要验证模块加载、条件资源、复合装配、任务独立性和专业边界；没有实际人物/道具/群体场景的专业规则正反例。P11纵向状态测试在I11-11已审查，但不能替代BLOCK专业空间/群像/道具规则测试。
- 影响：资源条件可正确装配，但路径穿越实体、群像信息不可达、权力关系无依据改变、道具交接顺序错误等专业问题仍可能被测试集漏过。
- 建议整改：增加共享小型合成空间，覆盖可达路径/障碍、人物唯一位置、关系不变与合法变化、群像信息触发和静止/同步反例、道具共持—松手—落点及跨镜/段继承。不要把A/B/C、R/P/S硬化为固定人数或反应配额。
- 置信度：高。

### AUD-D7-048 — 横向T02诊改与T03审查缺少只读/授权写回任务级测试

- 维度：D7；状态：confirmed；严重度：S2。
- 规则依据：三个专业包均有T01设计、T02诊断与授权修订、T03专业审查；纯诊断/审查不写回，只有明确授权才修改责任源，修订后需回原任务复验。
- 证据：当前资源测试验证ACT/CAM/BLOCK T01—T03独立注册与资源装配；纵向handoff测试仅检查导演任务文本包含“纯诊断不写回”“恢复原任务”等表述。未见三个横向包T02/T03分别针对无授权、只诊断、获准局部修订、越界修改和原任务复验的任务级正反例。
- 影响：任务资源加载成功不代表权限/写回边界得到保护；未来路由或执行提示变化可能让诊断误写回、审查直接修改，或授权修订超出责任源而不触发测试。
- 建议整改：按ACT/CAM/BLOCK分别建立只读诊断、只读审查、明确授权修订及越界反例；验证修改对象和影响范围，修订后回原任务复验。测试不得通过虚构模型自动修改能力来代替授权契约。
- 置信度：高。

### AUD-D7-049 — 跨专业协作测试未验证专业事实源和责任边界

- 维度：D7；状态：confirmed；严重度：S2。
- 规则依据：ACT负责个体表演，CAM负责摄影机与投影，BLOCK负责真实空间/站位/路径/群像组织；M07状态事实源、P10固定资产、导演/EDIT镜组切点分别独立。共享资源装配不等于执行兄弟专业任务。
- 证据：`test_act_crowd_resource_loads_its_declared_shared_dependencies`、`test_cam_crowd_resource_loads_its_declared_shared_dependencies`、`test_cam_collaboration_does_not_execute_other_professional_tasks`、`test_block_compound_assembly_and_professional_boundary`及集成文件中的资源协作测试主要断言资源ID存在/不存在、依赖为空、无兄弟任务ID；没有验证跨包合成情境中的责任源不被越权修改或事实不被投影/表演建议覆盖。
- 影响：资源图保持独立，但语义上仍可能出现摄影改写世界位置、调度代替摄影决定画框、ACT把建议反应写成群体状态、兄弟包的专业判断被共享资源文本代替等问题。
- 建议整改：用一个共享场景构造单专业任务与跨专业交接案例；分别断言真实位置/状态、摄影投影、个体表演、群像行为和剪辑事实保持各自责任源。测试仅检查明确可判定的责任边界，不要求一个专业包执行另一包的全部方法。
- 置信度：高。

## 5. 历史问题复核

| 问题 | 历史状态 | 本批复核 |
|---|---|---|
| AUD-D7-002 | needs_research / S1 | 本批完成ACT/CAM/BLOCK相关测试函数限定审查；EDIT、REAL/MARTIAL/FANTASY专业方法测试及P12—P14仍待后续批次，继续needs_research |
| AUD-D7-024 | resolved / S2 | 属I11-11摄影投影空值校验；本批未发现相关回归证据，保持resolved |
| AUD-D7-040—044 | confirmed / S2 | 属I11-11故事板/状态事件/纵向T04测试缺口，本批不重复登记或改变状态 |
| AUD-D7-038/039 | confirmed / S2 | 属I11-10 P10视觉资产测试缺口，本批不重复登记或改变状态 |
| AUD-D7-035—037 | confirmed / S2 | 属I11-09 P5—P9测试缺口，本批不重复登记或改变状态 |

## 6. 覆盖边界与未执行项

- 完成：ACT/CAM/BLOCK入口、方法资源、任务定义、资源注册与直接相关测试的静态交叉审查。
- 完成：`test_n2d_resources.py`全文件82个测试函数盘点，明确本批纳入/排除范围。
- 完成：`test_p11_specialist_integration.py`全部8个函数审查。
- 完成：`test_n2d_storyboard.py`全部17个函数与I11-11既有范围的边界复核；不重复审查其纵向故事板测试。
- 完成：`test_n2d_style_task_assembly.py`3个函数及`test_n2d_templates.py`21个函数盘点并排除。
- 未执行：Python测试运行、CLI运行、项目工作线辅助核验、GitHub Actions CI。
- 未执行：真实表演排演/演员盲评、真实摄影机位测试、实景空间走位、真实灯光/光学测试、真实群像表演、道具实物交接。
- 未执行：真实模型调用、图像/视频/音频生成与媒体质量验收。
- 未执行：技能、任务/资源定义、Schema、实现、测试、fixture或作品文件修改。
- 报告状态保持`reviewed_static_partial`；本批结论不代表测试通过、CI通过、专业模型执行通过或真实媒体质量通过。

## 附录A：`tests/test_n2d_resources.py`全文件函数纳入/排除清单

本文件共82个测试函数。下列标记：
- **纳入 ACT/CAM/BLOCK**：本批直接审查专业资源装配/来源/协作断言。
- **排除**：列出并说明所属通用提取、P0—P14其他阶段或其他专业包，不将其计入本批专业方法覆盖。

| 行 | 测试函数 | 处理 |
|---:|---|---|
| 50 | `test_heading_before_anchor` | 排除：通用锚点提取 |
| 54 | `test_anchor_before_heading` | 排除：通用锚点提取 |
| 58 | `test_anchor_before_child_heading_stops_at_next_anchor` | 排除：通用锚点边界 |
| 74 | `test_fenced_anchor` | 排除：通用代码围栏锚点 |
| 78 | `test_missing_and_duplicate` | 排除：通用锚点错误 |
| 83 | `test_skill_task_and_module_anchors_precede_headings` | 排除：通用锚点结构 |
| 106 | `test_nested_module_anchors_are_included_only_when_declared` | 排除：通用嵌套锚点 |
| 120 | `test_horizontal_package_module_boundaries` | 排除：通用横向包资源截取机制 |
| 137 | `test_horizontal_package_task_boundaries` | 排除：通用横向任务截取机制 |
| 158 | `test_adjacent_horizontal_packages_stop_at_next_package` | 排除：通用相邻包边界 |
| 172 | `test_horizontal_and_vertical_anchors_bound_each_other` | 排除：通用纵横锚点边界 |
| 200 | `test_fenced_horizontal_anchor_is_not_a_boundary` | 排除：通用围栏边界 |
| 217 | `test_non_nested_horizontal_extraction_stops_at_nested_anchor` | 排除：通用资源截取 |
| 234 | `test_legacy_phase_task_and_module_boundaries_remain_supported` | 排除：通用旧阶段锚点兼容机制 |
| 253 | `test_registered_p11_p12_modules_include_their_internal_templates` | 排除：通用P11/P12模板资源可达性，非ACT/CAM/BLOCK专业判断 |
| 270 | `test_registered_p11_templates_are_extracted_and_reachable_from_consumers` | 排除：通用模板提取 |
| 324 | `test_p11_p12_nested_templates_are_loaded_with_their_parent_modules` | 排除：通用嵌套模板装配 |
| 356 | `test_conditions` | 排除：通用条件表达式 |
| 363 | `test_registered_p0` | 排除：P0 |
| 368 | `test_recursive_dependencies` | 排除：通用依赖解析 |
| 384 | `test_p0_exact_task_section` | 排除：P0 |
| 401 | `test_p10_actual_resource_selection` | 排除：P10 |
| 444 | `test_p10_missing_decisions_block_assembly` | 排除：P10 |
| 451 | `test_p12_p13_p14_task_and_module_registration` | 排除：P12—P14 |
| 471 | `test_c_resource_assembly` | 排除：C包/其他阶段通用装配 |
| 506 | `test_scene_prop_resource_condition_combinations` | 排除：P10场景/道具资源条件 |
| 519 | `test_design_objects_without_fixed_templates` | 排除：P10设计对象 |
| 542 | `test_state_variant_and_identity_master_assembly` | 排除：P10资产母版 |
| 559 | `test_model_capability_resolution` | 排除：P12模型能力 |
| 577 | `test_registered_models_share_methods_and_differ_in_capacity` | 排除：P12模型能力 |
| 609 | `test_p12_previsualization_requires_explicit_decision` | 排除：P12 |
| 620 | `test_p12_diagnostic_routes_require_explicit_object_decisions` | 排除：P12 |
| 643 | `test_p12_delivery_always_reads_unique_seven_section_template` | 排除：P12 |
| 647 | `test_p13_music_subtasks_require_explicit_decisions` | 排除：P13 |
| 659 | `test_p13_editing_cross_stage_resources_fail_closed` | 排除：P13 |
| 670 | `test_p14_quality_review_reuses_p12_single_source` | 排除：P14 |
| 678 | `test_all_registered_task_resource_references_resolve` | 排除：通用全注册表引用完整性；本批已在各包定向断言中复核 |
| 688 | `test_p12_p13_p14_task_routes_match_module_responsibilities` | 排除：P12—P14 |
| 709 | `test_p14_delivery_module_contains_source_and_execution_contract` | 排除：P14 |
| 719 | `test_workflow_navigation_lists_complete_task_ranges` | 排除：P12—P14导航 |
| 725 | `test_p14_entry_does_not_require_p9_phase_acceptance` | 排除：P14 |
| 733 | `test_act_tasks_are_registered_independently_with_complete_module_anchors` | 纳入ACT |
| 761 | `test_act_conditional_resources_have_trigger_and_nontrigger_paths` | 纳入ACT |
| 789 | `test_act_facs_trigger_keeps_reference_navigation_distinct_from_complete_sources` | 纳入ACT |
| 808 | `test_act_au_dictionary_is_registered_and_conditionally_assembled` | 纳入ACT |
| 869 | `test_act_crowd_resource_loads_its_declared_shared_dependencies` | 纳入ACT跨包依赖 |
| 879 | `test_act_tasks_do_not_change_vertical_p11_task_chain` | 纳入ACT任务边界 |
| 886 | `test_act_resource_fail_closed_for_missing_or_invalid_dependencies_and_anchors` | 纳入ACT资源失败关闭 |
| 932 | `test_cam_tasks_are_registered_independently_with_complete_module_anchors` | 纳入CAM |
| 960 | `test_cam_conditional_resources_have_trigger_and_nontrigger_paths` | 纳入CAM |
| 985 | `test_cam_crowd_resource_loads_its_declared_shared_dependencies` | 纳入CAM跨包依赖 |
| 995 | `test_cam_tasks_do_not_change_vertical_p11_task_chain` | 纳入CAM任务边界 |
| 1002 | `test_cam_resource_fail_closed_for_missing_or_invalid_dependencies_and_anchors` | 纳入CAM资源失败关闭 |
| 1048 | `test_cam_compound_conditions_and_previsualization` | 纳入CAM复合装配 |
| 1075 | `test_cam_collaboration_does_not_execute_other_professional_tasks` | 纳入CAM专业边界 |
| 1089 | `test_block_independent_tasks_and_complete_modules` | 纳入BLOCK |
| 1109 | `test_block_conditional_assembly_and_inherited_dependencies` | 纳入BLOCK |
| 1142 | `test_block_compound_assembly_and_professional_boundary` | 纳入BLOCK专业边界 |
| 1162 | `test_block_vertical_and_existing_professional_regression` | 纳入BLOCK任务边界 |
| 1172 | `test_edit_independent_tasks_and_full_module_extraction` | 排除：EDIT |
| 1193 | `test_edit_conditional_assembly_and_inherited_dependencies` | 排除：EDIT |
| 1232 | `test_edit_hard_cut_does_not_require_audio_or_generation` | 排除：EDIT |
| 1245 | `test_edit_compound_boundary_and_audio_are_not_other_task_execution` | 排除：EDIT |
| 1267 | `test_edit_preserves_existing_p11_task_chains` | 排除：EDIT |
| 1276 | `test_real_independent_tasks_and_exact_module_extraction` | 排除：REAL |
| 1294 | `test_real_conditions_and_absent_branches` | 排除：REAL |
| 1323 | `test_real_composite_does_not_execute_other_tasks` | 排除：REAL |
| 1338 | `test_real_invalid_context_anchors_and_dependencies` | 排除：REAL |
| 1356 | `test_martial_tasks_and_complete_sources` | 排除：MARTIAL |
| 1376 | `test_martial_preset_selection_is_independent_and_ordered` | 排除：MARTIAL |
| 1394 | `test_martial_conditional_methods_and_shared_contracts` | 排除：MARTIAL |
| 1431 | `test_martial_rejects_invalid_context_and_broken_resources` | 排除：MARTIAL |
| 1469 | `test_independent_tasks_and_source_coverage` | 排除：FANTASY |
| 1491 | `test_camera_section_boundaries` | 排除：FANTASY专用摄影片段 |
| 1505 | `test_presets_and_artifact_are_independent` | 排除：FANTASY |
| 1516 | `test_scale_and_battlefield_branches` | 排除：FANTASY |
| 1534 | `test_state_review_and_recovery` | 排除：FANTASY |
| 1543 | `test_invalid_decisions_and_broken_section_links` | 排除：FANTASY |
| 1561 | `test_act_au_dictionary_covers_source_inventory_and_separates_non_au_signals` | 纳入ACT来源/内容完整性 |
| 1595 | `test_emotion_recipe_resource_preserves_source_inventory_and_license` | 纳入ACT来源/内容完整性 |
| 1640 | `test_emotion_recipe_lookup_is_independent_across_all_act_tasks` | 纳入ACT独立条件装配 |
| 1676 | `test_act_skill_explains_independent_recipe_lookup` | 纳入ACT入口/资源触发 |
| 1684 | `test_controller_examples_resolve_without_vertical_task_execution` | 纳入横向专项入口路由（含ACT/CAM/BLOCK） |
| 1710 | `test_extracted_director_tasks_preserve_specialist_handoffs` | 纳入纵向到横向handoff边界 |
| 1724 | `test_legacy_p11_modules_are_retired_and_templates_have_unique_sources` | 纳入P11旧模块退役/唯一模板来源回归 |
| 1781 | `test_p11_t02_and_t03_assemble_only_new_specialist_routes` | 纳入纵向T02/T03调用横向任务的路由边界；不等于横向T02/T03行为测试 |

## 7. 最终结论

I11-12完成了ACT、CAM、BLOCK三个专业包相关测试的静态断言语义审查。当前自动化测试证明了资源能否正确登记、提取、按条件装配及保持部分专业边界；但没有足够证据证明三个包的专业方法判断、诊改/审查行为和跨包责任边界已被测试保护。

新增AUD-D7-045—049全部confirmed/S2，整改另立批次。本批未修改技能执行行为，也未运行测试/CI/真实媒体验证。AUD-D7-002继续needs_research/S1。
