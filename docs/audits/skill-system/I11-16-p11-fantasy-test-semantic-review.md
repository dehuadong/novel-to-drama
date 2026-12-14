# I11-16：P11 FANTASY玄幻与超自然专业方法测试断言语义审查（D7）

- 审查状态：`reviewed_static_partial`
- 审查基线：`1c41c3aeaba064b2600d4acd06c8924e7bbc983c`
- 审查分支：`audit/i11-16-fantasy-test-review`
- 对应工单：[#483](https://github.com/dehuadong/novel-to-drama/issues/483)
- 目标集成分支：`implementation/p11-specialist-integration`

## 1. 结论摘要

本批完成P11横向FANTASY专业包D7静态语义审查，沿正式入口、M01—M07、T01—T03、条件资源、注册依赖、共享模板及事实源契约追踪到机械装配实现和活动测试。

- FANTASY任务/资源注册、条件依赖及基础装配测试总体可追踪；未发现新的已确认资源注册/装配漏载。
- 现有测试能够验证给定上下文后的机制任务组合路由、资源条件装配、章节切分、依赖闭包、资源唯一性、模板来源及兄弟任务隔离。
- 但这些断言主要验证“给定条件后加载了什么”，不能证明执行者能依据剧本/世界规则正确识别超自然机制、设计术法因果、保持能量与状态连续、选择摄影/空间表达，或遵守跨专业事实源和授权边界。
- 新增AUD-D7-069—077，全部`confirmed / S2`。九项均为测试语义覆盖缺口，不代表FANTASY专业方法本身已被证明错误。

## 2. 审查依据与范围

### 2.1 规范与基线

- `AGENTS.md`：技能开发的Issue、分支、PR、验收与双确认规则；本批不得擅自修改执行行为。
- `docs/standards/skill-system-comprehensive-audit-framework.md`：重点采用D4资源装配、D5专业规则一致性、D6职责/事实源、D7测试有效性审查。
- `docs/implementation/p11-combat-specialist-skills-design.md`：八包已确认设计依据。
- I11-12 ACT/CAM/BLOCK、I11-13 EDIT、I11-14 REAL、I11-15 MARTIAL报告：只核对FANTASY跨包接口，不重复其专业方法审查。
- 起始提交：`1c41c3aeaba064b2600d4acd06c8924e7bbc983c`。

### 2.2 正式入口、模块与资源

完整读取`.agents/skills/fantasy-combat-design/SKILL.md`及其专业资源：

| 模块 | 规则范围 | 核对重点 |
|---|---|---|
| M01 `core.md` | 机制判定、构思因果、节奏/负载、术法生命周期、空间尺度、事实边界 | 剧本/世界规则依据、触发/对象/结果、不得补造能力与胜负 |
| M02 `spell-and-energy.md` | 能量形态、元素材质、视觉签名、附着/释放/持续 | 来源、媒介、作用对象、可见因果、前后态 |
| M03 `camera-and-close-action.md` | 玄幻镜头意图、运镜、近身法武、防守反馈 | 摄影职责、机位/路径/可见性、近身方法适用边界 |
| M04 `scale-and-domains.md` | 尺度、几何、领域、召唤与巨化 | 空间参照、领域规则、实体身份与位置连续 |
| M05 `battlefield.md` | 阵营可读性、连续位移、群体规模/压力、形态变化、长镜头 | 群体身份/位置/状态、位移机制、持有与形态连续 |
| M06 `arsenal.md`、`presets.md` | 法宝/神通/招式索引、角色签名、场景/视觉风格候选 | 候选不得成为人物能力、资产或场景事实 |
| M07 `templates-and-review.md` | 模板映射、专业审查、诊断/授权修订/复验 | T02/T03只读、授权、责任源及复验闭环 |

同时完整读取入口引用的群剑与大型法阵、水墨VFX、终极阵法/法相组合、CAM通用摄影核心、TPL-VFX、共享动作构思与负载、世界状态契约及跨专业审查契约。

### 2.3 任务、注册及共享事实源

核对`task-definitions.json`中FANTASY-T01/T02/T03必需资源和条件资源、`resource-registry.json`中的资源路径/锚点/依赖，以及`scripts/n2d_resources.py`的条件判定、依赖闭包与任务装配。

三个任务均要求任务锚点、M01、M07；术法、状态、摄影、尺度、阵法、群战、法宝、预设、审查和回退资源由条件上下文装配。三项任务采用相同专业条件资源矩阵，任务职责差异由技能方法与M07交付审查约束表达。

共享边界核对包括：专业包可以提出状态变化，正式状态由P11-M07确认维护；动作构思先确定事件与因果，不强制攻防/命中/伤害；CAM、BLOCK、EDIT分别负责摄影、空间调度和切点；P10、P12、P13分别负责资产事实、生成段/模型表达和声音实现。

## 3. 测试文件盘点

### 3.1 文件级盘点

| 测试文件 | 函数总量 | 本批审查 |
|---|---:|---|
| `tests/test_n2d_resources.py` | 86 | 全文件函数盘点；FantasyResourceTests的6个函数逐项审查 |
| `tests/test_p11_specialist_integration.py` | 8 | 全部函数盘点，定向审查机制组合、资源装配、VFX模板、依赖闭包及兄弟任务隔离 |
| `tests/test_n2d_storyboard.py` | 17 | 全部函数盘点，定向审查纵向T03机制路由和模板资源接口 |
| `tests/test_n2d_validation.py` | 48 | 全部函数盘点，定向审查横向入口锚点及P11纵向任务边界 |

数量是源码静态盘点结果，不代表本批执行过这些测试。

### 3.2 FANTASY专属六项测试

| 函数 | 实际保护 | 语义覆盖判断 |
|---|---|---|
| `test_independent_tasks_and_source_coverage` | T01—T03独立任务、基础资源、全条件模块可装配、分段资源拼接无缺口/重叠 | 资源/章节完整性，不验证专业方法 |
| `test_camera_section_boundaries` | action_camera、protective_feedback、close_action章节条件边界；远程场景不装近身扩展 | 资源边界，不验证镜头可达/可读/因果 |
| `test_presets_and_artifact_are_independent` | 角色签名、场景预设、视觉风格、法宝资源16种布尔组合 | 资源独立性，不验证候选是否成为事实 |
| `test_scale_and_battlefield_branches` | 尺度、阵法、水墨、终极阵法、群战、位移、形态变化、长镜头条件分支 | 资源组合，不验证空间/群体/状态语义 |
| `test_state_review_and_recovery` | 状态条件装配M07/TPL-STATE/契约；审查/回退装配共享资源 | 契约装配，不验证只读/授权/复验行为 |
| `test_invalid_decisions_and_broken_section_links` | 非法上下文类型、锚点缺失/重复、依赖缺失/循环拒绝 | 机械负例，不验证专业内容判断 |

### 3.3 集成及跨阶段测试

**`test_p11_specialist_integration.py`：8个函数全部盘点。**

- `test_vertical_t03_all_mechanisms_compose_without_mutual_exclusion`：给定real_action/martial_action/fantasy_action上下文，验证三类任务可单独路由或混合组合，摄影单独请求不装动作专业包。
- `test_specialist_tasks_load_their_actual_core_and_conditional_methods`：验证FANTASY-T01在spell_energy、persistent_effect、dynamic_state、action_camera、camera_geometry条件下装配对应资源。
- `test_static_vfx_asset_and_ordinary_action_do_not_trigger_fantasy_or_combat`：验证P10静态VFX资产和普通动作不触发FANTASY/动作专业任务。
- `test_action_and_vfx_templates_have_single_extractable_sources_and_real_consumers`：验证TPL-ACTION/TPL-VFX唯一正本、片段和消费者装配。
- `test_assembled_resources_are_unique_and_dependency_closure_is_resolved`：验证资源唯一及依赖内容可解析。
- `test_specialist_task_outputs_do_not_dispatch_sibling_task_execution`：验证独立任务不会自动派发兄弟任务。
- 其余两个函数主要保护纵向T02的ACT/BLOCK/CAM交接及旧模块/注册边界，作为接口背景核对，不视为FANTASY方法测试。

**`test_n2d_storyboard.py`：17个函数全部盘点。**

- `test_five_phase_tasks_and_conditional_specialist_routes`验证纵向T03给定上下文下的FANTASY路由、机制排除及混合组合。
- `test_retained_p11_modules_and_seven_templates_are_extractable`涉及P11模板提取边界。
- 其余15个函数主要属于故事板结构、状态事件、摄影投影、面板边界、CLI/项目查询等I11-11已审查范围；本批不重复审查。

**`test_n2d_validation.py`：48个函数全部盘点。**

定向核对横向专业入口存在性、入口锚点缺失/重复、frontmatter/链接及P11五个纵向任务边界。它们保护技能入口注册和纵向任务数量，不验证FANTASY机制识别或M01—M07专业语义。其余属于P0—P10项目门槛和其他阶段验证，排除在本批方法审查之外。

## 4. 规则—断言追踪判断

| 专业规则 | 正式依据 | 当前测试保护 | 缺少的语义断言 |
|---|---|---|---|
| 机制分流 | FANTASY入口/M01机制边界、REAL/MARTIAL定义 | T03布尔上下文单选/混合路由 | 从剧情事实/能力规则区分超自然、普通身体、武侠物理动作；题材/服饰/画风不构成机制证据 |
| M01核心因果 | M01构思、事实分层、术法生命周期 | 核心资源存在、任务装配 | 目的/触发/对象/结果因果链；未知能力/消耗/冷却/伤害不得补造；非战斗和无攻防场景合法性 |
| M02术法与VFX | M02能量形态、媒介、附着/释放/持续；TPL-VFX | 条件装配、模板锚点/文本 | 能量/实体运动区别、媒介/锚点、传播方向、实际结果、持续/结束和前后态；颜色/材质不推导能力或破坏事实 |
| M03摄影/近身 | M03五项摄影意图、CAM摄影几何/光学/运镜 | 章节选择、CAM与SHOT装配 | 摄影机路径与人物/术法路径分离；机位可达、遮挡/轴线、主体和因果可见；远程术法不误触发近身方法 |
| M04尺度/阵法 | M04尺度/几何/领域；群剑、阵法、水墨、终极阵法资源 | 条件资源组合和依赖闭包 | 参照与边界、阵眼/层级/作用范围、召唤实体与人物巨化区分；风格表现不能生成世界规则 |
| M05群战 | M05阵营可读性、位移、规模/压力、变形、长镜头 | 对应资源及BLOCK/CAM/TPL-SPACE/TPL-STATE装配 | 画内外数量/身份、位移机制、增援/撤离依据、变形身份/持有连续、长镜头群体状态承接 |
| M06法宝/预设 | M06法宝/招式索引、角色签名/场景/视觉预设 | 四类资源独立组合 | 候选名称不赋予能力；原型不复制身份/履历；预设不新增拓扑、材质、天气、地标或破坏状态 |
| M07/T02/T03 | M07、TPL-VFX、世界状态/专业审查契约 | M07/审查/回退资源装配 | 只读诊断/审查；明确授权后局部修订；越界写回拒绝；M07确认状态；影响分析、责任源回退及原任务复验 |
| 跨专业事实源 | 世界状态、CAM/BLOCK/EDIT职责及专业审查契约 | 共享资源装配、兄弟任务隔离 | 合成场景中的事实源、判据所有权、问题责任源、写回权限与复验顺序 |

这些缺口不要求把艺术质量伪装成数值评分。应测试可判定的事实约束、适用边界、状态/责任一致性和专业规则正反例；审美选择仍保留专业判断。

## 5. 新增问题清单

| 编号 | 维度 | 状态/严重度 | 问题 |
|---|---|---|---|
| AUD-D7-069 | D7 | confirmed / S2 | FANTASY机制分流缺少从正式剧本/能力事实出发的语义正反例 |
| AUD-D7-070 | D7 | confirmed / S2 | M01核心构思缺少世界规则、能力边界与术法因果合成测试 |
| AUD-D7-071 | D7 | confirmed / S2 | M02术法生命周期/能量/VFX缺少媒介、作用、持续和状态语义测试 |
| AUD-D7-072 | D7 | confirmed / S2 | M03玄幻摄影与近身表现缺少镜头情境级方法正反例 |
| AUD-D7-073 | D7 | confirmed / S2 | M04尺度、领域、巨物及阵法缺少空间/规则语义测试 |
| AUD-D7-074 | D7 | confirmed / S2 | M05群战、超自然位移、形态变化及长镜头缺少连续性合成测试 |
| AUD-D7-075 | D7 | confirmed / S2 | M06法宝/招式/角色与场景预设缺少事实边界测试 |
| AUD-D7-076 | D7 | confirmed / S2 | FANTASY-T02/T03缺少只读、授权修订、状态写回及复验闭环测试 |
| AUD-D7-077 | D7 | confirmed / S2 | FANTASY跨专业事实源、判据责任方及授权写回边界缺少合成场景测试 |

## 6. 历史问题与范围边界

- AUD-D7-045—049（ACT/CAM/BLOCK）、050—055（EDIT）、056—061（REAL）、062—068（MARTIAL）维持原状态；本批不修改其登记。
- AUD-D7-002继续`needs_research / S1`。I11-16仅完成FANTASY限定范围，P12—P14及D7整体仍未完成。
- 未发现新的已确认FANTASY资源注册/装配漏载；现有机械测试在其声明范围内有效。
- 九项新增发现均为测试覆盖缺口，不是FANTASY方法错误、模型效果失败或媒体验证结论。

## 7. 验证边界与未执行项

本批仅静态读取技能/参考资源、任务定义、资源注册、共享契约、机械装配实现和测试源码/断言。**未运行**：
- Python测试或unittest/pytest；
- CLI或项目辅助核验；
- CI或GitHub Actions；
- 真实项目术法设计/诊改/审查演练；
- 真实模型调用、图像/视频生成或媒体检查；
- 摄影机位、特效、群战或场景实际制作验证。

报告状态保持`reviewed_static_partial`。源码静态阅读不代表测试在运行环境执行通过；没有真实媒体，不对术法渲染、运动、摄影、冲击或成片质量作通过声明。

## 8. 最终结论

I11-16已完成Issue #483范围内的FANTASY D7静态语义审查。现有测试可守住给定上下文后的任务路由、条件资源装配、模板来源和依赖闭包；但不足以证明机制判断、术法因果、能量/状态连续、摄影/空间/群战方法、候选预设事实边界及T02/T03授权闭环正确执行。

新增AUD-D7-069—077，全部confirmed/S2。后续整改应按独立任务建立小型合成场景与可判定正反例，不以字符串、关键词、模块长度或资源ID代替专业方法测试；不对艺术质量伪造自动评分，也不把案例中的固定比例、秒数或镜头配额升级为项目硬规则。

本报告不授权修改技能正文、任务定义、资源注册、实现代码、测试、fixture、Schema或作品内容。后续整改须另行形成设计并取得用户授权。
