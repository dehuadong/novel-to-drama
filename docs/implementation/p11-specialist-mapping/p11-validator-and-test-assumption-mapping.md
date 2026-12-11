# I01-E-05 校验器、编号假设与测试覆盖映射

## 1. 批次定位与范围

- 父工单：Issue #244；父批次：I01-E；子批次：I01-E-05。
- 目标：盘点当前技能结构校验、任务/资源装配测试、项目阶段验收、路由回归、产物/状态/依赖校验及其编号/正则/目录数量假设；明确哪些检查属于技能开发CI、哪些属于创作项目手动验证；映射八包完整ID新增后会遇到的覆盖缺口。
- 本批依赖E-01至E-04字段、状态、注册、锚点映射；只做代码/测试/校验职责映射，不修改任何校验器、测试、CI或项目文件。
- 集成基线：`75466f2a9a8513ac393fc8ce0e108a18da8c934b`；实施分支：`implementation/p11-i01-e05-validator-test-assumptions`。
- 交付：`docs/implementation/p11-specialist-mapping/p11-validator-and-test-assumption-mapping.md`。

## 2. 证据基线

| 来源 | Blob SHA | 核对范围 |
|---|---|---|
| `scripts/n2d_validation.py` | `b6e7384ca30a4424c3c6bc4621d6cdca724ab9ce` | PHASES/TASKS/PROMPT_OUTPUTS、项目状态、任务、产物、技能入口、阶段输出、依赖和命令边界 |
| `scripts/validate_skills.py` | `3de0e2514c488ee7af17dec190ad8f6c6f6f2029` | 技能校验命令入口（薄包装器） |
| `scripts/n2d_resources.py` | `f52f3ada202e67c4b961f7e64c0d884e5bf3b127` | task/resource索引、条件装配、锚点提取与依赖 |
| `tests/test_n2d_validation.py` | `8cb2bc41db91264df0b9a87e04a47c62b0ba64b5` | 阶段、任务、产物、入口/交付、技能结构校验 |
| `tests/test_n2d_configured_validation.py` | `e85fec42283abb517cb4161cba57188a9ea88958` | production配置模式与P10—P14阶段输出依赖 |
| `tests/test_n2d_resources.py` | `043b7ec9a5567387bfa1780d18f374b0916b5559` | 资源/任务装配、条件、嵌套模板、注册引用 |
| `tests/test_module_reference_policy.py` | `ee5949a72027ba1dcbe9230922dcf0f1370afb95` | 完整ID、任务ID、模块锚点唯一性正则 |
| `tests/test_skill_routing_consistency.py` | `47c349b0dcbf9e045b2c025d97e26b3a5528037f` | 纵向路由、横向模块索引、技能description数量 |
| `tests/test_cross_stage_skill_routing.py` | `3d15034ebf00e1271d4021411bc961410e09399c` | 自然语言路由、入口/任务/模块定位、回退/恢复顺序 |
| `tests/fixtures/cross_stage_skill_routing_cases.json` | `6f233e4c0ed299d64b1ce8fc749a727d25b48d26` | 当前33个跨阶段路由场景 |
| `tests/test_p10_p12_artifact_routing_acceptance.py` | `0ee6524989b23a8703714683da20ff1dce6a2c98` | P10—P12真实项目样式产物/状态/引用/原任务恢复及P11 T01—T05资源装配 |
| `tests/test_n2d_build_relations.py` | `e5e922ddf358948ea51be96f6cec3070b9b7deee` | 显式依赖、affected传播和只读诊断 |
| `tests/test_n2d_resource_versions.py` | `2d21a78cd31d5c89a2620bed91efb8ae97de50d7` | 当前图像资源版本引用；非P11 task/resource锚点验证 |
| `task-definitions.json` | `97930832480d769a4d120708c8773cb0337f823d` | P11 T01—T05任务定义 |
| `resource-registry.json` | `6e937d4bc1a06d3e343181b75fb0614785ead28e` | 当前P11模块/模板资源 |
| `project-template/00-project/task-log.json` | `60100948afd331ae6e0a741e282424c380dd75ad` | 项目任务日志预置锚点 |
| `workflow-anchors.md` | `aeff29912fd58b710dc822e6a00a398decd83ca2` | P0—P14纵向阶段/任务范围及阶段技能映射 |
| `phase-validation-spec.md` | `50d4f9aa65f16a5f00a8d6a0e4fda13fc16ad0e9` | 阶段验收/状态与技能开发CI职责分离 |

## 3. 当前三类验证层必须分开

| 验证层 | 当前入口/工具 | 负责对象 | 执行场景 | 不负责 |
|---|---|---|---|---|
| 技能结构与入口检查 | `scripts/validate_skills.py`包装`n2d_validation.skills_cli/validate_skills` | `.agents/skills/*/SKILL.md` frontmatter、name/目录一致、已知技能入口锚点、Markdown引用、任务锚点重复 | 技能开发检查/CI | 不验收作品内容、镜头质量、项目P11阶段状态 |
| 任务/资源机械装配测试 | `n2d_resources.py`及`tests/test_n2d_resources.py`等 | task-definitions、resource-registry、任务条件、资源依赖、锚点提取和专业资源内容 | 技能开发测试/CI | 不代替项目内容审查或用户验收 |
| 项目阶段/产物验证 | `n2d_validation.Validator`、`validate_configured`、项目检查命令 | project-manifest、artifact-manifest、task-log、阶段输入/输出、任务状态、文件标记和显式产物依赖 | 创作项目中按任务手动运行的机械核验 | 不是技能开发CI；不判断专业方法是否充分，不代替专业审查或用户验收 |

`scripts/validate_skills.py`本身只有命令包装逻辑；技能校验规则实际位于`n2d_validation.py::validate_skills`。不能把项目创作时的阶段核验命令包装成CI，也不能把CI通过当作作品专业验收。

## 4. n2d_validation.py现有硬编码与P11差异

### 4.1 阶段任务范围

当前`TASKS`常量按纵向阶段列出必需任务，其中P11固定为`N2D-P11-T01`至`N2D-P11-T04`（4项），缺少已定义的`N2D-P11-T05`。但以下现有来源都定义/使用五项P11主协调任务：

- storyboard-development/SKILL.md：T01—T05；
- workflow-anchors.md：完整范围`N2D-P11-T01`—`N2D-P11-T05`；
- task-definitions.json：存在`N2D-P11-T01`—`N2D-P11-T05)，T05 definition_version=1，依赖T04；
- tests/fixtures/cross_stage_skill_routing_cases.json：RT-13整场P11重跑明确包含T01—T05；
- tests/test_p10_p12_artifact_routing_acceptance.py：对T01—T05逐项执行task资源装配断言。

但：
- `n2d_validation.py::TASKS["P11"]`只要求T01—T04；
- `project-template/00-project/task-log.json`只预置P11-T01—T04；
- `test_n2d_resources.py::test_workflow_navigation_lists_complete_task_ranges`仅检查P12/P13/P14任务范围，不检查P11；
- `tests/test_n2d_validation.py`没有对应P11-T05缺失/完成状态测试。

**结论：** P11纵向主任务T05是已定义的协调任务，但当前项目任务校验器和项目模板日志未覆盖。该问题必须在后续正式接线中修正；不得删除T05来迁就现有硬编码。

### 4.2 横向专业任务不能全部加入纵向必需任务清单

八包目标包括七个横向专业包、21个专业任务ID，均属于P11业务阶段，但不是每个P11项目/每场都必然调用所有专业能力。

当前`validate_tasks()`对`TASKS[phase]`中的每项要求task-log恰好一条；当阶段accepted或ready_for_review时，所有这些任务都必须completed。因此若把21个横向任务直接并入`TASKS["P11"]`，会错误地要求每个P11项目无条件完成ACT/CAM/BLOCK/EDIT/REAL/MARTIAL/FANTASY全部任务，违背条件调用和独立专项修订设计。

未来应区分：
- P11纵向主任务T01—T05：阶段级任务范围，按现有项目任务日志追踪；
- 横向专业任务：只有实际被调用/授权执行的任务才进入执行记录，不能把未触发的专业任务视为漏做；
- 横向任务的记录和校验机制需由I01-F/正式实施设计确定，不在本批新增第二套任务日志或自动任务调度器。

## 5. 技能入口校验的当前假设

### 5.1 validate_skills()当前行为

- 遍历`.agents/skills/*/SKILL.md`，检查Frontmatter有name/description且name等于目录名。
- 只有当前十个已知技能目录在`expected_entries`字典中有入口锚点必需项。
- 新增横向技能目录如果不在字典中，仍会做frontmatter/链接检查，但不会强制要求其`N2D-ENTRY-P11-{PACK}`入口锚点。
- 任务锚点重复检查正则为标题`### N2D-Pnn-Tnn`，不能识别`### N2D-P11-ACT-T01`等完整专业任务ID。
- 该函数不读取task-definitions/resource-registry，不核对专业模块资源注册，也不检查专业入口与task-definitions.entry是否一致。

### 5.2 技能数量与入口测试

`test_skill_routing_consistency.py`当前：
- `VERTICAL_ROUTES`保留15个纵向阶段、每阶段一个纵向技能/入口的映射；
- 检查workflow-anchors与总控的15行纵向映射；
- 硬编码要求`.agents/skills/*/SKILL.md`恰好10个；
- 模块索引只扫描`N2D-P1[0-4]-Mnn`，按阶段映射到单个技能目录。

新增七个横向技能后，技能目录总数将不再是10；但纵向15阶段映射仍应保持15行，P11仍由storyboard-development承担纵向协调。横向专业入口必须独立登记/测试，不能把它们加入VERTICAL_ROUTES伪装成新的纵向阶段。

## 6. 完整专业ID与当前正则不兼容清单

| 文件/函数/测试 | 当前识别格式/假设 | 新八包完整ID影响 | 责任批次 |
|---|---|---|---|
| `n2d_validation.validate_skills`入口字典 | 当前storyboard-development只有`N2D-ENTRY-P11` | 七个新skill没有必需entry校验 | 正式接线 |
| `n2d_validation.validate_skills`任务唯一性正则 | `N2D-P\d+-T\d{2}` | 不识别`N2D-P11-ACT-T01`等 | 正式接线 |
| `n2d_validation.TASKS` | 每阶段单一纵向任务ID格式 | P11缺T05；不能把21个横向任务作为必需阶段任务 | 正式接线 |
| `test_module_reference_policy.test_registered_task_ids_match_their_phase` | `^N2D-{phase}-Tnn$` | 新专业任务ID（如`N2D-P11-ACT-T01`）不匹配 | 正式接线 |
| `test_module_reference_policy.test_registered_module_anchor_definitions_are_unique` | `N2D-Pxx-Mnn` | 新专业模块锚点（如`N2D-P11-REAL-M01`）未进入唯一性/注册核对 | 正式接线 |
| `test_skill_routing_consistency.test_all_ten_skill_descriptions_are_single_line_and_nonempty` | 目录数固定10 | 新增七个技能后必然失败 | 正式接线 |
| `test_skill_routing_consistency.test_every_module_anchor_in_horizontal_index_resolves` | `N2D-P1[0-4]-Mnn`且每阶段映射单skill | 新专业模块锚点不会被扫描，映射到P11主技能也不正确 | 正式接线 |
| `test_n2d_resources.test_skill_task_and_module_anchors_precede_headings` | 旧式`N2D-Pxx-T/Mnn` | 新专业任务/模块锚点未被完整检查 | 正式接线 |
| `test_n2d_resources.test_p12_p13_p14_task_and_module_registration` | 专测P12/P13/P14 | 没有覆盖七个新P11专业包任务/模块的注册和资源读取 | 正式接线 |
| `test_cross_stage_skill_routing` | entry为`N2D-ENTRY-Pnn`；task为`N2D-Pnn-Tnn` | 不接受`N2D-ENTRY-P11-ACT`及`N2D-P11-ACT-T01` | 正式接线 |
| `test_cross_stage_skill_routing.test_routes_follow_declared_stage_skill_mapping` | 仅从workflow-anchors纵向阶段表取入口 | 横向入口不应伪装成纵向阶段行，需要独立索引/路由映射 | 正式接线 |
| `test_cross_stage_skill_routing` fixtures | 固定33个RT案例，只有当前10个技能 | 缺少直接进入ACT/CAM/BLOCK/EDIT/REAL/MARTIAL/FANTASY的自然语言案例 | 正式接线 |
| `n2d_resources.extract`下一锚点正则 | 旧式`N2D-Pxx-Tnn/Mnn` | 多模块共文件时不识别新专业包锚点边界 | E-04已映射；实际代码改动留正式接线 |
| `n2d_validation.validate_artifacts` | 阶段产物标记`N2D-Pnn` | 这是阶段级artifact标记，不应改成每个横向专业包独立阶段 | 保留现有阶段语义 |

## 7. 现有测试职责与覆盖矩阵

| 测试文件 | 当前覆盖 | 对八包的缺口/边界 |
|---|---|---|
| `test_n2d_validation.py` | 阶段状态、P0任务/产物、输入依赖、artifact标记/depends_on、P10入口/交付、技能frontmatter/引用 | P11 T05未进入任务范围；无横向专业任务可选记录/状态测试；无专业entry校验测试 |
| `test_n2d_configured_validation.py` | production配置模式、P10/P11入口、P10—P14 phase output及上游依赖版本 | 不测试七个横向P11技能入口；保持阶段级输出，不新增横向artifact type |
| `test_n2d_resources.py` | 当前P11旧T01—T05及条件装配、P11/P12嵌套模板、所有注册任务资源ID存在、P12—P14注册 | 需新增横向任务的真实资源装配、条件正反、共享资源触发及完整ID测试 |
| `test_module_reference_policy.py` | 旧式任务ID/模块锚点完整性和唯一性 | 需扩展到专业包后缀完整ID，同时继续保留旧阶段ID检查 |
| `test_skill_routing_consistency.py` | 纵向15阶段映射、当前技能数量、P10—P14模块索引 | 需将纵向路由与横向P11专业入口分别测试 |
| `test_cross_stage_skill_routing.py` | 33个跨阶段自然语言路由、入口/任务/模块存在、回退顺序、原任务恢复 | 需增加七包直接入口、混合场并行、纯负向不触发及新完整ID案例 |
| `test_p10_p12_artifact_routing_acceptance.py` | P10/P11/P12产物引用、版本、回退恢复、P11 T01—T05旧资源装配 | 需在正式包落盘后补充专业包修订对P11主产物/P12消费者的影响链 |
| `test_n2d_build_relations.py` | 显式引用/依赖、循环、selector、affected只读和版本变化 | 已覆盖通用接口；不代表P11状态事件语义Schema已校验 |
| `test_n2d_resource_versions.py` | 当前图像资源固定版本引用 | 不覆盖P11技能模块锚点/任务注册版本 |
| `test_n2d_resources.py::test_workflow_navigation_lists_complete_task_ranges` | 当前断言P12/P13/P14任务范围 | 应补P11 T01—T05的纵向任务范围检查；不把横向任务混入纵向范围 |

## 8. P11阶段产物验收不应被横向任务数量改变

- `PROMPT_OUTPUTS["P11"] = "storyboard"`：P11阶段主产物仍为storyboard。
- `validate_prompt_delivery()`按`phase_anchor=N2D-P11`和`artifact_type=storyboard`检查P11主产物存在、非空及上游版本依赖。
- `validate_phase_inputs()`检查P11进入所需的P9剧本和P10视觉资产输入。
- 横向ACT/CAM/BLOCK/EDIT/REAL/MARTIAL/FANTASY的任务输出是P11主分镜的专业内容/修订，除非正式设计另有明确独立产物契约，不应擅自创建七种phase-level artifact type。
- 横向任务完成/未触发与P11阶段是否ready_for_review/accepted是两个不同判断；阶段验收仍看P11主产物、阶段任务、专业审查证据及用户验收要求。
- `validate_artifacts()`中的`N2D-PHASE`标记用于纵向阶段产物归属；不能把`N2D-P11-ACT`等专业入口误写成新阶段anchor。

## 9. 未来测试设计的最低覆盖要求（非本批实施）

| 测试组 | 正向断言 | 负向断言 |
|---|---|---|
| 纵向P11协调 | T01—T05完整存在，主入口唯一，任务日志/校验器一致 | 不把七个横向包当成新阶段 |
| 横向独立入口 | 七个entry、description、完整task/module锚点与对应skill文件唯一匹配 | 不能从P11主入口漏路由，也不能只凭模块简称调用 |
| 横向任务注册 | 21个任务完整ID、entry、phase=P11、资源引用全部存在 | 不允许裸T01/M01或错误包前缀 |
| 条件资源装配 | 每个专业任务的required/conditional/context_choices按触发事实正反分支验证 | 未触发专业包不装配；必需决策缺失fail closed |
| 共享资源 | 资源存在、唯一责任、被所有适用消费者引用 | 不重复注册多个共享正本，不强制无关场景读取 |
| 锚点提取 | 新完整ID精确提取、父模块嵌套模板、共文件边界 | 不跨模块串读，不漏内部必读模板，不重复装配 |
| 任务日志 | 纵向主任务与实际调用的横向任务记录可区分 | 未调用的横向任务不被当作缺失任务；已调用任务不能无证据标completed |
| 项目产物 | P11仍登记storyboard主产物并引用正确上游版本 | 不为每个横向包新增一个伪阶段产物类型 |
| 跨阶段影响/恢复 | P10/P11/P12显式引用和原任务恢复路径正确 | 不自动推断影响、不全量重跑无关批次 |
| 专业负向路由 | 纯空间/纯表演/纯摄影/纯剪辑/写实动作/武侠动作/术法分别路由正确 | 不因“有动作/特效/镜头”泛词误触发所有专业包 |
| 人工验收分层 | 工程结构、专业内容、用户验收分别记录 | CI/机械测试通过不等于作品内容已验收 |

## 10. 未决项与责任归属

| 编号 | 问题 | 责任批次 | 关闭条件 |
|---|---|---|---|
| E05-R01 | P11 T05在技能/task-definitions/workflow/回归fixture中存在，但TASKS常量和task-log模板缺失 | 后续机械接线设计/实施 | 纵向任务范围、task-log预置和validate_tasks一致；补正反测试 |
| E05-R02 | 七个横向skill entry未纳入validate_skills expected_entries | 正式接线 | 新skill entry必须逐个被验证，且不改变纵向入口映射 |
| E05-R03 | 横向任务ID/模块锚点完整格式不被现有正则识别 | 正式接线 | 扩展完整ID正则并保留旧格式检查 |
| E05-R04 | validate_tasks不能直接将21个横向任务全部设为阶段必需任务 | I01-F/正式实施设计 | 设计实际调用任务的记录与验证规则，未触发任务不构成缺失 |
| E05-R05 | 纵向技能数量10与未来新增七个skill目录冲突 | 正式接线 | 测试分别校验15个纵向阶段技能映射与横向专业skill集合，不再硬编码总数10 |
| E05-R06 | 横向索引测试只按P10—P14阶段单skill定位 | 正式接线 | 建立独立P11横向入口/模块索引校验，不把专业包合并到storyboard-development |
| E05-R07 | 33个跨阶段fixture没有七个专业包的直接调用案例 | 正式接线 | 增加自然语言、混合任务、负向路由、诊断/修订/审查和回退用例 |
| E05-R08 | P11 phase output为storyboard；横向专业包不应自动产生独立phase artifact | 保持现有阶段语义 | 除非设计明确需要独立可交付产物，否则沿用P11主产物 |
| E05-R09 | CI与创作项目手动核验边界可能被误混 | 持续遵循AGENTS/phase-validation-spec | 技能开发CI执行技能/代码/测试；项目阶段核验按作品任务手动运行 |

## 11. 本批结论与非目标

### 已完成映射

1. 区分技能结构校验、任务/资源机械测试、项目阶段手动验证三类机制及其职责。
2. 明确P11纵向T05缺口：技能、workflow、task-definitions和回归fixture均有T05；n2d_validation.TASKS和task-log模板只到T04。
3. 明确横向21个任务不能全部加入纵向必需TASKS，否则会把所有专业能力变成每个P11项目的强制任务。
4. 列出validate_skills入口字典、任务锚点正则、task ID正则、module anchor正则、技能数量10、横向模块索引、路由fixture entry/task格式等所有当前不兼容假设。
5. 区分P11 phase-level storyboard主产物与横向专业任务内容，不创建七个伪阶段产物。
6. 为后续正式接线列出纵向/横向、条件资源、共享资源、锚点、任务日志、跨阶段、负向路由和人工验收的正反测试最低要求。

### 本批非目标

- 不修改`n2d_validation.py`、`validate_skills.py`、`n2d_resources.py`或任何测试。
- 不修改task-definitions/resource-registry、task-log、workflow-anchors、总控路由、技能description或项目manifest。
- 不新增七个专业skill，不创建任务/模块锚点，不运行CI或项目验收。
- 不将横向专业任务全部设为P11阶段必需任务，不为七个专业包新增独立phase artifact type。
- 不把工程测试通过等同于专业内容或用户验收通过。

**结论：I01-E-05完成当前校验器、编号假设与测试覆盖映射。本批仅形成差距清单与后续测试准入要求，不代表任何校验器/测试已经修改或新八包运行时已通过验证。**
