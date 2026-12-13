# I11-13：P11剪辑转场专业方法测试断言语义审查（D7）

- 审查基线：`e90405f96d3a7f0a36c41e269f22d8109f2d4aee`
- 审查分支：`audit/i11-13-edit-test-review`
- 对应Issue：[#477](https://github.com/dehuadong/novel-to-drama/issues/477)
- 报告状态：`reviewed_static_partial`

## 1. 结论摘要

本批对P11横向专业包EDIT（剪辑与转场）完成静态测试断言语义审查，覆盖正式入口、T01—T03、M01—M06、任务定义、资源注册、共享事实源、相关机械实现及活动测试。

**结论：** 当前测试已保护EDIT三个独立任务的注册、M01/M06基础资源、M02—M05条件装配、跨专业依赖、硬切场景不强制装配声音/生成段资源、复合条件下资源去重及任务链隔离。但这些主要证明资源能被装配，不证明剪辑专业方法能够正确判断镜序、切点、节奏、省略、转场、连续性或声画关系。

现有相关测试中有两项有价值的边界保护：
- P11故事板测试拒绝面板自行创建剪辑点（PANEL_IMPLICIT_CUT）。
- P13声音编译/索引测试验证edit_link记录的基本结构和引用处理。

它们分别是故事板结构边界和P13声音交付接口测试，不能替代EDIT对导演授权、剪辑决策及声画关系的专业语义测试。

本批新增六项测试覆盖缺口，均为`confirmed / S2`：

- AUD-D7-050：导演切点权限与剪辑策略判断缺少专业语义正反例。
- AUD-D7-051：镜头组接、节奏曲线、动作/反应切及叙事省略缺少方法级正反例。
- AUD-D7-052：基础/创意转场的动机、物理依据与替换判断缺少方法级正反例。
- AUD-D7-053：剪辑点、生成段边界、面板/相位边界及跨镜状态继承缺少EDIT级语义测试。
- AUD-D7-054：J/L切、声桥、对白/反应时序、听者可知范围及静默/音乐关系缺少EDIT级语义测试。
- AUD-D7-055：T02诊断、T03审查的只读边界、授权修订、责任源回退及原任务复验缺少任务级行为测试。

上述均为**测试覆盖缺口**，不表示静态审查已证明EDIT技能方法本身错误，也不表示当前实现必然产生错误剪辑。不得用关键词、字符串存在性或固定镜数/时长规则替代专业判断。

## 2. 审查依据与跨层追踪

### 2.1 必读规范与设计

已完整读取：
- AGENTS.md：技能开发与作品创作分流、Issue/PR规则、批次连续核对、实施授权及审查边界。
- docs/standards/skill-system-comprehensive-audit-framework.md：重点D7测试有效性、证据要求、反向测试和不以CI代替专业判断。
- docs/implementation/p11-combat-specialist-skills-design.md：I08剪辑转场包及七维验收矩阵。
- docs/audits/skill-system/README.md、issue-register.md及I11-12审查报告。
- docs/implementation/p11-specialist-mapping/editing-transition-resource-mapping.md。

### 2.2 EDIT正式技能与六个方法模块

完整读取：
- .agents/skills/editing-and-transition-design/SKILL.md
- references/core.md（M01：剪辑策略、导演授权与切点设计）
- references/shot-assembly-and-rhythm.md（M02：镜头组接、节奏曲线与叙事省略）
- references/transition-library.md（M03：基础转场、创意转场与转场库）
- references/continuity-and-boundaries.md（M04：跨镜、跨场、跨生成段边界与连续性）
- references/audiovisual-editing.md（M05：声画剪辑、J/L切、声桥与静默接口）
- references/editing-templates-and-review.md（M06：剪辑模板、诊断、修订与复验）

同时读取任务定义、资源注册、n2d_resources任务/资源提取实现、n2d_storyboard面板边界校验、n2d_audio的P13 edit_link编译实现及其直接测试。

### 2.3 规则—测试覆盖矩阵

| 模块 | 专业方法要求 | 当前可确认的测试保护 | D7语义覆盖判断 |
|---|---|---|---|
| M01 | 导演策略、切点/禁切区、许可窗口、真长镜/隐藏缝/常规切镜/混合策略；新增/取消/移动切点须有授权 | EDIT任务注册与条件装配；故事板拒绝面板隐式创建切点 | 未测试已批准/未批准切点、窗口内外切点及策略越权的正反路径 |
| M02 | 镜序、空间/视线/动作/道具/景别衔接；早切/晚切/不切；反应、节奏、时间省略与蒙太奇 | 仅有M02资源触发/装配断言 | 无镜对级语义情境，未验证信息损失、动作重复/漏步、反应知情时点或省略因果 |
| M03 | 硬切、动作/视线/道具匹配、声音桥、遮挡、甩镜、形状匹配、闪白/闪黑、画中画等可选转场 | transition_design触发M03；硬切场景可不装配音频/生成段 | 未验证转场动机、物理来源、匹配关系、失败反例及简化回退 |
| M04 | 区分成片剪辑点、P12生成段边界、P11面板/相位边界、真实媒体时间线；核对状态继承和隐藏缝 | 面板隐式切点负例；P12相关结构/引用测试；EDIT跨段条件资源装配 | 未测试同镜跨段、段内多镜、隐藏缝、状态继承及剪辑点许可的组合语义 |
| M05 | J/L切、声桥、对白完整性、反应时序、听者可知范围、静默、音乐入出；P12/P13事实源分离 | P13 edit_link基本字段、索引及编译；声音记录来源/版本测试 | 未测试声音先后与画面切换关系、角色是否实际听见、对白语义保护及声桥误导反例 |
| M06 | 设计/诊断/审查/授权修订/复验；M机械检查、S专业语义、H真实媒体证据分层 | T01—T03注册、M06必需装配及M09条件装配 | 未测试纯诊断/审查不写回、授权局部修订、越界拒绝、责任源回退和原任务复验 |

### 2.4 任务与资源注册

task-definitions.json中存在N2D-P11-EDIT-T01—T03三个独立任务，均使用N2D-ENTRY-P11-EDIT。三项任务必需装配各自任务资源、M01与M06；T02/T03还必需装配N2D-P11-M09。M02—M05及CAM/BLOCK/ACT、P12/P13、共享审查和回退资源通过明确条件装配。

resource-registry.json登记EDIT入口、三个任务及M01—M06六项方法资源，路径和完整锚点均指向当前正式技能文件。注册/路径/依赖完整不等于专业语义已被测试。

## 3. 测试文件盘点与范围

### 3.1 EDIT直接装配测试

tests/test_n2d_resources.py共86个测试函数；本批逐项盘点全文件，直接纳入EDIT范围的五项为：

| 行 | 测试函数 | 实际断言 |
|---:|---|---|
| 1172 | test_edit_independent_tasks_and_full_module_extraction | T01—T03独立、必需资源、M01—M06锚点及资源正文提取；模块正文主要以长度阈值作存在性保护 |
| 1193 | test_edit_conditional_assembly_and_inherited_dependencies | M02—M05及跨专业资源的条件开启/关闭、错误context类型拒绝 |
| 1232 | test_edit_hard_cut_does_not_require_audio_or_generation | 硬切基础场景装配M02/M03，但不强制M05、P12/P13声音或生成段资源 |
| 1245 | test_edit_compound_boundary_and_audio_are_not_other_task_execution | 复合边界/声音/空间条件装配、资源去重及不自动执行ACT/CAM/BLOCK等兄弟任务 |
| 1267 | test_edit_preserves_existing_p11_task_chains | EDIT横向任务不改变P11纵向T01—T05依赖链 |

这五项均是任务、资源和职责装配测试；没有执行镜对、切点、转场、节奏或声画判断的专业语义断言。

同一文件中P13的test_p13_editing_cross_stage_resources_fail_closed检查P13-T04声音后期资源的条件装配，不属于P11 EDIT专业方法测试，故不计入EDIT覆盖。

### 3.2 其他直接相关或接口测试

| 文件 | 函数盘点 | 纳入判断 |
|---|---:|---|
| tests/test_p11_specialist_integration.py | 全部8个 | 全部读取。覆盖纵向T02/T03、ACT/CAM/BLOCK及动作包的资源协作；没有执行EDIT任务的剪辑专业判断。其兄弟任务排除正则出现EDIT标识，不等于EDIT行为测试。 |
| tests/test_n2d_storyboard.py | 全部17个 | I11-11已完成主体语义审查；本批只复核test_panel_boundary_cannot_create_edit_cut（第171行）作为面板边界负例。该测试验证故事板不得自行创建剪辑点，不验证EDIT如何选择获准切点。 |
| tests/test_n2d_audio.py | 全部20个 | 复核edit_link相关记录。test_compiles_all_explicit_record_types_and_keeps_sources检查P13编译输出保留剪辑关系记录；其余主要为P13声音/Cue结构、来源、版本和CLI，不验证EDIT的J/L切与画面剪辑语义。 |
| tests/test_n2d_sound_records.py | 全部10个 | 复核edit_link作为P13记录类型的索引、查询、必需字段和类型边界；不验证剪辑选择及声音叙事效果。 |
| tests/test_n2d_integration.py | 全部1个 | 合成P10—P14流水线含P13 edit_link记录；断言整体生产索引/交付流程，不是EDIT方法测试。 |
| tests/test_cross_stage_skill_routing.py | 全部22个 | 路由/资源引用契约属于D3/D4；fixture中可见P13声音/音乐/剪辑调用，不构成P11 EDIT镜序/切点/转场方法测试。 |
| tests/test_skill_routing_consistency.py | 全部17个 | 检查横向入口、任务/模块锚点、路由与条件资源声明；不验证剪辑方法。 |
| tests/test_module_reference_policy.py | 全部6个 | 检查任务/模块ID格式、锚点唯一性和归属；不验证专业方法。 |
| tests/test_production_prompt_contract.py | 全部11个 | 检查正式技能入口和跨阶段引用接线；不验证剪辑专业判断。 |

tests/test_n2d_templates.py共21个函数，属于P10模板/风格与资产测试；tests/test_n2d_p12_integration.py的段映射/状态引用测试属于P12结构与编译接口。两者均已盘点相关引用后排除，不将其计作EDIT专业方法覆盖。其他P0—P14无关测试、P13声音制作自身质量测试及旧体系退役测试不重复纳入。

## 4. 新增问题

### AUD-D7-050 — 导演切点权限与剪辑策略判断缺少专业语义正反例

- 维度：D7；状态：confirmed；严重度：S2。
- 规则依据：EDIT-M01规定P11导演拥有场次叙事策略、切点/禁切范围和许可窗口；EDIT只能在授权范围内选择/执行，新增、取消、移动获准切点或改变连续性策略须取得导演批准。
- 证据：test_edit_independent_tasks_and_full_module_extraction、test_edit_conditional_assembly_and_inherited_dependencies只验证任务/资源与条件。test_panel_boundary_cannot_create_edit_cut仅验证面板不能隐式创建剪辑点。未发现测试构造“明确批准的窗口内切点可执行”与“窗口外/禁切区/未授权新增切点必须拒绝或回导演”的成对情境。
- 影响：资源装配通过仍不能证明模型不会把“可切”误作“必须切”，也不能证明不会因节奏偏好自行移动导演切点。
- 建议整改：建立同一镜对的批准/未批准、许可窗口内/外、禁切未解除/已解除正反例；区分建议、批准和执行，不以固定策略标签或切点数量代替授权判断。

### AUD-D7-051 — 镜头组接、节奏曲线与叙事省略缺少方法级正反例

- 维度：D7；状态：confirmed；严重度：S2。
- 规则依据：EDIT-M02要求核对空间/轴线、视线、动作阶段与受力、道具状态、景别信息；比较早切/晚切/不切；节奏由信息变化、动作、对白、反应和等待决定；省略不得破坏因果、责任归属或必要证据。
- 证据：当前EDIT直接测试仅确认M02可按shot_assembly条件装配。未发现镜对级合成测试检查动作重复/漏步、反应镜知情时序、视线落点、道具同一实例连续、合理省略与错误省略、保留静止/留白等规则。
- 影响：M02资源加载成功，无法发现错误动作匹配、无信息增量的重复镜、提前揭示、因果缺口或机械删减停顿。
- 建议整改：用少量合成镜对覆盖动作连续切/重复动作、反应先后、视线匹配、道具交接、可省/不可省过程及保留有叙事功能的长镜/停顿。只对确定性事实做机器断言，节奏价值保留专业语义评审。

### AUD-D7-052 — 基础/创意转场缺少动机与物理依据测试

- 维度：D7；状态：confirmed；严重度：S2。
- 规则依据：EDIT-M03要求先确定转场叙事任务，再选硬切、动作/视线/道具匹配、声音桥、形状匹配、遮挡、甩镜、闪白/闪黑等；技巧必须有实际来源、方向、目标或两侧对应关系，不能为转场新增剧情/物件/能力；移除技巧后更清楚且无叙事损失时应简化。
- 证据：test_edit_conditional_assembly_and_inherited_dependencies仅验证transition_design装配；test_edit_hard_cut_does_not_require_audio_or_generation验证硬切场景的资源最小化。没有测试验证匹配成立/不成立、遮挡覆盖不足、甩镜无目标、声音桥错误暗示同地/同时、无动机闪白及技巧替换/简化。
- 影响：测试可在M03完整漏载语义的情况下通过；模型可能为了使用技巧而虚构物理来源或误导观众时空关系。
- 建议整改：建立基础硬切与创意转场的对照案例，覆盖真实匹配/伪匹配、有效/无效遮挡、甩镜目标存在/缺失、声音桥同源/异地呼应及移除技巧后更清楚的反例；不要求固定转场种类或使用配额。

### AUD-D7-053 — 剪辑点、生成段边界及状态继承缺少EDIT级组合语义测试

- 维度：D7；状态：confirmed；严重度：S2。
- 规则依据：EDIT-M04与技能入口明确区分成片剪辑点、P12生成段边界、P11故事板面板/动作相位边界和真实媒体时间线；同镜可跨生成段、一个生成段可含多镜，段界不自动成为切点；隐藏缝需许可及两侧连续证据，世界状态沿P11有效事件继承。
- 证据：test_panel_boundary_cannot_create_edit_cut保护面板负例；P12集成测试覆盖段/镜/状态引用结构；test_edit_conditional_assembly_and_inherited_dependencies覆盖M04及P12资源装配。未发现将这些边界放在同一合成案例中验证“同镜跨段无切”“段内多镜有获准切点”“隐藏缝缺少批准或连续证据应失败”“状态/动作不得在段界重置”的EDIT语义断言。
- 影响：面板、相位、生成段和剪辑镜头的结构测试各自通过，仍可能在剪辑方案中互相混淆；跨段重复动作、状态重置或将段界误作切点可能漏检。
- 建议整改：构造一个P11镜头源稿映射多个P12生成段、以及一个P12段含多个P11镜头的双向合成案例；加入隐藏缝批准/未批准与状态继承正反例。不要把结构字段未声明的剪辑概念虚构为现有schema字段。

### AUD-D7-054 — 声画剪辑与听者信息边界缺少EDIT级语义测试

- 维度：D7；状态：confirmed；严重度：S2。
- 规则依据：EDIT-M05规定J-cut/L-cut、声桥、对白/反应声、静默及音乐入出；必须区分观众听见与剧中人物听见，保留原对白、说话者、否定/限定词和反应时序；P12负责生成段内声音事实，P13负责独立Cue/后期音轨/声桥制作，EDIT消费并引用，不复制Cue事实源。
- 证据：n2d_audio.py对edit_link仅要求from_span/to_span，并把cut_kind、sound_bridge、rationale作为文本输出；test_n2d_audio.py和test_n2d_sound_records.py验证P13记录结构、来源及编译/索引。未发现测试验证J-cut声音先入是否剧透、L-cut反应是否早于听到关键信息、异地声音不使人物无依据回头、否定词/原对白不可被切掉、P12/P13声音来源不被混淆。
- 影响：P13 edit_link字段和编译链路正常不代表声画关系专业正确；结构合法但人物听觉知识、对白语义或跨阶段声音责任可能错误。
- 建议整改：用一组双场景正反例覆盖J/L切、同源声桥与异地呼应、人物实际可闻范围、对白跨镜/跨段原字序、静默层次及Cue引用。真实听审/混音必须单独标为H层媒体验收，不能由文本测试代替。

### AUD-D7-055 — EDIT诊断/审查只读、授权修订与复验闭环缺少任务级测试

- 维度：D7；状态：confirmed；严重度：S2。
- 规则依据：EDIT-T02为诊断与授权修订，T03为专业审查；纯诊断/审查不写回，只有明确授权才修改剪辑责任源；涉及导演决定、空间、摄影、动作/表演、P12段界或P13声音时应回对应事实源；修订后需复验并恢复原任务。
- 证据：task-definitions.json及test_edit_independent_tasks_and_full_module_extraction验证T02/T03独立注册、M06/M09装配；test_edit_preserves_existing_p11_task_chains验证横向任务不改变纵向链。未发现T02/T03入口行为测试覆盖只读诊断、只读审查、授权局部修订、越界写回拒绝、回责任源和原任务复验。
- 影响：任务注册和M06装配无法保护诊断/审查边界；可能出现纯审查写回、越权改动导演切点或由EDIT直接改写BLOCK/CAM/P12/P13事实。
- 建议整改：对T02/T03分别建立只读、授权修订、未授权越界及修订后复验场景；断言只修改授权责任源，其他事实保持不变，并返回原任务位置。M/S/H证据层应分别断言，不能将文本推演或机器PASS冒充真实媒体验收。

## 5. 历史问题复核

| 问题 | 本批处理 |
|---|---|
| AUD-D7-002 | 继续needs_research/S1；本批完成EDIT相关限定审查，REAL/MARTIAL/FANTASY及P12—P14剩余测试断言仍未完成 |
| AUD-D7-040—044 | 属I11-11纵向故事板/状态/摄影投影范围；保持原状态，不重复登记 |
| AUD-D7-045—049 | 属I11-12 ACT/CAM/BLOCK范围；保持confirmed/S2，不重复登记 |
| AUD-D7-032 | 属P14 Cue来源证据边界；本批仅将P13 edit_link作为接口参考，不改变其状态 |

## 6. 覆盖边界与未执行项

- 完成：EDIT正式入口、T01—T03、M01—M06、任务/资源注册和跨阶段映射的静态交叉审查。
- 完成：tests/test_n2d_resources.py全86个函数盘点，五个EDIT直接装配测试逐项核对。
- 完成：test_p11_specialist_integration.py全部8个函数、test_n2d_storyboard.py全部17个函数的范围核对；后者主体不重复I11-11审查。
- 完成：P13相关tests/test_n2d_audio.py全部20个函数、tests/test_n2d_sound_records.py全部10个函数及tests/test_n2d_integration.py唯一端到端函数的接口边界核对。
- 完成：相关路由/引用测试及P12段界测试的职责排除判断；不将D3/D4或P12/P13结构测试计作EDIT专业方法覆盖。
- 未执行：Python测试、CLI、项目辅助核验或GitHub Actions CI。
- 未执行：真实剪辑软件时间线、真实视频/音轨、演员表演、摄影/空间现场验证、真实模型调用或媒体生成。
- 未修改：技能正文、任务定义、资源注册、Schema、实现、测试、fixture及作品内容。
- 结论保持`reviewed_static_partial`；不得据此宣称剪辑专业方法、自动化测试、CI或真实媒体已通过。

## 7. 后续建议

后续整改应另立实施设计并经用户审阅，不在本审查PR中直接修改执行行为。优先把上述缺口转化为小型合成场景和可判定的正反例；保留导演授权、真实媒体验收和艺术判断中不能由机械断言替代的部分。AUD-D7-002继续作为剩余测试断言语义审查总项跟踪。
