# I01-E-04 n2d_resources.py锚点提取与嵌套资源边界映射

## 1. 批次定位与范围

- 父工单：Issue #244；父批次：I01-E；子批次：I01-E-04。
- 目标：逐条映射当前资源索引、Markdown锚点定位、标题边界、代码围栏过滤、include_nested_anchors、父模块/内部模板资源、唯一性/缺失诊断及依赖提取边界；验证现有P11资源结构对未来专业包完整锚点的适用性。
- 本批依赖E-03任务/资源注册映射；只完成代码与测试映射、现存P11结构边界推演，不修改提取器、资源锚点、注册表或测试。
- 集成基线：`eb9b5c1ccb4c8989298146ede8977c24a1a2b725`；实施分支：`implementation/p11-i01-e04-anchor-extraction`。
- 交付：`docs/implementation/p11-specialist-mapping/p11-resource-anchor-extraction-mapping.md`。

## 2. 证据基线

| 来源 | Blob SHA | 核对范围 |
|---|---|---|
| `scripts/n2d_resources.py` | `f52f3ada202e67c4b961f7e64c0d884e5bf3b127` | index、extract、_read_resource、dependency_order、resource、condition、task |
| `tests/test_n2d_resources.py` | `043b7ec9a5567387bfa1780d18f374b0916b5559` | 锚点/标题/围栏/嵌套锚点/模板提取/条件装配/依赖测试 |
| `tests/test_module_reference_policy.py` | `ee5949a72027ba1dcbe9230922dcf0f1370afb95` | 模块锚点唯一性、注册和正文锚点一致性、完整阶段ID正则 |
| `tests/test_skill_routing_consistency.py` | `47c349b0dcbf9e045b2c025d97e26b3a5528037f` | 横向索引锚点解析及当前技能数量/路由假设 |
| `resource-registry.json` | `6e937d4bc1a06d3e343181b75fb0614785ead28e` | 当前P11资源锚点、路径及include_nested_anchors |
| `task-definitions.json` | `97930832480d769a4d120708c8773cb0337f823d` | 当前P11任务实际装配的父模块/条件模块 |
| `storyboard-development/SKILL.md` | `1756501cdf96933968f68d820239fc4544400094` | P11任务锚点和入口锚点 |
| `director-decision-and-beats.md` | `f140fb6fa7744fe12f3251887180dbff91eb2424` | M01/TPL-BEAT真实锚点与标题结构 |
| `blocking-and-spatial-design.md` | `cf7635f6c9c41cc74f282b79815abd9f47933f7e` | M02真实锚点与单模块文件边界 |
| `acting-and-action-design.md` | `707f1f9d13ccf97b1515492249dd44bff15add1a` | M03真实锚点与单模块文件边界 |
| `cinematic-shot-design.md` | `5506c2e4ba084c770230f152593a128fe33a906a` | M04真实锚点与单模块文件边界 |
| `action-and-combat-design.md` | `2f6669aa6db7bd4197ad4822a0c4825206cee823` | M05/TPL-ACTION锚点与单模块文件结构 |
| `spell-and-vfx-design.md` | `a05f086fff5a6f500c50afeea28350510baca432` | M06/TPL-VFX锚点与单模块文件结构 |
| `storyboard-and-state-templates.md` | `ad9adc0037157a3bba3bf6e9bca068771c9b8199` | M07/M08/M09与TPL-SHOT/STATE/SPACE/PANEL多模块同文件结构 |

## 3. 当前提取器实际算法

### 3.1 资源索引

`index(root, filename, key)`：
1. 从固定的`.agents/skills/ancient-text-to-drama/references/`读取JSON。
2. 要求`schema_version == 1`且指定key为数组。
3. 每项必须是对象且`id`为字符串。
4. 同一数组中重复ID报`DUPLICATE_ID`。
5. 不在此步骤校验资源文件路径、锚点存在性、kind/version类型或所有可选字段；这些在实际读取阶段处理。

因此registry不是由完整JSON Schema验证的强类型数据库；索引成功不等于每条资源正文/锚点已成功提取。

### 3.2 锚点查找

`extract(text, anchor, include_nested_anchors=False)`先逐行扫描：
- 识别反引号或波浪号三字符及以上的围栏；围栏内部不参与锚点命中或标题边界计算。
- 仅在可见行中查找锚点；锚点必须唯一，0次命中报`ANCHOR_MISSING`，多次命中报`ANCHOR_AMBIGUOUS`。
- 锚点文本通过正则转义后匹配；锚点标识后允许空格、竖线或HTML注释闭合符。
- 同一锚点出现在代码示例围栏内不会与真实锚点冲突；但文档正文中出现第二条同名可见锚点会触发歧义错误。

### 3.3 标题边界与锚点前置结构

提取器只把从行首开始的Markdown标题（`#`至`######`，后接空格）视为标题：
- 锚点前已有标题、锚点后无同级/更高标题时，从锚点前最近标题开始。
- 锚点后存在标题，且锚点位于该标题前/标题文本包含锚点，或前置标题与锚点间有正文时，优先从锚点开始，并以该标题层级的下一同级/更高标题为终点。
- 没有标题时，从锚点行开始，直到文件末尾或下一有效锚点边界。
- 标题层级错误、锚点插入位置不符合文件结构，可能造成内容截断或额外包含；不能只凭锚点存在就证明截取范围正确。

### 3.4 include_nested_anchors的两种边界

当`include_nested_anchors=false`，下一锚点边界正则识别：
- `N2D-ENTRY-Pxx`；
- `N2D-Pxx`；
- `N2D-Pxx-Tnn`；
- `N2D-Pxx-Mnn`。

当`include_nested_anchors=true`，下一锚点边界仅识别：
- `N2D-ENTRY-Pxx`；
- `N2D-Pxx-Tnn`；
- `N2D-Pxx-Mnn`。

它刻意不匹配诸如`N2D-P11-TPL-ACTION`、`N2D-P11-TPL-VFX`、`N2D-P11-TPL-SHOT`等模板/内部锚点，使父模块可包含内部模板正文；但会在下一纵向入口、任务或模块锚点处停止。

**关键限制：** 两个边界正则均只识别旧格式`N2D-Pxx-Tnn/Mnn`，不识别新专业完整格式`N2D-P11-ACT-T01`、`N2D-P11-ACT-M01`、`N2D-P11-REAL-M01`等。未来若一个Markdown文件内并列多个横向专业任务/模块，当前提取器不能仅靠下一锚点正则保证在专业包锚点处停止；需要由E-05纳入测试/正则兼容设计，实际代码修改留后续接线批次。若每个专业模块始终独立文件，当前提取器仍可按唯一锚点定位，但测试与模块边界仍需验证。

## 4. P11当前资源锚点与父模块提取范围

以下表格依据当前resource-registry中的真实path/anchor/include_nested_anchors，并按当前extract函数逻辑逐项推演。它是代码边界分析，不冒充本批运行了Python提取器或CI。

| Resource ID | Anchor | 文件结构 | include_nested_anchors | 当前预期提取范围 |
|---|---|---|---|---|
| `n2d-p11-m01` | `N2D-P11-M01` | 独立导演节拍文件，含TPL-BEAT | true | M01完整文件内容及内部TPL-BEAT |
| `n2d-p11-m02` | `N2D-P11-M02` | 独立空间调度文件 | 未声明/false | M02文件正文 |
| `n2d-p11-m03` | `N2D-P11-M03` | 独立表演文件 | 未声明/false | M03文件正文 |
| `n2d-p11-m04` | `N2D-P11-M04` | 独立摄影文件 | 未声明/false | M04文件正文 |
| `n2d-p11-m05` | `N2D-P11-M05` | 独立动作文件，含TPL-ACTION及可选方法章节 | true | M05完整专业文件及TPL-ACTION |
| `n2d-p11-m06` | `N2D-P11-M06` | 独立术法/VFX文件，含TPL-VFX及可选方法章节 | true | M06完整专业文件及TPL-VFX |
| `n2d-p11-m07` | `N2D-P11-M07` | M07/M08/M09共处一文件 | true | 从M07锚点至M08锚点之前，包含TPL-SHOT、TPL-STATE、TPL-SPACE；不包含M08/M09 |
| `n2d-p11-m08` | `N2D-P11-M08` | 与M07/M09共处一文件 | true | 从M08锚点至M09锚点之前，包含TPL-PANEL；不包含M09 |
| `n2d-p11-m09` | `N2D-P11-M09` | 同文件末段 | 未声明/false | 从M09锚点到文件结束 |

### 4.1 独立模板资源

| Resource ID | Anchor | 当前单独提取范围 | 父模块 |
|---|---|---|---|
| `n2d-p11-tpl-beat` | `N2D-P11-TPL-BEAT` | TPL-BEAT模板章节 | M01 |
| `n2d-p11-tpl-space` | `N2D-P11-TPL-SPACE` | 空间/群像模板章节 | M07 |
| `n2d-p11-tpl-shot` | `N2D-P11-TPL-SHOT` | 逐镜主模板章节 | M07 |
| `n2d-p11-tpl-state` | `N2D-P11-TPL-STATE` | 状态事件模板章节 | M07 |
| `n2d-p11-tpl-action` | `N2D-P11-TPL-ACTION` | 动作设计记录模板章节 | M05 |
| `n2d-p11-tpl-vfx` | `N2D-P11-TPL-VFX` | VFX设计记录模板章节 | M06 |
| `n2d-p11-tpl-panel` | `N2D-P11-TPL-PANEL` | 面板提示词模板章节 | M08 |

当前任务定义只装配父模块，父模块提取内容已包含内部模板；模板resource ID保留为独立可定位资源，并不表示同一任务已重复装配。未来若task-definitions同时required父模块和其嵌套模板资源，会重复读取相同内容；E-05应将这种重复作为资源装配审查项，不在本批删掉模板注册。

### 4.2 当前P11任务到资源的嵌套覆盖

| 任务 | 装配条件 | 父模块内容包含的内部模板 | 当前测试覆盖 |
|---|---|---|---|
| `N2D-P11-T01` | 无条件 | M01内TPL-BEAT | `test_registered_p11_p12_modules_include_their_internal_templates`断言TPL-BEAT存在 |
| `N2D-P11-T02` | 无条件M07 | M07内TPL-SHOT/STATE/SPACE | 现有测试断言TPL-SHOT存在，未逐项断言其余两项 |
| `N2D-P11-T03` | action_complexity=true装配M05；spell_vfx=true装配M06 | M05内TPL-ACTION；M06内TPL-VFX | `test_p11_p12_nested_templates_are_loaded_with_their_parent_modules`断言两个模板存在 |
| `N2D-P11-T04` | 无条件M07；storyboard_artifact=true另装配M08 | M07内TPL-SHOT/STATE/SPACE；M08内TPL-PANEL | 现有测试断言TPL-PANEL存在；M07父模块测试断言TPL-SHOT |
| `N2D-P11-T05` | 无条件M09 | 无嵌套模板 | 无独立嵌套模板断言 |

## 5. 资源读取、任务装配及依赖边界

- `_read_resource`根据registry的path读取UTF-8 Markdown；有anchor时执行extract，无anchor时读取整文件。
- `include_nested_anchors`默认false；仅资源明确声明true时才扩展内部锚点范围。
- `resource(resource_id)`先解析资源dependencies并排序，再返回目标资源内容和resolved_dependencies。
- `task(task_id, context)`先校验context_choices/optional_context_choices，再装配required_resources和命中条件的conditional_resources，解析任务dependencies及资源dependencies，最后按注册顺序读取资源。
- 任务dependencies与资源dependencies是两套独立依赖图；都要求完整ID/资源ID、缺失目标报错、循环报错。
- 当前P11资源没有配置resource.dependencies；未来共享资源只有存在真实先行读取依赖时才登记，不能把任务执行先后误写为资源依赖。
- `condition`只支持all/exists/eq/in；上下文缺少必需决策时返回NEEDS_DECISION，不能默认跳过条件资源。

## 6. 当前测试覆盖及缺口

| 测试 | 已覆盖 | 尚未覆盖/限制 |
|---|---|---|
| `test_heading_before_anchor` | 锚点前标题与后续同级标题边界 | 未覆盖真实多模块文件复杂层级 |
| `test_anchor_before_heading` | 锚点先于标题的定位 | 未覆盖专业包后缀锚点 |
| `test_anchor_before_child_heading_stops_at_next_anchor` | 锚点前置任务及下一旧式任务锚点停止 | 下一锚点格式为旧式P10-T01/P10-T02 |
| `test_fenced_anchor` | 代码围栏中的伪锚点被忽略 | 未覆盖不同围栏嵌套/不规范关闭边界的完整矩阵 |
| `test_missing_and_duplicate` | 缺失/重复锚点错误 | 未覆盖跨文件注册重复与同文件重复组合 |
| `test_skill_task_and_module_anchors_precede_headings` | 当前识别的任务/模块锚点前置标题 | 正则不识别N2D-P11-ACT-M01/T01等新格式 |
| `test_nested_module_anchors_are_included_only_when_declared` | include_nested false/true及下一旧式模块边界 | 使用合成旧式N2D-P12-M08/M09，不覆盖P11专业包后缀 |
| `test_registered_p11_p12_modules_include_their_internal_templates` | M01/M07及部分P12父模块含模板 | 仅断言选定模板存在，未完整断言不泄漏下一模块/所有子模板 |
| `test_p11_p12_nested_templates_are_loaded_with_their_parent_modules` | M05/M06/M08嵌套模板存在 | 未对每个父模块精确断言完整内容边界和排除项 |
| `test_module_reference_policy` | 旧式模块锚点注册唯一、文件匹配 | 正则不识别专业包后缀模块锚点 |
| `test_skill_routing_consistency` | 当前P10—P14旧式模块索引锚点解析 | 不识别专业包后缀ID，且按每阶段单技能目录定位 |
| `test_all_registered_task_resource_references_resolve` | 当前任务required/conditional资源ID均存在 | 不证明正文锚点唯一、截取边界正确或专业资源完整 |

### 6.1 新八包格式的机械兼容风险

未来目标标识例如：
- `N2D-P11-ACT-T01`、`N2D-P11-ACT-M01`；
- `N2D-P11-CAM-T01`、`N2D-P11-CAM-M01`；
- `N2D-P11-BLOCK-T01`、`N2D-P11-BLOCK-M01`；
- `N2D-P11-EDIT-T01`、`N2D-P11-EDIT-M01`；
- `N2D-P11-REAL-T01`、`N2D-P11-REAL-M01`；
- `N2D-P11-MARTIAL-T01`、`N2D-P11-MARTIAL-M01`；
- `N2D-P11-FANTASY-T01`、`N2D-P11-FANTASY-M01`。

当前`extract`的锚点定位正则本身可按给定完整字符串查找，但**下一锚点边界正则不识别这些专业后缀格式**；当前测试中的锚点扫描/唯一性/路由索引正则也不识别。若多个专业模块共享同一文件，必须在I01-E-05设计兼容断言，并在实际技能文件落盘后验证不会跨模块串读。不得用缩短专业ID来迁就旧正则。

## 7. 资源截取验收矩阵（后续实际测试要求）

以下是E-05/正式接线批次的验收断言建议，不是本批已运行的测试结果：

| 场景 | 正向断言 | 负向断言 |
|---|---|---|
| 单模块独立文件 | 精确锚点读取该模块正文及其必要模板 | 不读取前后无关文件/其他资源 |
| 多模块共文件 | 父模块include_nested=true时包含其声明的内部模板 | 不包含下一个同级专业模块、其他专业包或下一个任务 |
| include_nested=false | 读取当前模块本身 | 不吞并内部独立子模块（除标题边界明确归属外） |
| 模板独立资源 | 单独读取TPL锚点的模板段 | 不吞并下一个模板/模块/其他正文 |
| 围栏中的伪锚点 | 仅读取真实可见锚点 | 忽略代码样例、JSON示例、引用围栏内同名锚点 |
| 缺失/重复锚点 | 缺失报ANCHOR_MISSING，重复报ANCHOR_AMBIGUOUS | 不默默取第一个/最后一个 |
| 路径及资源ID | 唯一资源ID、合法路径、实际文件可读 | 缺失资源报RESOURCE_NOT_FOUND，越界/不可读不回退猜路径 |
| 资源dependencies | 先加载显式依赖且顺序确定 | 缺失依赖/循环分别失败，不自动猜依赖 |
| 条件资源 | true分支装配专业资源，false分支不装配 | 缺失必需上下文报NEEDS_DECISION，不默认false |
| 专业完整ID | 新格式task/module锚点精确定位 | 不将专业包锚点误认旧式P11主模块或跨包匹配 |

## 8. 未决项与后续责任

| 编号 | 问题 | 责任批次 | 关闭条件 |
|---|---|---|---|
| E04-R01 | 当前extract下一锚点正则不识别N2D-P11-{PACK}-Tnn/Mnn完整专业ID | I01-E-05 | 明确未来资源文件组织、完整ID匹配及正反边界测试；实际代码修改留接线批次 |
| E04-R02 | test_n2d_resources/test_module_reference_policy/test_skill_routing_consistency的锚点扫描正则不识别专业包后缀ID | I01-E-05 | 测试识别完整专业ID且仍保持旧式P0—P14主模块校验 |
| E04-R03 | 当前父模块嵌套提取测试未逐个断言所有内部模板及下一模块排除 | I01-E-05 | 为M01/M05/M06/M07/M08与未来多模块文件补充精确内容边界断言 |
| E04-R04 | TPL-ACTION/TPL-VFX/TPL-PANEL等模板独立注册与父模块嵌套读取存在潜在双重装配 | I01-E-05 | 明确“父模块读取”与“单独模板读取”两种调用场景；证明同一任务不重复required |
| E04-R05 | 模块文件层级/锚点顺序变化可能改变标题截取范围 | I02—I09实际技能建设及I11 | 每个真实模块落盘后运行精确提取验收，不只检查锚点字符串存在 |
| E04-R06 | registry index并非完整Schema校验，include_nested_anchors类型未在索引阶段严格校验 | I01-E-05/E-06 | 明确现有代码实际约束及缺口，后续只提出最小兼容改进，不新建registry schema |

## 9. 本批结论与非目标

### 已完成映射

1. 资源索引、唯一ID、路径读取、锚点命中、代码围栏过滤、标题层级、嵌套边界、依赖排序和条件装配算法已逐项映射。
2. 当前P11 M01—M09及七个模板资源的真实路径、锚点和嵌套包含范围已逐项核对。
3. 当前P11任务实际父模块装配与内部模板覆盖关系已列明；独立模板注册不等于当前任务重复装配。
4. 当前测试已覆盖旧式锚点、嵌套模板、条件装配和依赖循环，但未完整覆盖未来P11专业后缀ID、所有模板边界及多模块共文件。
5. 已明确未来完整专业ID可以被精确锚点查询，但现有“下一锚点”正则和多个测试正则不识别新格式；须在E-05纳入设计和测试。

### 本批非目标

- 不修改`n2d_resources.py`、registry、task-definitions或任何技能文件。
- 不增删/改名任何锚点或模板。
- 不创建新测试或修改现有测试。
- 不把代码级推演称为已运行Python/CI测试。
- 不提前决定未来每个专业模块必须独立文件还是共享文件；以专业资源组织设计和真实锚点边界测试为准。

**结论：I01-E-04完成当前P11锚点提取、嵌套资源与机械边界映射。本批只完成代码/测试映射和当前资源结构推演，不表示新专业ID的提取器兼容或运行时验收已经完成。**
