# I01-E-03 task-definitions.json / resource-registry.json与P11八包注册字段映射

## 1. 批次定位与范围

- 父工单：Issue #244；父批次：I01-E；子批次：I01-E-03。
- 目标：映射当前task-definitions.json与resource-registry.json的数据结构、P11旧任务required/conditional装配、任务/资源依赖、完整ID、资源路径/锚点/版本字段，并将八包设计目标映射到未来注册字段。
- 本批依赖I01-E-01产物/路径映射和I01-E-02状态/引用映射；不重复定义项目产物schema。
- 集成基线：`01ecdcfcab68486152c867c64f4ecd617a925b12`；实施分支：`implementation/p11-i01-e03-task-resource-registration`。
- 本批只映射当前注册事实与目标字段；不修改两个JSON、不新建技能/资源、不创建锚点、不执行资源装配测试或修改校验器。

## 2. 证据基线

| 来源 | Blob SHA | 核对范围 |
|---|---|---|
| `.agents/skills/ancient-text-to-drama/references/task-definitions.json` | `97930832480d769a4d120708c8773cb0337f823d` | 当前任务schema_version、P11 T01—T05完整字段、依赖和条件资源 |
| `.agents/skills/ancient-text-to-drama/references/resource-registry.json` | `6e937d4bc1a06d3e343181b75fb0614785ead28e` | 当前P11任务资源、模块、模板、路径、锚点、嵌套提取字段 |
| `scripts/n2d_resources.py` | `f52f3ada202e67c4b961f7e64c0d884e5bf3b127` | index、extract、dependency_order、condition、task及resource装配实现 |
| `docs/implementation/p11-combat-specialist-skills-design.md` | `345f096501fa433b27ca2fc2438bd34658e2f3c0` | 八包入口、完整任务ID、完整模块ID、模块资源候选与共享资源边界 |
| `docs/implementation/p11-specialist-mapping/director-storyboard-core-mapping.md` | `837957477c62e4ead4c5faff8d423000dcbdcc21` | P11总控T01—T05、M01/M07/M08/M09保留职责 |
| `docs/implementation/p11-specialist-mapping/shared-resource-ownership-mapping.md` | `3eb442bce13083495717acf59acb75d552aed345` | 共享资源生产/消费、当前路径及注册状态 |
| `.agents/skills/ancient-text-to-drama/SKILL.md` | `323d11977c30ee92255a00294c8ec6594539d796` | 纵向P11入口与当前横向路由表 |
| `.agents/skills/ancient-text-to-drama/references/workflow-anchors.md` | `aeff29912fd58b710dc822e6a00a398decd83ca2` | P11纵向任务范围及阶段任务映射 |
| `tests/test_n2d_resources.py` | `043b7ec9a5567387bfa1780d18f374b0916b5559` | 任务/资源解析、条件、模板嵌套和注册引用测试 |
| `tests/test_module_reference_policy.py` | `ee5949a72027ba1dcbe9230922dcf0f1370afb95` | 任务ID、模块锚点唯一性及完整阶段限定标识检查 |
| `tests/test_skill_routing_consistency.py` | `47c349b0dcbf9e045b2c025d97e26b3a5528037f` | 纵向阶段路由、横向模块索引和现有技能数量假设 |
| `scripts/n2d_validation.py` | `b6e7384ca30a4424c3c6bc4621d6cdca724ab9ce` | P11任务编号硬编码范围 |
| `project-template/00-project/task-log.json` | `60100948afd331ae6e0a741e282424c380dd75ad` | 项目任务日志预置的P11任务锚点范围 |

## 3. 当前注册结构

### 3.1 task-definitions.json顶层

- `schema_version: 1`；
- `tasks`为任务对象数组；
- 当前任务对象实际使用字段：`id`、`phase`、`entry`、`definition_version`、`required_resources`、`conditional_resources`、`dependencies`、`context_choices`、`optional_context_choices`、`resolve_model_adapter`。
- 当前仓库没有独立JSON Schema文件为上述字段提供完整类型/必填约束；`n2d_resources.index()`主要检查schema_version、数组、对象、id字符串和唯一性，任务装配时再读取相应字段。
- `phase`标记所属纵向阶段；`entry`标记该任务由哪个完整入口锚点承载；`id`是完整任务ID。横向专业任务仍属于P11，不因此创建P15等新阶段。

### 3.2 resource-registry.json顶层

- `schema_version: 1`；
- `resources`为资源对象数组；
- 当前资源对象实际使用字段：`id`、`path`、`kind`、`version`、`anchor`、可选`include_nested_anchors`；资源依赖能力由读取器支持`dependencies`数组，但当前P11资源未配置该字段。
- 同文件还含独立的`model_capabilities`模型能力登记，不是专业模块资源表；P11专业资源不得把摄影/动作方法参数塞入模型能力记录。
- 当前仓库没有独立JSON Schema文件完整约束resource对象；`index()`只检查schema_version、数组、对象、id字符串和唯一性，路径/锚点在读取资源时才解析。
- `kind=markdown`表示读取Markdown；`version`当前P11资源值为字符串`"1"`；`path`相对仓库根解析；`anchor`是文件内完整HTML注释锚点；`include_nested_anchors`控制提取是否包含内部子锚点内容。

## 4. 当前P11旧任务定义逐项映射

所有五个当前任务均使用`phase=P11`、`entry=N2D-ENTRY-P11`，并有独立`definition_version`。

| 完整任务ID | definition_version | required_resources | conditional_resources | dependencies | context_choices |
|---|---:|---|---|---|---|
| `N2D-P11-T01` | `1` | `n2d-p11-t01`、`n2d-p11-m01`、`n2d-p10-m01`、`n2d-p10-m09` | 无 | `N2D-P10-T05` | 无 |
| `N2D-P11-T02` | `3` | `n2d-p11-t02`、`n2d-p11-m02`、`n2d-p11-m03`、`n2d-p10-m04`、`n2d-p10-m06`、`n2d-p11-m07` | `complex_space=true`时装配`n2d-p10-m08`及`n2d-p10-tpl-white-block` | `N2D-P11-T01` | `complex_space=[true,false]` |
| `N2D-P11-T03` | `2` | `n2d-p11-t03`、`n2d-p11-m04`、`style-translation` | `action_complexity=true`装配`n2d-p11-m05`；`spell_vfx=true`装配`n2d-p11-m06`；`style_fit=true`装配`n2d-p10-m09`及`style-fit` | `N2D-P11-T02` | `action_complexity=[true,false]`、`spell_vfx=[true,false]`、`style_fit=[true,false]` |
| `N2D-P11-T04` | `2` | `n2d-p11-t04`、`n2d-p11-m07`、`style-translation` | `storyboard_artifact=true`时装配`n2d-p11-m08` | `N2D-P11-T03` | `storyboard_artifact=[true,false]` |
| `N2D-P11-T05` | `1` | `n2d-p11-t05`、`n2d-p11-m09`、`style-translation` | 无 | `N2D-P11-T04` | 无 |

### 4.1 当前条件字段执行语义

- `required_resources`无条件装配。
- `conditional_resources[]`每项由`resource_id`和`condition`组成；命中条件才追加资源。
- 当前condition支持`all`、`exists`、`eq`、`in`；不是任意自然语言表达式。
- 缺少必需判断值时返回`NEEDS_DECISION`；不能默认false。只有规则明确`optional=true`时，缺失值才可按false处理。
- `context_choices`要求调用者提供每个字段，并严格匹配候选值及类型；true不能用字符串`"true"`代替。
- `optional_context_choices`只在调用者提供该字段时校验。
- `dependencies`是任务执行前置顺序，必须引用完整且已注册的任务ID；读取器递归排序并检测`TASK_DEPENDENCY_CYCLE`。
- `resolve_model_adapter`只对明确声明的任务调用模型适配器解析；P11当前任务没有该字段为true，不应把P12模型适配器/容量装配复制到P11。

## 5. 当前P11资源注册逐项映射

### 5.1 任务入口锚点资源

| Resource ID | 完整锚点 | 路径 | kind/version |
|---|---|---|---|
| `n2d-p11-t01` | `N2D-P11-T01` | `.agents/skills/storyboard-development/SKILL.md` | markdown / 1 |
| `n2d-p11-t02` | `N2D-P11-T02` | 同上 | markdown / 1 |
| `n2d-p11-t03` | `N2D-P11-T03` | 同上 | markdown / 1 |
| `n2d-p11-t04` | `N2D-P11-T04` | 同上 | markdown / 1 |
| `n2d-p11-t05` | `N2D-P11-T05` | 同上 | markdown / 1 |

### 5.2 专业模块资源

| Resource ID | 完整模块锚点 | 资源路径 | include_nested_anchors |
|---|---|---|---|
| `n2d-p11-m01` | `N2D-P11-M01` | `storyboard-development/references/director-decision-and-beats.md` | true |
| `n2d-p11-m02` | `N2D-P11-M02` | `storyboard-development/references/blocking-and-spatial-design.md` | 未声明（false） |
| `n2d-p11-m03` | `N2D-P11-M03` | `storyboard-development/references/acting-and-action-design.md` | 未声明（false） |
| `n2d-p11-m04` | `N2D-P11-M04` | `storyboard-development/references/cinematic-shot-design.md` | 未声明（false） |
| `n2d-p11-m05` | `N2D-P11-M05` | `storyboard-development/references/action-and-combat-design.md` | true |
| `n2d-p11-m06` | `N2D-P11-M06` | `storyboard-development/references/spell-and-vfx-design.md` | true |
| `n2d-p11-m07` | `N2D-P11-M07` | `storyboard-development/references/storyboard-and-state-templates.md` | true |
| `n2d-p11-m08` | `N2D-P11-M08` | 同上 | true |
| `n2d-p11-m09` | `N2D-P11-M09` | 同上 | 未声明（false） |

### 5.3 模板资源注册

| Resource ID | 完整模板锚点 | 文件路径 | 父模块嵌套提取现状 |
|---|---|---|---|
| `n2d-p11-tpl-beat` | `N2D-P11-TPL-BEAT` | `storyboard-development/references/director-decision-and-beats.md` | M01 include_nested_anchors=true |
| `n2d-p11-tpl-space` | `N2D-P11-TPL-SPACE` | `storyboard-development/references/storyboard-and-state-templates.md` | M07 include_nested_anchors=true |
| `n2d-p11-tpl-shot` | `N2D-P11-TPL-SHOT` | 同上 | M07 include_nested_anchors=true |
| `n2d-p11-tpl-state` | `N2D-P11-TPL-STATE` | 同上 | M07 include_nested_anchors=true |
| `n2d-p11-tpl-action` | `N2D-P11-TPL-ACTION` | `storyboard-development/references/action-and-combat-design.md` | M05 include_nested_anchors=true |
| `n2d-p11-tpl-vfx` | `N2D-P11-TPL-VFX` | `storyboard-development/references/spell-and-vfx-design.md` | M06 include_nested_anchors=true |
| `n2d-p11-tpl-panel` | `N2D-P11-TPL-PANEL` | `storyboard-development/references/storyboard-and-state-templates.md` | M08 include_nested_anchors=true |

模板锚点虽然单独注册，但当前P11任务主要装配父模块；父模块设置`include_nested_anchors=true`时，提取结果会包含其内部模板内容。当前任务定义没有把这些模板资源ID再次作为同一任务的独立required资源，因此不能误报为已发生重复装配；实际嵌套截取范围、单独调用时的行为及未来包的模板策略留I01-E-04。

## 6. 八包目标注册映射（尚未建设/注册）

### 6.1 纵向P11协调入口

| 目标技能 | 入口完整标识 | 现有协调任务 |
|---|---|---|
| `storyboard-development` | `N2D-ENTRY-P11` | `N2D-P11-T01`、`N2D-P11-T02`、`N2D-P11-T03`、`N2D-P11-T04`、`N2D-P11-T05` |

该入口保留整场导演、节拍、主分镜、M07状态、M08条件故事板及M09整场审查职责；不能被七个横向入口取代。

### 6.2 七个横向专业包完整任务与模块目标

| 专业包 | 完整入口 | 完整任务标识 | 模块目标范围 |
|---|---|---|---|
| ACT / `acting-performance-design` | `N2D-ENTRY-P11-ACT` | `N2D-P11-ACT-T01`、`N2D-P11-ACT-T02`、`N2D-P11-ACT-T03` | `N2D-P11-ACT-M01`—`N2D-P11-ACT-M06` |
| CAM / `cinematography-design` | `N2D-ENTRY-P11-CAM` | `N2D-P11-CAM-T01`、`N2D-P11-CAM-T02`、`N2D-P11-CAM-T03` | `N2D-P11-CAM-M01`—`N2D-P11-CAM-M07` |
| BLOCK / `scene-blocking-design` | `N2D-ENTRY-P11-BLOCK` | `N2D-P11-BLOCK-T01`、`N2D-P11-BLOCK-T02`、`N2D-P11-BLOCK-T03` | `N2D-P11-BLOCK-M01`—`N2D-P11-BLOCK-M07` |
| EDIT / `editing-and-transition-design` | `N2D-ENTRY-P11-EDIT` | `N2D-P11-EDIT-T01`、`N2D-P11-EDIT-T02`、`N2D-P11-EDIT-T03` | `N2D-P11-EDIT-M01`—`N2D-P11-EDIT-M06` |
| REAL / `realistic-combat-design` | `N2D-ENTRY-P11-REAL` | `N2D-P11-REAL-T01`、`N2D-P11-REAL-T02`、`N2D-P11-REAL-T03` | `N2D-P11-REAL-M01`—`N2D-P11-REAL-M06` |
| MARTIAL / `martial-combat-design` | `N2D-ENTRY-P11-MARTIAL` | `N2D-P11-MARTIAL-T01`、`N2D-P11-MARTIAL-T02`、`N2D-P11-MARTIAL-T03` | `N2D-P11-MARTIAL-M01`—`N2D-P11-MARTIAL-M06` |
| FANTASY / `fantasy-combat-design` | `N2D-ENTRY-P11-FANTASY` | `N2D-P11-FANTASY-T01`、`N2D-P11-FANTASY-T02`、`N2D-P11-FANTASY-T03` | `N2D-P11-FANTASY-M01`—`N2D-P11-FANTASY-M07` |

以上为已确认设计目标标识，不是当前文件/资源/注册条目。七包入口与任务在后续I02—I09正式建设时，必须逐一以完整ID落入实际技能正文和注册表。

### 6.3 未来任务定义字段映射要求

每个横向专业任务未来映射到task-definitions对象时，需按实际任务契约填写：

| 字段 | 目标含义 | P11横向包注意事项 |
|---|---|---|
| `id` | 完整专业任务ID | 使用设计表中的`N2D-P11-{PACK}-Tnn`完整形式；不得简写成P11-T01或T01 |
| `phase` | 所属纵向阶段 | `P11`；横向专业包不是新阶段 |
| `entry` | 承载任务的完整专业入口 | 对应`N2D-ENTRY-P11-ACT/CAM/BLOCK/EDIT/REAL/MARTIAL/FANTASY` |
| `definition_version` | 任务定义版本 | 每个任务独立递增；不能复制旧P11任务版本号冒充新任务版本 |
| `required_resources` | 每次任务必须读取的任务入口、核心专业模块及明确共享资源 | 按专业设计逐条映射；不得把所有模块/所有共享资源一律设为required |
| `conditional_resources` | 由可观察任务事实触发的专业模块、模板/案例/共享资源 | 每项必须有可执行condition；触发事实存在时强制装配 |
| `context_choices` | 必须显式回答的任务决策 | 仅在确需二元/枚举决定时使用；值和类型与条件一致，不能默认省略 |
| `optional_context_choices` | 允许不提供但提供后必须合法的辅助判断 | 不可用来掩盖任务必需的专业判断 |
| `dependencies` | 真正的任务执行前置 | 仅登记真实前置；专项任务允许直接进入，不强制依赖完整整场P11 T01—T05 |
| `resolve_model_adapter` | 需要解析P12模型能力时使用 | P11专业任务不应无依据开启 |

设计文件目前规定了七包入口、任务ID、模块ID及模块必读条件，但没有给出所有新任务的最终`required_resources`、`conditional_resources`、`context_choices`和`dependencies`逐字段成表定义。I01-E-03据此确定注册字段与设计映射要求，不虚构每个任务的最终装配清单；后续I02—I09正式建设时按实际模块资源、触发条件和独立调用范围落实。

### 6.4 未来resource-registry字段映射要求

| 字段 | 未来用途 | 注册准入 |
|---|---|---|
| `id` | 资源稳定标识 | 唯一；可考虑以完整模块锚点的小写形式建立对应resource ID，但最终命名以正式实施映射为准 |
| `path` | 资源真实Markdown文件路径 | 文件已在集成分支落盘且可读取后才能登记；不注册目录摘要/候选路径 |
| `kind` | 资源类型 | 现有Markdown专业资源沿用`markdown` |
| `version` | 资源版本 | 与实际文件/版本策略一致，不虚构来源版本 |
| `anchor` | 文件内唯一完整锚点 | 与正文HTML注释完全一致；使用`N2D-P11-{PACK}-Mnn`完整模块标识或明确的完整模板锚点 |
| `include_nested_anchors` | 是否将模块内部模板/检查子锚点一起截取 | 按真实文件结构和调用契约逐项决定；不因模板在同文件就一律true |
| `dependencies` | 资源读取前必须先装配的其他资源 | 仅在真实资源依赖存在时使用；与task-definitions.dependencies严格区分 |

共享资源只有在I01-F确认唯一责任路径、文件实际建设并确定消费者后才能注册。当前候选动作构思/负载、BLOCK群像、ACT FACS及薄审查协议均未注册，不得提前写入registry。

## 7. 注册与路由交叉边界

### 7.1 纵向P11与横向入口必须分层

- `N2D-ENTRY-P11`是纵向P11整场导演/分镜协调入口；T01—T05继续承担协调和交付职责。
- 七个横向入口各自拥有独立任务与模块注册；用户可直接进入专项任务，不要求先执行整场P11 T01—T05。
- 横向包的`phase`仍为P11，不应在workflow-anchors纵向阶段表中新增七个“P11阶段”行，也不能把八个入口误写成八个纵向阶段。
- 主控横向路由表、独立技能description、task-definitions.entry、资源锚点和技能文件必须保持一致；这属于未来接线验收，不是本批实施。

### 7.2 完整ID与机械校验当前不兼容点

现有注册目标使用`N2D-P11-ACT-M01`、`N2D-P11-REAL-T01`等带专业包代码的完整标识；当前若干测试/校验器仍假定一个阶段只有`N2D-P11-Mnn`和`N2D-P11-Tnn`格式：

| 现有机制 | 当前假设 | 对八包目标的影响 | 后续责任 |
|---|---|---|---|
| `test_module_reference_policy.py::test_registered_task_ids_match_their_phase` | task id必须匹配`^N2D-{phase}-Tnn$` | 不接受`N2D-P11-ACT-T01`等完整横向任务ID | I01-E-05 |
| `test_module_reference_policy.py::test_registered_module_anchor_definitions_are_unique` | 模块锚点只匹配`N2D-Px-Mnn` | 不会完整核对带ACT/CAM/BLOCK等代码的专业模块锚点 | I01-E-05 |
| `test_skill_routing_consistency.py` | 纵向阶段每阶段只有一个skill/entry；当前技能目录数量必须为10 | 不能把新增七包误加为七个纵向阶段；技能数量断言需区分纵向阶段技能与横向专业技能 | I01-E-05 |
| `test_skill_routing_consistency.py::test_every_module_anchor_in_horizontal_index_resolves` | 横向索引只识别`N2D-P1[0-4]-Mnn`，并按阶段映射单一技能目录 | 新专业锚点不被索引扫描/解析 | I01-E-05 |
| `n2d_validation.py::TASKS` | P11任务范围固定为T01—T04 | 与已注册的P11 T05不一致；不能直接容纳新的横向任务ID | I01-E-05 |
| `project-template/00-project/task-log.json` | 预置P11-T01—T04 | T05缺失；横向任务状态登记也没有明确的现有模板规则 | I01-E-05 |
| `workflow-anchors.md`纵向阶段表 | P11只列`N2D-ENTRY-P11`和T01—T05 | 纵向行应保留；横向包需有独立路由/索引，不可覆盖或简写纵向契约 | I01-E-05 |

上述是现有机械覆盖差异，不是本批修改对象。I01-E-05须把它们纳入校验器和测试假设总表；不得在E-03通过放宽完整ID或删除T05来规避。

## 8. 当前资源装配测试覆盖

| 测试 | 已验证内容 | 当前局限 |
|---|---|---|
| `test_registered_p11_p12_modules_include_their_internal_templates` | P11 T03在action_complexity/spell_vfx为true时读取M05/M06及TPL-ACTION/TPL-VFX；T04 storyboard_artifact=true读取M08/TPL-PANEL | 未验证未来ACT/CAM/BLOCK/EDIT/REAL/MARTIAL/FANTASY入口 |
| `test_c_resource_assembly` | T02 complex_space true/false、T03 action_complexity/spell_vfx/style_fit true/false、T04 storyboard_artifact true/false的正反装配 | 只覆盖旧P11模块条件，不覆盖横向专业包的各自任务 |
| `test_all_registered_task_resource_references_resolve` | 当前task-definitions的required/conditional资源ID可在resource-registry找到 | 不证明资源正文/锚点唯一/专业方法完整，也不证明未来八包入口可发现 |
| `test_recursive_dependencies` | 资源dependencies递归排序、缺失与循环拒绝 | 当前P11资源未配置dependencies；未验证未来共享资源依赖图 |
| `test_module_reference_policy` | 旧式完整阶段ID唯一、锚点注册与文件一致 | 专业包后缀ID不在当前正则覆盖范围 |
| `test_skill_routing_consistency` | 当前纵向路由、P10—P14模块索引、10个技能description | 横向P11七包尚未被该测试模型表达 |

## 9. 本批发现与后续责任

| 编号 | 发现/未决项 | 后续批次 |
|---|---|---|
| E03-R01 | P11 T05已在task-definitions注册并有真实技能锚点，但n2d_validation.TASKS与task-log模板只覆盖T01—T04 | I01-E-05 |
| E03-R02 | 新横向任务ID与现有任务ID校验正则不兼容 | I01-E-05 |
| E03-R03 | 新专业模块锚点与现有模块唯一性/水平索引正则不兼容 | I01-E-05 |
| E03-R04 | 现有路由测试把每个纵向阶段绑定一个skill，且硬编码10个技能文件；需要分离纵向阶段入口与横向专业入口的测试模型 | I01-E-05 |
| E03-R05 | 新任务的required/conditional/context_choices/dependencies需逐模块触发事实最终确定；设计文件尚未形成完整逐字段任务注册清单 | I02—I09正式建设前及对应实施PR |
| E03-R06 | 共享动作构思/负载、BLOCK群像、ACT FACS等资源路径尚未由I01-F确认/建设 | I01-F后按先行资源PR实施 |
| E03-R07 | 旧M01/M05/M06/M07/M08父模块嵌套提取与独立模板注册关系需实测，尤其是未来模块文件如何组织内部模板 | I01-E-04 |
| E03-R08 | 当前task/resource index并非完整JSON Schema校验；未知字段、字段类型和必填约束主要依赖运行代码 | I01-E-05/E-06 |

## 10. 本批结论与非目标

### 已完成映射

1. 当前task-definitions与resource-registry字段结构、任务/资源依赖、条件装配和读取顺序已逐项映射。
2. P11旧T01—T05五项任务、definition_version、required/conditional资源、context_choices及任务dependencies已完整列出。
3. P11现有任务资源、模块资源、模板资源的resource ID、完整锚点、实际路径及include_nested_anchors已完整列出。
4. 八包入口、七个横向包21个完整任务ID及所有目标模块ID已逐项登记为未来目标；未将目标路径/资源ID冒充已存在注册。
5. 明确P11纵向协调入口与横向独立专业入口的分层关系，以及现有机械校验器/测试对专业包完整ID的兼容缺口。
6. 将T05编号、任务/锚点正则、10技能硬编码、任务资源触发清单和嵌套模板问题分别交给E-04/E-05/I02—I09/I01-F。

### 本批非目标

- 不修改task-definitions.json/resource-registry.json。
- 不创建七个新技能目录、任务锚点、模块锚点或共享资源文件。
- 不修改workflow-anchors、总控横向路由、description、校验器或测试。
- 不提前把候选资源路径注册成可用资源，不虚构新任务的条件装配参数。
- 不执行真实资源装配、锚点提取或八包运行测试。

**结论：I01-E-03完成当前P11任务/资源注册字段与八包目标标识映射。本批仅完成注册映射，不代表七个横向技能、任务、资源或机械校验已建设/接线。**
