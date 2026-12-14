# I11-23：P10模板、提示词引用与74张风格卡测试语义补审（D7）

- 子Issue：[#498](https://github.com/dehuadong/novel-to-drama/issues/498)
- 父工单：[#244](https://github.com/dehuadong/novel-to-drama/issues/244)
- 前序批次：I11-22 / PR #497
- 审查基线：`fd30f3bb1ee0a47e5fed7efc8469559f71481649`
- 审查分支：`audit/i11-23-p10-templates-style-library-review`
- 目标集成分支：`implementation/p11-specialist-integration`
- 审查维度：D7（测试有效性）
- 报告状态：`reviewed_static_partial`
- 范围：3个测试文件42项方法；74张风格卡逐卡结构/证据层级盘点；模板、引用、风格库实现及P10权威专业规则交叉核对。
- 本批未运行Python测试、CLI、CI或真实模型/媒体验证；未修改技能、模板实现、提示词编译器、风格卡、catalog、Schema、测试、fixture或作品内容。

## 1. 总体结论

本批完成以下静态审查：

| 文件 | 方法数 | 结果 |
|---|---:|---|
| `tests/test_n2d_templates.py` | 21 | 全部逐方法审查 |
| `tests/test_prompt_references.py` | 12 | 全部逐方法审查 |
| `tests/test_style_library.py` | 9 | 全部逐方法审查 |
| **合计** | **42** | **完成** |

74张风格卡的目录、结构和证据层级盘点结果：

- 卡片ID为01—76，缺少67、70，共74张；ID无重复。
- 每张卡均有11个参数槽位，共814个槽位对象；本批逐卡检查确认无缺失槽位、空baseline_candidate。
- 媒介分布：真人56、二维10、三维5、混合2、分支1。
- `researched_full_card` 14张；`original_candidate` 60张。
- **74张卡的`verification_status`全部为`research_text_only`；没有任何一张标记为`media_verified`。**
- 14张完整研究卡均包含visual/performance两类示例；60张候选卡均无examples。此分类与当前数据声明一致，不应把60张候选卡误报为已完成深度研究，也不应把14张完整研究卡误报为影像验证通过。

当前测试对卡片ID、媒介、11槽位结构、基础字段、索引派生和部分查询行为有覆盖；但没有测试证明74张卡每个槽位的专业语义正确，也没有测试校验卡片的研究来源证据或`verification_status`与证据状态之间的约束。14张完整研究卡的专项断言集中在参考角色短语、示例类型/非空和P10/P11/P12提取一致性，没有覆盖其余10个槽位的专业准确性。

因此新增 **AUD-D7-086（confirmed / S2）**：风格库测试验证结构与汇总指标，但缺少逐卡专业语义/证据状态测试，无法发现错误的候选参数、媒介/阶段条件或缺乏证据却标为已验证的卡片状态。该问题描述的是测试保护缺口，不表示本批已证明某张卡片内容错误。

D7全局覆盖矩阵更新为 **33个文件/392个方法有全文件逐方法静态审查证据**；剩余2个文件/87个方法仍为部分审查、定向审查或证据不足。AUD-D7-002继续`needs_research / S1`，不能关闭。

## 2. 权威专业规则与事实源

本批核对了：

- `AGENTS.md`、七维审查框架、I11-20/I11-21/I11-22报告、问题总登记及审查目录。
- `.agents/skills/visual-asset-prompt-design/SKILL.md`。
- `references/style-library/translation.md`（N2D-STYLE-TRANSLATE）。
- `references/asset-image-layout-and-purity.md`（N2D-P10-M03及模板事实源）。
- `references/master-reference-derivative-prompt-examples.md`（母版引用与差异正文方法）。
- `style-card.schema.json`、`fit-rules.json`、`catalog.json`及74张实际卡片。
- `scripts/n2d_templates.py`、`scripts/n2d_compile.py`、`scripts/n2d_validation.py`、style_library.py。
- `tests/fixtures/p10_prompt_examples.json`（9个模板示例）与`p10_style_translation_execution.json`（4个独立专业转译案例）。

关键专业规则边界：

1. 风格卡只提供候选参数；不是可直接投喂提示词，也不是固定剧情、镜头、天气、动作、特效或模型能力保证。
2. P10按真实资产对象、身份/空间/道具事实和已确认模板逐槽转译；不能由风格候选覆盖身份、年龄、时代、服饰、空间拓扑、实体结构、当前状态或固定版式。
3. 四格人物身份母版是基础；八格仅在有具体细节目标时追加，并引用已有或明确规划的四格身份母版。模板正文不能作为投喂提示词。
4. 衍生提示词只写本次变化和必要保持项；参考ID、机器记录、理由及转译证据留在正文外。
5. P10静态资产不写动作过程或镜头运动；白模只允许几何/参考职责及必要禁项转译，不继承最终视觉风格。
6. `EVIDENCE_MATCHED`只表示机械匹配；`DECLARED_ONLY`只表示声明了母版依赖；`RECORD_MATCHED`表示匹配到项目记录。均不等于专业验收或媒体已生成。
7. 风格卡中的作者名仅作选型标签；投喂正文必须转译为实际可见描述，不以姓名代替画面。混合媒介必须确认角色/背景职责；分支卡必须明确分支。

## 3. 42项测试方法逐方法审查矩阵

### 3.1 `tests/test_n2d_templates.py`（21项）

| 方法 | 断言实际保护 | 边界/未覆盖 |
|---|---|---|
| `test_style_translation_evidence_and_media_decisions` | CHAR-4/SCENE-MASTER/PROP-1的候选证据缺失、合法匹配、正文落点、理由不入正文及错误候选；另检查分支/混合卡缺少决策时拒绝。 | 只覆盖3类模板和指定卡；不验证转译语义是否忠实资产事实。 |
| `test_style_reference_roles_and_conditional_exclusions` | 人物身份参考职责、planned声明、参考ID不进入正文、风格候选按对象转译及tone候选不强制写入。 | 只覆盖卡09和单个人物换装样例；不验证实际素材绑定。 |
| `test_static_vfx_independent_style_translation` | 独立静态VFX不依赖固定模板；转译证据、提示词空值/占位符/引用token及正文落点检查。 | 仅一个静态VFX正例；不验证VFX机制是否符合真实剧本。 |
| `test_reject_orphan_style_evidence_and_conflicting_vfx_modes` | 无style_ref时拒绝孤立转译证据；静态VFX拒绝template_id和derivative模式。 | 对错误组合做定向拒绝，不覆盖全部payload字段类型。 |
| `test_all_templates` | 9种模板均可查询和编译；检查必填字段、缺字段/未知字段拒绝、变量进入正文、编译结果稳定及NEEDS_REVIEW状态。 | 通用“测试事实”填充；不能证明每个模板专业语义正确，专业字段由其他方法补充。 |
| `test_back_view_replaces_existing_view` | PROP-4右上/左下背视图替换原格位、不增加格数，非法第五格控制拒绝。 | 两种支持位置和一个非法值；不覆盖所有格位冲突组合。 |
| `test_scene_planned_reference_and_geometry` | SCENE-5的尺度、方向、五个视角、空间事实进入正文且不泄漏模板/管理文字。 | 实际调用的是模板CLI，未传references；方法名中的planned reference并未在此方法验证，引用契约由其他测试覆盖。 |
| `test_white_model_rejects_final_style_candidates` | WHITE-EMPTY/WHITE-BLOCK拒绝imaging/materials/tone/color/vfx风格转译，只允许reference_roles/negative_constraints。 | 仅使用卡09和列举槽位；不穷尽其他卡/其他候选。 |
| `test_white_model_base_geometry` | 两类白模模板保留用户给定几何及正交轴测要求，缺少空间边界字段时失败。 | 几何内容以字符串保留断言为主，不验证坐标/拓扑求解。 |
| `test_white_derivative_professional_fields` | WHITE-EMPTY/WHITE-BLOCK差异输入字段齐全、逐字段缺失失败、参考母版类型/asset_id匹配、只声明依赖而不伪称已解析。 | 检查字符串进入正文和母版声明，不验证真实项目记录解析；该路径由CLI/record测试补充。 |
| `test_prop_derivative_professional_fields` | PROP-1/PROP-4衍生字段完整、逐字段缺失失败、母版asset_id错误拒绝、背面格替换及非法位置拒绝。 | 未验证真实项目记录解析；只验证所给字符串被编译。 |
| `test_scene_derivative_professional_fields` | SCENE-MASTER/SCENE-5衍生差异字段、机位/五向观察/光照事实、缺字段及母版类型错误拒绝。 | 不执行空间几何语义判断；检查的是结构和文本保留。 |
| `test_independent_professional_style_execution` | 4个合成资产案例（人物/场景/道具/VFX）执行风格证据匹配、正文落点、理由外置和转译缺失拒绝。 | Fixture明确为合成案例；不验证真实作品事实或模型图像结果。 |
| `test_continuous_scene_asset_identity_boundaries` | 人物身份ID、场景/道具asset_id错误母版引用拒绝，修正为同一实体后接受声明。 | 仅5组声明层正反例；不验证项目记录、revision、跨工作线共享和真实连续性。 |
| `test_character_derivative_professional_fields` | CHAR-4/CHAR-8/GROUP-3的衍生字段、母版模板、身份/实体匹配、缺少专属字段及错误实体拒绝。 | 只检查声明依赖和正文保留，不证明细节板已读取母版图像。 |
| `test_character_medium_and_identity` | CHAR-4/CHAR-8/GROUP-3的字段映射、媒介文字、四格/八格差异、人物身份和群像差异表达。 | 三个代表模板和单一二维案例；不覆盖全部媒介/正式项目配置。 |
| `test_master_and_prop_professional_examples` | SCENE-MASTER、PROP-1、PROP-4完整字段示例、空间/实体事实保留、部分风格转译和背面视图替换。 | 只覆盖一个场景母版及两种道具模板；语义主要由字符串断言保护。 |
| `test_back_view_preserves_interpolated_facts` | 格位替换时，用户正文中同名文字事实不被误删，背面视图仍按指定格位生成。 | 单个右上样例；不覆盖其他格位及多处重复文本。 |
| `test_shared_style_to_independent_prompt` | 从卡01查询、推荐、P10提取到CHAR-4模板/统一编译/Prompt Check的连接；候选只转译为可见描述，非视觉动作槽不进入P10。 | 仅卡01与CHAR-4；不验证所有卡的内容正确性。 |
| `test_shared_style_cross_phase_and_media_decisions` | 卡库可列出74张；二维/三维/混合/分支代表卡在P10/P11/P12/P14提取，验证槽位差异、版本、分支及混合角色决策。 | 每种媒介只选一张代表卡；不遍历所有74张卡的阶段提取。 |
| `test_unknown_template` | 未知模板CLI返回失败。 | 只检查退出码，不检查诊断码或错误可读性。 |

### 3.2 `tests/test_prompt_references.py`（12项）

| 方法 | 断言实际保护 | 边界/未覆盖 |
|---|---|---|
| `test_planned_reference` | planned引用、token到资产映射、未知引用、模板变量和planned引用错误slot拒绝。 | 不覆盖重复资产ID、非法status、bound状态字段缺失等全部引用结构。 |
| `test_no_reference` | 无引用时纯文字提示词通过引用检查。 | 仅一个正常无引用样例。 |
| `test_public_cli_all_nine_examples` | 9个公开模板示例通过CLI；引用token合法/未知token、变量占位符和planned错误slot的正反路径。 | 对每个有引用案例只追加第一条引用token，不穷尽多引用组合。 |
| `test_unified_image_cli_reuses_all_locked_templates` | 9个锁定模板经统一compile image入口可用，输出与模板编译器一致；CHAR-8带同身份CHAR-4 planned引用。 | 只验证模板入口复用和文本一致，不验证实际项目记录解析。 |
| `test_unified_image_planned_reference_contract` | planned引用不进入prompt；prompt内引用token、引用slot错误及无引用时引用token均拒绝。 | 主要检查单个CHAR-4引用；其他模板引用角色由其他方法覆盖。 |
| `test_detail_board_identity_master_contract` | CHAR-8必须且只能声明一个相同identity_id的CHAR-4母版；planned/available均可作为声明状态，ID不进入正文。 | available在此仍只是声明，不证明图像已真实挂载；没有验证bound素材实际存在。 |
| `test_detail_board_resolves_project_master` | 临时项目配置、资产清单和production state中的CHAR-4记录解析；正确记录匹配，身份/模板错误、跨工作线无授权失败，显式共享后通过。 | 仅测试CHAR-8与CHAR-4身份母版；不覆盖其他模板的项目记录解析组合。 |
| `test_derivative_contract_fingerprint` | 衍生约束进入派生SHA；约束变化导致指纹变化，旧template_sha256被拒绝。 | 单个PROP-4样例；不测试所有模板指纹兼容边界。 |
| `test_derivative_prop_back_view_control` | PROP-4合法背视图替换保留其余格位/结构，非法格位和非PROP-4模板拒绝。 | 两个合法格位、两个非法组合。 |
| `test_derivative_specific_inputs` | 9种模板各自的衍生专属字段必须齐全；逐字段缺失触发INVALID_DERIVATIVE_VALUES。 | 不对每个字段做语义值验证；字段内容仍由专业输入负责。 |
| `test_derivative_master_record_contract` | WHITE-EMPTY母版类型/asset_id匹配、声明依赖、项目记录已解析、记录缺失及记录实体不匹配的正反例。 | 以直接构造resolved_records为主；不覆盖所有scope/revision错误组合。 |
| `test_white_block_derivative_project_cli` | WHITE-BLOCK通过项目CLI解析真实临时资产记录，验证母版来源、提示词独立性、白模正文和母版记录错配拒绝。 | 一个临时项目/一条母版记录；不验证真实production目录和真实图像。 |

### 3.3 `tests/test_style_library.py`（9项）

| 方法 | 断言实际保护 | 边界/未覆盖 |
|---|---|---|
| `test_baseline` | 74个ID集合、14张完整研究卡集合、媒介数量分布、814个槽位对象及derive输入顺序稳定性。 | 814是74×11的槽位对象数，不是814个独立专业参数；不检查槽位内容正确性或来源证据。 |
| `test_complete_eleven_slot_contract_and_media_index` | 遍历全部74张卡，检查媒介分类、11个槽位、baseline非空、字段存在、数组类型、卡级conditions/risks非空。 | 只验证结构/非空，不验证候选专业准确性、阶段适用、媒体事实或条件逻辑；conditions类型断言有一处重复。 |
| `test_extension_and_invalid_cards` | 新增77号卡可扩展；缺少槽位与JSON语法错误拒绝。 | 未覆盖ID/anchor冲突、错误媒介分支、未知字段、verification状态错误等所有Schema边界。 |
| `test_catalog_drift_and_rebuild` | catalog与derive结果一致；validate/list/search/filter拒绝过期catalog；build-index恢复派生索引。 | catalog只包含索引字段，不包含11槽位专业正文；重建一致不代表源卡内容正确。 |
| `test_query_interfaces` | list/get/search/filter的基本接口；分支卡在真人/三维筛选下需确认；混合卡需角色；错误ID、未知媒介和空搜索拒绝。 | 查询结果只以总数/代表项核对；未遍历所有卡的每个查询别名/标签召回。 |
| `test_recommend` | 显式媒介、标签匹配、author_group去重、用户指定卡、媒介冲突、混合媒介决策和无偏好匹配状态。 | 不验证完整排序/tie-break契约和不同tags/tasks组合的稳定性；推荐是候选排序，不是专业优劣评判。 |
| `test_shared_cards_have_no_phase_research_shorthand` | 遍历全部74张卡，拒绝M01—M09裸模块编号残留。 | 仅检查指定缩写正则，不验证卡片其他事实/引用/阶段内容。 |
| `test_full_card_specific_reference_roles` | 对14张完整研究卡逐张检查reference_roles特定短语、visual/performance示例类型和非空，并检查P10/P11/P12提取保留该槽。 | 其余10槽未逐张做专业语义断言；示例只检查类型/非空，不验证来源、准确性或可迁移性。 |
| `test_phase_extract` | 卡09的P10/P11/P12/P14槽位差异；卡47分支决策、卡28混合角色决策；版本/阶段/分支错误拒绝。 | 仅卡09验证阶段槽位，卡47/28验证决策；没有对74张卡逐卡执行所有适用阶段提取。 |

## 4. 74张风格卡逐卡盘点

### 4.1 全量卡片目录

分类：F = `researched_full_card`；C = `original_candidate`。所有74张卡均为`research_text_only`；所有卡均有11个槽位、非空baseline_candidate。F类每张含2个示例（visual/performance）；C类无示例。

| ID | 卡片名称 | 媒介 | 分类 | 槽位 |
|---|---|---|---|---:|
| 01 | 张艺谋 | 真人 | F | 11 |
| 02 | 陈凯歌 | 真人 | C | 11 |
| 03 | 冯小刚 | 真人 | C | 11 |
| 04 | 周星驰 | 真人 | C | 11 |
| 05 | 宁浩 | 真人 | C | 11 |
| 06 | 乌尔善 | 真人 | F | 11 |
| 07 | 路阳 | 真人 | F | 11 |
| 08 | 毕赣 | 真人 | C | 11 |
| 09 | 徐克 | 真人 | F | 11 |
| 10 | 王家卫 | 真人 | F | 11 |
| 11 | 杜琪峰 | 真人 | C | 11 |
| 12 | 袁和平 | 真人 | F | 11 |
| 13 | 彭顺 | 真人 | C | 11 |
| 14 | 陈可辛 | 真人 | C | 11 |
| 15 | 李少红 | 真人 | C | 11 |
| 16 | 刘镇伟 | 真人 | C | 11 |
| 17 | 李安 | 真人 | C | 11 |
| 18 | 侯孝贤 | 真人 | C | 11 |
| 19 | 杨德昌 | 真人 | C | 11 |
| 20 | 蔡明亮 | 真人 | C | 11 |
| 21 | 王童 | 真人 | C | 11 |
| 22 | 黑泽明 | 真人 | C | 11 |
| 23 | 北野武 | 真人 | C | 11 |
| 24 | 今村昌平 | 真人 | C | 11 |
| 25 | 是枝裕和 | 真人 | C | 11 |
| 26 | 河濑直美 | 真人 | C | 11 |
| 27 | 岩井俊二 | 真人 | C | 11 |
| 28 | 押井守 | 混合 | C | 11 |
| 29 | 大友克洋 | 二维 | C | 11 |
| 30 | 铃木敏郎 | 二维 | C | 11 |
| 31 | 高畑勋 | 二维 | C | 11 |
| 32 | 奉俊昊 | 真人 | C | 11 |
| 33 | 朴赞郁 | 真人 | F | 11 |
| 34 | 李沧东 | 真人 | C | 11 |
| 35 | 金炯柱 | 真人 | C | 11 |
| 36 | 诺兰 | 真人 | C | 11 |
| 37 | 维伦纽瓦 | 真人 | C | 11 |
| 38 | 塔伦蒂诺 | 真人 | C | 11 |
| 39 | 大卫·芬奇 | 真人 | F | 11 |
| 40 | 韦斯·安德森 | 真人 | C | 11 |
| 41 | 大卫·林奇 | 真人 | C | 11 |
| 42 | 库布里克 | 真人 | C | 11 |
| 43 | 泰伦斯·马利克 | 真人 | C | 11 |
| 44 | 昆汀 | 真人 | C | 11 |
| 45 | 索德伯格 | 真人 | C | 11 |
| 46 | 雷德利·斯科特 | 真人 | C | 11 |
| 47 | 卡梅隆 | 分支（真人/三维） | C | 11 |
| 48 | 温子仁 | 真人 | C | 11 |
| 49 | 塔可夫斯基 | 真人 | C | 11 |
| 50 | 帕索里尼 | 真人 | C | 11 |
| 51 | 低机位暖光静观 | 真人 | C | 11 |
| 52 | 罗杰·狄金斯 | 真人 | F | 11 |
| 53 | 霍伊特·范·霍特 | 真人 | C | 11 |
| 54 | 牛顿·托马斯·西格尔 | 真人 | C | 11 |
| 55 | 维托里奥·斯托拉罗 | 真人 | C | 11 |
| 56 | 大流士·孔吉 | 真人 | C | 11 |
| 57 | 荒木经惟 | 真人 | C | 11 |
| 58 | 安妮·莱博维茨 | 真人 | C | 11 |
| 59 | 艾曼努尔·卢贝兹基 | 真人 | C | 11 |
| 60 | 罗伯特·理查德森 | 真人 | C | 11 |
| 61 | 斯文·尼奎斯特 | 真人 | C | 11 |
| 62 | 吉卜力 | 二维 | C | 11 |
| 63 | 新海诚 | 二维 | C | 11 |
| 64 | MAPPA | 二维 | F | 11 |
| 65 | 国漫3D仙侠 | 三维 | F | 11 |
| 66 | 暗黑神话游戏CG | 三维 | F | 11 |
| 68 | 押井守（动画向） | 混合 | C | 11 |
| 69 | 罗小黑 | 二维 | C | 11 |
| 71 | 国漫3D进阶水墨 | 三维 | F | 11 |
| 72 | 东方神话3D奇幻 | 三维 | F | 11 |
| 73 | 皮克斯 | 三维 | C | 11 |
| 74 | 迪士尼经典 | 二维 | C | 11 |
| 75 | 平面色块插画 | 二维 | C | 11 |
| 76 | 高反差粗线漫画 | 二维 | C | 11 |


### 4.1.1 逐卡提取与reference_roles测试覆盖索引

为避免把“卡片可被load_cards读取”误读为“卡片已通过阶段提取/引用职责语义测试”，逐卡区分如下：

| ID | 阶段提取/引用职责专项测试 |
|---|---|
| 01 | reference_roles在P10/P11/P12提取中保持一致；另有P10风格提取并用于CHAR-4编译。 |
| 02—05 | 无逐卡阶段提取或reference_roles专项断言。 |
| 06—07 | reference_roles在P10/P11/P12提取中保持一致；没有其余槽位逐卡语义断言。 |
| 08 | 无逐卡阶段提取或reference_roles专项断言。 |
| 09 | reference_roles在P10/P11/P12保持一致；另检查P10/P11/P12/P14槽位数量/一致性。 |
| 10 | reference_roles在P10/P11/P12提取中保持一致；没有其余槽位逐卡语义断言。 |
| 11 | 无逐卡阶段提取或reference_roles专项断言。 |
| 12 | reference_roles在P10/P11/P12提取中保持一致；没有其余槽位逐卡语义断言。 |
| 13—27 | 无逐卡阶段提取或reference_roles专项断言。 |
| 28 | P10混合媒介缺少角色声明时要求决策；提供character/background角色后可提取。未检查reference_roles候选语义。 |
| 29—32 | 无逐卡阶段提取或reference_roles专项断言。 |
| 33 | reference_roles在P10/P11/P12提取中保持一致；没有其余槽位逐卡语义断言。 |
| 34—38 | 无逐卡阶段提取或reference_roles专项断言。 |
| 39 | reference_roles在P10/P11/P12提取中保持一致；没有其余槽位逐卡语义断言。 |
| 40—46 | 无逐卡阶段提取或reference_roles专项断言。 |
| 47 | P11分支卡缺少branch时要求决策；提供真人分支后可提取。未检查reference_roles候选语义。 |
| 48—51 | 无逐卡阶段提取或reference_roles专项断言。 |
| 52 | reference_roles在P10/P11/P12提取中保持一致；没有其余槽位逐卡语义断言。 |
| 53—63 | 无逐卡阶段提取或reference_roles专项断言。 |
| 64—66 | reference_roles在P10/P11/P12提取中保持一致；没有其余槽位逐卡语义断言。 |
| 68—69 | 无逐卡阶段提取或reference_roles专项断言。 |
| 71—72 | reference_roles在P10/P11/P12提取中保持一致；没有其余槽位逐卡语义断言。 |
| 73—76 | 无逐卡阶段提取或reference_roles专项断言。 |

注：上述“无专项断言”不表示卡片未被Schema/结构加载；表示测试没有以该卡ID逐项验证阶段提取结果或reference_roles专业内容。14张完整研究卡均有reference_roles短语断言，并逐张检查该槽在P10/P11/P12提取中保持一致；卡01另有P10提示词编译使用，卡09另有P10/P11/P12/P14完整槽位提取测试。对全量阶段提取仍未逐卡覆盖。

### 4.2 结构与证据层级统计

| 项目 | 结果 | 解释 |
|---|---:|---|
| 卡片总数 | 74 | ID 01—76，排除67/70 |
| 真人 | 56 | 含真人/摄影候选 |
| 二维 | 10 | 二维动画/插画类 |
| 三维 | 5 | 三维动画/CG类 |
| 混合 | 2 | 角色与背景混合媒介 |
| 分支 | 1 | 卡47，必须选真人或三维分支 |
| 每卡参数槽位 | 11 | imaging/form/tone/color/atmosphere/optics/materials/performance/vfx/reference_roles/negative_constraints |
| 槽位对象合计 | 814 | 74×11 |
| researched_full_card | 14 | 01/06/07/09/10/12/33/39/52/64/65/66/71/72 |
| original_candidate | 60 | 简化候选，不等同完整研究卡 |
| research_text_only | 74 | 当前均无media_verified状态 |
| visual/performance示例 | 28 | F类每卡各1个 |
| media_verified | 0 | 当前无卡片达到该标记 |

### 4.3 11个槽位的结构检查范围

74张卡每张均有以下11个槽位，所有槽位均包含非空`baseline_candidate`，并按Schema具有`optional_techniques`与`conditions`数组：

1. `imaging`：成像观感。
2. `form`：形体/造型表现。
3. `tone`：影调。
4. `color`：色彩。
5. `atmosphere`：环境介质。
6. `optics`：光学/构图。
7. `materials`：材质。
8. `performance`：表演/动作节奏。
9. `vfx`：特效表现。
10. `reference_roles`：参考职责候选。
11. `negative_constraints`：风险排除候选。

这证明结构字段存在和非空，不证明候选内容专业正确。60张C类候选卡的baseline多为简短的可见技法摘要；14张F类卡包含更完整的候选描述、逐槽条件/可选技法和visual/performance示例。两者证据深度不能混为一谈。

### 4.4 14张完整研究卡的证据边界

完整研究卡ID：01、06、07、09、10、12、33、39、52、64、65、66、71、72。

测试逐张保护了：
- 指定reference_roles候选短语；
- visual与performance两类示例存在；
- 示例文本和usage非空；
- reference_roles在P10/P11/P12提取中保持一致。

但未验证：
- 每张卡其他10个槽位的候选准确性；
- 每个候选的来源材料、引用依据或可复核证据；
- 候选参数的实际媒介适配、条件触发和跨阶段取舍是否符合专业方法；
- 任何卡片是否经过实际图像/媒体验证。

14张卡的`source_type=researched_full_card`仅表示内容结构层级；`verification_status=research_text_only`明确表明仍是文字研究状态。当前没有卡片被标为`media_verified`。这不是状态误报，但测试没有保护“状态不得在缺少验证证据时被错误提升”的转移规则。

## 5. 模板、引用与编译链审查结论

### 5.1 模板

- 固定模板集合9种：CHAR-4、CHAR-8、SCENE-MASTER、SCENE-5、PROP-1、PROP-4、GROUP-3、WHITE-EMPTY、WHITE-BLOCK。
- `test_all_templates`遍历9种模板验证必填字段和基础编译；其他测试针对人物、场景、道具、群像、白模及背视图补充专业输入。
- 衍生编译要求字段集合精确匹配，缺字段/额外字段会拒绝；模板/衍生约束参与SHA指纹。
- 人物八格CHAR-8要求唯一同身份CHAR-4声明；其他衍生模板按允许母版类型和identity_id/asset_id匹配。
- 实际项目解析由`resolved_records`路径核对记录kind、template_id、实体ID；项目CLI测试覆盖CHAR-8和WHITE-BLOCK代表案例。
- 机械编译仅声明依赖或匹配项目记录，不代表母版图已生成/绑定或专业验收通过。

### 5.2 引用

- `check_prompt_references`检查reference记录、planned/bound状态、slot/file约束、token映射及模板变量。
- 固定模板提示词正文禁止包含`[REF:...]`；引用接线留在正文外。
- 临时项目测试验证CHAR-8的身份母版项目记录、scope/workline共享和错误实体拒绝。
- 当前测试没有穷尽所有模板/所有引用角色/多引用组合，也没有真实图像素材绑定和媒体一致性测试。

### 5.3 风格库机械链

- `load_cards`遍历cards目录，Schema校验字段类型/枚举/额外字段，检查ID与文件名/anchor一致性、媒介分支和完整研究卡示例类型。
- `derive`只生成catalog索引字段，不复制11槽位正文；catalog一致性只能验证派生索引未漂移，不能验证源卡内容准确。
- `query`每次重载卡片并重算catalog；list/get/search/filter检查索引状态、路径、媒介、标签及结果。
- `recommend`基于显式媒介和tag/task精确命中计分，按ID打破同分，再按author_group去重；明确返回需要用户决策，不能当作风格质量排序。
- `extract`按P10/P11/P12/P14槽位表提取；分支卡要求branch，混合卡要求character/background角色说明；版本不符拒绝。
- 当前fit-rules没有P13阶段提取；这与本库承担视觉风格参数、P13声音设计独立执行的职责边界一致。
- `compile_prompt`验证style_ref、版本/SHA、阶段提取、分支/混合角色、候选是否属于当前卡和阶段、转译文本是否落入正文；理由不进入正文。机械EVIDENCE_MATCHED不代表语义验收。

## 6. 问题登记

### 新增 AUD-D7-086

- **状态：confirmed / S2**
- **问题：** 风格库测试只验证74张卡的ID/媒介/11槽位结构、非空字段、汇总数量及catalog派生一致性；14张完整研究卡专项测试只检查reference_roles短语、visual/performance示例类型/非空和阶段提取一致性。没有测试逐卡验证11槽位的专业语义、媒介/阶段条件正确性、候选来源证据或verification_status提升门槛。当前74张卡均为research_text_only，故未发现实际卡片被错误标为media_verified；但测试无法防止未来错误内容或错误状态进入库。
- **影响：** 结构校验和索引重建可通过，但错误候选/条件或未经验证的卡片状态可能仍被接受；无法把74张卡的专业内容作为已测试的可靠规则使用。
- **建议后续：** 将卡片语义审核与机械Schema分开；对每张卡明确可追溯来源、媒介适用、槽位职责、条件/风险及证据状态；为完整研究卡建立逐槽正反例/审查证据，并对verification_status状态转移设置可验证门槛。该建议仅作为问题后续处理方向，本批未设计或实施整改。

### 既有问题状态

| 问题 | 本批结论 |
|---|---|
| AUD-D7-002 | 继续`needs_research / S1`；全局D7仍剩2个文件/87个方法未获得全文件逐方法审查证据。 |
| AUD-D7-003/004 | 沿用resolved；本批未发现使既有结论失效的新证据。 |
| AUD-D7-035/036/037 | 继续confirmed/S2；本批不涉及路由/授权/P5输入门槛。 |
| AUD-D7-085 | 继续probable/S2；CI AST动态路径隔离问题不属于本批范围。 |
| AUD-D7-086 | 新增confirmed/S2；风格卡专业语义和证据状态缺少测试保护。 |

## 7. D7全局覆盖进度

承接I11-22的30个文件/350个方法全文件逐方法审查证据，本批新增3个文件/42个方法：

| 审查状态 | 文件数 | 方法数 | 说明 |
|---|---:|---:|---|
| 有明确全文件逐方法静态审查证据 | **33** | **392** | 本批新增3个文件/42项方法 |
| 部分审查、定向审查或证据不足 | **2** | **87** | 不代表87项完全未读；包含前序已定向审查方法 |
| 总计 | **35** | **479** | 当前I11-20基线测试树总量 |

剩余2个文件：
- `tests/test_n2d_resources.py`：86项；已有全量方法盘点及多阶段定向审查，但未完成全文件逐方法语义审查（I11-24）。
- `tests/test_p10_p12_artifact_routing_acceptance.py`：1项；尚待全方法语义审查（I11-25）。

AUD-D7-002仍不满足关闭条件。以上计数是审查证据覆盖，不等于D7问题全部关闭，也不等于专业行为/媒体结果已验证。

## 8. 验证范围与限制

**已完成：**
- 读取仓库协作规则、七维审查框架、问题总登记、README索引及I11-20/I11-21/I11-22报告。
- 读取三个目标测试文件全部42项方法及直接相关fixture。
- 交叉核对P10技能入口、风格转译权威规则、模板规范、母版/衍生方法、Schema、fit-rules、catalog、模板编译、引用检查、风格库实现。
- 逐卡读取74张卡片，核对ID、名称、媒介、source_type、verification_status、11槽位、baseline非空、条件/风险/示例层级。
- 更新D7全局覆盖矩阵，新增AUD-D7-086。

**未执行：**
- 未运行Python/unittest、CLI、CI或项目辅助核验。
- 未调用真实模型、生成或验收图像/视频/音频。
- 未执行真实作品production初始化、素材挂载或端到端项目演练。
- 未修改技能、模板、编译器、Schema、卡片、catalog、测试、fixture、CLI、CI或作品。

因此报告状态为`reviewed_static_partial`。结构和代码静态检查不能替代卡片专业语义审查、真实媒体验证或真实项目验收。

## 9. 最终结论

三个目标文件42项方法已全部完成逐方法静态语义审查。模板字段、母版依赖、项目记录解析、引用接线、风格卡结构/媒介索引、查询/推荐/提取和候选转译机械链均有对应测试。

当前74张卡结构完整，但证据状态全部是research_text_only；14张完整研究卡的测试只覆盖部分参考角色与示例契约，60张候选卡主要受结构和非空断言保护。不能据此宣称74张卡片的专业内容均已验证。

新增AUD-D7-086 confirmed/S2。AUD-D7-002继续needs_research/S1；全局D7覆盖更新为33/35个文件、392/479个方法具有全文件逐方法审查证据。

**本批只完成静态审查、逐卡盘点、报告与问题/索引更新；未修改技能执行行为或测试。**
