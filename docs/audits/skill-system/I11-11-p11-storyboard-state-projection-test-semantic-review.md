# I11-11：P11故事板结构、状态事件与摄影投影测试断言语义审查（D7）

- 批次：I11-11 / Issue #473
- 审查基线：`1b0f978f24b940b5c1ebba62c01b021e994cd5db`（I11-10 / PR #472）
- 审查分支：`audit/i11-11-p11-storyboard-state-tests`
- 集成目标：`implementation/p11-specialist-integration`
- 报告状态：`reviewed_static_partial`
- 方法：逐项阅读活动测试函数及断言，并对照P11纵向技能、M07/M08/TPL-SHOT/TPL-STATE/TPL-PANEL、摄影几何专业规则、世界状态接口、机械实现及历史问题登记。
- 本批仅审查和记录，不修改技能、实现、schema、任务/资源定义、测试、fixture或作品。

## 1. 结论摘要

本批完整审查`tests/test_n2d_storyboard.py`全部17个测试函数。现有测试对基础引用有效性、空故事板拒绝、空摄影投影拒绝、最小投影与未知距离保留、面板范围不猜测、面板不生成剪辑点、状态事件原子性/顺序/未知前态、事件定位反向引用及CLI/项目查询基本边界提供了直接保护。历史AUD-D7-024的空camera问题已由当前实现与正反例测试修复，保持resolved。

本批确认5项测试覆盖缺口，其中4项同时暴露当前结构校验/状态应用实现未拒绝的输入形态；本报告仅记录，不修改执行行为：

1. **AUD-D7-040（confirmed / S2）**：相位映射测试只覆盖“多个phase映射同一shot”，没有覆盖一个phase映射多个shots；M07明确允许相位映射一个或多个镜头。
2. **AUD-D7-041（confirmed / S2）**：没有测试shot引用的beat必须属于同一scene；当前validate分别验证scene_ref和beat_ref存在，却不验证shot与其beat的场次归属一致。
3. **AUD-D7-042（confirmed / S2）**：状态事件引用的反向一致性只检查event→shot/phase回指；没有检查shot/phase列出的state_event_ref是否确实指向该shot/phase。当前校验器可接受“镜头列出事件，但事件定位到另一镜头/相位”的悬空反向引用。
4. **AUD-D7-043（confirmed / S2）**：`apply_events`允许在当前字段已有已知值时，事件变更只提供`to`而省略`from`，仍然写入后态；TPL-STATE要求事件明确记录前态，现有测试只覆盖未知当前值而未覆盖已知当前值缺少前态。
5. **AUD-D7-044（confirmed / S2）**：T04的`storyboard_artifact=true`条件装配分支没有任务级正向测试；现有任务资源测试只传入false，虽另测M08可提取，但未证明T04在用户要求故事板/预演交付时装配M08。

这些结论属于测试有效性/结构边界覆盖缺口，不表示本批已完成代码整改，也不代表真实作品数据存在上述错误。

## 2. 审查依据与范围

### 2.1 完整读取的依据

- `AGENTS.md`：技能开发与作品创作分流、审查/整改分离、Issue/PR及连续执行规则。
- `docs/standards/skill-system-comprehensive-audit-framework.md`：D7测试语义审查、证据与结论边界。
- `docs/implementation/p11-combat-specialist-skills-design.md`：P11纵向/横向职责、结构与七维验收依据。
- P11纵向入口：`.agents/skills/storyboard-development/SKILL.md`。
- P11事实源：`.agents/skills/storyboard-development/references/storyboard-and-state-templates.md` 中M07、M08、TPL-SHOT、TPL-STATE、TPL-SPACE、TPL-PANEL。
- 跨包世界状态契约：`.agents/skills/storyboard-development/references/shared/world-state-contract.md`。
- 跨专业审查契约：`.agents/skills/storyboard-development/references/shared/professional-review-contract.md`。
- 摄影入口及摄影核心/几何资源：`.agents/skills/cinematography-design/SKILL.md`、`references/camera-core.md`、`references/camera-geometry-and-axis.md`。
- 当前机械实现：`scripts/n2d_storyboard.py`、`scripts/n2d.py`、`scripts/n2d_resources.py`。
- 任务定义：`.agents/skills/ancient-text-to-drama/references/task-definitions.json`，特别是N2D-P11-T04的storyboard_artifact条件。
- 当前测试：`tests/test_n2d_storyboard.py`。
- 历史问题总登记：`docs/audits/skill-system/issue-register.md`。
- I11-01的完整实施与CI证据来自Issue #453；I11-05、I11-06、I11-07和I11-10对应审查报告用于边界及历史结论复核。I11-01的Issue正文是其实施验收记录，本批没有将其误当作D7断言审查报告。

### 2.2 纳入测试函数清单

| 类别 | 测试函数 | 核对重点 |
|---|---|---|
| 任务与资源路由 | `test_five_phase_tasks_and_conditional_specialist_routes` | T01—T05必需资源、T02复杂空间条件、T03动作机制并行/排除、T03风格条件；发现T04 storyboard_artifact=true缺口 |
| 资源锚点与模板 | `test_retained_p11_modules_and_seven_templates_are_extractable` | M01/M07/M08/M09及七个模板锚点可提取；不证明模板语义或任务条件装配 |
| P10白模事实源 | `test_blocking_uses_p10_white_block_without_copying_template` | BLOCK引用P10唯一白模模板且不复制模板正文 |
| 技能正文隔离 | `test_formal_p11_skill_has_no_project_or_external_library_names` | P11纵向入口与references无作品名/外部旧库名称残留 |
| 场景/节拍/镜头/相位映射 | `test_synthetic_97_shots_18_scenes_and_many_to_many_phase_mapping` | 合成结构规模、引用完整性及phase→shot映射；发现phase fan-out未覆盖及shot/beat跨scene一致性缺口 |
| 摄影投影与在场状态 | `test_unknown_distance_offscreen_presence_and_projection_frames_are_preserved` | 未知距离、世界方向、画面左右、画外但在场状态不被推断改写 |
| 投影空值/最小值 | `test_camera_projection_empty_and_minimal` | 空/非对象camera拒绝；最小有效投影及distance=null允许 |
| 面板历史范围 | `test_unmapped_legacy_panel_range_is_not_guessed` | 不把SH001-SH005范围字符串猜成真实shot ID |
| 面板与剪辑边界 | `test_panel_boundary_cannot_create_edit_cut` | creates_cut=true触发PANEL_IMPLICIT_CUT |
| 状态事件原子性 | `test_atomic_state_event_preconditions` | 多字段事件前态冲突时不部分应用，初始状态不被原地修改 |
| 状态事件顺序 | `test_state_events_are_not_reordered_by_the_validator` | 输入乱序产生EVENT_ORDER_MISMATCH，不自动重排 |
| 未知前态 | `test_unknown_precondition_is_not_fabricated` | 当前状态未知时不猜测，返回STATE_PRECONDITION_UNVERIFIED；未覆盖已知状态但缺少from |
| 实例解析与事件原子性 | `test_unresolved_instance_does_not_partially_update` | 未解析实例不应用该事件；前一个独立有效事件仍保留 |
| 空故事板 | `test_empty_storyboard_does_not_pass` | 缺少scene/beat/shot时拒绝 |
| 双向事件引用 | `test_state_event_requires_bidirectional_shot_mapping` | event定位到shot但shot缺少事件反向引用时拒绝；未覆盖shot列出错误owner事件 |
| CLI结构校验 | `test_cli_validate_returns_machine_envelope` | CLI返回机器可读envelope、状态和coverage；不证明专业质量验收 |
| 项目查询 | `test_project_query_reads_explicit_storyboard_source` | 从显式state artifact读取故事板记录及scope；不验证媒体或写回行为 |

**纳入数量：17/17。** 本文件无排除测试函数。另读取并追踪了测试直接调用的`n2d_storyboard.py`及P11任务/资源解析接口；本批不扩大到其他测试文件或七个横向专业包的全部专业方法测试。

## 3. 规则—断言追踪判断

### 3.1 故事板对象与映射

| 规则 | 当前测试证据 | 结论 |
|---|---|---|
| shot属于一个scene，可引用一个或多个beat | 合成fixture的shot.scene_ref与beat_refs均有效；但所有被引用beat恰好属于相同scene | 引用存在性有覆盖；跨scene错配没有负例，见AUD-D7-041 |
| phase可映射一个或多个shot；一个shot可被多个phase引用 | fixture包含PH-1与PH-2都引用SH001 | 仅覆盖多phase→单shot；没有单phase→多shot正例，见AUD-D7-040 |
| 多个对象ID应精确解析，不猜测范围 | `_refs`、UNRESOLVED_SCENE/REFERENCE；legacy panel range负例 | 基础引用和面板范围有覆盖 |
| 空storyboard不能结构通过 | `test_empty_storyboard_does_not_pass` | 正反向覆盖直接有效 |
| 合成数量样例不能被解释为作品内容 | 测试注释明确说明97镜/18场仅是合成结构计数 | 边界表达正确；不构成作品剧情验收 |

### 3.2 摄影投影与世界状态分离

| 规则 | 当前测试证据 | 结论 |
|---|---|---|
| camera投影容器必须存在且非空；具体未知距离可保留 | 空/None/list/string拒绝；仅world_direction及distance=null可通过 | 直接正反例有效；AUD-D7-024已修复并保持resolved |
| 未知距离不应编造 | `distance=None`被保留 | 有直接断言 |
| 画外不等于离场 | instance.presence=present、visibility=offscreen保持 | 有直接断言；仅验证结构数据不被本函数改写，不验证真实摄影投影 |
| 摄影画面左右与世界方向不是同一事实 | 测试分别断言world_direction和screen_left_right字段 | 字段分离有覆盖；摄影几何/轴线专业质量仍由CAM专业审查，不由结构校验测试证明 |

### 3.3 面板、剪辑与P12边界

| 规则 | 当前测试证据 | 结论 |
|---|---|---|
| panel source_refs必须精确指向shot/phase/beat；历史范围不猜测 | legacy范围字符串触发UNRESOLVED_PANEL_SOURCE | 有负例 |
| 面板边界不能自动创建剪辑点 | creates_cut=true触发PANEL_IMPLICIT_CUT；合成基础面板creates_cut=false通过 | 有正反例 |
| panel可视化引用不能创建新镜头/状态/生成段 | M08明确职责边界；结构测试检查source refs及creates_cut | 有限结构覆盖；未测试真实面板内容语义或P12生成段映射，不作扩大结论 |
| projection_ref应引用存在的shot/phase | 实现校验类型与目标ID存在 | 当前测试没有独立覆盖projection_ref错误类型、未知ID或与source_refs不一致；本批未将“必须等同source_refs”列为已确认规则，故不新增问题 |

### 3.4 状态事件与事件顺序

| 规则 | 当前测试证据 | 结论 |
|---|---|---|
| event需绑定已存在instance及shot/phase定位 | `test_state_event_requires_bidirectional_shot_mapping`、合成有效样例 | 覆盖事件定位存在性和event→owner反向引用 |
| shot/phase列出的event也必须定位回该owner | 当前`validate`对shot/phase.state_event_refs仅检查event ID存在；没有验证事件的shot_or_phase_ref是否指回当前owner | 反向悬空引用缺口，见AUD-D7-042 |
| 多字段事件应原子应用 | `test_atomic_state_event_preconditions` | 前态冲突时所有字段均不写入；有效状态不被原地修改 |
| 事件必须明确前态、原因、后态及生效顺序 | TPL-STATE明示字段；apply_events文档约定`{from,to}` | 已覆盖未知当前值与乱序；已知当前值缺少from仍可被接受，见AUD-D7-043 |
| 未知前态不得推断 | `test_unknown_precondition_is_not_fabricated` | 仅覆盖current=None且transition无from；没有验证当前值已知但事件未提供from |
| 事件顺序不由文件/面板/生成段重排 | `test_state_events_are_not_reordered_by_the_validator` | 有直接负例，保持原有输入顺序语义 |
| 未解析实例不应用该事件 | `test_unresolved_instance_does_not_partially_update` | 有直接负例；该测试证明事件级隔离，不表示整个事件批次全局事务 |

## 4. 新增问题

### AUD-D7-040 — 动作相位映射多镜头的正向测试缺失

- 维度：D7；状态：confirmed；严重度：S2。
- 规则：N2D-P11-M07定义phase可映射一个或多个shot。
- 证据：`test_synthetic_97_shots_18_scenes_and_many_to_many_phase_mapping`构造PH-1→SH001、PH-2→SH001，只证明多个phase可映射同一shot；没有一个phase的shot_refs同时包含两个或更多不同shot的样例。
- 实现：`validate`逐phase检查shot_refs均存在且非空，没有阻止多shot引用，但当前测试未保护该合法形态。
- 影响：未来若错误增加一对一限制或改变phase映射实现，当前测试可能仍通过，导致长动作/跨镜相位映射能力退化。
- 建议整改：增加单phase→多shot正例，并保留多phase→单shot现有正例；不引入固定相位数或镜头数。
- 置信度：高。

### AUD-D7-041 — shot与其beat跨scene错配缺少负向测试

- 维度：D7；状态：confirmed；严重度：S2。
- 规则：N2D-P11-M07定义shot属于一个scene，并引用该场内一个或多个beat；scene/beat/shot是不同对象，不可互相替代。
- 证据：当前合成fixture中每个shot的scene_ref与其beat_refs所指beat.scene_ref恰好一致；没有将shot.scene_ref指向S01、beat_refs指向S02场次节拍的负例。
- 实现：`scripts/n2d_storyboard.py::validate`分别验证shot.scene_ref存在、beat_refs存在；没有比较shot.scene_ref与被引用beat的scene_ref。
- 影响：跨场节拍可能被错误挂到另一场镜头下，结构校验仍返回OK，破坏逐镜事实定位和后续面板/状态引用的场次上下文。
- 建议整改：为shot引用beat增加同scene正反例；若存在经确认的跨场例外，应由正式契约明示，而非默许所有跨scene引用。
- 置信度：高。

### AUD-D7-042 — shot/phase到state_event的反向引用一致性缺少校验

- 维度：D7；状态：confirmed；严重度：S2。
- 规则：TPL-STATE要求事件定位到镜/相位；shot/phase引用事件与event定位owner必须相互一致。
- 证据：`test_state_event_requires_bidirectional_shot_mapping`只删除事件owner（SH001）的state_event_refs，验证event→shot反向引用缺失会报错。没有测试SH002也列出EV-1、但EV-1的shot_or_phase_ref仍指向SH001的情况。
- 实现：shot/phase循环调用`_refs`只验证事件ID存在；event循环只验证其指定owner是否含有该event ID；不会扫描并拒绝其他shot/phase的错误引用。
- 影响：同一事件可能在错误镜头/相位被挂载，造成分镜状态定位和下游面板/生成段接线歧义。
- 建议整改：增加shot侧和phase侧错误owner引用负例；校验每个state_event_ref的owner与事件定位一致，且事件只在其正式定位owner被引用（若契约允许多owner，应先明示多定位规则）。
- 置信度：高。

### AUD-D7-043 — 已知状态下省略事件前态仍可应用，测试缺少负例

- 维度：D7；状态：confirmed；严重度：S2。
- 规则：TPL-STATE要求事件字段表达“前态｜可见动作/原因｜后态”；M07规定前态必须来自场入口或此前已确认事件，不能省略后直接将后态当作已确认状态。
- 证据：`test_unknown_precondition_is_not_fabricated`构造当前holder=None、transition只有to=B，验证未知值不被猜测；没有构造当前holder=A但transition仍只有to=B的情况。
- 实现：`apply_events`只要求transition含`to`；当current字段已知且transition未提供`from`时，既不记conflict也不记unknown，直接写入to值。
- 影响：缺少明确前态依据的事件可被应用，削弱状态事件的可追溯性及前后事件一致性检查。
- 建议整改：增加“已知当前值但缺少from”的负例，并确认正式事件是否必须逐字段提供from；如允许有依据的省略形式，需在TPL-STATE/接口契约中明确并由测试覆盖，不能默认放行。
- 置信度：高。

### AUD-D7-044 — P11-T04 storyboard_artifact=true条件资源装配缺少测试

- 维度：D7；状态：confirmed；严重度：S2。
- 规则：P11纵向T04规定交付包含生产故事板/剧情推演格/线稿卡/人工预演附件时必须读取M08及对应模板；仅文字分镜时storyboard_artifact=false，不装配M08。任务定义为T04在storyboard_artifact=true时条件装配`n2d-p11-m08`。
- 证据：`test_five_phase_tasks_and_conditional_specialist_routes`的contexts只为T04传入`storyboard_artifact=False`，并断言基础资源；没有以true调用T04并断言M08装配，也没有成对断言false时排除M08。
- `test_retained_p11_modules_and_seven_templates_are_extractable`证明M08锚点和模板可提取，但不证明T04条件路由会装配它。
- 影响：用户明确要求故事板/预演交付时，T04可能未装载M08而测试仍通过；或后续误将M08变成无条件资源而无负例保护。
- 建议整改：为T04增加storyboard_artifact=true/false成对任务级资源断言，true应装配M08，false应排除M08；不改变M08条件调用原则。
- 置信度：高。

## 5. 历史问题复核

| 问题 | 历史状态 | 本批复核 |
|---|---|---|
| AUD-D7-024 | resolved / S2 | 当前`validate`拒绝空camera对象，`test_camera_projection_empty_and_minimal`包含空对象及非对象负例，同时允许仅world_direction及distance=null的最小投影；保持resolved |
| AUD-D4-004 | resolved / S2 | 当前P11-T02已装配M07，历史资源漏载不在本批重新打开 |
| AUD-D4-010 | resolved / S1 | 本批不重新审查前置任务状态/资源继承问题 |
| AUD-D7-002 | needs_research / S1 | 本批仅完成P11纵向故事板/状态/摄影投影测试文件限定审查；P11横向专业包测试、P12—P14及其余测试断言仍待后续批次 |
| AUD-D7-038/039 | confirmed / S2 | 属I11-10 P10问题，本批不重复审查、不变更状态 |

未发现AUD-D7-024回归；不将其重新登记为新问题。

## 6. 覆盖边界与未执行项

- 完成：`tests/test_n2d_storyboard.py`全部17个测试函数的静态语义审查。
- 完成：P11纵向技能、M07/M08/TPL-SHOT/TPL-STATE/TPL-PANEL、世界状态接口、CAM摄影核心/几何规则、任务定义及机械实现的交叉核对。
- 完成：场/节拍/镜/相位、摄影投影、面板/剪辑边界、状态事件、CLI与项目查询的正反例覆盖核对。
- 未执行：Python测试运行、CLI实跑、项目工作线辅助核验、GitHub Actions CI。
- 未执行：真实项目故事板检查、真实摄影/空间投影盲测、真实面板图像生成、实际视频/动作连续性及媒体验证。
- 未执行：P11七个横向专业包各自的专业方法测试全量审查；P12—P14测试审查。
- 未执行：任何技能/脚本/schema/测试/fixture/项目文件修改。
- 报告状态保持`reviewed_static_partial`；不能将结构测试源码审查描述为测试通过、CI通过或专业/媒体质量通过。

**本批结论：** 当前测试保护了P11故事板的主要基础结构、摄影投影空值边界、面板剪辑边界和状态事件原子性；新增AUD-D7-040至AUD-D7-044五项S2覆盖缺口。仅记录证据与整改建议，不改变执行行为。
